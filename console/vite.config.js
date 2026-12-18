import tailwindcss from '@tailwindcss/vite'
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react(), tailwindcss()],
  // Must match the backend's CORS_ALLOWED_ORIGINS and FRONTEND_URL (.env): the backend
  // allows calls from this origin and redirects back to this address after login.
  server: { port: 3000, strictPort: true },
})
