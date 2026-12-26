<template>
  <div class="WXE-flow-canvas-shell" :class="`is-${mode}`">
    <div
      class="WXE-flow-canvas"
      :style="canvasStyle"
      role="img"
      aria-label="流程图"
    >
      <svg
        class="WXE-flow-edges"
        :viewBox="`0 0 ${normalized.canvas.width} ${normalized.canvas.height}`"
        preserveAspectRatio="none"
        aria-hidden="true"
      >
        <defs>
          <marker
            :id="endMarkerId"
            viewBox="0 0 10 10"
            refX="9"
            refY="5"
            markerWidth="7"
            markerHeight="7"
            orient="auto-start-reverse"
          >
            <path d="M 0 0 L 10 5 L 0 10 z" fill="context-stroke" />
          </marker>
          <marker
            :id="startMarkerId"
            viewBox="0 0 10 10"
            refX="1"
            refY="5"
            markerWidth="7"
            markerHeight="7"
            orient="auto-start-reverse"
          >
            <path d="M 10 0 L 0 5 L 10 10 z" fill="context-stroke" />
          </marker>
        </defs>
        <path
          v-for="edge in normalized.edges"
          :key="edge._key"
          class="WXE-flow-edge"
          :d="edgePath(edge)"
          fill="none"
          :stroke="edge.styles?.color || '#475569'"
          :stroke-width="edge.styles?.width || 1.5"
          :stroke-dasharray="edge.styles?.dashed ? '7 5' : undefined"
          :marker-start="edge.arrow === 'both' ? `url(#${startMarkerId})` : undefined"
          :marker-end="edge.arrow === 'end' || edge.arrow === 'both' ? `url(#${endMarkerId})` : undefined"
          vector-effect="non-scaling-stroke"
        />
      </svg>

      <div
        v-for="node in normalized.nodes"
        :key="node._key"
        class="WXE-flow-node"
        :class="`is-${node.shape}`"
        :style="nodeStyle(node)"
        :data-node-key="node._key"
      >
        <div class="WXE-flow-node-content">
          <template v-for="child in node.children" :key="child._key">
            <span
              v-if="child._type === 'span'"
              :class="inlineSpanClass(child)"
            >{{ child.text }}</span>
            <span v-else-if="child._type === 'wordBlank'" class="WXE-flow-word-blank">
              [{{ child.original || child.id || '' }}]
            </span>
            <FlowBlank
              v-else-if="child._type === 'normalBlank'"
              :blank="child"
              :mode="mode"
              :value="responseValue(child.id)"
              :label="blankLabel(child.id)"
              @input="setResponse(child.id, $event, 'input')"
              @drop-answer="setResponse(child.id, $event, 'drag')"
            />
            <span v-else>{{ child.text || child.value || '' }}</span>
          </template>
        </div>
      </div>

      <div
        v-for="edge in edgesWithLabels"
        :key="`${edge._key}-label`"
        class="WXE-flow-edge-label"
        :style="edgeLabelStyle(edge)"
      >
        <template v-for="child in edge.label?.children || []" :key="child._key">
          <span v-if="child._type === 'span'" :class="inlineSpanClass(child)">{{ child.text }}</span>
          <span v-else-if="child._type === 'wordBlank'" class="WXE-flow-word-blank">[{{ child.original || child.id || '' }}]</span>
          <FlowBlank
            v-else-if="child._type === 'normalBlank'"
            :blank="child"
            :mode="mode"
            :value="responseValue(child.id)"
            :label="blankLabel(child.id)"
            @input="setResponse(child.id, $event, 'input')"
            @drop-answer="setResponse(child.id, $event, 'drag')"
          />
        </template>
      </div>
    </div>

    <div v-if="mode === 'answer' && normalized.answerBank.length" class="WXE-flow-answer-bank">
      <span class="WXE-flow-answer-bank-label">备选答案</span>
      <button
        v-for="item in normalized.answerBank"
        :key="item._key"
        type="button"
        class="WXE-flow-answer-item"
        draggable="true"
        @dragstart="startAnswerDrag($event, item)"
        @click="selectAnswer(item)"
      >
        {{ item.label }}
      </button>
      <span v-if="selectedAnswer" class="WXE-flow-answer-tip">
        已选择“{{ selectedAnswer.label }}”，再点击一个空格即可填入
      </span>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, defineComponent, h, ref } from "vue";
import {
  getFlowChartEdgeLabelPoint,
  getFlowChartEdgePath,
  layoutFlowChart,
  normalizeFlowChart,
  type FlowChartAnswerBankItem,
  type FlowChartBlank,
  type FlowChartEdgeData,
  type FlowChartNodeData,
} from "../utils/flowChart";
import { getNumberedFlowChartBlanks } from "../utils/normalBlankSequence";

const props = withDefaults(defineProps<{
  chart: Record<string, any>;
  mode?: "display" | "answer" | "review";
  responses?: Record<string, string>;
  /** 保留兼容：填空改为显示 id 后不再参与顺序编号 */
  normalBlankStartIndex?: number;
}>(), {
  mode: "display",
  responses: () => ({}),
  normalBlankStartIndex: 0,
});

const emit = defineEmits<{
  (event: "update:responses", value: Record<string, string>): void;
  (event: "blank-change", value: { id: string; value: string; source: "drag" | "input" }): void;
}>();

const normalized = computed(() => layoutFlowChart(normalizeFlowChart(props.chart)));
const blankLabels = computed(() => new Map(
  getNumberedFlowChartBlanks(normalized.value).map((blank) => [
    String(blank.id || blank._key || ""),
    String(blank.id || blank._key || ""),
  ]),
));
const markerSeed = Math.random().toString(36).slice(2, 9);
const endMarkerId = `wxe-flow-arrow-end-${markerSeed}`;
const startMarkerId = `wxe-flow-arrow-start-${markerSeed}`;
const selectedAnswer = ref<FlowChartAnswerBankItem | null>(null);

const FlowBlank = defineComponent({
  name: "FlowChartBlankRender",
  props: {
    blank: { type: Object, required: true },
    mode: { type: String, required: true },
    value: { type: String, default: "" },
    label: { type: String, default: "" },
  },
  emits: ["input", "drop-answer"],
  setup(blankProps, { emit: blankEmit }) {
    const normalizedAnswer = (value: unknown) => String(value || "").trim().toLocaleLowerCase();
    const isCorrect = computed(() => {
      const blank = blankProps.blank as FlowChartBlank;
      const accepted = [blank.answer, ...(blank.acceptedAnswers || [])]
        .map(normalizedAnswer)
        .filter(Boolean);
      return Boolean(accepted.length && accepted.includes(normalizedAnswer(blankProps.value)));
    });
    const handleDrop = (event: DragEvent) => {
      event.preventDefault();
      if ((blankProps.blank as FlowChartBlank).allowDrag === false) return;
      const value = event.dataTransfer?.getData("application/x-weixue-flow-answer")
        || event.dataTransfer?.getData("text/plain")
        || "";
      if (value) blankEmit("drop-answer", value);
    };
    const handleClick = () => {
      if (!selectedAnswer.value || (blankProps.blank as FlowChartBlank).allowDrag === false) return;
      blankEmit("drop-answer", selectedAnswer.value.value);
      selectedAnswer.value = null;
    };
    return () => {
      const blank = blankProps.blank as FlowChartBlank;
      const style = { minWidth: `${Math.max(32, Number(blank.minWidth || 96))}px` };
      const common = {
        class: [
          "WXE-flow-blank",
          `is-${blank.presentation || "dotted"}`,
          blankProps.mode === "review" ? (isCorrect.value ? "is-correct" : "is-wrong") : "",
        ],
        style,
        "data-blank-id": blank.id,
        onDragover: (event: DragEvent) => event.preventDefault(),
        onDrop: handleDrop,
        onClick: handleClick,
      };
      if (blankProps.mode === "answer" || blankProps.mode === "review") {
        return h("span", common, [
          h("input", {
            value: blankProps.value,
            disabled: blankProps.mode === "review" || blank.allowInput === false,
            placeholder: blank.placeholder || "",
            "aria-label": "流程图填空",
            onInput: (event: Event) => blankEmit("input", (event.target as HTMLInputElement).value),
          }),
        ]);
      }
      return h("span", common, [h("span", { class: "WXE-flow-blank-placeholder" }, blank.placeholder || blankProps.label)]);
    };
  },
});

const canvasStyle = computed(() => ({
  aspectRatio: `${normalized.value.canvas.width} / ${normalized.value.canvas.height}`,
  minWidth: normalized.value.canvas.width > 1100 ? "720px" : "560px",
}));

const edgesWithLabels = computed(() => normalized.value.edges.filter((edge) => edge.label?.children?.length));

function nodeStyle(node: FlowChartNodeData) {
  const canvas = normalized.value.canvas;
  const borderColor = node.styles?.borderColor || "#64748b";
  const borderWidth = Number(node.styles?.borderWidth ?? (node.shape === "none" ? 0 : 1.5));
  const backgroundColor = node.styles?.backgroundColor || (node.shape === "none" ? "transparent" : "#ffffff");
  return {
    left: `${node.bounds.x / canvas.width * 100}%`,
    top: `${node.bounds.y / canvas.height * 100}%`,
    width: `${node.bounds.width / canvas.width * 100}%`,
    height: `${node.bounds.height / canvas.height * 100}%`,
    borderColor,
    borderWidth: `${borderWidth}px`,
    backgroundColor,
    "--flow-node-border-color": borderColor,
    "--flow-node-border-width": `${borderWidth}px`,
    "--flow-node-background": backgroundColor,
    color: node.styles?.color || "#0f172a",
    textAlign: node.styles?.textAlign || "center",
    fontSize: `${Number(node.styles?.fontSize || 16)}px`,
    fontWeight: Number(node.styles?.fontWeight || 400),
  };
}

function edgePath(edge: FlowChartEdgeData) {
  return getFlowChartEdgePath(edge, normalized.value.nodes);
}

function edgeLabelStyle(edge: FlowChartEdgeData) {
  const point = getFlowChartEdgeLabelPoint(edge, normalized.value.nodes);
  return {
    left: `${point.x / normalized.value.canvas.width * 100}%`,
    top: `${point.y / normalized.value.canvas.height * 100}%`,
  };
}

function inlineSpanClass(child: any) {
  return {
    "is-strong": child.marks?.includes("strong"),
    "is-em": child.marks?.includes("em"),
    "is-underline": child.marks?.includes("underline"),
    "is-strike": child.marks?.includes("strike"),
    "is-code": child.marks?.includes("code"),
  };
}

function responseValue(id: string) {
  return String(props.responses?.[id] || "");
}

function blankLabel(id: string) {
  return blankLabels.value.get(String(id || "")) || String(id || "");
}

function setResponse(id: string, value: string, source: "drag" | "input") {
  if (props.mode !== "answer") return;
  const next = { ...(props.responses || {}), [id]: value };
  emit("update:responses", next);
  emit("blank-change", { id, value, source });
}

function startAnswerDrag(event: DragEvent, item: FlowChartAnswerBankItem) {
  event.dataTransfer?.setData("application/x-weixue-flow-answer", item.value);
  event.dataTransfer?.setData("text/plain", item.value);
  if (event.dataTransfer) event.dataTransfer.effectAllowed = "copy";
}

function selectAnswer(item: FlowChartAnswerBankItem) {
  selectedAnswer.value = selectedAnswer.value?._key === item._key ? null : item;
}
</script>

<style scoped>
.WXE-flow-canvas-shell {
  width: 100%;
  overflow-x: auto;
}

.WXE-flow-canvas {
  position: relative;
  width: 100%;
  overflow: hidden;
  background: #fff;
}

.WXE-flow-edges {
  position: absolute;
  z-index: 1;
  inset: 0;
  width: 100%;
  height: 100%;
  overflow: visible;
  pointer-events: none;
}

.WXE-flow-node {
  position: absolute;
  z-index: 2;
  display: flex;
  box-sizing: border-box;
  border-style: solid;
  align-items: center;
  justify-content: center;
  padding: 6px 10px;
  line-height: 1.35;
  overflow: visible;
}

.WXE-flow-node.is-roundedRectangle { border-radius: 8px; }
.WXE-flow-node.is-ellipse { border-radius: 50%; }
.WXE-flow-node.is-terminator { border-radius: 999px; }
.WXE-flow-node.is-none { border-color: transparent !important; }
.WXE-flow-node.is-junction {
  border-radius: 50%;
  padding: 0;
  background: #475569 !important;
}
.WXE-flow-node.is-diamond {
  position: absolute;
  border-color: transparent !important;
  border-width: 0 !important;
  background: transparent !important;
  clip-path: none;
  padding: 16px 26px;
}
.WXE-flow-node.is-diamond::before,
.WXE-flow-node.is-diamond::after {
  position: absolute;
  inset: 0;
  display: block;
  content: "";
  pointer-events: none;
  clip-path: polygon(50% 0, 100% 50%, 50% 100%, 0 50%);
}
.WXE-flow-node.is-diamond::before { background: var(--flow-node-border-color); }
.WXE-flow-node.is-diamond::after {
  inset: var(--flow-node-border-width);
  background: var(--flow-node-background);
}

.WXE-flow-node-content {
  position: relative;
  z-index: 1;
  width: 100%;
  white-space: pre-wrap;
  overflow-wrap: anywhere;
}

.WXE-flow-edge-label {
  position: absolute;
  z-index: 3;
  display: inline-flex;
  align-items: center;
  transform: translate(-50%, -50%);
  padding: 2px 5px;
  background: #fff;
  line-height: 1.3;
  white-space: pre-wrap;
}

.WXE-flow-blank {
  position: relative;
  display: inline-flex;
  min-width: 72px;
  min-height: 24px;
  box-sizing: border-box;
  align-items: center;
  justify-content: center;
  margin: 0 3px;
  padding: 7px 14px;
  vertical-align: baseline;
  border: 2px solid #fecaca;
  border-bottom: 3px solid #ef4444;
  border-radius: 7px;
  color: #dc2626;
  background: #fff7f7;
  font-weight: 600;
  line-height: 1.25;
}
.WXE-flow-blank:hover { background: #fee2e2; border-color: #fca5a5; }
.WXE-flow-blank.is-correct { border-color: #16a34a; border-bottom-color: #15803d; color: #15803d; background: #f0fdf4; }
.WXE-flow-blank.is-wrong { border-color: #dc2626; border-bottom-color: #b91c1c; color: #b91c1c; background: #fef2f2; }
.WXE-flow-blank input {
  width: 100%;
  min-width: 0;
  height: 24px;
  box-sizing: border-box;
  border: 0;
  outline: 0;
  padding: 1px 4px;
  background: transparent;
  color: inherit;
  text-align: center;
  font: inherit;
}
.WXE-flow-blank-placeholder { min-height: 1em; }

.is-strong { font-weight: 700; }
.is-em { font-style: italic; }
.is-underline { text-decoration: underline; }
.is-strike { text-decoration: line-through; }
.is-code { padding: 1px 3px; border-radius: 3px; background: #f1f5f9; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; }
.WXE-flow-word-blank { display: inline-block; margin: 0 3px; padding: 0 4px 2px; border-bottom: 2.5px solid #7c3aed; color: #7c3aed; font-weight: 500; }

.WXE-flow-answer-bank {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 12px;
  padding: 10px 12px;
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  background: #f8fafc;
}
.WXE-flow-answer-bank-label { color: #475569; font-size: 13px; }
.WXE-flow-answer-item {
  border: 1px solid #93c5fd;
  border-radius: 6px;
  padding: 5px 10px;
  background: #eff6ff;
  color: #1d4ed8;
  cursor: grab;
}
.WXE-flow-answer-tip { width: 100%; color: #64748b; font-size: 12px; }

@media (max-width: 640px) {
  .WXE-flow-canvas { min-width: 560px !important; }
}
</style>
