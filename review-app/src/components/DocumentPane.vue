<template>
  <aside class="doc-pane">
    <div class="doc-pane-header">
      <div class="doc-title-row">
        <div class="doc-heading">
          <span class="doc-heading-title">文档对照</span>
          <el-tag
            v-if="activeItem"
            size="small"
            :type="mode === 'answer' ? 'success' : 'primary'"
            effect="dark"
          >
            {{ mode === 'answer' ? `看答案 · p.${currentPage}` : `看原题 · p.${currentPage}` }}
          </el-tag>
        </div>
        <div class="doc-mode-switch" v-if="activeItem">
          <button
            type="button"
            class="mode-btn"
            :class="{ active: mode === 'question' }"
            @click="emit('setMode', 'question')"
          >
            原题页 (p.{{ questionPage || '-' }})
          </button>
          <button
            type="button"
            class="mode-btn ans"
            :class="{ active: mode === 'answer' }"
            :disabled="!hasAnswerPage"
            @click="emit('setMode', 'answer')"
          >
            答案页 ({{ answerPageLabel }})
          </button>
        </div>
      </div>

      <div v-if="activeItem" class="doc-linked-item" :title="activeTitle">
        <span class="linked-badge" :class="mode === 'answer' ? 'is-ans' : 'is-q'">
          {{ mode === 'answer' ? '已联动答案' : '已联动题目' }}
        </span>
        <span class="linked-title">{{ activeTitle }}</span>
      </div>

      <div v-if="mode === 'answer' && answerPages.length > 1" class="ans-page-pills">
        <span class="ans-pills-label">本章答案页：</span>
        <button
          v-for="ap in answerPages"
          :key="ap"
          type="button"
          class="ans-pill"
          :class="{ active: currentPage === ap }"
          @click="emit('setPage', ap)"
        >
          p.{{ ap }}
        </button>
      </div>

      <div class="doc-toolbar">
        <div class="nav-group">
          <el-button size="small" :disabled="currentPage <= 1" @click="stepPage(-1)">◀ 上页</el-button>
          <span class="page-jump">
            p.
            <input
              v-model.number="pageInput"
              type="number"
              min="1"
              :max="totalPages || 999"
              class="page-input"
              @keyup.enter="commitPageInput"
              @blur="commitPageInput"
            />
            <span v-if="totalPages" class="total-p">/ {{ totalPages }}</span>
          </span>
          <el-button size="small" :disabled="totalPages > 0 && currentPage >= totalPages" @click="stepPage(1)">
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

    <div ref="scrollBodyRef" class="doc-pane-body">
      <div v-if="!pageImgSrc" class="doc-empty">
        <el-empty description="请选择右侧章节或点击中间题目 / 答案以对照原书页面" />
      </div>
      <div v-else class="doc-canvas">
        <div v-if="imgLoading && !imgError" class="doc-loading-bar">正在载入第 {{ currentPage }} 页...</div>
        <img
          :key="pageImgSrc"
          :src="pageImgSrc"
          :style="imgStyle"
          class="doc-page-img"
          :alt="`Page ${currentPage}`"
          @error="onImgError"
          @load="onImgLoad"
        />
        <div v-if="imgError" class="doc-err">未能加载原书页面图片：{{ pageImgSrc }}</div>
      </div>
    </div>
  </aside>
</template>

<script setup lang="ts">
import { computed, ref, watch } from 'vue'

const props = defineProps<{
  activeItem: any | null
  mode: 'question' | 'answer'
  currentPage: number
  pagesBaseUrl: string
  totalPages: number
  answerPages: number[]
}>()

const emit = defineEmits<{
  (e: 'setMode', mode: 'question' | 'answer'): void
  (e: 'setPage', page: number): void
  (e: 'openModal'): void
}>()

const scrollBodyRef = ref<HTMLElement | null>(null)
const zoomMode = ref<'fit' | 'custom'>('fit')
const zoom = ref(100)
const pageInput = ref<number>(props.currentPage || 1)
const imgError = ref(false)
const imgLoading = ref(false)

watch(
  () => props.currentPage,
  (val) => {
    pageInput.value = val || 1
    imgError.value = false
    imgLoading.value = Boolean(val)
    if (scrollBodyRef.value) scrollBodyRef.value.scrollTop = 0
  }
)

function onImgLoad() {
  imgLoading.value = false
  imgError.value = false
}

function onImgError() {
  imgLoading.value = false
  imgError.value = true
}

watch(
  () => [props.activeItem?.id, props.mode],
  () => {
    if (scrollBodyRef.value) scrollBodyRef.value.scrollTop = 0
  }
)

const questionPage = computed(() => props.activeItem?._meta?.page || 0)
const hasAnswerPage = computed(() => Boolean(props.activeItem?._meta?.answer_page || props.answerPages.length))
const answerPageLabel = computed(() => {
  const ap = props.activeItem?._meta?.answer_page || props.answerPages[0]
  return ap ? `p.${ap}` : '无'
})
const activeTitle = computed(() => props.activeItem?.exercise?.title || props.activeItem?.id || '')

const pageImgSrc = computed(() => {
  if (!props.currentPage || !props.pagesBaseUrl) return ''
  return `${props.pagesBaseUrl}/p${String(props.currentPage).padStart(3, '0')}.png`
})

const imgStyle = computed(() => {
  if (zoomMode.value === 'fit') return { width: '100%', height: 'auto' }
  return { width: `${zoom.value}%`, maxWidth: 'none', height: 'auto' }
})

function stepPage(delta: number) {
  const next = Math.max(1, props.currentPage + delta)
  const clamped = props.totalPages > 0 ? Math.min(props.totalPages, next) : next
  emit('setPage', clamped)
}

function commitPageInput() {
  const n = Number(pageInput.value)
  if (!Number.isFinite(n) || n < 1) {
    pageInput.value = props.currentPage
    return
  }
  const clamped = props.totalPages > 0 ? Math.min(props.totalPages, Math.round(n)) : Math.round(n)
  emit('setPage', clamped)
}

function adjustZoom(delta: number) {
  zoomMode.value = 'custom'
  zoom.value = Math.min(250, Math.max(50, zoom.value + delta))
}

function resetFit() {
  zoomMode.value = 'fit'
  zoom.value = 100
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
}
.mode-btn {
  border: none;
  background: transparent;
  padding: 4px 10px;
  border-radius: 4px;
  font-size: 12px;
  font-weight: 600;
  color: #475569;
  cursor: pointer;
  transition: all 0.15s;
}
.mode-btn:hover:not(:disabled) {
  color: #1e293b;
}
.mode-btn:disabled {
  opacity: 0.45;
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
.linked-title {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  color: #334155;
  font-weight: 600;
}
.ans-page-pills {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 4px;
  font-size: 12px;
}
.ans-pills-label {
  color: #64748b;
  font-size: 11.5px;
}
.ans-pill {
  border: 1px solid #bbf7d0;
  background: #f0fdf4;
  color: #15803d;
  padding: 2px 7px;
  border-radius: 999px;
  font-size: 11.5px;
  font-weight: 600;
  cursor: pointer;
}
.ans-pill.active {
  background: #16a34a;
  border-color: #16a34a;
  color: #fff;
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
.doc-canvas {
  min-height: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
}
.doc-page-img {
  display: block;
  background: #fff;
  box-shadow: 0 4px 14px rgba(15, 23, 42, 0.16);
  border-radius: 2px;
}
.doc-err {
  margin-top: 12px;
  color: #dc2626;
  font-size: 12.5px;
}
.doc-loading-bar {
  margin-bottom: 8px;
  padding: 4px 12px;
  background: #fff;
  border-radius: 999px;
  font-size: 12px;
  color: #2563eb;
  box-shadow: 0 1px 4px rgba(15, 23, 42, 0.08);
}
.doc-empty {
  padding: 40px 12px;
}
</style>
