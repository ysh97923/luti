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

            <!-- Structured Section -->
            <template v-else-if="isStructured">
              <div class="short-answer-layout">
                <div class="short-answer-main">
                  <div class="section-block">
                    <label class="section-label">1. 原卷题号（选填，存 <code>exercise.attribute.source_question_range</code>）</label>
                    <el-row :gutter="10">
                      <el-col :span="5">
                        <el-input v-model="rangeForm.question_start" size="small" placeholder="起始题号 如 5" />
                      </el-col>
                      <el-col :span="5">
                        <el-input v-model="rangeForm.question_end" size="small" placeholder="结束题号 如 7" />
                      </el-col>
                      <el-col :span="5">
                        <el-input v-model="rangeForm.section_number" size="small" placeholder="Section序号 如 1" />
                      </el-col>
                      <el-col :span="9">
                        <el-input v-model="rangeForm.section_name" size="small" placeholder="Section名称（选填）" />
                      </el-col>
                    </el-row>
                  </div>

                  <div class="section-block">
                    <label class="section-label">2. 做题说明（选填，<code>instruction_json</code>）</label>
                    <WeixueEditor
                      v-model="draft.instruction_json"
                      :enabled-tools="['latexFormula']"
                      placeholder="可选填整题做题说明..."
                    />
                  </div>

                  <div class="section-block">
                    <label class="section-label">3. 共用素材 / 背景说明 <span class="field-tip">（选填）</span></label>
                    <WeixueEditor
                      v-model="draft.content"
                      :enabled-tools="['latexFormula', 'paragraphNumber']"
                      placeholder="请输入整题共用的题干、材料或配图..."
                    />
                  </div>

                  <div class="section-divider"></div>

                  <div class="section-block">
                    <div class="section-label">
                      4. 结构题节点列表 <span class="field-tip">（支持小题素材、分组题干与单选/多选/填空/简答小问）</span>
                    </div>

                    <div
                      v-for="(sq, sidx) in draft.exercise.item_list"
                      :key="sidx"
                      :id="`ed-sq-${sidx}`"
                      class="sub-question-card"
                      :class="{
                        'is-material-card': sq.type_code === 'material',
                        'is-stem-card': sq.type_code === 'question_stem',
                      }"
                    >
                      <div class="card-header">
                        <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">
                          <el-tag
                            size="small"
                            :type="sq.type_code === 'material' ? 'warning' : sq.type_code === 'question_stem' ? 'primary' : 'info'"
                          >
                            {{ getSubTypeLabel(sq.type_code) }}
                          </el-tag>
                          <span class="sq-title">#{{ Number(sidx) + 1 }} {{ sq.label || '' }}</span>
                          <el-input
                            v-if="sq.type_code !== 'material'"
                            v-model="sq.label"
                            size="small"
                            style="width:90px"
                            maxlength="10"
                            placeholder="标号如 (a)"
                          />
                          <el-input-number
                            v-if="!NON_ANSWERABLE_TYPES.has(sq.type_code)"
                            v-model="sq.full_score"
                            size="small"
                            :min="0.5"
                            :step="0.5"
                            :controls="false"
                            style="width:95px"
                            placeholder="分值"
                          />
                        </div>
                        <div style="display:flex;align-items:center;gap:6px;">
                          <el-button link size="small" :disabled="Number(sidx) === 0" @click="moveStructuredItem(Number(sidx), -1)">上移</el-button>
                          <el-button link size="small" :disabled="Number(sidx) === draft.exercise.item_list.length - 1" @click="moveStructuredItem(Number(sidx), 1)">下移</el-button>
                          <el-button
                            v-if="draft.exercise.item_list.length > 1"
                            type="danger"
                            link
                            size="small"
                            @click="removeSubQuestion(Number(sidx))"
                          >
                            删除
                          </el-button>
                        </div>
                      </div>

                      <div class="card-body">
                        <el-row v-if="sq.type_code !== 'material'" :gutter="10" style="margin-bottom:10px;">
                          <el-col v-if="sq.type_code !== 'question_stem'" :span="12">
                            <label class="field-label">所属分组题干（选填，0.1.15 仅 1 层容器）</label>
                            <el-select
                              :model-value="sq.parent_id || sq.parent_key || ''"
                              clearable
                              size="small"
                              style="width:100%"
                              placeholder="顶层（无父分组）"
                              @change="(val: any) => setItemParent(sq, val)"
                            >
                              <el-option
                                v-for="st in getPrecedingStems(Number(sidx))"
                                :key="st.value"
                                :label="st.label"
                                :value="st.value"
                              />
                            </el-select>
                          </el-col>
                          <el-col :span="sq.type_code === 'question_stem' ? 24 : 12">
                            <label class="field-label">引用前置小题素材（选填）</label>
                            <el-select
                              :model-value="getItemMatRefs(sq)"
                              multiple
                              clearable
                              size="small"
                              style="width:100%"
                              placeholder="不引用素材"
                              @change="(vals: any) => setItemMatRefs(sq, vals)"
                            >
                              <el-option
                                v-for="mat in getPrecedingMaterials(Number(sidx))"
                                :key="mat.value"
                                :label="mat.label"
                                :value="mat.value"
                              />
                            </el-select>
                          </el-col>
                        </el-row>

                        <div class="sub-field">
                          <label class="field-label">
                            {{ sq.type_code === 'material' ? '素材内容（必填非空）' : sq.type_code === 'question_stem' ? '分组题干（0.1.15 规范：必填非空，仅允许 1 层容器）' : '小问题干' }}
                          </label>
                          <WeixueEditor v-model="sq.text" :enabled-tools="['latexFormula', 'paragraphNumber']" />
                        </div>

                        <template v-if="sq.type_code === 'single_choice' || sq.type_code === 'multiple_choice'">
                          <div class="sub-field">
                            <label class="field-label">选项列表</label>
                            <div class="problem-options-list">
                              <div v-for="(opt, oidx) in sq.options || []" :key="oidx" class="problem-option-item">
                                <el-radio
                                  v-if="sq.type_code === 'single_choice'"
                                  :model-value="Boolean(opt.is_right)"
                                  :value="true"
                                  @change="handleRadioChange(sq, Number(oidx))"
                                />
                                <el-checkbox v-else v-model="opt.is_right" />
                                <span class="problem-option-label">{{ String.fromCharCode(65 + Number(oidx)) }}</span>
                                <div class="problem-option-input">
                                  <WeixueEditor v-model="opt.text" :enabled-tools="['latexFormula']" />
                                </div>
                                <el-button circle size="small" class="problem-option-remove" @click="removeOption(sq, Number(oidx))">✕</el-button>
                              </div>
                            </div>
                            <el-button class="mt-10" size="small" @click="addOption(sq)">+ 添加选项</el-button>
                          </div>
                        </template>

                        <template v-else-if="!NON_ANSWERABLE_TYPES.has(sq.type_code)">
                          <div class="sub-field">
                            <label class="field-label"><span class="required-star">*</span> 参考答案</label>
                            <WeixueEditor v-model="sq.answer" :enabled-tools="['latexFormula']" />
                          </div>

                          <div v-if="sq.type_code === 'short_answer'" class="sub-field">
                            <label class="field-label">评分要点（选填，<code>marking_points</code>）</label>
                            <div v-for="(mp, mi) in sq.marking_points || []" :key="mi" class="mp-edit-row">
                              <el-input v-model="mp.key" size="small" style="width:85px" placeholder="mp-1" />
                              <el-input v-model="mp.text" size="small" style="flex:1" placeholder="评分要点描述（可含 LaTeX）" />
                              <el-input-number v-model="mp.score" size="small" :min="0.5" :step="0.5" :controls="false" style="width:72px" />
                              <el-button type="danger" link size="small" @click="removeMarkingPoint(sq, Number(mi))">删除</el-button>
                            </div>
                            <el-button size="small" @click="addMarkingPoint(sq)">+ 添加评分要点</el-button>
                          </div>
                        </template>

                        <div v-if="!NON_ANSWERABLE_TYPES.has(sq.type_code)" class="sub-field">
                          <label class="field-label">题目解析 <span class="field-tip">（选填）</span></label>
                          <WeixueEditor v-model="sq.analysis" :enabled-tools="['latexFormula']" />
                        </div>
                      </div>
                    </div>

                    <div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:10px;">
                      <el-button type="warning" plain size="small" @click="addStructuredNode('material')">+ 插入小题素材</el-button>
                      <el-button type="primary" plain size="small" @click="addStructuredNode('question_stem')">+ 添加分组题干</el-button>
                      <el-button size="small" @click="addStructuredNode('short_answer')">+ 添加简答小问</el-button>
                      <el-button size="small" @click="addStructuredNode('single_choice')">+ 添加单选小问</el-button>
                      <el-button size="small" @click="addStructuredNode('multiple_choice')">+ 添加多选小问</el-button>
                      <el-button size="small" @click="addStructuredNode('fill_blank')">+ 添加填空小问</el-button>
                    </div>
                  </div>
                </div>

                <div class="short-answer-anchor-nav">
                  <div class="anchor-nav-title">节点</div>
                  <button
                    v-for="(sq, sidx) in draft.exercise.item_list"
                    :key="sidx"
                    type="button"
                    class="anchor-nav-circle"
                    :title="sq.label || getSubTypeLabel(sq.type_code)"
                    @click="scrollToSub(Number(sidx))"
                  >
                    {{ Number(sidx) + 1 }}
                  </button>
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
import { computed, reactive, ref, watch } from 'vue'
import { ElMessage } from 'element-plus'
import TopicCard from './TopicCard.vue'
import { NON_ANSWERABLE_TYPES, getSourceQuestionRange, getSubTypeLabel } from '../utils/structured'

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

const rangeForm = reactive({
  question_start: '',
  question_end: '',
  section_number: '',
  section_name: '',
})

function syncRangeFromDraft() {
  const r = getSourceQuestionRange(draft.value) || {}
  rangeForm.question_start = r.question_start != null ? String(r.question_start) : ''
  rangeForm.question_end = r.question_end != null ? String(r.question_end) : ''
  rangeForm.section_number = r.section_number != null ? String(r.section_number) : ''
  rangeForm.section_name = r.section_name != null ? String(r.section_name) : ''
}

watch(
  () => props.item,
  (val) => {
    draft.value = JSON.parse(JSON.stringify(val))
    ensureArrays()
    syncRangeFromDraft()
  },
  { deep: false }
)

function ensureArrays() {
  if (!Array.isArray(draft.value.content)) draft.value.content = []
  if (!Array.isArray(draft.value.instruction_json)) draft.value.instruction_json = []
  for (const sq of draft.value.exercise.item_list || []) {
    if (!Array.isArray(sq.text)) sq.text = []
    if (!NON_ANSWERABLE_TYPES.has(sq.type_code)) {
      if (!Array.isArray(sq.answer)) sq.answer = []
      if (!Array.isArray(sq.analysis)) sq.analysis = []
      if (sq.type_code === 'short_answer' && !Array.isArray(sq.marking_points)) sq.marking_points = []
    }
    if (Array.isArray(sq.options)) {
      for (const opt of sq.options) {
        if (!Array.isArray(opt.text)) opt.text = []
      }
    }
  }
}
ensureArrays()
syncRangeFromDraft()

const isChoice = computed(() => draft.value.type === 'single_choice' || draft.value.type === 'multiple_choice')
const isStructured = computed(() => draft.value.type === 'structured')
const typeLabel = computed(() => {
  if (draft.value.type === 'single_choice') return '单选题'
  if (draft.value.type === 'multiple_choice') return '多选题'
  if (draft.value.type === 'structured') return '结构题'
  return '简答题'
})

function getPrecedingStems(curIdx: number) {
  const out: Array<{ value: string | number; label: string }> = []
  const list = draft.value.exercise?.item_list || []
  for (let i = 0; i < curIdx; i++) {
    const it = list[i]
    if (it?.type_code !== 'question_stem') continue
    const val = it.id > 0 ? it.id : it.item_key
    if (!val) continue
    out.push({ value: val, label: `#${i + 1} ${it.label || '（无标号分组）'}` })
  }
  return out
}

function getPrecedingMaterials(curIdx: number) {
  const out: Array<{ value: string | number; label: string }> = []
  const list = draft.value.exercise?.item_list || []
  let matNo = 0
  for (let i = 0; i < curIdx; i++) {
    const it = list[i]
    if (it?.type_code !== 'material') continue
    matNo += 1
    const val = it.id > 0 ? it.id : it.item_key
    if (!val) continue
    out.push({ value: val, label: `素材 ${matNo} (#${i + 1})` })
  }
  return out
}

function setItemParent(sq: any, val: any) {
  delete sq.parent_id
  delete sq.parent_key
  if (typeof val === 'number' && val > 0) {
    sq.parent_id = val
  } else if (typeof val === 'string' && val.trim()) {
    sq.parent_key = val.trim()
  }
}

function getItemMatRefs(sq: any): Array<string | number> {
  return [...(sq.material_item_ids || []), ...(sq.material_keys || [])]
}

function setItemMatRefs(sq: any, vals: Array<string | number>) {
  const ids = (vals || []).filter((v) => typeof v === 'number') as number[]
  const keys = (vals || []).filter((v) => typeof v === 'string') as string[]
  if (ids.length) sq.material_item_ids = ids
  else delete sq.material_item_ids
  if (keys.length) sq.material_keys = keys
  else delete sq.material_keys
}

function addStructuredNode(typeCode: string) {
  const list = draft.value.exercise.item_list
  const nextSort = list.length + 1
  if (typeCode === 'material') {
    list.push({
      sort: nextSort,
      type_code: 'material',
      item_key: `mat-${Date.now().toString(36)}-${nextSort}`,
      question_count: 0,
      text: [],
      text_is_rich: true,
      search_text: '',
    })
    return
  }
  if (typeCode === 'question_stem') {
    list.push({
      sort: nextSort,
      type_code: 'question_stem',
      item_key: `part-${Date.now().toString(36)}-${nextSort}`,
      question_count: 0,
      label: '',
      text: [],
      text_is_rich: true,
      search_text: '',
    })
    return
  }
  const base: any = {
    id: 0,
    sort: nextSort,
    type_code: typeCode,
    question_count: 1,
    label: '',
    text: [],
    analysis: [],
    plain_text: '',
    search_text: '',
    text_is_rich: true,
  }
  if (typeCode === 'single_choice' || typeCode === 'multiple_choice') {
    base.options = Array.from({ length: 4 }, () => ({
      id: 0,
      text: [],
      text_json: [],
      text_is_rich: true,
      search_text: '',
      is_right: false,
    }))
  } else {
    base.answer = []
    if (typeCode === 'short_answer') base.marking_points = []
  }
  list.push(base)
}

function moveStructuredItem(idx: number, delta: number) {
  const list = draft.value.exercise.item_list
  const target = idx + delta
  if (target < 0 || target >= list.length) return
  const [moved] = list.splice(idx, 1)
  list.splice(target, 0, moved)
}

function addMarkingPoint(sq: any) {
  if (!Array.isArray(sq.marking_points)) sq.marking_points = []
  sq.marking_points.push({
    key: `mp-${sq.marking_points.length + 1}`,
    text: '',
    score: 1,
  })
}

function removeMarkingPoint(sq: any, idx: number) {
  sq.marking_points.splice(idx, 1)
}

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
  if (isStructured.value) {
    const qs = rangeForm.question_start.trim()
    const qe = rangeForm.question_end.trim()
    const sn = rangeForm.section_number.trim()
    const sname = rangeForm.section_name.trim()
    if (qs || qe || sn || sname) {
      draft.value.exercise.attribute = {
        ...(draft.value.exercise.attribute || {}),
        source_question_range: {
          question_start: Number(qs) || 1,
          question_end: Number(qe || qs) || 1,
          section_number: Number(sn) || 1,
          ...(sname ? { section_name: sname } : {}),
        },
      }
    } else if (draft.value.exercise.attribute) {
      draft.value.exercise.attribute.source_question_range = null
    }
    if (!draft.value.instruction_json?.length) {
      delete draft.value.instruction_json
    }
  }
  // Sync option text_json & relationTags node_name (skip non-answerable items)
  ;(draft.value.exercise.item_list || []).forEach((sq: any, idx: number) => {
    sq.sort = idx + 1
    if (Array.isArray(sq.options)) {
      for (const opt of sq.options) {
        opt.text_json = opt.text
      }
    }
    if (NON_ANSWERABLE_TYPES.has(sq.type_code)) {
      delete sq.relationTags
      delete sq.answer
      delete sq.analysis
      delete sq.options
      delete sq.full_score
      delete sq.marking_points
      if (sq.type_code === 'material') {
        delete sq.label
        delete sq.parent_id
        delete sq.parent_key
        delete sq.material_item_ids
        delete sq.material_keys
      }
    } else {
      if (sq.full_score === '' || sq.full_score === undefined) delete sq.full_score
      if (Array.isArray(sq.marking_points) && sq.marking_points.length === 0) delete sq.marking_points
      sq.relationTags = [
        {
          subject: { id: 9, name: '必修数学' },
          subject_tag: [{ node_id: 0, node_name: draft.value._meta.node_name }],
        },
      ]
    }
  })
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
.is-material-card {
  border-color: #fde68a;
  background: #fffdf5;
}
.is-stem-card {
  border-color: #bfdbfe;
  background: #f8fbff;
}
.mp-edit-row {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 6px;
}
</style>
