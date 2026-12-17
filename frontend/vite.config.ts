import { defineConfig, loadEnv } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

// Dev server mem-proxy /api/* -> backend FastAPI (default http://127.0.0.1:8000).
// Backend API v2.0.0 melayani seluruh route langsung di bawah prefix /api, jadi path dipertahankan.
export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, '.', '')
  const target = env.VITE_PROXY_TARGET || 'http://127.0.0.1:8000'
  return {
    base: env.VITE_BASE || '/',
    plugins: [react(), tailwindcss()],
    server: {
      port: 5173,
      proxy: {
        '/api': {
          target,
          changeOrigin: true,
          // HermiT 569 SWRL bisa butuh 20-50 detik per inferensi baru
          timeout: 180000,
          proxyTimeout: 180000,
        },
      },
    },
  }
})
