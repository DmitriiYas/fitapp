import react from '@vitejs/plugin-react'
import { defineConfig, loadEnv } from 'vite'

// Settings come from frontend/.env or the shell; see .env.example.
export default defineConfig(({ command, mode }) => {
  const env = loadEnv(mode, process.cwd(), '')

  // Fail fast: without a backend address the dev server would answer every /api call with 404.
  // Vitest also starts in 'serve' mode, but as mode 'test', and calls no backend.
  if (command === 'serve' && mode !== 'test' && !env.BACKEND_URL) {
    throw new Error('BACKEND_URL is not set. Copy .env.example to .env and fill it in.')
  }

  return {
    plugins: [react()],
    server: {
      port: env.FRONTEND_PORT ? Number(env.FRONTEND_PORT) : undefined,
      proxy: { '/api': { target: env.BACKEND_URL, changeOrigin: true } },
    },
  }
})
