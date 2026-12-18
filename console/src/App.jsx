import { useEffect, useState } from 'react'
import { GOOGLE_LOGIN_URL, getMe, logout, saveTokenFromUrl } from './api'

function App() {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)

  // On a failed login the backend redirects here with ?msg=<message>.
  const error = new URLSearchParams(window.location.search).get('msg')

  useEffect(() => {
    saveTokenFromUrl()
    getMe()
      .then(setUser)
      .catch(() => setUser(null))
      .finally(() => setLoading(false))
  }, [])

  function handleLogout() {
    logout()
    setUser(null)
  }

  return (
    <main className="flex min-h-screen items-center justify-center bg-gray-50 p-4">
      <div className="flex w-full max-w-sm flex-col items-center gap-4 rounded-2xl bg-white p-8 shadow">
        <h1 className="text-2xl font-semibold text-gray-900">Eventcourier</h1>
        {loading ? (
          <p className="text-gray-500">Loading...</p>
        ) : user ? (
          <>
            <p className="text-center text-gray-700">
              Signed in as <strong>{user.name || user.email}</strong>
              <span className="block text-sm text-gray-500">{user.email}</span>
            </p>
            <button
              type="button"
              onClick={handleLogout}
              className="rounded-lg border border-gray-300 px-4 py-2 text-gray-700 hover:bg-gray-50"
            >
              Sign out
            </button>
          </>
        ) : (
          <a
            href={GOOGLE_LOGIN_URL}
            className="rounded-lg bg-blue-600 px-5 py-2.5 font-medium text-white hover:bg-blue-700"
          >
            Continue with Google
          </a>
        )}
        {error && !user && <p className="text-sm text-red-700">{error}</p>}
      </div>
    </main>
  )
}

export default App
