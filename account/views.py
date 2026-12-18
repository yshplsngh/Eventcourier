import hmac
import secrets
from urllib.parse import urlencode

from django.conf import settings
from django.contrib.auth.models import update_last_login
from django.http import HttpResponseRedirect
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import AccessToken

from common.errors import ServiceError
from common.views import ModelAPIView

from .bll.getapibll import get_me_bll
from .bll.helperfunction import build_google_auth_url
from .bll.postapibll import login_google_user_bll

# A short-lived cookie that only protects the Google redirect round trip (see below).
STATE_COOKIE = "oauth_state"
STATE_MAX_AGE = 600  # seconds the user has to finish signing in at Google
STATE_COOKIE_PATH = "/api/v1/auth/google/"


def _frontend_redirect(msg=None, token=None):
    """Redirect the browser to the frontend, with an error `msg` or a JWT token.

    Errors use the same "msg" key as the API's JSON errors. Only messages written
    in this project are passed here, never text that came from Google or the request.
    """
    url = settings.FRONTEND_URL + "/"

    if msg:
        url += "?" + urlencode({"msg": msg})
    elif token:
        url += "#" + urlencode({
            "access_token": token,
        })

    return HttpResponseRedirect(url)


def _finish_with_error(msg):
    response = _frontend_redirect(msg)
    response.delete_cookie(
        STATE_COOKIE, path=STATE_COOKIE_PATH, samesite="lax")
    return response


class GoogleRedirectView(ModelAPIView):
    authentication_classes = ()
    permission_classes = (AllowAny,)

    def get(self, request):
        """Redirect the browser to Google's login page, with a state parameter to protect against CSRF."""
        state = secrets.token_urlsafe(32)
        response = HttpResponseRedirect(build_google_auth_url(state))

        response.set_signed_cookie(
            STATE_COOKIE,
            state,
            max_age=STATE_MAX_AGE,
            secure=settings.COOKIES_SECURE,
            httponly=True,
            samesite="lax",
            # Only send this cookie to the callback endpoint, not to the rest of the API.
            path=STATE_COOKIE_PATH,
        )
        return response


class GoogleCallbackView(ModelAPIView):
    """Handle the callback from Google after the user has logged in and authorized the app."""

    authentication_classes = ()
    permission_classes = (AllowAny,)

    def get(self, request):
        state_cookie = request.get_signed_cookie(
            STATE_COOKIE, default=None, max_age=STATE_MAX_AGE)
        google_state = request.query_params.get("state", "")

        if not state_cookie or not hmac.compare_digest(state_cookie.encode(), google_state.encode()):
            return _finish_with_error("The sign-in session expired. Please try again.")

        if request.query_params.get("error"):
            # Google's own error text is ignored; only a cancelled sign-in is told apart.
            if request.query_params["error"] == "access_denied":
                return _finish_with_error("Google sign-in was cancelled.")
            return _finish_with_error("Google sign-in failed. Please try again.")

        google_code = request.query_params.get("code")
        if not google_code:
            return _finish_with_error("Google did not return a login code. Please try again.")

        # This is a browser redirect, so a failure must send the user back to the
        # frontend, not show them the JSON error body ModelAPIView would return.
        try:
            user, _created = login_google_user_bll(google_code)
        except ServiceError as exc:
            return _finish_with_error(exc.message)

        if not user.is_active:
            return _finish_with_error("This account is disabled.")

        # We never call django's login(), which is what normally sets last_login.
        update_last_login(None, user)

        access_token = str(AccessToken.for_user(user))

        response = _frontend_redirect(token=access_token)
        response.delete_cookie(
            STATE_COOKIE, path=STATE_COOKIE_PATH, samesite="lax")
        return response


class MeView(ModelAPIView):
    """The logged-in user's profile. Needs `Authorization: Bearer <token>`."""

    def get(self, request):
        return Response(get_me_bll(request.user))
