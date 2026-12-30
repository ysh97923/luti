<template>
  <div class="changes-shell">
    <!-- Top Header -->
    <header class="changes-header">
      <div class="ch-left">
        <el-button size="small" plain @click="emit('back')">← 返回首页</el-button>
        <div class="ch-brand">
          <span class="ch-badge">0.1.15 已调整</span>
          <div>
            <h1 class="ch-title">教师资源 0.1.15 全部已调整题目筛选台</h1>
            <p class="ch-sub" v-if="summary">
              覆盖全部 {{ summary.totalBooks }} 套教师资源 ·
              全量已调整 <strong>{{ summary.totalAdjusted.toLocaleString() }}</strong> 题（其中重点实质调整
              <strong>{{ summary.totalKeyAdjusted.toLocaleString() }}</strong> 题 · 仅简答规范化
              {{ summary.totalRoutineOnly.toLocaleString() }} 题 · 未改动跳过
              {{ summary.totalUntouched.toLocaleString() }} 题）· 生成时间 {{ summary.generatedAt }}
            </p>
          </div>
        </div>
      </div>
      <div class="ch-actions">
        <el-button size="small" type="warning" plain @click="emit('openAudit')">
          0.1.15 排错看板
        </el-button>
        <el-button size="small" @click="showOverview = !showOverview">
          {{ showOverview ? '收起KPI' : '展开KPI' }}
        </el-button>
        <el-button size="small" @click="showBookMatrix = !showBookMatrix">
          {{ showBookMatrix ? '收起12册汇总' : '展开12册汇总 (12)' }}
        </el-button>
        <el-button size="small" @click="showDocPane = !showDocPane">
          {{ showDocPane ? '收起左栏原书' : '展开左栏原书' }}
        </el-button>
        <el-button size="small" type="primary" plain @click="exportFiltered('csv')">导出当前筛选 CSV</el-button>
        <el-button size="small" plain @click="exportFiltered('json')">导出 JSON</el-button>
        <el-button size="small" :loading="loadingSummary" @click="reloadAll">刷新</el-button>
      </div>
    </header>

    <div v-if="summaryError" class="changes-error-box">
      <el-alert :title="summaryError" type="error" show-icon :closable="false" />
    </div>

    <div v-if="staleNotice" class="stale-banner">
      <span class="stale-text">
        🔄 检测到后台调整索引已更新（最新生成时间：<strong>{{ staleNotice }}</strong>，当前页面为 {{ summary?.generatedAt }}）
      </span>
      <el-button size="small" type="primary" :loading="loadingSummary" @click="reloadAll">立即刷新</el-button>
      <el-button size="small" link @click="staleNotice = ''">暂不提示</el-button>
    </div>

    <template v-else-if="summary">
      <!-- KPI Cards Strip -->
      <section v-if="showOverview" class="kpi-strip">
        <div
          class="kpi-card primary"
          :class="{ active: fScope === 'key' && fTag === 'all' && fSync === 'all' && fTrans === 'all' }"
          @click="quickSelect({ scope: 'key', tag: 'all', sync: 'all', trans: 'all', qtype: 'all' })"
        >
          <div class="kc-label">重点实质调整题数</div>
          <div class="kc-val">
            {{ summary.totalKeyAdjusted.toLocaleString() }}
            <span class="kc-sub">/ {{ summary.totalAdjusted.toLocaleString() }} 全量</span>
          </div>
          <div class="kc-foot">结构题升级 / 换题型 / 删假题 / 重拆 / 补图 / 表格 / 精修</div>
        </div>

        <div
          class="kpi-card purple"
          :class="{ active: fTag === 'structured_upgrade' }"
          @click="quickSelect({ scope: 'key', tag: 'structured_upgrade', sync: 'all', trans: 'all', qtype: 'all' })"
        >
          <div class="kc-label">结构题就地升级</div>
          <div class="kc-val">{{ (summary.tagCounts?.structured_upgrade || 0).toLocaleString() }}</div>
          <div class="kc-foot">short_answer → structured · 原 ID 就地生效</div>
        </div>

        <div
          class="kpi-card orange"
          :class="{ active: fTag === 'wrong_type_replaced' }"
          @click="quickSelect({ scope: 'key', tag: 'wrong_type_replaced', sync: 'all', trans: 'all', qtype: 'all' })"
        >
          <div class="kc-label">错题型重导替换</div>
          <div class="kc-val">{{ (summary.tagCounts?.wrong_type_replaced || 0).toLocaleString() }}</div>
          <div class="kc-foot">1A_TR 480单选 + 5简答 · 新ID绑定且旧ID已删</div>
        </div>

        <div
          class="kpi-card red"
          :class="{ active: fTag === 'deleted_remote' }"
          @click="quickSelect({ scope: 'key', tag: 'deleted_remote', sync: 'all', trans: 'all', qtype: 'all' })"
        >
          <div class="kc-label">远程已删除旧题</div>
          <div class="kc-val">{{ (summary.tagCounts?.deleted_remote || 0).toLocaleString() }}</div>
          <div class="kc-foot">1A_TR 假题 87 + 3A_TR_CN 历史重复 28（已实删）</div>
        </div>

        <div
          class="kpi-card teal"
          :class="{ active: fTag === 'fig_crop_repair' }"
          @click="quickSelect({ scope: 'key', tag: 'fig_crop_repair', sync: 'all', trans: 'all', qtype: 'all' })"
        >
          <div class="kc-label">配图补裁与高清修复</div>
          <div class="kc-val">{{ (summary.tagCounts?.fig_crop_repair || 0).toLocaleString() }}</div>
          <div class="kc-foot">含题干 / 选项 / 解析 3x 补裁与黑图白底恢复</div>
        </div>

        <div
          class="kpi-card blue"
          :class="{ active: fScope === 'all' && fTag === 'all' }"
          @click="quickSelect({ scope: 'all', tag: 'all', sync: 'all', trans: 'all', qtype: 'all' })"
        >
          <div class="kc-label">全部已调整（含简答规范化）</div>
          <div class="kc-val">{{ summary.totalAdjusted.toLocaleString() }}</div>
          <div class="kc-foot">含简答形态B ({{ (summary.tagCounts?.sa_form_b_norm || 0).toLocaleString() }}) / 形态A ({{ (summary.tagCounts?.sa_form_a_norm || 0).toLocaleString() }})</div>
        </div>
      </section>

      <!-- Collapsible 12-Book Change Matrix -->
      <section v-if="showBookMatrix" class="book-matrix-wrap">
        <div class="bm-head">
          <span class="bm-title">12 套教师资源逐册调整统计（点击任意行下钻该册）</span>
          <el-button v-if="fBook !== 'all'" size="small" link type="primary" @click="fBook = 'all'">
            恢复查看全部 12 册
          </el-button>
        </div>
        <div class="bm-table-scroll">
          <table class="bm-table">
            <thead>
              <tr>
                <th>册次</th>
                <th>教材名称</th>
                <th class="num">线上现存</th>
                <th class="num">重点实质调整</th>
                <th class="num">结构题升级</th>
                <th class="num">错题型替换</th>
                <th class="num">远程已删</th>
                <th class="num">多小问重拆</th>
                <th class="num">配图补裁/修</th>
                <th class="num">原生表格</th>
                <th class="num">专项精修</th>
                <th class="num">仅简答规范</th>
                <th class="num">未改动跳过</th>
              </tr>
            </thead>
            <tbody>
              <tr
                v-for="b in summary.books"
                :key="b.bookId"
                :class="{ selected: fBook === b.bookId }"
                @click="fBook = fBook === b.bookId ? 'all' : b.bookId"
              >
                <td><span class="book-chip">{{ b.bookId }}</span></td>
                <td class="book-name">{{ b.title }}</td>
                <td class="num">{{ b.activeTotal.toLocaleString() }}</td>
                <td class="num strong">{{ b.keyCount.toLocaleString() }}</td>
                <td class="num purple">{{ (b.tagCounts?.structured_upgrade || 0).toLocaleString() }}</td>
                <td class="num orange">{{ (b.tagCounts?.wrong_type_replaced || 0).toLocaleString() }}</td>
                <td class="num bad">{{ (b.tagCounts?.deleted_remote || 0).toLocaleString() }}</td>
                <td class="num">{{ (b.tagCounts?.subpart_split || 0).toLocaleString() }}</td>
                <td class="num teal">{{ (b.tagCounts?.fig_crop_repair || 0).toLocaleString() }}</td>
                <td class="num">{{ (b.tagCounts?.native_table || 0).toLocaleString() }}</td>
                <td class="num">{{ (b.tagCounts?.targeted_fix || 0).toLocaleString() }}</td>
                <td class="num muted">{{ b.routineOnlyCount.toLocaleString() }}</td>
                <td class="num muted">{{ b.untouchedCount.toLocaleString() }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>

      <!-- Sticky Filter Bar + Rounded Pill Tags -->
      <section class="filter-panel">
        <div class="pill-row">
          <button
            type="button"
            class="tag-pill pill-primary"
            :class="{ active: fScope === 'key' && fTag === 'all' }"
            @click="selectPill('key', 'all')"
          >
            全部重点实质调整
            <span class="pill-cnt">{{ summary.totalKeyAdjusted.toLocaleString() }}</span>
          </button>

          <button
            type="button"
            class="tag-pill"
            :class="{ active: fScope === 'all' && fTag === 'all' }"
            @click="selectPill('all', 'all')"
          >
            全部已调整(含简答规范化)
            <span class="pill-cnt">{{ summary.totalAdjusted.toLocaleString() }}</span>
          </button>

          <button
            v-for="t in orderedTags"
            :key="t.key"
            type="button"
            class="tag-pill"
            :class="[{ active: fTag === t.key }, `pill-${t.accent}`]"
            :title="t.desc"
            @click="selectPill(t.tier === 'key' ? 'key' : 'all', t.key)"
          >
            {{ t.label }}
            <span class="pill-cnt">{{ t.count.toLocaleString() }}</span>
          </button>
        </div>

        <div class="controls-row">
          <el-select v-model="fBook" size="small" style="width: 195px" placeholder="选择教材">
            <el-option label="全部 12 套教师资源" value="all" />
            <el-option
              v-for="b in summary.books"
              :key="b.bookId"
              :label="`${b.bookId} (重点${b.keyCount} / 共${b.adjustedTotal})`"
              :value="b.bookId"
            />
          </el-select>

          <el-select v-model="fSync" size="small" style="width: 165px" placeholder="线上同步方式">
            <el-option label="全部处理方式" value="all" />
            <el-option label="原ID就地更新" value="inplace_updated" />
            <el-option label="新导替换旧ID (485)" value="reimported_replaced" />
            <el-option label="远程已删除 (115)" value="deleted_remote" />
          </el-select>

          <el-select v-model="fTrans" size="small" style="width: 195px" placeholder="题型变更">
            <el-option label="全部题型变更" value="all" />
            <el-option label="简答 → 结构题 (1,232)" value="short_answer→structured" />
            <el-option label="多选 → 单选 (480)" value="multiple_choice→single_choice" />
            <el-option label="多选 → 简答 (5)" value="multiple_choice→short_answer" />
            <el-option label="同题型内容/字段更新" value="same" />
            <el-option label="已从远程删除 (115)" value="deleted" />
          </el-select>

          <el-select v-model="fQType" size="small" style="width: 120px" placeholder="当前题型">
            <el-option label="全部题型" value="all" />
            <el-option label="结构题" value="structured" />
            <el-option label="简答题" value="short_answer" />
            <el-option label="单选题" value="single_choice" />
            <el-option label="多选题" value="multiple_choice" />
            <el-option label="已删除" value="deleted" />
          </el-select>

          <el-input
            v-model="fSearch"
            size="small"
            clearable
            style="width: 280px"
            placeholder="搜新/旧线上ID、本地ID、章节、题干、配图或说明..."
          />

          <el-button size="small" plain @click="resetFilters">重置</el-button>
          <span class="match-count">命中 <strong>{{ totalMatched.toLocaleString() }}</strong> 题</span>
        </div>
      </section>

      <!-- Main Split Workbench: Left Original PDF Page | Right Change Cards -->
      <div ref="workbenchRef" class="changes-workbench">
        <div v-if="showDocPane" class="doc-pane-shell" :style="{ width: `${docPaneWidthPx}px` }">
          <DocumentPane
            :active-item="activeFullItem"
            :mode="docMode"
            :current-page="docPage"
            :pages-base-url="activePagesBaseUrl"
            :total-pages="activeTotalPages"
            :answer-pages="activeAnswerPages"
            @set-mode="setDocMode"
            @set-page="p => (docPage = p)"
            @open-modal="openCurrentDocModal"
          />
        </div>
        <div v-if="showDocPane" class="pane-splitter" title="左右拖拽调整对照栏宽度" @mousedown="startResize" />

        <main class="changes-list-pane">
          <div v-if="loadingList" class="loading-box">正在加载已调整题目列表...</div>
          <template v-else>
            <div ref="listScrollRef" class="cards-scroll">
              <article
                v-for="(row, idx) in rows"
                :key="`${row.bookId}::${row.id}`"
                class="change-card"
                :class="[
                  `sync-${row.syncAction}`,
                  { active: activeKey === `${row.bookId}::${row.id}` },
                ]"
                @click="selectCard(row, 'question')"
              >
                <!-- Card Header -->
                <div class="cc-head">
                  <div class="cc-head-left">
                    <span class="cc-idx">{{ (page - 1) * pageSize + idx + 1 }}</span>
                    <el-tag size="small" type="primary" effect="dark">{{ row.bookId }}</el-tag>

                    <el-tag
                      size="small"
                      :type="syncBadgeType(row.syncAction)"
                      effect="plain"
                    >
                      {{ syncActionLabel(row.syncAction) }}
                    </el-tag>

                    <!-- Type Transition Badge -->
                    <span
                      v-if="row.oldType && row.oldType !== row.type && row.type !== 'deleted'"
                      class="type-trans-chip"
                    >
                      {{ typeName(row.oldType) }} → <strong>{{ typeName(row.type) }}</strong>
                    </span>
                    <el-tag v-else size="small" type="info" effect="plain">{{ typeName(row.type) }}</el-tag>

                    <!-- Online IDs -->
                    <el-tag v-if="row.onlineId" size="small" type="success" effect="plain">
                      线上ID: {{ row.onlineId }}
                    </el-tag>
                    <el-tag v-if="row.oldOnlineId" size="small" type="danger" effect="plain">
                      旧ID(已删): {{ row.oldOnlineId }}
                    </el-tag>

                    <span class="cc-id"><code>{{ row.id }}</code></span>
                    <span class="cc-loc" :title="row.chapterPath || `${row.chapter} / ${row.section}`">
                      {{ row.chapter }}<template v-if="row.section"> · {{ row.section }}</template>
                      <template v-if="row.qnum"> · #{{ row.qnum }}</template>
                    </span>
                  </div>

                  <div class="cc-head-right" @click.stop>
                    <template v-if="row.syncAction !== 'deleted_remote'">
                      <el-button size="small" link type="primary" :disabled="!row.page" @click="selectCard(row, 'question')">
                        看原题{{ row.page ? `(p.${row.page})` : '' }}
                      </el-button>
                      <el-button v-if="row.answerPage" size="small" link type="success" @click="selectCard(row, 'answer')">
                        看答案(p.{{ row.answerPage }})
                      </el-button>
                      <el-button v-if="row.analysisPage" size="small" link type="warning" @click="selectCard(row, 'analysis')">
                        看解析(p.{{ row.analysisPage }})
                      </el-button>
                      <el-button size="small" link @click="toggleJson(`${row.bookId}::${row.id}`)">
                        {{ openJsonKeys.has(`${row.bookId}::${row.id}`) ? '隐藏JSON' : '原JSON' }}
                      </el-button>
                      <el-button size="small" type="primary" plain @click="openInWorkbench(row)">
                        三栏核对台 ↗
                      </el-button>
                    </template>
                  </div>
                </div>

                <!-- Adjustment Tags Row -->
                <div class="cc-tags-row">
                  <span
                    v-for="tg in row.tags || []"
                    :key="tg"
                    class="cc-tag-chip"
                    :class="`chip-${tagMeta[tg]?.accent || 'blue'}`"
                  >
                    {{ tagMeta[tg]?.label || tg }}
                  </span>
                </div>

                <!-- Detailed Change Notes Box -->
                <div v-if="(row.notes || []).length" class="cc-notes-box">
                  <div v-for="(nt, ni) in row.notes" :key="ni" class="cc-note-line">
                    <span class="note-dot">•</span>
                    <span>{{ nt }}</span>
                  </div>
                </div>

                <!-- AI Semantic Reason & Plan (when applicable) -->
                <div v-if="row.ai && (row.ai.reason || row.ai.plan)" class="cc-ai-box">
                  <div class="ai-head">
                    <span class="ai-tag">{{ row.ai.label || row.ai.verdict }}</span>
                    <span class="ai-model">{{ row.ai.model || 'Muse Ember 1.1' }}</span>
                  </div>
                  <div v-if="row.ai.reason" class="ai-reason"><strong>判定依据：</strong>{{ row.ai.reason }}</div>
                  <div v-if="row.ai.plan" class="ai-plan"><strong>改造方案：</strong>{{ row.ai.plan }}</div>
                </div>

                <!-- Deleted Item Box -->
                <div v-if="row.syncAction === 'deleted_remote'" class="cc-deleted-box">
                  <div class="del-title">{{ row.title || row.id }}</div>
                  <div class="del-path">{{ row.chapterPath }}</div>
                  <div v-if="row.preview && row.preview !== row.title" class="del-preview">{{ row.preview }}</div>
                </div>

                <!-- Full Live Rendered Question (KaTeX + Native Tables + Structured Hierarchy + Figures) -->
                <div v-else-if="row.fullItem" class="cc-render-box">
                  <div v-if="(row.fullItem.content || []).length" class="render-section">
                    <div class="rs-label">【公共题干 / content】</div>
                    <div class="rs-body">
                      <WeixueRenderVue :model-value="row.fullItem.content" />
                    </div>
                  </div>

                  <div class="render-subs">
                    <div
                      v-for="(sq, sidx) in row.fullItem.exercise?.item_list || []"
                      :key="sidx"
                      class="render-sub-item"
                      :class="{
                        'is-stem-container': sq.type_code === 'question_stem' || sq.type_code === 'material',
                        'is-child-item': Boolean(sq.parent_key),
                      }"
                    >
                      <div class="rsi-head">
                        <span v-if="sq.type_code === 'question_stem'" class="rsi-badge stem-badge">
                          分组容器 question_stem
                        </span>
                        <span v-else-if="sq.type_code === 'material'" class="rsi-badge mat-badge">
                          素材 material
                        </span>
                        <span v-else class="rsi-badge">小问 {{ Number(sidx) + 1 }}</span>

                        <span v-if="sq.label" class="rsi-label-tag">{{ sq.label }}</span>
                        <span v-if="sq.parent_key" class="rsi-parent-tag">归属: {{ sq.parent_key }}</span>
                        <span class="rsi-type">{{ sq.type_code || row.type }}</span>
                        <span v-if="sq.full_score != null" class="rsi-score-tag">{{ sq.full_score }} 分</span>
                      </div>

                      <div v-if="(sq.text || []).length" class="rsi-text">
                        <WeixueRenderVue :model-value="sq.text" />
                      </div>
                      <div v-else class="rsi-empty-text">（小问 text 为 [] · 题面位于上方 content）</div>

                      <!-- Options -->
                      <div v-if="(sq.options || []).length" class="rsi-opts">
                        <div
                          v-for="(opt, oi) in sq.options"
                          :key="oi"
                          class="rsi-opt"
                          :class="{ right: opt.is_right }"
                        >
                          <span class="opt-k">{{ String.fromCharCode(65 + Number(oi)) }}.</span>
                          <div class="opt-v">
                            <WeixueRenderVue :model-value="opt.text || []" />
                          </div>
                          <span v-if="opt.is_right" class="opt-ok">✓</span>
                        </div>
                      </div>

                      <!-- Answer -->
                      <div v-if="Array.isArray(sq.answer) && sq.answer.length && !(sq.options || []).length" class="rsi-ans">
                        <span class="rsi-tag ans">答案</span>
                        <div class="rsi-val"><WeixueRenderVue :model-value="sq.answer" /></div>
                      </div>

                      <!-- Analysis -->
                      <div v-if="Array.isArray(sq.analysis) && sq.analysis.length" class="rsi-ana">
                        <span class="rsi-tag ana">解析</span>
                        <div class="rsi-val"><WeixueRenderVue :model-value="sq.analysis" /></div>
                      </div>
                    </div>
                  </div>
                </div>

                <!-- Expandable Raw JSON -->
                <pre v-if="openJsonKeys.has(`${row.bookId}::${row.id}`)" class="cc-json" @click.stop>{{ formatJson(row.fullItem) }}</pre>
              </article>

              <el-empty v-if="!rows.length" description="当前筛选条件下没有命中已调整题目" />
            </div>

            <div class="changes-pagination">
              <el-pagination
                v-model:current-page="page"
                v-model:page-size="pageSize"
                :total="totalMatched"
                :page-sizes="[10, 20, 50, 100]"
                size="small"
                background
                layout="total, sizes, prev, pager, next, jumper"
              />
            </div>
          </template>
        </main>
      </div>
    </template>

    <!-- Fullscreen Original Page Zoom Modal -->
    <el-dialog v-model="pageModalOpen" :title="pageModalTitle" width="960px" top="3vh">
      <div style="text-align: center; background: #e5e7eb; padding: 12px; max-height: 82vh; overflow: auto">
        <img v-if="pageModalSrc" :src="pageModalSrc" style="max-width: 100%; height: auto" />
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import DocumentPane, { type DocMode } from './DocumentPane.vue'

const emit = defineEmits<{
  (e: 'back'): void
  (e: 'openAudit'): void
}>()

const summary = ref<any>(null)
const summaryError = ref('')
const loadingSummary = ref(false)
const loadingList = ref(false)
const staleNotice = ref('')
let staleTimer: any = null

const showOverview = ref(true)
const showBookMatrix = ref(false)
const showDocPane = ref(true)
const docPaneWidthPx = ref(420)
const workbenchRef = ref<HTMLElement | null>(null)
const listScrollRef = ref<HTMLElement | null>(null)

// Filters (default: key substantive adjustments)
const fScope = ref<'key' | 'all'>('key')
const fBook = ref('all')
const fTag = ref('all')
const fSync = ref('all')
const fTrans = ref('all')
const fQType = ref('all')
const fSearch = ref('')
const page = ref(1)
const pageSize = ref(20)

const rows = ref<any[]>([])
const totalMatched = ref(0)
const activeKey = ref('')
const activeRow = ref<any | null>(null)
const docMode = ref<DocMode>('question')
const docPage = ref(0)
const openJsonKeys = ref<Set<string>>(new Set())

const pageModalOpen = ref(false)
const pageModalTitle = ref('')
const pageModalSrc = ref('')

let searchTimer: any = null

const tagMeta = computed<Record<string, any>>(() => summary.value?.tagMeta || {})

const TAG_ORDER = [
  'vision_fig_repair',
  'structured_upgrade',
  'wrong_type_replaced',
  'deleted_remote',
  'subpart_split',
  'fig_crop_repair',
  'native_table',
  'swallowed_latex_fix',
  'targeted_fix',
  'sa_form_b_norm',
  'sa_form_a_norm',
]

const orderedTags = computed(() => {
  const tc = summary.value?.tagCounts || {}
  const tm = tagMeta.value
  return TAG_ORDER.filter((k) => tm[k]).map((k) => ({
    key: k,
    label: tm[k].label,
    tier: tm[k].tier,
    accent: tm[k].accent,
    desc: tm[k].desc,
    count: Number(tc[k] || 0),
  }))
})

const activeFullItem = computed(() => activeRow.value?.fullItem || null)
const activePagesBaseUrl = computed(() => {
  const fi = activeFullItem.value
  if (fi?._meta?.page_base) return fi._meta.page_base
  if (activeRow.value?.bookId) return `/workspaces/${activeRow.value.bookId}/wb/pages_3x`
  return ''
})
const activeTotalPages = computed(() => Number(activeFullItem.value?._meta?.total_pages || 0))
const activeAnswerPages = computed<number[]>(() => {
  const m = activeFullItem.value?._meta
  if (Array.isArray(m?.chapter_answer_pages) && m.chapter_answer_pages.length) return m.chapter_answer_pages
  return m?.answer_page ? [Number(m.answer_page)] : []
})

function buildQueryString(includePage = true) {
  const params = new URLSearchParams()
  params.set('scope', fScope.value)
  if (fBook.value !== 'all') params.set('book', fBook.value)
  if (fTag.value !== 'all') params.set('tag', fTag.value)
  if (fSync.value !== 'all') params.set('sync', fSync.value)
  if (fTrans.value !== 'all') params.set('trans', fTrans.value)
  if (fQType.value !== 'all') params.set('qtype', fQType.value)
  if (fSearch.value.trim()) params.set('q', fSearch.value.trim())
  if (includePage) {
    params.set('page', String(page.value))
    params.set('pageSize', String(pageSize.value))
  }
  return params.toString()
}

async function fetchSummary() {
  loadingSummary.value = true
  summaryError.value = ''
  try {
    const resp = await fetch(`/api/tr-changes/summary?t=${Date.now()}`)
    if (!resp.ok) throw new Error('尚未生成调整索引，请先运行 scripts/build_tr_0115_changes.py')
    summary.value = await resp.json()
    staleNotice.value = ''
  } catch (e: any) {
    summaryError.value = e?.message || '加载已调整题目汇总失败'
  } finally {
    loadingSummary.value = false
  }
}

async function checkIndexFreshness() {
  if (!summary.value?.generatedAt || loadingSummary.value || document.hidden) return
  try {
    const resp = await fetch(`/api/tr-changes/summary?t=${Date.now()}`)
    if (!resp.ok) return
    const latest = await resp.json()
    if (latest?.generatedAt && latest.generatedAt !== summary.value.generatedAt) {
      staleNotice.value = latest.generatedAt
    }
  } catch {
    // Silent background freshness check
  }
}

function handleVisibilityCheck() {
  if (!document.hidden) checkIndexFreshness()
}

async function fetchPage() {
  if (!summary.value) return
  loadingList.value = true
  try {
    const qs = buildQueryString(true)
    const resp = await fetch(`/api/tr-changes/query?${qs}&t=${Date.now()}`)
    const data = await resp.json()
    rows.value = data.items || []
    totalMatched.value = Number(data.total || 0)
    if (listScrollRef.value) listScrollRef.value.scrollTop = 0
    const firstActive = rows.value.find((r) => r.fullItem) || rows.value[0]
    if (firstActive) {
      selectCard(firstActive, 'question')
    } else {
      activeRow.value = null
      activeKey.value = ''
      docPage.value = 0
    }
  } finally {
    loadingList.value = false
  }
}

async function reloadAll() {
  await fetchSummary()
  await fetchPage()
}

function selectPill(scope: 'key' | 'all', tag: string) {
  fScope.value = scope
  fTag.value = tag
}

function quickSelect(opts: {
  scope?: 'key' | 'all'
  tag?: string
  sync?: string
  trans?: string
  qtype?: string
}) {
  if (opts.scope !== undefined) fScope.value = opts.scope
  if (opts.tag !== undefined) fTag.value = opts.tag
  if (opts.sync !== undefined) fSync.value = opts.sync
  if (opts.trans !== undefined) fTrans.value = opts.trans
  if (opts.qtype !== undefined) fQType.value = opts.qtype
}

function resetFilters() {
  fScope.value = 'key'
  fBook.value = 'all'
  fTag.value = 'all'
  fSync.value = 'all'
  fTrans.value = 'all'
  fQType.value = 'all'
  fSearch.value = ''
  page.value = 1
}

function selectCard(row: any, mode: DocMode) {
  activeRow.value = row
  activeKey.value = `${row.bookId}::${row.id}`
  docMode.value = mode
  const m = row.fullItem?._meta || {}
  if (mode === 'answer') {
    docPage.value = Number(m.answer_page || row.answerPage || m.page || row.page || 0)
  } else if (mode === 'analysis') {
    docPage.value = Number(m.analysis_page || row.analysisPage || m.answer_page || row.answerPage || m.page || row.page || 0)
  } else {
    docPage.value = Number(m.page || row.page || 0)
  }
}

function setDocMode(mode: DocMode) {
  if (!activeRow.value) {
    docMode.value = mode
    return
  }
  selectCard(activeRow.value, mode)
}

function openCurrentDocModal(src: string, title: string) {
  pageModalSrc.value = src
  pageModalTitle.value = title
  pageModalOpen.value = true
}

function openInWorkbench(row: any) {
  const q = row.onlineId ? String(row.onlineId) : row.id
  const url = `/?doc=${encodeURIComponent(`${row.bookId}_full`)}&q=${encodeURIComponent(q)}`
  window.open(url, '_blank')
}

function toggleJson(key: string) {
  const next = new Set(openJsonKeys.value)
  if (next.has(key)) next.delete(key)
  else next.add(key)
  openJsonKeys.value = next
}

function formatJson(obj: any) {
  try {
    return JSON.stringify(obj, null, 2)
  } catch {
    return ''
  }
}

function exportFiltered(format: 'csv' | 'json') {
  const qs = buildQueryString(false)
  window.location.href = `/api/tr-changes/export?${qs}&format=${format}`
}

function typeName(t: string) {
  if (t === 'short_answer') return '简答题'
  if (t === 'single_choice') return '单选题'
  if (t === 'multiple_choice') return '多选题'
  if (t === 'structured') return '结构题'
  if (t === 'deleted') return '已删除'
  return t || '未知'
}

function syncActionLabel(a: string) {
  if (a === 'inplace_updated') return '原ID就地更新'
  if (a === 'reimported_replaced') return '新导替换(旧ID已删)'
  if (a === 'deleted_remote') return '远程已删除'
  return a
}

function syncBadgeType(a: string): 'success' | 'warning' | 'danger' | 'info' {
  if (a === 'inplace_updated') return 'success'
  if (a === 'reimported_replaced') return 'warning'
  if (a === 'deleted_remote') return 'danger'
  return 'info'
}

// Resizable left document pane
let resizing = false
let startX = 0
let startW = 420

function startResize(e: MouseEvent) {
  resizing = true
  startX = e.clientX
  startW = docPaneWidthPx.value
  window.addEventListener('mousemove', onResizeMove)
  window.addEventListener('mouseup', onResizeEnd)
}

function onResizeMove(e: MouseEvent) {
  if (!resizing) return
  const maxW = Math.max(360, Math.round((workbenchRef.value?.clientWidth || 1200) * 0.56))
  docPaneWidthPx.value = Math.max(300, Math.min(maxW, startW + (e.clientX - startX)))
}

function onResizeEnd() {
  resizing = false
  window.removeEventListener('mousemove', onResizeMove)
  window.removeEventListener('mouseup', onResizeEnd)
}

onBeforeUnmount(() => {
  onResizeEnd()
  if (searchTimer) clearTimeout(searchTimer)
  if (staleTimer) clearInterval(staleTimer)
  document.removeEventListener('visibilitychange', handleVisibilityCheck)
})

watch([fScope, fBook, fTag, fSync, fTrans, fQType], () => {
  page.value = 1
  fetchPage()
})

watch(fSearch, () => {
  if (searchTimer) clearTimeout(searchTimer)
  searchTimer = setTimeout(() => {
    page.value = 1
    fetchPage()
  }, 240)
})

watch([page, pageSize], () => {
  fetchPage()
})

onMounted(async () => {
  const params = new URLSearchParams(window.location.search)
  if (params.get('scope') === 'all') fScope.value = 'all'
  if (params.get('book')) fBook.value = params.get('book')!
  if (params.get('tag')) fTag.value = params.get('tag')!
  if (params.get('sync')) fSync.value = params.get('sync')!
  if (params.get('trans')) fTrans.value = params.get('trans')!
  if (params.get('qtype')) fQType.value = params.get('qtype')!
  if (params.get('q')) fSearch.value = params.get('q')!
  await reloadAll()
  document.addEventListener('visibilitychange', handleVisibilityCheck)
  staleTimer = setInterval(checkIndexFreshness, 30000)
})
</script>

<style scoped>
.changes-shell {
  display: flex;
  flex-direction: column;
  height: 100vh;
  background: #f4f6f9;
  overflow: hidden;
}

.changes-header {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  padding: 10px 20px;
  background: #fff;
  border-bottom: 1px solid #e5e7eb;
  flex-shrink: 0;
}
.ch-left {
  display: flex;
  align-items: center;
  gap: 12px;
}
.ch-brand {
  display: flex;
  align-items: center;
  gap: 10px;
}
.ch-badge {
  background: linear-gradient(135deg, #059669, #0d9488);
  color: #fff;
  font-size: 12px;
  font-weight: 800;
  padding: 4px 10px;
  border-radius: 6px;
  white-space: nowrap;
}
.ch-title {
  margin: 0;
  font-size: 16px;
  font-weight: 700;
  color: #111827;
}
.ch-sub {
  margin: 2px 0 0;
  font-size: 12px;
  color: #64748b;
}
.ch-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}
.changes-error-box {
  padding: 20px;
}
.stale-banner {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
  padding: 8px 20px;
  background: #eff6ff;
  border-bottom: 1px solid #bfdbfe;
  color: #1e40af;
  font-size: 13px;
  flex-shrink: 0;
}
.stale-text {
  line-height: 1.4;
}

/* KPI Strip */
.kpi-strip {
  display: grid;
  grid-template-columns: repeat(6, minmax(0, 1fr));
  gap: 10px;
  padding: 10px 20px 6px;
  background: #f8fafc;
  border-bottom: 1px solid #e5e7eb;
  flex-shrink: 0;
}
.kpi-card {
  background: #fff;
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  padding: 9px 12px;
  cursor: pointer;
  transition: all 0.15s;
}
.kpi-card:hover {
  border-color: #93c5fd;
  transform: translateY(-1px);
  box-shadow: 0 3px 10px rgba(15, 23, 42, 0.06);
}
.kpi-card.active {
  border-color: #059669;
  box-shadow: 0 0 0 2px rgba(5, 150, 105, 0.18);
}
.kc-label {
  font-size: 11.5px;
  color: #64748b;
  font-weight: 600;
}
.kc-val {
  font-size: 20px;
  font-weight: 800;
  color: #0f172a;
  margin-top: 2px;
  line-height: 1.2;
}
.kc-sub {
  font-size: 11.5px;
  font-weight: 500;
  color: #94a3b8;
}
.kc-foot {
  font-size: 11px;
  color: #64748b;
  margin-top: 3px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.kpi-card.primary .kc-val { color: #059669; }
.kpi-card.purple .kc-val { color: #7c3aed; }
.kpi-card.orange .kc-val { color: #d97706; }
.kpi-card.red .kc-val { color: #dc2626; }
.kpi-card.teal .kc-val { color: #0d9488; }
.kpi-card.blue .kc-val { color: #2563eb; }

/* 12-Book Matrix */
.book-matrix-wrap {
  background: #fff;
  border-bottom: 1px solid #e5e7eb;
  padding: 8px 20px 10px;
  flex-shrink: 0;
}
.bm-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 6px;
}
.bm-title {
  font-size: 12.5px;
  font-weight: 700;
  color: #334155;
}
.bm-table-scroll {
  overflow-x: auto;
  max-height: 215px;
  overflow-y: auto;
  border: 1px solid #e2e8f0;
  border-radius: 6px;
}
.bm-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 12px;
}
.bm-table th {
  position: sticky;
  top: 0;
  background: #f8fafc;
  color: #475569;
  font-weight: 700;
  text-align: left;
  padding: 6px 8px;
  border-bottom: 1px solid #e2e8f0;
  white-space: nowrap;
}
.bm-table td {
  padding: 5px 8px;
  border-bottom: 1px solid #f1f5f9;
  color: #334155;
  white-space: nowrap;
}
.bm-table tbody tr { cursor: pointer; }
.bm-table tbody tr:hover { background: #ecfdf5; }
.bm-table tbody tr.selected { background: #d1fae5; font-weight: 600; }
.bm-table .num { text-align: right; font-variant-numeric: tabular-nums; }
.bm-table .strong { color: #059669; font-weight: 700; }
.bm-table .purple { color: #7c3aed; font-weight: 700; }
.bm-table .orange { color: #d97706; font-weight: 700; }
.bm-table .bad { color: #dc2626; font-weight: 700; }
.bm-table .teal { color: #0d9488; font-weight: 600; }
.bm-table .muted { color: #94a3b8; }
.book-chip {
  display: inline-block;
  background: #f1f5f9;
  border: 1px solid #cbd5e1;
  border-radius: 4px;
  padding: 1px 6px;
  font-weight: 700;
  font-size: 11.5px;
  color: #1e293b;
}
.book-name { max-width: 240px; overflow: hidden; text-overflow: ellipsis; }

/* Filter Panel & Pill Bar */
.filter-panel {
  background: #fff;
  border-bottom: 1px solid #e5e7eb;
  padding: 10px 20px;
  display: flex;
  flex-direction: column;
  gap: 8px;
  flex-shrink: 0;
}
.pill-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 7px;
}
.tag-pill {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  border: 1px solid #cbd5e1;
  background: #fff;
  color: #334155;
  border-radius: 999px;
  padding: 4px 13px;
  font-size: 12.5px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.15s;
}
.tag-pill:hover {
  border-color: #34d399;
  color: #047857;
  background: #f8fafc;
}
.tag-pill.active {
  background: #2563eb;
  border-color: #2563eb;
  color: #fff;
  font-weight: 600;
  box-shadow: 0 2px 6px rgba(37, 99, 235, 0.24);
}
.tag-pill.pill-primary.active {
  background: #059669;
  border-color: #059669;
  box-shadow: 0 2px 6px rgba(5, 150, 105, 0.25);
}
.tag-pill.pill-purple.active { background: #7c3aed; border-color: #7c3aed; }
.tag-pill.pill-orange.active { background: #d97706; border-color: #d97706; }
.tag-pill.pill-red.active { background: #dc2626; border-color: #dc2626; }
.tag-pill.pill-teal.active { background: #0d9488; border-color: #0d9488; }
.tag-pill.pill-cyan.active { background: #0891b2; border-color: #0891b2; }
.tag-pill.pill-rose.active { background: #e11d48; border-color: #e11d48; }
.tag-pill.pill-emerald.active { background: #059669; border-color: #059669; }
.tag-pill.pill-amber.active { background: #b45309; border-color: #b45309; }
.tag-pill.pill-sky.active { background: #0284c7; border-color: #0284c7; }
.pill-cnt {
  font-size: 11px;
  padding: 1px 6px;
  border-radius: 999px;
  background: #f1f5f9;
  color: #475569;
  font-weight: 700;
}
.tag-pill.active .pill-cnt {
  background: rgba(255, 255, 255, 0.24);
  color: #fff;
}

.controls-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
}
.match-count {
  margin-left: auto;
  font-size: 12.5px;
  color: #475569;
}

/* Split Workbench */
.changes-workbench {
  flex: 1;
  min-height: 0;
  display: flex;
  overflow: hidden;
}
.doc-pane-shell {
  flex-shrink: 0;
  height: 100%;
  min-height: 0;
}
.pane-splitter {
  width: 6px;
  cursor: col-resize;
  background: #e2e8f0;
  flex-shrink: 0;
  transition: background 0.15s;
}
.pane-splitter:hover { background: #10b981; }
.changes-list-pane {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  min-height: 0;
}
.loading-box {
  padding: 40px;
  text-align: center;
  color: #64748b;
}
.cards-scroll {
  flex: 1;
  min-height: 0;
  overflow-y: auto;
  padding: 12px 18px 20px;
}

/* Change Card */
.change-card {
  background: #fff;
  border: 1px solid #e2e8f0;
  border-left: 4px solid #10b981;
  border-radius: 8px;
  margin-bottom: 14px;
  padding: 12px 14px;
  cursor: pointer;
  min-width: 0;
  max-width: 100%;
  overflow-wrap: anywhere;
  transition: box-shadow 0.15s, border-color 0.15s;
}
.change-card.sync-reimported_replaced { border-left-color: #f59e0b; }
.change-card.sync-deleted_remote { border-left-color: #ef4444; background: #fffafa; }
.change-card:hover { box-shadow: 0 4px 12px rgba(15, 23, 42, 0.06); }
.change-card.active {
  border-color: #059669;
  box-shadow: 0 0 0 2px rgba(5, 150, 105, 0.14);
}

.cc-head {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
}
.cc-head-left {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px;
}
.cc-head-right {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 4px;
}
.cc-idx {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 24px;
  height: 22px;
  padding: 0 6px;
  border-radius: 5px;
  background: #0f172a;
  color: #fff;
  font-size: 11.5px;
  font-weight: 700;
}
.type-trans-chip {
  font-size: 12px;
  padding: 2px 8px;
  border-radius: 4px;
  background: #f5f3ff;
  border: 1px solid #c4b5fd;
  color: #5b21b6;
}
.cc-id {
  font-size: 12px;
  color: #64748b;
}
.cc-id code {
  background: #f1f5f9;
  padding: 1px 5px;
  border-radius: 4px;
  color: #334155;
}
.cc-loc {
  font-size: 12px;
  color: #475569;
  max-width: 340px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

/* Tags Row */
.cc-tags-row {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-bottom: 8px;
}
.cc-tag-chip {
  font-size: 11.5px;
  font-weight: 600;
  padding: 2px 9px;
  border-radius: 999px;
  border: 1px solid transparent;
}
.chip-purple { background: #f5f3ff; color: #6d28d9; border-color: #ddd6fe; }
.chip-orange { background: #fffbeb; color: #b45309; border-color: #fde68a; }
.chip-red { background: #fef2f2; color: #b91c1c; border-color: #fecaca; }
.chip-amber { background: #fefce8; color: #a16207; border-color: #fef08a; }
.chip-teal { background: #f0fdfa; color: #0f766e; border-color: #99f6e4; }
.chip-cyan { background: #ecfeff; color: #0e7490; border-color: #a5f3fc; }
.chip-rose { background: #fff1f2; color: #be123c; border-color: #fecdd3; }
.chip-emerald { background: #ecfdf5; color: #047857; border-color: #a7f3d0; }
.chip-sky { background: #f0f9ff; color: #0369a1; border-color: #bae6fd; }
.chip-blue { background: #eff6ff; color: #1d4ed8; border-color: #bfdbfe; }
.chip-indigo { background: #eef2ff; color: #4338ca; border-color: #c7d2fe; }

/* Notes Box */
.cc-notes-box {
  background: #f8fafc;
  border: 1px solid #e2e8f0;
  border-radius: 6px;
  padding: 7px 10px;
  margin-bottom: 8px;
  font-size: 12.5px;
  color: #1e293b;
}
.cc-note-line {
  display: flex;
  gap: 6px;
  line-height: 1.5;
}
.note-dot { color: #059669; font-weight: 800; }

/* AI Box */
.cc-ai-box {
  background: #f0fdfa;
  border: 1px solid #99f6e4;
  border-radius: 6px;
  padding: 7px 10px;
  margin-bottom: 8px;
  font-size: 12.5px;
  color: #134e4a;
}
.ai-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 4px;
}
.ai-tag {
  font-weight: 700;
  color: #0f766e;
}
.ai-model {
  font-size: 11px;
  color: #64748b;
}
.ai-reason, .ai-plan { line-height: 1.5; }

/* Deleted Box */
.cc-deleted-box {
  background: #fef2f2;
  border: 1px dashed #fca5a5;
  border-radius: 6px;
  padding: 10px 12px;
}
.del-title { font-weight: 700; color: #991b1b; font-size: 13.5px; }
.del-path { font-size: 12px; color: #64748b; margin-top: 2px; }
.del-preview { font-size: 12.5px; color: #374151; margin-top: 6px; }

/* Render Box */
.cc-render-box {
  border-top: 1px dashed #e2e8f0;
  padding-top: 9px;
}
.render-section { margin-bottom: 10px; }
.rs-label {
  font-size: 11.5px;
  font-weight: 700;
  color: #475569;
  margin-bottom: 4px;
}
.rs-body { font-size: 14px; line-height: 1.65; color: #0f172a; }
.render-subs { display: flex; flex-direction: column; gap: 8px; }
.render-sub-item {
  background: #fafafa;
  border: 1px solid #e5e7eb;
  border-radius: 6px;
  padding: 8px 10px;
}
.render-sub-item.is-stem-container {
  background: #faf5ff;
  border-color: #d8b4fe;
  border-left: 3px solid #7c3aed;
}
.render-sub-item.is-child-item {
  margin-left: 20px;
  border-left: 3px solid #a78bfa;
  background: #fdfcff;
}
.rsi-head {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px;
  margin-bottom: 5px;
}
.rsi-badge {
  font-size: 11px;
  font-weight: 700;
  padding: 1px 7px;
  border-radius: 4px;
  background: #e2e8f0;
  color: #334155;
}
.rsi-badge.stem-badge { background: #7c3aed; color: #fff; }
.rsi-badge.mat-badge { background: #0284c7; color: #fff; }
.rsi-label-tag {
  font-size: 11.5px;
  font-weight: 700;
  padding: 1px 6px;
  border-radius: 4px;
  background: #ede9fe;
  color: #5b21b6;
}
.rsi-parent-tag {
  font-size: 11px;
  color: #7c3aed;
  background: #f5f3ff;
  padding: 1px 6px;
  border-radius: 4px;
}
.rsi-type { font-size: 11px; color: #64748b; }
.rsi-score-tag {
  font-size: 11px;
  font-weight: 700;
  color: #047857;
  background: #d1fae5;
  padding: 1px 6px;
  border-radius: 4px;
}
.rsi-text { font-size: 14px; line-height: 1.6; }
.rsi-empty-text { font-size: 12px; color: #94a3b8; font-style: italic; }

.rsi-opts {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 6px;
  margin-top: 6px;
}
.rsi-opt {
  display: flex;
  align-items: flex-start;
  gap: 6px;
  padding: 5px 8px;
  border: 1px solid #e2e8f0;
  border-radius: 5px;
  background: #fff;
  font-size: 13.5px;
}
.rsi-opt.right {
  border-color: #22c55e;
  background: #f0fdf4;
}
.opt-k { font-weight: 700; color: #334155; }
.opt-v { flex: 1; min-width: 0; }
.opt-ok { color: #16a34a; font-weight: 800; }

.rsi-ans, .rsi-ana {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  margin-top: 6px;
  padding-top: 6px;
  border-top: 1px dotted #e2e8f0;
  font-size: 13.5px;
}
.rsi-tag {
  flex-shrink: 0;
  font-size: 11px;
  font-weight: 700;
  padding: 2px 6px;
  border-radius: 4px;
}
.rsi-tag.ans { background: #dcfce7; color: #166534; }
.rsi-tag.ana { background: #fef3c7; color: #92400e; }
.rsi-val { flex: 1; min-width: 0; }

.cc-json {
  margin: 10px 0 0;
  padding: 10px;
  background: #0f172a;
  color: #e2e8f0;
  border-radius: 6px;
  font-size: 11.5px;
  max-height: 360px;
  overflow: auto;
}

.changes-pagination {
  padding: 8px 18px;
  background: #fff;
  border-top: 1px solid #e5e7eb;
  display: flex;
  justify-content: flex-end;
  flex-shrink: 0;
}

/* Ensure KaTeX & figures never overflow card */
.cc-render-box :deep(img) {
  max-width: 100%;
  height: auto;
}
.cc-render-box :deep(table) {
  border-collapse: collapse;
  max-width: 100%;
  margin: 6px 0;
}
.cc-render-box :deep(th),
.cc-render-box :deep(td) {
  border: 1px solid #cbd5e1;
  padding: 4px 8px;
}

@media (max-width: 1280px) {
  .kpi-strip {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }
}
</style>
