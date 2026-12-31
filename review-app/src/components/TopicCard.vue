<template>
  <div
    class="topic-card"
    :class="[
      `status-${meta.status}`,
      {
        'is-linked-question': isActive && activeMode === 'question',
        'is-linked-answer': isActive && activeMode === 'answer',
        'is-linked-analysis': isActive && activeMode === 'analysis',
      },
    ]"
    @click="emit('focusQuestion', item)"
  >
    <!-- TopicHeader (aligned with /question-manage/resource-center/topic-list) -->
    <div class="topic-header">
      <div class="header-left">
        <span class="header-left_index">{{ order }}</span>
        <el-tag size="small" type="danger" effect="plain" round>{{ typeLabel }}</el-tag>
        <el-tag size="small" class="ml-10">ID: {{ item.id }}</el-tag>
        <el-tag v-if="meta.online_id" size="small" type="success" effect="plain" class="ml-8">线上ID: {{ meta.online_id }}</el-tag>
        <span class="sep">|</span>
        <span class="meta-label">业务标题：</span>
        <span class="meta-val">{{ businessTitle }}</span>
        <el-tag
          v-if="isActive"
          size="small"
          :type="activeMode === 'answer' ? 'success' : activeMode === 'analysis' ? 'warning' : 'primary'"
          effect="dark"
          class="ml-8"
        >
          {{
            activeMode === 'answer'
              ? meta.answer_page ? `看答案 p.${meta.answer_page}` : '答案待定位'
              : activeMode === 'analysis'
              ? meta.analysis_page ? `看解析 p.${meta.analysis_page}` : '解析待定位'
              : meta.source_ready === false ? '原页未就绪' : meta.page ? `看原题 p.${meta.page}` : '原题待定位'
          }}
        </el-tag>
        <el-tag
          v-for="fl in meta.flags || []"
          :key="fl"
          size="small"
          :type="fl === 'POSSIBLE_DUPLICATE' ? 'danger' : 'warning'"
          effect="light"
          class="ml-8"
        >
          {{ fl }}
        </el-tag>
      </div>
      <div class="header-right" @click.stop>
        <el-button type="primary" link @click="emit('edit', item)">全屏编辑</el-button>
        <el-button type="primary" link @click="toggleAuthoringPreview">
          {{ showPreview ? '收起录题效果' : '正式录题效果' }}
        </el-button>
        <el-button type="primary" link :disabled="meta.source_ready === false" @click="emit('focusQuestion', item)">看原题 ({{ meta.page ? `p.${meta.page}` : '待定位' }})</el-button>
        <el-button v-if="meta.answer_page" type="success" link @click="emit('focusAnswer', item)">
          看答案 (p.{{ meta.answer_page }})
        </el-button>
        <el-button v-if="meta.analysis_page || meta.analysis_doc" type="warning" link @click="emit('focusAnalysis', item)">
          看解析 ({{ meta.analysis_page ? `p.${meta.analysis_page}` : '待定位' }})
        </el-button>
        <el-button type="primary" link @click="showJson = !showJson">{{ showJson ? '隐藏JSON' : 'MCP JSON' }}</el-button>
        <span class="sep">|</span>
        <el-button
          :type="meta.status === 'approved' ? 'success' : 'default'"
          :disabled="meta.source_ready === false"
          size="small"
          plain
          @click="emit('setStatus', item.id, 'approved')"
        >
          通过
        </el-button>
        <el-button
          :type="meta.status === 'needs_edit' ? 'warning' : 'default'"
          size="small"
          plain
          @click="emit('setStatus', item.id, 'needs_edit')"
        >
          需修改
        </el-button>
        <el-button
          :type="meta.status === 'skipped' ? 'info' : 'default'"
          size="small"
          plain
          @click="emit('setStatus', item.id, 'skipped')"
        >
          跳过
        </el-button>
      </div>
    </div>

    <!-- ChoiceTopic layout -->
    <template v-if="isChoice">
      <div class="topic-info-list">
        <div v-for="(sub, subidx) in itemList" :key="sub.id ?? subidx" class="topic-info-block">
          <div class="topic-info-section">
            <WeixueRenderVue :model-value="sub.text || []" />
          </div>
          <div class="topic-info-section">
            <div v-if="item.type === 'single_choice'" class="radio-topic">
              <el-radio
                v-for="(opt, oidx) in sub.options || []"
                :key="oidx"
                :model-value="Boolean(opt.is_right)"
                :value="true"
                class="choice-option"
                :class="{ 'is-right': opt.is_right }"
              >
                <span class="opt-letter">{{ String.fromCharCode(65 + Number(oidx)) }}.</span>
                <WeixueRenderVue class="choice-option-render" :model-value="opt.text || []" />
              </el-radio>
            </div>
            <div v-else class="multiple-topic">
              <el-checkbox
                v-for="(opt, oidx) in sub.options || []"
                :key="oidx"
                :model-value="Boolean(opt.is_right)"
                class="choice-option"
                :class="{ 'is-right': opt.is_right }"
              >
                <span class="opt-letter">{{ String.fromCharCode(65 + Number(oidx)) }}.</span>
                <WeixueRenderVue class="choice-option-render" :model-value="opt.text || []" />
              </el-checkbox>
            </div>
          </div>

          <div class="topic-info-section choice-answer-strip" title="点击定位左侧答案页" @click.stop="emit('focusAnswer', item)">
            <span class="topic-info_p-label">参考答案</span>
            <span class="choice-ans-letters">{{ choiceRightLetters(sub) }}</span>
            <span class="ans-jump-hint">点击查看答案页<template v-if="meta.answer_page"> (p.{{ meta.answer_page }})</template></span>
          </div>

          <div
            v-if="(sub.analysis || []).length"
            class="topic-info-extra clickable-analysis"
            title="点击定位左侧解析文档"
            @click.stop="emit('focusAnalysis', item)"
          >
            <div class="info-row">
              <span class="info-label">【题目解析】</span>
              <div class="info-content">
                <WeixueRenderVue :model-value="sub.analysis || []" />
              </div>
              <span v-if="meta.analysis_page || meta.analysis_doc" class="ana-jump-hint">
                {{ meta.analysis_page ? `解析文档 p.${meta.analysis_page}` : '解析文档（题目位置待定位）' }} ↗
              </span>
            </div>
          </div>
        </div>
      </div>
    </template>

    <!-- StructuredTopic layout (aligned with weixue_super_system_admin StructuredTopic) -->
    <template v-else-if="isStructured">
      <div v-if="rangeText || hasInstruction" class="structured-common">
        <div v-if="rangeText" class="structured-range-row">
          <span class="meta-label">原卷题号：</span>
          <el-tag size="small" type="success" effect="plain">{{ rangeText }}</el-tag>
        </div>
        <div v-if="hasInstruction" class="structured-instruction-box">
          <div class="topic-content_label">【做题说明】</div>
          <WeixueRenderVue v-if="(item.instruction_json || []).length" :model-value="item.instruction_json" />
          <div v-else>{{ item.instruction_text }}</div>
        </div>
      </div>

      <div v-if="(item.content || []).length" class="topic-content">
        <div class="topic-content_label">【共用素材】</div>
        <div class="topic-content_text">
          <WeixueRenderVue :model-value="item.content || []" />
        </div>
      </div>

      <div class="topic-info-list">
        <div class="topic-info-total structured-total-bar">
          <span>下属小问 (共 {{ countableCount }} 题)</span>
          <el-tag v-if="hasAnyFullScore" size="small" type="warning" effect="plain">
            卷面总分 {{ totalFullScore }} 分
          </el-tag>
        </div>

        <div
          v-for="row in structuredRows"
          :key="`${row.kind}-${row.index}`"
          :style="{ marginLeft: `${row.indentLevel * 20}px` }"
        >
          <!-- 小题素材 -->
          <div v-if="row.kind === 'material'" class="structured-material-box">
            <div class="structured-material-head">
              <el-tag size="small" type="warning" effect="dark">小题素材</el-tag>
              <span class="structured-material-no">素材 {{ row.materialNo }}</span>
            </div>
            <div v-if="(row.item.text || []).length" class="structured-material-text">
              <WeixueRenderVue :model-value="row.item.text" />
            </div>
          </div>

          <!-- 分组题干 -->
          <div v-else-if="row.kind === 'question_stem'" class="structured-stem-box">
            <div class="structured-stem-head">
              <el-tag size="small" type="primary" effect="plain">
                {{ row.ownLabel ? `分组题干 ${row.fullLabel}` : '共用材料（无标号分组）' }}
              </el-tag>
              <el-tag
                v-for="ml in row.materialLabels"
                :key="ml"
                size="small"
                type="warning"
                effect="light"
              >
                引用 {{ ml }}
              </el-tag>
            </div>
            <div v-if="(row.item.text || []).length" class="structured-stem-text">
              <WeixueRenderVue :model-value="row.item.text" />
            </div>
          </div>

          <!-- 计题小问（单选 / 多选 / 填空 / 简答） -->
          <div v-else class="topic-info-block short-sub">
            <div class="sub-head structured-sub-head">
              <div class="structured-sub-head-left">
                <el-tag size="small" type="info" effect="plain">
                  {{ row.fullLabel || `第 (${row.seq}) 问` }}
                </el-tag>
                <el-tag size="small" effect="light">{{ getSubTypeLabel(row.item.type_code) }}</el-tag>
                <el-tag
                  v-for="ml in row.materialLabels"
                  :key="ml"
                  size="small"
                  type="warning"
                  effect="light"
                >
                  引用 {{ ml }}
                </el-tag>
              </div>
              <el-tag v-if="Number(row.item.full_score) > 0" size="small" type="success" effect="plain">
                ({{ row.item.full_score }} marks)
              </el-tag>
            </div>

            <div v-if="(row.item.text || []).length" class="topic-info-section">
              <div class="topic-info-content">
                <WeixueRenderVue :model-value="row.item.text" />
              </div>
            </div>

            <!-- Choice options inside structured -->
            <div
              v-if="row.item.type_code === 'single_choice' || row.item.type_code === 'multiple_choice'"
              class="topic-info-section"
            >
              <div v-if="row.item.type_code === 'single_choice'" class="radio-topic">
                <el-radio
                  v-for="(opt, oidx) in row.item.options || []"
                  :key="oidx"
                  :model-value="Boolean(opt.is_right)"
                  :value="true"
                  class="choice-option"
                  :class="{ 'is-right': opt.is_right }"
                >
                  <span class="opt-letter">{{ String.fromCharCode(65 + Number(oidx)) }}.</span>
                  <WeixueRenderVue class="choice-option-render" :model-value="opt.text || []" />
                </el-radio>
              </div>
              <div v-else class="multiple-topic">
                <el-checkbox
                  v-for="(opt, oidx) in row.item.options || []"
                  :key="oidx"
                  :model-value="Boolean(opt.is_right)"
                  class="choice-option"
                  :class="{ 'is-right': opt.is_right }"
                >
                  <span class="opt-letter">{{ String.fromCharCode(65 + Number(oidx)) }}.</span>
                  <WeixueRenderVue class="choice-option-render" :model-value="opt.text || []" />
                </el-checkbox>
              </div>
              <div class="choice-answer-strip" title="点击定位左侧答案页" @click.stop="emit('focusAnswer', item)">
                <span class="topic-info_p-label">参考答案</span>
                <span class="choice-ans-letters">{{ choiceRightLetters(row.item) }}</span>
              </div>
            </div>

            <!-- Fill-blank answers -->
            <div
              v-else-if="row.item.type_code === 'fill_blank' && (row.item.blanks || []).length"
              class="topic-info-section answer-section clickable-answer"
              title="点击定位左侧答案页"
              @click.stop="emit('focusAnswer', item)"
            >
              <div class="topic-info-p">
                <span class="topic-info_p-label">参考答案</span>
                <div class="topic-info-p-content" style="display:flex;flex-wrap:wrap;gap:6px 12px;">
                  <span v-for="(bl, bi) in row.item.blanks" :key="bl.key || bi">
                    <el-tag size="small" type="success" effect="plain">{{ bl.name || ('填空 ' + (bi + 1)) }}</el-tag>
                    <strong style="margin-left:4px;">{{ bl.answer }}</strong>
                  </span>
                </div>
                <span v-if="meta.answer_page" class="ans-jump-hint">p.{{ meta.answer_page }} ↗</span>
              </div>
            </div>

            <!-- Non-choice answer -->
            <div
              v-else-if="(row.item.answer || []).length"
              class="topic-info-section answer-section clickable-answer"
              title="点击定位左侧答案页"
              @click.stop="emit('focusAnswer', item)"
            >
              <div class="topic-info-p">
                <span class="topic-info_p-label">参考答案</span>
                <div class="topic-info-p-content">
                  <WeixueRenderVue :model-value="row.item.answer" />
                </div>
                <span v-if="meta.answer_page" class="ans-jump-hint">p.{{ meta.answer_page }} ↗</span>
              </div>
            </div>

            <!-- Marking points for short_answer -->
            <div v-if="(row.item.marking_points || []).length" class="marking-points-box">
              <div class="marking-points-title">【评分要点】</div>
              <div v-for="(mp, mi) in row.item.marking_points" :key="mp.key || mi" class="marking-point-row">
                <el-tag size="small" type="info" effect="plain">{{ mp.key }}</el-tag>
                <span class="mp-text">{{ mp.text }}</span>
                <el-tag size="small" type="success" effect="light">+{{ mp.score }} 分</el-tag>
              </div>
            </div>

            <!-- Analysis -->
            <div
              v-if="(row.item.analysis || []).length"
              class="topic-info-extra clickable-analysis"
              title="点击定位左侧解析文档"
              @click.stop="emit('focusAnalysis', item)"
            >
              <div class="info-row">
                <span class="info-label">【题目解析】</span>
                <div class="info-content">
                  <WeixueRenderVue :model-value="row.item.analysis" />
                </div>
                <span v-if="meta.analysis_page || meta.analysis_doc" class="ana-jump-hint">
                  {{ meta.analysis_page ? `解析文档 p.${meta.analysis_page}` : '解析文档（题目位置待定位）' }} ↗
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </template>

    <!-- ShortAnswerTopic layout -->
    <template v-else>
      <div v-if="(item.content || []).length" class="topic-content">
        <div class="topic-content_label">【公共题干 / 背景材料】</div>
        <div class="topic-content_text">
          <WeixueRenderVue :model-value="item.content || []" />
        </div>
      </div>

      <div class="topic-info-list">
        <div class="topic-info-total">下属小问 (共 {{ itemList.length }} 问)</div>
        <div v-for="(sub, subidx) in itemList" :key="sub.id ?? subidx" class="topic-info-block short-sub">
          <div class="sub-head">
            <el-tag size="small" type="info" effect="plain">第 ({{ Number(subidx) + 1 }}) 问</el-tag>
          </div>
          <div v-if="(sub.text || []).length" class="topic-info-section">
            <div class="topic-info_label">【小问题干】</div>
            <div class="topic-info-content">
              <WeixueRenderVue :model-value="sub.text || []" />
            </div>
          </div>
          <div
            v-if="(sub.answer || []).length"
            class="topic-info-section answer-section clickable-answer"
            title="点击定位左侧答案页"
            @click.stop="emit('focusAnswer', item)"
          >
            <div class="topic-info-p">
              <span class="topic-info_p-label">参考答案</span>
              <div class="topic-info-p-content">
                <WeixueRenderVue :model-value="sub.answer || []" />
              </div>
              <span v-if="meta.answer_page" class="ans-jump-hint">p.{{ meta.answer_page }} ↗</span>
            </div>
          </div>
          <div
            v-if="(sub.analysis || []).length"
            class="topic-info-extra clickable-analysis"
            title="点击定位左侧解析文档"
            @click.stop="emit('focusAnalysis', item)"
          >
            <div class="info-row">
              <span class="info-label">【题目解析】</span>
              <div class="info-content">
                <WeixueRenderVue :model-value="sub.analysis || []" />
              </div>
              <span v-if="meta.analysis_page || meta.analysis_doc" class="ana-jump-hint">
                {{ meta.analysis_page ? `解析文档 p.${meta.analysis_page}` : '解析文档（题目位置待定位）' }} ↗
              </span>
            </div>
          </div>
        </div>
      </div>
    </template>

    <!-- Association Info (TopicInfo) -->
    <div class="topic-assoc">
      <span class="info-label">【关联】</span>
      <span class="assoc-sub">学科：</span>
      <el-tag size="small" class="mr-8">{{ subjectLabel }}</el-tag>
      <span class="assoc-sub">章节：</span>
      <el-tag size="small" type="warning" effect="plain" class="mr-8">{{ meta.chapter_path || meta.node_name }}</el-tag>
      <span class="assoc-sub">业务标签：</span>
      <el-tag size="small" type="danger" effect="plain" class="mr-8">{{ meta.qnum ? `第${meta.qnum}题` : `#${meta.seq}` }}</el-tag>
      <span v-if="meta.dedup?.is_duplicated" class="dup-alert">
        线上查重命中：{{ JSON.stringify(meta.dedup.exercise_infos) }}
      </span>
    </div>

    <div v-if="meta.note" class="note-bar">备注：{{ meta.note }}</div>

    <!-- TopicFooter -->
    <div class="topic-footer">
      <span>原书页码：{{ meta.page ? `p.${meta.page}` : meta.source_ready === false ? '原页未就绪' : '待定位' }}</span>
      <span>难度分级：{{ meta.level }}</span>
      <span v-if="meta.online_id">线上ID：<code>{{ meta.online_id }}</code><template v-if="meta.online_cv_id">（cv {{ meta.online_cv_id }}）</template></span>
      <span>题目标题：<code>{{ exercise.title }}</code></span>
    </div>

    <div v-if="showPreview && inlineDraft" class="real-preview-panel" @click.stop>
      <div class="real-preview-head">
        <span>正式录题效果（对齐 /question-manage/data-source/source-manage · {{ typeLabel }}）</span>
        <div style="display:flex;gap:8px;align-items:center;">
          <el-tag size="small" type="warning" effect="plain">上下对照 · 可直接改并保存</el-tag>
          <el-button type="primary" size="small" @click="saveInline">保存录题修改</el-button>
        </div>
      </div>
      <div class="real-preview-body">
        <div class="sm-meta-strip">
          <span><strong>学科：</strong>必修数学 (9)</span>
          <span><strong>业务标签：</strong><el-input v-model="inlineDraft._meta.node_name" size="small" style="width:210px" /></span>
          <span><strong>业务标题(序号)：</strong><el-input v-model="inlineSeq" size="small" style="width:70px" /></span>
          <span><strong>题目标题：</strong><el-input v-model="inlineDraft.exercise.title" size="small" style="width:240px" /></span>
        </div>

        <template v-if="inlineDraft.type === 'single_choice' || inlineDraft.type === 'multiple_choice'">
          <div v-for="(sq, sidx) in inlineDraft.exercise.item_list" :key="`il-${sidx}`" class="sm-section">
            <div class="sm-label">1. 题干</div>
            <WeixueEditor v-model="sq.text" :enabled-tools="['latexFormula', 'freeLayout', 'paragraphNumber']" />
            <div class="sm-label" style="margin-top:12px;">2. 选项列表</div>
            <div v-for="(opt, oidx) in sq.options || []" :key="`ilo-${oidx}`" class="sm-opt-row">
              <el-radio
                v-if="inlineDraft.type === 'single_choice'"
                :model-value="Boolean(opt.is_right)"
                :value="true"
                @change="setInlineRadio(sq, Number(oidx))"
              />
              <el-checkbox v-else v-model="opt.is_right" />
              <span class="sm-opt-letter">{{ String.fromCharCode(65 + Number(oidx)) }}</span>
              <div style="flex:1;min-width:0;">
                <WeixueEditor v-model="opt.text" :enabled-tools="['latexFormula']" />
              </div>
            </div>
            <div class="sm-label" style="margin-top:12px;">3. 题目解析</div>
            <WeixueEditor v-model="sq.analysis" :enabled-tools="['latexFormula']" />
          </div>
        </template>

        <template v-else>
          <div v-if="(inlineDraft.content || []).length" class="sm-section">
            <div class="sm-label">1. 公共题干 / 背景材料</div>
            <WeixueEditor v-model="inlineDraft.content" :enabled-tools="['latexFormula', 'paragraphNumber']" />
          </div>
          <div v-for="(sq, sidx) in inlineDraft.exercise.item_list" :key="`ils-${sidx}`" class="sm-sub-box">
            <div class="sm-sub-title">第 ({{ Number(sidx) + 1 }}) 问</div>
            <div class="sm-label">小问题干</div>
            <WeixueEditor v-model="sq.text" :enabled-tools="['latexFormula', 'paragraphNumber']" />
            <div class="sm-label" style="margin-top:10px;"><span style="color:#ef4444">*</span> 参考答案</div>
            <WeixueEditor v-model="sq.answer" :enabled-tools="['latexFormula']" />
            <div class="sm-label" style="margin-top:10px;">题目解析（选填）</div>
            <WeixueEditor v-model="sq.analysis" :enabled-tools="['latexFormula']" />
          </div>
        </template>
      </div>
    </div>

    <pre v-if="showJson" class="json-box" @click.stop>{{ cleanJson }}</pre>
  </div>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import {
  NON_ANSWERABLE_TYPES,
  buildStructuredDisplayList,
  formatSourceRange,
  getCountableItems,
  getSourceQuestionRange,
  getSubTypeLabel,
} from '../utils/structured'

const props = defineProps<{
  item: any
  order: number
  isActive?: boolean
  activeMode?: 'question' | 'answer' | 'analysis'
}>()

const emit = defineEmits<{
  (e: 'edit', item: any): void
  (e: 'viewPage', item: any): void
  (e: 'focusQuestion', item: any): void
  (e: 'focusAnswer', item: any): void
  (e: 'focusAnalysis', item: any): void
  (e: 'setStatus', id: string, status: string): void
  (e: 'saveInline', updated: any): void
}>()

const showJson = ref(false)
const showPreview = ref(false)
const inlineDraft = ref<any>(null)

const inlineSeq = computed({
  get: () => inlineDraft.value?.exercise?.business_title_map?.[0]?.title ?? inlineDraft.value?._meta?.seq ?? '',
  set: (v: string) => {
    if (!inlineDraft.value) return
    inlineDraft.value._meta.seq = v
    inlineDraft.value.exercise.business_title_map = [{ subject_id: 9, title: v }]
  },
})

function toggleAuthoringPreview() {
  showPreview.value = !showPreview.value
  if (showPreview.value) {
    inlineDraft.value = JSON.parse(JSON.stringify(props.item))
    if (!Array.isArray(inlineDraft.value.content)) inlineDraft.value.content = []
    for (const sq of inlineDraft.value.exercise?.item_list || []) {
      if (!Array.isArray(sq.text)) sq.text = []
      if (!Array.isArray(sq.answer)) sq.answer = []
      if (!Array.isArray(sq.analysis)) sq.analysis = []
    }
  }
}

function setInlineRadio(sq: any, rightIdx: number) {
  (sq.options || []).forEach((o: any, i: number) => {
    o.is_right = i === rightIdx
  })
}

function saveInline() {
  if (!inlineDraft.value) return
  for (const sq of inlineDraft.value.exercise?.item_list || []) {
    if (Array.isArray(sq.options)) {
      for (const opt of sq.options) opt.text_json = opt.text
    }
    if (NON_ANSWERABLE_TYPES.has(sq.type_code)) {
      delete sq.relationTags
    } else {
      sq.relationTags = [
        {
          subject: { id: 9, name: '必修数学' },
          subject_tag: [{ node_id: 0, node_name: inlineDraft.value._meta.node_name }],
        },
      ]
    }
  }
  emit('saveInline', JSON.parse(JSON.stringify(inlineDraft.value)))
}
const exercise = computed(() => props.item.exercise || {})
const meta = computed(() => props.item._meta || {})
const itemList = computed(() => exercise.value.item_list || [])
const isChoice = computed(() => props.item.type === 'single_choice' || props.item.type === 'multiple_choice')
const isStructured = computed(() => props.item.type === 'structured')

const structuredRows = computed(() => (isStructured.value ? buildStructuredDisplayList(itemList.value) : []))
const countableItems = computed(() => getCountableItems(itemList.value))
const countableCount = computed(() => countableItems.value.length)
const totalFullScore = computed(() => {
  const sum = countableItems.value.reduce(
    (acc, sq) => acc + (Number(sq.full_score) > 0 ? Number(sq.full_score) : 0),
    0
  )
  return Math.round(sum * 100) / 100
})
const hasAnyFullScore = computed(() => countableItems.value.some((sq) => Number(sq.full_score) > 0))
const rangeText = computed(() => formatSourceRange(getSourceQuestionRange(props.item)))
const hasInstruction = computed(() => {
  if (Array.isArray(props.item?.instruction_json) && props.item.instruction_json.length > 0) return true
  return Boolean(String(props.item?.instruction_text || '').trim())
})

const typeLabel = computed(() => {
  if (props.item.type === 'single_choice') return '单选题'
  if (props.item.type === 'multiple_choice') return '多选题'
  if (props.item.type === 'structured') return '结构题'
  return '简答题'
})

const businessTitle = computed(() => {
  const arr = exercise.value.business_title_map || []
  return arr[0]?.title || meta.value.seq || '无'
})

const subjectLabel = computed(() => {
  const firstCountable = itemList.value.find((sq: any) => !NON_ANSWERABLE_TYPES.has(sq?.type_code))
  return firstCountable?.relationTags?.[0]?.subject?.name || 'DSE > 必修数学'
})

function choiceRightLetters(sub: any) {
  const letters = (sub?.options || [])
    .map((o: any, i: number) => (o?.is_right ? String.fromCharCode(65 + Number(i)) : ''))
    .filter(Boolean)
  return letters.length ? letters.join(', ') : '未标注'
}

const cleanJson = computed(() => {
  const copy = {
    type: props.item.type,
    content: props.item.content || [],
    exercise: props.item.exercise,
  }
  return JSON.stringify(copy, null, 2)
})
</script>

<style scoped>
.topic-card {
  position: relative;
  padding: 0 16px 16px;
  font-size: 14px;
  background-color: #fff;
  border: 1px solid #e5e7eb;
  border-radius: 4px;
  margin-bottom: 14px;
  cursor: pointer;
  transition: all 0.2s;
}
.topic-card:first-child {
  margin-top: 14px;
}
.topic-card:hover {
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}
.topic-card.is-linked-question {
  border-color: #3b82f6;
  box-shadow: 0 0 0 2px rgba(59, 130, 246, 0.16);
}
.topic-card.is-linked-answer {
  border-color: #16a34a;
  box-shadow: 0 0 0 2px rgba(22, 163, 74, 0.16);
}
.topic-card.is-linked-analysis {
  border-color: #7c3aed;
  box-shadow: 0 0 0 2px rgba(124, 58, 237, 0.16);
}
.topic-card.status-approved {
  border-left: 4px solid #16a34a;
}
.topic-card.status-needs_edit {
  border-left: 4px solid #d97706;
}
.topic-card.status-skipped {
  border-left: 4px solid #9ca3af;
  opacity: 0.72;
}

.topic-header {
  position: sticky;
  top: 0;
  z-index: 12;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin: 0 -16px;
  padding: 12px 16px 10px;
  background-color: #fff;
  border-bottom: 1px solid #e5e7eb;
  border-radius: 4px 4px 0 0;
  box-shadow: 0 2px 6px rgba(15, 23, 42, 0.06);
}
.header-left,
.header-right {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 4px;
}
.header-left_index {
  display: inline-block;
  min-width: 24px;
  font-weight: 700;
  color: #1f2937;
  margin-right: 4px;
}
.sep {
  color: #d1d5db;
  margin: 0 8px;
}
.meta-label {
  font-size: 13px;
  color: #6b7280;
}
.meta-val {
  font-size: 13px;
  color: #374151;
  font-weight: 600;
}
.ml-10 {
  margin-left: 8px;
}
.ml-8 {
  margin-left: 6px;
}
.mr-8 {
  margin-right: 8px;
}

.topic-content {
  margin-top: 12px;
  padding: 10px 12px;
  background: #f9fafb;
  border-radius: 4px;
}
.topic-content_label,
.topic-info_label {
  font-size: 13px;
  font-weight: 600;
  color: #4b5563;
  margin-bottom: 4px;
}
.topic-info-list {
  margin-top: 10px;
}
.topic-info-total {
  font-size: 13px;
  color: #6b7280;
  margin-bottom: 8px;
}
.topic-info-block {
  margin-top: 8px;
}
.short-sub {
  padding: 10px 12px;
  background: #fafafa;
  border: 1px solid #eef0f3;
  border-radius: 4px;
}
.sub-head {
  margin-bottom: 6px;
}
.topic-info-section {
  margin-top: 8px;
}
.radio-topic,
.multiple-topic {
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.choice-option {
  align-items: flex-start;
  height: auto;
  margin-right: 0;
  white-space: normal;
  padding: 4px 8px;
  border-radius: 4px;
}
.choice-option.is-right {
  background: #f0fdf4;
}
.choice-option :deep(.el-radio__label),
.choice-option :deep(.el-checkbox__label) {
  display: flex;
  align-items: flex-start;
  gap: 6px;
  line-height: 1.5;
  white-space: normal;
}
.opt-letter {
  font-weight: 600;
  color: #374151;
}
.choice-option-render :deep(.WXE-block-normal) {
  margin: 0;
}

.topic-info-p {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  background: #f0fdf4;
  border: 1px solid #dcfce7;
  border-radius: 4px;
  padding: 8px 10px;
  cursor: pointer;
  transition: border-color 0.15s, background-color 0.15s;
}
.clickable-answer:hover .topic-info-p,
.choice-answer-strip:hover {
  border-color: #86efac;
  background: #ecfdf5;
}
.choice-answer-strip {
  display: flex;
  align-items: center;
  gap: 10px;
  background: #f0fdf4;
  border: 1px solid #dcfce7;
  border-radius: 4px;
  padding: 7px 10px;
  cursor: pointer;
  transition: border-color 0.15s, background-color 0.15s;
}
.choice-ans-letters {
  font-weight: 700;
  color: #15803d;
}
.ans-jump-hint {
  margin-left: auto;
  font-size: 11.5px;
  color: #16a34a;
  font-weight: 600;
  flex-shrink: 0;
}
.topic-info_p-label {
  flex-shrink: 0;
  font-size: 12px;
  font-weight: 700;
  color: #15803d;
  padding: 2px 6px;
  background: #dcfce7;
  border-radius: 4px;
}
.topic-info-p-content {
  flex: 1;
  min-width: 0;
}

.topic-info-extra {
  margin-top: 10px;
  padding: 8px 10px;
  border-top: 1px dashed #e5e7eb;
  border-radius: 4px;
  transition: background-color 0.15s, border-color 0.15s;
}
.clickable-analysis {
  cursor: pointer;
  border: 1px solid #ede9fe;
  background: #faf5ff;
}
.clickable-analysis:hover {
  border-color: #c4b5fd;
  background: #f5f3ff;
}
.info-content {
  flex: 1;
  min-width: 0;
}
.ana-jump-hint {
  margin-left: auto;
  font-size: 11.5px;
  color: #7c3aed;
  font-weight: 600;
  flex-shrink: 0;
}
.info-row {
  display: flex;
  gap: 8px;
  align-items: flex-start;
}
.info-label {
  font-size: 13px;
  font-weight: 600;
  color: #4b5563;
  flex-shrink: 0;
}
.topic-assoc {
  margin-top: 12px;
  padding-top: 10px;
  border-top: 1px dashed #e5e7eb;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 4px;
  font-size: 13px;
}
.assoc-sub {
  color: #6b7280;
}
.dup-alert {
  margin-left: 8px;
  color: #dc2626;
  font-size: 12px;
  font-weight: 600;
}
.note-bar {
  margin-top: 8px;
  padding: 6px 10px;
  background: #fffbeb;
  border: 1px solid #fde68a;
  border-radius: 4px;
  font-size: 12.5px;
  color: #b45309;
}
.topic-footer {
  margin-top: 10px;
  padding-top: 8px;
  border-top: 1px solid #f0f2f5;
  font-size: 12px;
  color: #9ca3af;
  display: flex;
  flex-wrap: wrap;
  gap: 18px;
}
.json-box {
  margin-top: 10px;
  padding: 12px;
  background: #0f172a;
  color: #e2e8f0;
  border-radius: 6px;
  font-size: 12px;
  max-height: 360px;
  overflow: auto;
  white-space: pre;
}
.real-preview-panel {
  margin-top: 12px;
  border: 1px solid #bfdbfe;
  border-radius: 6px;
  background: #fff;
  overflow: hidden;
}
.real-preview-head {
  padding: 8px 14px;
  background: #eff6ff;
  border-bottom: 1px solid #bfdbfe;
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 12.5px;
  font-weight: 600;
  color: #1d4ed8;
}
.real-preview-body {
  padding: 16px 20px;
  background: #fff;
  font-size: 15px;
  line-height: 1.7;
}
.pv-options {
  margin-top: 12px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.pv-opt {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  padding: 8px 12px;
  border: 1px solid #e5e7eb;
  border-radius: 6px;
  background: #fff;
}
.pv-opt-right {
  border-color: #86efac;
  background: #f0fdf4;
}
.pv-opt-badge {
  width: 24px;
  height: 24px;
  border-radius: 999px;
  background: #f3f4f6;
  color: #374151;
  font-weight: 700;
  font-size: 13px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}
.pv-opt-right .pv-opt-badge {
  background: #16a34a;
  color: #fff;
}
.pv-opt-text {
  flex: 1;
  min-width: 0;
}
.pv-material {
  margin-bottom: 14px;
  padding: 12px 14px;
  background: #f8fafc;
  border-left: 3px solid #3b82f6;
  border-radius: 4px;
}
.pv-short-item + .pv-short-item {
  margin-top: 14px;
  padding-top: 14px;
  border-top: 1px dashed #e5e7eb;
}
.pv-q-idx {
  font-weight: 700;
  color: #1f2937;
  margin-bottom: 6px;
}
.pv-q-answer-box {
  margin-top: 12px;
  padding: 10px 14px;
  border-radius: 6px;
  background: #f0fdf4;
  border: 1px solid #bbf7d0;
}
.pv-ans-label {
  font-size: 12px;
  font-weight: 700;
  color: #15803d;
  margin-bottom: 4px;
}
.pv-analysis {
  margin-top: 10px;
  padding: 10px 14px;
  border-radius: 6px;
  background: #fffbeb;
  border: 1px solid #fde68a;
  font-size: 13.5px;
}
.sm-meta-strip {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  align-items: center;
  padding: 10px 12px;
  background: #f8fafc;
  border: 1px solid #e5e7eb;
  border-radius: 6px;
  margin-bottom: 14px;
  font-size: 13px;
}
.sm-label {
  font-size: 13px;
  font-weight: 600;
  color: #374151;
  margin-bottom: 6px;
}
.sm-opt-row {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  margin-bottom: 10px;
}
.sm-opt-letter {
  font-weight: 700;
  margin-top: 8px;
  min-width: 18px;
}
.sm-sub-box {
  border: 1px solid #e5e7eb;
  border-radius: 6px;
  padding: 12px 14px;
  background: #fafbfc;
  margin-top: 10px;
}
.sm-sub-title {
  font-weight: 700;
  font-size: 13.5px;
  margin-bottom: 8px;
  color: #1f2937;
}
.structured-common {
  background: #f0fdf4;
  border: 1px solid #bbf7d0;
  border-radius: 6px;
  padding: 10px 12px;
  margin-bottom: 12px;
}
.structured-range-row {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-bottom: 6px;
}
.structured-total-bar {
  display: flex;
  align-items: center;
  gap: 8px;
}
.structured-material-box {
  background: #fffbeb;
  border: 1px solid #fde68a;
  border-radius: 6px;
  padding: 10px 12px;
  margin-bottom: 10px;
}
.structured-material-head {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 6px;
}
.structured-material-no {
  font-weight: 700;
  font-size: 13px;
  color: #92400e;
}
.structured-stem-box {
  background: #f8fafc;
  border-left: 3px solid #3b82f6;
  border-radius: 4px;
  padding: 8px 12px;
  margin-bottom: 10px;
}
.structured-stem-head {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 6px;
  margin-bottom: 4px;
}
.structured-sub-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
}
.structured-sub-head-left {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 6px;
}
.marking-points-box {
  margin-top: 8px;
  padding: 8px 10px;
  background: #f0f9ff;
  border: 1px solid #bae6fd;
  border-radius: 6px;
}
.marking-points-title {
  font-size: 12.5px;
  font-weight: 700;
  color: #0369a1;
  margin-bottom: 6px;
}
.marking-point-row {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
  margin-bottom: 4px;
}
.mp-text {
  flex: 1;
}
</style>
