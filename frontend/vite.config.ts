import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

export default defineConfig({
  plugins: [react()],
  server: {
    // Solo en desarrollo: en producción este reparto lo hace el túnel de Cloudflare.
    proxy: {
      '/api': 'http://localhost:8000',
    },
  },
})
