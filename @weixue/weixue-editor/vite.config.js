import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import vueJsx from '@vitejs/plugin-vue-jsx'

export default defineConfig({
  plugins: [vue(), vueJsx()],
  server: {
    host: '0.0.0.0',
    port: 5173,
    watch: {
      usePolling: true
    },
    proxy: {
      '/tiku': {
        target: 'http://new.wisharedu.com/tiku',
        changeOrigin: true,
        rewrite: (path) => path.replace('/tiku', ''),
      },
    }
  },
})
