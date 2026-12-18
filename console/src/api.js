export const API_URL = import.meta.env.VITE_API_URL ?? 'http://localhost:8000'

// The login itself happens on the backend: this link starts it.
export const GOOGLE_LOGIN_URL = `${API_URL}/api/v1/auth/google/`

// Kept for this browser tab only (gone when the tab closes).
const TOKEN_KEY = 'access_token'

// After a successful login the backend redirects here with the token in the URL
// fragment: /#access_token=...  Save it, then remove it from the address bar.
export function saveTokenFromUrl() {
  const token = new URLSearchParams(window.location.hash.slice(1)).get('access_token')
  if (!token) return
  sessionStorage.setItem(TOKEN_KEY, token)
  window.history.replaceState(null, '', window.location.pathname + window.location.search)
}

// Who is logged in? Returns the user, or null when nobody is.
export async function getMe() {
  const token = sessionStorage.getItem(TOKEN_KEY)
  if (!token) return null

  const response = await fetch(`${API_URL}/api/v1/auth/me/`, {
    headers: { Authorization: `Bearer ${token}` },
  })
  if (response.status === 401) sessionStorage.removeItem(TOKEN_KEY) // expired or invalid
  return response.ok ? response.json() : null
}

// Our tokens are stateless, so signing out just means forgetting the token.
export function logout() {
  sessionStorage.removeItem(TOKEN_KEY)
}
