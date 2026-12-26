<template>
  <div
    class="WXE-virtual-editor-wrapper"
    :style="{ '--wxe-paragraph-number-virtual-gutter': paragraphNumberGutterWidth(flattenChunks()) }"
    :class="{
      'has-character-count': shouldShowCharacterCount,
      'has-plain-paste-switch': showPlainTextPasteSwitch,
    }"
  >
    <div
      ref="scrollContainer"
      class="WXE-virtual-editor-scroll"
      :style="{ height: formattedVirtualHeight }"
      @scroll="handleScroll"
    >
      <div
        class="WXE-virtual-editor-spacer"
        :style="{ height: `${virtualWindow.totalHeight}px` }"
      >
        <div
          class="WXE-virtual-editor-items"
          :style="{ transform: `translateY(${virtualWindow.offsetTop}px)` }"
        >
          <section
            v-for="chunk in virtualWindow.items"
            :key="chunk.key"
            :ref="(element) => setChunkElement(chunk.index, element)"
            class="WXE-virtual-editor-chunk"
            :class="{ 'is-active': chunk.index === activeChunkIndex }"
            :data-chunk-index="chunk.index"
          >
            <!-- 工具枚举透传给 NewEditor，由它合并 defaultTools + enabledTools -->
            <NewEditor
              v-if="chunk.index === activeChunkIndex"
              :ref="setActiveEditorRef"
              :model-value="chunk.blocks"
              :default-tools="defaultTools"
              :enabled-tools="enabledTools"
              :placeholder="placeholder"
              :show-label="showLabel"
              :upload-handler="uploadHandler"
              :upload-api="uploadApi"
              :upload-path="uploadPath"
              :audio-upload-path="audioUploadPath"
              :video-upload-path="videoUploadPath"
              :dropdown-blanks="dropdownBlanks"
              :question-sequence="questionSequence"
              :question-sequence-limit="questionSequenceLimit"
              :question-sequence-count="getQuestionSequenceCount"
              :question-sequence-counts="getQuestionSequenceCounts"
              :model-update-delay="modelUpdateDelay"
              :markers-update-delay="markersUpdateDelay"
              :editor-id="editorId"
              :normal-blank-start-index="getChunkNormalBlankStartIndex(chunk.index)"
              :show-character-count="false"
              :show-plain-text-paste-switch="false"
              :max-character-count="activeChunkCharacterLimit"
              :enforce-max-character-count="enforceMaxCharacterCount"
              :plugins="plugins"
              @update:modelValue="(value) => handleChunkModelUpdate(chunk.index, chunk.key, value)"
              @update:markers="() => emitMarkersFromContent(flattenChunks())"
              @click-node="(event) => emit('click-node', event)"
              @plugins-ready="(event) => emit('plugins-ready', event)"
              @plugin-event="(event) => emit('plugin-event', event)"
              @plugin-error="(event) => emit('plugin-error', event)"
            >
              <template v-if="slots.toolbar" #toolbar="context">
                <slot name="toolbar" v-bind="context" />
              </template>
              <template v-if="slots['toolbar-prepend']" #toolbar-prepend="context">
                <slot name="toolbar-prepend" v-bind="context" />
              </template>
              <template v-if="slots['toolbar-append']" #toolbar-append="context">
                <slot name="toolbar-append" v-bind="context" />
              </template>
            </NewEditor>

            <div
              v-else
              class="WXE-virtual-editor-render-chunk"
              @click="activateChunk(chunk.index)"
            >
              <WeixueRenderVue
                :model-value="chunk.blocks"
                :dropdown-blanks="dropdownBlanks"
                :question-sequence="questionSequence"
                :plugins="plugins"
                :normal-blank-start-index="getChunkNormalBlankStartIndex(chunk.index)"
              />
            </div>
          </section>
        </div>
      </div>
    </div>
    <!-- 开关固定在编辑器底部独立区域，不随内容滚动、不覆盖编辑区文本 -->
    <div v-if="showPlainTextPasteSwitch" class="WXE-plain-paste-switch-bar">
      <PlainTextPasteSwitch v-model="plainTextPasteEnabled" />
    </div>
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
</template>

<script setup lang="ts">
import {
  computed,
  nextTick,
  onBeforeUnmount,
  onMounted,
  ref,
  watch,
} from "vue";
import NewEditor from "./NewEditor.vue";
import { paragraphNumberGutterWidth } from './utils/paragraphNumber';
import PlainTextPasteSwitch from "./components/PlainTextPasteSwitch.vue";
import { usePlainTextPasteEnabled } from "./utils/plainTextPaste";
import { WeixueRenderVue } from "./render";
import type { EditorMediaUploadHandler } from "./utils/imageUpload";
import {
  isPortableTextStringInput,
  normalizePortableTextContent,
  type PortableTextContentInput,
} from "./utils/portableTextContent";
import { getEditorOriginContentCharacterCount } from "./render/getEditorOriginContent";
import { getContentOptionGroups, normalizeContentOptionBlock } from "./extensions/types/contentOption";
import type { DropdownBlanks } from "./extensions/types/dropdownBlank";
import { normalizeImageBlankRegions } from "./utils/imageBlank";
import { applyPluginMarkerExtractors } from "./utils/extractor";
import { countPortableTextNumberedNormalBlanks } from "./utils/normalBlankSequence";
import {
  canInsertQuestionSequenceVariant,
  createQuestionSequenceCounts,
  DEFAULT_QUESTION_SEQUENCE_LIMITS,
  getQuestionSequenceTotalCount,
  normalizeQuestionSequenceVariant,
  QUESTION_SEQUENCE_VARIANTS,
  type QuestionSequenceCounts,
  type QuestionSequenceLimit,
  type QuestionSequenceSource,
  type QuestionSequenceVariant,
} from "./utils/questionSequence";
import {
  DEFAULT_EDITOR_TOOLS,
  type DefaultEditorTool,
  type EnabledEditorTool,
} from "./utils/editorTools";
import type { WeixueEditorPluginInput, WeixueToolbarContext } from "./plugin";
import { createPluginHostSync, getPluginsSignature } from "./plugin";

interface Props {
  modelValue?: PortableTextContentInput;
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
  chunkSize?: number;
  overscan?: number;
  virtualHeight?: number | string;
  estimatedChunkHeight?: number;
  showCharacterCount?: boolean;
  /**
   * 编辑器唯一标识。
   * 传入后“无格式粘贴”开关状态按该 id 独立缓存（缓存 key = 特殊标识 + editorId），
   * 使不同编辑器实例的开关互不影响；不传时回退到共享的兜底缓存 key。
   * 该 id 同时会透传给内部激活块使用的 NewEditor，保证整块编辑与粘贴行为使用同一份开关状态。
   */
  editorId?: string;
  // 左下角“无格式粘贴”开关，状态写入本地缓存（传 editorId 时按实例独立缓存，否则多实例共享）
  showPlainTextPasteSwitch?: boolean;
  maxCharacterCount?: number | null;
  enforceMaxCharacterCount?: boolean;
  dropdownBlanks?: DropdownBlanks;
  questionSequence?: QuestionSequenceSource;
  questionSequenceLimit?: QuestionSequenceLimit;
  plugins?: readonly WeixueEditorPluginInput[];
}

const props = withDefaults(defineProps<Props>(), {
  modelValue: () => [],
  defaultTools: () => [...DEFAULT_EDITOR_TOOLS],
  enabledTools: () => [],
  placeholder: "请输入内容...",
  showLabel: false,
  modelUpdateDelay: 120,
  markersUpdateDelay: 250,
  chunkSize: 80,
  overscan: 2,
  virtualHeight: 720,
  estimatedChunkHeight: 2400,
  showCharacterCount: true,
  showPlainTextPasteSwitch: true,
  maxCharacterCount: null,
  enforceMaxCharacterCount: true,
  dropdownBlanks: () => ({}),
  questionSequence: () => ({}),
  questionSequenceLimit: () => ({ ...DEFAULT_QUESTION_SEQUENCE_LIMITS }),
  plugins: () => [],
});

const slots = defineSlots<{
  toolbar?: (props: WeixueToolbarContext) => any;
  "toolbar-prepend"?: (props: WeixueToolbarContext) => any;
  "toolbar-append"?: (props: WeixueToolbarContext) => any;
}>();

const emit = defineEmits([
  "update:modelValue",
  "update:markers",
  "click-node",
  "plugins-ready",
  "plugin-event",
  "plugin-error",
]);

const scrollContainer = ref<HTMLElement | null>(null);
const activeEditorRef = ref<any>(null);
const chunkBlocks = ref<any[][]>([]);
const chunkKeys = ref<string[]>([]);
const chunkHeights = ref<number[]>([]);
const activeChunkIndex = ref(0);
const scrollTop = ref(0);
const viewportHeight = ref(0);
const visibleChunkElements = new Map<number, Element>();

let resizeObserver: ResizeObserver | null = null;
let measureFrame = 0;
let lastEmittedValue = "";
let lastEmittedMarkers = "";

const normalizedChunkSize = computed(() => Math.max(1, Number(props.chunkSize) || 80));
const normalizedOverscan = computed(() => Math.max(0, Number(props.overscan) || 0));
const formattedVirtualHeight = computed(() =>
  typeof props.virtualHeight === "number" ? `${props.virtualHeight}px` : props.virtualHeight
);
const pluginSignature = computed(() => getPluginsSignature(props.plugins || []));
const pluginHost = computed(() => {
  pluginSignature.value;
  return createPluginHostSync(props.plugins || [], {
    onError: (error) => emit("plugin-error", error),
  });
});

const safeModelValue = (value: Props["modelValue"]) =>
  normalizePortableTextContent(value);

const getBlockKey = (block: any, fallback: number) => {
  return block?._key || block?.id || `${fallback}`;
};

const buildChunkState = (content: any[]) => {
  const safeContent = safeModelValue(content);
  const size = normalizedChunkSize.value;
  const nextBlocks: any[][] = [];
  const nextKeys: string[] = [];

  if (!safeContent.length) {
    nextBlocks.push([]);
    nextKeys.push("empty");
    return { blocks: nextBlocks, keys: nextKeys };
  }

  for (let start = 0; start < safeContent.length; start += size) {
    const blocks = safeContent.slice(start, start + size);
    const firstKey = getBlockKey(blocks[0], start);
    nextBlocks.push(blocks);
    nextKeys.push(`${start}-${firstKey}`);
  }

  return { blocks: nextBlocks, keys: nextKeys };
};

const rebuildChunks = (content: any[]) => {
  const next = buildChunkState(content);
  chunkBlocks.value = next.blocks;
  chunkKeys.value = next.keys;
  chunkHeights.value = [];
  activeChunkIndex.value = Math.min(activeChunkIndex.value, Math.max(0, next.blocks.length - 1));
  scheduleMeasure();
};

const flattenChunks = () => {
  return chunkBlocks.value.flat().filter(Boolean);
};

const getChunkNormalBlankStartIndex = (chunkIndex: number) =>
  countPortableTextNumberedNormalBlanks(
    chunkBlocks.value.slice(0, Math.max(0, chunkIndex)).flat(),
  );

const characterCount = computed(() =>
  getEditorOriginContentCharacterCount(flattenChunks(), {
    questionSequence: props.questionSequence,
    host: pluginHost.value,
  }),
);
const normalizedMaxCharacterCount = computed(() => {
  if (props.maxCharacterCount === null) return null;

  const value = Number(props.maxCharacterCount);
  return Number.isFinite(value) && value >= 0 ? Math.floor(value) : null;
});
const shouldShowCharacterCount = computed(
  () => props.showCharacterCount && normalizedMaxCharacterCount.value !== null,
);

// 无格式粘贴：按 editorId 独立缓存（未传 editorId 时回退到共享兜底缓存）
const plainTextPasteEnabled = usePlainTextPasteEnabled(() => props.editorId);
const activeChunkCharacterLimit = computed(() => {
  const max = normalizedMaxCharacterCount.value;
  if (max === null) return null;

  const otherBlocks = chunkBlocks.value.flatMap((blocks, index) =>
    index === activeChunkIndex.value ? [] : blocks,
  );
  const otherCharacterCount = getEditorOriginContentCharacterCount(otherBlocks, {
    questionSequence: props.questionSequence,
    host: pluginHost.value,
  });
  return Math.max(0, max - otherCharacterCount);
});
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

const getChunkHeight = (index: number) => {
  if (chunkHeights.value[index]) return chunkHeights.value[index];
  if (!chunkBlocks.value[index]?.length) return Math.min(props.estimatedChunkHeight, 360);
  return props.estimatedChunkHeight;
};

const chunks = computed(() =>
  chunkBlocks.value.map((blocks, index) => ({
    blocks,
    index,
    key: chunkKeys.value[index] || `${index}`,
  }))
);

const updateViewportHeight = () => {
  viewportHeight.value = scrollContainer.value?.clientHeight || 0;
};

const virtualWindow = computed(() => {
  const allChunks = chunks.value;
  const count = allChunks.length;
  const height =
    viewportHeight.value ||
    (typeof props.virtualHeight === "number" ? props.virtualHeight : 720);
  const startEdge = Math.max(0, scrollTop.value);
  const endEdge = startEdge + height;
  let offset = 0;
  let start = 0;
  let end = count;
  let offsetTop = 0;
  let foundStart = false;
  let foundEnd = false;

  for (let index = 0; index < count; index += 1) {
    const chunkHeight = getChunkHeight(index);
    const nextOffset = offset + chunkHeight;

    if (!foundStart && nextOffset >= startEdge) {
      start = Math.max(0, index - normalizedOverscan.value);
      offsetTop = offset;
      for (let cursor = index - 1; cursor >= start; cursor -= 1) {
        offsetTop -= getChunkHeight(cursor);
      }
      foundStart = true;
    }

    if (foundStart && !foundEnd && offset > endEdge) {
      end = Math.min(count, index + normalizedOverscan.value);
      foundEnd = true;
    }

    offset = nextOffset;
  }

  if (!foundStart) {
    start = Math.max(0, count - normalizedOverscan.value);
    offsetTop = 0;
    for (let index = 0; index < start; index += 1) {
      offsetTop += getChunkHeight(index);
    }
  }

  return {
    start,
    end,
    offsetTop,
    totalHeight: offset,
    items: allChunks.slice(start, end),
  };
});

const scheduleMeasure = () => {
  if (typeof requestAnimationFrame !== "function") return;
  if (measureFrame) cancelAnimationFrame(measureFrame);
  measureFrame = requestAnimationFrame(() => {
    measureFrame = 0;
    const nextHeights = chunkHeights.value.slice();
    let changed = false;

    visibleChunkElements.forEach((element, index) => {
      const height = Math.ceil((element as HTMLElement).offsetHeight);
      if (height > 0 && Math.abs((nextHeights[index] || 0) - height) > 1) {
        nextHeights[index] = height;
        changed = true;
      }
    });

    if (changed) chunkHeights.value = nextHeights;
  });
};

const setChunkElement = (index: number, element: Element | null) => {
  const previous = visibleChunkElements.get(index);
  if (previous && previous !== element) resizeObserver?.unobserve(previous);
  if (element) {
    visibleChunkElements.set(index, element);
    resizeObserver?.observe(element);
    scheduleMeasure();
  } else {
    visibleChunkElements.delete(index);
  }
};

const setActiveEditorRef = (instance: any) => {
  activeEditorRef.value = instance || null;
};

const handleScroll = (event: Event) => {
  scrollTop.value = (event.target as HTMLElement).scrollTop || 0;
};

const emitMarkersFromContent = (content: any[]) => {
  const markers = extractPortableTextMarkers(content);
  const nextJson = JSON.stringify(markers);
  if (nextJson === lastEmittedMarkers) return;
  lastEmittedMarkers = nextJson;
  emit("update:markers", markers);
};

const emitFullValue = () => {
  const nextValue = flattenChunks();
  const nextJson = JSON.stringify(nextValue);
  if (nextJson !== lastEmittedValue) {
    lastEmittedValue = nextJson;
    emit("update:modelValue", nextValue);
  }
  emitMarkersFromContent(nextValue);
};

const handleChunkModelUpdate = (chunkIndex: number, chunkKey: string, value: any[]) => {
  // 外部替换分块后，旧编辑器卸载时的 flush 不能覆盖新内容。
  if (!chunkBlocks.value[chunkIndex] || chunkKeys.value[chunkIndex] !== chunkKey) return;
  const nextBlocks = chunkBlocks.value.slice();
  nextBlocks[chunkIndex] = safeModelValue(value);
  chunkBlocks.value = nextBlocks;
  emitFullValue();
  nextTick(scheduleMeasure);
};

const activateChunk = (chunkIndex: number) => {
  if (chunkIndex === activeChunkIndex.value) return;
  activeEditorRef.value?.flush?.();
  activeEditorRef.value?.releaseSelections?.();
  activeChunkIndex.value = chunkIndex;
  nextTick(scheduleMeasure);
};

const flush = () => {
  activeEditorRef.value?.flush?.();
  emitFullValue();
};

const releaseSelections = () => activeEditorRef.value?.releaseSelections?.();

const hasDropdownBlank = () => {
  activeEditorRef.value?.flush?.();
  return extractPortableTextMarkers(flattenChunks()).dropdownBlanks.length > 0;
};
const canInsertDropdownBlank = () => !hasDropdownBlank();
const collectPortableTextQuestionSequences = (
  value: any,
  counts: QuestionSequenceCounts,
  visited: Set<object>,
) => {
  if (!value || typeof value !== "object" || visited.has(value)) return;
  visited.add(value);

  if (value._type === "questionSequence") {
    counts[normalizeQuestionSequenceVariant(value.variant)] += 1;
  }
  Object.values(value).forEach((nestedValue) => {
    collectPortableTextQuestionSequences(nestedValue, counts, visited);
  });
};
const getQuestionSequenceCounts = () => {
  activeEditorRef.value?.flush?.();
  const counts = createQuestionSequenceCounts();
  const visited = new Set<object>();
  flattenChunks().forEach((block) => {
    collectPortableTextQuestionSequences(block, counts, visited);
  });
  return counts;
};
const getQuestionSequenceCount = () =>
  getQuestionSequenceTotalCount(getQuestionSequenceCounts());
const hasQuestionSequence = () => getQuestionSequenceCount() > 0;
const canInsertQuestionSequence = (variant?: QuestionSequenceVariant) => {
  const counts = getQuestionSequenceCounts();
  const totalCount = getQuestionSequenceTotalCount(counts);
  const canInsert = (targetVariant: QuestionSequenceVariant) =>
    canInsertQuestionSequenceVariant(
      targetVariant,
      props.questionSequenceLimit,
      counts,
      totalCount,
    );
  return variant ? canInsert(variant) : QUESTION_SEQUENCE_VARIANTS.some(canInsert);
};

function walkPortableTextChildren(children: any[] | undefined, visitor: (child: any, markDefs: any[]) => void, markDefs: any[] = []) {
  (children || []).forEach((child) => {
    visitor(child, markDefs);
    if (Array.isArray(child.children)) walkPortableTextChildren(child.children, visitor, markDefs);
    if (Array.isArray(child.content)) walkPortableTextBlocks(child.content, visitor);
  });
}

function walkPortableTextBlocks(blocks: any[] | undefined, visitor: (child: any, markDefs: any[]) => void) {
  (blocks || []).forEach((block) => {
    const markDefs = Array.isArray(block?.markDefs) ? block.markDefs : [];
    if (block?._type === "image" || block?._type === "inlineImage" || block?._type === "mainImage") {
      visitor(block, markDefs);
    }

    if (Array.isArray(block?.children)) {
      walkPortableTextChildren(block.children, visitor, markDefs);
    }
    if (Array.isArray(block?.content)) {
      walkPortableTextBlocks(block.content, visitor);
    }
    if (Array.isArray(block?.columns)) {
      block.columns.forEach((column: any) => walkPortableTextBlocks(column?.children, visitor));
    }
    if (Array.isArray(block?.steps)) {
      block.steps.forEach((step: any) => {
        walkPortableTextChildren(step?.children, visitor, step?.markDefs || []);
      });
    }
    if (Array.isArray(block?.nodes)) {
      block.nodes.forEach((node: any) => {
        walkPortableTextChildren(node?.children, visitor, node?.markDefs || []);
      });
    }
    if (Array.isArray(block?.edges)) {
      block.edges.forEach((edge: any) => {
        if (edge?.label) {
          walkPortableTextChildren(edge.label.children, visitor, edge.label.markDefs || []);
        }
      });
    }
    if (Array.isArray(block?.rows)) {
      block.rows.forEach((row: any) => {
        (row.cells || []).forEach((cell: any) => walkPortableTextBlocks(cell.content, visitor));
      });
    }
  });
}

function extractPortableTextMarkers(content: any[]) {
  const result: any = {
    highlights: [],
    markers: [],
    squares: [],
    blanks: [],
    wordBlanks: [],
    dropdownBlanks: [],
    normalBlanks: [],
    imageBlanks: [],
    contentOptions: [],
  };
  const highlightMap = new Map<string, any>();
  const contentOptionMap = new Map<string, any>();

  walkPortableTextBlocks(content, (child, markDefs) => {
    if (!child) return;

    if (child._type === "blank") result.blanks.push(child);
    if (child._type === "insertSquare") result.squares.push(child);
    if (child._type === "paragraphMarker") result.markers.push(child);
    if (child._type === "wordBlank") result.wordBlanks.push(child);
    if (child._type === "dropdownBlank") result.dropdownBlanks.push(child);
    if (child._type === "normalBlank" && child.variant !== "example") result.normalBlanks.push(child);
    if ((child._type === "image" || child._type === "mainImage") && Array.isArray(child.blanks)) {
      normalizeImageBlankRegions(child.blanks).forEach((blank) => {
        result.imageBlanks.push({
          ...blank,
          source: "image",
          imageKey: child._key || "",
          imageSrc: child.src || "",
          imageCaption: child.caption || "",
        });
      });
    }
    if (child._type === "contentOptionBlock") {
      const group = normalizeContentOptionBlock(child);
      contentOptionMap.set(group._key, {
        ...group,
        id: group._key,
        content: group.name || group.range_content,
        __rangeText: group.range_content || child.content || "",
      });
    }

    const childText = child._type === "span"
      ? child.text || ""
      : child._type === "latexFormula"
        ? child.latex || child.title || ""
        : "";
    if (!childText) return;

    const markDefMap = new Map((markDefs || []).map((markDef) => [markDef._key, markDef]));
    (child.marks || []).forEach((markKey: string) => {
      const markDef: any = markDefMap.get(markKey);
      if (markDef?._type === "questionHighlight") {
        if (!highlightMap.has(markDef._key)) {
          highlightMap.set(markDef._key, {
            id: markDef._key,
            type: "highlight",
            text: childText,
          });
        } else {
          highlightMap.get(markDef._key).text += childText;
        }
      }
      if (markDef?._type === "contentOptionBlock") {
        getContentOptionGroups(markDef).forEach((group) => {
          if (!contentOptionMap.has(group._key)) {
            contentOptionMap.set(group._key, {
              ...group,
              id: group._key,
              content: group.name || group.range_content,
              __rangeText: "",
            });
          }
          contentOptionMap.get(group._key).__rangeText += childText;
        });
      }
    });
  });

  result.highlights = Array.from(highlightMap.values());
  result.contentOptions = Array.from(contentOptionMap.values()).map((group: any) => {
    const { __rangeText, ...rest } = group;
    return {
      ...rest,
      range_content: rest.range_content || (__rangeText || "").replace(/\s+/g, " ").trim(),
    };
  });

  return applyPluginMarkerExtractors(
    result,
    content,
    "portableText",
    { host: pluginHost.value },
  );
}

watch(
  () => props.modelValue,
  (nextValue) => {
    const nextJson = JSON.stringify(safeModelValue(nextValue));
    if (nextJson === lastEmittedValue) return;
    const safeNextValue = safeModelValue(nextValue);
    rebuildChunks(safeNextValue);
    lastEmittedValue = nextJson;
    emitMarkersFromContent(safeNextValue);
    if (isPortableTextStringInput(nextValue)) {
      emit("update:modelValue", safeNextValue);
    }
  },
  { deep: true, immediate: true }
);

watch(
  () => props.chunkSize,
  () => {
    rebuildChunks(flattenChunks());
  }
);

onMounted(() => {
  updateViewportHeight();
  if (typeof ResizeObserver === "function" && scrollContainer.value) {
    resizeObserver = new ResizeObserver(() => {
      updateViewportHeight();
      scheduleMeasure();
    });
    resizeObserver.observe(scrollContainer.value);
    visibleChunkElements.forEach(element => resizeObserver?.observe(element));
  }
  nextTick(scheduleMeasure);
});

onBeforeUnmount(() => {
  flush();
  if (resizeObserver) {
    resizeObserver.disconnect();
    resizeObserver = null;
  }
  if (measureFrame) {
    cancelAnimationFrame(measureFrame);
    measureFrame = 0;
  }
});

defineExpose({
  flush,
  activateChunk,
  getActiveChunkIndex: () => activeChunkIndex.value,
  getActiveEditor: () => activeEditorRef.value?.getEditor?.() || null,
  isReady: () => activeEditorRef.value?.isReady?.() || false,
  getPluginApi: <T = unknown>(pluginId: string) => activeEditorRef.value?.getPluginApi?.<T>(pluginId),
  captureSelection: () => activeEditorRef.value?.captureSelection?.() || null,
  restoreSelection: (handle: any) => activeEditorRef.value?.restoreSelection?.(handle) || false,
  releaseSelection: (handle: any) => activeEditorRef.value?.releaseSelection?.(handle),
  releaseSelections,
  insertContent: (content: any, options?: any) => activeEditorRef.value?.insertContent?.(content, options) || false,
  hasDropdownBlank,
  canInsertDropdownBlank,
  hasQuestionSequence,
  canInsertQuestionSequence,
});
</script>

<style scoped lang="scss">
.WXE-virtual-editor-wrapper {
  position: relative;
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  background: #fff;
}

.WXE-virtual-editor-wrapper.has-character-count .WXE-virtual-editor-scroll {
  padding-bottom: 44px;
  box-sizing: border-box;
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

// 底部出现开关栏时，字数统计需要上移避让，避免与开关栏重叠
.WXE-virtual-editor-wrapper.has-plain-paste-switch .WXE-character-count {
  bottom: 31px; // 开关栏高度：6px*2 padding + 18px 内容 + 1px border-top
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
}

.WXE-character-count.is-over-limit {
  color: #ef4444;
  font-weight: 600;
}

.WXE-virtual-editor-scroll {
  overflow-y: auto;
  min-height: 320px;
  overflow-anchor: none;
}

.WXE-virtual-editor-spacer {
  position: relative;
}

.WXE-virtual-editor-items {
  will-change: transform;
}

.WXE-virtual-editor-chunk {
  padding: 12px 20px;
  box-sizing: border-box;
}

.WXE-virtual-editor-render-chunk {
  min-height: 56px;
  cursor: text;
  border-radius: 6px;
  padding: 8px 0;
}

.WXE-virtual-editor-render-chunk:hover {
  background: #f8fafc;
}

.WXE-virtual-editor-chunk.is-active {
  padding-top: 16px;
  padding-bottom: 16px;
}

.WXE-virtual-editor-chunk.is-active :deep(.WXE-editor-wrapper) {
  border-color: #cbd5e1;
}
</style>
