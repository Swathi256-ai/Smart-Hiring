import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    port: 3000,
    proxy: {
      '/api': {
        // FastAPI/Uvicorn is running on port 8001
        target: 'http://127.0.0.1:8001',
        changeOrigin: true,
      },
    },
  },
})

