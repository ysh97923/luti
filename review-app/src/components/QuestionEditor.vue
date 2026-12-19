<template>
  <!-- Aligned with /question-manage/data-source/source-manage (BaseQuestionLayout) -->
  <div class="question-type-layout">
    <!-- 1. Top HeaderOperations bar -->
    <div class="header-operations">
      <div class="op-left">
        <el-button @click="emit('back')">← 返回列表</el-button>
        <span class="op-title">编辑{{ typeLabel }} · {{ draft._meta.node_name }} #{{ draft._meta.seq }}</span>
      </div>
      <div class="op-right">
        <el-button @click="showLivePreview = !showLivePreview">
          {{ showLivePreview ? '收起真实预览' : '展开真实预览' }}
        </el-button>
        <el-button @click="showPagePane = !showPagePane">
          {{ showPagePane ? '隐藏原页对照' : `对照原页 (p.${draft._meta.page})` }}
        </el-button>
        <el-button type="success" plain @click="handleSave('approved')">保存并标记通过</el-button>
        <el-button type="primary" @click="handleSave()">保存修改</el-button>
        <el-button type="primary" plain @click="handleSave(undefined, true)">保存并下一题</el-button>
      </div>
    </div>

    <div class="editor-workspace" :class="{ 'has-ref': showPagePane }">
      <div class="problem-container">
        <!-- 2. 关联信息 card -->
        <section class="problem-card mb-20">
          <div class="problem-card-header">
            <h3 class="problem-card_title">关联信息</h3>
          </div>
          <el-form label-width="100px" class="problem-card-content">
            <el-row :gutter="16">
              <el-col :span="6">
                <el-form-item label="关联学科">
                  <el-tag>必修数学 (9)</el-tag>
                </el-form-item>
              </el-col>
              <el-col :span="12">
                <el-form-item label="业务标签节点">
                  <el-input v-model="draft._meta.node_name" />
                </el-form-item>
              </el-col>
              <el-col :span="6">
                <el-form-item label="共用序号">
                  <el-input v-model="draft._meta.seq" placeholder="如 01" />
                </el-form-item>
              </el-col>
            </el-row>
            <el-row :gutter="20">
              <el-col :span="8">
                <el-form-item label="审核状态">
                  <el-select v-model="draft._meta.status" style="width: 100%">
                    <el-option label="待审核" value="pending" />
                    <el-option label="已通过" value="approved" />
                    <el-option label="需修改" value="needs_edit" />
                    <el-option label="已跳过" value="skipped" />
                  </el-select>
                </el-form-item>
              </el-col>
              <el-col :span="16">
                <el-form-item label="审核备注">
                  <el-input v-model="draft._meta.note" placeholder="可记录修改原因或待确认问题..." />
                </el-form-item>
              </el-col>
            </el-row>
          </el-form>
        </section>

        <!-- 3. 展示设置 card (DisplaySettingsCard) -->
        <section class="problem-card mb-20">
          <div class="problem-card-header">
            <h3 class="problem-card_title">展示设置</h3>
          </div>
          <el-form label-width="110px" class="problem-card-content">
            <el-row :gutter="20">
              <el-col :span="14">
                <el-form-item label="题目标题">
                  <el-input v-model="draft.exercise.title" />
                </el-form-item>
              </el-col>
              <el-col :span="10">
                <el-form-item label="业务标题">
                  <el-input v-model="businessTitle" placeholder="默认两位补零序号，如 01" />
                </el-form-item>
              </el-col>
            </el-row>
          </el-form>
        </section>

        <!-- 4. 录入主体 card -->
        <section class="problem-card">
          <div class="problem-card-header">
            <h3 class="problem-card_title">录入{{ typeLabel }}</h3>
          </div>
          <div class="problem-card-content">
            <!-- ChoiceQuestionSection (Single / Multiple Choice) -->
            <template v-if="isChoice">
              <div v-for="(item, idx) in draft.exercise.item_list" :key="idx" class="choice-question">
                <div class="section-block">
                  <div class="problem-label">1. 题干</div>
                  <WeixueEditor v-model="item.text" :enabled-tools="choiceTools" />
                </div>

                <div class="section-block">
                  <div class="problem-label">2. 选项列表</div>
                  <div class="problem-options-list">
                    <div v-for="(opt, oidx) in item.options" :key="oidx" class="problem-option-item">
                      <el-radio
                        v-if="draft.type === 'single_choice'"
                        :model-value="Boolean(opt.is_right)"
                        :value="true"
                        @change="handleRadioChange(item, Number(oidx))"
                      />
                      <el-checkbox v-else v-model="opt.is_right" />
                      <span class="problem-option-label">{{ String.fromCharCode(65 + Number(oidx)) }}</span>
                      <div class="problem-option-input">
                        <WeixueEditor v-model="opt.text" :enabled-tools="['latexFormula']" />
                      </div>
                      <el-button
                        circle
                        size="small"
                        class="problem-option-remove"
                        @click="removeOption(item, Number(oidx))"
                      >
                        ✕
                      </el-button>
                    </div>
                  </div>
                  <el-button class="mt-10" @click="addOption(item)">+ 添加选项</el-button>
                </div>

                <div class="section-block">
                  <div class="problem-label">3. 题目解析</div>
                  <WeixueEditor v-model="item.analysis" :enabled-tools="choiceTools" />
                </div>
              </div>
            </template>

            <!-- ShortAnswer SectionRight -->
            <template v-else>
              <div class="short-answer-layout">
                <div class="short-answer-main">
                  <div class="section-block">
                    <label class="section-label">1. 公共题干 / 背景材料 <span class="field-tip">（选填）</span></label>
                    <WeixueEditor
                      v-model="draft.content"
                      :enabled-tools="['latexFormula', 'paragraphNumber']"
                      placeholder="请输入所有小问共用的题干或背景材料..."
                    />
                  </div>

                  <div class="section-divider"></div>

                  <div class="section-block">
                    <div class="section-label">
                      2. 题目小问设定 <span class="field-tip">（可添加多个小问）</span>
                    </div>
                    <div v-for="(sq, sidx) in draft.exercise.item_list" :key="sidx" :id="`ed-sq-${sidx}`" class="sub-question-card">
                      <div class="card-header">
                        <span class="sq-title">第 ({{ Number(sidx) + 1 }}) 问</span>
                        <el-button
                          v-if="draft.exercise.item_list.length > 1"
                          type="danger"
                          link
                          size="small"
                          @click="removeSubQuestion(Number(sidx))"
                        >
                          删除此问
                        </el-button>
                      </div>
                      <div class="card-body">
                        <div class="sub-field">
                          <label class="field-label">小问题干</label>
                          <WeixueEditor v-model="sq.text" :enabled-tools="['latexFormula', 'paragraphNumber']" />
                        </div>
                        <div class="sub-field">
                          <label class="field-label"><span class="required-star">*</span> 参考答案</label>
                          <WeixueEditor v-model="sq.answer" :enabled-tools="['latexFormula']" />
                        </div>
                        <div class="sub-field">
                          <label class="field-label">题目解析 <span class="field-tip">（选填）</span></label>
                          <WeixueEditor v-model="sq.analysis" :enabled-tools="['latexFormula']" />
                        </div>
                      </div>
                    </div>
                    <el-button class="mt-10" @click="addSubQuestion">+ 添加下一问</el-button>
                  </div>
                </div>

                <!-- Right floating sub-question anchor nav -->
                <div class="short-answer-anchor-nav">
                  <div class="anchor-nav-title">小问</div>
                  <button
                    v-for="(_sq, sidx) in draft.exercise.item_list"
                    :key="sidx"
                    type="button"
                    class="anchor-nav-circle"
                    @click="scrollToSub(Number(sidx))"
                  >
                    {{ Number(sidx) + 1 }}
                  </button>
                </div>
              </div>
            </template>
          </div>
        </section>

        <!-- 5. 下方真实预览（上下布局：上编辑 / 下实时渲染） -->
        <section v-if="showLivePreview" class="problem-card live-preview-card">
          <div class="problem-card-header live-preview-head">
            <h3 class="problem-card_title">真实预览（后台 {{ typeLabel }} 实时渲染效果）</h3>
            <el-tag size="small" type="primary" effect="plain">上下布局 · 实时同步</el-tag>
          </div>
          <div class="problem-card-content">
            <TopicCard :item="draft" :order="1" />
          </div>
        </section>
      </div>

      <!-- Side-by-side original PDF page & answer page reference -->
      <aside v-if="showPagePane" class="ref-pane">
        <div class="ref-head">
          <div style="display:flex;align-items:center;gap:6px;">
            <el-button
              size="small"
              :type="refMode === 'question' ? 'primary' : 'default'"
              @click="refMode = 'question'"
            >
              原题 (p.{{ draft._meta.page }})
            </el-button>
            <el-button
              v-if="draft._meta.answer_page"
              size="small"
              :type="refMode === 'answer' ? 'success' : 'default'"
              @click="refMode = 'answer'"
            >
              答案 (p.{{ draft._meta.answer_page }})
            </el-button>
          </div>
          <el-button size="small" @click="showPagePane = false">收起</el-button>
        </div>
        <div class="ref-body">
          <img :src="refImgSrc" :alt="refMode === 'answer' ? 'Answer page' : 'Original page'" />
        </div>
      </aside>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { ElMessage } from 'element-plus'
import TopicCard from './TopicCard.vue'

const props = defineProps<{
  item: any
}>()

const emit = defineEmits<{
  (e: 'back'): void
  (e: 'save', updated: any, goNext?: boolean): void
}>()

const showPagePane = ref(true)
const refMode = ref<'question' | 'answer'>('question')
const showLivePreview = ref(true)
const choiceTools = ['latexFormula', 'freeLayout', 'paragraphNumber']

const refImgSrc = computed(() => {
  const base = draft.value._meta?.page_base || '/workspaces/1A/pages_3x'
  const pno = refMode.value === 'answer' && draft.value._meta?.answer_page
    ? draft.value._meta.answer_page
    : draft.value._meta?.page
  return `${base}/p${String(pno).padStart(3, '0')}.png`
})

const draft = ref<any>(JSON.parse(JSON.stringify(props.item)))

watch(
  () => props.item,
  (val) => {
    draft.value = JSON.parse(JSON.stringify(val))
    ensureArrays()
  },
  { deep: false }
)

function ensureArrays() {
  if (!Array.isArray(draft.value.content)) draft.value.content = []
  for (const sq of draft.value.exercise.item_list || []) {
    if (!Array.isArray(sq.text)) sq.text = []
    if (!Array.isArray(sq.answer)) sq.answer = []
    if (!Array.isArray(sq.analysis)) sq.analysis = []
    if (Array.isArray(sq.options)) {
      for (const opt of sq.options) {
        if (!Array.isArray(opt.text)) opt.text = []
      }
    }
  }
}
ensureArrays()

const isChoice = computed(() => draft.value.type === 'single_choice' || draft.value.type === 'multiple_choice')
const typeLabel = computed(() => {
  if (draft.value.type === 'single_choice') return '单选题'
  if (draft.value.type === 'multiple_choice') return '多选题'
  return '简答题'
})

const businessTitle = computed({
  get: () => draft.value.exercise.business_title_map?.[0]?.title ?? draft.value._meta.seq ?? '',
  set: (v: string) => {
    draft.value.exercise.business_title_map = [{ subject_id: 9, title: v }]
  },
})

function handleRadioChange(item: any, rightIdx: number) {
  item.options.forEach((opt: any, i: number) => {
    opt.is_right = i === rightIdx
  })
}

function addOption(item: any) {
  item.options.push({
    id: 0,
    text: [],
    text_json: [],
    text_is_rich: true,
    search_text: '',
    is_right: false,
  })
}

function removeOption(item: any, idx: number) {
  if (item.options.length <= 2) {
    ElMessage.warning('至少保留 2 个选项')
    return
  }
  item.options.splice(idx, 1)
}

function addSubQuestion() {
  const nextSort = (draft.value.exercise.item_list?.length || 0) + 1
  draft.value.exercise.item_list.push({
    id: 0,
    type_code: 'short_answer',
    sort: nextSort,
    text: [],
    answer: [],
    analysis: [],
    plain_text: '',
    search_text: '',
    text_is_rich: true,
  })
}

function removeSubQuestion(idx: number) {
  draft.value.exercise.item_list.splice(idx, 1)
}

function scrollToSub(idx: number) {
  const el = document.getElementById(`ed-sq-${idx}`)
  el?.scrollIntoView({ behavior: 'smooth', block: 'start' })
}

function handleSave(newStatus?: string, goNext?: boolean) {
  if (newStatus) draft.value._meta.status = newStatus
  // Sync option text_json & relationTags node_name
  for (const sq of draft.value.exercise.item_list || []) {
    if (Array.isArray(sq.options)) {
      for (const opt of sq.options) {
        opt.text_json = opt.text
      }
    }
    sq.relationTags = [
      {
        subject: { id: 9, name: '必修数学' },
        subject_tag: [{ node_id: 0, node_name: draft.value._meta.node_name }],
      },
    ]
  }
  emit('save', JSON.parse(JSON.stringify(draft.value)), goNext)
}
</script>

<style scoped>
.question-type-layout {
  display: flex;
  flex-direction: column;
  height: 100vh;
  background: #f5f7fa;
}
.header-operations {
  position: sticky;
  top: 0;
  z-index: 40;
  background: #fff;
  border-bottom: 1px solid #e5e7eb;
  padding: 12px 20px;
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 10px;
}
.op-left,
.op-right {
  display: flex;
  align-items: center;
  gap: 10px;
}
.op-title {
  font-size: 16px;
  font-weight: 700;
}
.editor-workspace {
  flex: 1;
  min-height: 0;
  display: grid;
  grid-template-columns: 1fr;
  overflow: hidden;
}
.editor-workspace.has-ref {
  grid-template-columns: 1fr 480px;
}
.problem-container {
  overflow-y: auto;
  padding: 20px;
}
.problem-card {
  background: #fff;
  border: 1px solid #e5e7eb;
  border-radius: 6px;
  overflow: hidden;
}
.live-preview-card {
  margin-top: 18px;
  border-color: #93c5fd;
}
.live-preview-head {
  background: #eff6ff !important;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.mb-20 {
  margin-bottom: 18px;
}
.problem-card-header {
  padding: 12px 18px;
  border-bottom: 1px solid #f0f2f5;
  background: #fafbfc;
}
.problem-card_title {
  margin: 0;
  font-size: 15px;
  font-weight: 700;
}
.problem-card-content {
  padding: 16px 18px;
}
.section-block {
  margin-bottom: 18px;
}
.problem-label,
.section-label {
  display: block;
  font-size: 14px;
  font-weight: 600;
  margin-bottom: 8px;
}
.field-tip {
  font-weight: 400;
  color: #9ca3af;
  font-size: 12.5px;
}
.required-star {
  color: #ef4444;
  margin-right: 4px;
}
.section-divider {
  height: 1px;
  background: #e5e7eb;
  margin: 20px 0;
}
.problem-options-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.problem-option-item {
  display: flex;
  align-items: flex-start;
  gap: 10px;
}
.problem-option-label {
  font-weight: 700;
  margin-top: 8px;
  min-width: 18px;
}
.problem-option-input {
  flex: 1;
  min-width: 0;
}
.problem-option-remove {
  margin-top: 6px;
}
.mt-10 {
  margin-top: 10px;
}

.short-answer-layout {
  display: flex;
  gap: 16px;
  align-items: flex-start;
}
.short-answer-main {
  flex: 1;
  min-width: 0;
}
.sub-question-card {
  border: 1px solid #e5e7eb;
  border-radius: 6px;
  margin-bottom: 14px;
  overflow: hidden;
}
.card-header {
  padding: 10px 14px;
  background: #f9fafb;
  border-bottom: 1px solid #e5e7eb;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.sq-title {
  font-weight: 700;
  font-size: 14px;
}
.card-body {
  padding: 14px;
}
.sub-field {
  margin-bottom: 14px;
}
.field-label {
  display: block;
  font-weight: 600;
  font-size: 13px;
  margin-bottom: 6px;
}
.short-answer-anchor-nav {
  position: sticky;
  top: 12px;
  width: 52px;
  background: #fff;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  padding: 8px 4px;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
}
.anchor-nav-title {
  font-size: 11px;
  color: #6b7280;
}
.anchor-nav-circle {
  width: 28px;
  height: 28px;
  border-radius: 999px;
  border: 1px solid #d1d5db;
  background: #fff;
  cursor: pointer;
  font-weight: 600;
}
.anchor-nav-circle:hover {
  border-color: #409eff;
  color: #409eff;
}

.ref-pane {
  border-left: 1px solid #e5e7eb;
  background: #fff;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}
.ref-head {
  padding: 10px 14px;
  border-bottom: 1px solid #e5e7eb;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.ref-body {
  flex: 1;
  overflow: auto;
  padding: 10px;
  background: #e5e7eb;
}
.ref-body img {
  width: 100%;
  height: auto;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.15);
}
</style>
