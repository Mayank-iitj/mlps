import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173
  },
  // Vercel deployment configuration
  base: '/',
  build: {
    outDir: 'dist',
    sourcemap: false
  }
})