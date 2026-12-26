<template>
  <div ref="editorWrapperRef" class="WXE-editor-wrapper">
    <ToolbarContainer
      v-if="editor || slots.toolbar"
      :enabled-tools="resolvedEditorTools"
    >
      <template v-if="slots.toolbar" #toolbar>
        <slot name="toolbar" v-bind="toolbarContext" />
      </template>
      <template v-if="slots['toolbar-prepend']" #prepend>
        <slot name="toolbar-prepend" v-bind="toolbarContext" />
      </template>
      <template v-if="slots['toolbar-append']" #append>
        <slot name="toolbar-append" v-bind="toolbarContext" />
      </template>
    </ToolbarContainer>

    <TableOverlay v-if="editor" />
    <FormatBubbleMenu v-if="editor" />
    <BlockMenu v-if="editor" :editor="editor" />
    <div
      class="WXE-editor-content-wrapper"
      :class="{
        'has-character-count': shouldShowCharacterCount,
      }"
    >
      <EditorContent class="WXE-editor-container" :editor="editor || undefined" />
      <div
        v-if="shouldShowCharacterCount"
        class="WXE-character-count"
        :class="{ 'is-over-limit': isCharacterCountOverLimit }"
        role="status"
        aria-live="polite"
        :aria-label="characterCountAriaLabel"
      >
        {{ characterCount }}<template v-if="normalizedMaxCharacterCount !== null"
          >/{{ normalizedMaxCharacterCount }}</template
        >
      </div>
    </div>
    <!-- 开关固定在编辑器底部独立区域，不随内容滚动、不覆盖编辑区文本 -->
    <div v-if="showPlainTextPasteSwitch" class="WXE-plain-paste-switch-bar">
      <PlainTextPasteSwitch v-model="plainTextPasteEnabled" />
    </div>
  </div>
</template>

<script setup lang="ts">
import {
  onBeforeUnmount,
  onMounted,
  shallowRef,
  watch,
  provide,
  computed,
  ref,
} from "vue";
import { Extension, getSchema } from "@tiptap/core";
import { Plugin, PluginKey } from "@tiptap/pm/state";
import { Editor, EditorContent } from "@tiptap/vue-3";
import { getDefaultExtensions } from "../WeixueEditor/index";
import {
  portableTextToTiptap,
  tiptapToPortableText,
} from "../WeixueEditor/utils/transformer";
import {
  isPortableTextStringInput,
  normalizePortableTextContent,
  type PortableTextContentInput,
} from "../WeixueEditor/utils/portableTextContent";
import { extractAllMarkers } from "../WeixueEditor/utils/extractor";
import {
  DEFAULT_EDITOR_TOOLS,
  resolveEditorTools,
  type DefaultEditorTool,
  type EnabledEditorTool,
  type EditorTool,
} from "../WeixueEditor/utils/editorTools";
import ToolbarContainer from "../WeixueEditor/toolbar/ToolbarContainer.vue";
import PlainTextPasteSwitch from "./components/PlainTextPasteSwitch.vue";
import {
  canInsertParagraphBlocks,
  createPlainTextPasteContent,
  usePlainTextPasteEnabled,
} from "./utils/plainTextPaste";
import TableOverlay from "./toolbar/TableOverlay.vue";
import BlockMenu from "./toolbar/BlockMenu.vue";
import FormatBubbleMenu from "./toolbar/FormatBubbleMenu.vue";
import { getGlobalConfig } from "./globalConfig";
import type { EditorMediaUploadHandler } from "./utils/imageUpload";
import { getEditorOriginContentCharacterCount } from "./render/getEditorOriginContent";
import type {
  DropdownBlankClickPayload,
  DropdownBlanks,
} from "./extensions/types/dropdownBlank";
import { editorHasDropdownBlank } from "./extensions/types/dropdownBlank";
import type { NormalBlankClickPayload } from "./extensions/types/normalBlank";
import {
  canInsertQuestionSequenceVariant,
  createQuestionSequenceCounts,
  DEFAULT_QUESTION_SEQUENCE_LIMITS,
  getQuestionSequenceTotalCount,
  QUESTION_SEQUENCE_VARIANTS,
  type QuestionSequenceCounts,
  type QuestionSequenceLimit,
  type QuestionSequenceSource,
  type QuestionSequenceVariant,
} from "./utils/questionSequence";
import {
  createPluginHost,
  getPluginsSignature,
  type PluginHost,
  type PluginPublicRegistry,
  type WeixueEditorPluginInput,
  type WeixuePluginError,
  type WeixueToolbarContext,
} from "./plugin";
import { createCorePlugin } from "./plugin/corePlugin";
import { SelectionAnchorManager } from "./plugin/selectionAnchor";

interface Props {
  modelValue?: PortableTextContentInput; // 兼容旧字符串数据，组件内部统一转 Portable Text 数组
  // 默认保留的工具，不传时等于 DEFAULT_EDITOR_TOOLS
  defaultTools?: readonly DefaultEditorTool[];
  // 其余可选工具（默认保留之外的全部工具），默认不开启
  enabledTools?: readonly EnabledEditorTool[];
  placeholder?: string;
  showLabel?: boolean;
  uploadHandler?: EditorMediaUploadHandler;
  uploadApi?: string;
  uploadPath?: string;
  audioUploadPath?: string;
  videoUploadPath?: string;
  modelUpdateDelay?: number;
  markersUpdateDelay?: number;
  showCharacterCount?: boolean;
  /**
   * 编辑器唯一标识。
   * 传入后“无格式粘贴”开关状态按该 id 独立缓存（缓存 key = 特殊标识 + editorId），
   * 使不同编辑器实例的开关互不影响；不传时回退到共享的兜底缓存 key。
   */
  editorId?: string;
  // 左下角“无格式粘贴”开关，状态写入本地缓存（传 editorId 时按实例独立缓存，否则多实例共享）
  showPlainTextPasteSwitch?: boolean;
  maxCharacterCount?: number | null;
  enforceMaxCharacterCount?: boolean;
  dropdownBlanks?: DropdownBlanks;
  questionSequence?: QuestionSequenceSource;
  questionSequenceLimit?: QuestionSequenceLimit;
  questionSequenceCount?: () => number;
  questionSequenceCounts?: () => QuestionSequenceCounts;
  plugins?: readonly WeixueEditorPluginInput[];
  normalBlankStartIndex?: number;
}

// 使用 withDefaults 确保即便父组件不传，也有正确的初始值
const props = withDefaults(defineProps<Props>(), {
  modelValue: () => [],
  defaultTools: () => [...DEFAULT_EDITOR_TOOLS],
  enabledTools: () => [],
  placeholder: "请输入内容...",
  showLabel: false, // 默认不显示文字
  modelUpdateDelay: 120,
  markersUpdateDelay: 250,
  showCharacterCount: true,
  showPlainTextPasteSwitch: true,
  maxCharacterCount: null,
  enforceMaxCharacterCount: true,
  dropdownBlanks: () => ({}),
  questionSequence: () => ({}),
  questionSequenceLimit: () => ({ ...DEFAULT_QUESTION_SEQUENCE_LIMITS }),
  plugins: () => [],
  normalBlankStartIndex: 0,
});

const slots = defineSlots<{
  toolbar?: (props: WeixueToolbarContext) => any;
  "toolbar-prepend"?: (props: WeixueToolbarContext) => any;
  "toolbar-append"?: (props: WeixueToolbarContext) => any;
}>();

// 工具栏最终工具集：默认保留工具 + enabledTools，去重后按传入顺序排列
const resolvedEditorTools = computed<string[]>(() =>
  resolveEditorTools(props.defaultTools, props.enabledTools),
);

// 获取全局配置
const globalConfig = getGlobalConfig();

// 合并配置：props 优先级高于全局配置
const mergedUploadHandler = computed(
  () => props.uploadHandler || globalConfig.uploadHandler
);
const mergedUploadApi = computed(
  () => props.uploadApi || globalConfig.uploadApi
);
const mergedUploadPath = computed(
  () => props.uploadPath || globalConfig.uploadPath
);
const mergedAudioUploadPath = computed(
  () => props.audioUploadPath || globalConfig.audioUploadPath || mergedUploadPath.value
);
const mergedVideoUploadPath = computed(
  () => props.videoUploadPath || globalConfig.videoUploadPath || mergedUploadPath.value
);

const emit = defineEmits([
  "update:modelValue",
  "update:markers",
  "click-node",
  "plugins-ready",
  "plugin-event",
  "plugin-error",
]);

const editor = shallowRef<Editor | null>(null);
const pluginHost = shallowRef<PluginHost | null>(null);
const isPluginReady = ref(false);
const runtimeVersion = ref(0);
let selectionAnchors = new SelectionAnchorManager();
let editorGeneration = 0;
let componentDisposed = false;
const editorWrapperRef = ref<HTMLElement | null>(null);
const isFullscreen = ref(false);
const flowChartDialogOpener = shallowRef<null | ((payload?: any) => void)>(null);
const normalBlankSequenceRevision = ref(0);
const characterCount = ref(0);
const normalizedMaxCharacterCount = computed(() => {
  if (props.maxCharacterCount === null) return null;

  const value = Number(props.maxCharacterCount);
  return Number.isFinite(value) && value >= 0 ? Math.floor(value) : null;
});
const shouldShowCharacterCount = computed(
  () => props.showCharacterCount && normalizedMaxCharacterCount.value !== null,
);

// 无格式粘贴：按 editorId 独立缓存（未传 editorId 时回退到共享兜底缓存），可直接 v-model 到开关组件
const plainTextPasteEnabled = usePlainTextPasteEnabled(() => props.editorId);

/**
 * 无格式粘贴处理：优先级高于任何 ProseMirror 插件的 handlePaste，
 * 因此 Markdown / 飞书 / 内部结构化粘贴都会被降级为纯文本插入。
 */
const handlePlainTextPaste = (
  view: any,
  event: ClipboardEvent,
  targetEditor: Editor | null,
) => {
  if (!plainTextPasteEnabled.value || !targetEditor || (targetEditor as any).isDestroyed) {
    return false;
  }

  const data = event.clipboardData;
  if (!data) return false;

  // 剪贴板里的图片文件不属于“格式”，仍然走原有的图片粘贴上传链路
  const hasImageFiles = Array.from(data.files || []).some((file) =>
    file.type.startsWith("image/"),
  );
  if (hasImageFiles) return false;

  const text = data.getData("text/plain");
  if (!text) return false;

  const content = createPlainTextPasteContent(text, {
    allowBlocks: canInsertParagraphBlocks(targetEditor.state),
  });
  if (!content.length) return false;

  event.preventDefault();

  return targetEditor
    .chain()
    .focus()
    .insertContentAt(
      { from: view.state.selection.from, to: view.state.selection.to },
      content,
      { updateSelection: true },
    )
    .run();
};
const isCharacterCountOverLimit = computed(() => {
  const max = normalizedMaxCharacterCount.value;
  return max !== null && characterCount.value > max;
});
const characterCountAriaLabel = computed(() => {
  const max = normalizedMaxCharacterCount.value;
  return max === null
    ? `当前字数 ${characterCount.value}`
    : `当前字数 ${characterCount.value}，上限 ${max}`;
});

const emptyPluginRegistry: PluginPublicRegistry = Object.freeze({
  get: () => undefined,
  has: () => false,
  ids: () => Object.freeze([] as string[]),
});

const toolbarContext = computed<WeixueToolbarContext>(() => {
  runtimeVersion.value;
  const targetEditor = editor.value;
  const targetHost = pluginHost.value;
  const targetAnchors = selectionAnchors;
  const isCurrent = () => isPluginReady.value
    && editor.value === targetEditor
    && pluginHost.value === targetHost
    && selectionAnchors === targetAnchors
    && !!targetEditor
    && !(targetEditor as any).isDestroyed;

  return Object.freeze({
    editor: targetEditor,
    ready: isPluginReady.value && !!targetEditor,
    showLabel: props.showLabel,
    plugins: targetHost?.publicApis || emptyPluginRegistry,
    captureSelection: () => isCurrent() ? targetAnchors.capture(targetEditor) : null,
    restoreSelection: (handle) => isCurrent() && targetAnchors.restore(targetEditor, handle),
    releaseSelection: (handle) => targetAnchors.release(targetEditor, handle),
    insertContent: (content, options) => isCurrent()
      ? targetAnchors.insertContent(targetEditor, content, options)
      : false,
  });
});

provide("toolbarContext", toolbarContext);

const pluginReadinessGuard = Extension.create({
  name: "pluginReadinessGuard",
  addProseMirrorPlugins() {
    return [new Plugin({
      key: new PluginKey("pluginReadinessGuard"),
      filterTransaction: (transaction) => !transaction.docChanged || isPluginReady.value,
    })];
  },
});

let bypassCharacterLimit = false;
const characterLimitExtension = Extension.create({
  name: "characterCountLimit",
  addProseMirrorPlugins() {
    return [
      new Plugin({
        key: new PluginKey("characterCountLimit"),
        filterTransaction: (transaction, state) => {
          if (!transaction.docChanged || bypassCharacterLimit) return true;

          const max = normalizedMaxCharacterCount.value;
          if (max === null || !props.enforceMaxCharacterCount) return true;

          const nextCount = getEditorOriginContentCharacterCount(
            transaction.doc.toJSON(),
            { questionSequence: props.questionSequence, host: pluginHost.value || undefined },
          );
          if (nextCount <= max) return true;

          const currentCount = getEditorOriginContentCharacterCount(
            state.doc.toJSON(),
            { questionSequence: props.questionSequence, host: pluginHost.value || undefined },
          );
          return nextCount <= currentCount;
        },
      }),
    ];
  },
});

const updateCharacterCount = (
  targetEditor = editor.value,
  targetHost = pluginHost.value,
) => {
  if (!targetEditor || (targetEditor as any).isDestroyed) {
    characterCount.value = 0;
    return;
  }

  characterCount.value = getEditorOriginContentCharacterCount(
    targetEditor.getJSON(),
    { questionSequence: props.questionSequence, host: targetHost || undefined },
  );
};

const hasDropdownBlank = () => (editor.value ? editorHasDropdownBlank(editor.value) : false);
const canInsertDropdownBlank = () => !hasDropdownBlank();
const getLocalQuestionSequenceCounts = () => {
  const counts = createQuestionSequenceCounts();
  if (!editor.value) return counts;
  editor.value.state.doc.descendants((node) => {
    if (node.type.name !== "questionSequence") return;
    const variant = node.attrs?.variant as QuestionSequenceVariant;
    if (QUESTION_SEQUENCE_VARIANTS.includes(variant)) counts[variant] += 1;
  });
  return counts;
};
const getQuestionSequenceCounts = () =>
  props.questionSequenceCounts?.() || getLocalQuestionSequenceCounts();
const getQuestionSequenceCount = () =>
  props.questionSequenceCount?.()
  ?? getQuestionSequenceTotalCount(getQuestionSequenceCounts());
const hasQuestionSequence = () => getQuestionSequenceCount() > 0;
const canInsertQuestionSequence = (variant?: QuestionSequenceVariant) => {
  const counts = getQuestionSequenceCounts();
  const totalCount = props.questionSequenceCount?.()
    ?? getQuestionSequenceTotalCount(counts);
  const canInsert = (targetVariant: QuestionSequenceVariant) =>
    canInsertQuestionSequenceVariant(
      targetVariant,
      props.questionSequenceLimit,
      counts,
      totalCount,
    );
  return variant ? canInsert(variant) : QUESTION_SEQUENCE_VARIANTS.some(canInsert);
};

const updateFullscreenState = () => {
  isFullscreen.value = document.fullscreenElement === editorWrapperRef.value;
};

const toggleFullscreen = async () => {
  const wrapper = editorWrapperRef.value;
  if (!wrapper || !document.fullscreenEnabled) return;

  try {
    if (document.fullscreenElement === wrapper) {
      await document.exitFullscreen();
    } else {
      await wrapper.requestFullscreen();
    }
  } catch {
    updateFullscreenState();
  }
};

// 将编辑器实例下发，供所有 ToolbarAction 组件 inject 使用
provide("editor", editor);
provide("pluginHost", pluginHost);
provide("flowChartDialogOpener", flowChartDialogOpener);
provide(
  "normalBlankStartIndex",
  computed(() => Math.max(0, Math.floor(Number(props.normalBlankStartIndex) || 0))),
);
provide("uploadHandler", mergedUploadHandler);
provide("uploadApi", mergedUploadApi);
provide("uploadPath", mergedUploadPath);
provide("audioUploadPath", mergedAudioUploadPath);
provide("videoUploadPath", mergedVideoUploadPath);
provide("fullscreenState", isFullscreen);
provide("toggleFullscreen", toggleFullscreen);
provide("canInsertQuestionSequence", canInsertQuestionSequence);
provide(
  "questionSequenceSource",
  computed(() => ({
    question_start: props.questionSequence?.question_start,
    question_end: props.questionSequence?.question_end,
    paragraph_question: props.questionSequence?.paragraph_question,
  })),
);
// 使用 computed 保证响应式，并向下发所有子组件提供该状态
provide(
  "showLabel",
  computed(() => props.showLabel)
);
// 表格 BubbleMenu 的可见性控制：只有行/列 handle 点击后才为 true
const tableBubbleVisible = ref(false);
const tableRect = ref(null);
provide("tableBubbleVisible", tableBubbleVisible);
provide("tableRect", tableRect);

onMounted(() => {
  document.addEventListener("fullscreenchange", updateFullscreenState);
  updateFullscreenState();
});

const lastEmittedValue = ref("");
const lastEmittedMarkersValue = ref("");
let modelUpdateTimer: ReturnType<typeof setTimeout> | null = null;
let markersUpdateTimer: ReturnType<typeof setTimeout> | null = null;
let pendingModelEditor: Editor | null = null;
let pendingMarkersEditor: Editor | null = null;

const normalizeDelay = (value: number | undefined, fallback: number) => {
  return Number.isFinite(value) ? Math.max(0, Number(value)) : fallback;
};

const clearModelUpdateTimer = () => {
  if (modelUpdateTimer) {
    clearTimeout(modelUpdateTimer);
    modelUpdateTimer = null;
  }
};

const clearMarkersUpdateTimer = () => {
  if (markersUpdateTimer) {
    clearTimeout(markersUpdateTimer);
    markersUpdateTimer = null;
  }
};

const emitModelSnapshot = (
  targetEditor = editor.value,
  targetHost = pluginHost.value,
) => {
  if (!targetEditor || (targetEditor as any).isDestroyed) return;

  let ptJson;
  try {
    ptJson = tiptapToPortableText(targetEditor.getJSON(), {
      host: targetHost || undefined,
    });
  } catch {
    // transformer 已经通过当前 host 报告结构化错误；保持上一次安全 model。
    return;
  }
  const nextJson = JSON.stringify(ptJson);

  if (nextJson === lastEmittedValue.value) return;

  lastEmittedValue.value = nextJson;
  emit("update:modelValue", ptJson);
};

const emitMarkersSnapshot = (
  targetEditor = editor.value,
  targetHost = pluginHost.value,
) => {
  if (!targetEditor || (targetEditor as any).isDestroyed) return;

  const markers = extractAllMarkers(targetEditor, { host: targetHost || undefined });
  const nextJson = JSON.stringify(markers);

  if (nextJson === lastEmittedMarkersValue.value) return;

  lastEmittedMarkersValue.value = nextJson;
  emit("update:markers", markers);
};

const scheduleModelSnapshot = (targetEditor: Editor) => {
  pendingModelEditor = targetEditor;
  clearModelUpdateTimer();

  const delay = normalizeDelay(props.modelUpdateDelay, 120);
  if (delay === 0) {
    emitModelSnapshot(pendingModelEditor);
    pendingModelEditor = null;
    return;
  }

  modelUpdateTimer = setTimeout(() => {
    modelUpdateTimer = null;
    emitModelSnapshot(pendingModelEditor);
    pendingModelEditor = null;
  }, delay);
};

const scheduleMarkersSnapshot = (targetEditor: Editor) => {
  pendingMarkersEditor = targetEditor;
  clearMarkersUpdateTimer();

  const delay = normalizeDelay(props.markersUpdateDelay, 250);
  if (delay === 0) {
    emitMarkersSnapshot(pendingMarkersEditor);
    pendingMarkersEditor = null;
    return;
  }

  markersUpdateTimer = setTimeout(() => {
    markersUpdateTimer = null;
    emitMarkersSnapshot(pendingMarkersEditor);
    pendingMarkersEditor = null;
  }, delay);
};

const flushPendingEditorOutput = () => {
  const modelTarget = pendingModelEditor || editor.value;
  const markersTarget = pendingMarkersEditor || editor.value;

  clearModelUpdateTimer();
  clearMarkersUpdateTimer();

  if (modelTarget) emitModelSnapshot(modelTarget);
  if (markersTarget) emitMarkersSnapshot(markersTarget);

  pendingModelEditor = null;
  pendingMarkersEditor = null;
};

const emitNormalizedModelIfNeeded = (
  rawValue: Props["modelValue"],
  targetEditor = editor.value,
) => {
  if (!isPortableTextStringInput(rawValue)) return;
  emitModelSnapshot(targetEditor);
};

/**
 * 初始化编辑器
 */
const reportPluginError = (error: WeixuePluginError) => emit("plugin-error", error);

const initEditor = async (
  sourceValue: Props["modelValue"] = props.modelValue,
  restoreSelection?: { from: number; to: number },
) => {
  const generation = ++editorGeneration;
  isPluginReady.value = false;
  runtimeVersion.value += 1;

  let nextHost: PluginHost | null = null;
  let nextEditor: Editor | null = null;
  try {
    const coreExtensions = getDefaultExtensions({
      placeholder: props.placeholder,
      enabledTools: resolvedEditorTools.value,
      getEnabledTools: () => resolvedEditorTools.value,
      uploadHandler: mergedUploadHandler.value,
      uploadApi: mergedUploadApi.value,
      uploadPath: mergedUploadPath.value,
      audioUploadPath: mergedAudioUploadPath.value,
      videoUploadPath: mergedVideoUploadPath.value,
      getDropdownBlanks: () => props.dropdownBlanks || {},
      onDropdownBlankClick: (payload: DropdownBlankClickPayload) => emit("click-node", payload),
      onNormalBlankClick: (payload: NormalBlankClickPayload) => emit("click-node", payload),
      getNormalBlankStartIndex: () => props.normalBlankStartIndex,
      getNormalBlankSequenceRevision: () => normalBlankSequenceRevision.value,
      questionSequenceLimit: props.questionSequenceLimit,
      getQuestionSequenceCount,
      getQuestionSequenceCounts,
      getKeyedTypes: () => [...(nextHost?.keyedTypes || [])],
      getPluginHost: () => nextHost || undefined,
    });
    nextHost = await createPluginHost(
      [createCorePlugin(coreExtensions), ...(props.plugins || [])],
      {
        onEvent: (event) => emit("plugin-event", event),
        onError: reportPluginError,
      },
    );
    if (componentDisposed || generation !== editorGeneration) {
      await nextHost.destroy();
      return;
    }

    nextHost.setAvailableNodeTypes(Object.keys(getSchema(nextHost.extensions.filter(extension => ['extension','node','mark'].includes(extension.type))).nodes));
    const nextAnchors = new SelectionAnchorManager();
    const initialModelValue = sourceValue;
    const initialContent = normalizePortableTextContent(sourceValue);
    nextEditor = new Editor({
      extensions: [
        ...nextHost.extensions,
        nextAnchors.extension,
        pluginReadinessGuard,
        characterLimitExtension,
      ],
      content: portableTextToTiptap(initialContent, { host: nextHost }),
      // editorProps 属于 view 级 props，优先于所有插件的 handlePaste
      editorProps: {
        handlePaste: (view, event) =>
          handlePlainTextPaste(view, event as ClipboardEvent, nextEditor),
      },

      onUpdate: ({ editor }: any) => {
        normalBlankSequenceRevision.value += 1;
        updateCharacterCount(editor);
        scheduleModelSnapshot(editor);
        scheduleMarkersSnapshot(editor);
      },

      onCreate: ({ editor }: any) => {
        updateCharacterCount(editor, nextHost);
        if (isPortableTextStringInput(initialModelValue)) {
          emitModelSnapshot(editor, nextHost);
        }
        emitMarkersSnapshot(editor, nextHost);
      },

      onBlur: () => {
        flushPendingEditorOutput();
      },
    });

    if (componentDisposed || generation !== editorGeneration) {
      nextEditor.destroy();
      await nextHost.destroy();
      return;
    }

    const previousEditor = editor.value;
    const previousHost = pluginHost.value;
    if (previousEditor) {
      selectionAnchors.clear(previousEditor);
      previousEditor.destroy();
    }
    if (previousHost) void previousHost.destroy();

    selectionAnchors = nextAnchors;
    pluginHost.value = nextHost;
    editor.value = nextEditor;
    isPluginReady.value = true;
    runtimeVersion.value += 1;

    if (restoreSelection) {
      const max = nextEditor.state.doc.content.size;
      const from = Math.max(0, Math.min(restoreSelection.from, max));
      const to = Math.max(from, Math.min(restoreSelection.to, max));
      try {
        nextEditor.commands.setTextSelection({ from, to });
      } catch {
        // 内容迁移后旧选区可能不可恢复，文档内容仍可安全使用。
      }
    }

    emit("plugins-ready", {
      pluginIds: nextHost.pluginIds.filter((id) => id !== "weixue.core"),
    });
  } catch (cause: any) {
    if (nextEditor && !(nextEditor as any).isDestroyed) nextEditor.destroy();
    if (nextHost) await nextHost.destroy();
    if (!cause?.pluginError) {
      reportPluginError({
        pluginId: "weixue.core",
        phase: "runtime",
        code: "EDITOR_INITIALIZATION_FAILED",
        fatal: true,
        message: cause?.message || "编辑器插件运行时初始化失败",
        cause,
      });
    }
    if (editor.value && !(editor.value as any).isDestroyed) isPluginReady.value = true;
    runtimeVersion.value += 1;
  }
};

const rebuildEditorForPlugins = async () => {
  const currentEditor = editor.value;
  const currentHost = pluginHost.value;
  if (!currentEditor || !currentHost) {
    await initEditor(props.modelValue);
    return;
  }

  flushPendingEditorOutput();
  const content = tiptapToPortableText(currentEditor.getJSON(), { host: currentHost });
  const selection = {
    from: currentEditor.state.selection.from,
    to: currentEditor.state.selection.to,
  };
  await initEditor(content, selection);
};

void initEditor();

/**
 * 外部数据更新驱动
 */
watch(
  () => props.modelValue,
  (nextValue: Props["modelValue"]) => {
    if (!editor.value) return;

    // 1. 重点：如果编辑器当前正处于焦点（用户正在输入），跳过外部更新。
    // 这能有效防止因 Vue 响应式“回波”导致的 content 重置及光标跳转。
    if (editor.value.isFocused) return;

    // 2. 兜底处理 null/undefined/旧字符串的情况
    const safeNextValue = normalizePortableTextContent(nextValue);
    const nextJson = JSON.stringify(safeNextValue);

    // 3. 检查是否与最后一次发出的内容一致（处理 random keys 导致的误判）
    if (nextJson === lastEmittedValue.value) return;

    // 4. 只有当外部真的传入了新内容时，才执行重置光标的操作
    bypassCharacterLimit = true;
    try {
      editor.value.commands.setContent(
        portableTextToTiptap(safeNextValue, {
          host: pluginHost.value || undefined,
        }),
        false
      );
    } finally {
      bypassCharacterLimit = false;
    }
    normalBlankSequenceRevision.value += 1;
    updateCharacterCount(editor.value);
    emitNormalizedModelIfNeeded(nextValue, editor.value);
  },
  { deep: true }
);

watch(
  () => getPluginsSignature(props.plugins || []),
  () => void rebuildEditorForPlugins(),
);

watch(
  () => [
    props.questionSequence?.question_start,
    props.questionSequence?.question_end,
    props.questionSequence?.paragraph_question,
  ],
  () => updateCharacterCount(),
);

onBeforeUnmount(() => {
  componentDisposed = true;
  editorGeneration += 1;
  document.removeEventListener("fullscreenchange", updateFullscreenState);
  if (document.fullscreenElement === editorWrapperRef.value) {
    void document.exitFullscreen().catch(() => undefined);
  }
  if (editor.value) {
    flushPendingEditorOutput();
    selectionAnchors.clear(editor.value);
    editor.value.destroy();
  }
  if (pluginHost.value) void pluginHost.value.destroy();
});

defineExpose({
  getEditor: () => editor.value,
  flush: flushPendingEditorOutput,
  refreshMarkers: () => (editor.value
    ? extractAllMarkers(editor.value, { host: pluginHost.value || undefined })
    : null),
  isReady: () => isPluginReady.value,
  getPluginApi: <T = unknown>(pluginId: string) => pluginHost.value?.getPluginApi<T>(pluginId),
  captureSelection: () => selectionAnchors.capture(editor.value),
  restoreSelection: (handle: any) => selectionAnchors.restore(editor.value, handle),
  releaseSelection: (handle: any) => selectionAnchors.release(editor.value, handle),
  releaseSelections: () => selectionAnchors.clear(editor.value),
  insertContent: (content: any, options?: any) => isPluginReady.value
    ? selectionAnchors.insertContent(editor.value, content, options)
    : false,
  hasDropdownBlank,
  canInsertDropdownBlank,
  hasQuestionSequence,
  canInsertQuestionSequence,
});

const hasTool = (name: EditorTool) => resolvedEditorTools.value.includes(name);
</script>

<style lang="scss">
.WXE-editor-wrapper {
  line-height: 1.4;
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  background: #fff;
  display: flex;
  flex-direction: column;

  &:fullscreen {
    width: 100vw;
    height: 100vh;
    max-height: 100vh;
    border-radius: 0;
    overflow: auto;
  }

  .WXE-editor-container {
    padding: 20px;
    min-height: 300px;
    cursor: text;

    /* 🎯 关键：ProseMirror 编辑器容器样式 */
    .ProseMirror {
      outline: none;
      min-height: 260px;

      p {
        // margin-bottom: 1em;
      }

      /* 🚀 列表样式修复：防止贴边 */
      ul, ol {
        padding-left: 1.5em;
        margin: 0.5em 0;
      }
      
      ul {
        list-style-type: disc;
      }

      li {
        list-style-type: disc;
      }
      
      ol {
        list-style-type: decimal;
      }

      li > p {
        margin-top: 0.25em;
        margin-bottom: 0.25em;
      }
      
      /* 🚀 分割线样式修复 */
      hr {
        border: none;
        border-top: 2px solid #e2e8f0;
        margin: 2em 0;
      }

      /* 🚀 任务列表样式修复 */
      ul[data-type="taskList"] {
        list-style: none;
        padding-left: 0.2em;
      }

      ul[data-type="taskList"] li {
        display: flex;
        align-items: flex-start;
        margin-bottom: 0.5em;
      }

      ul[data-type="taskList"] li > label {
        flex: 0 0 auto;
        margin-right: 0.5em;
        margin-top: 0.1em;
        user-select: none;
      }

      ul[data-type="taskList"] li > div {
        flex: 1 1 auto;
      }

      ul[data-type="taskList"] input[type="checkbox"] {
        cursor: pointer;
      }

      /* 🚀 引用和代码块样式修复 */
      blockquote {
        border-left: 4px solid #cbd5e1;
        padding-left: 1em;
        margin: 1em 0;
        color: #475569;
      }

      pre {
        background: #f1f5f9;
        color: #334155;
        padding: 0.75em 1em;
        border-radius: 6px;
        margin: 1em 0;
        font-family: monospace;
        overflow-x: auto;
        
        code {
          color: inherit;
          padding: 0;
          background: none;
          font-size: 0.9em;
        }
      }

      /* 🚀 Placeholder 样式实现 */
      /* 当第一个段落为空且具有 is-editor-empty 类时，显示 data-placeholder 的内容 */
      p.is-editor-empty:first-child:not([data-paragraph-number])::before {
        content: attr(data-placeholder);
        float: left;
        color: #adb5bd; /* 经典的灰色提示文字 */
        pointer-events: none;
        height: 0;
        font-style: normal;
      }

      .blank-node-inline {
        display: inline-block;
        vertical-align: middle;
      }

      .WXE-content-option-mark,
      .WXE-content-option-line,
      .WXE-content-option-tag {
        --wxe-copt-hover-bg: rgba(219, 234, 254, 0.5);
        --wxe-copt-line: #60a5fa;
        --wxe-copt-line-size: 2px;
        --wxe-copt-lane-offset: 0px;
        --wxe-copt-track-space: 5px;
        cursor: pointer;
      }

      .WXE-content-option-tags {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        margin: 0 10px;
        line-height: 1;
        vertical-align: middle;
        white-space: nowrap;
      }

      .WXE-content-option-tag {
        display: inline-flex;
        align-items: center;
        justify-content: space-between;
        gap: 7px;
        max-width: 220px;
        height: 24px;
        padding: 0 8px;
        border: 1px solid var(--wxe-copt-tag-border);
        border-radius: 6px;
        background-color: var(--wxe-copt-tag-bg);
        color: var(--wxe-copt-tag-text);
        box-shadow: 0 1px 2px rgba(15, 23, 42, 0.06);
        user-select: none;
        transition: background-color 0.15s ease, box-shadow 0.15s ease, transform 0.15s ease;
      }

      .WXE-content-option-tag:hover {
        box-shadow: 0 4px 12px rgba(15, 23, 42, 0.12);
        transform: translateY(-1px);
      }

      .WXE-content-option-tag-text {
        display: inline-flex;
        align-items: center;
        height: 100%;
        min-width: 0;
        overflow: hidden;
        font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
        font-size: 12px;
        font-weight: 800;
        line-height: 1;
        text-overflow: ellipsis;
        white-space: nowrap;
      }

      .WXE-content-option-tag-remove {
        display: inline-flex;
        flex: 0 0 16px;
        align-items: center;
        justify-content: center;
        width: 14px;
        height: 14px;
        font-family: Arial, sans-serif;
        font-size: 15px;
        font-weight: 400;
        line-height: 1;
        opacity: 0.82;
      }

      .WXE-content-option-line {
        display: inline-block;
        position: relative;
        padding-bottom: var(--wxe-copt-track-space);
        line-height: inherit;
        vertical-align: baseline;
        border-radius: 2px;
        background-image: linear-gradient(var(--wxe-copt-line), var(--wxe-copt-line));
        background-repeat: no-repeat;
        background-size: 100% var(--wxe-copt-line-size);
        background-position: 0 calc(100% - var(--wxe-copt-lane-offset) - var(--wxe-copt-line-size));
        box-decoration-break: clone;
        -webkit-box-decoration-break: clone;
        transition: background-color 0.15s ease;
      }

      .WXE-content-option-line.is-right {
        font-weight: 700;
      }

      .WXE-content-option-mark:hover,
      .WXE-content-option-tag:hover {
        background-color: var(--wxe-copt-hover-bg) !important;
      }
    }
  }

  .WXE-editor-content-wrapper {
    position: relative;
    flex: 1;
    min-width: 0;

    &.has-character-count .WXE-editor-container {
      padding-bottom: 52px;
    }
  }

  // “无格式粘贴”开关固定在编辑器底部的独立区域（常规文档流），不覆盖编辑内容
  .WXE-plain-paste-switch-bar {
    flex: 0 0 auto;
    display: flex;
    align-items: center;
    padding: 6px 20px;
    border-top: 1px solid #e2e8f0;
    background: #fff;
    border-radius: 0 0 8px 8px;
  }

  .WXE-character-count {
    position: absolute;
    right: 20px;
    bottom: 16px;
    z-index: 2;
    padding: 2px 6px;
    border-radius: 4px;
    background: rgba(255, 255, 255, 0.92);
    color: #64748b;
    font-size: 14px;
    font-variant-numeric: tabular-nums;
    line-height: 20px;
    pointer-events: none;
    user-select: none;

    &.is-over-limit {
      color: #ef4444;
      font-weight: 600;
    }
  }

  .WXE-bubble-menu {
    display: flex;
    background-color: #1e293b; /* 深色背景 */
    padding: 4px;
    border-radius: 8px;
    box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);

    .WXE-bubble-btn {
      background: transparent;
      border: none;
      color: #f8fafc;
      font-size: 13px;
      padding: 6px 12px;
      cursor: pointer;
      border-radius: 4px;
      font-weight: 500;

      &:hover {
        background-color: #334155;
      }
    }
  }

  /* 确保编辑器里的高亮本身有颜色（如果不生效的话） */
  mark.toefl-highlight {
    background-color: #fef08a; /* 经典的荧光黄 */
    border-bottom: 2px solid #eab308;
    border-radius: 2px;
    padding: 0 2px;
    cursor: pointer;
  }
}

/* ========== 表格全局样式（不能用 scoped，Tiptap 原生渲染不受 scoped 影响）===== */
/* 用 .ProseMirror table 选择器，不依赖 HTMLAttributes class 是否注入 */
// .ProseMirror table {
//   border-collapse: collapse;
//   table-layout: fixed;
//   width: 100%;
//   margin: 1rem 0;
//   overflow: hidden;
// }

// .ProseMirror table th,
// .ProseMirror table td {
//   min-width: 60px;
//   border: 1.5px solid #cbd5e1;
//   padding: 8px 12px;
//   vertical-align: top;
//   box-sizing: border-box;
//   position: relative;

//   p { margin: 0; }
// }

// .ProseMirror table th {
//   font-weight: 600;
//   text-align: left;
//   background-color: #f1f5f9;
//   color: #475569;
// }

// /* 单元格选中（Tiptap 内置类名） */
// .ProseMirror .selectedCell {
//   background-color: rgba(124, 58, 237, 0.08) !important;
//   outline: 2px solid #7c3aed;
//   outline-offset: -2px;
// }

// /* 列宽拖拽手柄 */
// .ProseMirror .column-resize-handle {
//   position: absolute;
//   right: -2px;
//   top: 0;
//   bottom: 0;
//   width: 3px;
//   background-color: #7c3aed;
//   border-radius: 2px;
//   pointer-events: none;
// }

// /* 列宽拖拽时光标 */
// .tableWrapper { overflow-x: auto; }
// .resize-cursor { cursor: col-resize; }

/* NewEditor.vue - 全局样式 */
.ProseMirror {
  table {
    border-collapse: collapse;
    table-layout: fixed;
    width: 100%;
    margin: 1.5rem 0;
    border: 1px solid #dee0e3;

    td,
    th {
      min-width: 1em;
      border: 1px solid #dee0e3;
      padding: 8px 12px;
      vertical-align: top;
      box-sizing: border-box;
      position: relative;
      color: #1f2329;
      line-height: 1.5;

      /* 解决单元格内段落间距 */
      > p {
        margin: 0;
      }
    }

    th {
      background-color: #f5f6f7;
      font-weight: 500;
      color: #1f2329;
    }

    /* 🚀 飞书同款：选中单元格的蓝色半透明遮罩与边框反馈 */
    .selectedCell {
      background-color: rgba(20, 86, 240, 0.12) !important;
      outline: 1.5px solid #1456f0;
      outline-offset: -1px;
    }

    /* 🚀 飞书同款：列宽拖拽手柄 */
    .column-resize-handle {
      position: absolute;
      right: -1px;
      top: 0;
      bottom: 0;
      width: 2px;
      background-color: #1456f0;
    }
  }
}
</style>
