import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import fs from 'node:fs'
import path from 'node:path'

const WORKSPACE_ROOT = path.resolve(__dirname, '..')

const MIME: Record<string, string> = {
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.webp': 'image/webp',
  '.gif': 'image/gif',
  '.json': 'application/json; charset=utf-8',
}

export default defineConfig({
  plugins: [
    vue(),
    {
      name: 'serve-workspace-assets',
      configureServer(server) {
        server.middlewares.use('/workspaces', (req, res, next) => {
          const rel = decodeURIComponent((req.url || '/').split('?')[0]).replace(/^\/+/, '')
          const fullPath = path.join(WORKSPACE_ROOT, 'workspaces', rel)
          if (fs.existsSync(fullPath) && fs.statSync(fullPath).isFile()) {
            const ext = path.extname(fullPath).toLowerCase()
            res.setHeader('Content-Type', MIME[ext] || 'application/octet-stream')
            fs.createReadStream(fullPath).pipe(res)
            return
          }
          next()
        })
      },
    },
  ],
  server: {
    host: '127.0.0.1',
    port: 5501,
    fs: {
      allow: [WORKSPACE_ROOT, 'D:/work/project/weixue_super_system_admin/node_modules'],
    },
  },
})
