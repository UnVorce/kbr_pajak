import { defineConfig, loadEnv } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

// Dev server mem-proxy /api/* -> backend FastAPI (default http://127.0.0.1:8000).
// Backend asli TIDAK memakai prefix /api, jadi prefix dibuang saat proxy.
export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, '.', '')
  const target = env.VITE_PROXY_TARGET || 'http://127.0.0.1:8000'
  return {
    plugins: [react(), tailwindcss()],
    server: {
      port: 5173,
      proxy: {
        '/api': {
          target,
          changeOrigin: true,
          rewrite: (p) => p.replace(/^\/api/, ''),
          // HermiT bisa butuh beberapa detik per inferensi
          timeout: 120000,
          proxyTimeout: 120000,
        },
      },
    },
  }
})
