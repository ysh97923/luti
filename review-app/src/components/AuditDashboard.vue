<template>
  <div class="audit-shell">
    <!-- Top Header -->
    <header class="audit-header">
      <div class="ah-left">
        <el-button size="small" plain @click="emit('back')">← 返回首页</el-button>
        <div class="ah-brand">
          <span class="ah-badge">0.1.15</span>
          <div>
            <h1 class="ah-title">教师资源全量排错看板（weixue-question-0.1.15）</h1>
            <p class="ah-sub" v-if="summary">
              覆盖全部 {{ summary.totalBooks }} 套本地「教师资源」· 共
              <strong>{{ summary.totalQuestions.toLocaleString() }}</strong> 题 ·
              KaTeX 引擎编译报错 <strong>{{ totalKatexErrors }}</strong> ·
              扫描时间 {{ summary.generatedAt }}
            </p>
          </div>
        </div>
      </div>
      <div class="ah-actions">
        <el-button size="small" type="success" plain @click="emit('openChanges')">
          查看已调整题目总览 →
        </el-button>
        <el-button size="small" @click="showOverview = !showOverview">
          {{ showOverview ? '收起顶部KPI' : '展开顶部KPI' }}
        </el-button>
        <el-button size="small" @click="showBookMatrix = !showBookMatrix">
          {{ showBookMatrix ? '收起12套教材总表' : '展开12套教材总表 (12)' }}
        </el-button>
        <el-button size="small" @click="showDocPane = !showDocPane">
          {{ showDocPane ? '收起左栏原书对照' : '展开左栏原书对照' }}
        </el-button>
        <el-button size="small" type="primary" plain @click="exportFiltered('csv')">导出当前筛选 CSV</el-button>
        <el-button size="small" plain @click="exportFiltered('json')">导出 JSON</el-button>
        <el-button size="small" :loading="loadingSummary" @click="reloadAll">刷新结果</el-button>
      </div>
    </header>

    <div v-if="summaryError" class="audit-error-box">
      <el-alert :title="summaryError" type="error" show-icon :closable="false" />
    </div>

    <template v-else-if="summary">
      <!-- KPI Cards Strip -->
      <section v-if="showOverview" class="kpi-strip">
        <div class="kpi-card" :class="{ active: fTrack === 'all' && fLevel === 'all' && fCode === 'all' && fVerdict === 'all' }" @click="resetFilters">
          <div class="kc-label">扫描总题数 / 需关注题</div>
          <div class="kc-val">{{ summary.actionableQuestions.toLocaleString() }} <span class="kc-sub">/ {{ summary.totalQuestions.toLocaleString() }}</span></div>
          <div class="kc-foot">12 套教师资源 · 零硬/告警 {{ summary.cleanActionable.toLocaleString() }} 题</div>
        </div>
        <div class="kpi-card danger" :class="{ active: fLevel === 'hard' && fTrack === 'all' }" @click="quickSelect({ level: 'hard', track: 'all', code: 'all', verdict: 'all' })">
          <div class="kc-label">硬违规题数 (HARD)</div>
          <div class="kc-val">{{ summary.hardQuestions.toLocaleString() }}</div>
          <div class="kc-foot">含简答空 content / 非 inline / PUA / 坏公式 / 配图</div>
        </div>
        <div class="kpi-card warn" :class="{ active: fLevel === 'warn' && fTrack === 'all' }" @click="quickSelect({ level: 'warn', track: 'all', code: 'all', verdict: 'all' })">
          <div class="kc-label">仅含告警题数 (WARN)</div>
          <div class="kc-val">{{ summary.warnQuestions.toLocaleString() }}</div>
          <div class="kc-foot">含标分尾注 / 形态A残留(a)(b) / 改判结构题 / 漏拆</div>
        </div>
        <div class="kpi-card blue" :class="{ active: fTrack === '仅调整简答题字段' }" @click="quickSelect({ track: '仅调整简答题字段', level: 'all', code: 'all', verdict: 'all' })">
          <div class="kc-label">仅调整简答题字段</div>
          <div class="kc-val">{{ (summary.trackCounts?.['仅调整简答题字段'] || 0).toLocaleString() }}</div>
          <div class="kc-foot">content=[] 形态B补齐 / 形态A去(a)(b)前缀</div>
        </div>
        <div class="kpi-card purple" :class="{ active: fTrack === '简答题字段调整+结构题分组' }" @click="quickSelect({ track: '简答题字段调整+结构题分组', level: 'all', code: 'all', verdict: 'all' })">
          <div class="kc-label">简答题字段调整+结构题分组</div>
          <div class="kc-val">{{ (summary.trackCounts?.['简答题字段调整+结构题分组'] || 0).toLocaleString() }}</div>
          <div class="kc-foot">
            <template v-if="summary.submodel">
              AI 确认结构题分组 <strong>{{ (summary.submodel.verdictCounts?.confirm_structured || 0).toLocaleString() }}</strong> 题
            </template>
            <template v-else>多级编号 (a)(i)(ii) / question_stem 候选</template>
          </div>
        </div>
        <div class="kpi-card teal" :class="{ active: fVerdict === 'verified' }" @click="quickSelect({ verdict: 'verified', track: 'all', level: 'all', code: 'all' })">
          <div class="kc-label">子模型语义复核 ({{ summary.submodel?.model || 'Muse Ember 1.1' }})</div>
          <div class="kc-val">{{ (summary.submodel?.verifiedCount || 0).toLocaleString() }}</div>
          <div class="kc-foot">
            <template v-if="summary.submodel">
              确认真问题 {{ confirmedAiCount.toLocaleString() }} · 判假阳性 {{ (summary.submodel.verdictCounts?.false_positive || 0).toLocaleString() }}
            </template>
            <template v-else>并行子模型复核运行中（点击刷新查看进度）</template>
          </div>
        </div>
      </section>

      <!-- Collapsible 12-Book Matrix Table -->
      <section v-if="showBookMatrix" class="book-matrix-wrap">
        <div class="bm-head">
          <span class="bm-title">12 套「教师资源」逐册 0.1.15 质检矩阵（点击任意一行下钻该册）</span>
          <el-button v-if="fBook !== 'all'" size="small" link type="primary" @click="fBook = 'all'">恢复查看全部 12 册</el-button>
        </div>
        <div class="bm-table-scroll">
          <table class="bm-table">
            <thead>
              <tr>
                <th>教材代号</th>
                <th>教材名称</th>
                <th class="num">总题数</th>
                <th class="num">HARD 硬违规</th>
                <th class="num">WARN 告警</th>
                <th class="num">仅调简答字段</th>
                <th class="num">结构题分组</th>
                <th class="num">漏拆/切分</th>
                <th class="num">公式/PT</th>
                <th class="num">标分/泄露</th>
                <th class="num">选择题</th>
                <th class="num">配图异常</th>
                <th class="num">KaTeX报错</th>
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
                <td class="num">{{ b.total.toLocaleString() }}</td>
                <td class="num bad">{{ b.hardQuestions.toLocaleString() }}</td>
                <td class="num warn">{{ b.warnQuestions.toLocaleString() }}</td>
                <td class="num">{{ (b.trackCounts?.['仅调整简答题字段'] || 0).toLocaleString() }}</td>
                <td class="num purple">
                  {{ (b.trackCounts?.['简答题字段调整+结构题分组'] || 0).toLocaleString() }}
                  <span v-if="b.confirmedStructured != null" class="ai-mini">(AI:{{ b.confirmedStructured }})</span>
                </td>
                <td class="num">{{ (b.trackCounts?.['多小问漏拆/切分异常'] || 0).toLocaleString() }}</td>
                <td class="num">{{ (b.trackCounts?.['公式与PT契约'] || 0).toLocaleString() }}</td>
                <td class="num">{{ (b.trackCounts?.['题面/标分/语言/泄露'] || 0).toLocaleString() }}</td>
                <td class="num">{{ (b.trackCounts?.['选择题与选项规范'] || 0).toLocaleString() }}</td>
                <td class="num">{{ (b.trackCounts?.['配图与附件异常'] || 0).toLocaleString() }}</td>
                <td class="num" :class="b.katexErrors ? 'bad' : 'ok'">{{ b.katexErrors || 0 }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>

      <!-- Sticky Filter Bar + Remediation Track Pills (Screenshot-style rounded pills) -->
      <section class="filter-panel">
        <div class="track-pill-row">
          <button
            type="button"
            class="track-pill"
            :class="{ active: fTrack === 'all' }"
            @click="fTrack = 'all'"
          >
            全部排错题
            <span class="pill-cnt">{{ summary.actionableQuestions.toLocaleString() }}</span>
          </button>
          <button
            v-for="tr in orderedTracks"
            :key="tr.name"
            type="button"
            class="track-pill"
            :class="[{ active: fTrack === tr.name }, tr.accent]"
            @click="fTrack = tr.name"
          >
            {{ tr.name }}
            <span class="pill-cnt">{{ tr.count.toLocaleString() }}</span>
          </button>
        </div>

        <div class="controls-row">
          <el-select v-model="fBook" size="small" style="width: 195px" placeholder="选择教材">
            <el-option label="全部 12 套教师资源" value="all" />
            <el-option
              v-for="b in summary.books"
              :key="b.bookId"
              :label="`${b.bookId} (${b.actionableQuestions}题)`"
              :value="b.bookId"
            />
          </el-select>

          <el-select v-model="fCode" size="small" filterable style="width: 320px" placeholder="按 0.1.15 规则码筛选">
            <el-option label="全部 0.1.15 规则码" value="all" />
            <el-option-group label="硬违规 (HARD)">
              <el-option
                v-for="rc in hardRuleOptions"
                :key="rc.code"
                :label="`[HARD] ${rc.title} (${rc.count.toLocaleString()})`"
                :value="rc.code"
              />
            </el-option-group>
            <el-option-group label="告警 / 规范调整 (WARN)">
              <el-option
                v-for="rc in warnRuleOptions"
                :key="rc.code"
                :label="`[WARN] ${rc.title} (${rc.count.toLocaleString()})`"
                :value="rc.code"
              />
            </el-option-group>
          </el-select>

          <el-select v-model="fLevel" size="small" style="width: 135px">
            <el-option label="全部级别" value="all" />
            <el-option label="仅硬违规 HARD" value="hard" />
            <el-option label="仅告警 WARN" value="warn" />
          </el-select>

          <el-select v-model="fQType" size="small" style="width: 120px">
            <el-option label="全部题型" value="all" />
            <el-option label="简答题" value="short_answer" />
            <el-option label="单选题" value="single_choice" />
            <el-option label="多选题" value="multiple_choice" />
            <el-option label="结构题" value="structured" />
          </el-select>

          <el-select v-model="fVerdict" size="small" style="width: 215px" placeholder="AI 子模型语义裁决">
            <el-option label="全部 AI 复核状态" value="all" />
            <el-option label="仅看已 AI 复核题目" value="verified" />
            <el-option label="AI 确认需修改/改型" value="confirmed_any" />
            <el-option label="AI 确认为结构题分组" value="confirm_structured" />
            <el-option label="AI 判简答(调字段/拆小问)" value="keep_short_answer_split" />
            <el-option label="AI 确认串题/伪多选" value="confirm_corrupted_mc" />
            <el-option label="AI 判应改单选题" value="confirm_retype_single" />
            <el-option label="AI 确认为真错误" value="confirm_error" />
            <el-option label="AI 判假阳性/豁免" value="false_positive" />
          </el-select>

          <el-input
            v-model="fSearch"
            size="small"
            clearable
            style="width: 260px"
            placeholder="搜索线上ID、本地ID、章节、题干或AI方案..."
          />

          <el-button size="small" plain @click="resetFilters">重置</el-button>
          <span class="match-count">命中 <strong>{{ totalMatched.toLocaleString() }}</strong> 题</span>
        </div>
      </section>

      <!-- Main Split Workbench: Left Original Page Pane | Right Paginated Audit Cards -->
      <div ref="workbenchRef" class="audit-workbench">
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

        <main class="audit-list-pane">
          <div v-if="loadingList" class="loading-box">正在加载 0.1.15 排错列表...</div>
          <template v-else>
            <div ref="listScrollRef" class="cards-scroll">
              <article
                v-for="(row, idx) in rows"
                :key="`${row.bookId}::${row.id}`"
                class="audit-card"
                :class="[
                  `lvl-${row.maxLevel}`,
                  { active: activeKey === `${row.bookId}::${row.id}` },
                ]"
                @click="selectCard(row, 'question')"
              >
                <!-- Card Header -->
                <div class="ac-head">
                  <div class="ac-head-left">
                    <span class="ac-idx">{{ (page - 1) * pageSize + idx + 1 }}</span>
                    <el-tag size="small" type="primary" effect="dark">{{ row.bookId }}</el-tag>
                    <el-tag size="small" :type="row.maxLevel === 'hard' ? 'danger' : 'warning'" effect="plain">
                      {{ row.maxLevel === 'hard' ? 'HARD 硬违规' : 'WARN 告警' }}
                    </el-tag>
                    <el-tag size="small" type="info" effect="plain">{{ typeName(row.type) }}</el-tag>
                    <span class="ac-id">ID: <code>{{ row.id }}</code></span>
                    <el-tag v-if="row.onlineId" size="small" type="success" effect="plain">线上ID: {{ row.onlineId }}</el-tag>
                    <span class="ac-loc" :title="`${row.chapter} / ${row.section}`">
                      {{ row.chapter }}<template v-if="row.section"> · {{ row.section }}</template>
                      <template v-if="row.qnum"> · 第{{ row.qnum }}题</template>
                    </span>
                  </div>
                  <div class="ac-head-right" @click.stop>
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
                  </div>
                </div>

                <!-- Tracks Row -->
                <div class="ac-tracks">
                  <span
                    v-for="tr in row.tracks || []"
                    :key="tr"
                    class="ac-track-chip"
                    :class="trackChipClass(tr)"
                  >
                    {{ tr }}
                  </span>
                </div>

                <!-- 0.1.15 Rule Findings Box -->
                <div class="ac-findings">
                  <div v-for="(f, fi) in row.findings || []" :key="fi" class="finding-row" :class="`f-${f.level}`">
                    <span class="f-badge">{{ f.level.toUpperCase() }}</span>
                    <span class="f-code">{{ f.code }}</span>
                    <span class="f-title">{{ ruleMeta[f.code]?.title || f.code }}</span>
                    <span class="f-detail">{{ f.detail }}</span>
                    <div class="f-fix" v-if="ruleMeta[f.code]?.fix">
                      <strong>建议修复：</strong>{{ ruleMeta[f.code].fix }}
                    </div>
                  </div>
                </div>

                <!-- Submodel Semantic Verdict Card (Muse Ember 1.1) -->
                <div v-if="row.submodel" class="ac-ai-box" :class="`ai-${row.submodel.verdict}`">
                  <div class="ai-head">
                    <span class="ai-tag">{{ row.submodel.label }}</span>
                    <span class="ai-model">子模型语义复核 · {{ row.submodel.model }}</span>
                  </div>
                  <div class="ai-reason"><strong>语义判定：</strong>{{ row.submodel.reason }}</div>
                  <div v-if="row.submodel.plan" class="ai-plan"><strong>改造方案：</strong>{{ row.submodel.plan }}</div>
                </div>

                <!-- Live Rendered Question Content (WeixueRenderVue + KaTeX + Figures) -->
                <div v-if="row.fullItem" class="ac-render-box">
                  <!-- Short Answer Empty Content Alert -->
                  <div
                    v-if="row.type === 'short_answer' && !(row.fullItem.content || []).length"
                    class="empty-content-warn"
                  >
                    ⚠ <code>content: []</code>（0.1.15 违规：简答题公共题干为空，单小问无公共素材须将题面移入 <code>content</code> 并将 <code>item_list[0].text</code> 置空）
                  </div>
                  <div v-else-if="(row.fullItem.content || []).length" class="render-section">
                    <div class="rs-label">【公共题干 / content】</div>
                    <div class="rs-body">
                      <WeixueRenderVue :model-value="row.fullItem.content" />
                    </div>
                  </div>

                  <!-- Sub-items -->
                  <div class="render-subs">
                    <div
                      v-for="(sq, sidx) in row.fullItem.exercise?.item_list || []"
                      :key="sidx"
                      class="render-sub-item"
                    >
                      <div class="rsi-head">
                        <span class="rsi-badge">小问 {{ Number(sidx) + 1 }}</span>
                        <span class="rsi-type">{{ sq.type_code || row.type }}</span>
                        <span v-if="sq.label" class="rsi-label-tag">label: {{ sq.label }}</span>
                      </div>

                      <div v-if="(sq.text || []).length" class="rsi-text">
                        <WeixueRenderVue :model-value="sq.text" />
                      </div>
                      <div v-else class="rsi-empty-text">（小问 text 为空数组 []）</div>

                      <!-- Options if choice -->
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

                <!-- Info findings footer -->
                <div v-if="(row.infoFindings || []).length" class="ac-info-strip">
                  <span class="info-lbl">0.1.15 格式精简/溯源提示：</span>
                  <span v-for="(inf, ii) in row.infoFindings" :key="ii" class="info-chip" :title="inf.detail">
                    {{ inf.code }}
                  </span>
                </div>

                <!-- Expandable Raw JSON -->
                <pre v-if="openJsonKeys.has(`${row.bookId}::${row.id}`)" class="ac-json" @click.stop>{{ formatJson(row.fullItem) }}</pre>
              </article>

              <el-empty v-if="!rows.length" description="当前筛选条件下没有命中排错题目" />
            </div>

            <div class="audit-pagination">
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
  (e: 'openChanges'): void
}>()

const summary = ref<any>(null)
const summaryError = ref('')
const loadingSummary = ref(false)
const loadingList = ref(false)

const showOverview = ref(true)
const showBookMatrix = ref(false)
const showDocPane = ref(true)
const docPaneWidthPx = ref(420)
const workbenchRef = ref<HTMLElement | null>(null)
const listScrollRef = ref<HTMLElement | null>(null)

// Filters
const fBook = ref('all')
const fTrack = ref('all')
const fCode = ref('all')
const fLevel = ref('all')
const fQType = ref('all')
const fVerdict = ref('all')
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

const ruleMeta = computed<Record<string, any>>(() => summary.value?.ruleMeta || {})

const totalKatexErrors = computed(() =>
  (summary.value?.books || []).reduce((acc: number, b: any) => acc + (Number(b.katexErrors) || 0), 0)
)

const confirmedAiCount = computed(() => {
  const vc = summary.value?.submodel?.verdictCounts || {}
  return Object.entries(vc).reduce((acc, [k, v]) => (k === 'false_positive' ? acc : acc + Number(v || 0)), 0)
})

const TRACK_ORDER = [
  { name: '仅调整简答题字段', accent: 'pill-blue' },
  { name: '简答题字段调整+结构题分组', accent: 'pill-purple' },
  { name: '多小问漏拆/切分异常', accent: 'pill-orange' },
  { name: '公式与PT契约', accent: 'pill-red' },
  { name: '选择题与选项规范', accent: 'pill-amber' },
  { name: '题面/标分/语言/泄露', accent: 'pill-rose' },
  { name: '配图与附件异常', accent: 'pill-teal' },
]

const orderedTracks = computed(() => {
  const tc = summary.value?.trackCounts || {}
  return TRACK_ORDER.map((t) => ({ ...t, count: Number(tc[t.name] || 0) }))
})

const hardRuleOptions = computed(() => {
  const cc = summary.value?.codeCounts || {}
  return Object.entries(cc)
    .filter(([code, cnt]) => Number(cnt) > 0 && ruleMeta.value[code]?.level === 'hard')
    .sort((a, b) => Number(b[1]) - Number(a[1]))
    .map(([code, cnt]) => ({ code, count: Number(cnt), title: ruleMeta.value[code]?.title || code }))
})

const warnRuleOptions = computed(() => {
  const cc = summary.value?.codeCounts || {}
  return Object.entries(cc)
    .filter(([code, cnt]) => Number(cnt) > 0 && ruleMeta.value[code]?.level === 'warn')
    .sort((a, b) => Number(b[1]) - Number(a[1]))
    .map(([code, cnt]) => ({ code, count: Number(cnt), title: ruleMeta.value[code]?.title || code }))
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
  if (fBook.value !== 'all') params.set('book', fBook.value)
  if (fTrack.value !== 'all') params.set('track', fTrack.value)
  if (fCode.value !== 'all') params.set('code', fCode.value)
  if (fLevel.value !== 'all') params.set('level', fLevel.value)
  if (fQType.value !== 'all') params.set('qtype', fQType.value)
  if (fVerdict.value !== 'all') params.set('verdict', fVerdict.value)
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
    const resp = await fetch(`/api/tr-audit/summary?t=${Date.now()}`)
    if (!resp.ok) throw new Error('尚未生成扫描结果，请先运行 scripts/scan_tr_0115.py')
    summary.value = await resp.json()
  } catch (e: any) {
    summaryError.value = e?.message || '加载排错汇总失败'
  } finally {
    loadingSummary.value = false
  }
}

async function fetchPage() {
  if (!summary.value) return
  loadingList.value = true
  try {
    const qs = buildQueryString(true)
    const resp = await fetch(`/api/tr-audit/query?${qs}&t=${Date.now()}`)
    const data = await resp.json()
    rows.value = data.items || []
    totalMatched.value = Number(data.total || 0)
    if (listScrollRef.value) listScrollRef.value.scrollTop = 0
    if (rows.value.length) {
      selectCard(rows.value[0], 'question')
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

function quickSelect(opts: { track?: string; level?: string; code?: string; verdict?: string }) {
  if (opts.track !== undefined) fTrack.value = opts.track
  if (opts.level !== undefined) fLevel.value = opts.level
  if (opts.code !== undefined) fCode.value = opts.code
  if (opts.verdict !== undefined) fVerdict.value = opts.verdict
}

function resetFilters() {
  fBook.value = 'all'
  fTrack.value = 'all'
  fCode.value = 'all'
  fLevel.value = 'all'
  fQType.value = 'all'
  fVerdict.value = 'all'
  fSearch.value = ''
  page.value = 1
}

function selectCard(row: any, mode: DocMode) {
  activeRow.value = row
  activeKey.value = `${row.bookId}::${row.id}`
  docMode.value = mode
  const m = row.fullItem?._meta || {}
  if (mode === 'answer') {
    docPage.value = Number(m.answer_page || m.answer_doc?.start_page || row.answerPage || m.page || 0)
  } else if (mode === 'analysis') {
    docPage.value = Number(m.analysis_page || m.analysis_doc?.start_page || row.analysisPage || m.answer_page || 0)
  } else {
    docPage.value = Number(m.page || m.question_doc?.start_page || row.page || 0)
  }
}

function setDocMode(mode: DocMode) {
  if (!activeRow.value) return
  selectCard(activeRow.value, mode)
}

function openCurrentDocModal() {
  if (!docPage.value || !activePagesBaseUrl.value) return
  pageModalTitle.value = `${activeRow.value?.bookId} · ${activeRow.value?.id} — p.${docPage.value}`
  pageModalSrc.value = `${activePagesBaseUrl.value}/p${String(docPage.value).padStart(3, '0')}.png`
  pageModalOpen.value = true
}

function openInWorkbench(row: any) {
  const q = row.onlineId ? String(row.onlineId) : String(row.id)
  const url = `/?doc=${encodeURIComponent(row.datasetId)}&q=${encodeURIComponent(q)}`
  window.open(url, '_blank')
}

function exportFiltered(fmt: 'csv' | 'json') {
  const qs = buildQueryString(false)
  window.open(`/api/tr-audit/export?${qs}&format=${fmt}`, '_blank')
}

function toggleJson(key: string) {
  const next = new Set(openJsonKeys.value)
  if (next.has(key)) next.delete(key)
  else next.add(key)
  openJsonKeys.value = next
}

function formatJson(item: any) {
  if (!item) return ''
  return JSON.stringify({ id: item.id, type: item.type, content: item.content, exercise: item.exercise }, null, 2)
}

function typeName(t: string) {
  if (t === 'short_answer') return '简答题'
  if (t === 'single_choice') return '单选题'
  if (t === 'multiple_choice') return '多选题'
  if (t === 'structured') return '结构题'
  return t || '未知'
}

function trackChipClass(tr: string) {
  if (tr === '仅调整简答题字段') return 'tc-blue'
  if (tr === '简答题字段调整+结构题分组') return 'tc-purple'
  if (tr === '公式与PT契约') return 'tc-red'
  if (tr === '选择题与选项规范') return 'tc-amber'
  if (tr === '配图与附件异常') return 'tc-teal'
  return 'tc-slate'
}

// Resizable splitter
let resizing = false
function startResize(e: MouseEvent) {
  resizing = true
  e.preventDefault()
  window.addEventListener('mousemove', onResizeMove)
  window.addEventListener('mouseup', stopResize)
}
function onResizeMove(e: MouseEvent) {
  if (!resizing || !workbenchRef.value) return
  const rect = workbenchRef.value.getBoundingClientRect()
  const next = Math.round(e.clientX - rect.left)
  docPaneWidthPx.value = Math.max(320, Math.min(Math.round(rect.width * 0.56), next))
}
function stopResize() {
  resizing = false
  window.removeEventListener('mousemove', onResizeMove)
  window.removeEventListener('mouseup', stopResize)
}
onBeforeUnmount(stopResize)

watch([fBook, fTrack, fCode, fLevel, fQType, fVerdict], () => {
  page.value = 1
  fetchPage()
})

watch(fSearch, () => {
  clearTimeout(searchTimer)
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
  if (params.get('book')) fBook.value = params.get('book')!
  if (params.get('track')) fTrack.value = params.get('track')!
  if (params.get('code')) fCode.value = params.get('code')!
  if (params.get('level')) fLevel.value = params.get('level')!
  if (params.get('verdict')) fVerdict.value = params.get('verdict')!
  if (params.get('q')) fSearch.value = params.get('q')!
  await reloadAll()
})
</script>

<style scoped>
.audit-shell {
  display: flex;
  flex-direction: column;
  height: 100vh;
  background: #f4f6f9;
  overflow: hidden;
}

.audit-header {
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
.ah-left {
  display: flex;
  align-items: center;
  gap: 12px;
}
.ah-brand {
  display: flex;
  align-items: center;
  gap: 10px;
}
.ah-badge {
  background: linear-gradient(135deg, #2563eb, #4f46e5);
  color: #fff;
  font-size: 12px;
  font-weight: 800;
  padding: 4px 9px;
  border-radius: 6px;
}
.ah-title {
  margin: 0;
  font-size: 16px;
  font-weight: 700;
  color: #111827;
}
.ah-sub {
  margin: 2px 0 0;
  font-size: 12px;
  color: #64748b;
}
.ah-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.audit-error-box {
  padding: 20px;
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
  border-color: #2563eb;
  box-shadow: 0 0 0 2px rgba(37, 99, 235, 0.16);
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
  font-size: 12px;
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
.kpi-card.danger .kc-val { color: #dc2626; }
.kpi-card.warn .kc-val { color: #d97706; }
.kpi-card.blue .kc-val { color: #2563eb; }
.kpi-card.purple .kc-val { color: #7c3aed; }
.kpi-card.teal .kc-val { color: #0d9488; }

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
.bm-table tbody tr {
  cursor: pointer;
}
.bm-table tbody tr:hover {
  background: #eff6ff;
}
.bm-table tbody tr.selected {
  background: #dbeafe;
  font-weight: 600;
}
.bm-table .num { text-align: right; font-variant-numeric: tabular-nums; }
.bm-table .bad { color: #dc2626; font-weight: 700; }
.bm-table .warn { color: #d97706; font-weight: 600; }
.bm-table .ok { color: #16a34a; font-weight: 700; }
.bm-table .purple { color: #7c3aed; font-weight: 700; }
.ai-mini { font-size: 11px; color: #0d9488; margin-left: 3px; font-weight: 600; }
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
.track-pill-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
}
.track-pill {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  border: 1px solid #cbd5e1;
  background: #fff;
  color: #334155;
  border-radius: 999px;
  padding: 5px 14px;
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.15s;
}
.track-pill:hover {
  border-color: #60a5fa;
  color: #1d4ed8;
  background: #f8fafc;
}
.track-pill.active {
  background: #2563eb;
  border-color: #2563eb;
  color: #fff;
  font-weight: 600;
  box-shadow: 0 2px 6px rgba(37, 99, 235, 0.25);
}
.track-pill.pill-purple.active {
  background: #7c3aed;
  border-color: #7c3aed;
  box-shadow: 0 2px 6px rgba(124, 58, 237, 0.25);
}
.pill-cnt {
  font-size: 11.5px;
  padding: 1px 7px;
  border-radius: 999px;
  background: #f1f5f9;
  color: #475569;
  font-weight: 700;
}
.track-pill.active .pill-cnt {
  background: rgba(255, 255, 255, 0.22);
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
.audit-workbench {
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
.pane-splitter:hover {
  background: #3b82f6;
}
.audit-list-pane {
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

/* Audit Card */
.audit-card {
  background: #fff;
  border: 1px solid #e2e8f0;
  border-left: 4px solid #cbd5e1;
  border-radius: 8px;
  margin-bottom: 14px;
  padding: 12px 14px;
  cursor: pointer;
  min-width: 0;
  max-width: 100%;
  overflow-wrap: anywhere;
  transition: box-shadow 0.15s, border-color 0.15s;
}
.audit-card.lvl-hard { border-left-color: #ef4444; }
.audit-card.lvl-warn { border-left-color: #f59e0b; }
.audit-card.active {
  border-color: #3b82f6;
  box-shadow: 0 0 0 2px rgba(59, 130, 246, 0.18);
}
.ac-head {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
  padding-bottom: 8px;
  border-bottom: 1px solid #f1f5f9;
}
.ac-head-left, .ac-head-right {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px;
}
.ac-idx {
  font-weight: 800;
  color: #1e293b;
  min-width: 22px;
}
.ac-id {
  font-size: 12px;
  color: #475569;
}
.ac-loc {
  font-size: 12px;
  color: #64748b;
  max-width: 340px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.ac-tracks {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin: 8px 0;
}
.ac-track-chip {
  font-size: 11.5px;
  font-weight: 600;
  padding: 2px 9px;
  border-radius: 999px;
  border: 1px solid transparent;
}
.tc-blue { background: #eff6ff; color: #1d4ed8; border-color: #bfdbfe; }
.tc-purple { background: #f5f3ff; color: #6d28d9; border-color: #ddd6fe; }
.tc-red { background: #fef2f2; color: #b91c1c; border-color: #fecaca; }
.tc-amber { background: #fffbeb; color: #b45309; border-color: #fde68a; }
.tc-teal { background: #f0fdfa; color: #0f766e; border-color: #99f6e4; }
.tc-slate { background: #f1f5f9; color: #334155; border-color: #cbd5e1; }

.ac-findings {
  display: flex;
  flex-direction: column;
  gap: 6px;
  margin-bottom: 8px;
}
.finding-row {
  padding: 7px 10px;
  border-radius: 6px;
  font-size: 12.5px;
  line-height: 1.5;
}
.finding-row.f-hard {
  background: #fef2f2;
  border: 1px solid #fecaca;
}
.finding-row.f-warn {
  background: #fffbeb;
  border: 1px solid #fde68a;
}
.f-badge {
  display: inline-block;
  font-size: 10.5px;
  font-weight: 800;
  padding: 1px 5px;
  border-radius: 3px;
  margin-right: 6px;
  color: #fff;
}
.f-hard .f-badge { background: #dc2626; }
.f-warn .f-badge { background: #d97706; }
.f-code {
  font-family: ui-monospace, SFMono-Regular, Consolas, monospace;
  font-weight: 700;
  color: #1e293b;
  margin-right: 8px;
}
.f-title {
  font-weight: 700;
  color: #0f172a;
  margin-right: 8px;
}
.f-detail {
  color: #334155;
}
.f-fix {
  margin-top: 3px;
  font-size: 12px;
  color: #475569;
}

/* Submodel AI Card */
.ac-ai-box {
  margin: 8px 0;
  padding: 9px 12px;
  border-radius: 6px;
  border: 1px solid #99f6e4;
  background: #f0fdfa;
  font-size: 12.5px;
  line-height: 1.5;
}
.ac-ai-box.ai-confirm_structured {
  background: #f5f3ff;
  border-color: #c4b5fd;
}
.ac-ai-box.ai-confirm_corrupted_mc {
  background: #fef2f2;
  border-color: #fca5a5;
}
.ac-ai-box.ai-false_positive {
  background: #f8fafc;
  border-color: #cbd5e1;
}
.ai-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 4px;
}
.ai-tag {
  font-weight: 800;
  font-size: 12px;
  padding: 2px 8px;
  border-radius: 4px;
  background: #0d9488;
  color: #fff;
}
.ai-confirm_structured .ai-tag { background: #7c3aed; }
.ai-confirm_corrupted_mc .ai-tag { background: #dc2626; }
.ai-false_positive .ai-tag { background: #64748b; }
.ai-model {
  font-size: 11px;
  color: #64748b;
}
.ai-reason { color: #1e293b; }
.ai-plan { color: #0f766e; margin-top: 2px; }
.ai-confirm_structured .ai-plan { color: #5b21b6; }

/* Render Box */
.ac-render-box {
  margin-top: 8px;
  padding: 10px 12px;
  background: #fafbfc;
  border: 1px solid #e5e7eb;
  border-radius: 6px;
  overflow-x: auto;
  max-width: 100%;
}
.empty-content-warn {
  padding: 6px 10px;
  background: #fff1f2;
  border: 1px dashed #fda4af;
  border-radius: 5px;
  font-size: 12px;
  color: #be123c;
  margin-bottom: 8px;
}
.render-section {
  margin-bottom: 8px;
  padding-bottom: 8px;
  border-bottom: 1px dashed #e2e8f0;
}
.rs-label {
  font-size: 11.5px;
  font-weight: 700;
  color: #2563eb;
  margin-bottom: 4px;
}
.render-subs {
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.render-sub-item {
  background: #fff;
  border: 1px solid #e5e7eb;
  border-radius: 5px;
  padding: 8px 10px;
}
.rsi-head {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-bottom: 5px;
}
.rsi-badge {
  background: #eff6ff;
  color: #1d4ed8;
  font-size: 11px;
  font-weight: 700;
  padding: 1px 6px;
  border-radius: 4px;
}
.rsi-type {
  font-size: 11px;
  color: #64748b;
  font-family: monospace;
}
.rsi-label-tag {
  font-size: 11px;
  background: #f3e8ff;
  color: #6b21a8;
  padding: 1px 6px;
  border-radius: 4px;
}
.rsi-empty-text {
  font-size: 12px;
  color: #94a3b8;
  font-style: italic;
}
.rsi-opts {
  margin-top: 6px;
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.rsi-opt {
  display: flex;
  align-items: flex-start;
  gap: 6px;
  padding: 4px 8px;
  border-radius: 4px;
  background: #f8fafc;
  border: 1px solid #f1f5f9;
}
.rsi-opt.right {
  background: #f0fdf4;
  border-color: #bbf7d0;
}
.opt-k {
  font-weight: 700;
  color: #334155;
  flex-shrink: 0;
}
.opt-v { flex: 1; min-width: 0; }
.opt-ok { color: #16a34a; font-weight: 800; }

.rsi-ans, .rsi-ana {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  margin-top: 6px;
  padding-top: 6px;
  border-top: 1px dashed #f1f5f9;
}
.rsi-tag {
  flex-shrink: 0;
  font-size: 11px;
  font-weight: 700;
  padding: 1px 6px;
  border-radius: 3px;
}
.rsi-tag.ans { background: #dcfce7; color: #15803d; }
.rsi-tag.ana { background: #ede9fe; color: #6d28d9; }
.rsi-val { flex: 1; min-width: 0; }

.ac-info-strip {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 5px;
  margin-top: 8px;
  font-size: 11.5px;
  color: #64748b;
}
.info-chip {
  background: #f1f5f9;
  color: #475569;
  padding: 1px 6px;
  border-radius: 4px;
  font-family: monospace;
  font-size: 11px;
}
.ac-json {
  margin: 8px 0 0;
  padding: 10px;
  background: #0f172a;
  color: #e2e8f0;
  border-radius: 6px;
  font-size: 11.5px;
  max-height: 360px;
  overflow: auto;
}

.audit-pagination {
  padding: 8px 18px;
  background: #fff;
  border-top: 1px solid #e5e7eb;
  display: flex;
  justify-content: flex-end;
  flex-shrink: 0;
}

@media (max-width: 1200px) {
  .kpi-strip {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }
}
</style>
