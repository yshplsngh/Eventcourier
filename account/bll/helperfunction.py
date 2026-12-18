"""Small shared helpers for the account app's business logic."""

from urllib.parse import urlencode

from django.conf import settings


def build_google_auth_url(state: str) -> str:
    """The Google page the browser is sent to, to pick an account and sign in."""
    params = {
        "client_id": settings.GOOGLE_CLIENT_ID,
        "redirect_uri": settings.GOOGLE_REDIRECT_URI,
        "response_type": "code",
        "scope": "openid email profile",
        "state": state,  # echoed back by Google; protects against forged callbacks
        "prompt": "select_account",
    }
    return f"{settings.GOOGLE_AUTH_URL}?{urlencode(params)}"
