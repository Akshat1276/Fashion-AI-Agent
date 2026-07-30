import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      '/cloudinary': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
      },
      '/generate-caption': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
      },
      '/generate-video': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
      },
      '/generate': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
      },
      '/approve': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
      },
      '/images': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
      },
      '/videos': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
      },
    },
  },
})
