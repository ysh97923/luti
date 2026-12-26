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

        server.middlewares.use('/api/find-online-id', (req, res) => {
          const urlObj = new URL(req.url || '/', 'http://127.0.0.1')
          const targetId = (urlObj.searchParams.get('id') || '').trim()
          const matches: Array<{
            bookId: string
            datasetId: string
            localId: string
            onlineId: number | string
            title: string
            type: string
            cvId: number | null
          }> = []
          if (targetId) {
            const wsRoot = path.join(WORKSPACE_ROOT, 'workspaces')
            if (fs.existsSync(wsRoot)) {
              for (const entry of fs.readdirSync(wsRoot, { withFileTypes: true })) {
                if (!entry.isDirectory()) continue
                const mapFile = path.join(wsRoot, entry.name, 'sync', 'online_id_map.json')
                if (!fs.existsSync(mapFile)) continue
                try {
                  const arr = JSON.parse(fs.readFileSync(mapFile, 'utf-8'))
                  if (!Array.isArray(arr)) continue
                  let cvId: number | null = null
                  const idsFile = path.join(wsRoot, entry.name, 'sync', 'online_ids.json')
                  for (const row of arr) {
                    if (String(row?.online_id ?? '') === targetId) {
                      if (cvId === null && fs.existsSync(idsFile)) {
                        try {
                          cvId = JSON.parse(fs.readFileSync(idsFile, 'utf-8'))?.chapter_version_id ?? null
                        } catch {}
                      }
                      matches.push({
                        bookId: entry.name,
                        datasetId: `${entry.name}_full`,
                        localId: String(row.local_id || ''),
                        onlineId: row.online_id,
                        title: String(row.title || ''),
                        type: String(row.type || ''),
                        cvId,
                      })
                    }
                  }
                } catch {}
              }
            }
          }
          res.setHeader('Content-Type', 'application/json; charset=utf-8')
          res.end(JSON.stringify({ query: targetId, matches }))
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
