# Eventcourier

Django REST API (`config/`, `account/`, `common/`) and a React frontend (`console/`).
Users sign in with Google only; there are no passwords.

## Run locally

```bash
# backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env            # then fill it in (see below)
python manage.py migrate
python manage.py runserver      # http://localhost:8000

# frontend (see console/README.md)
cd console && npm install && npm run dev    # http://localhost:3000
```

Run the tests with `python manage.py test`.

## Google sign-in setup

In Google Cloud Console, create an OAuth client of type **Web application** and add this
under **Authorized redirect URIs** (it must match `GOOGLE_REDIRECT_URI` exactly):

```
http://localhost:8000/api/v1/auth/google/callback/
```

"Authorized JavaScript origins" can stay empty: Google never talks to the frontend.
While the consent screen is in Testing mode, add your Google account as a test user.

`.env` settings:

| Variable | Meaning |
|---|---|
| `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET` | From the OAuth client. The secret stays on the server. |
| `GOOGLE_REDIRECT_URI` | The callback URL above. |
| `FRONTEND_URL` | Where the browser is sent after login (`http://localhost:3000`). |
| `CORS_ALLOWED_ORIGINS` | Frontend origins allowed to call the API (comma-separated). |

## How login works

1. The frontend links to `GET /api/v1/auth/google/`, which redirects to Google.
2. Google redirects to `GET /api/v1/auth/google/callback/?code=...&state=...`.
3. The backend checks `state`, exchanges the code with Google, verifies the ID token, and
   finds or creates the user by Google's `sub`.
4. It issues our own JWT (valid 1 hour) and redirects to `FRONTEND_URL` with the token in
   the URL fragment: `/#access_token=...`. A failed login redirects with `?login_error=<code>`.
5. The frontend keeps the token for the tab and sends `Authorization: Bearer <token>` on
   every request, for example `GET /api/v1/auth/me/`.

The API reads the token only from the `Authorization` header (no auth cookie, so no CORS
credentials). The one cookie we set is a short-lived `oauth_state` cookie that protects the
Google redirect from forgery. There is no logout endpoint: tokens are stateless, so the
frontend signs out by forgetting the token.
