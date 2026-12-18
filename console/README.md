# Console

React (JavaScript, Vite, Tailwind CSS) frontend for Eventcourier.

## Run

```bash
cp .env.example .env     # optional: only needed if the API is not on localhost:8000
npm install
npm run dev              # http://localhost:3000
```

The backend must be running on `VITE_API_URL` (default `http://localhost:8000`) and
must list `http://localhost:3000` in `CORS_ALLOWED_ORIGINS`.

## Google sign-in flow (handled by the backend)

1. "Continue with Google" is a plain link to `GET /api/v1/auth/google/`.
2. The backend redirects the browser to Google; the user signs in there.
3. Google redirects to the backend's callback URL, which verifies the login and redirects
   back here with our own token in the URL fragment: `/#access_token=...`.
4. `saveTokenFromUrl()` stores the token for this tab (`sessionStorage`) and removes it from
   the address bar. `getMe()` then calls `GET /api/v1/auth/me/` with
   `Authorization: Bearer <token>`. If login failed, the URL carries `?login_error=<code>`.
5. Sign out just forgets the token (tokens are stateless and expire after an hour).

The frontend never sees Google tokens or the client secret, and needs no Google Client ID.
