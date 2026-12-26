<template>
  <Teleport :to="teleportTo || 'body'" :disabled="!teleportTo">
    <div v-if="visible" class="WXE-latex-dialog-overlay" @mousedown.self="handleOverlayClick">
      <div class="WXE-latex-dialog" role="dialog" aria-modal="true">
        <header class="WXE-latex-header">
          <div class="brand">
            <div class="brand-mark">Σ</div>
            <div>
              <div class="brand-title">{{ dialogTitle }}</div>
              <div class="brand-subtitle">{{ dialogSubtitle }}</div>
            </div>
          </div>

          <div class="header-actions">
            <button type="button" class="ghost-btn" @click="handleCancel">取消</button>
            <button type="button" class="primary-btn" @click="confirm">确定</button>
          </div>
        </header>

        <main class="WXE-latex-main">
          <section class="editor-panel" :class="{ 'symbols-collapsed': !symbolPanelVisible }">
            <div class="editor-toolbar">
              <div class="editor-toolbar-title">插入</div>
              <div class="template-menu-anchor" @click.stop>
                <button
                  type="button"
                  class="template-trigger"
                  :class="{ active: templateMenuOpen }"
                  @click="toggleTemplateMenu"
                >
                  模板
                </button>
                <div v-if="templateMenuOpen" class="template-popover">
                  <div class="search-box">
                    <span>⌕</span>
                    <input v-model.trim="keyword" type="text" placeholder="搜索模板" />
                  </div>

                  <div class="subject-tabs">
                    <button
                      v-for="item in subjects"
                      :key="item.id"
                      type="button"
                      :class="{ active: subject === item.id }"
                      @click="setSubject(item.id)"
                    >
                      {{ item.label }}
                    </button>
                  </div>

                  <div v-if="subject === 'math'" class="level-grid">
                    <button
                      v-for="item in levels"
                      :key="item.id"
                      type="button"
                      :class="{ active: level === item.id }"
                      @click="level = item.id"
                    >
                      {{ item.label }}
                    </button>
                  </div>

                  <div class="template-list">
                    <section v-for="group in filteredGroups" :key="group.id" class="template-group">
                      <article v-for="item in group.items" :key="`${group.id}-${item.name}`" class="template-item">
                        <div class="template-item-head">
                          <span class="template-title">{{ item.name }}</span>
                        </div>
                        <button
                          type="button"
                          class="template-card"
                          @click="useTemplate(item.latex, item.name)"
                        >
                          <span class="template-formula" v-html="renderTemplateLatex(item.latex)"></span>
                        </button>
                      </article>
                    </section>
                    <div v-if="!filteredGroups.length" class="empty-tip">暂无匹配公式</div>
                  </div>
                </div>
              </div>
              <div class="top-tools">
                <button type="button" class="icon-tool" title="撤销" @click="historyBack">↶</button>
                <button type="button" class="icon-tool" title="重做" @click="historyForward">↷</button>
                <span class="tool-divider"></span>
                <button type="button" class="formula-tool" title="分式" @click="insertLatex('\\frac{\\placeholder{}}{\\placeholder{}}')">a/b</button>
                <button type="button" class="formula-tool" title="根号" @click="insertLatex('\\sqrt{\\placeholder{}}')">√</button>
                <button type="button" class="formula-tool" title="上标" @click="insertLatex('^{\\placeholder{}}')">x²</button>
                <button type="button" class="formula-tool" title="下标" @click="insertLatex('_{\\placeholder{}}')">xₙ</button>
                <button type="button" class="formula-tool" title="求和" @click="insertLatex('\\sum_{\\placeholder{}}^{\\placeholder{}}')">Σ</button>
                <button type="button" class="formula-tool" title="换行" @click="insertFormulaLineBreak">换行</button>
                <button type="button" class="formula-tool" title="矩阵" @click="insertPresetMatrix(2, 2)">矩阵</button>
                <span class="tool-divider"></span>
                <button
                  type="button"
                  class="formula-tool"
                  :class="{ active: keyboardVisible }"
                  title="键盘"
                  @click="toggleKeyboard"
                >
                  键盘
                </button>
              </div>
            </div>

            <div class="preview-head">
              <div class="editor-title">公式编辑</div>
              <div class="preview-actions">
                <div class="display-switch">
                  <button type="button" :class="{ active: displayMode === 'inline' }" @click="displayMode = 'inline'">行内</button>
                  <button type="button" :class="{ active: displayMode === 'block' }" @click="displayMode = 'block'">独立</button>
                </div>
                <div class="mode-switch">
                  <button type="button" :class="{ active: mode === 'latex' }" @click="mode = 'latex'">LaTeX</button>
                  <button type="button" :class="{ active: mode === 'preview' }" @click="mode = 'preview'">预览模式</button>
                </div>
              </div>
            </div>

            <div
              class="formula-workspace"
              :class="{ 'is-code': mode === 'latex' }"
              @pointerdown="handleWorkspacePointerDown"
            >
              <div
                v-show="mode === 'latex'"
                ref="latexCodePane"
                class="latex-code-pane"
                :style="latexCodePaneStyle"
              >
                <textarea
                  ref="latexInput"
                  v-model="latex"
                  class="latex-code-input"
                  spellcheck="false"
                  placeholder="输入 LaTeX，例如：\\frac{a}{b} 或 \\ce{H2O}"
                  @input="recordSnapshot"
                  @keydown="handleFormulaKeydown"
                ></textarea>
                <div class="latex-split-resizer" @pointerdown="startLatexResize"></div>
                <div class="latex-render-pane">
                  <div class="render-caption">实时预览</div>
                  <div ref="previewEl" class="latex-preview"></div>
                </div>
              </div>
              <component
                :is="'math-field'"
                v-show="mode === 'preview'"
                ref="mathFieldEl"
                class="mathlive-field"
                virtual-keyboard-mode="manual"
                smart-mode
                @input="handleMathFieldInput"
                @keydown="handleFormulaKeydown"
              ></component>
            </div>

            <div v-if="symbolPanelVisible" class="symbol-tabs">
              <div class="symbol-tab-scroll">
                <button
                  v-for="tab in activeSubjectSymbolTabs"
                  :key="tab.id"
                  type="button"
                  class="symbol-tab-btn"
                  :class="{ active: symbolTab === tab.id }"
                  @click="symbolTab = tab.id"
                >
                  <span class="tab-icon" :class="symbolTabIconClass(tab.id)" aria-hidden="true"></span>
                  {{ tab.label }}
                </button>
              </div>
              <div class="subject-mode-select" @click.stop>
                <button type="button" class="subject-mode-trigger" @click="subjectMenuOpen = !subjectMenuOpen">
                  <span class="subject-mode-icon" :class="`mode-${activeSubjectMode.icon}`" aria-hidden="true"></span>
                  <span>{{ activeSubjectMode.label }}</span>
                  <span class="mode-caret" :class="{ open: subjectMenuOpen }" aria-hidden="true"></span>
                </button>
                <div v-if="subjectMenuOpen" class="subject-mode-menu">
                  <button
                    v-for="item in subjectModeOptions"
                    :key="item.id"
                    type="button"
                    class="subject-mode-option"
                    :class="{ active: subject === item.id }"
                    @click="setSubjectMode(item.id)"
                  >
                    <span class="subject-mode-icon" :class="`mode-${item.icon}`" aria-hidden="true"></span>
                    <span>{{ item.label }}</span>
                    <span v-if="subject === item.id" class="mode-check" aria-hidden="true">✓</span>
                  </button>
                </div>
              </div>
            </div>

            <div v-if="symbolPanelVisible" class="symbol-palette">
              <div v-for="(group, groupIndex) in activeSymbolGroups" :key="groupIndex" class="symbol-group">
                <button
                  v-for="(symbol, symbolIndex) in group"
                  :key="`${groupIndex}-${symbolIndex}-${symbol.command}-${symbol.display}`"
                  type="button"
                  class="symbol-btn"
                  :class="[symbolButtonClass(symbol, groupIndex), { matrix: symbol.matrixCustomizable }]"
                  @click="handleSymbol(symbol, $event)"
                >
                  <span v-html="renderSymbolDisplay(symbol)"></span>
                </button>
              </div>
            </div>

            <div v-if="keyboardVisible" class="virtual-keyboard-panel">
              <div class="keyboard-inner">
                <div class="keyboard-top">
                  <div class="keyboard-tabs">
                    <button
                      v-for="tab in keyboardTabs"
                      :key="tab.id"
                      type="button"
                      :class="{ active: keyboardTab === tab.id }"
                      @click="keyboardTab = tab.id"
                    >
                      {{ tab.label }}
                    </button>
                  </div>
                  <div class="keyboard-actions">
                    <button type="button" title="剪切" @click="cutFormula">✂</button>
                    <button type="button" title="复制" @click="copyFormula">⧉</button>
                    <button type="button" title="粘贴" @click="pasteFormula">▣</button>
                  </div>
                </div>

                <div class="keyboard-grid" :class="`keyboard-grid-${keyboardTab}`">
                  <button
                    v-for="(key, index) in activeKeyboardKeys"
                    :key="`${keyboardTab}-${index}-${key.label}`"
                    type="button"
                    class="keyboard-key"
                    :class="[
                      key.kind ? `key-${key.kind}` : '',
                      key.tone ? `key-tone-${key.tone}` : '',
                      {
                        wide: key.wide,
                        spacer: key.kind === 'spacer',
                        active: key.kind === 'shift' && keyboardShift,
                        shifted: keyboardShift && Boolean(key.shiftedCommand),
                      },
                    ]"
                    :disabled="key.kind === 'spacer'"
                    @pointerdown="handleKeyboardPointerDown(key, $event)"
                    @pointerup="handleKeyboardPointerUp(key, $event)"
                    @pointerleave="handleKeyboardPointerUp(key, $event)"
                    @click="handleKeyboardKey(key)"
                  >
                    <span class="key-label" v-html="key.label"></span>
                    <span v-if="key.hint" class="key-hint">{{ key.hint }}</span>
                    <span v-if="key.caption" class="key-caption">{{ key.caption }}</span>
                  </button>
                </div>
              </div>
            </div>
          </section>
        </main>

        <div v-if="matrixPanelVisible" class="matrix-popover" :style="matrixPopoverStyle" @click.stop>
          <div class="matrix-title">矩阵</div>
          <div class="matrix-grid">
            <button
              v-for="cell in matrixCells"
              :key="cell.key"
              type="button"
              :class="{ active: cell.row <= matrixRows && cell.col <= matrixCols }"
              @mouseenter="setMatrixSize(cell.row, cell.col)"
              @click="setMatrixSize(cell.row, cell.col)"
            ></button>
          </div>
          <div class="matrix-size-form">
            <label>
              <span>行数:</span>
              <input v-model.number="matrixRows" type="number" min="1" max="6" @change="normalizeMatrixSize" />
            </label>
            <label>
              <span>列数:</span>
              <input v-model.number="matrixCols" type="number" min="1" max="6" @change="normalizeMatrixSize" />
            </label>
          </div>
          <div class="matrix-actions">
            <button type="button" class="matrix-confirm" @click="insertMatrix">确定</button>
            <button type="button" class="matrix-cancel" @click="matrixPanelVisible = false">取消</button>
          </div>
        </div>
      </div>
    </div>
  </Teleport>
</template>

<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from "vue";
import {
  FORMULA_CHEM_SYMBOL_TABS,
  FORMULA_LEVELS,
  FORMULA_MATH_SYMBOL_TABS,
  FORMULA_SUBJECTS,
  FORMULA_TEMPLATE_GROUPS,
} from "../../formula/formulaData";
import { renderLatexElement, renderLatexHtml } from "../../formula/katex";
import { ensureMathLive, type MathfieldElementLike } from "../../formula/mathLive";
import type { FormulaDisplayMode, FormulaSubject, FormulaSymbolItem, LatexFormulaAttrs } from "../../formula/types";

const props = withDefaults(
  defineProps<{
    visible?: boolean;
    modelValue?: string | Partial<LatexFormulaAttrs>;
    initialValue?: Partial<LatexFormulaAttrs> | string;
    latex?: string;
    displayMode?: FormulaDisplayMode;
    subject?: FormulaSubject;
    dialogTitle?: string;
    dialogSubtitle?: string;
    teleportTo?: string | false | null;
    closeOnClickOverlay?: boolean;
    allowEmpty?: boolean;
  }>(),
  {
    visible: true,
    initialValue: () => ({}),
    modelValue: undefined,
    latex: undefined,
    displayMode: undefined,
    subject: undefined,
    dialogTitle: "LaTeX",
    dialogSubtitle: "多学科公式编辑 | 威学一百",
    teleportTo: "body",
    closeOnClickOverlay: false,
    allowEmpty: false,
  },
);

const emit = defineEmits<{
  (event: "confirm", value: LatexFormulaAttrs): void;
  (event: "save", value: LatexFormulaAttrs): void;
  (event: "cancel"): void;
  (event: "update:visible", visible: boolean): void;
  (event: "update:modelValue", value: string | LatexFormulaAttrs): void;
  (event: "update:latex", latex: string): void;
}>();

const subjects = FORMULA_SUBJECTS;
const levels = FORMULA_LEVELS;

const latexInput = ref<HTMLTextAreaElement | null>(null);
const latexCodePane = ref<HTMLElement | null>(null);
const mathFieldEl = ref<MathfieldElementLike | null>(null);
const previewEl = ref<HTMLElement | null>(null);
const toLatexString = (value: unknown) => (typeof value === "string" ? value : value == null ? "" : String(value));

const resolveInputAttrs = () => {
  let resolvedLatex = "";
  let resolvedDisplayMode: FormulaDisplayMode = props.displayMode || "inline";
  let resolvedSubject: FormulaSubject = (props.subject as FormulaSubject) || "math";
  let resolvedTitle = "";
  let resolvedSource: LatexFormulaAttrs["source"] = "manual";
  let resolvedStyles: Record<string, any> = {};
  let resolvedKey: string | undefined = undefined;

  if (typeof props.modelValue === "string") {
    resolvedLatex = props.modelValue;
  } else if (props.modelValue && typeof props.modelValue === "object") {
    const mv = props.modelValue as Partial<LatexFormulaAttrs>;
    if (mv.latex != null) resolvedLatex = toLatexString(mv.latex);
    if (mv.displayMode) resolvedDisplayMode = mv.displayMode;
    if (mv.subject) resolvedSubject = mv.subject;
    if (mv.title) resolvedTitle = mv.title;
    if (mv.source) resolvedSource = mv.source;
    if (mv.styles) resolvedStyles = { ...mv.styles };
    if (mv._key) resolvedKey = mv._key;
  } else if (typeof props.initialValue === "string") {
    resolvedLatex = props.initialValue;
  } else if (props.initialValue && typeof props.initialValue === "object") {
    const iv = props.initialValue as Partial<LatexFormulaAttrs>;
    if (iv.latex != null) resolvedLatex = toLatexString(iv.latex);
    if (iv.displayMode) resolvedDisplayMode = iv.displayMode;
    if (iv.subject) resolvedSubject = iv.subject;
    if (iv.title) resolvedTitle = iv.title;
    if (iv.source) resolvedSource = iv.source;
    if (iv.styles) resolvedStyles = { ...iv.styles };
    if (iv._key) resolvedKey = iv._key;
  }

  if (props.latex !== undefined) {
    resolvedLatex = toLatexString(props.latex);
  }
  if (props.displayMode) {
    resolvedDisplayMode = props.displayMode;
  }
  if (props.subject) {
    resolvedSubject = props.subject;
  }

  return {
    latex: resolvedLatex,
    displayMode: resolvedDisplayMode,
    subject: resolvedSubject,
    title: resolvedTitle,
    source: resolvedSource,
    styles: resolvedStyles,
    _key: resolvedKey,
  };
};

const initialAttrs = resolveInputAttrs();
const latex = ref(initialAttrs.latex);
const title = ref(initialAttrs.title);
const subject = ref<FormulaSubject>(initialAttrs.subject);
const level = ref<"primary" | "middle" | "high" | "uni">("primary");
const displayMode = ref<FormulaDisplayMode>(initialAttrs.displayMode);
const currentKey = ref<string | undefined>(initialAttrs._key);
const currentSource = ref<LatexFormulaAttrs["source"]>(initialAttrs.source);
const currentStyles = ref<Record<string, any>>(initialAttrs.styles);
const mode = ref<"latex" | "preview">("preview");
const keyword = ref("");
const symbolTab = ref(FORMULA_MATH_SYMBOL_TABS[0]?.id || "common");
const snapshots = ref<string[]>([latex.value]);
const snapshotIndex = ref(0);
const matrixPanelVisible = ref(false);
const matrixPopoverStyle = ref<Record<string, string>>({});
const matrixRows = ref(3);
const matrixCols = ref(3);
const matrixType = ref("none");
const syncingFromMathField = ref(false);
const keyboardVisible = ref(false);
const symbolPanelVisible = ref(true);
const templateMenuOpen = ref(false);
const subjectMenuOpen = ref(false);
const formulaMenuOpen = ref(false);
const activeFormulaSubmenu = ref<string | null>(null);
const activeFormulaSubmenuIndex = ref(0);
const latexSourceWidth = ref(50);
const keyboardTab = ref<"numbers" | "symbols" | "letters" | "greek">("numbers");
const keyboardShiftLocked = ref(false);
const shiftPointerHandled = ref(false);
const hardwareShiftPressed = ref(false);
const keyboardShift = computed(() => keyboardShiftLocked.value || hardwareShiftPressed.value);

type KeyboardKey = {
  label: string;
  command?: string;
  shiftedCommand?: string;
  hint?: string;
  caption?: string;
  wide?: boolean;
  tone?: "danger";
  kind?: "shift" | "backspace" | "enter" | "nav" | "spacer";
};

type FormulaMenuItem = {
  id: string;
  label: string;
  command?: string;
  insert?: string;
  action?: string;
  shortcut?: string;
  children?: FormulaMenuItem[];
};

const subjectMap: Record<FormulaSubject, "math" | "phy" | "chem"> = {
  math: "math",
  physics: "phy",
  chem: "chem",
};

const subjectModeOptions = [
  { id: "math", label: "数学模式", icon: "math" },
  { id: "physics", label: "物理模式", icon: "physics" },
  { id: "chem", label: "化学模式", icon: "chem" },
] as const;

const activeSubjectMode = computed(() => subjectModeOptions.find((item) => item.id === subject.value) || subjectModeOptions[0]);

const latexCodePaneStyle = computed(() => ({
  "--latex-source-width": `${latexSourceWidth.value}%`,
}));

const ALIGNED_START = "\\begin{aligned}";
const ALIGNED_END = "\\end{aligned}";
const MULTILINE_ENV_PATTERN = /\\begin\{(?:align\*?|aligned|alignat\*?|array|bmatrix|Bmatrix|cases|equation\*?|gather\*?|gathered|matrix|multline\*?|pmatrix|split|vmatrix)\}/;

const getAlignedBody = (source: string) => {
  const trimmed = source.trim();
  if (!trimmed.startsWith(ALIGNED_START) || !trimmed.endsWith(ALIGNED_END)) return null;
  return trimmed.slice(ALIGNED_START.length, -ALIGNED_END.length).trim();
};

const wrapAligned = (body: string) => `${ALIGNED_START}\n${body.trim()}\n${ALIGNED_END}`;

const hasLineBreakCommand = (source: string) => /\\\\/.test(source);

const hasRawLineBreak = (source: string) => /\r?\n/.test(source);

const isMultilineLatex = (source: string) => {
  const trimmed = source.trim();
  return getAlignedBody(trimmed) != null || hasRawLineBreak(trimmed) || hasLineBreakCommand(trimmed);
};

const normalizeFormulaLatex = (source: string) => {
  const trimmed = source.trim();
  if (!trimmed) return "";

  const alignedBody = getAlignedBody(trimmed);
  if (alignedBody != null) {
    return wrapAligned(alignedBody);
  }

  if (MULTILINE_ENV_PATTERN.test(trimmed)) {
    return trimmed;
  }

  const rawLines = trimmed.split(/\r?\n/).map((line) => line.trim()).filter(Boolean);
  if (rawLines.length > 1) {
    return wrapAligned(rawLines.join(" \\\\\n"));
  }

  if (hasLineBreakCommand(trimmed)) {
    return wrapAligned(trimmed);
  }

  return trimmed;
};

const formulaMenuItems: FormulaMenuItem[] = [
  { id: "add-row-before", label: "Add Row Before", command: "addRowBefore", shortcut: "⇧⌥↩" },
  { id: "add-row-after", label: "Add Row After", command: "addRowAfter", shortcut: "⌥↩" },
  { id: "add-column-before", label: "Add Column Before", command: "addColumnBefore", shortcut: "⇧⌥→" },
  { id: "add-column-after", label: "Add Column After", command: "addColumnAfter", shortcut: "⌥→" },
  { id: "remove-row", label: "Delete Row", command: "removeRow" },
  { id: "remove-column", label: "Delete Column", command: "removeColumn" },
  {
    id: "borders",
    label: "Borders",
    children: [
      { id: "border-paren", label: "Parentheses", insert: `\\left(\\placeholder{}\\right)` },
      { id: "border-bracket", label: "Brackets", insert: `\\left[\\placeholder{}\\right]` },
      { id: "border-brace", label: "Braces", insert: `\\left\\{\\placeholder{}\\right\\}` },
      { id: "border-absolute", label: "Vertical Bars", insert: `\\left|\\placeholder{}\\right|` },
      { id: "border-double", label: "Double Bars", insert: `\\left\\|\\placeholder{}\\right\\|` },
    ],
  },
  {
    id: "insert-matrix",
    label: "Insert Matrix",
    children: [
      { id: "matrix-custom", label: "Matrix...", action: "open-matrix" },
      { id: "matrix-2x2", label: "2 x 2 Matrix", action: "insert-matrix-2x2" },
      { id: "matrix-3x3", label: "3 x 3 Matrix", action: "insert-matrix-3x3" },
      { id: "matrix-bracket", label: "Bracket Matrix...", action: "open-bracket-matrix" },
      { id: "matrix-paren", label: "Parentheses Matrix...", action: "open-paren-matrix" },
    ],
  },
  {
    id: "insert",
    label: "Insert",
    children: [
      { id: "insert-fraction", label: "Fraction", insert: `\\frac{\\placeholder{}}{\\placeholder{}}` },
      { id: "insert-sqrt", label: "Square Root", insert: `\\sqrt{\\placeholder{}}` },
      { id: "insert-power", label: "Superscript", insert: `^{\\placeholder{}}` },
      { id: "insert-subscript", label: "Subscript", insert: `_{\\placeholder{}}` },
      { id: "insert-sum", label: "Summation", insert: `\\sum_{\\placeholder{}}^{\\placeholder{}}` },
      { id: "insert-integral", label: "Integral", insert: `\\int_{\\placeholder{}}^{\\placeholder{}}\\placeholder{}\\,dx` },
      { id: "insert-limit", label: "Limit", insert: `\\lim_{\\placeholder{}\\to\\placeholder{}}` },
      { id: "insert-cases", label: "Cases", insert: `\\begin{cases}\\placeholder{}&\\placeholder{}\\\\\\placeholder{}&\\placeholder{}\\end{cases}` },
    ],
  },
  {
    id: "mode",
    label: "Mode",
    children: [
      { id: "mode-latex", label: "LaTeX", action: "mode-latex" },
      { id: "mode-preview", label: "Preview Mode", action: "mode-preview" },
      { id: "mode-inline", label: "Inline", action: "display-inline" },
      { id: "mode-block", label: "Display", action: "display-block" },
    ],
  },
  {
    id: "font-style",
    label: "Font Style",
    children: [
      { id: "font-bold", label: "Bold", insert: `\\mathbf{\\placeholder{}}` },
      { id: "font-italic", label: "Italic", insert: `\\mathit{\\placeholder{}}` },
      { id: "font-roman", label: "Roman", insert: `\\mathrm{\\placeholder{}}` },
      { id: "font-sans", label: "Sans Serif", insert: `\\mathsf{\\placeholder{}}` },
      { id: "font-mono", label: "Monospace", insert: `\\mathtt{\\placeholder{}}` },
    ],
  },
  {
    id: "color",
    label: "Color",
    children: [
      { id: "color-black", label: "Black", insert: `\\textcolor{black}{\\placeholder{}}` },
      { id: "color-red", label: "Red", insert: `\\textcolor{red}{\\placeholder{}}` },
      { id: "color-blue", label: "Blue", insert: `\\textcolor{blue}{\\placeholder{}}` },
      { id: "color-green", label: "Green", insert: `\\textcolor{green}{\\placeholder{}}` },
      { id: "color-orange", label: "Orange", insert: `\\textcolor{orange}{\\placeholder{}}` },
      { id: "color-purple", label: "Purple", insert: `\\textcolor{purple}{\\placeholder{}}` },
    ],
  },
  {
    id: "background",
    label: "Background",
    children: [
      { id: "bg-yellow", label: "Yellow", insert: `\\colorbox{yellow}{\\placeholder{}}` },
      { id: "bg-blue", label: "Blue", insert: `\\colorbox{#dbeafe}{\\placeholder{}}` },
      { id: "bg-green", label: "Green", insert: `\\colorbox{#dcfce7}{\\placeholder{}}` },
      { id: "bg-red", label: "Red", insert: `\\colorbox{#fee2e2}{\\placeholder{}}` },
    ],
  },
  { id: "cut", label: "Cut", action: "cut", shortcut: "⌘X" },
  {
    id: "copy",
    label: "Copy",
    children: [
      { id: "copy-latex", label: "Copy LaTeX", action: "copy-latex" },
      { id: "copy-selection", label: "Copy Selection", action: "copy", shortcut: "⌘C" },
    ],
  },
  { id: "paste", label: "Paste", action: "paste", shortcut: "⌘V" },
  { id: "select-all", label: "Select All", command: "selectAll", shortcut: "⌘A" },
];

const activeFormulaMenuChildren = computed(() => {
  return formulaMenuItems.find((item) => item.id === activeFormulaSubmenu.value)?.children || [];
});

const formulaSubmenuStyle = computed(() => ({
  top: `${8 + activeFormulaSubmenuIndex.value * 36}px`,
}));

const filteredGroups = computed(() => {
  const search = keyword.value.toLowerCase();
  return FORMULA_TEMPLATE_GROUPS
    .filter((group) => group.subject === subjectMap[subject.value])
    .filter((group) => (subject.value === "math" ? group.level === level.value : true))
    .map((group) => ({
      ...group,
      items: search
        ? group.items.filter((item) => `${item.name} ${item.latex}`.toLowerCase().includes(search))
        : group.items,
    }))
    .filter((group) => group.items.length > 0);
});

const activeSymbolGroups = computed(() => {
  return activeSubjectSymbolTabs.value.find((tab) => tab.id === symbolTab.value)?.groups || [];
});

const activeSubjectSymbolTabs = computed(() => {
  return subject.value === "chem" ? FORMULA_CHEM_SYMBOL_TABS : FORMULA_MATH_SYMBOL_TABS;
});

const renderTemplateLatex = (source: string) => {
  return renderLatexHtml(source, "inline");
};

const renderSymbolDisplay = (symbol: FormulaSymbolItem) => {
  const display = String(symbol.display || "");
  if (!display.includes("latex-symbol-label")) return display;
  const source = display.replace(/<[^>]*>/g, "").replace(/□/g, "\\Box");
  return renderLatexHtml(source, "inline");
};

const symbolButtonClass = (symbol: FormulaSymbolItem, groupIndex: number) => {
  const typeClass = symbol.type ? `symbol-${symbol.type}` : "symbol-default";
  return [typeClass, `symbol-tone-${groupIndex % 4}`];
};

const symbolTabIconClass = (tabId: string) => {
  if (["common", "operators", "chem-substance", "chem-ion"].includes(tabId)) return "tab-icon-grid";
  if (["relations", "chem-common"].includes(tabId)) return "tab-icon-link";
  if (["arrows", "chem-elements"].includes(tabId)) return "tab-icon-arrow";
  if (["greek", "chem-greek"].includes(tabId)) return "tab-icon-alpha";
  if (tabId === "matrix") return "tab-icon-matrix";
  if (tabId === "scripts") return "tab-icon-script";
  if (tabId === "large") return "tab-icon-sigma";
  if (tabId === "functions") return "tab-icon-function";
  if (tabId === "trig") return "tab-icon-psi";
  return "tab-icon-grid";
};

const keyboardTabs = [
  { id: "numbers", label: "123" },
  { id: "symbols", label: "∞≠∈" },
  { id: "letters", label: "abc" },
  { id: "greek", label: "αβγ" },
] as const;

const numberKeys: KeyboardKey[] = [
  { label: "x", command: "x", shiftedCommand: "y", hint: "y" },
  { label: "n", command: "n", shiftedCommand: "a", hint: "a" },
  { label: "", kind: "spacer" },
  { label: "7", command: "7" },
  { label: "8", command: "8" },
  { label: "9", command: "9" },
  { label: "÷", command: "\\div" },
  { label: "", kind: "spacer" },
  { label: "e", command: "e", shiftedCommand: "\\ln(\\placeholder{})", hint: "ln" },
  { label: "i", command: "i" },
  { label: "π", command: "\\pi", shiftedCommand: "\\sin(\\placeholder{})", hint: "sin" },
  { label: "&lt;", command: "<" },
  { label: "&gt;", command: ">" },
  { label: "", kind: "spacer" },
  { label: "4", command: "4" },
  { label: "5", command: "5" },
  { label: "6", command: "6" },
  { label: "×", command: "\\times" },
  { label: "", kind: "spacer" },
  { label: "□<sup>2</sup>", command: "^{2}", shiftedCommand: "^{\\placeholder{}}" },
  { label: "□<sup>□</sup>", command: "^{\\placeholder{}}" },
  { label: "√□", command: "\\sqrt{\\placeholder{}}" },
  { label: "(", command: "(" },
  { label: ")", command: ")" },
  { label: "", kind: "spacer" },
  { label: "1", command: "1" },
  { label: "2", command: "2" },
  { label: "3", command: "3" },
  { label: "−", command: "-" },
  { label: "", kind: "spacer" },
  { label: "∫□dx", command: "\\int_{0}^{\\infty}\\placeholder{}\\,dx" },
  { label: "∀", command: "\\forall" },
  { label: "⌫", kind: "backspace" },
  { label: "⇧", kind: "shift", wide: true },
  { label: "", kind: "spacer" },
  { label: "0", command: "0" },
  { label: ".", command: "." },
  { label: "=", command: "=" },
  { label: "+", command: "+" },
  { label: "", kind: "spacer" },
  { label: "‹", kind: "nav" },
  { label: "›", kind: "nav" },
  { label: "↵", kind: "enter" },
];

const numberShiftKeys: KeyboardKey[] = [
  { label: "y", command: "y" },
  { label: "a", command: "a" },
  { label: "", kind: "spacer" },
  { label: "<span class=\"blue-placeholder\"></span><sup>7</sup>", command: "^{7}" },
  { label: "<span class=\"blue-placeholder\"></span><sup>8</sup>", command: "^{8}" },
  { label: "<span class=\"blue-placeholder\"></span><sup>9</sup>", command: "^{9}" },
  { label: "<span class=\"stack-label\"><span>1</span><span></span></span>", command: "\\frac{1}{\\placeholder{}}" },
  { label: "", kind: "spacer" },
  { label: "ln", command: "\\ln(\\placeholder{})" },
  { label: "i", command: "i" },
  { label: "sin", command: "\\sin(\\placeholder{})" },
  { label: "≤", command: "\\leq" },
  { label: "≥", command: "\\geq" },
  { label: "", kind: "spacer" },
  { label: "<span class=\"blue-placeholder\"></span><sup>4</sup>", command: "^{4}" },
  { label: "<span class=\"blue-placeholder\"></span><sup>5</sup>", command: "^{5}" },
  { label: "<span class=\"blue-placeholder\"></span><sup>6</sup>", command: "^{6}" },
  { label: "×", command: "\\times" },
  { label: "", kind: "spacer" },
  { label: "<span class=\"blue-placeholder\"></span>′", command: "^{\\prime}" },
  { label: "<span class=\"blue-placeholder\"></span><span class=\"empty-box\"></span>", command: "^{\\placeholder{}}" },
  { label: "<sup>□</sup>√□", command: "\\sqrt[\\placeholder{}]{\\placeholder{}}" },
  { label: "[", command: "[" },
  { label: "]", command: "]" },
  { label: "", kind: "spacer" },
  { label: "<span class=\"blue-placeholder\"></span><sup>−1</sup>", command: "^{-1}" },
  { label: "<span class=\"blue-placeholder\"></span><sup>2</sup>", command: "^{2}" },
  { label: "<span class=\"blue-placeholder\"></span><sup>3</sup>", command: "^{3}" },
  { label: "±", command: "\\pm" },
  { label: "", kind: "spacer" },
  { label: "∫", command: "\\int" },
  { label: "∃", command: "\\exists" },
  { label: "⌫", kind: "backspace", tone: "danger" },
  { label: "⇧", kind: "shift", wide: true },
  { label: "", kind: "spacer" },
  { label: "∞", command: "\\infty" },
  { label: ",", command: "," },
  { label: "≠", command: "\\ne" },
  { label: "∑", command: "\\sum" },
  { label: "", kind: "spacer" },
  { label: "≪", kind: "nav" },
  { label: "≫", kind: "nav" },
  { label: "⊕", command: "\\oplus" },
];

const symbolKeys: KeyboardKey[] = [
  { label: "sin", command: "\\sin(\\placeholder{})", shiftedCommand: "\\sin^{-1}(\\placeholder{})", hint: "sin⁻¹" },
  { label: "ln", command: "\\ln(\\placeholder{})" },
  { label: "abs", command: "\\left|\\placeholder{}\\right|" },
  { label: "→", command: "\\rightarrow", shiftedCommand: "\\Rightarrow", hint: "⇒" },
  { label: "∃", command: "\\exists" },
  { label: "∈", command: "\\in", shiftedCommand: "\\notin", hint: "∉" },
  { label: "∪", command: "\\cup" },
  { label: "□→□", command: "\\overset{\\placeholder{}}{\\rightarrow}", hint: "←" },
  { label: "lim□", command: "\\lim_{\\placeholder{} \\to \\placeholder{}}" },
  { label: "e", command: "e" },
  { label: "cos", command: "\\cos(\\placeholder{})", shiftedCommand: "\\cos^{-1}(\\placeholder{})", hint: "cos⁻¹" },
  { label: "log", command: "\\log(\\placeholder{})", shiftedCommand: "\\log_{10}(\\placeholder{})", hint: "log₁₀" },
  { label: "|□|", command: "\\left|\\placeholder{}\\right|" },
  { label: "←", command: "\\leftarrow", shiftedCommand: "\\Leftarrow", hint: "⇐" },
  { label: "∀", command: "\\forall" },
  { label: "∋", command: "\\ni", shiftedCommand: "\\not\\ni", hint: "∌" },
  { label: "∩", command: "\\cap" },
  { label: "□", command: "\\Box" },
  { label: "∫", command: "\\int" },
  { label: "π", command: "\\pi" },
  { label: "tan", command: "\\tan(\\placeholder{})", shiftedCommand: "\\tan^{-1}(\\placeholder{})", hint: "tan⁻¹" },
  { label: "exp", command: "\\exp(\\placeholder{})" },
  { label: "‖□‖", command: "\\left\\|\\placeholder{}\\right\\|" },
  { label: "↔", command: "\\leftrightarrow", shiftedCommand: "\\Leftrightarrow", hint: "↔" },
  { label: "|", command: "|" },
  { label: "□<sup>c</sup>", command: "^{c}", hint: "c" },
  { label: "⊂", command: "\\subset" },
  { label: "□′", command: "^{\\prime}", hint: "″" },
  { label: "d", command: "d", hint: "∂" },
  { label: "∞", command: "\\infty" },
  { label: "⇧", kind: "shift", wide: true },
  { label: ",", command: "," },
  { label: ":", command: ":" },
  { label: "·", command: "\\cdot", caption: "centered dot" },
  { label: "", kind: "spacer" },
  { label: "‹", kind: "nav" },
  { label: "›", kind: "nav" },
  { label: "⌫", kind: "backspace" },
  { label: "↵", kind: "enter" },
];

const symbolShiftKeys: KeyboardKey[] = [
  { label: "sin<sup>−1</sup>", command: "\\sin^{-1}(\\placeholder{})" },
  { label: "ln", command: "\\ln(\\placeholder{})" },
  { label: "abs", command: "\\operatorname{abs}(\\placeholder{})" },
  { label: "⇒", command: "\\Rightarrow" },
  { label: "∄", command: "\\nexists" },
  { label: "∈/", command: "\\notin" },
  { label: "∪", command: "\\cup" },
  { label: "←<span class=\"blue-placeholder\"></span>", command: "\\xleftarrow{\\placeholder{}}" },
  { label: "<span class=\"small-limit\">lim<br><small>x→∞</small></span>", command: "\\lim_{x\\to\\infty}" },
  { label: "e", command: "e" },
  { label: "cos<sup>−1</sup>", command: "\\cos^{-1}(\\placeholder{})" },
  { label: "log<sub>10</sub>", command: "\\log_{10}(\\placeholder{})" },
  { label: "|□|", command: "\\left|\\placeholder{}\\right|" },
  { label: "⇐", command: "\\Leftarrow" },
  { label: "¬", command: "\\neg" },
  { label: "∌", command: "\\not\\ni" },
  { label: "∩", command: "\\cap" },
  { label: "<span class=\"blue-placeholder\"></span>", command: "\\Box" },
  { label: "∬", command: "\\iint" },
  { label: "τ", command: "\\tau" },
  { label: "tan<sup>−1</sup>", command: "\\tan^{-1}(\\placeholder{})" },
  { label: "exp", command: "\\exp(\\placeholder{})" },
  { label: "‖□‖", command: "\\left\\|\\placeholder{}\\right\\|" },
  { label: "↔", command: "\\leftrightarrow" },
  { label: "!", command: "!" },
  { label: "<span class=\"blue-placeholder\"></span><sup>c</sup><small>complement</small>", command: "^{c}" },
  { label: "⊆", command: "\\subseteq" },
  { label: "<span class=\"blue-placeholder\"></span>″", command: "^{\\prime\\prime}" },
  { label: "∂", command: "\\partial" },
  { label: "∞", command: "\\infty" },
  { label: "⇧", kind: "shift", wide: true },
  { label: ";", command: ";" },
  { label: "∴", command: "\\therefore" },
  { label: "*", command: "\\ast", caption: "centered dot" },
  { label: "", kind: "spacer" },
  { label: "≪", kind: "nav" },
  { label: "≫", kind: "nav" },
  { label: "⌫", kind: "backspace", tone: "danger" },
  { label: "⊕", command: "\\oplus" },
];

const letterRows = [
  "1234567890",
  "qwertyuiop",
  "asdfghjkl",
  "zxcvbnm",
];

const letterKeys = computed<KeyboardKey[]>(() => {
  const keys: KeyboardKey[] = [];
  letterRows.forEach((row, rowIndex) => {
    if (rowIndex === 2) keys.push({ label: "", kind: "spacer" });
    if (rowIndex === 3) keys.push({ label: "⇧", kind: "shift", wide: true });
    row.split("").forEach((char) => {
      keys.push({ label: char, command: char });
    });
    if (rowIndex <= 2) keys.push({ label: "", kind: "spacer" });
    if (rowIndex === 3) keys.push({ label: "⌫", kind: "backspace", wide: true });
  });
  keys.push(
    { label: "−", command: "-" },
    { label: "+", command: "+" },
    { label: "=", command: "=" },
    { label: " ", command: " ", wide: true },
    { label: ",", command: "," },
    { label: ".", command: "." },
    { label: "‹", kind: "nav" },
    { label: "›", kind: "nav" },
    { label: "↵", kind: "enter", wide: true },
  );
  return keys;
});

const letterShiftKeys = computed<KeyboardKey[]>(() => {
  const keys: KeyboardKey[] = [];
  ["1234567890", "QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM"].forEach((row, rowIndex) => {
    if (rowIndex === 2) keys.push({ label: "", kind: "spacer" });
    if (rowIndex === 3) keys.push({ label: "⇧", kind: "shift", wide: true });
    row.split("").forEach((char, index) => {
      let label = char;
      let command = char;
      if (rowIndex === 0 && char === "5") label = "<span class=\"blue-placeholder\"></span><span class=\"empty-box block\"></span>";
      if (rowIndex === 0 && char === "6") label = "<span class=\"blue-placeholder\"></span><sup>□</sup>";
      if (rowIndex === 0 && char === "8") {
        label = "×";
        command = "\\times";
      }
      if (rowIndex === 0 && char === "9") label = "(";
      if (rowIndex === 0 && char === "0") label = ")";
      keys.push({ label, command });
    });
    if (rowIndex <= 2) keys.push({ label: "", kind: "spacer" });
    if (rowIndex === 3) keys.push({ label: "⌫", kind: "backspace", wide: true, tone: "danger" });
  });
  keys.push(
    { label: "±", command: "\\pm" },
    { label: "∑", command: "\\sum" },
    { label: "≠", command: "\\ne" },
    { label: " ", command: " ", wide: true },
    { label: ";", command: ";" },
    { label: ",", command: "," },
    { label: "≪", kind: "nav" },
    { label: "≫", kind: "nav" },
    { label: "⊕", command: "\\oplus", wide: true },
  );
  return keys;
});

const greekKeys: KeyboardKey[] = [
  { label: "φ", command: "\\varphi", caption: "phi var." },
  { label: "ς", command: "\\varsigma", caption: "sigma var." },
  { label: "ε", command: "\\epsilon", caption: "epsilon" },
  { label: "ρ", command: "\\rho", caption: "rho" },
  { label: "τ", command: "\\tau", caption: "tau" },
  { label: "υ", command: "\\upsilon", caption: "upsilon" },
  { label: "θ", command: "\\theta", caption: "theta" },
  { label: "ι", command: "\\iota", caption: "iota" },
  { label: "ο", command: "o", caption: "omicron" },
  { label: "π", command: "\\pi", caption: "pi" },
  { label: "", kind: "spacer" },
  { label: "", kind: "spacer" },
  { label: "α", command: "\\alpha", caption: "alpha" },
  { label: "σ", command: "\\sigma", caption: "sigma" },
  { label: "δ", command: "\\delta", caption: "delta" },
  { label: "ϕ", command: "\\phi", caption: "phi" },
  { label: "γ", command: "\\gamma", caption: "gamma" },
  { label: "η", command: "\\eta", caption: "eta" },
  { label: "ξ", command: "\\xi", caption: "xi" },
  { label: "κ", command: "\\kappa", caption: "kappa" },
  { label: "λ", command: "\\lambda", caption: "lambda" },
  { label: "", kind: "spacer" },
  { label: "⇧", kind: "shift", wide: true },
  { label: "ζ", command: "\\zeta", caption: "zeta" },
  { label: "χ", command: "\\chi", caption: "chi" },
  { label: "ψ", command: "\\psi", caption: "psi" },
  { label: "ω", command: "\\omega", caption: "omega" },
  { label: "β", command: "\\beta", caption: "beta" },
  { label: "ν", command: "\\nu", caption: "nu" },
  { label: "μ", command: "\\mu", caption: "mu" },
  { label: "⌫", kind: "backspace", wide: true },
  { label: "", kind: "spacer" },
  { label: "", kind: "spacer" },
  { label: "ɛ", command: "\\varepsilon", caption: "epsilon var." },
  { label: "ϑ", command: "\\vartheta", caption: "theta var." },
  { label: "ϰ", command: "\\varkappa", caption: "kappa var." },
  { label: "ϖ", command: "\\varpi", caption: "pi var." },
  { label: "ϱ", command: "\\varrho", caption: "rho var." },
  { label: "‹", kind: "nav" },
  { label: "›", kind: "nav" },
  { label: "↵", kind: "enter" },
];

const greekShiftKeys: KeyboardKey[] = [
  { label: "Φ", command: "\\Phi" },
  { label: "Σ", command: "\\Sigma" },
  { label: "Ε", command: "E" },
  { label: "Ρ", command: "P" },
  { label: "Τ", command: "T" },
  { label: "Υ", command: "\\Upsilon" },
  { label: "Θ", command: "\\Theta" },
  { label: "Ι", command: "I" },
  { label: "Ο", command: "O" },
  { label: "Π", command: "\\Pi" },
  { label: "", kind: "spacer" },
  { label: "", kind: "spacer" },
  { label: "Α", command: "A" },
  { label: "Σ", command: "\\Sigma" },
  { label: "Δ", command: "\\Delta" },
  { label: "Φ", command: "\\Phi" },
  { label: "Γ", command: "\\Gamma" },
  { label: "Η", command: "H" },
  { label: "Ξ", command: "\\Xi" },
  { label: "Κ", command: "K" },
  { label: "Λ", command: "\\Lambda" },
  { label: "", kind: "spacer" },
  { label: "⇧", kind: "shift", wide: true },
  { label: "Ζ", command: "Z" },
  { label: "Χ", command: "X" },
  { label: "Ψ", command: "\\Psi" },
  { label: "Ω", command: "\\Omega" },
  { label: "Β", command: "B" },
  { label: "Ν", command: "N" },
  { label: "Μ", command: "M" },
  { label: "⌫", kind: "backspace", wide: true, tone: "danger" },
  { label: "", kind: "spacer" },
  { label: "", kind: "spacer" },
  { label: "ε", command: "\\varepsilon", caption: "epsilon var." },
  { label: "ϑ", command: "\\vartheta", caption: "theta var." },
  { label: "ϰ", command: "\\varkappa", caption: "kappa var." },
  { label: "ϖ", command: "\\varpi", caption: "pi var." },
  { label: "ϱ", command: "\\varrho", caption: "rho var." },
  { label: "≪", kind: "nav" },
  { label: "≫", kind: "nav" },
  { label: "⊕", command: "\\oplus" },
];

const activeKeyboardKeys = computed(() => {
  if (keyboardTab.value === "symbols") return keyboardShift.value ? symbolShiftKeys : symbolKeys;
  if (keyboardTab.value === "letters") return keyboardShift.value ? letterShiftKeys.value : letterKeys.value;
  if (keyboardTab.value === "greek") return keyboardShift.value ? greekShiftKeys : greekKeys;
  return keyboardShift.value ? numberShiftKeys : numberKeys;
});

const matrixCells = computed(() => {
  const cells: Array<{ key: string; row: number; col: number }> = [];
  for (let row = 1; row <= 6; row += 1) {
    for (let col = 1; col <= 6; col += 1) {
      cells.push({ key: `${row}-${col}`, row, col });
    }
  }
  return cells;
});

const renderPreview = async () => {
  await nextTick();
  const normalizedLatex = normalizeFormulaLatex(latex.value);
  renderLatexElement(previewEl.value, normalizedLatex, displayMode.value);
};

const setSubject = (nextSubject: string) => {
  subject.value = nextSubject as FormulaSubject;
  if (nextSubject !== "math") level.value = "high";
};

const syncMathFieldValue = () => {
  if (syncingFromMathField.value) return;
  const field = mathFieldEl.value;
  if (!field || field.value === latex.value) return;
  field.value = latex.value;
};

const prepareMathField = async () => {
  await ensureMathLive();
  await nextTick();
  const field = mathFieldEl.value;
  if (!field) return null;
  (field as any).virtualKeyboardMode = "manual";
  (field as any).smartMode = true;
  const normalizedLatex = normalizeFormulaLatex(latex.value);
  if (normalizedLatex !== latex.value) {
    latex.value = normalizedLatex;
    recordSnapshot();
  }
  syncMathFieldValue();
  return field;
};

const focusLatexInput = async () => {
  mode.value = "latex";
  await nextTick();
  latexInput.value?.focus();
};

const focusMathField = async () => {
  mode.value = "preview";
  const field = await prepareMathField();
  field?.focus();
  return field;
};

const focusActiveEditor = async () => {
  if (mode.value === "preview") {
    await focusMathField();
    return;
  }

  await focusLatexInput();
};

const handleWorkspacePointerDown = (event: PointerEvent) => {
  const target = event.target as Element | null;
  if (!target) return;

  if (target.closest("button, input, textarea, select, .latex-split-resizer")) {
    return;
  }

  if (target.closest(".mathlive-field")) {
    void focusMathField();
    return;
  }

  event.preventDefault();
  void focusActiveEditor();
};

const recordSnapshot = () => {
  const current = snapshots.value[snapshotIndex.value];
  if (current === latex.value) return;
  snapshots.value = snapshots.value.slice(0, snapshotIndex.value + 1);
  snapshots.value.push(latex.value);
  snapshotIndex.value = snapshots.value.length - 1;
};

const handleMathFieldInput = (event: Event) => {
  const field = event.target as MathfieldElementLike;
  syncingFromMathField.value = true;
  latex.value = toLatexString(field.value);
  recordSnapshot();
  nextTick(() => {
    syncingFromMathField.value = false;
  });
};

const historyBack = () => {
  if (snapshotIndex.value <= 0) return;
  snapshotIndex.value -= 1;
  latex.value = snapshots.value[snapshotIndex.value];
};

const historyForward = () => {
  if (snapshotIndex.value >= snapshots.value.length - 1) return;
  snapshotIndex.value += 1;
  latex.value = snapshots.value[snapshotIndex.value];
};

const toggleKeyboard = async () => {
  keyboardVisible.value = !keyboardVisible.value;
  if (keyboardVisible.value) {
    mode.value = "preview";
    await prepareMathField();
  } else {
    keyboardShiftLocked.value = false;
    shiftPointerHandled.value = false;
  }
};

const toggleTemplateMenu = () => {
  templateMenuOpen.value = !templateMenuOpen.value;
  subjectMenuOpen.value = false;
  formulaMenuOpen.value = false;
  activeFormulaSubmenu.value = null;
};

const toggleFormulaMenu = async () => {
  formulaMenuOpen.value = !formulaMenuOpen.value;
  subjectMenuOpen.value = false;
  activeFormulaSubmenu.value = null;
  if (formulaMenuOpen.value && mode.value === "preview") {
    mode.value = "preview";
    await prepareMathField();
  }
};

const handleLatexResizeMove = (event: PointerEvent) => {
  const pane = latexCodePane.value;
  if (!pane) return;
  const rect = pane.getBoundingClientRect();
  if (!rect.width) return;
  const nextWidth = ((event.clientX - rect.left) / rect.width) * 100;
  latexSourceWidth.value = Math.min(75, Math.max(25, nextWidth));
};

const stopLatexResize = () => {
  document.removeEventListener("pointermove", handleLatexResizeMove);
  document.removeEventListener("pointerup", stopLatexResize);
};

const startLatexResize = (event: PointerEvent) => {
  event.preventDefault();
  document.addEventListener("pointermove", handleLatexResizeMove);
  document.addEventListener("pointerup", stopLatexResize);
};

const executeMathCommand = async (command: string) => {
  const field = await focusMathField();
  if (!field?.executeCommand) return;
  try {
    field.executeCommand(command);
  } catch {
    return;
  }
  latex.value = toLatexString(field.value);
  recordSnapshot();
};

const copyFormula = async () => {
  await executeMathCommand("copyToClipboard");
};

const cutFormula = async () => {
  const field = await focusMathField();
  if (!field?.executeCommand) return;
  field.executeCommand("copyToClipboard");
  field.executeCommand("deleteAll");
  latex.value = toLatexString(field.value);
  recordSnapshot();
};

const pasteFormula = async () => {
  const text = await navigator.clipboard?.readText?.().catch(() => "");
  if (text) await insertLatex(text);
};

const copyLatexText = async () => {
  await navigator.clipboard?.writeText?.(latex.value).catch(() => undefined);
};

const insertPresetMatrix = async (rows: number, cols: number, type = "none") => {
  matrixRows.value = rows;
  matrixCols.value = cols;
  matrixType.value = type;
  await insertMatrix();
};

const runFormulaMenuAction = async (item: FormulaMenuItem, event?: MouseEvent) => {
  switch (item.action) {
    case "open-matrix":
      matrixType.value = "none";
      openMatrixPanel(event);
      return;
    case "open-bracket-matrix":
      matrixType.value = "bracket";
      openMatrixPanel(event);
      return;
    case "open-paren-matrix":
      matrixType.value = "paren";
      openMatrixPanel(event);
      return;
    case "insert-matrix-2x2":
      await insertPresetMatrix(2, 2);
      return;
    case "insert-matrix-3x3":
      await insertPresetMatrix(3, 3);
      return;
    case "mode-latex":
      mode.value = "latex";
      await focusLatexInput();
      return;
    case "mode-preview":
      mode.value = "preview";
      await prepareMathField();
      return;
    case "display-inline":
      displayMode.value = "inline";
      return;
    case "display-block":
      displayMode.value = "block";
      return;
    case "cut":
      await cutFormula();
      return;
    case "copy":
      await copyFormula();
      return;
    case "copy-latex":
      await copyLatexText();
      return;
    case "paste":
      await pasteFormula();
      return;
    default:
      return;
  }
};

const handleFormulaMenuHover = (item: FormulaMenuItem, index: number) => {
  if (!item.children?.length) return;
  activeFormulaSubmenu.value = item.id;
  activeFormulaSubmenuIndex.value = index;
};

const keepFormulaSubmenu = () => {
  if (!activeFormulaSubmenu.value) return;
};

const handleFormulaMenuItem = async (item: FormulaMenuItem, event?: MouseEvent, index?: number) => {
  if (item.children?.length) {
    activeFormulaSubmenu.value = item.id;
    activeFormulaSubmenuIndex.value = index ?? activeFormulaSubmenuIndex.value;
    return;
  }
  formulaMenuOpen.value = false;
  activeFormulaSubmenu.value = null;
  if (item.action) {
    await runFormulaMenuAction(item, event);
    return;
  }
  if (item.command) {
    await executeMathCommand(item.command);
    return;
  }
  if (item.insert) {
    await insertLatex(item.insert);
  }
};

const closeFloatingMenus = () => {
  templateMenuOpen.value = false;
  subjectMenuOpen.value = false;
  formulaMenuOpen.value = false;
  activeFormulaSubmenu.value = null;
};

const handleGlobalKeyDown = (event: KeyboardEvent) => {
  if (event.key === "Escape") {
    closeFloatingMenus();
  }
  if (event.key === "Shift") hardwareShiftPressed.value = true;
};

const handleGlobalKeyUp = (event: KeyboardEvent) => {
  if (event.key === "Shift") hardwareShiftPressed.value = false;
};

const setSubjectMode = (nextSubject: FormulaSubject) => {
  setSubject(nextSubject);
  subjectMenuOpen.value = false;
};

const deleteBackward = async () => {
  if (mode.value === "preview") {
    const field = await focusMathField();
    if (field?.executeCommand) {
      field.executeCommand("deleteBackward");
      latex.value = toLatexString(field.value);
      recordSnapshot();
      return;
    }
  }

  await focusLatexInput();
  const input = latexInput.value;
  if (!input) return;
  const start = input.selectionStart ?? latex.value.length;
  const end = input.selectionEnd ?? start;
  if (start === end && start > 0) {
    latex.value = `${latex.value.slice(0, start - 1)}${latex.value.slice(end)}`;
    await nextTick();
    input.setSelectionRange(start - 1, start - 1);
  } else {
    latex.value = `${latex.value.slice(0, start)}${latex.value.slice(end)}`;
    await nextTick();
    input.setSelectionRange(start, start);
  }
  recordSnapshot();
};

const moveKeyboardCursor = async (direction: "left" | "right") => {
  if (mode.value === "preview") {
    const field = await focusMathField();
    field?.executeCommand?.(direction === "left" ? "moveToPreviousChar" : "moveToNextChar");
    return;
  }

  await focusLatexInput();
  const input = latexInput.value;
  if (!input) return;
  const current = input.selectionStart ?? latex.value.length;
  const nextPos = direction === "left" ? Math.max(0, current - 1) : Math.min(latex.value.length, current + 1);
  input.setSelectionRange(nextPos, nextPos);
};

const handleKeyboardKey = async (key: KeyboardKey) => {
  if (key.kind === "spacer") return;
  if (key.kind === "shift") {
    if (shiftPointerHandled.value) {
      shiftPointerHandled.value = false;
      return;
    }
    keyboardShiftLocked.value = !keyboardShiftLocked.value;
    return;
  }
  if (key.kind === "backspace") {
    await deleteBackward();
    return;
  }
  if (key.kind === "enter") {
    await insertFormulaLineBreak();
    return;
  }
  if (key.kind === "nav") {
    await moveKeyboardCursor(key.label === "‹" ? "left" : "right");
    return;
  }
  await insertLatex((keyboardShift.value && key.shiftedCommand) || key.command || key.label);
};

const handleKeyboardPointerDown = (key: KeyboardKey, event: PointerEvent) => {
  if (key.kind !== "shift") return;
  event.preventDefault();
  shiftPointerHandled.value = true;
  keyboardShiftLocked.value = !keyboardShiftLocked.value;
};

const handleKeyboardPointerUp = (key: KeyboardKey, event: PointerEvent) => {
  if (key.kind !== "shift") return;
  event.preventDefault();
};

const insertLatex = async (command: string) => {
  if (mode.value === "preview") {
    const field = await focusMathField();
    if (field?.insert) {
      field.insert(command);
      latex.value = toLatexString(field.value);
      recordSnapshot();
      return;
    }
  }

  await focusLatexInput();
  const input = latexInput.value;
  if (!input) {
    latex.value += command;
    recordSnapshot();
    return;
  }
  const start = input.selectionStart ?? latex.value.length;
  const end = input.selectionEnd ?? start;
  latex.value = `${latex.value.slice(0, start)}${command}${latex.value.slice(end)}`;
  await nextTick();
  const nextPos = start + command.length;
  input.setSelectionRange(nextPos, nextPos);
  recordSnapshot();
};

const LINE_BREAK_COMMAND = " \\\\\n";

const getAlignedRange = (source: string) => {
  const start = source.indexOf(ALIGNED_START);
  const end = source.lastIndexOf(ALIGNED_END);
  if (start < 0 || end < start) return null;

  let bodyStart = start + ALIGNED_START.length;
  if (source.slice(bodyStart, bodyStart + 2) === "\r\n") {
    bodyStart += 2;
  } else if (source[bodyStart] === "\n") {
    bodyStart += 1;
  }

  return {
    start,
    bodyStart,
    bodyEnd: end,
    end: end + ALIGNED_END.length,
  };
};

const moveLatexCursor = async (position: number) => {
  await nextTick();
  const input = latexInput.value;
  if (!input) return;
  input.focus();
  input.setSelectionRange(position, position);
};

const createLineBreakEdit = (source: string, selectionStart: number, selectionEnd = selectionStart) => {
  const original = toLatexString(source);
  const range = getAlignedRange(original);
  if (range) {
    const start = Math.min(Math.max(selectionStart, range.bodyStart), range.bodyEnd);
    const end = Math.min(Math.max(selectionEnd, start), range.bodyEnd);
    return {
      value: `${original.slice(0, start)}${LINE_BREAK_COMMAND}${original.slice(end)}`,
      cursor: start + LINE_BREAK_COMMAND.length,
    };
  }

  if (MULTILINE_ENV_PATTERN.test(original)) {
    const start = Math.max(0, Math.min(selectionStart, original.length));
    const end = Math.max(start, Math.min(selectionEnd, original.length));
    return {
      value: `${original.slice(0, start)}${LINE_BREAK_COMMAND}${original.slice(end)}`,
      cursor: start + LINE_BREAK_COMMAND.length,
    };
  }

  const start = Math.max(0, Math.min(selectionStart, original.length));
  const end = Math.max(start, Math.min(selectionEnd, original.length));
  const before = original.slice(0, start).trim();
  const after = original.slice(end).trim();
  const body = `${before}${LINE_BREAK_COMMAND}${after}`;
  const value = `${ALIGNED_START}\n${body}\n${ALIGNED_END}`;

  return {
    value,
    cursor: ALIGNED_START.length + 1 + before.length + LINE_BREAK_COMMAND.length,
  };
};

const insertFormulaLineBreak = async () => {
  displayMode.value = "block";

  if (mode.value === "preview") {
    const current = !isMultilineLatex(latex.value) && mathFieldEl.value
      ? toLatexString(mathFieldEl.value.value || latex.value)
      : latex.value;
    const normalized = normalizeFormulaLatex(current);
    const edit = createLineBreakEdit(normalized, normalized.length, normalized.length);
    latex.value = edit.value;
    mode.value = "latex";
    await moveLatexCursor(edit.cursor);
    recordSnapshot();
    return;
  }

  await focusLatexInput();
  const input = latexInput.value;

  if (!input) {
    const edit = createLineBreakEdit(latex.value, latex.value.length, latex.value.length);
    latex.value = edit.value;
    recordSnapshot();
    return;
  }

  const start = input.selectionStart ?? latex.value.length;
  const end = input.selectionEnd ?? start;
  const edit = createLineBreakEdit(latex.value, start, end);
  latex.value = edit.value;
  await moveLatexCursor(edit.cursor);
  recordSnapshot();
};

const handleFormulaKeydown = async (event: KeyboardEvent) => {
  if (event.key !== "Enter") return;
  event.preventDefault();
  if (!event.ctrlKey && !event.metaKey) return;
  await insertFormulaLineBreak();
};

const useTemplate = async (nextLatex: string, nextTitle: string) => {
  templateMenuOpen.value = false;
  const shouldReplace = !latex.value.trim();
  if (shouldReplace) {
    title.value = nextTitle;
    latex.value = nextLatex;
    if (mode.value === "preview" && mathFieldEl.value) {
      mathFieldEl.value.value = nextLatex;
    }
    recordSnapshot();
    return;
  }

  title.value = "";
  await insertLatex(nextLatex);
};

const openMatrixPanel = (event?: MouseEvent) => {
  const target = event?.currentTarget as HTMLElement | null;
  if (target) {
    const rect = target.getBoundingClientRect();
    const width = 320;
    const left = Math.min(Math.max(rect.left - width / 2 + rect.width / 2, 12), window.innerWidth - width - 12);
    const top = Math.max(82, rect.top - 448);
    matrixPopoverStyle.value = {
      left: `${left}px`,
      top: `${top}px`,
    };
  } else {
    matrixPopoverStyle.value = {
      left: "50%",
      top: "calc(100% - 620px)",
      transform: "translateX(-50%)",
    };
  }
  matrixPanelVisible.value = true;
};

const handleSymbol = (symbol: FormulaSymbolItem, event?: MouseEvent) => {
  if (symbol.matrixCustomizable || symbol.command === "ACTION_OPEN_MATRIX_PANEL") {
    matrixType.value = symbol.matrixType || "none";
    openMatrixPanel(event);
    return;
  }
  insertLatex(symbol.command);
};

const setMatrixSize = (rows: number, cols: number) => {
  matrixRows.value = rows;
  matrixCols.value = cols;
};

const normalizeMatrixSize = () => {
  matrixRows.value = Math.min(6, Math.max(1, Number(matrixRows.value) || 1));
  matrixCols.value = Math.min(6, Math.max(1, Number(matrixCols.value) || 1));
};

const insertMatrix = async () => {
  normalizeMatrixSize();
  const rows: string[] = [];
  for (let row = 0; row < matrixRows.value; row += 1) {
    const cols: string[] = [];
    for (let col = 0; col < matrixCols.value; col += 1) {
      cols.push("\\placeholder{}");
    }
    rows.push(cols.join("&"));
  }
  const body = rows.join("\\\\");
  const type = matrixType.value;
  const command = type === "bracket" || type === "bracket-identity"
    ? `\\begin{bmatrix}${body}\\end{bmatrix}`
    : type === "paren" || type === "paren-identity"
      ? `\\begin{pmatrix}${body}\\end{pmatrix}`
      : type === "vmatrix"
        ? `\\begin{vmatrix}${body}\\end{vmatrix}`
        : type === "curly"
          ? `\\begin{Bmatrix}${body}\\end{Bmatrix}`
          : `\\begin{matrix}${body}\\end{matrix}`;
  matrixPanelVisible.value = false;
  await insertLatex(command);
};

const handleCancel = () => {
  emit("update:visible", false);
  emit("cancel");
};

const handleOverlayClick = () => {
  if (props.closeOnClickOverlay) {
    handleCancel();
  }
};

const confirm = () => {
  if (mode.value === "preview" && mathFieldEl.value) {
    latex.value = toLatexString(mathFieldEl.value.value || latex.value);
  }
  const value = normalizeFormulaLatex(latex.value);
  if (!value && !props.allowEmpty) return;

  const result: LatexFormulaAttrs = {
    _key: currentKey.value,
    latex: value,
    displayMode: displayMode.value,
    subject: subject.value,
    title: title.value,
    source: title.value ? "template" : currentSource.value || "manual",
    styles: currentStyles.value || {},
  };

  emit("update:visible", false);
  if (typeof props.modelValue === "string") {
    emit("update:modelValue", value);
  } else {
    emit("update:modelValue", result);
  }
  emit("update:latex", value);
  emit("confirm", result);
  emit("save", result);
};

const syncFromProps = async () => {
  const next = resolveInputAttrs();
  latex.value = next.latex;
  displayMode.value = next.displayMode;
  subject.value = next.subject;
  title.value = next.title;
  currentKey.value = next._key;
  currentSource.value = next.source;
  currentStyles.value = next.styles;

  snapshots.value = [latex.value];
  snapshotIndex.value = 0;

  await renderPreview();
  if (mode.value === "preview") {
    await prepareMathField();
  }
  await focusActiveEditor();
};

onMounted(async () => {
  document.addEventListener("click", closeFloatingMenus);
  document.addEventListener("keydown", handleGlobalKeyDown);
  document.addEventListener("keyup", handleGlobalKeyUp);
  if (props.visible) {
    await renderPreview();
    if (mode.value === "preview") {
      await prepareMathField();
    }
    await focusActiveEditor();
  }
});

onBeforeUnmount(() => {
  document.removeEventListener("click", closeFloatingMenus);
  document.removeEventListener("keydown", handleGlobalKeyDown);
  document.removeEventListener("keyup", handleGlobalKeyUp);
  stopLatexResize();
});

watch([latex, displayMode], async () => {
  await renderPreview();
  if (mode.value === "preview") {
    await prepareMathField();
  }
}, { flush: "post" });

watch(mode, async (nextMode) => {
  if (nextMode === "preview") {
    await prepareMathField();
    return;
  }
  await renderPreview();
}, { flush: "post" });

watch(subject, () => {
  if (!activeSubjectSymbolTabs.value.some((tab) => tab.id === symbolTab.value)) {
    symbolTab.value = activeSubjectSymbolTabs.value[0]?.id || "common";
  }
});

watch(
  () => props.visible,
  async (isVisible) => {
    if (isVisible) {
      await syncFromProps();
    } else {
      closeFloatingMenus();
      stopLatexResize();
    }
  },
);

watch(
  () => [props.modelValue, props.initialValue, props.latex],
  async () => {
    if (!props.visible) return;
    const next = resolveInputAttrs();
    if (next.latex !== latex.value) {
      latex.value = next.latex;
      snapshots.value = [latex.value];
      snapshotIndex.value = 0;
      await renderPreview();
      if (mode.value === "preview") {
        await prepareMathField();
      }
    }
  },
);
</script>

<style scoped lang="scss">
.WXE-latex-dialog-overlay {
  position: fixed;
  inset: 0;
  z-index: 10000;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 24px;
  background: rgba(15, 23, 42, 0.42);
  backdrop-filter: blur(3px);
  box-sizing: border-box;
}

.WXE-latex-dialog {
  width: 980px;
  max-width: calc(100vw - 48px);
  height: min(720px, calc(100vh - 48px));
  display: flex;
  flex-direction: column;
  overflow: hidden;
  background: #fff;
  border: 1px solid #dbe3ef;
  border-radius: 10px;
  box-shadow: 0 24px 70px rgba(15, 23, 42, 0.24);
  color: #1f2937;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif;
}

.WXE-latex-header {
  height: 56px;
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  align-items: center;
  gap: 16px;
  padding: 0 16px;
  border-bottom: 1px solid #e8edf5;
  background: #fff;
}

.brand {
  display: flex;
  align-items: center;
  gap: 10px;
  min-width: 0;
}

.brand-mark {
  width: 36px;
  height: 36px;
  border-radius: 9px;
  background: linear-gradient(135deg, #C8201E, #ef4444);
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 900;
  font-size: 22px;
}

.brand-title {
  font-size: 20px;
  line-height: 1.1;
  font-weight: 800;
  letter-spacing: 0;
}

.brand-subtitle {
  margin-top: 3px;
  font-size: 11px;
  color: #64748b;
  font-weight: 600;
}

.header-actions,
.top-tools,
.display-switch,
.mode-switch,
.symbol-tabs {
  display: flex;
  align-items: center;
}

button,
select {
  height: 34px;
  border: 1px solid #d7e2f1;
  border-radius: 7px;
  background: #fff;
  color: #334155;
  padding: 0 10px;
  font-size: 14px;
  line-height: 1;
  outline: none;
}

button:hover,
select:hover {
  border-color: #8fbfff;
}

.header-actions {
  gap: 10px;
}

.primary-btn,
.ghost-btn {
  min-width: 66px;
  height: 34px;
  font-weight: 700;
}

.primary-btn {
  background: #0b66e4;
  border-color: #0b66e4;
  color: #fff;
  box-shadow: 0 8px 16px rgba(11, 102, 228, 0.2);
}

.ghost-btn {
  color: #475569;
}

.WXE-latex-main {
  flex: 1;
  min-height: 0;
  display: block;
}

.template-sidebar {
  min-height: 0;
  display: flex;
  flex-direction: column;
  border-right: 1px solid #e8edf5;
  background: #fff;
}

.template-menu-anchor {
  position: relative;
  flex: 0 0 auto;
}

.template-trigger {
  height: 30px;
  border-color: #bdd7ff;
  background: #fff;
  color: #1d4ed8;
  font-size: 13px;
  font-weight: 800;
}

.template-trigger:hover,
.template-trigger.active {
  background: #eff6ff;
  border-color: #93c5fd;
}

.template-popover {
  position: absolute;
  left: 0;
  top: 38px;
  z-index: 40;
  width: 340px;
  max-height: min(560px, calc(100vh - 170px));
  display: flex;
  flex-direction: column;
  overflow: hidden;
  border: 1px solid #dbe4f0;
  border-radius: 10px;
  background: #fff;
  box-shadow: 0 22px 50px rgba(15, 23, 42, 0.2);
}

.template-popover .search-box {
  flex: 0 0 auto;
  margin: 12px;
}

.template-popover .subject-tabs {
  flex: 0 0 auto;
}

.template-popover .level-grid {
  flex: 0 0 auto;
}

.template-popover .template-list {
  flex: 1 1 auto;
}

.search-box {
  height: 38px;
  margin: 14px 14px 12px;
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 0 14px;
  border: 1px solid #d9e4f2;
  border-radius: 8px;
  color: #8aa0bb;
  background: #fbfdff;
  box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
}

.search-box span {
  font-size: 24px;
}

.search-box input {
  width: 100%;
  border: none;
  outline: none;
  background: transparent;
  color: #334155;
  font-size: 14px;
}

.search-box input::placeholder {
  color: #8aa0bb;
}

.subject-tabs {
  height: 40px;
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  padding: 0 12px;
  border-bottom: 1px solid #edf2f7;
}

.subject-tabs button {
  height: 40px;
  border: none;
  border-radius: 0;
  background: transparent;
  color: #8797ad;
  font-size: 13px;
  font-weight: 800;
  border-bottom: 2px solid transparent;
}

.subject-tabs button.active {
  color: #0867e8;
  border-bottom-color: #0867e8;
}

.level-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 7px;
  padding: 10px 12px;
}

.level-grid button {
  height: 34px;
  border: none;
  border-radius: 8px;
  background: #f4f3f8;
  color: #526276;
  font-weight: 800;
}

.level-grid button.active {
  background: #0867e8;
  color: #fff;
  box-shadow: 0 6px 12px rgba(8, 103, 232, 0.18);
}

.template-list {
  flex: 1;
  min-height: 0;
  overflow: auto;
  padding: 0 8px 10px;
}

.template-list::-webkit-scrollbar {
  width: 6px;
}

.template-list::-webkit-scrollbar-thumb {
  border-radius: 999px;
  background: #bed1eb;
}

.template-item {
  margin-bottom: 8px;
}

.template-item-head {
  height: 22px;
  display: flex;
  align-items: center;
  padding: 0 4px;
}

.template-title {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  font-size: 13px;
  color: #2b3c52;
  font-weight: 900;
}

.template-card {
  width: 100%;
  min-height: 52px;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 10px 12px;
  border: 1px solid #d8e4f2;
  border-radius: 8px;
  background: #fff;
  color: #152236;
  box-shadow: 0 1px 2px rgba(15, 23, 42, 0.02);
}

.template-card:hover {
  border-color: #8fbfff;
  background: #fbfdff;
}

.template-formula {
  max-width: 100%;
  overflow: hidden;
  text-align: center;
  font-size: 16px;
}

.template-formula :deep(.katex) {
  font-size: 1.06em;
}

.template-formula :deep(.katex-display) {
  margin: 0;
}

.empty-tip {
  padding: 32px 0;
  text-align: center;
  color: #94a3b8;
}

.editor-panel {
  position: relative;
  min-width: 0;
  min-height: 0;
  height: 100%;
  display: grid;
  grid-template-rows: 52px 48px minmax(300px, 1fr) 42px 136px;
  background: #fff;
}

.editor-panel.symbols-collapsed {
  grid-template-rows: 52px 48px minmax(300px, 1fr);
}

.editor-toolbar {
  min-width: 0;
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 0 14px;
  border-bottom: 1px solid #edf2f7;
  background: #fbfcff;
}

.editor-toolbar-title {
  flex: 0 0 auto;
  color: #64748b;
  font-size: 13px;
  font-weight: 800;
}

.top-tools {
  gap: 6px;
  min-width: 0;
  overflow-x: auto;
  overflow-y: hidden;
}

.top-tools::-webkit-scrollbar {
  height: 0;
}

.top-tools button,
.top-tools select {
  height: 30px;
  border-color: #dbe4f0;
  background: #fff;
  color: #334155;
  font-size: 13px;
  font-weight: 700;
  white-space: nowrap;
}

.top-tools select {
  min-width: 92px;
  color: #8b95a7;
}

.top-tools button:hover,
.top-tools button.active,
.top-tools select:hover {
  background: #eff6ff;
  border-color: #93c5fd;
  color: #1d4ed8;
}

.icon-tool {
  width: 30px;
  padding: 0;
}

.formula-tool {
  min-width: 34px;
}

.tool-divider {
  width: 1px;
  height: 22px;
  margin: 0 2px;
  background: #dfe7f2;
  flex: 0 0 auto;
}

.preview-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 16px;
  border-bottom: 1px solid #edf2f7;
  background: #fff;
}

.preview-actions {
  display: flex;
  align-items: center;
  gap: 8px;
}

.editor-title {
  font-size: 15px;
  color: #1f2937;
  font-weight: 900;
}

.display-switch,
.mode-switch {
  gap: 0;
  padding: 2px;
  border: 1px solid #d9e4f2;
  border-radius: 8px;
  background: #fff;
}

.display-switch button,
.mode-switch button {
  height: 30px;
  min-width: 56px;
  border: none;
  border-radius: 7px;
  background: transparent;
  color: #475569;
  font-size: 13px;
  font-weight: 800;
}

.display-switch button.active,
.mode-switch button.active {
  background: #0867e8;
  color: #fff;
}

.preview-icon-btn {
  width: 24px;
  height: 28px;
  padding: 0;
  border: none;
  background: transparent;
  color: #2b6cbf;
  border-radius: 4px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
}

.preview-icon-btn:hover,
.preview-icon-btn.active {
  background: #eaf3ff;
  color: #0867e8;
}

.preview-keyboard-icon {
  position: relative;
  width: 18px;
  height: 12px;
  border: 1.4px solid currentColor;
  border-radius: 2px;
}

.preview-keyboard-icon::before {
  content: "";
  position: absolute;
  top: 2px;
  left: 3px;
  width: 1.6px;
  height: 1.6px;
  border-radius: 1px;
  background: currentColor;
  box-shadow:
    4px 0 0 currentColor,
    8px 0 0 currentColor,
    12px 0 0 currentColor,
    0 3.5px 0 currentColor,
    4px 3.5px 0 currentColor,
    8px 3.5px 0 currentColor,
    12px 3.5px 0 currentColor,
    2px 7px 0 currentColor,
    6px 7px 0 currentColor,
    10px 7px 0 currentColor;
}

.preview-menu-icon {
  position: relative;
  width: 18px;
  height: 15px;
}

.preview-menu-icon::before {
  content: "";
  position: absolute;
  top: 1px;
  left: 1px;
  width: 16px;
  height: 2px;
  border-radius: 2px;
  background: currentColor;
  box-shadow:
    0 6px 0 currentColor,
    0 12px 0 currentColor;
}

.formula-menu-anchor {
  position: relative;
  display: inline-flex;
}

.formula-menu {
  position: absolute;
  top: 34px;
  right: 0;
  z-index: 30;
  width: 248px;
  padding: 8px 0;
  border: 1px solid #d1d5db;
  border-radius: 7px;
  background: #fff;
  box-shadow: 0 10px 24px rgba(15, 23, 42, 0.18);
  overflow: visible;
}

.formula-menu-item {
  width: 100%;
  height: 36px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding: 0 12px 0 16px;
  border: none;
  border-radius: 0;
  background: transparent;
  color: #1f2937;
  font-size: 17px;
  font-weight: 400;
  text-align: left;
}

.formula-menu-item:hover {
  background: #eef4ff;
}

.formula-menu-item.active {
  background: #eef4ff;
}

.formula-submenu {
  position: absolute;
  right: 246px;
  z-index: 31;
  width: 212px;
  padding: 8px 0;
  border: 1px solid #d1d5db;
  border-radius: 7px;
  background: #fff;
  box-shadow: 0 10px 24px rgba(15, 23, 42, 0.18);
}

.menu-shortcut {
  color: #a7adb7;
  font-size: 16px;
}

.menu-arrow {
  color: #111827;
  font-size: 24px;
  line-height: 1;
}

.formula-workspace {
  position: relative;
  min-height: 0;
  overflow: hidden;
  background: #fff;
  cursor: text;
}

.latex-code-pane {
  height: 100%;
  display: grid;
  grid-template-columns: var(--latex-source-width, 50%) 8px minmax(0, 1fr);
  grid-template-rows: 1fr;
  min-height: 0;
}

.latex-code-input {
  width: 100%;
  height: 100%;
  padding: 18px;
  border: none;
  outline: none;
  resize: none;
  color: #0f172a;
  background: #fbfdff;
  font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", "Courier New", monospace;
  font-size: 15px;
  line-height: 1.6;
}

.latex-render-pane {
  min-width: 0;
  min-height: 0;
  display: flex;
  flex-direction: column;
  border-left: none;
}

.latex-split-resizer {
  position: relative;
  cursor: col-resize;
  background: #f8fafc;
  border-left: 1px solid #edf2f7;
  border-right: 1px solid #edf2f7;
}

.latex-split-resizer::before {
  content: "";
  position: absolute;
  top: 50%;
  left: 50%;
  width: 2px;
  height: 34px;
  border-radius: 999px;
  background: #cbd5e1;
  transform: translate(-50%, -50%);
}

.latex-split-resizer:hover::before {
  background: #3b82f6;
}

.render-caption {
  height: 28px;
  display: flex;
  align-items: center;
  padding: 0 18px;
  border-bottom: 1px solid #edf2f7;
  color: #64748b;
  font-size: 12px;
  font-weight: 800;
}

.latex-preview {
  flex: 1;
  min-height: 0;
  padding: 12px 16px;
  overflow: auto;
  font-size: 18px;
  line-height: 1.7;
}

.latex-preview :deep(.WXE-latex-mixed) {
  white-space: pre-wrap;
}

.latex-preview :deep(.WXE-latex-mixed-text) {
  display: inline;
  vertical-align: baseline;
}

.latex-preview :deep(.WXE-latex-mixed .katex) {
  vertical-align: baseline;
}

.mathlive-field {
  box-sizing: border-box;
  width: 100%;
  height: 100%;
  padding: 22px 24px;
  border: none;
  outline: none;
  background: #fff;
  font-size: 28px;
  line-height: 1.6;
  overflow: auto;
}

.mathlive-field::part(container),
.mathlive-field::part(content) {
  min-height: 100%;
}

.mathlive-field::part(virtual-keyboard-toggle),
.mathlive-field::part(menu-toggle) {
  display: none !important;
}

.symbol-tabs {
  min-width: 0;
  padding: 0 12px;
  border-top: 1px solid #f2f5f9;
  border-bottom: 1px solid #edf2f7;
  background: #fff;
  overflow: visible;
}

.symbol-tab-scroll {
  min-width: 0;
  flex: 1 1 auto;
  display: flex;
  align-items: center;
  gap: 14px;
  overflow-x: auto;
  overflow-y: hidden;
}

.symbol-tab-scroll::-webkit-scrollbar {
  height: 0;
}

.symbol-tab-btn {
  height: 42px;
  flex: 0 0 auto;
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 0 0 1px;
  border: none;
  border-radius: 0;
  border-bottom: 2px solid transparent;
  background: transparent;
  color: #242934;
  font-size: 13px;
  font-weight: 600;
}

.symbol-tab-btn.active {
  color: #0867e8;
  border-bottom-color: #0867e8;
  font-weight: 800;
}

.tab-icon {
  position: relative;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 15px;
  height: 15px;
  flex: 0 0 auto;
  color: #a6afbd;
  font-size: 14px;
  font-weight: 700;
}

.symbol-tab-btn.active .tab-icon {
  color: #0867e8;
}

.tab-icon-grid,
.tab-icon-matrix {
  background:
    linear-gradient(currentColor 0 0) 2px 2px / 3px 3px no-repeat,
    linear-gradient(currentColor 0 0) 7px 2px / 3px 3px no-repeat,
    linear-gradient(currentColor 0 0) 12px 2px / 3px 3px no-repeat,
    linear-gradient(currentColor 0 0) 2px 7px / 3px 3px no-repeat,
    linear-gradient(currentColor 0 0) 7px 7px / 3px 3px no-repeat,
    linear-gradient(currentColor 0 0) 12px 7px / 3px 3px no-repeat,
    linear-gradient(currentColor 0 0) 2px 12px / 3px 3px no-repeat,
    linear-gradient(currentColor 0 0) 7px 12px / 3px 3px no-repeat,
    linear-gradient(currentColor 0 0) 12px 12px / 3px 3px no-repeat;
}

.tab-icon-link::before,
.tab-icon-link::after {
  content: "";
  position: absolute;
  width: 9px;
  height: 5px;
  border: 1.4px solid currentColor;
  border-radius: 999px;
  transform: rotate(-35deg);
}

.tab-icon-link::before {
  left: 1px;
  top: 5px;
}

.tab-icon-link::after {
  right: 1px;
  top: 5px;
}

.tab-icon-arrow::before {
  content: "↔";
}

.tab-icon-alpha::before {
  content: "α";
}

.tab-icon-script::before {
  content: "x";
}

.tab-icon-sigma::before {
  content: "∑";
}

.tab-icon-function::before {
  content: "ƒ";
}

.tab-icon-psi::before {
  content: "ψ";
}

.subject-mode-select {
  position: relative;
  margin-left: 10px;
  flex: 0 0 auto;
}

.subject-mode-trigger {
  min-width: 108px;
  height: 32px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 0 10px;
  gap: 6px;
  border: 1px solid #bdd7ff;
  border-radius: 7px;
  color: #334155;
  background: #fff;
  font-size: 13px;
  font-weight: 700;
}

.subject-mode-trigger:hover {
  border-color: #8fbfff;
  background: #fff;
}

.subject-mode-icon {
  position: relative;
  width: 18px;
  height: 18px;
  flex: 0 0 auto;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  color: #0b66e4;
  font-size: 16px;
}

.mode-math {
  border: 1.5px solid currentColor;
  border-radius: 3px;
}

.mode-math::before {
  content: "";
  position: absolute;
  inset: 4px;
  border-left: 2px solid currentColor;
  border-top: 2px solid currentColor;
}

.mode-physics {
  color: #8b5cf6;
}

.mode-physics::before {
  content: "⚛";
  font-size: 17px;
  line-height: 1;
}

.mode-chem {
  color: #16a34a;
}

.mode-chem::before {
  content: "⚗";
  font-size: 17px;
  line-height: 1;
}

.mode-caret {
  width: 8px;
  height: 8px;
  margin-left: 2px;
  border-right: 1.5px solid #64748b;
  border-bottom: 1.5px solid #64748b;
  transform: rotate(45deg) translateY(-2px);
  transition: transform 0.16s ease;
}

.mode-caret.open {
  transform: rotate(225deg) translate(-1px, -1px);
}

.subject-mode-menu {
  position: absolute;
  right: 0;
  bottom: 44px;
  z-index: 25;
  width: 164px;
  padding: 8px;
  border: 1px solid #dbe4f0;
  border-radius: 8px;
  background: #fff;
  box-shadow: 0 12px 28px rgba(15, 23, 42, 0.16);
}

.subject-mode-option {
  width: 100%;
  height: 40px;
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 0 10px;
  border: none;
  border-radius: 6px;
  background: transparent;
  color: #334155;
  font-size: 14px;
  font-weight: 600;
}

.subject-mode-option:hover {
  background: #f5f8ff;
}

.subject-mode-option.active {
  color: #0867e8;
  background: #eaf3ff;
}

.mode-check {
  margin-left: auto;
  color: #0867e8;
  font-weight: 900;
}

.symbol-palette {
  min-width: 0;
  display: flex;
  align-items: flex-start;
  gap: 14px;
  overflow-x: auto;
  overflow-y: hidden;
  padding: 10px 12px 8px;
  background: #f5f7fb;
}

.symbol-palette::-webkit-scrollbar {
  height: 5px;
}

.symbol-palette::-webkit-scrollbar-track {
  background: transparent;
}

.symbol-palette::-webkit-scrollbar-thumb {
  border-radius: 999px;
  background: #a9c7ee;
}

.symbol-group {
  display: grid;
  grid-auto-flow: column;
  grid-template-rows: repeat(3, 32px);
  grid-auto-columns: max-content;
  gap: 8px;
  padding-right: 14px;
  border-right: 1px solid #dfe7f2;
}

.symbol-group:last-child {
  border-right: none;
}

.symbol-btn {
  width: max-content;
  min-width: 34px;
  height: 32px;
  padding: 0 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 7px;
  background: #fff;
  font-family: Georgia, "Times New Roman", serif;
  font-size: 16px;
  font-weight: 700;
  box-sizing: border-box;
  white-space: nowrap;
  overflow: hidden;
  box-shadow: 0 2px 5px rgba(15, 23, 42, 0.05);
}

.symbol-btn > span {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 0;
}

.symbol-btn :deep(sub) {
  font-size: 0.65em;
}

.symbol-btn :deep(sup) {
  font-size: 0.65em;
}

.symbol-op,
.symbol-large {
  border-color: #ffaaa4;
  background: #fff0ef;
  color: #ff3b30;
}

.symbol-set,
.symbol-chem {
  border-color: #ffd58b;
  background: #fff7df;
  color: #f59f00;
}

.symbol-rel,
.symbol-arrow,
.symbol-greek,
.symbol-matrix {
  border-color: #99c2ff;
  background: #eaf3ff;
  color: #0867e8;
}

.symbol-const {
  border-color: #99c2ff;
  background: #eaf3ff;
  color: #0867e8;
}

.symbol-script {
  border-color: #ded0ff;
  background: #f4edff;
  color: #8b5cf6;
}

.symbol-func {
  width: max-content;
  min-width: 72px;
  border-color: #dfe7f2;
  background: #fff;
  color: #2f3642;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  font-size: 13px;
  font-weight: 600;
}

.symbol-nuclear {
  width: max-content;
  min-width: 96px;
  border-color: #d6b8ff;
  background: #f2e7ff;
  color: #8b3dff;
}

.symbol-bond {
  width: max-content;
  min-width: 58px;
  border-color: #ffaaa4;
  background: #fff0ef;
  color: #ff3b30;
}

.symbol-large {
  width: max-content;
  min-width: 54px;
}

.symbol-btn.matrix {
  color: #0867e8;
}

.symbol-template {
  border-color: #c7dcff;
  background: #fff;
  color: #0867e8;
}

:deep(.latex-symbol-label) {
  color: inherit;
}

.symbol-btn :deep(.mord.textstyle) {
  color: inherit;
}

:deep(.slash-fraction-symbol) {
  position: relative;
  width: 22px;
  height: 22px;
  display: inline-block;
}

:deep(.slash-fraction-symbol)::before,
:deep(.slash-fraction-symbol)::after {
  content: "";
  position: absolute;
  width: 8px;
  height: 8px;
  border: 2px solid #ff9f43;
  border-radius: 2px;
}

:deep(.slash-fraction-symbol)::before {
  top: 1px;
  left: 1px;
}

:deep(.slash-fraction-symbol)::after {
  right: 1px;
  bottom: 1px;
}

:deep(.slash-fraction-symbol) {
  background: linear-gradient(135deg, transparent 47%, #111827 48%, #111827 52%, transparent 53%);
}

:deep(.cancel-symbol) {
  position: relative;
  width: 24px;
  height: 24px;
  display: inline-block;
  border: 1.5px solid #cbd5e1;
  border-radius: 4px;
  background: #fff;
}

:deep(.cancel-symbol)::before {
  content: "";
  position: absolute;
  left: 4px;
  right: 4px;
  top: 11px;
  height: 2px;
  background: #1c8f77;
  transform-origin: center;
}

:deep(.cancel-symbol.cancel-up)::before {
  transform: rotate(-45deg);
}

:deep(.cancel-symbol.cancel-down)::before {
  transform: rotate(45deg);
}

:deep(.matrix-symbol) {
  width: 22px;
  height: 22px;
  position: relative;
  display: inline-block;
  flex: 0 0 22px;
  overflow: hidden;
}

:deep(.matrix-symbol)::before,
:deep(.matrix-symbol)::after {
  content: "";
  position: absolute;
}

:deep(.matrix-plain),
:deep(.matrix-grid-4) {
  background:
    linear-gradient(#0867e8 0 0) 0 0 / 4px 4px no-repeat,
    linear-gradient(#0867e8 0 0) 8px 0 / 4px 4px no-repeat,
    linear-gradient(#0867e8 0 0) 16px 0 / 4px 4px no-repeat,
    linear-gradient(#0867e8 0 0) 0 8px / 4px 4px no-repeat,
    linear-gradient(#0867e8 0 0) 8px 8px / 4px 4px no-repeat,
    linear-gradient(#0867e8 0 0) 16px 8px / 4px 4px no-repeat,
    linear-gradient(#0867e8 0 0) 0 16px / 4px 4px no-repeat,
    linear-gradient(#0867e8 0 0) 8px 16px / 4px 4px no-repeat,
    linear-gradient(#0867e8 0 0) 16px 16px / 4px 4px no-repeat;
}

:deep(.matrix-grid-4) {
  background:
    linear-gradient(#0867e8 0 0) 4px 4px / 5px 5px no-repeat,
    linear-gradient(#0867e8 0 0) 14px 4px / 5px 5px no-repeat,
    linear-gradient(#0867e8 0 0) 4px 14px / 5px 5px no-repeat,
    linear-gradient(#0867e8 0 0) 14px 14px / 5px 5px no-repeat;
}

:deep(.matrix-bracket),
:deep(.matrix-paren),
:deep(.matrix-brace),
:deep(.matrix-vmatrix),
:deep(.matrix-grid-bracket),
:deep(.matrix-grid-paren),
:deep(.matrix-column),
:deep(.matrix-column-bracket),
:deep(.matrix-column-paren),
:deep(.matrix-identity) {
  background:
    linear-gradient(#0867e8 0 0) 6px 5px / 4px 4px no-repeat,
    linear-gradient(#0867e8 0 0) 13px 5px / 4px 4px no-repeat,
    linear-gradient(#0867e8 0 0) 6px 13px / 4px 4px no-repeat,
    linear-gradient(#0867e8 0 0) 13px 13px / 4px 4px no-repeat;
}

:deep(.matrix-column),
:deep(.matrix-column-bracket),
:deep(.matrix-column-paren) {
  background:
    linear-gradient(#0867e8 0 0) 10px 4px / 5px 5px no-repeat,
    linear-gradient(#0867e8 0 0) 10px 14px / 5px 5px no-repeat;
}

:deep(.matrix-bracket)::before,
:deep(.matrix-grid-bracket)::before,
:deep(.matrix-column-bracket)::before,
:deep(.matrix-identity)::before {
  inset: 1px auto 1px 1px;
  width: 4px;
  border: 1.5px solid #111827;
  border-right: 0;
}

:deep(.matrix-bracket)::after,
:deep(.matrix-grid-bracket)::after,
:deep(.matrix-column-bracket)::after,
:deep(.matrix-identity)::after {
  inset: 1px 1px 1px auto;
  width: 4px;
  border: 1.5px solid #111827;
  border-left: 0;
}

:deep(.matrix-paren)::before,
:deep(.matrix-grid-paren)::before,
:deep(.matrix-column-paren)::before {
  left: 0;
  top: 1px;
  width: 6px;
  height: 20px;
  border-left: 1.5px solid #111827;
  border-radius: 50%;
}

:deep(.matrix-paren)::after,
:deep(.matrix-grid-paren)::after,
:deep(.matrix-column-paren)::after {
  right: 0;
  top: 1px;
  width: 6px;
  height: 20px;
  border-right: 1.5px solid #111827;
  border-radius: 50%;
}

:deep(.matrix-brace)::before {
  left: 0;
  top: 1px;
  width: 6px;
  height: 20px;
  border-left: 1.5px solid #111827;
  border-radius: 6px 0 0 6px;
}

:deep(.matrix-brace)::after {
  right: 0;
  top: 1px;
  width: 6px;
  height: 20px;
  border-right: 1.5px solid #111827;
  border-radius: 0 6px 6px 0;
}

:deep(.matrix-vmatrix)::before {
  left: 2px;
  top: 1px;
  width: 2px;
  height: 20px;
  background: #111827;
}

:deep(.matrix-vmatrix)::after {
  right: 2px;
  top: 1px;
  width: 2px;
  height: 20px;
  background: #111827;
}

:deep(.matrix-identity) {
  background:
    linear-gradient(#111827 0 0) 8px 3px / 2px 2px no-repeat,
    linear-gradient(#111827 0 0) 11px 6px / 2px 2px no-repeat,
    linear-gradient(#111827 0 0) 14px 9px / 2px 2px no-repeat,
    linear-gradient(#111827 0 0) 8px 12px / 2px 2px no-repeat,
    linear-gradient(#111827 0 0) 11px 15px / 2px 2px no-repeat;
}

.matrix-popover {
  position: fixed;
  z-index: 10003;
  width: 320px;
  padding: 28px 30px 28px;
  border: 1px solid #dbe4f0;
  border-radius: 4px;
  background: #fff;
  box-shadow: 0 12px 34px rgba(15, 23, 42, 0.14);
  box-sizing: border-box;
}

.matrix-popover::after {
  content: "";
  position: absolute;
  left: 50%;
  bottom: -9px;
  width: 16px;
  height: 16px;
  border-right: 1px solid #dbe4f0;
  border-bottom: 1px solid #dbe4f0;
  background: #fff;
  transform: translateX(-50%) rotate(45deg);
}

.matrix-title {
  margin-bottom: 14px;
  color: #1f2937;
  font-size: 15px;
  font-weight: 900;
}

.matrix-grid {
  display: grid;
  grid-template-columns: repeat(6, 40px);
  gap: 4px;
}

.matrix-grid button {
  width: 40px;
  height: 40px;
  padding: 0;
  border-radius: 4px;
  border: 1px solid #dbe3ef;
  background: #f2f5fa;
}

.matrix-grid button.active {
  background: #d7e6ff;
  border-color: #0867e8;
}

.matrix-size-form {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 22px;
  margin-top: 18px;
}

.matrix-size-form label {
  display: grid;
  grid-template-columns: 44px 1fr;
  align-items: center;
  gap: 8px;
  color: #334155;
  font-size: 14px;
}

.matrix-size-form input {
  width: 62px;
  height: 34px;
  padding: 0 10px;
  border: 1px solid #dbe4f0;
  border-radius: 6px;
  color: #334155;
  text-align: center;
  font-size: 15px;
}

.matrix-actions {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  margin-top: 20px;
}

.matrix-confirm,
.matrix-cancel {
  min-width: 60px;
  height: 38px;
  border-radius: 7px;
  font-weight: 800;
}

.matrix-confirm {
  border-color: #0b66e4;
  background: #0b66e4;
  color: #fff;
}

.matrix-cancel {
  border-color: #dbe4f0;
  background: #fff;
  color: #334155;
}

.virtual-keyboard-panel {
  position: absolute;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: 20;
  box-sizing: border-box;
  min-height: 284px;
  padding: 10px 12px 8px;
  background: #c7ced7;
  box-shadow: 0 -8px 24px rgba(15, 23, 42, 0.12);
  overflow: hidden;
}

.keyboard-inner {
  width: 100%;
  max-width: 100%;
  margin: 0 auto;
}

.keyboard-top {
  height: 26px;
  display: grid;
  grid-template-columns: auto 1fr auto;
  align-items: center;
  margin-bottom: 7px;
}

.keyboard-tabs {
  display: flex;
  align-items: center;
  gap: clamp(14px, 4vw, 28px);
  min-width: 0;
}

.keyboard-tabs button {
  height: 24px;
  padding: 0 2px;
  border: none;
  border-radius: 0;
  border-bottom: 2px solid transparent;
  background: transparent;
  color: #111827;
  font-size: 14px;
  font-family: Georgia, "Times New Roman", serif;
}

.keyboard-tabs button.active {
  color: #0867e8;
  border-bottom-color: #0867e8;
}

.keyboard-actions {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: clamp(12px, 3vw, 20px);
}

.keyboard-actions button {
  width: 24px;
  height: 24px;
  padding: 0;
  border: none;
  background: transparent;
  color: #111827;
  font-size: 22px;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
}

.keyboard-grid {
  width: 100%;
  display: grid;
  grid-auto-rows: clamp(46px, 7vw, 58px);
  justify-content: stretch;
  gap: clamp(5px, 1vw, 8px);
  overflow: hidden;
}

.keyboard-grid-numbers {
  grid-template-columns:
    minmax(0, 1fr) minmax(0, 1fr) minmax(0, 0.45fr)
    minmax(0, 1fr) minmax(0, 1fr) minmax(0, 1fr) minmax(0, 1fr)
    minmax(0, 0.45fr) minmax(0, 1fr) minmax(0, 1fr) minmax(0, 1fr);
}

.keyboard-grid-symbols {
  grid-template-columns: repeat(10, minmax(0, 1fr));
}

.keyboard-grid-letters,
.keyboard-grid-greek {
  grid-template-columns: repeat(11, minmax(0, 1fr));
}

.keyboard-key {
  position: relative;
  min-width: 0;
  width: 100%;
  height: 100%;
  padding: 0 clamp(4px, 1vw, 10px);
  border: none;
  border-radius: 6px;
  background: #f7f8fa;
  color: #020617;
  font-size: clamp(18px, 3.3vw, 26px);
  font-family: Georgia, "Times New Roman", serif;
  font-weight: 700;
  box-shadow: inset 0 -1px 0 rgba(15, 23, 42, 0.03);
  overflow: hidden;
}

.keyboard-key:hover {
  background: #fff;
}

.keyboard-key.shifted .key-label {
  color: #0867e8;
}

.keyboard-key.wide {
  grid-column: span 2;
}

.keyboard-key.spacer {
  visibility: hidden;
  pointer-events: none;
}

.keyboard-key:disabled {
  opacity: 1;
}

.keyboard-key.key-shift,
.keyboard-key.key-backspace,
.keyboard-key.key-enter,
.keyboard-key.key-nav {
  background: #a4afbf;
  color: #020617;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  font-size: clamp(18px, 3vw, 24px);
}

.keyboard-key.key-shift.active {
  background: #7f8b9b;
  color: #020617;
  box-shadow: none;
}

.keyboard-key.key-shift.active::after {
  content: "";
  position: absolute;
  right: 8px;
  top: 8px;
  width: 9px;
  height: 9px;
  border-radius: 50%;
  background: #2fca20;
}

.keyboard-key.key-tone-danger {
  background: #d8033c;
  color: #fff;
}

.key-label {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 2px;
  line-height: 1;
}

.key-label :deep(.blue-placeholder),
.key-label .blue-placeholder {
  display: inline-block;
  width: 16px;
  height: 16px;
  background: #2477e8;
  vertical-align: middle;
}

.key-label :deep(.empty-box),
.key-label .empty-box {
  display: inline-block;
  width: 15px;
  height: 15px;
  border: 1.5px solid #111827;
  vertical-align: middle;
}

.key-label :deep(.empty-box.block),
.key-label .empty-box.block {
  display: block;
  margin-top: 2px;
}

.key-label :deep(.stack-label),
.key-label .stack-label {
  display: inline-grid;
  grid-template-rows: 1fr 1fr;
  align-items: center;
  justify-items: center;
  line-height: 1;
}

.key-label :deep(.stack-label span:first-child),
.key-label .stack-label span:first-child {
  padding: 0 8px 2px;
  border-bottom: 2px solid #111827;
}

.key-label :deep(.small-limit),
.key-label .small-limit {
  display: inline-block;
  line-height: 0.85;
  font-size: 14px;
}

.key-hint {
  position: absolute;
  top: 8px;
  right: 8px;
  color: #0867e8;
  font-size: 13px;
  line-height: 1;
  font-family: Georgia, "Times New Roman", serif;
  font-weight: 700;
}

.key-caption {
  position: absolute;
  left: 0;
  right: 0;
  bottom: 8px;
  color: #111827;
  font-size: 11px;
  line-height: 1;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  font-weight: 500;
}

.keyboard-grid-greek .keyboard-key,
.keyboard-grid-symbols .keyboard-key {
  font-size: clamp(17px, 3vw, 24px);
}

.keyboard-grid-greek .keyboard-key {
  height: 100%;
}

.keyboard-grid-greek .key-label {
  transform: translateY(-6px);
}

.keyboard-grid-greek .key-caption {
  bottom: 6px;
  font-size: clamp(9px, 1.45vw, 11px);
  white-space: normal;
}
</style>
