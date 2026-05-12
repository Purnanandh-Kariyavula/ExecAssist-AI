import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      // Gateway routes go to the IAM Gateway (port 4000)
      '/api/gateway': {
        target: 'http://localhost:4000',
        changeOrigin: true,
      },
      // All other /api routes go to the Python backend (port 8000)
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      },
    },
  },
})
