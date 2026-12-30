<template>
  <!-- 0.1.15 Teacher Resource Audit Dashboard (?view=audit-0115) -->
  <AuditDashboard
    v-if="currentView === 'audit-0115'"
    @back="goHome"
    @open-changes="openChangesDashboard"
  />

  <!-- 0.1.15 Teacher Resource Adjusted Questions Browser (?view=changes-0115) -->
  <ChangesDashboard
    v-else-if="currentView === 'changes-0115'"
    @back="goHome"
    @open-audit="openAuditDashboard"
  />

  <!-- Edit view: /question-manage/data-source/source-manage style -->
  <QuestionEditor
    v-else-if="editingItem"
    :item="editingItem"
    @back="editingItem = null"
    @save="handleSaveEdit"
  />

  <!-- Home Page: 文档入口大厅 (/? 无参数时展示) -->
  <HomePage
    v-else-if="!currentDatasetId"
    :documents="documents"
    :datasets="datasets"
    @open="openDocument"
    @open-audit="openAuditDashboard"
    @open-changes="openChangesDashboard"
    @reload="loadManifest"
  />

  <!-- 3-Column Linked Review Workbench: Left [文档原页/答案页] | Center [录入列表+操作] | Right [章节树] -->
  <div v-else class="topic-list">
    <!-- Top FilterHeader -->
    <div class="filter-header">
      <div class="fh-top">
        <div class="fh-title">
          <el-button size="small" plain @click="goHome">← 返回首页</el-button>
          <strong>题库录题核对台</strong>
          <el-select v-model="currentDatasetId" size="small" style="width: 300px" @change="() => switchDataset(true)">
            <el-option v-for="d in datasets" :key="d.id" :label="d.label" :value="d.id" />
          </el-select>
          <span class="fh-tip">提示：点击题干联动题目文档，点击「参考答案」联动答案文档，点击「题目解析」联动解析文档</span>
        </div>
        <div class="fh-actions">
          <el-button @click="toggleDocPane">{{ showDocPane ? '收起左栏文档' : '展开左栏文档' }}</el-button>
          <el-button @click="batchApprovePage">本页全部通过</el-button>
          <el-button type="primary" @click="exportMcpJson">{{ sourceMeta.quality_gate?.ready_for_sync === false ? '导出草稿 JSON' : '导出 MCP JSON' }}</el-button>
          <el-button type="danger" plain @click="resetLocal">重置本地修改</el-button>
        </div>
      </div>

      <!-- Clickable stats bar -->
      <div class="stats-row">
        <div class="stat-pill" :class="{ active: fRisk === 'all' && fStatus === 'all' }" @click="quickFilter('all', 'all')">
          全部 <strong>{{ items.length }}</strong>
        </div>
        <div class="stat-pill ok" :class="{ active: fStatus === 'approved' }" @click="quickFilter('all', 'approved')">
          已通过 <strong>{{ stats.approved }}</strong>
        </div>
        <div class="stat-pill warn" :class="{ active: fRisk === 'flagged' }" @click="quickFilter('flagged', 'all')">
          待确认/异常 <strong>{{ stats.flagged }}</strong>
        </div>
        <div class="stat-pill" :class="{ active: fRisk === 'fig' }" @click="quickFilter('fig', 'all')">
          含图题 <strong>{{ stats.fig }}</strong>
        </div>
        <div class="stat-pill err" :class="{ active: fRisk === 'dup' }" @click="quickFilter('dup', 'all')">
          查重命中 <strong>{{ stats.dup }}</strong>
        </div>
        <div class="stat-pill" :class="{ active: fStatus === 'needs_edit' }" @click="quickFilter('all', 'needs_edit')">
          需修改 <strong>{{ stats.needsEdit }}</strong>
        </div>
        <div class="stat-pill" :class="{ active: fStatus === 'skipped' }" @click="quickFilter('all', 'skipped')">
          已跳过 <strong>{{ stats.skipped }}</strong>
        </div>
      </div>

      <!-- Filter controls -->
      <div class="filter-bar">
        <el-select v-model="fType" style="width: 130px" placeholder="题型">
          <el-option label="全部题型" value="all" />
          <el-option label="结构题" value="structured" />
          <el-option label="简答题" value="short_answer" />
          <el-option label="单选题" value="single_choice" />
          <el-option label="多选题" value="multiple_choice" />
        </el-select>
        <el-select v-model="fRisk" style="width: 140px" placeholder="风险筛选">
          <el-option label="全部风险" value="all" />
          <el-option label="仅待确认/异常" value="flagged" />
          <el-option label="仅含图题" value="fig" />
          <el-option label="仅查重命中" value="dup" />
        </el-select>
        <el-select v-model="fStatus" style="width: 130px" placeholder="审核状态">
          <el-option label="全部状态" value="all" />
          <el-option label="待审核" value="pending" />
          <el-option label="已通过" value="approved" />
          <el-option label="需修改" value="needs_edit" />
          <el-option label="已跳过" value="skipped" />
        </el-select>
        <el-input v-model="fSearch" clearable style="width: 310px" placeholder="搜索线上ID、本地ID、题号、标题、题干或答案..." />
        <span class="shown-count">共筛选出 {{ filteredItems.length }} 题</span>
      </div>
    </div>

    <div ref="workspaceRef" class="topic-list-main">
      <!-- 1. Left Column: Document Pane (Original Question Page / Answer Page) -->
      <div v-if="showDocPane" class="doc-pane-shell" :style="{ width: `${docPaneWidthPx}px` }">
        <DocumentPane
          :active-item="activeItem"
          :mode="docMode"
          :current-page="docPage"
          :pages-base-url="activePagesBaseUrl"
          :total-pages="totalPages"
          :answer-pages="activeChapterAnswerPages"
          @set-mode="setDocMode"
          @set-page="setDocPage"
          @open-modal="openCurrentDocModal"
        />
      </div>

      <!-- Resizable splitter handle -->
      <div
        v-if="showDocPane"
        class="pane-splitter"
        title="左右拖拽调整文档对照栏宽度"
        @mousedown="startResize"
      />

      <!-- 2. Center Column: Questions List + Inline Authoring & Operations -->
      <main class="topic-list-wrapper">
        <div v-if="loading" class="loading-box">正在加载题目数据...</div>
        <template v-else>
          <div ref="centerListRef" class="topic-list-container">
            <TopicCard
              v-for="(item, idx) in pagedItems"
              :key="item.id"
              :item="item"
              :order="(page - 1) * pageSize + Number(idx) + 1"
              :is-active="activeItemId === item.id"
              :active-mode="docMode"
              @edit="openEdit"
              @view-page="openPageModal"
              @focus-question="focusQuestion"
              @focus-answer="focusAnswer"
              @focus-analysis="focusAnalysis"
              @set-status="handleSetStatus"
              @save-inline="handleSaveEdit"
            />
            <el-empty v-if="!pagedItems.length" description="当前筛选条件下没有题目" />
          </div>
          <div class="topic-list-pagination">
            <el-pagination
              v-model:current-page="page"
              v-model:page-size="pageSize"
              :total="filteredItems.length"
              :page-sizes="[10, 20, 50, 100]"
              size="small"
              background
              layout="total, sizes, prev, pager, next, jumper"
            />
          </div>
        </template>
      </main>

      <!-- 3. Right Column: Chapter / Section Tree -->
      <aside ref="treeAsideRef" class="search-tree-right">
        <div class="tree-title">
          <div class="tree-subject">章节目录 · {{ sourceMeta.subject?.name || '必修数学' }}</div>
          <div class="tree-version">{{ sourceMeta.chapter_version || sourceMeta.chapter || '当前教材' }}</div>
        </div>
        <div
          class="tree-item"
          :class="{ active: fChapter === 'all' && fSectionKey === 'all' }"
          @click="selectAll"
        >
          <span>全部章节</span>
          <span class="cnt">{{ items.length }}</span>
        </div>
        <div v-for="ch in chapterTree" :key="ch.name" class="tree-chapter-group">
          <div
            class="tree-item tree-chapter"
            :class="{ active: fChapter === ch.name && fSectionKey === 'all' }"
            @click="selectChapter(ch.name)"
          >
            <span class="chapter-left">
              <span class="caret" @click.stop="toggleChapter(ch.name)">
                {{ expandedChapters[ch.name] ? '▾' : '▸' }}
              </span>
              <span class="node-label" :title="ch.name">{{ ch.name }}</span>
            </span>
            <span class="cnt">{{ ch.count }}</span>
          </div>
          <div v-if="expandedChapters[ch.name]" class="tree-children">
            <div
              v-for="sec in ch.children"
              :key="`${ch.name}::${sec.name}`"
              class="tree-item tree-section"
              :class="{ active: fSectionKey === `${ch.name}::${sec.name}` }"
              @click="selectSection(ch.name, sec.name)"
            >
              <span class="node-label" :title="sec.name">{{ sec.name }}</span>
              <span class="cnt">{{ sec.count }}</span>
            </div>
          </div>
        </div>
      </aside>
    </div>

    <!-- Fullscreen Zoom Page Modal -->
    <el-dialog v-model="pageModalOpen" :title="pageModalTitle" width="960px" top="3vh">
      <div style="text-align: center; background: #e5e7eb; padding: 12px; max-height: 82vh; overflow: auto">
        <img v-if="pageModalSrc" :src="pageModalSrc" style="max-width: 100%; height: auto" />
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import TopicCard from './components/TopicCard.vue'
import QuestionEditor from './components/QuestionEditor.vue'
import DocumentPane from './components/DocumentPane.vue'
import HomePage from './components/HomePage.vue'
import AuditDashboard from './components/AuditDashboard.vue'
import ChangesDashboard from './components/ChangesDashboard.vue'
import { cleanSubItemForExport } from './utils/structured'

const documents = ref<any[]>([])
const datasets = ref<any[]>([])
const currentView = ref('')
const currentDatasetId = ref('')
const currentDataset = computed(() => datasets.value.find((d) => d.id === currentDatasetId.value))
const storageKey = computed(() => currentDataset.value?.storageKey || 'weixue_review_default')

const loading = ref(true)
const sourceMeta = ref<any>({})
const items = ref<any[]>([])
const editingItem = ref<any | null>(null)

const fChapter = ref('all')
const fSectionKey = ref('all')
const expandedChapters = ref<Record<string, boolean>>({ 'Chapter 1': true })
const fType = ref('all')
const fRisk = ref('all')
const fStatus = ref('all')
const fSearch = ref('')
const page = ref(1)
const pageSize = ref(20)

// 3-column linkage state
const workspaceRef = ref<HTMLElement | null>(null)
const centerListRef = ref<HTMLElement | null>(null)
const treeAsideRef = ref<HTMLElement | null>(null)
const showDocPane = ref(true)
const docPaneWidthPx = ref(480)
const activeItemId = ref('')
const docMode = ref<'question' | 'answer' | 'analysis'>('question')
const docPage = ref(1)

const pageModalOpen = ref(false)
const pageModalTitle = ref('')
const pageModalSrc = ref('')

watch([fChapter, fSectionKey, fType, fRisk, fStatus, fSearch], () => {
  page.value = 1
})

function readRouteFromUrl(): { view: string; doc: string; chapter: string; section: string; q: string } {
  if (typeof window === 'undefined') return { view: '', doc: '', chapter: '', section: '', q: '' }
  const params = new URLSearchParams(window.location.search)
  return {
    view: params.get('view') || '',
    doc: params.get('doc') || '',
    chapter: params.get('chapter') || '',
    section: params.get('section') || '',
    q: params.get('q') || '',
  }
}

function writeRouteToUrl(
  next: { view?: string; doc: string; chapter?: string; section?: string; q?: string },
  push = true
) {
  if (typeof window === 'undefined') return
  const url = new URL(window.location.href)
  if (next.view) {
    url.searchParams.set('view', next.view)
    url.searchParams.delete('doc')
    url.searchParams.delete('chapter')
    url.searchParams.delete('section')
    url.searchParams.delete('q')
  } else {
    url.searchParams.delete('view')
    if (next.doc) url.searchParams.set('doc', next.doc)
    else url.searchParams.delete('doc')

    if (next.doc && next.chapter && next.chapter !== 'all') {
      url.searchParams.set('chapter', next.chapter)
    } else {
      url.searchParams.delete('chapter')
    }

    if (next.doc && next.section && next.section !== 'all') {
      url.searchParams.set('section', next.section)
    } else {
      url.searchParams.delete('section')
    }

    if (next.doc && next.q && next.q.trim()) {
      url.searchParams.set('q', next.q.trim())
    } else {
      url.searchParams.delete('q')
    }
  }

  const targetHref = url.toString()
  if (targetHref === window.location.href) return
  const state = {
    view: next.view || '',
    doc: next.doc || '',
    chapter: next.chapter && next.chapter !== 'all' ? next.chapter : '',
    section: next.section && next.section !== 'all' ? next.section : '',
    q: next.q && next.q.trim() ? next.q.trim() : '',
  }
  if (push) window.history.pushState(state, '', targetHref)
  else window.history.replaceState(state, '', targetHref)
}

function scrollActiveTreeNodeIntoView() {
  nextTick(() => {
    const el = treeAsideRef.value?.querySelector('.tree-item.active') as HTMLElement | null
    if (el) {
      el.scrollIntoView({ block: 'nearest' })
    }
  })
}

function applyChapterSelectionFromUrl(route?: { chapter?: string; section?: string }) {
  const { chapter, section } = route ?? readRouteFromUrl()
  const tree = chapterTree.value

  if (chapter) {
    const ch = tree.find((c) => c.name === chapter)
    if (ch) {
      expandedChapters.value[ch.name] = true
      if (section) {
        const sec = ch.children.find((s) => s.name === section)
        if (sec) {
          fChapter.value = ch.name
          fSectionKey.value = `${ch.name}::${sec.name}`
          page.value = 1
          scrollActiveTreeNodeIntoView()
          return
        }
      }
      fChapter.value = ch.name
      fSectionKey.value = 'all'
      page.value = 1
      scrollActiveTreeNodeIntoView()
      return
    }
  }

  if (section) {
    for (const ch of tree) {
      const sec = ch.children.find((s) => s.name === section)
      if (sec) {
        expandedChapters.value[ch.name] = true
        fChapter.value = ch.name
        fSectionKey.value = `${ch.name}::${sec.name}`
        page.value = 1
        scrollActiveTreeNodeIntoView()
        return
      }
    }
  }

  fChapter.value = 'all'
  fSectionKey.value = 'all'
  page.value = 1
}

async function loadManifest() {
  try {
    const mResp = await fetch(`/workspaces/manifest.json?t=${Date.now()}`)
    const manifest = await mResp.json()
    documents.value = manifest.documents || []
    datasets.value = manifest.datasets || []
  } catch {
    documents.value = []
    datasets.value = []
  }
}

async function syncRouteFromUrl() {
  const route = readRouteFromUrl()
  editingItem.value = null
  if (route.view === 'audit-0115' || route.view === 'changes-0115') {
    currentView.value = route.view
    currentDatasetId.value = ''
    loading.value = false
    return
  }
  currentView.value = ''
  if (route.doc && datasets.value.some((d) => d.id === route.doc)) {
    const sameDataset = currentDatasetId.value === route.doc && items.value.length > 0 && !loading.value
    currentDatasetId.value = route.doc
    if (sameDataset) {
      applyChapterSelectionFromUrl(route)
      fSearch.value = route.q || ''
      initActiveFromItems()
    } else {
      await switchDataset(false, true, route.q || '')
    }
  } else {
    currentDatasetId.value = ''
    loading.value = false
  }
}

async function openDocument(datasetId: string, query = '') {
  if (!datasets.value.some((d) => d.id === datasetId)) return
  currentView.value = ''
  currentDatasetId.value = datasetId
  writeRouteToUrl({ doc: datasetId, q: query || undefined }, true)
  await switchDataset(false, false, query)
}

function openAuditDashboard() {
  editingItem.value = null
  currentDatasetId.value = ''
  currentView.value = 'audit-0115'
  writeRouteToUrl({ view: 'audit-0115', doc: '' }, true)
}

function openChangesDashboard() {
  editingItem.value = null
  currentDatasetId.value = ''
  currentView.value = 'changes-0115'
  writeRouteToUrl({ view: 'changes-0115', doc: '' }, true)
}

function goHome() {
  editingItem.value = null
  currentView.value = ''
  currentDatasetId.value = ''
  writeRouteToUrl({ doc: '' }, true)
}

onMounted(async () => {
  if (typeof window !== 'undefined') {
    docPaneWidthPx.value = Math.max(360, Math.min(600, Math.round(window.innerWidth * 0.34)))
    window.addEventListener('popstate', syncRouteFromUrl)
  }
  await loadManifest()
  await syncRouteFromUrl()
})

onBeforeUnmount(() => {
  if (typeof window !== 'undefined') {
    window.removeEventListener('popstate', syncRouteFromUrl)
  }
})

async function switchDataset(updateUrl = true, preserveUrlChapter = false, initialQuery = '') {
  if (updateUrl && currentDatasetId.value) {
    writeRouteToUrl({ doc: currentDatasetId.value, q: initialQuery || undefined }, false)
  }
  fChapter.value = 'all'
  fSectionKey.value = 'all'
  fType.value = 'all'
  fRisk.value = 'all'
  fStatus.value = 'all'
  fSearch.value = initialQuery
  page.value = 1
  await loadCurrentDataset(preserveUrlChapter)
}

function initActiveFromItems() {
  const first = filteredItems.value[0] || items.value[0]
  if (first) {
    activeItemId.value = first.id
    docMode.value = 'question'
    docPage.value = first._meta?.page || first._meta?.question_doc?.start_page || 0
  } else {
    activeItemId.value = ''
    docPage.value = 1
  }
}

async function loadCurrentDataset(preserveUrlChapter = false) {
  if (!currentDataset.value) return
  loading.value = true
  const resp = await fetch(`${currentDataset.value.itemsUrl}?t=${Date.now()}`)
  const data = await resp.json()
  try {
    const saved = localStorage.getItem(storageKey.value)
    if (saved) {
      const parsed = JSON.parse(saved)
      if (Array.isArray(parsed.items) && parsed.items.length && parsed.build_id && parsed.build_id === data.build_id) {
        const freshOnlineById = new Map<string, any>()
        for (const it of data.items || []) {
          if (it?._meta?.online_id != null) {
            freshOnlineById.set(it.id, it._meta)
          }
        }
        if (freshOnlineById.size) {
          for (const it of parsed.items) {
            const fm = freshOnlineById.get(it.id)
            if (fm) {
              it._meta = it._meta || {}
              it._meta.online_id = fm.online_id
              if (fm.online_cv_id != null) it._meta.online_cv_id = fm.online_cv_id
              if (fm.online_chapter_id != null) it._meta.online_chapter_id = fm.online_chapter_id
            }
          }
        }
        sourceMeta.value = { ...(parsed.meta || {}), quality_gate: data.quality_gate, online_sync: data.online_sync }
        items.value = parsed.items
        if (preserveUrlChapter) applyChapterSelectionFromUrl()
        else {
          fChapter.value = 'all'
          fSectionKey.value = 'all'
        }
        loading.value = false
        initActiveFromItems()
        return
      }
    }
  } catch {}
  sourceMeta.value = {
    source_pdf: data.source_pdf,
    subject: data.subject,
    chapter: data.chapter,
    chapter_version: data.chapter_version,
    chapter_tree: data.chapter_tree,
    tag_tree: data.tag_tree,
    total_pages: data.total_pages,
    pages_base_url: data.pages_base_url,
    chapter_answer_pages: data.chapter_answer_pages,
    answer_page_index: data.answer_page_index,
    build_id: data.build_id,
    quality_gate: data.quality_gate,
  }
  items.value = data.items || []
  if (preserveUrlChapter) applyChapterSelectionFromUrl()
  else {
    fChapter.value = 'all'
    fSectionKey.value = 'all'
  }
  loading.value = false
  initActiveFromItems()
}

async function loadFresh() {
  if (!currentDataset.value) return
  loading.value = true
  const resp = await fetch(`${currentDataset.value.itemsUrl}?t=${Date.now()}`)
  const data = await resp.json()
  sourceMeta.value = {
    source_pdf: data.source_pdf,
    subject: data.subject,
    chapter: data.chapter,
    chapter_version: data.chapter_version,
    chapter_tree: data.chapter_tree,
    tag_tree: data.tag_tree,
    total_pages: data.total_pages,
    pages_base_url: data.pages_base_url,
    chapter_answer_pages: data.chapter_answer_pages,
    answer_page_index: data.answer_page_index,
    build_id: data.build_id,
    quality_gate: data.quality_gate,
  }
  items.value = data.items || []
  applyChapterSelectionFromUrl()
  loading.value = false
  initActiveFromItems()
}

function persist() {
  try {
    localStorage.setItem(storageKey.value, JSON.stringify({ build_id: sourceMeta.value.build_id, meta: sourceMeta.value, items: items.value }))
  } catch (e) {
    console.warn('localStorage save failed', e)
  }
}

const chapterTree = computed(() => {
  const chapters = new Map<string, { name: string; count: number; sections: Map<string, number> }>()
  for (const it of items.value) {
    const m = it._meta || {}
    const chName = m.chapter_name || sourceMeta.value.chapter || '未分章'
    const secName = m.section_name || m.node_name || '未分组'
    let ch = chapters.get(chName)
    if (!ch) {
      ch = { name: chName, count: 0, sections: new Map() }
      chapters.set(chName, ch)
    }
    ch.count += 1
    ch.sections.set(secName, (ch.sections.get(secName) || 0) + 1)
  }
  return Array.from(chapters.values()).map((ch) => ({
    name: ch.name,
    count: ch.count,
    children: Array.from(ch.sections.entries()).map(([name, count]) => ({ name, count })),
  }))
})

function toggleChapter(name: string) {
  expandedChapters.value[name] = !expandedChapters.value[name]
}

function selectAll() {
  fChapter.value = 'all'
  fSectionKey.value = 'all'
  page.value = 1
  writeRouteToUrl({ doc: currentDatasetId.value }, true)
}

function selectChapter(name: string) {
  fChapter.value = name
  fSectionKey.value = 'all'
  expandedChapters.value[name] = true
  page.value = 1
  writeRouteToUrl({ doc: currentDatasetId.value, chapter: name }, true)
}

function selectSection(chName: string, secName: string) {
  fChapter.value = chName
  fSectionKey.value = `${chName}::${secName}`
  expandedChapters.value[chName] = true
  page.value = 1
  writeRouteToUrl({ doc: currentDatasetId.value, chapter: chName, section: secName }, true)
}

// Having a figure is informational; it does not require another review.
function hasReviewIssue(item: any) {
  return (item._meta?.flags || []).some((flag: string) => flag !== 'HAS_FIGURE')
}

const stats = computed(() => {
  const arr = items.value
  return {
    approved: arr.filter((i) => i._meta?.status === 'approved').length,
    needsEdit: arr.filter((i) => i._meta?.status === 'needs_edit').length,
    skipped: arr.filter((i) => i._meta?.status === 'skipped').length,
    flagged: arr.filter(hasReviewIssue).length,
    fig: arr.filter((i) => Boolean(i._meta?.figure)).length,
    dup: arr.filter((i) => Boolean(i._meta?.dedup?.is_duplicated)).length,
  }
})

const filteredItems = computed(() => {
  const kw = fSearch.value.trim().toLowerCase()
  return items.value.filter((it) => {
    const m = it._meta || {}
    const chName = m.chapter_name || sourceMeta.value.chapter || '未分章'
    const secName = m.section_name || m.node_name || '未分组'
    if (fChapter.value !== 'all' && chName !== fChapter.value) return false
    if (fSectionKey.value !== 'all' && `${chName}::${secName}` !== fSectionKey.value) return false
    if (fType.value !== 'all' && it.type !== fType.value) return false
    if (fRisk.value === 'flagged' && !hasReviewIssue(it)) return false
    if (fRisk.value === 'fig' && !m.figure) return false
    if (fRisk.value === 'dup' && !m.dedup?.is_duplicated) return false
    if (fStatus.value !== 'all' && m.status !== fStatus.value) return false
    if (kw) {
      const subs = it.exercise?.item_list || []
      const subsText = subs.map((s: any) => `${s.label || ''} ${s.plain_text || ''} ${JSON.stringify(s.answer || '')}`).join(' ')
      const hay = `${it.id} ${m.online_id || ''} ${m.online_cv_id || ''} ${m.seq} ${m.node_name} ${it.exercise?.title || ''} ${subsText}`.toLowerCase()
      if (!hay.includes(kw)) return false
    }
    return true
  })
})

const pagedItems = computed(() => {
  const start = (page.value - 1) * pageSize.value
  return filteredItems.value.slice(start, start + pageSize.value)
})

watch(
  pagedItems,
  (list) => {
    if (centerListRef.value) centerListRef.value.scrollTop = 0
    if (!list.length) return
    if (!list.some((x) => x.id === activeItemId.value)) {
      const first = list[0]
      activeItemId.value = first.id
      docMode.value = 'question'
      docPage.value = first._meta?.page || first._meta?.question_doc?.start_page || 0
    }
  },
  { flush: 'post' }
)

const activeItem = computed(() => items.value.find((x) => x.id === activeItemId.value) || null)

const activeChapterAnswerPages = computed<number[]>(() => {
  const it = activeItem.value
  if (!it) return []
  const direct = it._meta?.chapter_answer_pages
  if (Array.isArray(direct) && direct.length) return direct
  if (Array.isArray(sourceMeta.value?.chapter_answer_pages) && sourceMeta.value.chapter_answer_pages.length) {
    return sourceMeta.value.chapter_answer_pages
  }
  const treeMatch = (sourceMeta.value?.chapter_tree || []).find((c: any) => c.name === it._meta?.chapter_name)
  if (Array.isArray(treeMatch?.answer_pages) && treeMatch.answer_pages.length) return treeMatch.answer_pages
  return it._meta?.answer_page ? [it._meta.answer_page] : []
})

const activePagesBaseUrl = computed(() => {
  return (
    activeItem.value?._meta?.page_base ||
    sourceMeta.value?.pages_base_url ||
    currentDataset.value?.pagesBaseUrl ||
    '/workspaces/1A/pages_3x'
  )
})

const totalPages = computed(() =>
  Number(activeItem.value?._meta?.total_pages ?? sourceMeta.value?.total_pages ?? currentDataset.value?.totalPages ?? 0)
)

function focusQuestion(item: any) {
  showDocPane.value = true
  activeItemId.value = item.id
  docMode.value = 'question'
  docPage.value = Number(item._meta?.page || item._meta?.question_doc?.start_page || 0)
}

function focusAnswer(item: any) {
  showDocPane.value = true
  activeItemId.value = item.id
  const chMatch = (sourceMeta.value?.chapter_tree || []).find((c: any) => c.name === item._meta?.chapter_name)
  const fallback =
    item._meta?.chapter_answer_pages?.[0] ||
    item._meta?.answer_doc?.start_page ||
    chMatch?.answer_pages?.[0] ||
    sourceMeta.value?.chapter_answer_pages?.[0] ||
    0
  const ap = Number(item._meta?.answer_page || fallback || 0)
  if (ap > 0) {
    docMode.value = 'answer'
    docPage.value = ap
  } else {
    ElMessage.info('该题暂无绑定答案页码')
  }
}

function focusAnalysis(item: any) {
  showDocPane.value = true
  activeItemId.value = item.id
  const sp = Number(
    item._meta?.analysis_page ||
      item._meta?.analysis_doc?.start_page ||
      item._meta?.answer_page ||
      0
  )
  if (sp > 0) {
    docMode.value = 'analysis'
    docPage.value = sp
  } else {
    ElMessage.info('该题暂无绑定解析文档')
  }
}

function setDocMode(mode: 'question' | 'answer' | 'analysis') {
  if (!activeItem.value) return
  if (mode === 'answer') {
    focusAnswer(activeItem.value)
  } else if (mode === 'analysis') {
    focusAnalysis(activeItem.value)
  } else {
    focusQuestion(activeItem.value)
  }
}

function setDocPage(p: number) {
  docPage.value = p
}

function toggleDocPane() {
  showDocPane.value = !showDocPane.value
}

function openCurrentDocModal() {
  if (!docPage.value) return
  const modeTxt = docMode.value === 'answer' ? '答案文档' : docMode.value === 'analysis' ? '解析文档' : '题目文档'
  pageModalTitle.value = `${activeItem.value?.exercise?.title || '文档对照'} — ${modeTxt} 第 ${docPage.value} 页`
  pageModalSrc.value = `${activePagesBaseUrl.value}/p${String(docPage.value).padStart(3, '0')}.png`
  pageModalOpen.value = true
}

let resizing = false
function startResize(e: MouseEvent) {
  resizing = true
  e.preventDefault()
  window.addEventListener('mousemove', onResizeMove)
  window.addEventListener('mouseup', stopResize)
}
function onResizeMove(e: MouseEvent) {
  if (!resizing || !workspaceRef.value) return
  const rect = workspaceRef.value.getBoundingClientRect()
  const next = Math.round(e.clientX - rect.left)
  const maxW = Math.max(420, Math.round(rect.width * 0.6))
  docPaneWidthPx.value = Math.max(320, Math.min(maxW, next))
}
function stopResize() {
  resizing = false
  window.removeEventListener('mousemove', onResizeMove)
  window.removeEventListener('mouseup', stopResize)
}
onBeforeUnmount(stopResize)

function quickFilter(risk: string, status: string) {
  fRisk.value = risk
  fStatus.value = status
  page.value = 1
}

function openEdit(item: any) {
  editingItem.value = item
}

function handleSaveEdit(updated: any, goNext?: boolean) {
  const idx = items.value.findIndex((x) => x.id === updated.id)
  if (idx !== -1) {
    items.value[idx] = updated
    persist()
    ElMessage.success('已保存修改')
  }
  if (goNext) {
    const fidx = filteredItems.value.findIndex((x) => x.id === updated.id)
    if (fidx !== -1 && fidx + 1 < filteredItems.value.length) {
      editingItem.value = filteredItems.value[fidx + 1]
      return
    }
    ElMessage.info('已是当前筛选的最后一题')
  }
  editingItem.value = null
}

function handleSetStatus(id: string, status: string) {
  const target = items.value.find((x) => x.id === id)
  if (target) {
    if (status === 'approved' && target._meta?.source_ready === false) {
      ElMessage.warning('原页尚未生成，不能标记为核对通过')
      return
    }
    target._meta.status = target._meta.status === status ? 'pending' : status
    persist()
  }
}

function batchApprovePage() {
  if (pagedItems.value.some((it) => it._meta?.source_ready === false)) {
    ElMessage.warning('本页含原页尚未生成的题目，不能批量通过')
    return
  }
  for (const it of pagedItems.value) {
    it._meta.status = 'approved'
  }
  persist()
  ElMessage.success(`已将本页 ${pagedItems.value.length} 题标记为「通过」`)
}

function openPageModal(item: any) {
  const pno = item._meta?.page
  const base = item._meta?.page_base || currentDataset.value?.pagesBaseUrl || '/workspaces/1A/pages_3x'
  pageModalTitle.value = `${item.exercise?.title || item.id} — 原书第 ${pno} 页`
  pageModalSrc.value = `${base}/p${String(pno).padStart(3, '0')}.png`
  pageModalOpen.value = true
}

function exportMcpJson() {
  const isDraft = sourceMeta.value.quality_gate?.ready_for_sync === false
  const active = items.value.filter((i) => i._meta?.status !== 'skipped')
  const out = {
    schema_target: 'weixue-question-bank-线上 / question_import_submit',
    exported_at: new Date().toISOString(),
    ...sourceMeta.value,
    summary: {
      total: items.value.length,
      active_for_import: active.length,
      ...stats.value,
    },
    list: active.map((it) => ({
      type: it.type,
      content: it.content || [],
      ...(it.instruction_json ? { instruction_json: it.instruction_json } : {}),
      ...(it.instruction_text ? { instruction_text: it.instruction_text } : {}),
      ...(it.material_title ? { material_title: it.material_title } : {}),
      exercise: {
        ...it.exercise,
        item_list: (it.exercise?.item_list || []).map(cleanSubItemForExport),
      },
    })),
  }
  const blob = new Blob([JSON.stringify(out, null, 2)], { type: 'application/json;charset=utf-8' })
  const a = document.createElement('a')
  a.href = URL.createObjectURL(blob)
  a.download = `${currentDatasetId.value || 'book'}_mcp_import_${isDraft ? 'draft' : 'reviewed'}.json`
  a.click()
  ElMessage.success(isDraft ? `已导出 ${active.length} 条草稿，尚未完成验收` : `已导出 ${active.length} 条严格 MCP 结构记录`)
}

async function resetLocal() {
  try {
    await ElMessageBox.confirm('确定清空浏览器本地修改并重新加载初始数据吗？', '提示', { type: 'warning' })
    localStorage.removeItem(storageKey.value)
    await loadFresh()
    ElMessage.success('已恢复初始数据')
  } catch {}
}
</script>

<style scoped>
.topic-list {
  display: flex;
  flex-direction: column;
  height: 100vh;
}
.filter-header {
  background: #fff;
  border-bottom: 1px solid #e5e7eb;
  padding: 10px 18px;
  flex-shrink: 0;
}
.fh-top {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 10px;
  margin-bottom: 8px;
}
.fh-title {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px;
  font-size: 16px;
}
.fh-tip {
  font-size: 12px;
  color: #6b7280;
  font-weight: 400;
}
.fh-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}
.stats-row {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 8px;
}
.stat-pill {
  padding: 3px 11px;
  border-radius: 999px;
  background: #f3f4f6;
  border: 1px solid #e5e7eb;
  font-size: 12.5px;
  cursor: pointer;
  transition: all 0.15s;
}
.stat-pill:hover {
  border-color: #93c5fd;
}
.stat-pill.active {
  background: #eff6ff;
  border-color: #3b82f6;
  color: #1d4ed8;
}
.stat-pill.ok strong {
  color: #16a34a;
}
.stat-pill.warn strong {
  color: #d97706;
}
.stat-pill.err strong {
  color: #dc2626;
}
.filter-bar {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  align-items: center;
}
.shown-count {
  margin-left: auto;
  font-size: 12.5px;
  color: #6b7280;
}

.topic-list-main {
  flex: 1;
  min-height: 0;
  display: flex;
  overflow: hidden;
}
.doc-pane-shell {
  flex-shrink: 0;
  height: 100%;
  min-width: 300px;
  max-width: 65%;
  overflow: hidden;
}
.pane-splitter {
  width: 5px;
  flex-shrink: 0;
  background: #e5e7eb;
  cursor: col-resize;
  transition: background-color 0.15s;
}
.pane-splitter:hover {
  background: #60a5fa;
}
.topic-list-wrapper {
  flex: 1;
  min-width: 340px;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}
.topic-list-container {
  flex: 1;
  overflow-y: auto;
  padding: 0 16px 14px;
}
.topic-list-pagination {
  padding: 10px 16px;
  background: #fff;
  border-top: 1px solid #e5e7eb;
  display: flex;
  justify-content: flex-end;
}
.loading-box {
  padding: 60px;
  text-align: center;
  color: #6b7280;
}

/* Right Chapter Tree Sidebar */
.search-tree-right {
  width: 245px;
  flex-shrink: 0;
  background: #fff;
  border-left: 1px solid #e5e7eb;
  padding: 12px;
  overflow-y: auto;
}
.tree-title {
  font-size: 13px;
  font-weight: 700;
  color: #374151;
  padding: 4px 8px 10px;
  border-bottom: 1px solid #f0f2f5;
  margin-bottom: 6px;
}
.tree-subject {
  font-size: 12px;
  color: #6b7280;
  font-weight: 500;
  margin-bottom: 2px;
}
.tree-version {
  font-size: 13px;
  font-weight: 700;
  color: #1f2937;
  line-height: 1.35;
}
.tree-chapter-group {
  margin-top: 2px;
}
.tree-chapter {
  font-weight: 600;
  color: #1f2937;
}
.chapter-left {
  display: flex;
  align-items: center;
  gap: 4px;
  min-width: 0;
  flex: 1;
}
.caret {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 16px;
  height: 16px;
  flex-shrink: 0;
  color: #6b7280;
  font-size: 11px;
  border-radius: 3px;
}
.caret:hover {
  background: #e5e7eb;
}
.tree-children {
  padding-left: 14px;
}
.tree-section {
  padding: 6px 8px;
  font-size: 12.5px;
  color: #4b5563;
}
.tree-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 7px 9px;
  border-radius: 6px;
  font-size: 13px;
  cursor: pointer;
  margin-bottom: 2px;
}
.tree-item:hover {
  background: #f3f4f6;
}
.tree-item.active {
  background: #ecf5ff;
  color: #409eff;
  font-weight: 600;
}
.node-label {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  padding-right: 6px;
}
.cnt {
  font-size: 11.5px;
  color: #9ca3af;
}
</style>
