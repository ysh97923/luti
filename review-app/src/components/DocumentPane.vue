<template>
  <aside class="doc-pane">
    <div class="doc-pane-header">
      <div class="doc-title-row">
        <div class="doc-heading">
          <span class="doc-heading-title">文档对照</span>
          <el-tag
            v-if="activeItem"
            size="small"
            :type="modeTagType"
            effect="dark"
          >
            {{ modeBadgeText }}
          </el-tag>
        </div>
        <div class="doc-mode-switch" v-if="activeItem">
          <button
            type="button"
            class="mode-btn"
            :class="{ active: mode === 'question' }"
            @click="emit('setMode', 'question')"
          >
            题目文档 ({{ questionPage ? `p.${questionPage}` : '-' }})
          </button>
          <button
            type="button"
            class="mode-btn ans"
            :class="{ active: mode === 'answer' }"
            :disabled="!hasAnswerPage"
            @click="emit('setMode', 'answer')"
          >
            答案文档 ({{ answerPageLabel }})
          </button>
          <button
            type="button"
            class="mode-btn ana"
            :class="{ active: mode === 'analysis' }"
            :disabled="!hasAnalysisPage"
            @click="emit('setMode', 'analysis')"
          >
            解析文档 ({{ analysisPageLabel }})
          </button>
        </div>
      </div>

      <div v-if="activeItem" class="doc-linked-item" :title="activeDocBanner">
        <span class="linked-badge" :class="modeBadgeClass">
          {{ modeLinkedLabel }}
        </span>
        <span class="linked-title">{{ activeDocBanner }}</span>
        <span v-if="docPageCount > 0" class="doc-range-chip">
          共 {{ docPageCount }} 页 · 虚拟加载 {{ visibleSlots.length }} 页
        </span>
      </div>

      <div class="doc-toolbar">
        <div class="nav-group">
          <el-button size="small" :disabled="displayPage <= minNavPage" @click="stepPage(-1)">◀ 上页</el-button>
          <span class="page-jump">
            p.
            <input
              v-model.number="pageInput"
              type="number"
              :min="minNavPage"
              :max="maxNavPage || 999"
              class="page-input"
              @keyup.enter="commitPageInput"
              @blur="commitPageInput"
            />
            <span v-if="activeDocRange" class="total-p">({{ activeDocRange.start_page }}–{{ activeDocRange.end_page }})</span>
            <span v-else-if="totalPages" class="total-p">/ {{ totalPages }}</span>
          </span>
          <el-button size="small" :disabled="maxNavPage > 0 && displayPage >= maxNavPage" @click="stepPage(1)">
            下页 ▶
          </el-button>
        </div>
        <div class="zoom-group">
          <el-button size="small" @click="adjustZoom(-15)">-</el-button>
          <span class="zoom-val">{{ zoomMode === 'fit' ? '适宽' : `${zoom}%` }}</span>
          <el-button size="small" @click="adjustZoom(15)">+</el-button>
          <el-button size="small" :type="zoomMode === 'fit' ? 'primary' : 'default'" plain @click="resetFit">
            适宽
          </el-button>
          <el-button size="small" link type="primary" @click="emit('openModal')">放大</el-button>
        </div>
      </div>
    </div>

    <!-- True Virtualized Vertical Scroll Container (renders only viewport ± overscan pages) -->
    <div ref="scrollBodyRef" class="doc-pane-body" @scroll.passive="onScroll">
      <div v-if="onDemandLoading" class="doc-empty">
        <div class="doc-ondemand-msg">正在按需渲染原文档「{{ activeDocBanner }}」...（首次约 1 秒，渲染后自动缓存）</div>
      </div>
      <div v-else-if="onDemandError" class="doc-empty">
        <div class="doc-err">按需渲染原文档失败：{{ onDemandError }}</div>
      </div>
      <div v-else-if="!effectivePagesBaseUrl || docPageCount === 0" class="doc-empty">
        <el-empty description="请选择右侧章节或点击中间题目 / 答案 / 解析以对照原文档" />
      </div>

      <div
        v-else
        class="doc-virtual-stage"
        :style="{ height: `${totalStageHeight}px`, width: stageWidthStyle }"
      >
        <div
          v-for="slot in visibleSlots"
          :key="`${effectivePagesBaseUrl}-${slot.pno}`"
          class="doc-page-card"
          :class="{
            'is-target-page': slot.pno === currentPage,
            'is-ans-target': slot.pno === currentPage && mode === 'answer',
            'is-ana-target': slot.pno === currentPage && mode === 'analysis',
          }"
          :style="{
            transform: `translateY(${slot.top}px)`,
            height: `${cardHeight}px`,
            width: `${renderedPageWidth}px`,
          }"
          @click="emit('setPage', slot.pno)"
        >
          <div class="doc-page-ribbon">
            <span class="ribbon-idx">
              第 {{ slot.idx + 1 }} / {{ docPageCount }} 页
              <span class="ribbon-abs">(p.{{ slot.pno }})</span>
            </span>
            <span v-if="slot.pno === currentPage" class="ribbon-target-tag" :class="modeBadgeClass">
              当前联动页
            </span>
          </div>
          <div class="doc-page-img-wrap" :style="{ height: `${imgHeight}px` }">
            <div v-if="!loadedSet.has(slot.src) && !errorSet.has(slot.src)" class="doc-page-skeleton">
              正在按需加载第 {{ slot.pno }} 页...
            </div>
            <img
              v-if="!errorSet.has(slot.src)"
              :src="slot.src"
              loading="lazy"
              decoding="async"
              class="doc-page-img"
              :class="{ 'is-loaded': loadedSet.has(slot.src) }"
              :alt="`Page ${slot.pno}`"
              @load="markLoaded(slot.src)"
              @error="markError(slot.src)"
            />
            <div v-else class="doc-err">未能加载页面图片：{{ slot.src }}</div>
          </div>
        </div>
      </div>
    </div>
  </aside>
</template>

<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'

export type DocMode = 'question' | 'answer' | 'analysis'

interface DocRange {
  label: string
  source_docx?: string
  start_page: number
  end_page: number
}

const props = defineProps<{
  activeItem: any | null
  mode: DocMode
  currentPage: number
  pagesBaseUrl: string
  totalPages: number
  answerPages: number[]
}>()

const emit = defineEmits<{
  (e: 'setMode', mode: DocMode): void
  (e: 'setPage', page: number): void
  (e: 'openModal'): void
}>()

const A4_RATIO = 297 / 210
const RIBBON_H = 29
const PAGE_GAP = 14
const OVERSCAN = 1

const scrollBodyRef = ref<HTMLElement | null>(null)
const viewportWidth = ref(440)
const viewportHeight = ref(720)
const scrollTop = ref(0)

const zoomMode = ref<'fit' | 'custom'>('fit')
const zoom = ref(100)
const pageInput = ref<number>(props.currentPage || 1)
const scrolledPage = ref<number>(props.currentPage || 1)

// Reactive load/error tracking for smooth skeleton fade-in
const loadedSet = ref<Set<string>>(new Set())
const errorSet = ref<Set<string>>(new Set())

// On-demand single-.docx lazy preview cache (used when upfront PDF conversion was skipped!)
const onDemandCache = ref<Record<string, { pagesBaseUrl: string; totalPages: number; label: string }>>({})
const onDemandLoading = ref(false)
const onDemandError = ref('')

let resizeObserver: ResizeObserver | null = null
let programmaticScrollUntil = 0

function measureViewport() {
  const el = scrollBodyRef.value
  if (!el) return
  // Subtract horizontal padding (24px) and tiny scrollbar allowance
  viewportWidth.value = Math.max(240, el.clientWidth - 24)
  viewportHeight.value = Math.max(300, el.clientHeight)
}

onMounted(() => {
  measureViewport()
  if (typeof ResizeObserver !== 'undefined' && scrollBodyRef.value) {
    resizeObserver = new ResizeObserver(() => {
      measureViewport()
    })
    resizeObserver.observe(scrollBodyRef.value)
  }
  scrollToPage(props.currentPage || minNavPage.value, false)
})

onBeforeUnmount(() => {
  if (resizeObserver) {
    resizeObserver.disconnect()
    resizeObserver = null
  }
})

const rawActiveDoc = computed<DocRange | null>(() => {
  const m = props.activeItem?._meta
  if (!m) return null
  if (props.mode === 'question') return m.question_doc || null
  if (props.mode === 'answer') return m.answer_doc || m.analysis_doc || m.question_doc || null
  if (props.mode === 'analysis') return m.analysis_doc || m.answer_doc || null
  return null
})

const needsOnDemandRender = computed(() => {
  const d = rawActiveDoc.value
  return Boolean(d && d.source_docx && (!d.start_page || d.end_page < d.start_page))
})

const activeOnDemandMeta = computed(() => {
  const rel = rawActiveDoc.value?.source_docx
  return rel ? onDemandCache.value[rel] || null : null
})

watch(
  () => [needsOnDemandRender.value, rawActiveDoc.value?.source_docx],
  async ([need, rel]) => {
    onDemandError.value = ''
    if (!need || !rel || typeof rel !== 'string') {
      onDemandLoading.value = false
      return
    }
    if (onDemandCache.value[rel]) {
      onDemandLoading.value = false
      return
    }
    onDemandLoading.value = true
    try {
      const resp = await fetch(`/api/docx-preview?rel=${encodeURIComponent(rel)}`)
      const data = await resp.json()
      if (!resp.ok || data.error) throw new Error(data.error || `HTTP ${resp.status}`)
      onDemandCache.value = { ...onDemandCache.value, [rel]: data }
    } catch (e: any) {
      onDemandError.value = String(e?.message || e)
    } finally {
      onDemandLoading.value = false
    }
  },
  { immediate: true }
)

const activeDocRange = computed<DocRange | null>(() => {
  const doc = rawActiveDoc.value
  if (!doc) return null
  if (Number(doc.start_page) > 0 && Number(doc.end_page) >= Number(doc.start_page)) {
    return doc
  }
  if (activeOnDemandMeta.value && activeOnDemandMeta.value.totalPages > 0) {
    return {
      label: doc.label || activeOnDemandMeta.value.label,
      source_docx: doc.source_docx,
      start_page: 1,
      end_page: activeOnDemandMeta.value.totalPages,
    }
  }
  return null
})

const effectivePagesBaseUrl = computed(() => {
  if (needsOnDemandRender.value && activeOnDemandMeta.value) {
    return activeOnDemandMeta.value.pagesBaseUrl
  }
  return props.pagesBaseUrl
})

const minNavPage = computed(() => (activeDocRange.value ? Number(activeDocRange.value.start_page) : 1))
const maxNavPage = computed(() => {
  if (activeDocRange.value) return Number(activeDocRange.value.end_page)
  if (props.totalPages > 0) return props.totalPages
  return Math.max(props.currentPage || 0, 1)
})

const docPageCount = computed(() => {
  if (!effectivePagesBaseUrl.value) return 0
  const count = maxNavPage.value - minNavPage.value + 1
  return count > 0 ? count : 0
})

const renderedPageWidth = computed(() => {
  if (zoomMode.value === 'fit') return viewportWidth.value
  return Math.round((viewportWidth.value * zoom.value) / 100)
})

const stageWidthStyle = computed(() =>
  zoomMode.value === 'fit' ? '100%' : `${renderedPageWidth.value}px`
)

const imgHeight = computed(() => Math.round(renderedPageWidth.value * A4_RATIO))
const cardHeight = computed(() => imgHeight.value + RIBBON_H)
const stride = computed(() => cardHeight.value + PAGE_GAP)
const totalStageHeight = computed(() =>
  docPageCount.value > 0 ? docPageCount.value * stride.value - PAGE_GAP : 0
)

function pageSrc(pno: number) {
  return `${effectivePagesBaseUrl.value}/p${String(pno).padStart(3, '0')}.png`
}

// Compute ONLY the pages currently in viewport ± OVERSCAN
const visibleSlots = computed(() => {
  const count = docPageCount.value
  if (count === 0) return []
  const st = stride.value
  const firstIdx = Math.max(0, Math.floor(scrollTop.value / st) - OVERSCAN)
  const lastIdx = Math.min(count - 1, Math.ceil((scrollTop.value + viewportHeight.value) / st) + OVERSCAN)
  const startP = minNavPage.value
  const out: Array<{ idx: number; pno: number; top: number; src: string }> = []
  for (let i = firstIdx; i <= lastIdx; i++) {
    const pno = startP + i
    out.push({
      idx: i,
      pno,
      top: i * st,
      src: pageSrc(pno),
    })
  }
  return out
})

const displayPage = computed(() => scrolledPage.value || props.currentPage || minNavPage.value)

function onScroll() {
  const el = scrollBodyRef.value
  if (!el) return
  scrollTop.value = el.scrollTop
  if (Date.now() < programmaticScrollUntil) return
  const idx = Math.max(0, Math.min(docPageCount.value - 1, Math.round(el.scrollTop / stride.value)))
  const pno = minNavPage.value + idx
  if (pno !== scrolledPage.value) {
    scrolledPage.value = pno
    pageInput.value = pno
  }
}

function scrollToPage(pno: number, smooth = true) {
  const el = scrollBodyRef.value
  if (!el || docPageCount.value === 0) return
  const clamped = Math.max(minNavPage.value, Math.min(maxNavPage.value, pno))
  const idx = clamped - minNavPage.value
  const targetTop = idx * stride.value
  scrolledPage.value = clamped
  pageInput.value = clamped
  programmaticScrollUntil = Date.now() + (smooth ? 450 : 120)
  nextTick(() => {
    if (!scrollBodyRef.value) return
    scrollBodyRef.value.scrollTo({
      top: targetTop,
      behavior: smooth ? 'smooth' : 'auto',
    })
    scrollTop.value = targetTop
  })
}

watch(
  () => [props.currentPage, props.mode, props.activeItem?.id, props.pagesBaseUrl, minNavPage.value, maxNavPage.value],
  ([newP], oldVal) => {
    const pno = Number(newP) || minNavPage.value
    const docChanged =
      !oldVal ||
      oldVal[1] !== props.mode ||
      oldVal[3] !== props.pagesBaseUrl ||
      oldVal[4] !== minNavPage.value ||
      oldVal[5] !== maxNavPage.value
    // Instant jump when switching documents so viewport immediately mounts the exact target page
    scrollToPage(pno, !docChanged)
  },
  { flush: 'post' }
)

function markLoaded(src: string) {
  if (!loadedSet.value.has(src)) {
    const next = new Set(loadedSet.value)
    next.add(src)
    loadedSet.value = next
  }
}

function markError(src: string) {
  if (!errorSet.value.has(src)) {
    const next = new Set(errorSet.value)
    next.add(src)
    errorSet.value = next
  }
}

const questionPage = computed(() => props.activeItem?._meta?.page || 0)
const hasAnswerPage = computed(() => Boolean(props.activeItem?._meta?.answer_page || props.answerPages.length))
const hasAnalysisPage = computed(() =>
  Boolean(props.activeItem?._meta?.analysis_page || props.activeItem?._meta?.analysis_doc)
)

const answerPageLabel = computed(() => {
  const ap = props.activeItem?._meta?.answer_page || props.answerPages[0]
  return ap ? `p.${ap}` : '无'
})
const analysisPageLabel = computed(() => {
  const sp = props.activeItem?._meta?.analysis_page || props.activeItem?._meta?.analysis_doc?.start_page
  return sp ? `p.${sp}` : '无'
})

const modeTagType = computed(() => {
  if (props.mode === 'answer') return 'success'
  if (props.mode === 'analysis') return 'warning'
  return 'primary'
})
const modeBadgeClass = computed(() => {
  if (props.mode === 'answer') return 'is-ans'
  if (props.mode === 'analysis') return 'is-ana'
  return 'is-q'
})
const modeBadgeText = computed(() => {
  if (props.mode === 'answer') return `答案文档 · p.${displayPage.value}`
  if (props.mode === 'analysis') return `解析文档 · p.${displayPage.value}`
  return `题目文档 · p.${displayPage.value}`
})
const modeLinkedLabel = computed(() => {
  if (props.mode === 'answer') return '已联动答案'
  if (props.mode === 'analysis') return '已联动解析'
  return '已联动题目'
})
const activeDocBanner = computed(() => {
  if (activeDocRange.value?.label) return activeDocRange.value.label
  return props.activeItem?.exercise?.title || props.activeItem?.id || ''
})

function stepPage(delta: number) {
  const next = Math.max(minNavPage.value, displayPage.value + delta)
  const clamped = maxNavPage.value > 0 ? Math.min(maxNavPage.value, next) : next
  emit('setPage', clamped)
  scrollToPage(clamped, true)
}

function commitPageInput() {
  const n = Number(pageInput.value)
  if (!Number.isFinite(n) || n < minNavPage.value) {
    pageInput.value = displayPage.value
    return
  }
  const clamped = maxNavPage.value > 0 ? Math.min(maxNavPage.value, Math.round(n)) : Math.round(n)
  emit('setPage', clamped)
  scrollToPage(clamped, true)
}

function adjustZoom(delta: number) {
  const keepPage = displayPage.value
  zoomMode.value = 'custom'
  zoom.value = Math.min(250, Math.max(50, zoom.value + delta))
  scrollToPage(keepPage, false)
}

function resetFit() {
  const keepPage = displayPage.value
  zoomMode.value = 'fit'
  zoom.value = 100
  scrollToPage(keepPage, false)
}
</script>

<style scoped>
.doc-pane {
  display: flex;
  flex-direction: column;
  height: 100%;
  min-height: 0;
  background: #f8fafc;
  border-right: 1px solid #e5e7eb;
}
.doc-pane-header {
  background: #fff;
  border-bottom: 1px solid #e5e7eb;
  padding: 10px 12px;
  display: flex;
  flex-direction: column;
  gap: 8px;
  flex-shrink: 0;
}
.doc-title-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  flex-wrap: wrap;
}
.doc-heading {
  display: flex;
  align-items: center;
  gap: 8px;
}
.doc-heading-title {
  font-size: 14px;
  font-weight: 700;
  color: #1f2937;
}
.doc-mode-switch {
  display: inline-flex;
  background: #f1f5f9;
  padding: 2px;
  border-radius: 6px;
  border: 1px solid #e2e8f0;
  gap: 2px;
  flex-wrap: wrap;
}
.mode-btn {
  border: none;
  background: transparent;
  padding: 4px 8px;
  border-radius: 4px;
  font-size: 11.5px;
  font-weight: 600;
  color: #475569;
  cursor: pointer;
  transition: all 0.15s;
}
.mode-btn:hover:not(:disabled) {
  color: #1e293b;
}
.mode-btn:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}
.mode-btn.active {
  background: #2563eb;
  color: #fff;
  box-shadow: 0 1px 2px rgba(37, 99, 235, 0.25);
}
.mode-btn.ans.active {
  background: #16a34a;
  box-shadow: 0 1px 2px rgba(22, 163, 74, 0.25);
}
.mode-btn.ana.active {
  background: #7c3aed;
  box-shadow: 0 1px 2px rgba(124, 58, 237, 0.25);
}
.doc-linked-item {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 5px 8px;
  background: #f8fafc;
  border: 1px solid #e2e8f0;
  border-radius: 5px;
  font-size: 12px;
  min-width: 0;
}
.linked-badge {
  flex-shrink: 0;
  padding: 1px 6px;
  border-radius: 4px;
  font-weight: 700;
  font-size: 11px;
}
.linked-badge.is-q {
  background: #dbeafe;
  color: #1d4ed8;
}
.linked-badge.is-ans {
  background: #dcfce7;
  color: #15803d;
}
.linked-badge.is-ana {
  background: #ede9fe;
  color: #6d28d9;
}
.linked-title {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  color: #334155;
  font-weight: 600;
  flex: 1;
}
.doc-range-chip {
  flex-shrink: 0;
  font-size: 11px;
  color: #4f46e5;
  background: #eef2ff;
  padding: 1px 7px;
  border-radius: 999px;
  font-weight: 600;
}
.doc-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 6px;
  flex-wrap: wrap;
}
.nav-group,
.zoom-group {
  display: flex;
  align-items: center;
  gap: 4px;
}
.page-jump {
  display: inline-flex;
  align-items: center;
  gap: 3px;
  font-size: 12px;
  color: #475569;
  margin: 0 2px;
}
.page-input {
  width: 48px;
  height: 24px;
  border: 1px solid #cbd5e1;
  border-radius: 4px;
  text-align: center;
  font-size: 12px;
  color: #1e293b;
}
.total-p {
  color: #94a3b8;
  font-size: 11.5px;
}
.zoom-val {
  min-width: 36px;
  text-align: center;
  font-size: 12px;
  color: #475569;
}
.doc-pane-body {
  flex: 1;
  min-height: 0;
  overflow: auto;
  background: #e2e8f0;
  padding: 12px;
}
.doc-virtual-stage {
  position: relative;
  margin: 0 auto;
}
.doc-page-card {
  position: absolute;
  left: 0;
  top: 0;
  background: #fff;
  border: 2px solid transparent;
  border-radius: 4px;
  overflow: hidden;
  box-shadow: 0 2px 10px rgba(15, 23, 42, 0.12);
  box-sizing: border-box;
  transition: border-color 0.15s, box-shadow 0.15s;
}
.doc-page-card.is-target-page {
  border-color: #3b82f6;
  box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.18);
}
.doc-page-card.is-ans-target {
  border-color: #16a34a;
  box-shadow: 0 0 0 3px rgba(22, 163, 74, 0.18);
}
.doc-page-card.is-ana-target {
  border-color: #7c3aed;
  box-shadow: 0 0 0 3px rgba(124, 58, 237, 0.18);
}
.doc-page-ribbon {
  height: 27px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 10px;
  background: #f8fafc;
  border-bottom: 1px solid #e2e8f0;
  font-size: 11.5px;
  color: #475569;
  font-weight: 600;
  box-sizing: border-box;
}
.ribbon-abs {
  color: #94a3b8;
  font-weight: 400;
  margin-left: 4px;
}
.ribbon-target-tag {
  padding: 1px 6px;
  border-radius: 999px;
  font-size: 11px;
  font-weight: 700;
}
.ribbon-target-tag.is-q {
  background: #dbeafe;
  color: #1d4ed8;
}
.ribbon-target-tag.is-ans {
  background: #dcfce7;
  color: #15803d;
}
.ribbon-target-tag.is-ana {
  background: #ede9fe;
  color: #6d28d9;
}
.doc-page-img-wrap {
  position: relative;
  width: 100%;
  background: #fff;
  overflow: hidden;
}
.doc-page-skeleton {
  position: absolute;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  color: #64748b;
  background: linear-gradient(110deg, #f8fafc 30%, #f1f5f9 50%, #f8fafc 70%);
}
.doc-page-img {
  display: block;
  width: 100%;
  height: 100%;
  object-fit: contain;
  background: #fff;
  opacity: 0;
  transition: opacity 0.15s ease-in;
}
.doc-page-img.is-loaded {
  opacity: 1;
}
.doc-err {
  padding: 24px 12px;
  text-align: center;
  color: #dc2626;
  font-size: 12.5px;
}
.doc-empty {
  padding: 40px 12px;
}
.doc-ondemand-msg {
  text-align: center;
  color: #4f46e5;
  background: #eef2ff;
  border: 1px solid #c7d2fe;
  padding: 12px 16px;
  border-radius: 8px;
  font-size: 13px;
  font-weight: 600;
}
</style>
