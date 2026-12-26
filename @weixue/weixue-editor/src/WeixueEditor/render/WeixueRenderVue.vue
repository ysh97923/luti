<script lang="jsx">
import { paragraphLayoutStyle } from '../freeLayout/wrapping';
import { normalizeParagraphNumber, paragraphNumberStyle, paragraphNumberLabelStyle, paragraphNumberTextStyle, normalizeParagraphNumberAppearance, paragraphNumberGutterWidth, paragraphNumberGutterStyle } from '../utils/paragraphNumber';
import {
  h,
  computed,
  defineComponent,
  onBeforeUnmount,
  onMounted,
  ref,
  watch,
} from "vue";
import {
  assignContentOptionLanes,
  contentOptionLineStyle,
  contentOptionLinesStyle,
  contentOptionMarkStyle,
  findContentOptionRightRanges,
  isContentOptionRightRange,
  normalizeContentOptionBlock,
} from "../extensions/types/contentOption";
import { renderLatexHtml } from "../formula/katex";
import { parseColumnsLayout } from "../utils/columnsLayout";
import { normalizePortableTextContent } from "../utils/portableTextContent";
import {
  imageBlankAnswerLabel,
  normalizeImageBlankRegions,
} from "../utils/imageBlank";
import {
  getQuestionSequenceLabel,
  normalizeQuestionSequenceSource,
  normalizeQuestionSequenceVariant,
} from "../utils/questionSequence";
import FlowChartCanvas from "../components/FlowChartCanvas.vue";
import { renderFreeLayoutVue } from '../freeLayout/renderVue';
import { createPluginHostSync } from "../plugin/PluginHost";
import { getPluginsSignature } from "../plugin/sdk";

const LatexFormulaRender = defineComponent({
  name: "LatexFormulaRender",
  props: {
    value: {
      type: Object,
      required: true,
    },
  },
  setup(props) {
    return () => h(props.value?.displayMode === "block" ? "div" : "span", {
      class: ["WXE-latex-formula", `WXE-latex-formula-${props.value?.displayMode || "inline"}`],
      "data-latex": props.value?.latex || "",
      "data-display-mode": props.value?.displayMode || "inline",
      innerHTML: renderLatexHtml(props.value?.latex || "", props.value?.displayMode || "inline"),
    });
  },
});

export default defineComponent({
  name: "WeixueRender",
  props: {
    modelValue: {
      type: [Array, String],
      default: () => [],
    },
    components: {
      type: Object,
      default: () => ({
        types: {},
        mark: {},
      }),
    },
    plugins: {
      type: Array,
      default: () => [],
    },
    dropdownBlanks: {
      type: Object,
      default: () => ({}),
    },
    questionSequence: {
      type: Object,
      default: () => ({}),
    },
    flowChartMode: {
      type: String,
      default: "display",
      validator: (value) => ["display", "answer", "review"].includes(value),
    },
    flowChartResponses: {
      type: Object,
      default: () => ({}),
    },
    // 保留兼容：填空改为显示 id 后不再参与顺序编号
    normalBlankStartIndex: {
      type: Number,
      default: 0,
    },
    imageBlankMode: {
      type: String,
      default: "display",
      validator: (value) => ["display", "answer", "review"].includes(value),
    },
    imageBlankResponses: {
      type: Object,
      default: () => ({}),
    },
    virtual: {
      type: Boolean,
      default: false,
    },
    virtualHeight: {
      type: [Number, String],
      default: 600,
    },
    virtualEstimatedBlockHeight: {
      type: Number,
      default: 72,
    },
    virtualOverscan: {
      type: Number,
      default: 6,
    },
  },
  emits: [
    "update:modelValue",
    "update:flowChartResponses",
    "flow-chart-blank-change",
    "update:imageBlankResponses",
    "image-blank-change",
    "plugin-error",
  ],

  setup(props, { emit }) {
    const virtualContainer = ref(null);
    const virtualScrollTop = ref(0);
    const virtualViewportHeight = ref(0);
    const measuredBlockHeights = ref([]);
    const visibleBlockElements = new Map();
    let containerResizeObserver = null;
    let measureFrame = 0;
    const normalizedModelValue = computed(() =>
      normalizePortableTextContent(props.modelValue)
    );
    const pluginSignature = computed(() => getPluginsSignature(props.plugins || []));
    const pluginHost = computed(() => {
      pluginSignature.value;
      return createPluginHostSync(props.plugins || [], {
        onError: (error) => emit("plugin-error", error),
      });
    });

    function reportRenderError(kind, name, cause) {
      const owner = pluginHost.value.getContributionOwner(kind, name) || "@weixue/render";
      pluginHost.value.report({
        pluginId: owner,
        phase: "render",
        code: "PLUGIN_VUE_RENDER_FAILED",
        fatal: false,
        message: `插件 Vue renderer 执行失败：${name}`,
        cause,
      });
    }

    function createVueRenderContext(markDefs = []) {
      return {
        options: props,
        getPluginApi: (pluginId) => pluginHost.value.getPluginApi(pluginId),
        render: (value) => renderPluginValue(value, markDefs),
        renderChildren: (values) => (values || []).map((value) => renderPluginValue(value, markDefs)),
      };
    }

    function renderPluginType(value, markDefs = []) {
      const renderer = pluginHost.value.vueTypes.get(value?._type);
      if (!renderer) return undefined;
      const context = createVueRenderContext(markDefs);
      try {
        return typeof renderer === "function"
          ? renderer(value, context)
          : h(renderer, { value, context });
      } catch (cause) {
        reportRenderError("vue-type", value?._type || "unknown", cause);
        return h("span", { class: "WXE-plugin-render-error" }, `无法渲染：${value?._type || "unknown"}`);
      }
    }

    function renderPluginMark(children, markDef, markDefs = []) {
      const renderer = pluginHost.value.vueMarks.get(markDef?._type);
      if (!renderer) return undefined;
      const context = createVueRenderContext(markDefs);
      try {
        return typeof renderer === "function"
          ? renderer(children, markDef, context)
          : h(renderer, { value: children, mark: markDef, context });
      } catch (cause) {
        reportRenderError("vue-mark", markDef?._type || "unknown", cause);
        return children;
      }
    }

    function renderPluginValue(value, markDefs = []) {
      if (Array.isArray(value)) return value.map((entry) => renderPluginValue(entry, markDefs));
      if (!value || typeof value !== "object") return String(value ?? "");
      const contributed = renderPluginType(value, markDefs);
      if (contributed !== undefined) return contributed;
      if (value._type === "span") return renderSpan(value, markDefs);
      if (["block", "image", "inlineImage", "mainImage", "audio", "video", "columns", "freeLayoutContainer", "freeLayoutImage", "flowChart", "bulletList", "orderedList", "listItem", "table", "horizontalRule"].includes(value._type)) {
        return renderBlock(value, 0);
      }
      return renderNonSpanChild(value, markDefs);
    }

    const getBlockHeight = (index) => {
      return measuredBlockHeights.value[index] || props.virtualEstimatedBlockHeight;
    };

    const formatVirtualHeight = (value) => {
      return typeof value === "number" ? `${value}px` : value;
    };

    const updateVirtualViewportHeight = () => {
      if (!virtualContainer.value) return;
      virtualViewportHeight.value = virtualContainer.value.clientHeight || 0;
    };

    const scheduleVirtualMeasure = () => {
      if (typeof requestAnimationFrame !== "function") return;
      if (measureFrame) cancelAnimationFrame(measureFrame);
      measureFrame = requestAnimationFrame(() => {
        measureFrame = 0;
        const nextHeights = measuredBlockHeights.value.slice();
        let changed = false;

        visibleBlockElements.forEach((element, index) => {
          if (!element) return;
          const height = Math.ceil(element.offsetHeight);
          if (height > 0 && Math.abs((nextHeights[index] || 0) - height) > 1) {
            nextHeights[index] = height;
            changed = true;
          }
        });

        if (changed) measuredBlockHeights.value = nextHeights;
      });
    };

    const setVirtualBlockRef = (index, element) => {
      if (element) {
        visibleBlockElements.set(index, element);
        scheduleVirtualMeasure();
      } else {
        visibleBlockElements.delete(index);
      }
    };

    const handleVirtualScroll = (event) => {
      virtualScrollTop.value = event.target.scrollTop || 0;
    };

    const virtualWindow = computed(() => {
      const blocks = normalizedModelValue.value;
      const blockCount = blocks.length;
      const viewportHeight =
        virtualViewportHeight.value ||
        (typeof props.virtualHeight === "number" ? props.virtualHeight : 600);
      const overscan = Math.max(0, props.virtualOverscan || 0);
      const startEdge = Math.max(0, virtualScrollTop.value);
      const endEdge = startEdge + viewportHeight;
      let offset = 0;
      let start = 0;
      let end = blockCount;
      let offsetTop = 0;
      let renderedHeight = 0;
      let foundStart = false;
      let foundEnd = false;

      for (let index = 0; index < blockCount; index += 1) {
        const height = getBlockHeight(index);
        const nextOffset = offset + height;

        if (!foundStart && nextOffset >= startEdge) {
          start = Math.max(0, index - overscan);
          offsetTop = offset;
          for (let cursor = index - 1; cursor >= start; cursor -= 1) {
            offsetTop -= getBlockHeight(cursor);
          }
          foundStart = true;
        }

        if (foundStart && !foundEnd && offset > endEdge) {
          end = Math.min(blockCount, index + overscan);
          foundEnd = true;
        }

        offset = nextOffset;
      }

      if (!foundStart) {
        start = Math.max(0, blockCount - overscan);
        offsetTop = 0;
        for (let index = 0; index < start; index += 1) {
          offsetTop += getBlockHeight(index);
        }
      }

      for (let index = start; index < end; index += 1) {
        renderedHeight += getBlockHeight(index);
      }

      return {
        start,
        end,
        offsetTop,
        totalHeight: offset,
        renderedHeight,
        items: blocks.slice(start, end).map((block, index) => ({
          block,
          index: start + index,
        })),
      };
    });

    onMounted(() => {
      updateVirtualViewportHeight();
      if (typeof ResizeObserver === "function" && virtualContainer.value) {
        containerResizeObserver = new ResizeObserver(updateVirtualViewportHeight);
        containerResizeObserver.observe(virtualContainer.value);
      }
    });

    onBeforeUnmount(() => {
      if (containerResizeObserver) {
        containerResizeObserver.disconnect();
        containerResizeObserver = null;
      }
      if (measureFrame) {
        cancelAnimationFrame(measureFrame);
        measureFrame = 0;
      }
    });

    watch(
      () => normalizedModelValue.value.length,
      (length) => {
        if (measuredBlockHeights.value.length > length) {
          measuredBlockHeights.value = measuredBlockHeights.value.slice(0, length);
        }
      }
    );

    // 渲染子元素
    function renderChildren(children, markDefs) {
      if (!children || !children.length) return [h("br")];

      // 如果所有子元素都是空 span，渲染为 br 以保持高度
      if (children.every(child => child._type === "span" && !child.text)) {
        return [h("br")];
      }

      if (hasContentOptionMarks(markDefs)) {
        return renderChildrenWithContentOptions(children, markDefs);
      }

      return children.map((child) => {
        // 检查是否有自定义渲染器
        if (props.components.types[child._type]) {
          return props.components.types[child._type]({ value: child });
        }
        const pluginRendered = renderPluginType(child, markDefs);
        if (pluginRendered !== undefined) return pluginRendered;

        // 默认渲染
        switch (child._type) {
          case "span":
            return renderSpan(child, markDefs);
          case "blank":
            return renderBlank(child);
          case "wordBlank":
          return renderWordBlank(child);
          case "dropdownBlank":
            return renderDropdownBlank(child);
          case "normalBlank":
            return renderNormalBlank(child);
          case "questionSequence":
            return renderQuestionSequence(child);
        case "contentOptionBlock":
          return renderContentOptionBlock(child);
          case "insertSquare":
            return renderSquare(child);
          case "latexFormula":
            return renderLatexFormula(child);
          case "paragraphMarker":
            return renderMarker(child);
          case "image":
          case "inlineImage":
          case "mainImage":
            return renderImage(child);
          case "audio":
            return renderAudio(child);
          case "video":
            return renderVideo(child);
          case "code":
            return h("pre", {}, child.code);
          case "columns":
            return renderColumns(child);
          case "freeLayoutContainer":
        case "freeLayoutImage":
          return renderFreeLayoutVue(child, createVueRenderContext(markDefs));
        case "flowChart":
            return renderFlowChart(child);
          case "column":
            return renderColumn(child);
          case "bulletList":
          case "orderedList":
          case "listItem":
          case "table":
            return renderBlock(child, 0);
          default:
            return h("span", {}, String(child.text || ""));
        }
      });
    }

    function hasContentOptionMarks(markDefs) {
      return Boolean(markDefs?.some((markDef) => markDef?._type === "contentOptionBlock"));
    }

    function getContentOptionDefMap(markDefs) {
      const map = new Map();
      (markDefs || []).forEach((markDef) => {
        if (markDef?._type === "contentOptionBlock") {
          const group = normalizeContentOptionBlock(markDef);
          map.set(group._key, group);
          map.set(markDef._key, group);
        }
      });
      return map;
    }

    function getContentOptionRenderText(child) {
      if (child?._type === "span") return String(child.text || "");
      if (child?._type === "latexFormula") return String(child.latex || child.title || "");
      return "";
    }

    function splitInlineRenderText(text) {
      return String(text || "").match(/\S+\s*|\s+/g) || [text];
    }

    function renderNonSpanChild(child, markDefs) {
      if (props.components.types[child._type]) {
        return props.components.types[child._type]({ value: child });
      }
      const pluginRendered = renderPluginType(child, markDefs);
      if (pluginRendered !== undefined) return pluginRendered;

      switch (child._type) {
        case "blank":
          return renderBlank(child);
        case "wordBlank":
          return renderWordBlank(child);
        case "dropdownBlank":
          return renderDropdownBlank(child);
        case "normalBlank":
          return renderNormalBlank(child);
        case "questionSequence":
          return renderQuestionSequence(child);
        case "contentOptionBlock":
          return renderContentOptionBlock(child);
        case "insertSquare":
          return renderSquare(child);
        case "latexFormula":
          return renderLatexFormula(child);
        case "paragraphMarker":
          return renderMarker(child);
        case "image":
        case "inlineImage":
        case "mainImage":
          return renderImage(child);
        case "audio":
          return renderAudio(child);
        case "video":
          return renderVideo(child);
        case "code":
          return h("pre", {}, child.code);
        case "columns":
          return renderColumns(child);
        case "freeLayoutContainer":
        case "freeLayoutImage":
          return renderFreeLayoutVue(child, createVueRenderContext(markDefs));
        case "flowChart":
          return renderFlowChart(child);
        case "column":
          return renderColumn(child);
        case "bulletList":
        case "orderedList":
        case "listItem":
        case "table":
          return renderBlock(child, 0);
        default:
          return h("span", {}, String(child.text || ""));
      }
    }

    function renderTextWithNonContentMarks(text, marks, markDefs) {
      const markDefMap = new Map(markDefs?.map((m) => [m._key, m]) || []);
      return (marks || []).reduce((acc, markKey) => {
        const markDef = markDefMap.get(markKey);
        if (markDef?._type === "contentOptionBlock") return acc;

        if (props.components.mark[markKey]) {
          return props.components.mark[markKey]({
            value: acc,
            mark: markDef,
          });
        }
        const pluginRendered = renderPluginMark(acc, markDef, markDefs);
        if (pluginRendered !== undefined) return pluginRendered;

        switch (markKey) {
          case "strong":
            return h("strong", {}, acc);
          case "em":
            return h("em", {}, acc);
          case "underline":
            return h("u", {}, acc);
          case "strike":
            return h("s", {}, acc);
          case "code":
            return h("code", {}, acc);
          default:
            if (markKey.startsWith('color:')) {
              return h("span", { style: { color: markKey.replace('color:', '') } }, acc);
            }
            if (markKey.startsWith('valign:')) {
              return h("span", { style: { verticalAlign: markKey.replace('valign:', '') } }, acc);
            }
            if (markKey.startsWith('bg:')) {
              return h("span", { style: { backgroundColor: markKey.replace('bg:', '') } }, acc);
            }
            if (markDef && markDef._type === "link" && markDef.href) {
              return h(
                "a",
                {
                  href: markDef.href,
                  title: markDef.title || undefined,
                  target: markDef.blank === false ? undefined : "_blank",
                  rel: markDef.blank === false ? undefined : "noopener noreferrer",
                },
                acc
              );
            }
            if (markDef && markDef._type === "questionHighlight") {
              return h(
                "mark",
                {
                  class: "toefl-highlight",
                  "data-highlight-id": markDef._key,
                  style: {
                    backgroundColor: "#fef3c7",
                    padding: "0 2px",
                    borderRadius: "2px",
                  },
                },
                acc
              );
            }
            return acc;
        }
      }, text);
    }

    function renderChildrenWithContentOptions(children, markDefs) {
      const contentOptionMap = getContentOptionDefMap(markDefs);
      const intervals = new Map();
      let cursor = 0;
      const runs = [];

      (children || []).forEach((child) => {
        const text = getContentOptionRenderText(child);
        if (!text) return;

        const start = cursor;
        const end = start + text.length;
        runs.push({ child, text, start, end });
        cursor = end;

        (child.marks || []).forEach((markKey) => {
          const group = contentOptionMap.get(markKey);
          if (!group || !text) return;
          const cached = intervals.get(group._key) || {
            group,
            start,
            end,
            textParts: [],
          };
          cached.start = Math.min(cached.start, start);
          cached.end = Math.max(cached.end, end);
          cached.textParts.push(text);
          intervals.set(group._key, cached);
        });
      });

      const laneMap = new Map(
        assignContentOptionLanes(Array.from(intervals.values())).map((item) => [
          item.group._key,
          item.lane,
        ])
      );
      const trackSpace = Math.max(
        5,
        ...Array.from(laneMap.values()).map((lane) => lane * 7 + 7)
      );
      const rightRangeMap = new Map(
        Array.from(intervals.values()).map((item) => [
          item.group._key,
          findContentOptionRightRanges(item.group, item.textParts.join("")).map((range) => ({
            start: item.start + range.start,
            end: item.start + range.end,
          })),
        ])
      );
      cursor = 0;
      return (children || []).flatMap((child) => {
        const text = getContentOptionRenderText(child);
        if (!text && child._type !== "span") {
          return [renderNonSpanChild(child, markDefs)];
        }

        const start = cursor;
        const end = start + text.length;
        cursor = end;
        if (!text) return child._type === "span" ? [""] : [renderNonSpanChild(child, markDefs)];

        const activeGroups = (child.marks || [])
          .map((markKey) => contentOptionMap.get(markKey))
          .filter(Boolean)
          .map((group) => ({
            group,
            lane: laneMap.get(group._key) || 0,
            rightRanges: rightRangeMap.get(group._key) || [],
          }));

        if (!activeGroups.length) {
          return [
            child._type === "span"
              ? renderTextWithNonContentMarks(text, child.marks || [], markDefs)
              : renderNonSpanChild(child, markDefs),
          ];
        }

        if (child._type !== "span") {
          const lines = activeGroups
            .map(({ group, lane, rightRanges }) => ({
              group,
              lane,
              isRight: isContentOptionRightRange(rightRanges, start, end),
            }))
            .sort((a, b) => a.lane - b.lane || a.group._key.localeCompare(b.group._key));
          const [primary] = lines;
          return [
            h(
              "span",
              {
                class: [
                  "WXE-render-content-option",
                  "WXE-content-option-line",
                  lines.some((line) => line.isRight) ? "is-right" : "",
                ],
                "data-type": "content-option-block",
                "data-content-option-key": primary.group._key,
                "data-content-option-keys": lines.map((line) => line.group._key).join(" "),
                "data-content-option-lines": JSON.stringify(
                  lines.map((line) => ({
                    key: line.group._key,
                    lane: line.lane,
                    isRight: Boolean(line.isRight),
                    lineSize: line.isRight ? 4 : 2,
                  }))
                ),
                "data-content-option-name": primary.group.name,
                "data-content-option": JSON.stringify(primary.group),
                "data-content-option-lane": String(primary.lane),
                "data-content-option-count": String(lines.length),
                "data-mode": primary.group.mode,
                style: contentOptionLinesStyle(lines, trackSpace),
              },
              renderNonSpanChild(child, markDefs)
            ),
          ];
        }

        const boundaries = new Set([0, text.length]);
        activeGroups.forEach(({ rightRanges }) => {
          rightRanges.forEach((range) => {
            const localStart = Math.max(0, range.start - start);
            const localEnd = Math.min(text.length, range.end - start);
            if (localEnd > localStart) {
              boundaries.add(localStart);
              boundaries.add(localEnd);
            }
          });
        });

        const points = Array.from(boundaries).sort((a, b) => a - b);
        const parts = [];
        for (let index = 0; index < points.length - 1; index += 1) {
          const point = points[index];
          const nextPoint = points[index + 1];
          const segmentText = text.slice(point, nextPoint);
          const globalStart = start + point;
          const globalEnd = start + nextPoint;
          const lines = activeGroups
            .map(({ group, lane, rightRanges }) => ({
              group,
              lane,
              isRight: isContentOptionRightRange(rightRanges, globalStart, globalEnd),
            }))
            .sort((a, b) => a.lane - b.lane || a.group._key.localeCompare(b.group._key));
          const [primary] = lines;
          const lineAttrs = {
            class: [
              "WXE-render-content-option",
              "WXE-content-option-line",
              lines.some((line) => line.isRight) ? "is-right" : "",
            ],
            "data-type": "content-option-block",
            "data-content-option-key": primary.group._key,
            "data-content-option-keys": lines.map((line) => line.group._key).join(" "),
            "data-content-option-lines": JSON.stringify(
              lines.map((line) => ({
                key: line.group._key,
                lane: line.lane,
                isRight: Boolean(line.isRight),
                lineSize: line.isRight ? 4 : 2,
              }))
            ),
            "data-content-option-name": primary.group.name,
            "data-content-option": JSON.stringify(primary.group),
            "data-content-option-lane": String(primary.lane),
            "data-content-option-count": String(lines.length),
            "data-mode": primary.group.mode,
            style: contentOptionLinesStyle(lines, trackSpace),
          };

          splitInlineRenderText(segmentText).forEach((textPart) => {
            const node = renderTextWithNonContentMarks(textPart, child.marks || [], markDefs);
            parts.push(h("span", lineAttrs, node));
          });
        }

        return parts;
      });
    }

    // 渲染图片
    function imageBlankResponseValue(id) {
      return String(props.imageBlankResponses?.[id] || "");
    }

    function imageBlankIsCorrect(blank, value) {
      const normalizedValue = String(value || "").trim().toLocaleLowerCase();
      if (!normalizedValue) return false;
      return [blank.answer, ...(blank.acceptedAnswers || [])]
        .map((answer) => String(answer || "").trim().toLocaleLowerCase())
        .filter(Boolean)
        .includes(normalizedValue);
    }

    function setImageBlankResponse(id, value) {
      if (props.imageBlankMode !== "answer") return;
      const next = { ...(props.imageBlankResponses || {}), [id]: value };
      emit("update:imageBlankResponses", next);
      emit("image-blank-change", { id, value, source: "input" });
    }

    function renderImageBlank(blank) {
      const mode = props.imageBlankMode || "display";
      const value = imageBlankResponseValue(blank.id);
      const isReview = mode === "review";
      const stateClass = isReview
        ? (imageBlankIsCorrect(blank, value) ? "is-correct" : "is-wrong")
        : "";
      const regionStyle = {
        position: "absolute",
        left: `${blank.x}%`,
        top: `${blank.y}%`,
        width: `${blank.width}%`,
        height: `${blank.height}%`,
        boxSizing: "border-box",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        overflow: "hidden",
        border: mode === "display" ? "1px solid rgba(239, 68, 68, .8)" : "2px solid #fecaca",
        borderBottom: mode === "display" ? "1px solid rgba(239, 68, 68, .8)" : "3px solid #ef4444",
        borderRadius: mode === "display" ? "2px" : "7px",
        color: mode === "display" ? "#b91c1c" : "#dc2626",
        background: mode === "display" ? "rgba(248, 113, 113, .2)" : "#fff7f7",
        fontSize: "12px",
        fontWeight: "600",
        lineHeight: "1.25",
        pointerEvents: "auto",
      };
      if (stateClass === "is-correct") {
        regionStyle.border = "2px solid #16a34a";
        regionStyle.borderBottom = "3px solid #15803d";
        regionStyle.color = "#15803d";
        regionStyle.background = "#f0fdf4";
      } else if (stateClass === "is-wrong") {
        regionStyle.border = "2px solid #dc2626";
        regionStyle.borderBottom = "3px solid #b91c1c";
        regionStyle.color = "#b91c1c";
        regionStyle.background = "#fef2f2";
      }

      const children = [];
      if (mode === "answer" || mode === "review") {
        children.push(h("input", {
          value,
          disabled: isReview,
          placeholder: imageBlankAnswerLabel(blank),
          "aria-label": imageBlankAnswerLabel(blank),
          style: {
            width: "100%",
            minWidth: 0,
            height: "100%",
            boxSizing: "border-box",
            border: 0,
            outline: 0,
            padding: "1px 4px",
            background: "transparent",
            color: "inherit",
            textAlign: "center",
            font: "inherit",
          },
          onInput: (event) => setImageBlankResponse(blank.id, event.target.value),
        }));
      } else {
        children.push(h("span", {
          class: "WXE-image-blank-label",
          title: imageBlankAnswerLabel(blank),
        }, imageBlankAnswerLabel(blank)));
      }

      return h("div", {
        class: ["WXE-image-blank-region", stateClass],
        "data-type": "image-blank",
        "data-image-blank-id": blank.id,
        style: regionStyle,
      }, children);
    }

    function renderImageBlankLayer(child) {
      const blanks = normalizeImageBlankRegions(child.blanks);
      if (!blanks.length) return null;
      return h("div", {
        class: "WXE-image-blank-layer",
        style: {
          position: "absolute",
          inset: 0,
          pointerEvents: "none",
        },
      }, blanks.map((blank) => renderImageBlank(blank)));
    }

    function renderImage(child) {
      const display = child.styles?.display || child.display || 'block';
      const isInlineImage = display === "inline";
      const imageAlignment = child.styles?.alignment || child.alignment || "center";
      const verticalAlign = child.styles?.verticalAlign || child.verticalAlign || "baseline";
      const childWidth = child.styles?.width || child.width;
      const childHeight = child.styles?.height || child.height;
      
      const widthStr = childWidth && childWidth !== 'auto' 
        ? (typeof childWidth === 'number' ? `${childWidth}px` : childWidth)
        : (isInlineImage ? 'auto' : '100%');

      const heightStr = childHeight && childHeight !== 'auto'
        ? (typeof childHeight === 'number' ? `${childHeight}px` : childHeight)
        : 'auto';

      const imgElement = h("img", {
        src: child.src,
        alt: child.caption || "",
        style: {
          display: "inline-block",
          maxWidth: "100%",
          width: widthStr,
          height: heightStr,
          verticalAlign: verticalAlign,
        },
      });

      const imageBlanks = normalizeImageBlankRegions(child.blanks);
      const imageElement = imageBlanks.length
        ? h("span", {
          class: "WXE-image-blank-image",
          style: {
            position: "relative",
            display: "inline-block",
            maxWidth: "100%",
            width: widthStr,
            lineHeight: 0,
          },
        }, [imgElement, renderImageBlankLayer(child)])
        : imgElement;

      const captionElement = child.caption ? h(
        "div",
        {
          style: {
            fontSize: "14px",
            color: "#64748b",
            marginTop: "8px",
            textAlign: "center"
          }
        },
        child.caption
      ) : null;

      // 行内图片：直接返回
      if (isInlineImage) {
        return captionElement ? h("span", { style: { display: "inline-flex", flexDirection: "column", alignItems: "center" } }, [imageElement, captionElement]) : imageElement;
      }

      // 块状图片：用容器包裹并应用对齐
      return h(
        "div",
        {
          class: `WXE-image-block align-${imageAlignment}`,
          style: {
            textAlign: imageAlignment,
            margin: "1em 0",
          },
        },
        [imageElement, captionElement]
      );
    }

    function resolveMediaSrc(child) {
      return child?.src || child?.url || child?.asset?.url || child?.asset?.src || "";
    }

    function formatMediaSize(value, fallback) {
      if (value && value !== "auto") {
        return typeof value === "number" ? `${value}px` : value;
      }
      return fallback;
    }

    function renderAudio(child) {
      const src = resolveMediaSrc(child);
      const alignment = child.styles?.alignment || child.alignment || "center";
      const width = formatMediaSize(child.styles?.width || child.width, "620px");
      const nodes = [];

      if (src) {
        nodes.push(h("audio", {
          src,
          controls: true,
          preload: "metadata",
          style: {
            display: "inline-block",
            width,
            maxWidth: "100%",
          },
        }));
      }

      return h("div", {
        class: `WXE-audio-block align-${alignment}`,
        style: {
          margin: "1em 0",
          textAlign: alignment,
        },
      }, nodes);
    }

    function renderVideo(child) {
      const src = resolveMediaSrc(child);
      const alignment = child.styles?.alignment || child.alignment || "center";
      const width = formatMediaSize(child.styles?.width || child.width, "100%");
      const height = formatMediaSize(child.styles?.height || child.height, "auto");
      const caption = child.caption || "";
      const nodes = [];

      if (src) {
        nodes.push(h("video", {
          src,
          poster: child.poster || undefined,
          controls: true,
          preload: "metadata",
          style: {
            display: "inline-block",
            maxWidth: "100%",
            width,
            height,
          },
        }));
      }

      if (caption) {
        nodes.push(h("div", {
          style: {
            marginTop: "8px",
            color: "#64748b",
            fontSize: "14px",
            textAlign: "center",
          },
        }, caption));
      }

      return h("div", {
        class: `WXE-video-block align-${alignment}`,
        style: {
          margin: "1em 0",
          textAlign: alignment,
        },
      }, nodes);
    }

    // 渲染文本 span
    function renderSpan(span, markDefs) {
      let text = span.text || "";
      let renderedText = text;

      // 处理标记
      if (span.marks && span.marks.length) {
        const markDefMap = new Map(markDefs?.map((m) => [m._key, m]) || []);

        // 按顺序应用标记
        renderedText = span.marks.reduce((acc, markKey) => {
          // 检查是否有自定义标记渲染器
          if (props.components.mark[markKey]) {
            return props.components.mark[markKey]({
              value: acc,
              mark: markDefMap.get(markKey),
            });
          }
          const markDef = markDefMap.get(markKey);
          const pluginRendered = renderPluginMark(acc, markDef, markDefs);
          if (pluginRendered !== undefined) return pluginRendered;

          // 默认标记渲染
          switch (markKey) {
            case "strong":
              return h("strong", {}, acc);
            case "em":
              return h("em", {}, acc);
            case "underline":
              return h("u", {}, acc);
            case "strike":
              return h("s", {}, acc);
            case "code":
              return h("code", {}, acc);
            default:
              // 文本颜色与对齐
              if (markKey.startsWith('color:')) {
                return h("span", { style: { color: markKey.replace('color:', '') } }, acc);
              }
              if (markKey.startsWith('valign:')) {
                return h("span", { style: { verticalAlign: markKey.replace('valign:', '') } }, acc);
              }
              if (markKey.startsWith('bg:')) {
                return h("span", { style: { backgroundColor: markKey.replace('bg:', '') } }, acc);
              }

              // 处理特殊标记定义
              if (markDef && markDef._type === "link" && markDef.href) {
                return h(
                  "a",
                  {
                    href: markDef.href,
                    title: markDef.title || undefined,
                    target: markDef.blank === false ? undefined : "_blank",
                    rel: markDef.blank === false ? undefined : "noopener noreferrer",
                  },
                  acc
                );
              }
              if (markDef && markDef._type === "questionHighlight") {
                return h(
                  "mark",
                  {
                    class: "toefl-highlight",
                    "data-highlight-id": markDef._key,
                    style: {
                      backgroundColor: "#fef3c7",
                      padding: "0 2px",
                      borderRadius: "2px",
                    },
                  },
                  acc
                );
              }
              if (markDef && markDef._type === "contentOptionBlock") {
                const group = normalizeContentOptionBlock(markDef);
                return h(
                  "span",
                  {
                    class: "WXE-render-content-option WXE-content-option-mark",
                    "data-type": "content-option-block",
                    "data-content-option-key": group._key,
                    "data-content-option-name": group.name,
                    "data-content-option": JSON.stringify(group),
                    "data-mode": group.mode,
                    style: contentOptionMarkStyle(group.styles),
                  },
                  acc
                );
              }
              return acc;
          }
        }, text);
      }

      return renderedText;
    }

    function renderLatexFormula(child) {
      return h(LatexFormulaRender, { value: child });
    }

    function renderQuestionSequence(child) {
      const variant = normalizeQuestionSequenceVariant(child?.variant);
      const values = normalizeQuestionSequenceSource(props.questionSequence);
      const box = (value, key) => h(
        "span",
        {
          key,
          class: "WXE-question-sequence-box",
        },
        value || " ",
      );
      const content = variant === "range"
        ? [
            box(values.start, "start"),
            h("span", { key: "separator", class: "WXE-question-sequence-separator" }, "-"),
            box(values.end, "end"),
          ]
        : [box(variant === "paragraphSingle" ? values.paragraph : values.start, "start")];

      return h(
        "span",
        {
          class: ["WXE-question-sequence", `is-${variant}`],
          "data-type": "question-sequence",
          "data-variant": variant,
          "aria-label": `题序 ${getQuestionSequenceLabel(variant, props.questionSequence)}`,
        },
        content,
      );
    }

    // 渲染填空
    function renderBlank(blank) {
      if (!blank.mark || !Array.isArray(blank.mark) || !blank.mark.length) {
        // 如果没有 mark 数据，显示原词带下划线
        return h(
          "span",
          {
            class: "WXE-blank WXE-blank-simple",
            style: {
              borderBottom: "2px solid #3b82f6",
              padding: "0 4px",
              margin: "0 2px",
            },
          },
          blank.original || ""
        );
      }

      // 根据 mark 数组渲染每个字符
      return h(
        "span",
        {
          class: "WXE-blank WXE-blank-container",
          style: {
            display: "inline-flex",
            alignItems: "flex-end",
            gap: "2px",
            margin: "0 4px",
          },
        },
        blank.mark.map((item) => {
          return h(
            "span",
            {
              class: [
                "WXE-blank-char",
                item.is_input ? "WXE-blank-input" : "WXE-blank-hint",
              ],
              style: {
                display: "inline-block",
                minWidth: "16px",
                textAlign: "center",
                paddingBottom: "2px",
                fontWeight: "bold",
                color: item.is_input ? "#3b82f6" : "#1e293b",
                borderBottom: item.is_input
                  ? "2px solid #ef4444"
                  : "2px solid #94a3b8",
              },
            },
            item.is_input ? "" : item.value
          );
        })
      );
    }

    function renderNormalBlank(blank) {
      if (blank?.variant === "example") {
        return h(
          "span",
          {
            class: "WXE-normal-blank WXE-normal-blank-example",
            "data-type": "normal-blank",
            "data-id": blank?.id || "",
            "data-variant": "example",
            style: {
              display: "inline-flex",
              alignItems: "center",
              justifyContent: "center",
              boxSizing: "border-box",
              margin: "0 3px",
              padding: "5px 20px",
              border: "2px solid #cbd5e1",
              borderBottom: "3px solid #94a3b8",
              borderRadius: "6px",
              color: "#667085",
              background: "#f8fafc",
              fontWeight: "600",
              lineHeight: "1.25",
              boxShadow: "inset 0 -1px 0 rgba(148, 163, 184, 0.35)",
            },
          },
          blank?.text || ""
        );
      }

      return h(
        "span",
        {
          class: "WXE-normal-blank",
          "data-type": "normal-blank",
          "data-id": blank?.id || "",
          style: {
            display: "inline-flex",
            alignItems: "center",
            justifyContent: "center",
            minWidth: "72px",
            boxSizing: "border-box",
            margin: "0 3px",
            padding: "7px 14px",
            border: "2px solid #fecaca",
            borderBottom: "3px solid #ef4444",
            borderRadius: "7px",
            color: "#dc2626",
            background: "#fff7f7",
            fontWeight: "600",
            lineHeight: "1.25",
          },
        },
        String(blank?.id || blank?._key || "")
      );
    }

    // 渲染方块
    function renderSquare(square) {
      const id = square.id || '';
      return h("span", {
        class: "toefl-square-wrapper",
        style: {
          display: "inline-block",
          margin: "0 4px",
        },
      }, [
        h("span", {
          class: "square-icon",
          style: {
            cursor: "pointer",
            fontSize: "14px",
            color: "#000",
            padding: "0 2px",
          },
        }, [
          "[■ ",
          h("span", {
            style: {
              color: "#eb6b59",
            },
          }, id),
          "]",
        ]),
      ]);
    }

    // 渲染标记
    function renderMarker(marker) {
      return h(
        "span",
        {
          class: "WXE-marker",
          style: {
            display: "inline-flex",
            alignItems: "center",
            gap: "4px",
            padding: "2px 6px",
            margin: "0 4px",
            backgroundColor: "#e0e7ff",
            color: "#f03a17",
            borderRadius: "4px",
            fontWeight: "bold",
            fontSize: "14px",
            verticalAlign: "baseline",
          },
        },
        [
          "📍",
          marker.id &&
            h(
              "span",
              {
                style: {
                  fontSize: "14px",
                  fontWeight: "normal",
                  opacity: "0.8",
                },
              },
              marker.id
            ),
        ]
      );
    }

    function renderWordBlank(wordBlank) {
      const displayContent = wordBlank.original || wordBlank.id || '';
      return h(
        "span",
        {
          class: "WXE-word-blank",
          style: {
            display: "inline-block",
            position: "relative",
            verticalAlign: "bottom",
            margin: "0 3px",
          },
        },
        [
          h(
            "span",
            {
              class: "word-blank-chip",
              style: {
                display: "inline-flex",
                alignItems: "flex-end",
                cursor: "pointer",
                userSelect: "none",
                borderRadius: "4px",
                padding: "0 2px",
              },
            },
            [
              h(
                "span",
                {
                  class: "blank-underline",
                  style: {
                    display: "inline-block",
                    borderBottom: "2.5px solid #7c3aed",
                    padding: "0 4px 2px",
                    position: "relative",
                  },
                },
                [
                  h("span", {
                    style: {
                      color: "#7c3aed",
                      fontWeight: "bold",
                      marginRight: "1px",
                      fontSize: "0.9em",
                    },
                  }, "["),
                  h("span", {
                    class: "blank-placeholder",
                    style: {
                      fontSize: "1em",
                      letterSpacing: "0.05em",
                    },
                  }, displayContent),
                  h("span", {
                    style: {
                      color: "#7c3aed",
                      fontWeight: "bold",
                      marginLeft: "1px",
                      fontSize: "0.9em",
                    },
                  }, "]"),
                ]
              ),
            ]
          ),
        ]
      );
    }

    function renderDropdownBlank(dropdownBlank) {
      const options = Array.isArray(props.dropdownBlanks?.[dropdownBlank.id])
        ? props.dropdownBlanks[dropdownBlank.id]
        : [];
      const label = `下拉空${dropdownBlank.id ? ` (${dropdownBlank.id})` : ""}`;

      return h(
        "select",
        {
          class: "WXE-dropdown-blank",
          "data-type": "dropdown-blank",
          "data-dropdown-blank-id": dropdownBlank.id || "",
          value: "",
          "aria-label": label,
        },
        [
          h("option", { value: "", disabled: true }, label),
          ...options.map((option) =>
            h(
              "option",
              {
                key: option.id,
                value: option.id,
                "data-is-right": option.is_right ? "true" : "false",
              },
              option.text,
            ),
          ),
        ],
      );
    }

    // 渲染内容选项
    function renderContentOptionBlock(child) {
      const group = normalizeContentOptionBlock(child);
      return h(
        "span",
        {
          class: [
            "WXE-render-content-option",
            "WXE-content-option-line",
            group.options.some((option) => option.is_right) ? "is-right" : "",
          ],
          "data-type": "content-option-block",
          "data-content-option-key": group._key,
          "data-content-option-name": group.name,
          "data-content-option": JSON.stringify(group),
          "data-content-option-lane": "0",
          "data-mode": group.mode,
          style: contentOptionLineStyle(group, 0, group.options.some((option) => option.is_right)),
        },
        [
          h("span", {
            style: {
              fontSize: "inherit",
            }
          }, group.range_content || child.content || "")
        ]
      );
    }

    // 渲染块级元素
    function renderBlock(block, index) {
      // 检查是否有自定义渲染器
      if (props.components.types[block._type]) {
        return props.components.types[block._type]({ value: block });
      }
      const pluginRendered = renderPluginType(block, block.markDefs || []);
      if (pluginRendered !== undefined) return pluginRendered;

      // 默认渲染 block 类型
      if (block._type === "block") {
        const number = normalizeParagraphNumber(block.paragraphNumber);
        const style = {...(block.styles?.textAlign ? { textAlign: block.styles.textAlign } : {}),...paragraphLayoutStyle(block.layoutParagraph), ...paragraphNumberStyle(number, block.paragraphNumberStyle)};
        const children = renderChildren(block.children, block.markDefs);
        if (number !== null) children.unshift(h('span', {
          'data-wxe-paragraph-number-label': '',
          'aria-hidden': 'true',
          style: paragraphNumberLabelStyle,
        }, [h('span', { style: paragraphNumberTextStyle(block.paragraphNumberStyle) }, number)]));
        return h(
          "div",
          {
            key: block._key || index,
            class: `WXE-block-${block.style}`,
            'data-paragraph-number': number,
            'data-paragraph-number-style': number !== null && normalizeParagraphNumberAppearance(block.paragraphNumberStyle) ? JSON.stringify(normalizeParagraphNumberAppearance(block.paragraphNumberStyle)) : undefined,
            style,
          },
          children
        );
      }

      // 其他类型 (如 image, columns)
      if (block._type === "image" || block._type === "inlineImage" || block._type === "mainImage") {
        return renderImage(block);
      }
      if (block._type === "audio") {
        return renderAudio(block);
      }
      if (block._type === "video") {
        return renderVideo(block);
      }
      if (block._type === "columns") {
        return renderColumns(block);
      }
      if (block._type === 'freeLayoutContainer' || block._type === 'freeLayoutImage') {
        return renderFreeLayoutVue(block, createVueRenderContext(block.markDefs || []));
      }
      if (block._type === "flowChart") {
        return renderFlowChart(block);
      }
      if (block._type === "bulletList") {
        return h("ul", { class: "WXE-list WXE-bullet-list" }, (block.children || []).map((b, idx) => renderBlock(b, idx)));
      }
      if (block._type === "orderedList") {
        return h("ol", { class: "WXE-list WXE-ordered-list" }, (block.children || []).map((b, idx) => renderBlock(b, idx)));
      }
      if (block._type === "listItem") {
        return h("li", { class: "WXE-list-item" }, (block.children || []).map((b, idx) => renderBlock(b, idx)));
      }
      if (block._type === "table") {
        return renderTable(block);
      }
      if (block._type === "horizontalRule") {
        return h("hr", { class: "WXE-horizontal-rule" });
      }

      // 兜底：其他未知类型尝试渲染 children
      return h(
        "div",
        {
          key: block._key || index,
        },
        renderChildren(block.children || [], block.markDefs || [])
      );
    }

    // 渲染分栏
    function renderColumns(columns) {
      const layout = parseColumnsLayout(columns.styles?.layout || columns.layout, (columns.columns || []).length || 2);
      return h(
        "div",
        {
          class: "WXE-columns",
          style: {
            display: "flex",
            gap: "16px",
            width: "100%",
            margin: "16px 0",
          },
        },
        (columns.columns || []).map((col, index) => {
          const vAlign = col.styles?.verticalAlign || col.verticalAlign || 'top';
          const colStyle = {
            flex: `0 0 ${layout[index]}%`,
            minWidth: 0,
            display: 'flex',
            flexDirection: 'row',
            alignItems: 'flex-start',
          };
          
          if (vAlign === 'middle') {
            colStyle.alignItems = 'center';
          } else if (vAlign === 'bottom') {
            colStyle.alignItems = 'flex-end';
          }
          
          const innerContent = h("div", { class: "wxe-column-inner", style: { width: '100%' } }, (col.children || []).map((b, idx) => renderBlock(b, idx)));
          return h("div", { class: "WXE-column", style: colStyle }, [innerContent]);
        })
      );
    }

    function renderFlowChart(flowChart) {
      return h(FlowChartCanvas, {
        chart: flowChart,
        mode: props.flowChartMode,
        responses: props.flowChartResponses,
        "onUpdate:responses": (value) => emit("update:flowChartResponses", value),
        onBlankChange: (value) => emit("flow-chart-blank-change", value),
      });
    }

    function renderColumn(column) {
      const vAlign = column.styles?.verticalAlign || column.verticalAlign || 'top';
      const colStyle = {
        display: 'flex',
        flexDirection: 'row',
        alignItems: 'flex-start',
      };
      
      if (vAlign === 'middle') {
        colStyle.alignItems = 'center';
      } else if (vAlign === 'bottom') {
        colStyle.alignItems = 'flex-end';
      }
      
      const innerContent = h("div", { class: "wxe-column-inner", style: { width: '100%' } }, (column.children || []).map((b, idx) => renderBlock(b, idx)));
      return h("div", { class: "WXE-column", style: colStyle }, [innerContent]);
    }

    // 渲染表格
    function renderTable(table) {
      const rows = table.rows || [];
      return h(
        "div",
        {
          class: "WXE-table-wrapper",
          style: {
            overflowX: "auto",
            margin: "1em 0",
          }
        },
        h("table", {
          class: "WXE-table",
          style: {
            borderCollapse: "collapse",
            tableLayout: "fixed",
            width: "100%",
          }
        }, h("tbody", null, rows.map((row) => {
          const rowStyle = row.styles?.height ? { height: row.styles.height } : {};
          return h("tr", {
            class: "WXE-table-row",
            style: rowStyle
          }, (row.cells || []).map((cell) => {
            const isHeader = cell.type === 'header';
            const cellTag = isHeader ? 'th' : 'td';
            const bgColor = cell.styles?.backgroundColor || cell.backgroundColor || (isHeader ? '#f5f6f7' : 'transparent');
            const vAlign = cell.styles?.verticalAlign || cell.verticalAlign || 'top';
            const fontWeight = isHeader ? '500' : 'normal';
            const colwidth = cell.styles?.colwidth || cell.colwidth;
            
            const cellStyle = {
              border: "1px solid #dee0e3",
              padding: "8px 12px",
              backgroundColor: bgColor,
              verticalAlign: vAlign,
              fontWeight: fontWeight,
              minWidth: "50px",
              color: "#1f2329",
              lineHeight: "1.5",
            };
            // 确保 td/th 也能应用 height 属性
            if (row.styles?.height) {
              cellStyle.height = row.styles.height;
            }
            if (colwidth && colwidth.length > 0) {
              cellStyle.width = `${colwidth[0]}px`;
            }

            return h(cellTag, {
              class: ["WXE-table-cell", isHeader ? "WXE-table-header" : ""],
              style: cellStyle,
              colspan: cell.colspan || 1,
              rowspan: cell.rowspan || 1,
              "data-colwidth": colwidth ? colwidth.join(",") : undefined,
            }, (cell.content || []).map((b, idx) => renderBlock(b, idx)));
          }));
        })))
      );
    }

    // 主渲染函数
    const numberGutterStyle = computed(() => paragraphNumberGutterStyle(paragraphNumberGutterWidth(normalizedModelValue.value)));

    return () => {
      if (props.virtual) {
        const windowState = virtualWindow.value;
        const blocks = windowState.items.map(({ block, index }) =>
          h(
            "div",
            {
              key: block._key || index,
              ref: (element) => setVirtualBlockRef(index, element),
              "data-wxe-virtual-index": index,
            },
            [renderBlock(block, index)]
          )
        );

        return h(
          "div",
          {
            ref: virtualContainer,
            class: ["WXE-render-wrapper", "WXE-render-wrapper-virtual"],
            style: {
              ...numberGutterStyle.value,
              height: formatVirtualHeight(props.virtualHeight),
              overflowY: "auto",
              position: "relative",
            },
            onScroll: handleVirtualScroll,
          },
          [
            h(
              "div",
              {
                class: "WXE-render-virtual-spacer",
                style: {
                  height: `${windowState.totalHeight}px`,
                  position: "relative",
                },
              },
              [
                h(
                  "div",
                  {
                    class: "WXE-render-virtual-items",
                    style: {
                      transform: `translateY(${windowState.offsetTop}px)`,
                    },
                  },
                  blocks
                ),
              ]
            ),
          ]
        );
      }

      const blocks = normalizedModelValue.value.map((block, index) =>
        renderBlock(block, index)
      );

      return h("div", { class: "WXE-render-wrapper", style: numberGutterStyle.value }, blocks);
    };
  },
});
</script>

<style scoped lang="scss">
.WXE-render-wrapper {
  line-height: 1.4;
  white-space: pre-wrap; /* 保证空格不被吞噬 */
  word-break: break-word; /* 保证长文本换行 */

  .WXE-question-sequence {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    margin: 0 3px;
    color: #475569;
    user-select: none;
    white-space: nowrap;
    vertical-align: baseline;
  }

  .WXE-question-sequence-box {
    display: inline-flex;
    min-width: 24px;
    height: 22px;
    box-sizing: border-box;
    align-items: center;
    justify-content: center;
    padding: 1px 5px;
    border-bottom: 1px dashed #ef4444;
    background: #fff7f7;
    color: #dc2626;
    font-size: 13px;
    line-height: 1;
  }

  .WXE-question-sequence-separator {
    color: #64748b;
    line-height: 1;
  }

  &.WXE-render-wrapper-virtual {
    overflow-anchor: none;
  }

  .WXE-render-virtual-items {
    will-change: transform;
  }

  .WXE-block-normal {
    margin-bottom: 1em;
  }

  .WXE-block-h1 {
    font-size: 2em;
    font-weight: bold;
    margin-bottom: 0.5em;
  }

  .WXE-block-h2 {
    font-size: 1.5em;
    font-weight: bold;
    margin-bottom: 0.5em;
  }

  .WXE-block-h3 {
    font-size: 1.2em;
    font-weight: bold;
    margin-bottom: 0.5em;
  }

  .WXE-block-h4,
  .WXE-block-h5,
  .WXE-block-h6 {
    font-size: 1em;
    font-weight: bold;
    margin-bottom: 0.5em;
  }

  .WXE-block-blockquote {
    border-left: 4px solid #e2e8f0;
    padding-left: 1em;
    margin-bottom: 1em;
    color: #64748b;
  }

  .WXE-code-block {
    margin-bottom: 1em;
    border-radius: 8px;
    overflow: hidden;
    border: 1px solid #e2e8f0;
  }

  .WXE-code-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 0.5em 1em;
    background-color: #f1f5f9;
    border-bottom: 1px solid #e2e8f0;
    font-size: 0.85em;
  }

  .WXE-code-filename {
    color: #475569;
    font-weight: 500;
  }

  .WXE-code-language {
    color: #64748b;
    font-family: "Fira Code", Consolas, monospace;
  }

  .WXE-code-content {
    background-color: #f8fafc;
    padding: 1em;
    overflow-x: auto;
    margin: 0;
  }

  code {
    background-color: #f1f5f9;
    padding: 0.2em 0.4em;
    border-radius: 4px;
    font-family: "Fira Code", Consolas, monospace;
    font-size: 0.9em;
  }

  .WXE-latex-mixed {
    white-space: pre-wrap;
  }

  .WXE-latex-mixed-text {
    display: inline;
    vertical-align: baseline;
  }

  .WXE-latex-mixed .katex {
    vertical-align: baseline;
  }

  .WXE-latex-formula-inline {
    display: inline;
    vertical-align: baseline;
  }

  .WXE-latex-formula-block {
    display: block;
    width: 100%;
    margin: 0.75em 0;
    text-align: center;
  }

  .WXE-latex-formula-block :deep(.katex-display) {
    margin: 0;
    overflow-x: auto;
    overflow-y: hidden;
  }

  .WXE-list {
    margin: 1em 0;
    padding-left: 2em;
  }

  .WXE-bullet-list {
    list-style-type: disc;
  }

  .WXE-ordered-list {
    list-style-type: decimal;
  }

  .WXE-list-item {
    margin-bottom: 0.5em;
  }

  .WXE-horizontal-rule {
    border: none;
    border-top: 2px solid #e2e8f0;
    margin: 2em 0;
  }

  .WXE-table-wrapper {
    overflow-x: auto;
    margin: 1em 0;
  }

  .WXE-table {
    border-collapse: collapse;
    table-layout: fixed;
    width: 100%;

    th, td {
      border: 1px solid #dee0e3;
      padding: 8px 12px;
      vertical-align: top;
      min-width: 50px;
      color: #1f2329;
      line-height: 1.5;
    }

    th {
      background-color: #f5f6f7;
      font-weight: 500;
    }
  }

  .WXE-blank {
    position: relative;
  }

  .WXE-blank-input {
    font-size: inherit;
    font-family: inherit;
  }

  .WXE-image-blank-image {
    vertical-align: top;
  }

  .WXE-image-blank-region {
    user-select: none;
  }

  .WXE-image-blank-region.is-correct {
    border-color: #16a34a !important;
    border-bottom-color: #15803d !important;
    color: #15803d !important;
    background: #f0fdf4 !important;
  }

  .WXE-image-blank-region.is-wrong {
    border-color: #dc2626 !important;
    border-bottom-color: #b91c1c !important;
    color: #b91c1c !important;
    background: #fef2f2 !important;
  }

  .WXE-render-content-option {
    --wxe-copt-hover-bg: rgba(219, 234, 254, 0.5);
    --wxe-copt-line: #60a5fa;
    --wxe-copt-line-size: 2px;
    --wxe-copt-lane-offset: 0px;
    --wxe-copt-track-space: 5px;
    color: inherit;
    background-color: transparent;
    cursor: pointer;

    &.WXE-content-option-line {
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

    &.is-right {
      font-weight: 700;
    }

    &:hover:not(.is-selected) {
      background-color: var(--wxe-copt-hover-bg) !important;
    }

    &.is-selected {
      background-color: var(--wxe-copt-hover-bg) !important;
      color: inherit !important;
    }
  }
}
</style>
