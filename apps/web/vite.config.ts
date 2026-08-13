import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    // This checkout sits inside a directory literally named ".git"
    // (…/Architecture-LLM/.git/Architecture-LLM/apps/web), which trips
    // Vite's default dotfile-serving guard on every request. Disable the
    // strict fs check so the dev server actually serves the app.
    fs: { strict: false },
  },
})
