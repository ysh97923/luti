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

function scanDocsFiles(dir: string, rootDir: string, out: Array<{ relPath: string; name: string; folder: string; sizeBytes: number }>) {
  if (!fs.existsSync(dir)) return
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name)
    if (entry.isDirectory()) {
      scanDocsFiles(full, rootDir, out)
    } else if (/\.(pdf|docx?|pptx?)$/i.test(entry.name)) {
      const stat = fs.statSync(full)
      const rel = path.relative(rootDir, full).replace(/\\/g, '/')
      const folder = path.dirname(rel).replace(/^docs\/?/, '') || '根目录'
      out.push({ relPath: rel, name: entry.name, folder, sizeBytes: stat.size })
    }
  }
}

export default defineConfig({
  plugins: [
    vue(),
    {
      name: 'serve-workspace-assets',
      configureServer(server) {
        server.middlewares.use('/api/docs-inventory', (_req, res) => {
          const docsDir = path.join(WORKSPACE_ROOT, 'docs')
          const files: Array<{ relPath: string; name: string; folder: string; sizeBytes: number }> = []
          scanDocsFiles(docsDir, WORKSPACE_ROOT, files)
          res.setHeader('Content-Type', 'application/json; charset=utf-8')
          res.end(JSON.stringify({ files }))
        })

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
