import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

// Forward /api to the backend dev server.
export default defineConfig({
  plugins: [vue()],
  css: {
    preprocessorOptions: {
      // Opt into Dart Sass's modern API to avoid the legacy-JS-API deprecation notice.
      scss: { api: 'modern' },
    },
  },
  server: {
    port: 5173,
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      },
    },
  },
})
