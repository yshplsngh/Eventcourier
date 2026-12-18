import requests
from django.conf import settings
from google.auth.transport import requests as google_requests
from django.db import IntegrityError
from google.oauth2 import id_token

from common.errors import ExternalServiceError, ServiceError

from ..models import User


def get_or_create_google_user(email, google_sub, name=""):
    """Return (user, created). The Google account id is the identity, not the email."""
    try:
        # get_or_create already wraps the insert in a savepoint and, if two first-time
        # requests race, re-reads the user the other request created.
        return User.objects.get_or_create(
            google_sub=google_sub,
            # Lowercase the whole address so "Dev@x.com" and "dev@x.com" can't both exist.
            defaults={"email": email.strip().lower(), "name": name},
        )
    except IntegrityError as exc:
        # No user has this google_sub, so the clash was on the unique email: the
        # address already belongs to an account with a different Google id.
        raise ServiceError(
            "An account with this email already exists.", status_code=409
        ) from exc


def login_google_user_bll(google_code):

    # verify the Google code and get user token
    try:
        response = requests.post(settings.GOOGLE_TOKEN_URL, data={
            "code": google_code,
            "client_id": settings.GOOGLE_CLIENT_ID,
            "client_secret": settings.GOOGLE_CLIENT_SECRET,
            "redirect_uri": settings.GOOGLE_REDIRECT_URI,
            "grant_type": "authorization_code",
        }, timeout=10)
        payload = response.json()
    except (requests.RequestException, ValueError) as exc:
        raise ExternalServiceError(
            "Could not reach Google."
        ) from exc

    if response.status_code != 200 or "id_token" not in payload:
        raise ExternalServiceError(
            "Google rejected the login code."
        )

    google_token = payload["id_token"]

    # verify the Google ID token and extract user information
    try:
        user_info = id_token.verify_oauth2_token(
            google_token, google_requests.Request(), settings.GOOGLE_CLIENT_ID)
    except ValueError as exc:
        raise ExternalServiceError(
            "Could not verify the Google login token."
        ) from exc

    if user_info.get("email_verified") is not True:
        raise ExternalServiceError(
            "Google email is not verified."
        )

    return get_or_create_google_user(
        email=user_info["email"], google_sub=user_info["sub"], name=user_info.get(
            "name", "")
    )
