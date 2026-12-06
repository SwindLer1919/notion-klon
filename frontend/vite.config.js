import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    // /api ile başlayan istekleri FastAPI'ye yönlendir; böylece CORS derdi olmaz.
    proxy: {
      '/api': 'http://localhost:8000',
    },
  },
})
