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

// In-memory mtime-keyed caches for blazing-fast /api/tr-audit/* & /api/tr-changes/* pagination across 78k+ questions
const auditBooksCache = new Map<string, { mtimeMs: number; data: any }>()
const changesBooksCache = new Map<string, { mtimeMs: number; data: any }>()
const fullBookItemsCache = new Map<string, { mtimeMs: number; items: any[]; byId: Map<string, any> }>()

function loadChangesSummary() {
  const p = path.join(WORKSPACE_ROOT, 'workspaces', 'tr_0115_audit', 'changes', 'summary.json')
  if (!fs.existsSync(p)) return null
  return JSON.parse(fs.readFileSync(p, 'utf-8'))
}

function loadChangesBook(bookId: string) {
  const p = path.join(WORKSPACE_ROOT, 'workspaces', 'tr_0115_audit', 'changes', 'books', `${bookId}.json`)
  if (!fs.existsSync(p)) return null
  const st = fs.statSync(p)
  const cached = changesBooksCache.get(bookId)
  if (cached && cached.mtimeMs === st.mtimeMs) return cached.data
  const data = JSON.parse(fs.readFileSync(p, 'utf-8'))
  changesBooksCache.set(bookId, { mtimeMs: st.mtimeMs, data })
  return data
}

function queryChanges(params: URLSearchParams) {
  const summary = loadChangesSummary()
  if (!summary) return { total: 0, matched: [], summary: null }
  const scopeFilter = params.get('scope') || 'key' // 'key' | 'all'
  const bookFilter = params.get('book') || 'all'
  const tagFilter = params.get('tag') || 'all'
  const syncFilter = params.get('sync') || 'all'
  const transFilter = params.get('trans') || 'all'
  const qtypeFilter = params.get('qtype') || 'all'
  const kw = (params.get('q') || '').trim().toLowerCase()

  const bookIds: string[] =
    bookFilter !== 'all'
      ? [bookFilter]
      : (summary.books || []).map((b: any) => String(b.bookId))

  const matched: any[] = []
  for (const bid of bookIds) {
    const bd = loadChangesBook(bid)
    if (!bd || !Array.isArray(bd.items)) continue
    for (const it of bd.items) {
      if (tagFilter === 'all' && scopeFilter === 'key' && !it.isKey) continue
      if (tagFilter !== 'all' && !(it.tags || []).includes(tagFilter)) continue
      if (syncFilter !== 'all' && it.syncAction !== syncFilter) continue
      if (transFilter !== 'all') {
        if (transFilter === 'same' && !String(it.typeTransition || '').startsWith('same:')) continue
        else if (transFilter === 'deleted' && !String(it.typeTransition || '').startsWith('deleted:')) continue
        else if (transFilter !== 'same' && transFilter !== 'deleted' && it.typeTransition !== transFilter) continue
      }
      if (qtypeFilter !== 'all' && it.type !== qtypeFilter) continue
      if (kw) {
        const hay = `${it.bookId} ${it.id} ${it.onlineId ?? ''} ${it.oldOnlineId ?? ''} ${it.title ?? ''} ${it.chapter ?? ''} ${it.section ?? ''} ${it.chapterPath ?? ''} ${it.preview ?? ''} ${(it.tags || []).join(' ')} ${(it.notes || []).join(' ')} ${(it.figFiles || []).join(' ')} ${it.ai?.reason ?? ''} ${it.ai?.plan ?? ''}`.toLowerCase()
        if (!hay.includes(kw)) continue
      }
      matched.push(it)
    }
  }
  return { total: matched.length, matched, summary }
}

function loadAuditSummary() {
  const p = path.join(WORKSPACE_ROOT, 'workspaces', 'tr_0115_audit', 'summary.json')
  if (!fs.existsSync(p)) return null
  return JSON.parse(fs.readFileSync(p, 'utf-8'))
}

function loadAuditBook(bookId: string) {
  const p = path.join(WORKSPACE_ROOT, 'workspaces', 'tr_0115_audit', 'books', `${bookId}.json`)
  if (!fs.existsSync(p)) return null
  const st = fs.statSync(p)
  const cached = auditBooksCache.get(bookId)
  if (cached && cached.mtimeMs === st.mtimeMs) return cached.data
  const data = JSON.parse(fs.readFileSync(p, 'utf-8'))
  auditBooksCache.set(bookId, { mtimeMs: st.mtimeMs, data })
  return data
}

function loadFullBookById(bookId: string) {
  const p = path.join(WORKSPACE_ROOT, 'workspaces', bookId, 'full_book_items.json')
  if (!fs.existsSync(p)) return null
  const st = fs.statSync(p)
  const cached = fullBookItemsCache.get(bookId)
  if (cached && cached.mtimeMs === st.mtimeMs) return cached
  const parsed = JSON.parse(fs.readFileSync(p, 'utf-8'))
  const items: any[] = Array.isArray(parsed?.items) ? parsed.items : []
  const byId = new Map<string, any>()
  for (const it of items) {
    if (it && it.id != null) byId.set(String(it.id), it)
  }
  const entry = { mtimeMs: st.mtimeMs, items, byId }
  fullBookItemsCache.set(bookId, entry)
  return entry
}

function queryAuditIssues(params: URLSearchParams) {
  const summary = loadAuditSummary()
  if (!summary) return { total: 0, items: [], facets: {} }
  const bookFilter = params.get('book') || 'all'
  const trackFilter = params.get('track') || 'all'
  const codeFilter = params.get('code') || 'all'
  const levelFilter = params.get('level') || 'all'
  const qtypeFilter = params.get('qtype') || 'all'
  const verdictFilter = params.get('verdict') || 'all'
  const kw = (params.get('q') || '').trim().toLowerCase()

  const bookIds: string[] =
    bookFilter !== 'all'
      ? [bookFilter]
      : (summary.books || []).map((b: any) => String(b.bookId))

  const matched: any[] = []
  for (const bid of bookIds) {
    const bd = loadAuditBook(bid)
    if (!bd || !Array.isArray(bd.issues)) continue
    for (const it of bd.issues) {
      if (trackFilter !== 'all' && !(it.tracks || []).includes(trackFilter)) continue
      if (codeFilter !== 'all' && !(it.codes || []).includes(codeFilter)) continue
      if (levelFilter === 'hard' && it.maxLevel !== 'hard') continue
      if (levelFilter === 'warn' && it.maxLevel !== 'warn') continue
      if (qtypeFilter !== 'all' && it.type !== qtypeFilter) continue
      if (verdictFilter !== 'all') {
        const sv = it.submodel
        if (verdictFilter === 'verified' && !sv) continue
        if (verdictFilter === 'unverified' && sv) continue
        if (verdictFilter === 'confirmed_any' && (!sv || sv.verdict === 'false_positive')) continue
        if (
          !['verified', 'unverified', 'confirmed_any'].includes(verdictFilter) &&
          sv?.verdict !== verdictFilter
        ) {
          continue
        }
      }
      if (kw) {
        const hay = `${it.bookId} ${it.id} ${it.onlineId ?? ''} ${it.chapter ?? ''} ${it.section ?? ''} ${it.preview ?? ''} ${(it.codes || []).join(' ')} ${(it.tracks || []).join(' ')} ${it.submodel?.reason ?? ''} ${it.submodel?.plan ?? ''}`.toLowerCase()
        if (!hay.includes(kw)) continue
      }
      matched.push(it)
    }
  }
  return { total: matched.length, matched, summary }
}

function csvEscape(val: unknown): string {
  const s = val == null ? '' : String(val)
  if (/[",\r\n]/.test(s)) return `"${s.replace(/"/g, '""')}"`
  return s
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
        server.middlewares.use('/api/tr-changes/summary', (_req, res) => {
          const summary = loadChangesSummary()
          res.setHeader('Content-Type', 'application/json; charset=utf-8')
          if (!summary) {
            res.statusCode = 404
            res.end(JSON.stringify({ error: 'Changes index not found. Run scripts/build_tr_0115_changes.py first.' }))
            return
          }
          res.end(JSON.stringify(summary))
        })

        server.middlewares.use('/api/tr-changes/query', (req, res) => {
          const urlObj = new URL(req.url || '/', 'http://127.0.0.1')
          const params = urlObj.searchParams
          const page = Math.max(1, Number(params.get('page') || 1))
          const pageSize = Math.min(100, Math.max(5, Number(params.get('pageSize') || 20)))
          const hydrate = params.get('hydrate') !== '0'
          const { total, matched } = queryChanges(params)
          const start = (page - 1) * pageSize
          const slice = (matched || []).slice(start, start + pageSize)

          const items = slice.map((rec: any) => {
            if (!hydrate || rec.syncAction === 'deleted_remote') return { ...rec, fullItem: null }
            const fb = loadFullBookById(rec.bookId)
            const fullItem = fb?.byId.get(String(rec.id)) || null
            return { ...rec, fullItem }
          })

          res.setHeader('Content-Type', 'application/json; charset=utf-8')
          res.end(JSON.stringify({ total, page, pageSize, items }))
        })

        server.middlewares.use('/api/tr-changes/export', (req, res) => {
          const urlObj = new URL(req.url || '/', 'http://127.0.0.1')
          const params = urlObj.searchParams
          const fmt = (params.get('format') || 'csv').toLowerCase()
          const { matched, summary } = queryChanges(params)
          const rows = matched || []
          const tagMeta = summary?.tagMeta || {}

          if (fmt === 'json') {
            res.setHeader('Content-Type', 'application/json; charset=utf-8')
            res.setHeader('Content-Disposition', 'attachment; filename="tr_0115_changes_filtered.json"')
            res.end(JSON.stringify({ count: rows.length, items: rows }, null, 2))
            return
          }

          const headers = [
            'bookId',
            'localId',
            'onlineId',
            'oldOnlineId',
            'syncAction',
            'oldType',
            'newType',
            'isKey',
            'tags',
            'chapter',
            'section',
            'title',
            'notes',
            'figFiles',
            'aiReason',
            'aiPlan',
            'preview',
          ]
          const lines = ['\uFEFF' + headers.join(',')]
          for (const r of rows) {
            const tagLabels = (r.tags || []).map((t: string) => tagMeta[t]?.label || t).join(' ; ')
            lines.push(
              [
                r.bookId,
                r.id,
                r.onlineId ?? '',
                r.oldOnlineId ?? '',
                r.syncAction,
                r.oldType,
                r.type,
                r.isKey ? 'YES' : 'NO',
                tagLabels,
                r.chapter ?? '',
                r.section ?? '',
                r.title ?? '',
                (r.notes || []).join(' | '),
                (r.figFiles || []).join(' ; '),
                r.ai?.reason ?? '',
                r.ai?.plan ?? '',
                r.preview ?? '',
              ]
                .map(csvEscape)
                .join(',')
            )
          }
          res.setHeader('Content-Type', 'text/csv; charset=utf-8')
          res.setHeader('Content-Disposition', 'attachment; filename="tr_0115_changes_filtered.csv"')
          res.end(lines.join('\r\n'))
        })

        server.middlewares.use('/api/tr-audit/summary', (_req, res) => {
          const summary = loadAuditSummary()
          res.setHeader('Content-Type', 'application/json; charset=utf-8')
          if (!summary) {
            res.statusCode = 404
            res.end(JSON.stringify({ error: 'Audit summary not found. Run scripts/scan_tr_0115.py first.' }))
            return
          }
          res.end(JSON.stringify(summary))
        })

        server.middlewares.use('/api/tr-audit/query', (req, res) => {
          const urlObj = new URL(req.url || '/', 'http://127.0.0.1')
          const params = urlObj.searchParams
          const page = Math.max(1, Number(params.get('page') || 1))
          const pageSize = Math.min(100, Math.max(5, Number(params.get('pageSize') || 20)))
          const hydrate = params.get('hydrate') !== '0'
          const { total, matched } = queryAuditIssues(params)
          const start = (page - 1) * pageSize
          const slice = (matched || []).slice(start, start + pageSize)

          const items = slice.map((rec: any) => {
            if (!hydrate) return rec
            const fb = loadFullBookById(rec.bookId)
            const fullItem = fb?.byId.get(String(rec.id)) || null
            return { ...rec, fullItem }
          })

          res.setHeader('Content-Type', 'application/json; charset=utf-8')
          res.end(JSON.stringify({ total, page, pageSize, items }))
        })

        server.middlewares.use('/api/tr-audit/export', (req, res) => {
          const urlObj = new URL(req.url || '/', 'http://127.0.0.1')
          const params = urlObj.searchParams
          const fmt = (params.get('format') || 'csv').toLowerCase()
          const { matched } = queryAuditIssues(params)
          const rows = matched || []

          if (fmt === 'json') {
            res.setHeader('Content-Type', 'application/json; charset=utf-8')
            res.setHeader('Content-Disposition', 'attachment; filename="tr_0115_audit_filtered.json"')
            res.end(JSON.stringify({ count: rows.length, items: rows }, null, 2))
            return
          }

          const headers = [
            'bookId',
            'localId',
            'onlineId',
            'type',
            'maxLevel',
            'tracks',
            'actionableCodes',
            'chapter',
            'section',
            'qnum',
            'page',
            'itemCount',
            'aiVerdict',
            'aiReason',
            'aiPlan',
            'findingsSummary',
            'preview',
          ]
          const lines = ['\uFEFF' + headers.join(',')]
          for (const r of rows) {
            const fsum = (r.findings || []).map((f: any) => `[${f.code}] ${f.detail}`).join(' | ')
            lines.push(
              [
                r.bookId,
                r.id,
                r.onlineId ?? '',
                r.type,
                r.maxLevel,
                (r.tracks || []).join(' ; '),
                (r.actionableCodes || []).join(' ; '),
                r.chapter ?? '',
                r.section ?? '',
                r.qnum ?? '',
                r.page ?? '',
                r.itemCount ?? '',
                r.submodel?.label ?? '',
                r.submodel?.reason ?? '',
                r.submodel?.plan ?? '',
                fsum,
                r.preview ?? '',
              ]
                .map(csvEscape)
                .join(',')
            )
          }
          res.setHeader('Content-Type', 'text/csv; charset=utf-8')
          res.setHeader('Content-Disposition', 'attachment; filename="tr_0115_audit_filtered.csv"')
          res.end(lines.join('\r\n'))
        })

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

        server.middlewares.use('/workspaces', (req, res) => {
          const rel = decodeURIComponent((req.url || '/').split('?')[0]).replace(/^\/+/, '')
          const fullPath = path.join(WORKSPACE_ROOT, 'workspaces', rel)
          if (fs.existsSync(fullPath) && fs.statSync(fullPath).isFile()) {
            const ext = path.extname(fullPath).toLowerCase()
            res.setHeader('Content-Type', MIME[ext] || 'application/octet-stream')
            fs.createReadStream(fullPath).pipe(res)
            return
          }
          res.statusCode = 404
          res.setHeader('Content-Type', 'text/plain; charset=utf-8')
          res.end('Workspace asset not found')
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
