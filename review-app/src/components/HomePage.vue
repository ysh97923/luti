<template>
  <div class="home-shell">
    <!-- Top Header Bar -->
    <header class="home-header">
      <div class="hh-inner">
        <div class="hh-brand">
          <div class="hh-logo">题库</div>
          <div>
            <h1 class="hh-title">威学题库 · 录题与核对首页</h1>
            <p class="hh-sub">每录入一份文档自动生成一个独立入口，点击进入「原题 / 答案 / 章节」三栏联动核对台</p>
          </div>
        </div>
        <div class="hh-kpis">
          <div class="kpi-box">
            <span class="kpi-num">{{ documentList.length }}</span>
            <span class="kpi-label">已录文档</span>
          </div>
          <div class="kpi-box">
            <span class="kpi-num">{{ totalQuestions }}</span>
            <span class="kpi-label">累计题数</span>
          </div>
          <div class="kpi-box ok">
            <span class="kpi-num">{{ totalOnline }}</span>
            <span class="kpi-label">已入库</span>
          </div>
          <div class="kpi-box muted">
            <span class="kpi-num">{{ pendingDocs.length }}</span>
            <span class="kpi-label">待录文档</span>
          </div>
        </div>
      </div>
    </header>

    <main class="home-main">
      <!-- Search & Filter Bar -->
      <div class="home-toolbar">
        <div class="ht-left">
          <h2 class="sec-heading">已录文档入口（{{ filteredDocs.length }}）</h2>
          <div v-if="categories.length > 1" class="cat-pills">
            <button
              v-for="cat in ['全部', ...categories]"
              :key="cat"
              type="button"
              class="cat-pill"
              :class="{ active: fCategory === cat }"
              @click="fCategory = cat"
            >
              {{ cat }}
            </button>
          </div>
        </div>
        <div class="ht-right">
          <el-input
            v-model="search"
            clearable
            style="width: 280px"
            placeholder="搜索教材/试卷名称、学科、系列..."
          />
          <el-button @click="emit('reload')">刷新清单</el-button>
        </div>
      </div>

      <!-- Recorded Document Cards Grid -->
      <div v-if="filteredDocs.length" class="doc-grid">
        <article v-for="doc in filteredDocs" :key="doc.id" class="doc-card">
          <div class="doc-cover" @click="emit('open', doc.defaultDatasetId)">
            <img
              v-if="doc.coverUrl"
              :src="doc.coverUrl"
              :alt="doc.title"
              @error="($event.target as HTMLImageElement).style.display = 'none'"
            />
            <span class="cover-badge">{{ doc.id }}</span>
          </div>

          <div class="doc-info">
            <div class="doc-tags-row">
              <el-tag size="small" type="primary" effect="light">{{ doc.category || '教材' }}</el-tag>
              <el-tag size="small" type="info" effect="plain">{{ doc.subject || '必修数学' }}</el-tag>
              <el-tag
                v-if="doc.onlineCount != null && doc.onlineCount >= doc.questionCount"
                size="small"
                type="success"
                effect="dark"
              >
                线上已同步 {{ doc.onlineCount }} 题
              </el-tag>
              <el-tag v-else-if="doc.onlineCount" size="small" type="warning" effect="plain">
                部分同步 {{ doc.onlineCount }}/{{ doc.questionCount }}
              </el-tag>
              <el-tag v-else size="small" type="warning" effect="plain">本地待同步线上</el-tag>
            </div>

            <h3 class="doc-title" @click="emit('open', doc.defaultDatasetId)">{{ doc.title }}</h3>
            <div class="doc-source" :title="doc.sourcePdf">{{ doc.sourcePdf }}</div>

            <div class="doc-stats-grid">
              <div class="ds-cell">
                <span class="ds-val">{{ doc.questionCount }}</span>
                <span class="ds-key">总题数</span>
              </div>
              <div class="ds-cell">
                <span class="ds-val">{{ doc.subQuestionCount ?? '-' }}</span>
                <span class="ds-key">小问数</span>
              </div>
              <div class="ds-cell">
                <span class="ds-val">{{ doc.figureCount ?? 0 }}</span>
                <span class="ds-key">精修配图</span>
              </div>
              <div class="ds-cell">
                <span class="ds-val">{{ doc.totalPages ?? '-' }}</span>
                <span class="ds-key">原书页数</span>
              </div>
            </div>

            <div v-if="reviewProgress[doc.defaultDatasetId]" class="doc-review-bar">
              <span>本地审核进度：已通过 {{ reviewProgress[doc.defaultDatasetId].approved }} / {{ reviewProgress[doc.defaultDatasetId].total }} 题</span>
              <span v-if="doc.buildId" class="build-ts">构建 {{ doc.buildId }}</span>
            </div>
            <div v-else-if="doc.buildId" class="doc-review-bar">
              <span>章节数：{{ doc.chapterCount ?? (doc.chapters?.length ? doc.chapters.length - 1 : '-') }}</span>
              <span class="build-ts">构建 {{ doc.buildId }}</span>
            </div>

            <div class="doc-actions">
              <el-button type="primary" @click="emit('open', doc.defaultDatasetId)">
                进入三栏核对台 →
              </el-button>
              <el-popover
                v-if="doc.chapters && doc.chapters.length > 1"
                placement="bottom-start"
                :width="320"
                trigger="click"
              >
                <template #reference>
                  <el-button plain>按单章进入 ({{ doc.chapters.length - 1 }})</el-button>
                </template>
                <div class="chap-pop-list">
                  <button
                    v-for="ch in doc.chapters"
                    :key="ch.datasetId"
                    type="button"
                    class="chap-pop-btn"
                    @click="emit('open', ch.datasetId)"
                  >
                    <span>{{ ch.label }}</span>
                    <span class="chap-pop-cnt">{{ ch.count }}</span>
                  </button>
                </div>
              </el-popover>
            </div>
          </div>
        </article>
      </div>
      <el-empty v-else description="暂无已录题文档入口。请向 Agent 发送「开始录题 docs/xxx.pdf」" />

      <!-- Pending docs/ inventory -->
      <section v-if="pendingDocs.length" class="pending-section">
        <div class="pending-head">
          <div>
            <h2 class="sec-heading">`docs/` 待录文档队列（{{ pendingDocs.length }}）</h2>
            <p class="pending-sub">以下文档位于本地 `docs/` 目录且尚未生成录题入口，可复制指令直接发给 Agent 开始录题：</p>
          </div>
        </div>

        <div class="pending-grid">
          <div v-for="pf in pendingDocs" :key="pf.relPath" class="pending-card">
            <div class="pc-left">
              <div class="pc-title">{{ pf.name }}</div>
              <div class="pc-meta">
                <span>目录：{{ pf.folder }}</span>
                <span>大小：{{ formatSize(pf.sizeBytes) }}</span>
              </div>
              <code class="pc-cmd">开始录题 {{ pf.relPath }}</code>
            </div>
            <el-button size="small" type="primary" plain @click="copyCommand(pf.relPath)">复制录题指令</el-button>
          </div>
        </div>
      </section>
    </main>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'

const props = defineProps<{
  documents: any[]
  datasets: any[]
}>()

const emit = defineEmits<{
  (e: 'open', datasetId: string): void
  (e: 'reload'): void
}>()

const search = ref('')
const fCategory = ref('全部')
const docsInventory = ref<Array<{ relPath: string; name: string; folder: string; sizeBytes: number }>>([])
const reviewProgress = ref<Record<string, { approved: number; total: number }>>({})

const documentList = computed(() => {
  if (props.documents.length) return props.documents
  // Fallback if a book only registered in datasets[]
  return props.datasets
    .filter((d) => String(d.id).endsWith('_full') || !props.datasets.some((x) => x.id === `${String(d.id).split('_')[0]}_full`))
    .map((d) => ({
      id: d.id,
      title: d.label || d.id,
      category: '文档',
      subject: '必修数学',
      sourcePdf: '',
      coverUrl: d.pagesBaseUrl ? `${d.pagesBaseUrl}/p001.png` : '',
      defaultDatasetId: d.id,
      questionCount: '-',
      totalPages: d.totalPages || '-',
      chapters: [],
    }))
})

const categories = computed(() => {
  const set = new Set<string>()
  for (const d of documentList.value) {
    if (d.category) set.add(d.category)
  }
  return Array.from(set)
})

const filteredDocs = computed(() => {
  const kw = search.value.trim().toLowerCase()
  return documentList.value.filter((d) => {
    if (fCategory.value !== '全部' && d.category !== fCategory.value) return false
    if (kw) {
      const hay = `${d.id} ${d.title} ${d.subject} ${d.series} ${d.sourcePdf}`.toLowerCase()
      if (!hay.includes(kw)) return false
    }
    return true
  })
})

const totalQuestions = computed(() =>
  documentList.value.reduce((acc, d) => acc + (typeof d.questionCount === 'number' ? d.questionCount : 0), 0)
)
const totalOnline = computed(() =>
  documentList.value.reduce((acc, d) => acc + (typeof d.onlineCount === 'number' ? d.onlineCount : 0), 0)
)

const recordedPdfs = computed(() => new Set(documentList.value.map((d) => String(d.sourcePdf || '').replace(/\\/g, '/'))))

const pendingDocs = computed(() =>
  docsInventory.value.filter((f) => !recordedPdfs.value.has(f.relPath.replace(/\\/g, '/')))
)

onMounted(async () => {
  // Read local review progress per default dataset
  const prog: Record<string, { approved: number; total: number }> = {}
  for (const ds of props.datasets) {
    if (!ds.storageKey) continue
    try {
      const raw = localStorage.getItem(ds.storageKey)
      if (!raw) continue
      const parsed = JSON.parse(raw)
      if (Array.isArray(parsed.items)) {
        prog[ds.id] = {
          approved: parsed.items.filter((i: any) => i._meta?.status === 'approved').length,
          total: parsed.items.length,
        }
      }
    } catch {}
  }
  reviewProgress.value = prog

  try {
    const resp = await fetch(`/api/docs-inventory?t=${Date.now()}`)
    if (resp.ok) {
      const data = await resp.json()
      docsInventory.value = data.files || []
    }
  } catch {}
})

function formatSize(bytes: number) {
  if (!bytes) return '-'
  const mb = bytes / (1024 * 1024)
  return mb >= 1 ? `${mb.toFixed(1)} MB` : `${Math.round(bytes / 1024)} KB`
}

async function copyCommand(relPath: string) {
  const cmd = `开始录题 ${relPath}`
  try {
    await navigator.clipboard.writeText(cmd)
    ElMessage.success(`已复制：${cmd}`)
  } catch {
    ElMessage.info(cmd)
  }
}
</script>

<style scoped>
.home-shell {
  min-height: 100vh;
  background: #f4f6f9;
  display: flex;
  flex-direction: column;
}
.home-header {
  background: #fff;
  border-bottom: 1px solid #e5e7eb;
  padding: 18px 28px;
}
.hh-inner {
  max-width: 1360px;
  margin: 0 auto;
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
}
.hh-brand {
  display: flex;
  align-items: center;
  gap: 14px;
}
.hh-logo {
  width: 44px;
  height: 44px;
  border-radius: 10px;
  background: linear-gradient(135deg, #2563eb, #1d4ed8);
  color: #fff;
  font-weight: 800;
  font-size: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 4px 12px rgba(37, 99, 235, 0.25);
}
.hh-title {
  margin: 0;
  font-size: 20px;
  font-weight: 700;
  color: #111827;
}
.hh-sub {
  margin: 3px 0 0;
  font-size: 13px;
  color: #6b7280;
}
.hh-kpis {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
}
.kpi-box {
  background: #f8fafc;
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  padding: 8px 16px;
  min-width: 92px;
  display: flex;
  flex-direction: column;
  align-items: center;
}
.kpi-box.ok {
  background: #f0fdf4;
  border-color: #bbf7d0;
}
.kpi-box.ok .kpi-num {
  color: #16a34a;
}
.kpi-box.muted .kpi-num {
  color: #64748b;
}
.kpi-num {
  font-size: 18px;
  font-weight: 800;
  color: #1e293b;
  line-height: 1.2;
}
.kpi-label {
  font-size: 11.5px;
  color: #64748b;
  margin-top: 2px;
}

.home-main {
  max-width: 1360px;
  width: 100%;
  margin: 0 auto;
  padding: 22px 28px 40px;
}
.home-toolbar {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  margin-bottom: 18px;
}
.ht-left {
  display: flex;
  align-items: center;
  gap: 14px;
  flex-wrap: wrap;
}
.ht-right {
  display: flex;
  align-items: center;
  gap: 10px;
}
.sec-heading {
  margin: 0;
  font-size: 16px;
  font-weight: 700;
  color: #1f2937;
}
.cat-pills {
  display: flex;
  gap: 6px;
}
.cat-pill {
  border: 1px solid #d1d5db;
  background: #fff;
  border-radius: 999px;
  padding: 4px 12px;
  font-size: 12.5px;
  color: #4b5563;
  cursor: pointer;
}
.cat-pill.active {
  background: #2563eb;
  border-color: #2563eb;
  color: #fff;
  font-weight: 600;
}

.doc-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(520px, 1fr));
  gap: 18px;
}
.doc-card {
  background: #fff;
  border: 1px solid #e5e7eb;
  border-radius: 10px;
  padding: 18px;
  display: flex;
  gap: 18px;
  transition: box-shadow 0.2s, border-color 0.2s;
}
.doc-card:hover {
  border-color: #93c5fd;
  box-shadow: 0 6px 20px rgba(15, 23, 42, 0.08);
}
.doc-cover {
  position: relative;
  width: 132px;
  height: 176px;
  flex-shrink: 0;
  border-radius: 6px;
  overflow: hidden;
  border: 1px solid #e2e8f0;
  background: linear-gradient(160deg, #eff6ff, #dbeafe);
  cursor: pointer;
}
.doc-cover img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}
.cover-badge {
  position: absolute;
  top: 6px;
  left: 6px;
  background: rgba(15, 23, 42, 0.78);
  color: #fff;
  font-size: 11px;
  font-weight: 700;
  padding: 2px 7px;
  border-radius: 4px;
}
.doc-info {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
}
.doc-tags-row {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-bottom: 8px;
}
.doc-title {
  margin: 0;
  font-size: 17px;
  font-weight: 700;
  color: #111827;
  cursor: pointer;
  line-height: 1.35;
}
.doc-title:hover {
  color: #2563eb;
}
.doc-source {
  margin-top: 4px;
  font-size: 12px;
  color: #6b7280;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.doc-stats-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 8px;
  margin: 12px 0 10px;
  padding: 8px 10px;
  background: #f8fafc;
  border-radius: 6px;
  border: 1px solid #f1f5f9;
}
.ds-cell {
  display: flex;
  flex-direction: column;
}
.ds-val {
  font-size: 15px;
  font-weight: 700;
  color: #1e293b;
}
.ds-key {
  font-size: 11px;
  color: #64748b;
}
.doc-review-bar {
  display: flex;
  justify-content: space-between;
  font-size: 12px;
  color: #475569;
  margin-bottom: 12px;
}
.build-ts {
  color: #94a3b8;
}
.doc-actions {
  margin-top: auto;
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.chap-pop-list {
  display: flex;
  flex-direction: column;
  gap: 4px;
  max-height: 300px;
  overflow-y: auto;
}
.chap-pop-btn {
  display: flex;
  justify-content: space-between;
  align-items: center;
  width: 100%;
  border: none;
  background: transparent;
  padding: 7px 10px;
  border-radius: 5px;
  font-size: 13px;
  color: #374151;
  cursor: pointer;
  text-align: left;
}
.chap-pop-btn:hover {
  background: #eff6ff;
  color: #2563eb;
}
.chap-pop-cnt {
  font-size: 11.5px;
  color: #9ca3af;
}

.pending-section {
  margin-top: 32px;
  padding-top: 22px;
  border-top: 1px solid #e5e7eb;
}
.pending-sub {
  margin: 4px 0 14px;
  font-size: 12.5px;
  color: #6b7280;
}
.pending-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(380px, 1fr));
  gap: 12px;
}
.pending-card {
  background: #fff;
  border: 1px dashed #cbd5e1;
  border-radius: 8px;
  padding: 12px 14px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
}
.pc-left {
  min-width: 0;
  flex: 1;
}
.pc-title {
  font-weight: 600;
  color: #1f2937;
  font-size: 13.5px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.pc-meta {
  display: flex;
  gap: 12px;
  font-size: 12px;
  color: #6b7280;
  margin: 3px 0 6px;
}
.pc-cmd {
  display: inline-block;
  font-size: 11.5px;
  background: #f1f5f9;
  color: #334155;
  padding: 2px 6px;
  border-radius: 4px;
  max-width: 100%;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
</style>
