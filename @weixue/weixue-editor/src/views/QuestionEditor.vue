<template>
  <div class="question-layout">
    <div class="editor-section" style="float: left; width: 45%">
      <h3 class="section-title">📚 文章编辑区 (WeixueEditor)</h3>

      <WeixueEditor
        ref="editorRef"
        v-model="articleContent"
        :upload-api="uploadApi"
        :upload-path="uploadPath"
        :upload-handler="myOssUploader"
        :enabled-tools="editorTools"
        :dropdown-blanks="dropdownBlanks"
        :question-sequence="currentQuestion.article_source"
        :plugins="plugins"
        placeholder="在这里输入文章或素材内容..."
        @update:markers="handleMarkersUpdate"
        @click-node="handleNodeClick"
        @plugin-event="handlePluginEvent"
        @plugins-ready="placeholderStatus = '插件已就绪'"
        @plugin-error="placeholderStatus = '插件初始化失败'"
        :show-label="false"
      >
        <template #toolbar-append="context">
          <button
            type="button"
            class="business-placeholder-tool"
            title="插入业务占位符"
            aria-label="插入业务占位符"
            :disabled="!context.ready"
            @mousedown.prevent="capturePlaceholderSelection(context)"
            @click="insertQuestionPlaceholder(context)"
          >
            <svg viewBox="0 0 24 24" aria-hidden="true">
              <path d="M4 7h16v10H4z" />
              <path d="M8 12h8" />
              <path d="M7 9v6M17 9v6" />
            </svg>
          </button>
        </template>
      </WeixueEditor>
    </div>

    <div
      class="form-section"
      style="float: right; width: 49%; margin-left: 1px"
    >
      <h3 class="section-title">⚙️ 题目设置面板</h3>

      <div class="form-card">
        <h4>当前题目基本信息</h4>
        <div class="form-group">
          <label>题目名称：</label>
          <input
            type="text"
            v-model="currentQuestion.title"
            placeholder="例如：阅读细节题 01"
          />
        </div>
      </div>

      <div class="form-card formula-test-card">
        <h4>📐 公式编辑弹窗独立调用（外层项目使用示例）</h4>
        <p class="panel-description">
          支持从 <code>@weixue/weixue-editor</code> 导出 <code>LatexFormulaDialog</code> 组件或 <code>openLatexFormulaDialog</code> 命令式函数，支持输入显示与保存。
        </p>
        <div class="form-group">
          <label>当前公式内容 (LaTeX)：</label>
          <textarea
            v-model="standaloneFormulaLatex"
            rows="3"
            class="custom-textarea"
            style="width: 100%; box-sizing: border-box; font-family: monospace; padding: 6px; border: 1px solid #dcdfe6; border-radius: 4px;"
            placeholder="输入 LaTeX，例如：\frac{-b \pm \sqrt{b^2 - 4ac}}{2a}"
          ></textarea>
        </div>
        <div v-if="standaloneFormulaResult" style="margin-bottom: 12px; padding: 8px; background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 4px; font-size: 13px;">
          <div><strong>上次保存属性：</strong></div>
          <pre style="margin: 4px 0 0; font-size: 12px; color: #475569; overflow-x: auto;">{{ JSON.stringify(standaloneFormulaResult, null, 2) }}</pre>
        </div>
        <div style="display: flex; gap: 8px; flex-wrap: wrap;">
          <button
            type="button"
            class="action-btn"
            style="padding: 6px 12px; background: #3b82f6; color: #fff; border: none; border-radius: 4px; cursor: pointer;"
            @click="showStandaloneDialog = true"
          >
            组件方式打开 (LatexFormulaDialog)
          </button>
          <button
            type="button"
            class="action-btn"
            style="padding: 6px 12px; background: #10b981; color: #fff; border: none; border-radius: 4px; cursor: pointer;"
            @click="handleOpenImperativeFormula"
          >
            函数方式打开 (openLatexFormulaDialog)
          </button>
          <button
            type="button"
            class="action-btn"
            style="padding: 6px 12px; background: #f1f5f9; color: #475569; border: 1px solid #cbd5e1; border-radius: 4px; cursor: pointer;"
            @click="standaloneFormulaLatex = '\\int_{a}^{b} f(x) \\, dx = F(b) - F(a)'"
          >
            填入微积分示例
          </button>
        </div>
      </div>

      <LatexFormulaDialog
        v-if="showStandaloneDialog"
        v-model:visible="showStandaloneDialog"
        v-model="standaloneFormulaLatex"
        @confirm="handleStandaloneConfirm"
      />

      <div class="form-card placeholder-settings-card">
        <h4>业务占位符（业务端调用）</h4>
        <p class="panel-description">
          业务方通过 toolbar-append 将工具图标插入编辑器工具栏，编辑器内置工具配置保持不变。
        </p>
        <div class="form-group">
          <label for="question-placeholder-current">当前选中的占位符</label>
          <select
            id="question-placeholder-current"
            v-model="activeQuestionPlaceholderId"
            class="custom-select question-placeholder-select"
            @change="selectQuestionPlaceholder(activeQuestionPlaceholderId)"
          >
            <option value="">-- 暂未选择 --</option>
            <option
              v-for="(item, index) in availableMarkers.questionPlaceholders"
              :key="item.id"
              :value="item.id"
            >
              占位符 {{ index + 1 }}：{{ item.label || "（空白）" }}
            </option>
          </select>
        </div>
        <div v-if="selectedQuestionPlaceholder" class="selected-placeholder-summary">
          <strong>{{ selectedQuestionPlaceholder.label || "（空白）" }}</strong>
          <span>{{ selectedQuestionPlaceholder.appearance }} / {{ selectedQuestionPlaceholder.width }}</span>
          <code>{{ selectedQuestionPlaceholder.id }}</code>
        </div>
        <div class="form-group">
          <label for="question-placeholder-label">新占位符文案</label>
          <input
            id="question-placeholder-label"
            v-model="placeholderDraft.label"
            type="text"
            placeholder="例如：请输入答案"
          />
        </div>
        <div class="placeholder-settings-grid">
          <div class="form-group">
            <label for="question-placeholder-appearance">样式</label>
            <select id="question-placeholder-appearance" v-model="placeholderDraft.appearance" class="custom-select">
              <option value="underline">下划线</option>
              <option value="box">方框</option>
            </select>
          </div>
          <div class="form-group">
            <label for="question-placeholder-width">宽度</label>
            <select id="question-placeholder-width" v-model="placeholderDraft.width" class="custom-select">
              <option value="small">短</option>
              <option value="medium">中</option>
              <option value="large">长</option>
            </select>
          </div>
        </div>
        <p class="help-text">
          当前占位符：{{ availableMarkers.questionPlaceholders.length }} 个
          <span v-if="placeholderStatus">（{{ placeholderStatus }}）</span>
        </p>
      </div>

      <div class="form-card question-sequence-settings-card">
        <h4>源题题序（模拟外部调用）</h4>
        <div class="question-sequence-source-grid">
          <div class="form-group">
            <label for="question-sequence-start">起始题序</label>
            <input
              id="question-sequence-start"
              :value="currentQuestion.article_source.question_start"
              type="text"
              inputmode="numeric"
              pattern="[0-9]*"
              autocomplete="off"
              @input="updateQuestionSequenceSource('question_start', $event)"
            />
          </div>
          <div class="form-group">
            <label for="question-sequence-end">结束题序</label>
            <input
              id="question-sequence-end"
              :value="currentQuestion.article_source.question_end"
              type="text"
              inputmode="numeric"
              pattern="[0-9]*"
              autocomplete="off"
              @input="updateQuestionSequenceSource('question_end', $event)"
            />
          </div>
          <div class="form-group">
            <label for="question-sequence-paragraph">段落题序</label>
            <input
              id="question-sequence-paragraph"
              :value="currentQuestion.article_source.paragraph_question"
              type="text"
              inputmode="numeric"
              pattern="[0-9]*"
              autocomplete="off"
              @input="updateQuestionSequenceSource('paragraph_question', $event)"
            />
          </div>
        </div>
      </div>

      <div class="form-card dropdown-settings-card">
        <h4>下拉空设置</h4>

        <div v-if="availableMarkers.dropdownBlanks.length" class="dropdown-marker-list">
          <button
            v-for="(item, index) in availableMarkers.dropdownBlanks"
            :key="item.id"
            type="button"
            class="dropdown-marker-button"
            :class="{ active: activeDropdownBlankId === item.id }"
            @click="selectDropdownBlank(item.id)"
          >
            下拉空 {{ index + 1 }}
            <span>{{ item.id }}</span>
          </button>
        </div>
        <div v-else class="empty-tip">请在左侧光标处点击【插入下拉框】</div>

        <template v-if="activeDropdownBlankId">
          <div class="dropdown-editor-heading">
            <strong>当前编辑：{{ activeDropdownBlankId }}</strong>
            <div class="inline-actions">
              <button type="button" class="small-action" @click="addDropdownOption">
                添加选项
              </button>
              <button type="button" class="delete-node-btn" @click="deleteDropdownBlank">
                删除下拉空
              </button>
            </div>
          </div>

          <div v-if="dropdownDraft.length" class="dropdown-option-list">
            <div v-for="option in dropdownDraft" :key="option.id" class="dropdown-option-row">
              <input
                type="radio"
                name="dropdown-right-option"
                :checked="option.is_right"
                title="设为正确项"
                @change="setCorrectDropdownOption(option.id)"
              />
              <input v-model="option.text" type="text" placeholder="输入候选项" />
              <button
                type="button"
                class="remove-option"
                title="删除候选项"
                @click="removeDropdownOption(option.id)"
              >
                删除
              </button>
            </div>
          </div>
          <div v-else class="empty-tip">暂无候选项，请点击“添加选项”。</div>

          <button type="button" class="save-dropdown-btn" @click="saveDropdownOptions">
            保存下拉选项
          </button>
        </template>
      </div>

      <div class="form-card normal-blank-settings-card">
        <h4>普通填空设置</h4>

        <div v-if="availableMarkers.normalBlanks.length" class="normal-blank-marker-list">
          <button
            v-for="(item, index) in availableMarkers.normalBlanks"
            :key="item.id"
            type="button"
            class="normal-blank-marker-button"
            :class="{ active: activeNormalBlankId === item.id }"
            @click="selectNormalBlank(item.id)"
          >
            {{ item.id }}
          </button>
        </div>
        <div v-else class="empty-tip">请在左侧光标处点击【插入填空】</div>

        <template v-if="activeNormalBlankId">
          <div class="normal-blank-editor-heading">
            <strong>第 {{ activeNormalBlankIndex }} 空</strong>
            <div class="inline-actions">
              <span>{{ activeNormalBlankId }}</span>
              <button type="button" class="delete-node-btn" @click="deleteNormalBlank">
                删除填空
              </button>
            </div>
          </div>

          <div class="form-group">
            <label>关联左侧填空</label>
            <select v-model="normalBlankDraft.linkedBlankId" class="custom-select">
              <option value="">-- 不关联 --</option>
              <option
                v-for="(item, index) in availableMarkers.normalBlanks"
                :key="item.id"
                :value="item.id"
              >
                第 {{ index + 1 }} 空
              </option>
            </select>
          </div>

          <div class="form-group">
            <label>标准答案（支持变体）</label>
            <div
              v-for="(_answer, index) in normalBlankDraft.answers"
              :key="index"
              class="normal-blank-answer-row"
            >
              <span>✓</span>
              <textarea
                v-model="normalBlankDraft.answers[index]"
                rows="2"
                placeholder="输入可接受答案"
              />
              <button
                v-if="normalBlankDraft.answers.length > 1"
                type="button"
                class="remove-option"
                @click="removeNormalBlankAnswer(index)"
              >
                删除
              </button>
            </div>
            <button type="button" class="add-answer-btn" @click="addNormalBlankAnswer">
              ＋增加可接受答案
            </button>
          </div>

          <div class="form-group">
            <label>解析说明（可选）</label>
            <textarea
              v-model="normalBlankDraft.explanation"
              rows="3"
              placeholder="请输入该题的解析..."
            />
          </div>

          <button type="button" class="save-normal-blank-btn" @click="saveNormalBlankConfig">
            保存填空配置
          </button>
        </template>
      </div>

      <div class="form-card image-blank-settings-card">
        <h4>图片挖空设置</h4>

        <div v-if="availableMarkers.imageBlanks.length" class="image-blank-marker-list">
          <div
            v-for="(item, index) in availableMarkers.imageBlanks"
            :key="`${item.imageKey || 'image'}-${item.id}`"
            class="image-blank-setting"
          >
            <div class="image-blank-setting-heading">
              <strong>{{ item.id }}</strong>
            </div>
            <div class="form-group">
              <label>标准答案（支持变体）</label>
              <input
                type="text"
                :value="item.answer || ''"
                placeholder="输入标准答案"
                @input="updateImageBlank(item.imageKey, item.id, 'answer', $event.target.value)"
              />
            </div>
            <div class="form-group">
              <label>可接受答案</label>
              <div class="image-blank-accepted-list">
                <div
                  v-for="(answer, answerIndex) in imageBlankAcceptedAnswers(item)"
                  :key="`${item.id}-accepted-${answerIndex}`"
                  class="image-blank-accepted-row"
                >
                  <span>✓</span>
                  <input
                    type="text"
                    :value="answer"
                    placeholder="输入可接受答案"
                    @input="updateImageBlankAcceptedAnswer(item, answerIndex, $event.target.value)"
                  />
                  <button
                    type="button"
                    class="remove-option"
                    title="删除可接受答案"
                    @click="removeImageBlankAcceptedAnswer(item, answerIndex)"
                  >
                    删除
                  </button>
                </div>
              </div>
              <button type="button" class="add-answer-btn" @click="addImageBlankAcceptedAnswer(item)">
                ＋增加可接受答案
              </button>
            </div>
          </div>
        </div>
        <div v-else class="empty-tip">请在左侧图片工具栏点击【图片框】并在图片上添加挖空</div>
      </div>

      <div class="form-card">
        <h4>🔗 标记绑定联动区</h4>

        <div class="form-group" v-if="availableMarkers.highlights.length > 0">
          <label class="highlight-label">绑定阅读高亮区域：</label>
          <select
            v-model="currentQuestion.boundHighlightId"
            class="custom-select"
          >
            <option value="">-- 请选择要绑定的高亮句子 --</option>
            <option
              v-for="hl in availableMarkers.highlights"
              :key="hl.id"
              :value="hl.id"
            >
              {{
                hl.text.length > 15
                  ? hl.text.substring(0, 15) + "..."
                  : hl.text || "空文本"
              }}
              (ID: {{ hl.id.substring(0, 8) }})
            </option>
          </select>
          <p class="help-text" v-if="currentQuestion.boundHighlightId">
            ✅ 已绑定高亮 ID: {{ currentQuestion.boundHighlightId }}
          </p>
        </div>
        <div v-else class="empty-tip">
          请在左侧文章中划选文字并点击【🖍️ 标记高亮】
        </div>

        <hr class="divider" />

        <div class="form-group" v-if="availableMarkers.squares.length > 0">
          <label>检测到的插入题坑位：</label>
          <ul class="marker-list">
            <li v-for="(sq, index) in availableMarkers.squares" :key="sq.id">
              <span class="badge">插入点 {{ index + 1 }}</span> ID: {{ sq.id }}
            </li>
          </ul>
        </div>

        <hr class="divider" />

        <div class="form-group" v-if="availableMarkers.blanks.length > 0">
          <label>检测到的填空坑位：</label>
          <ul class="marker-list">
            <li
              v-for="(blank, index) in availableMarkers.blanks"
              :key="blank.id"
              style="
                flex-direction: column;
                align-items: flex-start;
                background: white;
                border: 1px solid #e2e8f0;
                padding: 10px;
                border-radius: 6px;
              "
            >
              <div style="display: flex; align-items: center; width: 100%">
                <span class="badge blank-badge">空 {{ index + 1 }}</span>
                <span
                  style="font-weight: bold; margin-left: 8px; color: #1e293b"
                >
                  原词: {{ blank.original || "无 (空白处新建)" }}
                </span>
                <span
                  style="margin-left: auto; font-size: 12px; color: #64748b"
                >
                  模式: {{ blank.mode === "duolingo" ? "多邻国" : "普通长线" }}
                </span>
              </div>

              <div
                style="
                  margin-top: 8px;
                  font-family: Courier New, monospace;
                  font-size: 15px;
                  background: #f8fafc;
                  padding: 6px 10px;
                  border-radius: 4px;
                  border: 1px dashed #cbd5e1;
                  width: 100%;
                  box-sizing: border-box;
                "
              >
                <span style="font-size: 12px; color: #94a3b8; margin-right: 6px"
                  >结构:</span
                >

                <span
                  v-for="(item, i) in blank.mark"
                  :key="i"
                  :style="{
                    color: item.is_input ? '#ef4444' : '#0f172a',
                    borderBottom: item.is_input ? '2px solid #ef4444' : 'none',
                    fontWeight: 'bold',
                    margin: '0 2px',
                    padding: '0 2px',
                  }"
                >
                  {{ item.is_input ? item.value || "_" : item.value }}
                </span>

                <span
                  style="
                    color: #64748b;
                    font-size: 12px;
                    margin-left: 10px;
                    font-family: sans-serif;
                  "
                >
                  (需填 {{ blank.mark.filter((m) => m.is_input).length }} 格)
                </span>
              </div>
            </li>
          </ul>
        </div>
        <div
          class="form-group"
          v-if="
            availableMarkers.wordBlanks && availableMarkers.wordBlanks.length > 0
          "
        >
          <label>检测到的词汇整词坑位：</label>
          <ul class="marker-list">
            <li
              v-for="(wb, index) in availableMarkers.wordBlanks"
              :key="wb.id"
              style="
                background: white;
                border: 1px solid #e2e8f0;
                padding: 10px;
                border-radius: 6px;
                margin-bottom: 8px;
              "
            >
              <div style="display: flex; align-items: center; width: 100%">
                <span class="badge word-blank-badge"
                  >整词 {{ index + 1 }}</span
                >
                <span
                  style="font-weight: bold; margin-left: 8px; color: #1e293b"
                >
                  原词: {{ wb.original || "未设置" }}
                </span>
                <span
                  style="margin-left: auto; font-size: 12px; color: #64748b"
                >
                  ID: {{ wb.id ? wb.id.substring(0, 8) : "N/A" }}
                </span>
              </div>
            </li>
          </ul>
        </div>
        <div
          class="form-group"
          v-if="
            availableMarkers.contentOptions && availableMarkers.contentOptions.length > 0
          "
        >
          <label>检测到的内容选项坑位：</label>
          <ul class="marker-list">
            <li
              v-for="(opt, index) in availableMarkers.contentOptions"
              :key="opt.id"
              style="
                background: white;
                border: 1px solid #e2e8f0;
                padding: 10px;
                border-radius: 6px;
                margin-bottom: 8px;
              "
            >
              <div style="display: flex; align-items: center; width: 100%">
                <span class="badge content-option-badge"
                  >选项 {{ index + 1 }}</span
                >
                <span
                  style="font-weight: bold; margin-left: 8px; color: #1e293b"
                >
                  内容: {{ opt.content || "未设置" }}
                </span>
                <span
                  style="margin-left: auto; font-size: 12px; color: #64748b"
                >
                  ID: {{ opt.id ? opt.id.substring(0, 8) : "N/A" }}
                </span>
              </div>
            </li>
          </ul>
        </div>
      </div>

      <button class="save-btn" @click="saveQuestionData">
        💾 模拟保存数据
      </button>
    </div>
  </div>
</template>

<script setup>
import { computed, ref } from "vue";
// import WeixueEditor from "../WeixueEditor/NewEditor.vue";
import WeixueEditor from "../WeixueEditor/NewEditor.vue";
import { LatexFormulaDialog, openLatexFormulaDialog } from "../weixue-editor";
import { normalizeImageBlankRegions } from "../WeixueEditor/utils/imageBlank";
import { configureWeixueEditorPlugin } from "../WeixueEditor/plugin";
import { questionPlaceholderPlugin } from "../examples/questionPlaceholderPlugin";

const showStandaloneDialog = ref(false);
const standaloneFormulaLatex = ref("\\frac{-b \\pm \\sqrt{b^2 - 4ac}}{2a}");
const standaloneFormulaResult = ref(null);

const handleStandaloneConfirm = (attrs) => {
  standaloneFormulaResult.value = attrs;
  console.log("组件方式保存成功：", attrs);
};

const handleOpenImperativeFormula = async () => {
  const result = await openLatexFormulaDialog({
    latex: standaloneFormulaLatex.value,
    displayMode: "inline",
  });
  if (result) {
    standaloneFormulaLatex.value = result.latex;
    standaloneFormulaResult.value = result;
    console.log("函数方式保存成功：", result);
  }
};

const editorRef = ref(null);
const editorTools = [
  "bold",
  "italic",
  "table",
  "columns",
  "freeLayout",
  "image",
  "audio",
  "video",
  "latexFormula",
  "flowChart",
  "fullscreen",
  "dropdownBlank",
  "normalBlank",
  "questionSequence",
  "questionHighlight",
];

const plugins = [configureWeixueEditorPlugin(
  questionPlaceholderPlugin,
  {
    defaultLabel: "",
    defaultAppearance: "underline",
    defaultWidth: "medium",
  },
  "question-placeholder:v1:blank:underline:medium",
)];

const placeholderSelection = ref(null);
const activeQuestionPlaceholderId = ref("");
const placeholderDraft = ref({
  label: "",
  appearance: "underline",
  width: "medium",
});
const placeholderStatus = ref("");

// 图片上传配置
const uploadApi = ref("tiku/system/file/get-sign-for-oss-upload"); // 后端签名接口
const uploadPath = ref("articles/images"); // 自定义上传路径，由外部父页面传入

import { processImage, myOssUploader } from "../utils/imageUpload"; // 确保路径指向你上传 imageUpload.ts 的位置

// 1. 模拟：数据库里取出来的 Portable Text 文章内容
const articleContent = ref([
  {
    _key: "57cb2ab8-911d-4b40-ac10-07137537051b",
    _type: "block",
    style: "normal",
    children: [
      {
        _key: "sdwb9i9e",
        _type: "span",
        text: "Biologists, who commonly study",
        marks: [],
      },
      {
        _key: "vehijdua",
        _type: "span",
        text: " the",
        marks: ["q-mark-vrkfzcl4"],
      },
      {
        _key: "4k7l9vx2",
        _type: "paragraphMarker",
        id: "p-anchor-0cmbp7vd",
      },
      {
        _key: "27kae0y6",
        _type: "span",
        text: " dis",
        marks: ["q-mark-vrkfzcl4"],
      },
      {
        _key: "l2z3xlvj",
        _type: "span",
        text: "tribution of plant and animal species in different environments - their biogeography - strive",
        marks: [],
      },
      {
        _key: "hpwmfps5",
        _type: "insertSquare",
        id: "sq-miyb5cav",
      },
      {
        _key: "8q9pb12o",
        _type: "span",
        text: "to develop interpretations or explanation of the patterns of species distribution, but these may be incorrect if the effects of human beings are not taken ",
        marks: [],
      },
      {
        _key: "aktqjzpj",
        _type: "span",
        text: "into ",
        marks: ["q-mark-a2aa8eoc"],
      },
      {
        _key: "v240ppvq",
        _type: "span",
        text: "consideration. In  some  cases,  these  effects  may  be  accidental ; for example, some species of rat were unintentionally ",
        marks: [],
      },
      {
        _key: "a03v4hu2",
        _type: "blank",
        id: "blank-9zzsctkp",
        mark: [
          {
            value: "t",
            is_input: true,
          },
          {
            value: "r",
            is_input: true,
          },
          {
            value: "a",
            is_input: true,
          },
          {
            value: "n",
            is_input: true,
          },
          {
            value: "s",
            is_input: true,
          },
          {
            value: "p",
            is_input: false,
          },
          {
            value: "o",
            is_input: false,
          },
          {
            value: "r",
            is_input: false,
          },
          {
            value: "t",
            is_input: false,
          },
          {
            value: "e",
            is_input: false,
          },
          {
            value: "d",
            is_input: false,
          },
        ],
        original: "transported",
      },
      {
        _key: "1j7g9tyc",
        _type: "span",
        text: " aboard ships from Europe to the islands of the South Pacific. In other cases, species distributions may have been deliberately modified by human beings. The Polynesians in the South Pacific intentionally moved the kumara (sweet potato) to islands in that region to provide the population with a new food crop.",
        marks: [],
      },
    ],
    markDefs: [
      {
        _key: "q-mark-vrkfzcl4",
        _type: "questionHighlight",
      },
      {
        _key: "q-mark-a2aa8eoc",
        _type: "questionHighlight",
      },
    ],
  },
  {
    _key: "reqhow0t",
    _type: "block",
    style: "normal",
    children: [
      {
        _key: "oxl8szhu",
        _type: "span",
        text: "",
      },
    ],
    markDefs: [],
  },
]);

// 2. 模拟：当前正在编辑的题目表单数据 (💡 这里解决了你报错的问题！)
const currentQuestion = ref({
  id: "Q001",
  title: "托福阅读测试题",
  boundHighlightId: "", // 必须初始化，否则 v-model 会报错 undefined
  boundSquareId: "",
  article_source: {
    question_start: "1",
    question_end: "5",
    paragraph_question: "1",
  },
});

const availableMarkers = ref({
  highlights: [],
  markers: [],
  squares: [],
  blanks: [],
  wordBlanks: [],
  dropdownBlanks: [],
  normalBlanks: [],
  imageBlanks: [],
  contentOptions: [],
  questionPlaceholders: [],
});
const selectedQuestionPlaceholder = computed(() =>
  availableMarkers.value.questionPlaceholders.find(
    (item) => item.id === activeQuestionPlaceholderId.value,
  ) || null,
);

const dropdownBlanks = ref({});
const activeDropdownBlankId = ref("");
const dropdownDraft = ref([]);
const normalBlankConfigs = ref({});
const activeNormalBlankId = ref("");
const normalBlankDraft = ref({
  linkedBlankId: "",
  answers: [""],
  explanation: "",
});
const imageBlankAnswerDrafts = ref({});

const updateQuestionSequenceSource = (field, event) => {
  const value = event?.target?.value ?? event ?? "";
  currentQuestion.value.article_source[field] = String(value).replace(/\D/g, "");
};

const createNormalBlankConfig = (id) => ({
  linkedBlankId: id,
  answers: [""],
  explanation: "",
});

const selectNormalBlank = (id) => {
  const config = normalBlankConfigs.value[id] || createNormalBlankConfig(id);
  activeNormalBlankId.value = id;
  normalBlankDraft.value = {
    ...config,
    answers: Array.isArray(config.answers) && config.answers.length
      ? [...config.answers]
      : [""],
  };
};

const activeNormalBlankIndex = computed(() => {
  const index = availableMarkers.value.normalBlanks.findIndex(
    (item) => item.id === activeNormalBlankId.value,
  );
  return index >= 0 ? index + 1 : 1;
});

const addNormalBlankAnswer = () => {
  normalBlankDraft.value.answers.push("");
};

const removeNormalBlankAnswer = (index) => {
  normalBlankDraft.value.answers.splice(index, 1);
};

const saveNormalBlankConfig = () => {
  const id = activeNormalBlankId.value;
  if (!id) return;

  normalBlankConfigs.value = {
    ...normalBlankConfigs.value,
    [id]: {
      linkedBlankId: normalBlankDraft.value.linkedBlankId,
      answers: normalBlankDraft.value.answers
        .map((answer) => answer.trim())
        .filter(Boolean),
      explanation: normalBlankDraft.value.explanation.trim(),
    },
  };
};

const selectDropdownBlank = (id) => {
  activeDropdownBlankId.value = id;
  dropdownDraft.value = (dropdownBlanks.value[id] || []).map((option) => ({
    ...option,
  }));
};

const handleNodeClick = (payload) => {
  if (!payload?.id) return;
  if (payload.type === "dropdownBlank") {
    selectDropdownBlank(payload.id);
    return;
  }
  if (payload.type === "normalBlank") {
    selectNormalBlank(payload.id);
  }
};

const capturePlaceholderSelection = (context) => {
  placeholderSelection.value = context?.captureSelection?.() || null;
  placeholderStatus.value = placeholderSelection.value ? "已记录插入位置" : "请先在正文中放置光标";
};

const insertQuestionPlaceholder = (context) => {
  const selection = placeholderSelection.value || context?.captureSelection?.();
  const api = context?.plugins?.get?.("business.question-placeholder");
  if (!selection || !api) {
    placeholderStatus.value = "插入位置已失效，请重新选择正文位置";
    return;
  }

  const content = api.createContent({ ...placeholderDraft.value });
  const inserted = context.insertContent(
    content,
    { selection, focus: true },
  );
  if (!inserted) {
    context.releaseSelection(selection);
    placeholderStatus.value = "插入位置已失效，请重新选择正文位置";
    return;
  }
  placeholderSelection.value = null;
  activeQuestionPlaceholderId.value = content.attrs?.id || "";
  placeholderStatus.value = "已插入";
};

const selectQuestionPlaceholder = (id) => {
  activeQuestionPlaceholderId.value = id || "";
};

const handlePluginEvent = (event) => {
  if (event?.pluginId === "business.question-placeholder" && event.name === "placeholder-click") {
    activeQuestionPlaceholderId.value = event.payload?.id || "";
    placeholderStatus.value = `已选中 ${event.payload?.id || "占位符"}`;
  }
};

const addDropdownOption = () => {
  const id = activeDropdownBlankId.value;
  if (!id) return;
  dropdownDraft.value.push({
    id: `${id}-option-${String(dropdownDraft.value.length + 1).padStart(3, "0")}`,
    text: "",
    is_right: dropdownDraft.value.length === 0,
  });
};

const setCorrectDropdownOption = (optionId) => {
  dropdownDraft.value = dropdownDraft.value.map((option) => ({
    ...option,
    is_right: option.id === optionId,
  }));
};

const removeDropdownOption = (optionId) => {
  const removed = dropdownDraft.value.find((option) => option.id === optionId);
  dropdownDraft.value = dropdownDraft.value.filter((option) => option.id !== optionId);
  if (removed?.is_right && dropdownDraft.value.length) {
    dropdownDraft.value[0].is_right = true;
  }
};

const saveDropdownOptions = () => {
  const id = activeDropdownBlankId.value;
  if (!id) return;
  const options = dropdownDraft.value
    .map((option) => ({ ...option, text: option.text.trim() }))
    .filter((option) => option.text);
  if (options.length && !options.some((option) => option.is_right)) {
    options[0].is_right = true;
  }
  dropdownDraft.value = options.map((option) => ({ ...option }));
  dropdownBlanks.value = {
    ...dropdownBlanks.value,
    [id]: options.map((option) => ({ ...option })),
  };
};

const deleteInlineNode = (type, id) => {
  const instance = editorRef.value?.getEditor?.();
  if (!instance || !id) return false;

  let position = null;
  let size = 0;
  instance.state.doc.descendants((node, pos) => {
    if (node.type.name !== type || node.attrs.id !== id) return;
    position = pos;
    size = node.nodeSize;
    return false;
  });

  if (position === null) return false;
  return instance.chain().focus().deleteRange({
    from: position,
    to: position + size,
  }).run();
};

const deleteDropdownBlank = () => {
  const id = activeDropdownBlankId.value;
  if (!id || !window.confirm("确定删除该下拉空吗？")) return;

  if (!deleteInlineNode("dropdownBlank", id)) return;
  const { [id]: _removed, ...rest } = dropdownBlanks.value;
  dropdownBlanks.value = rest;
  activeDropdownBlankId.value = "";
  dropdownDraft.value = [];
};

const deleteNormalBlank = () => {
  const id = activeNormalBlankId.value;
  if (!id || !window.confirm("确定删除该填空吗？")) return;

  if (!deleteInlineNode("normalBlank", id)) return;
  const { [id]: _removed, ...rest } = normalBlankConfigs.value;
  normalBlankConfigs.value = rest;
  activeNormalBlankId.value = "";
  normalBlankDraft.value = createNormalBlankConfig("");
};

const updateImageBlank = (imageKey, blankId, field, value) => {
  const instance = editorRef.value?.getEditor?.();
  if (!instance || !blankId) return;

  let transaction = instance.state.tr;
  let changed = false;
  instance.state.doc.descendants((node, pos) => {
    if (node.type.name !== "image") return;
    if (imageKey && node.attrs?._key !== imageKey) return;

    const blanks = normalizeImageBlankRegions(node.attrs?.blanks);
    if (!blanks.some((blank) => blank.id === blankId)) return;

    const nextBlanks = blanks.map((blank) => {
      if (blank.id !== blankId) return blank;
      if (field === "acceptedAnswers") {
        return {
          ...blank,
          acceptedAnswers: Array.isArray(value)
            ? value.map((answer) => String(answer || "").trim()).filter(Boolean)
            : String(value || "")
              .split(/[、,，]/)
              .map((answer) => answer.trim())
              .filter(Boolean),
        };
      }
      return { ...blank, answer: String(value || "") };
    });
    transaction = transaction.setNodeMarkup(pos, node.type, {
      ...node.attrs,
      blanks: nextBlanks,
    });
    changed = true;
    return false;
  });

  if (changed) instance.view.dispatch(transaction);
};

const imageBlankDraftKey = (item) => `${item.imageKey || "image"}:${item.id}`;

const imageBlankAcceptedAnswers = (item) => {
  const draft = imageBlankAnswerDrafts.value[imageBlankDraftKey(item)];
  return Array.isArray(draft) ? draft : (item.acceptedAnswers || []);
};

const setImageBlankAcceptedAnswers = (item, answers) => {
  const key = imageBlankDraftKey(item);
  imageBlankAnswerDrafts.value = {
    ...imageBlankAnswerDrafts.value,
    [key]: [...answers],
  };
  updateImageBlank(item.imageKey, item.id, "acceptedAnswers", answers);
};

const addImageBlankAcceptedAnswer = (item) => {
  setImageBlankAcceptedAnswers(item, [...imageBlankAcceptedAnswers(item), ""]);
};

const updateImageBlankAcceptedAnswer = (item, index, value) => {
  const answers = [...imageBlankAcceptedAnswers(item)];
  answers[index] = value;
  setImageBlankAcceptedAnswers(item, answers);
};

const removeImageBlankAcceptedAnswer = (item, index) => {
  const answers = imageBlankAcceptedAnswers(item).filter((_, answerIndex) => answerIndex !== index);
  setImageBlankAcceptedAnswers(item, answers);
};

// 4. 接收编辑器实时抛出的标记数据
const handleMarkersUpdate = (markersData) => {
  console.log(markersData, "markersData");

  const questionPlaceholders = Array.isArray(markersData.pluginMarkers)
    ? markersData.pluginMarkers.filter((item) => item?.type === "questionPlaceholder")
    : [];
  availableMarkers.value = {
    ...markersData,
    dropdownBlanks: markersData.dropdownBlanks || [],
    normalBlanks: markersData.normalBlanks || [],
    imageBlanks: markersData.imageBlanks || [],
    questionPlaceholders,
  };
  const placeholderIds = new Set(questionPlaceholders.map((item) => item.id));
  if (activeQuestionPlaceholderId.value && !placeholderIds.has(activeQuestionPlaceholderId.value)) {
    activeQuestionPlaceholderId.value = "";
  }
  if (!activeQuestionPlaceholderId.value && questionPlaceholders.length) {
    activeQuestionPlaceholderId.value = questionPlaceholders[0].id;
  }
  console.log("🔄 父组件接收到标记更新:", markersData);

  // 容错处理：如果当前绑定的高亮在左侧被老师删除了，右侧自动清空绑定
  if (currentQuestion.value.boundHighlightId) {
    const isStillExist = markersData.highlights.some(
      (h) => h.id === currentQuestion.value.boundHighlightId
    );
    if (!isStillExist) {
      currentQuestion.value.boundHighlightId = "";
      console.log("⚠️ 绑定的高亮已被删除，自动解除绑定");
    }
  }

  if (
    activeDropdownBlankId.value &&
    !availableMarkers.value.dropdownBlanks.some(
      (item) => item.id === activeDropdownBlankId.value,
    )
  ) {
    activeDropdownBlankId.value = "";
    dropdownDraft.value = [];
  }

  const normalBlankIds = new Set(
    availableMarkers.value.normalBlanks.map((item) => item.id),
  );
  normalBlankConfigs.value = Object.fromEntries(
    Object.entries(normalBlankConfigs.value).filter(([id]) => normalBlankIds.has(id)),
  );
  if (activeNormalBlankId.value && !normalBlankIds.has(activeNormalBlankId.value)) {
    activeNormalBlankId.value = "";
    normalBlankDraft.value = createNormalBlankConfig("");
  }
};

// 5. 模拟保存动作
const saveQuestionData = () => {
  const payload = {
    article: articleContent.value,
    question: currentQuestion.value,
    extractedMarkers: availableMarkers.value,
    dropdownBlanks: dropdownBlanks.value,
    normalBlankConfigs: normalBlankConfigs.value,
  };
  console.log("🚀 准备发送给后端的数据：", JSON.parse(JSON.stringify(payload)));
  alert("保存成功！请打开浏览器控制台 (Console) 查看完整提交数据。");
};
</script>

<style scoped>
/* 简单的左右分栏布局，方便测试 */
.question-layout {
  display: flex;
  gap: 20px;
  padding: 20px;
  background-color: #f1f5f9;
  min-height: 100vh;
  box-sizing: border-box;
}

.editor-section {
  flex: 3;
  display: flex;
  flex-direction: column;
}

.form-section {
  flex: 2;
  background: white;
  border-radius: 8px;
  padding: 20px;
  border: 1px solid #e2e8f0;
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.section-title {
  margin-top: 0;
  margin-bottom: 15px;
  color: #1e293b;
  font-size: 18px;
}

.form-card {
  background: #f8fafc;
  border: 1px solid #e2e8f0;
  padding: 15px;
  border-radius: 6px;
}

.form-card h4 {
  margin-top: 0;
  margin-bottom: 15px;
  color: #334155;
  font-size: 15px;
  border-bottom: 2px solid #e2e8f0;
  padding-bottom: 8px;
}

.panel-description {
  margin: -4px 0 14px;
  color: #64748b;
  font-size: 12px;
  line-height: 1.5;
}

.placeholder-settings-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
}

.placeholder-settings-grid .form-group {
  margin-bottom: 10px;
}

.business-placeholder-tool {
  display: inline-flex;
  width: 32px;
  height: 32px;
  align-items: center;
  justify-content: center;
  margin-left: 8px;
  padding: 0;
  border: 1px solid #ea580c;
  border-radius: 6px;
  background: #fff7ed;
  color: #c2410c;
  cursor: pointer;
}

.business-placeholder-tool svg {
  width: 18px;
  height: 18px;
  flex: 0 0 auto;
  fill: none;
  stroke: currentColor;
  stroke-linecap: round;
  stroke-linejoin: round;
  stroke-width: 1.8;
}

.business-placeholder-tool:hover {
  background: #ffedd5;
}

.business-placeholder-tool:disabled {
  cursor: not-allowed;
  opacity: 0.5;
}

.selected-placeholder-summary {
  display: grid;
  gap: 4px;
  margin: -4px 0 14px;
  padding: 10px 12px;
  border: 1px solid #fed7aa;
  border-radius: 6px;
  background: #fff7ed;
  color: #9a3412;
  font-size: 12px;
}

.selected-placeholder-summary code {
  overflow: hidden;
  color: #7c2d12;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.question-sequence-source-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 12px;
}

@media (max-width: 720px) {
  .question-sequence-source-grid {
    grid-template-columns: 1fr;
  }
}

.question-sequence-source-grid .form-group {
  margin-bottom: 0;
}

.question-sequence-source-grid input {
  width: 100%;
  box-sizing: border-box;
  padding: 8px 12px;
  border: 1px solid #cbd5e1;
  border-radius: 6px;
  font-size: 14px;
}

.form-group {
  margin-bottom: 15px;
}

.form-group label {
  display: block;
  font-size: 13px;
  color: #475569;
  margin-bottom: 6px;
  font-weight: bold;
}

.form-group input[type="text"] {
  width: 100%;
  box-sizing: border-box;
  padding: 8px 12px;
  border: 1px solid #cbd5e1;
  border-radius: 6px;
  font-size: 14px;
}

.custom-select {
  width: 100%;
  padding: 8px 12px;
  border: 1px solid #cbd5e1;
  border-radius: 6px;
  font-size: 14px;
  background-color: white;
}

.help-text {
  font-size: 12px;
  color: #10b981;
  margin-top: 6px;
  margin-bottom: 0;
}

.empty-tip {
  font-size: 13px;
  color: #94a3b8;
  text-align: center;
  padding: 20px 0;
  background: #f1f5f9;
  border-radius: 6px;
  border: 1px dashed #cbd5e1;
}

.divider {
  border: none;
  border-top: 1px solid #e2e8f0;
  margin: 15px 0;
}

.marker-list {
  list-style: none;
  padding: 0;
  margin: 0;
  font-size: 13px;
  color: #475569;
}

.marker-list li {
  margin-bottom: 8px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.badge {
  background: #e0e7ff;
  color: #4338ca;
  padding: 2px 6px;
  border-radius: 4px;
  font-size: 12px;
  font-weight: bold;
}

.blank-badge {
  background: #fee2e2;
  color: #ef4444;
}

.word-blank-badge {
  background: #f0fdf4;
  color: #16a34a;
}

.content-option-badge {
  background: #fef2f2;
  color: #ef4444;
}

.dropdown-marker-list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 14px;
}

.normal-blank-marker-list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 14px;
}

.dropdown-marker-button,
.small-action,
.remove-option,
.save-dropdown-btn {
  border: 1px solid #cbd5e1;
  border-radius: 5px;
  background: #fff;
  color: #334155;
  cursor: pointer;
}

.dropdown-marker-button {
  display: flex;
  flex-direction: column;
  gap: 2px;
  padding: 7px 9px;
  text-align: left;
}

.dropdown-marker-button span {
  color: #64748b;
  font-size: 11px;
}

.dropdown-marker-button.active {
  border-color: #ef4444;
  background: #fff1f2;
  color: #be123c;
}

.normal-blank-marker-button {
  padding: 7px 12px;
  border: 1px solid #fecaca;
  border-radius: 6px;
  background: #fff7f7;
  color: #dc2626;
  font-weight: 600;
  cursor: pointer;
}

.normal-blank-marker-button.active {
  border-color: #ef4444;
  background: #fee2e2;
  box-shadow: 0 0 0 2px #fee2e2;
}

.image-blank-marker-list {
  display: grid;
  gap: 12px;
}

.image-blank-setting {
  padding: 10px;
  border: 1px solid #fecaca;
  border-radius: 6px;
  background: #fff7f7;
}

.image-blank-setting-heading {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 10px;
}

.image-blank-setting-heading strong {
  color: #dc2626;
}

.image-blank-setting-heading span {
  color: #94a3b8;
  font-size: 12px;
}

.image-blank-accepted-list {
  display: grid;
  gap: 8px;
}

.image-blank-accepted-row {
  display: grid;
  grid-template-columns: 24px minmax(0, 1fr) auto;
  align-items: center;
  gap: 8px;
}

.image-blank-accepted-row > span {
  color: #22c55e;
  font-weight: bold;
  text-align: center;
}

.image-blank-accepted-row input[type="text"] {
  min-width: 0;
}

.dropdown-editor-heading {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin: 12px 0 8px;
  font-size: 13px;
}

.inline-actions {
  display: flex;
  align-items: center;
  gap: 8px;
}

.normal-blank-editor-heading {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin: 12px 0;
}

.normal-blank-editor-heading strong {
  padding: 5px 10px;
  border: 1px solid #fecaca;
  border-radius: 6px;
  color: #dc2626;
  background: #fff7f7;
}

.normal-blank-editor-heading span {
  color: #94a3b8;
  font-size: 12px;
}

.small-action,
.remove-option {
  padding: 5px 8px;
  font-size: 12px;
}

.delete-node-btn {
  border: 1px solid #fecaca;
  border-radius: 5px;
  padding: 5px 8px;
  color: #dc2626;
  background: #fff7f7;
  font-size: 12px;
  cursor: pointer;
}

.dropdown-option-list {
  display: grid;
  gap: 8px;
}

.dropdown-option-row {
  display: grid;
  grid-template-columns: 18px minmax(0, 1fr) auto;
  align-items: center;
  gap: 8px;
}

.dropdown-option-row input[type="text"] {
  min-width: 0;
  padding: 7px 9px;
  border: 1px solid #cbd5e1;
  border-radius: 5px;
}

.normal-blank-answer-row {
  display: grid;
  grid-template-columns: 24px minmax(0, 1fr) auto;
  align-items: start;
  gap: 8px;
  margin-bottom: 8px;
}

.normal-blank-answer-row > span {
  padding-top: 8px;
  color: #22c55e;
  font-weight: bold;
}

.normal-blank-answer-row textarea,
.normal-blank-settings-card textarea {
  width: 100%;
  box-sizing: border-box;
  padding: 8px 10px;
  border: 1px solid #cbd5e1;
  border-radius: 6px;
  color: #334155;
  font: inherit;
  resize: vertical;
}

.add-answer-btn {
  border: none;
  border-radius: 6px;
  padding: 7px 10px;
  color: #dc2626;
  background: #fff1f2;
  font-weight: 600;
  cursor: pointer;
}

.remove-option {
  color: #dc2626;
}

.save-dropdown-btn {
  width: 100%;
  margin-top: 12px;
  padding: 8px 12px;
  border-color: #ef4444;
  background: #ef4444;
  color: #fff;
}

.save-normal-blank-btn {
  width: 100%;
  margin-top: 12px;
  padding: 8px 12px;
  border: 1px solid #ef4444;
  border-radius: 5px;
  background: #ef4444;
  color: #fff;
  cursor: pointer;
}

.save-btn {
  margin-top: auto;
  background: #3b82f6;
  color: white;
  border: none;
  padding: 12px;
  border-radius: 6px;
  font-size: 15px;
  font-weight: bold;
  cursor: pointer;
  transition: background 0.2s;
}

.save-btn:hover {
  background: #2563eb;
}
</style>
