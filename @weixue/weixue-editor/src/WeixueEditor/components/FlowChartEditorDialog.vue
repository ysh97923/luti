<template>
  <div class="WXE-flow-editor-mask" @mousedown.self="$emit('cancel')">
    <section class="WXE-flow-editor-dialog" role="dialog" aria-modal="true" aria-label="流程图编辑器" @mousedown="closeContextMenu">
      <header class="WXE-flow-editor-header">
        <div>
          <strong>{{ editing ? '编辑流程图题' : '插入流程图题' }}</strong>
          <span>{{ draft.nodes.length }} 个节点 · {{ draft.edges.length }} 条连线</span>
        </div>
        <div class="WXE-flow-editor-header-actions">
          <label>
            初始模板
            <select v-model="template" @change="applyTemplate">
              <option value="linear">线性流程</option>
              <option value="rail">侧边工序</option>
              <option value="branch">判断分支</option>
              <option value="cycle">循环流程</option>
              <option value="textBranch">文字分支</option>
              <option value="blank">空白画布</option>
            </select>
          </label>
          <button type="button" @click="$emit('cancel')">关闭</button>
        </div>
      </header>

      <div class="WXE-flow-editor-body">
        <aside class="WXE-flow-editor-toolbox">
          <h3>添加节点</h3>
          <div class="WXE-flow-node-tool-grid">
            <button type="button" class="WXE-flow-node-tool" title="添加文字节点" @click="addNode('none')">
              <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 5h14M12 5v14M8 19h8" /></svg>
              <span>文字</span>
            </button>
            <button type="button" class="WXE-flow-node-tool" title="添加矩形节点" @click="addNode('rectangle')">
              <svg viewBox="0 0 24 24" aria-hidden="true"><rect x="4" y="5" width="16" height="14" rx="1" /></svg>
              <span>矩形</span>
            </button>
            <button type="button" class="WXE-flow-node-tool" title="添加圆角矩形节点" @click="addNode('roundedRectangle')">
              <svg viewBox="0 0 24 24" aria-hidden="true"><rect x="4" y="5" width="16" height="14" rx="4" /></svg>
              <span>圆角矩形</span>
            </button>
            <button type="button" class="WXE-flow-node-tool" title="添加菱形判断节点" @click="addNode('diamond')">
              <svg viewBox="0 0 24 24" aria-hidden="true"><path d="m12 3 8 9-8 9-8-9 8-9Z" /></svg>
              <span>菱形判断</span>
            </button>
            <button type="button" class="WXE-flow-node-tool" title="添加圆形/椭圆节点" @click="addNode('ellipse')">
              <svg viewBox="0 0 24 24" aria-hidden="true"><ellipse cx="12" cy="12" rx="8" ry="6" /></svg>
              <span>圆形/椭圆</span>
            </button>
            <button type="button" class="WXE-flow-node-tool" title="添加起止节点" @click="addNode('terminator')">
              <svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="6" width="18" height="12" rx="6" /></svg>
              <span>起止节点</span>
            </button>
          </div>

        </aside>

        <main class="WXE-flow-editor-workspace">
          <div v-if="connectFrom" class="WXE-flow-connect-tip">
            正在从“{{ nodeSummary(connectFrom) }}”连线：拖动至另一个节点后松开，按取消停止。
            <button type="button" @click="cancelConnect">取消</button>
          </div>
          <div class="WXE-flow-canvas-controls" aria-label="画布缩放">
            <button type="button" title="缩小画布" aria-label="缩小画布" @click="setCanvasZoom(canvasZoom - 0.1)">−</button>
            <span>{{ canvasZoomPercent }}%</span>
            <button type="button" title="放大画布" aria-label="放大画布" @click="setCanvasZoom(canvasZoom + 0.1)">＋</button>
            <button type="button" title="重置画布比例" aria-label="重置画布比例" @click="resetCanvasZoom">重置</button>
          </div>
          <div
            ref="scrollRef"
            class="WXE-flow-editor-scroll"
            :class="{ 'is-panning': panState.active }"
            @wheel.prevent="handleCanvasWheel"
          >
            <div class="WXE-flow-editor-canvas-stage" :style="canvasStageStyle">
              <div
                ref="canvasRef"
                class="WXE-flow-editor-canvas"
                :style="editorCanvasStyle"
                @pointerdown="startCanvasPan"
                @click.self="clearSelection"
              >
              <svg
                class="WXE-flow-editor-edges"
                :viewBox="`0 0 ${editorCanvasSize.width} ${editorCanvasSize.height}`"
                preserveAspectRatio="none"
              >
                <defs>
                  <marker :id="endMarkerId" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
                    <path d="M 0 0 L 10 5 L 0 10 z" fill="context-stroke" />
                  </marker>
                  <marker :id="startMarkerId" viewBox="0 0 10 10" refX="1" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
                    <path d="M 10 0 L 0 5 L 10 10 z" fill="context-stroke" />
                  </marker>
                </defs>
                <path
                  v-for="edge in draft.edges"
                  :key="edge._key"
                  class="WXE-flow-editor-edge-hit"
                  :d="edgePath(edge)"
                  fill="none"
                  stroke="transparent"
                  stroke-width="14"
                  @mousedown.stop.prevent="selectEdge(edge._key)"
                  @contextmenu.stop.prevent="openEdgeContextMenu($event, edge._key)"
                />
                <path
                  v-for="edge in draft.edges"
                  :key="`${edge._key}-visible`"
                  class="WXE-flow-editor-edge"
                  :class="{ selected: selectedEdgeKey === edge._key }"
                  :d="edgePath(edge)"
                  fill="none"
                  :stroke="selectedEdgeKey === edge._key ? '#2563eb' : edge.styles?.color || '#475569'"
                  :stroke-width="selectedEdgeKey === edge._key ? 2.5 : edge.styles?.width || 1.5"
                  :stroke-dasharray="edge.styles?.dashed ? '7 5' : undefined"
                  :marker-start="edge.arrow === 'both' ? `url(#${startMarkerId})` : undefined"
                  :marker-end="edge.arrow === 'end' || edge.arrow === 'both' ? `url(#${endMarkerId})` : undefined"
                  vector-effect="non-scaling-stroke"
                />
                <path
                  v-if="connectionDrag.active"
                  class="WXE-flow-editor-connection-preview"
                  :d="connectionPreviewPath"
                  fill="none"
                  stroke="#2563eb"
                  stroke-width="2"
                  stroke-dasharray="6 4"
                  pointer-events="none"
                />
              </svg>

              <template v-for="node in displayNodes" :key="node._key">
                <button
                  type="button"
                  class="WXE-flow-editor-node"
                  :data-flow-node-key="node._key"
                  :class="[`is-${node.shape}`, { selected: selectedNodeKey === node._key }]"
                  :style="nodeStyle(node)"
                  @pointerdown="startNodeDrag($event, node)"
                  @click.stop="selectOrConnectNode(node._key)"
                  @contextmenu.stop.prevent="openNodeContextMenu($event, node._key)"
                  @dblclick.stop
                >
                  <span class="WXE-flow-editor-node-content">
                    <template v-for="child in node.children" :key="child._key">
                      <span v-if="child._type === 'span'" :class="inlineSpanClass(child)">{{ child.text }}</span>
                      <span v-else-if="child._type === 'wordBlank'" class="WXE-flow-editor-word-blank">[{{ child.original || child.id || '' }}]</span>
                      <span
                        v-else-if="child._type === 'normalBlank'"
                        class="WXE-flow-editor-blank"
                        :class="`is-${child.presentation || 'dotted'}`"
                        :style="{ minWidth: `${child.minWidth || 96}px` }"
                      >{{ child.placeholder || flowBlankLabel(child) }}</span>
                    </template>
                  </span>
                  <span
                    class="WXE-flow-node-resizer"
                    role="button"
                    tabindex="0"
                    aria-label="调整节点大小"
                    title="拖动调整节点大小"
                    @pointerdown.stop.prevent="startNodeResize($event, node)"
                  />
                </button>
                <div
                  class="WXE-flow-node-handles"
                  :class="{ active: connectFrom === node._key }"
                  :style="nodeHandleStyle(node)"
                  @pointerdown.stop
                  @contextmenu.stop.prevent="openNodeContextMenu($event, node._key)"
                >
                  <span
                    v-for="anchor in nodeAnchors"
                    :key="anchor.value"
                    class="WXE-flow-node-handle"
                    :class="`is-${anchor.value}`"
                    :data-flow-node-key="node._key"
                    :data-flow-anchor="anchor.value"
                    role="button"
                    tabindex="0"
                    :aria-label="`从${anchor.label}连接节点`"
                    :title="`从${anchor.label}连接`"
                    @pointerdown.stop.prevent="startNodeConnectionDrag($event, node._key, anchor.value)"
                    @keydown.enter.stop.prevent="handleNodeAnchorClick(node._key, anchor.value)"
                  />
                </div>
              </template>

              <button
                v-for="edge in edgesWithLabels"
                :key="`${edge._key}-label`"
                type="button"
                class="WXE-flow-editor-edge-label"
                :class="{ selected: selectedEdgeKey === edge._key }"
                :style="edgeLabelStyle(edge)"
                @click.stop="selectEdge(edge._key)"
                @contextmenu.stop.prevent="openEdgeContextMenu($event, edge._key)"
              >
                <template v-for="child in edge.label?.children || []" :key="child._key">
                  <span v-if="child._type === 'span'" :class="inlineSpanClass(child)">{{ child.text }}</span>
                  <span v-else-if="child._type === 'wordBlank'" class="WXE-flow-editor-word-blank">[{{ child.original || child.id || '' }}]</span>
                  <span
                    v-else-if="child._type === 'normalBlank'"
                    class="WXE-flow-editor-blank"
                    :class="`is-${child.presentation || 'dotted'}`"
                    :style="{ minWidth: `${child.minWidth || 96}px` }"
                  >{{ child.placeholder || flowBlankLabel(child) }}</span>
                </template>
              </button>

              <div
                v-if="contextMenu.visible"
                class="WXE-flow-context-menu"
                :style="{
                  left: `${contextMenu.x}px`,
                  top: `${contextMenu.y}px`,
                  transform: `scale(${1 / canvasZoom})`,
                  transformOrigin: 'top left',
                }"
                @mousedown.stop
              >
                <template v-if="contextMenu.nodeKey">
                  <button type="button" @click="contextConnectNode">从此节点连线</button>
                  <button type="button" @click="contextDuplicateNode">复制节点</button>
                  <button type="button" class="danger" @click="contextDeleteNode">删除节点</button>
                </template>
                <template v-else-if="contextMenu.edgeKey">
                  <button type="button" class="danger" @click="contextDeleteEdge">删除连线</button>
                </template>
              </div>
              </div>
            </div>
          </div>
        </main>

        <aside class="WXE-flow-editor-properties">
          <template v-if="!selectedEdge">
            <h3>节点属性</h3>
            <div class="WXE-flow-properties-body" :class="{ 'is-disabled': !selectedNode }">
            <label>图形
              <select v-model="propertiesNode.shape">
                <option value="none">无边框文字</option>
                <option value="rectangle">矩形</option>
                <option value="roundedRectangle">圆角矩形</option>
                <option value="diamond">菱形判断</option>
                <option value="ellipse">圆形/椭圆</option>
                <option value="terminator">起止节点</option>
                <option value="junction">连接点</option>
              </select>
            </label>
            <div class="WXE-flow-form-group">
              <label>内容</label>
              <FlowChartInlineEditor
                v-if="selectedNode"
                :key="`node-editor-${propertiesNode._key}`"
                :model-value="selectedNodeContent"
                :source-key="propertiesNode._key"
                :normal-blank-start-index="selectedNodeBlankStartIndex"
                @update:model-value="updateSelectedNodeContent"
              />
            </div>

            <div class="WXE-flow-property-grid">
              <label>X <input v-model.number="propertiesNode.bounds.x" type="number" min="0" /></label>
              <label>Y <input v-model.number="propertiesNode.bounds.y" type="number" min="0" /></label>
              <label>宽 <input v-model.number="propertiesNode.bounds.width" type="number" min="12" /></label>
              <label>高 <input v-model.number="propertiesNode.bounds.height" type="number" min="12" /></label>
            </div>
            <div class="WXE-flow-property-grid">
              <label>字号 <input v-model.number="propertiesNode.styles.fontSize" type="number" min="10" max="48" /></label>
              <label>字重
                <select v-model.number="propertiesNode.styles.fontWeight">
                  <option :value="400">常规</option>
                  <option :value="600">半粗</option>
                  <option :value="700">加粗</option>
                </select>
              </label>
              <label>对齐
                <select v-model="propertiesNode.styles.textAlign">
                  <option value="left">左</option>
                  <option value="center">中</option>
                  <option value="right">右</option>
                </select>
              </label>
            </div>
            <WordBlankSettings :blanks="selectedNodeWordBlanks" />
            </div>
            <p v-if="!selectedNode" class="WXE-flow-empty-tip">当前未选中节点，属性暂不可编辑；点击画布中的节点后即可修改。</p>
          </template>

          <template v-else>
            <h3>连线属性</h3>
            <label>线型
              <select v-model="selectedEdge.route">
                <option value="straight">直线</option>
                <option value="orthogonal">正交折线</option>
                <option value="bezier">曲线</option>
              </select>
            </label>
            <label>箭头
              <select v-model="selectedEdge.arrow">
                <option value="none">无箭头</option>
                <option value="end">尾部箭头</option>
                <option value="both">双向箭头</option>
              </select>
            </label>
            <div class="WXE-flow-property-grid">
              <label>起点
                <select v-model="selectedEdge.source.anchor">
                  <option v-for="anchor in anchors" :key="anchor.value" :value="anchor.value">{{ anchor.label }}</option>
                </select>
              </label>
              <label>终点
                <select v-model="selectedEdge.target.anchor">
                  <option v-for="anchor in anchors" :key="anchor.value" :value="anchor.value">{{ anchor.label }}</option>
                </select>
              </label>
            </div>
            <h3>折点/曲线控制点</h3>
            <div v-for="(point, index) in selectedEdge.waypoints || []" :key="index" class="WXE-flow-waypoint-row">
              <input v-model.number="point.x" type="number" aria-label="控制点 X" />
              <input v-model.number="point.y" type="number" aria-label="控制点 Y" />
              <button type="button" class="danger-icon" title="删除控制点" @click="removeEdgeWaypoint(index)">×</button>
            </div>
            <button type="button" class="primary-soft" @click="addEdgeWaypoint">＋添加控制点</button>
            <div class="WXE-flow-form-group">
              <label>连线文字/填空</label>
              <FlowChartInlineEditor
                :key="`edge-editor-${selectedEdge._key}`"
                :model-value="selectedEdgeContent"
                :source-key="selectedEdge._key"
                :normal-blank-start-index="selectedEdgeBlankStartIndex"
                @update:model-value="updateSelectedEdgeContent"
              />
            </div>
            <div class="WXE-flow-property-grid">
              <label>位置 <input v-model.number="selectedEdge.label.position" type="number" min="0" max="1" step="0.05" /></label>
              <label>水平偏移 <input v-model.number="selectedEdge.label.offsetX" type="number" /></label>
              <label>垂直偏移 <input v-model.number="selectedEdge.label.offsetY" type="number" /></label>
            </div>
            <WordBlankSettings :blanks="selectedEdgeWordBlanks" />
          </template>

        </aside>
      </div>

      <footer class="WXE-flow-editor-footer">
        <span>提示：双击流程图块可再次编辑；保存后可使用主编辑器撤销。</span>
        <div>
          <button type="button" @click="$emit('cancel')">取消</button>
          <button type="button" class="primary" @click="save">保存流程图</button>
        </div>
      </footer>
    </section>
  </div>
</template>

<script setup lang="ts">
import { computed, defineComponent, h, nextTick, onBeforeUnmount, onMounted, reactive, ref } from "vue";
import FlowChartInlineEditor from "./FlowChartInlineEditor.vue";
import {
  createFlowChartEdge,
  createFlowChartNode,
  createFlowChartTemplate,
  generateFlowChartKey,
  getFlowChartEdgeLabelPoint,
  getFlowChartEdgePath,
  getFlowChartNodeAnchor,
  layoutFlowChart,
  normalizeFlowChart,
  type FlowChartAnchor,
  type FlowChartBlank,
  type FlowChartData,
  type FlowChartEdgeData,
  type FlowChartNodeData,
  type FlowChartShape,
  type FlowChartTemplate,
  type FlowChartWordBlank,
  type FlowChartWordBlankOption,
} from "../utils/flowChart";
import {
  countNumberedNormalBlankChildren,
  getNumberedFlowChartBlanks,
  normalizeNormalBlankStartIndex,
} from "../utils/normalBlankSequence";

const props = withDefaults(defineProps<{
  modelValue: FlowChartData | Record<string, any>;
  editing?: boolean;
  normalBlankStartIndex?: number;
}>(), { editing: false, normalBlankStartIndex: 0 });

const emit = defineEmits<{
  (event: "save", value: FlowChartData): void;
  (event: "cancel"): void;
}>();

const draft = reactive<FlowChartData>(normalizeFlowChart(structuredCloneSafe(props.modelValue)));
const template = ref<FlowChartTemplate>(props.editing ? "blank" : "linear");
const selectedNodeKey = ref("");
const selectedEdgeKey = ref("");
const connectFrom = ref("");
const connectFromAnchor = ref<FlowChartAnchor | null>(null);
const contextMenu = reactive({
  visible: false,
  x: 0,
  y: 0,
  nodeKey: "",
  edgeKey: "",
});
const connectionDrag = reactive({
  active: false,
  sourceKey: "",
  sourceAnchor: "auto" as FlowChartAnchor,
  pointerId: null as number | null,
  x: 0,
  y: 0,
});
const canvasRef = ref<HTMLElement | null>(null);
const scrollRef = ref<HTMLElement | null>(null);
const viewportSize = reactive({ width: 0, height: 0 });
const canvasZoom = ref(1);
const panState = reactive({
  active: false,
  pointerId: null as number | null,
  startX: 0,
  startY: 0,
  scrollLeft: 0,
  scrollTop: 0,
});
const resizeState = reactive({
  active: false,
  pointerId: null as number | null,
  key: "",
  startX: 0,
  startY: 0,
  originWidth: 0,
  originHeight: 0,
  scaleX: 1,
  scaleY: 1,
});
const markerSeed = Math.random().toString(36).slice(2, 9);
const endMarkerId = `wxe-flow-edit-end-${markerSeed}`;
const startMarkerId = `wxe-flow-edit-start-${markerSeed}`;

const anchors = [
  { value: "auto", label: "自动" },
  { value: "top", label: "上" },
  { value: "right", label: "右" },
  { value: "bottom", label: "下" },
  { value: "left", label: "左" },
];

const nodeAnchors: Array<{ value: FlowChartAnchor; label: string }> = [
  { value: "top", label: "上方" },
  { value: "right", label: "右侧" },
  { value: "bottom", label: "下方" },
  { value: "left", label: "左侧" },
];

const WordBlankSettings = defineComponent({
  name: "FlowChartWordBlankSettings",
  props: { blanks: { type: Array, default: () => [] } },
  setup(blankProps) {
    const activeBlankKey = ref("");

    const ensureOptions = (blank: FlowChartWordBlank): FlowChartWordBlankOption[] => {
      const hasOptions = Array.isArray(blank.options) && blank.options.length > 0;
      const source = hasOptions
        ? blank.options
        : [{ _key: generateFlowChartKey("word-option"), value: blank.original || "", isAnswer: true }];
      const answerIndex = Math.max(0, source.findIndex((option) => option?.isAnswer === true));
      if (hasOptions && source.every((option, index) => (
        Boolean(option?._key)
        && typeof option.value === "string"
        && typeof option.isAnswer === "boolean"
        && option.isAnswer === (index === answerIndex)
      ))) return blank.options as FlowChartWordBlankOption[];
      const options = source.map((option, index) => ({
        _key: option?._key || generateFlowChartKey("word-option"),
        value: String(option?.value ?? ""),
        isAnswer: index === answerIndex,
      }));
      if (blank.options !== options) blank.options = options;
      return options;
    };

    const setOptionValue = (blank: FlowChartWordBlank, option: FlowChartWordBlankOption, value: string) => {
      option.value = value;
      if (option.isAnswer) blank.original = value;
    };

    const addOption = (blank: FlowChartWordBlank) => {
      const options = ensureOptions(blank);
      blank.options = [...options, {
        _key: generateFlowChartKey("word-option"),
        value: "",
        isAnswer: false,
      }];
    };

    const removeOption = (blank: FlowChartWordBlank, index: number) => {
      const options = ensureOptions(blank);
      if (options.length <= 1) return;
      const removed = options[index];
      const next = options.filter((_, optionIndex) => optionIndex !== index);
      if (removed?.isAnswer) {
        const answerIndex = Math.min(index, next.length - 1);
        next.forEach((option, optionIndex) => { option.isAnswer = optionIndex === answerIndex; });
        blank.original = next[answerIndex]?.value || "";
      }
      blank.options = next;
    };

    const shuffleOptions = (blank: FlowChartWordBlank) => {
      const options = [...ensureOptions(blank)];
      for (let index = options.length - 1; index > 0; index -= 1) {
        const swapIndex = Math.floor(Math.random() * (index + 1));
        [options[index], options[swapIndex]] = [options[swapIndex], options[index]];
      }
      blank.options = options;
    };

    return () => {
      const blanks = blankProps.blanks as FlowChartWordBlank[];
      if (!blanks.length) return null;
      const activeBlank = blanks.find((blank) => blank._key === activeBlankKey.value) || blanks[0];
      const activeIndex = Math.max(0, blanks.findIndex((blank) => blank._key === activeBlank._key));
      if (activeBlankKey.value !== activeBlank._key) activeBlankKey.value = activeBlank._key;
      const options = ensureOptions(activeBlank);

      return h("div", { class: "WXE-flow-word-blank-settings" }, [
        h("h4", {}, "小题选项配置"),
        h("div", { class: "WXE-flow-word-blank-marker-list" }, blanks.map((blank, index) => h("button", {
          type: "button",
          class: ["WXE-flow-word-blank-marker-button", { active: blank._key === activeBlank._key }],
          key: blank._key,
          onClick: () => { activeBlankKey.value = blank._key; },
        }, `小题 ${index + 1}`))),
        h("div", { class: "WXE-flow-word-blank-setting", key: activeBlank._key }, [
          h("div", { class: "WXE-flow-word-blank-heading" }, [
            h("strong", {}, `第 ${activeIndex + 1} 小题`),
            h("span", {}, activeBlank.id),
          ]),
          h("div", { class: "WXE-flow-word-blank-origin" }, [
            h("span", {}, "原词"),
            h("code", {}, activeBlank.original || "未设置"),
          ]),
          h("div", { class: "WXE-flow-word-blank-options-label" }, "选项（正确答案与干扰项）"),
          h("div", { class: "WXE-flow-word-blank-options" }, options.map((option, index) => h("div", {
            class: ["WXE-flow-word-blank-option-row", { answer: option.isAnswer }],
            key: option._key,
          }, [
            h("span", { class: "WXE-flow-word-blank-option-tag" }, option.isAnswer ? "正确答案" : "干扰项"),
            h("input", {
              value: option.value,
              placeholder: option.isAnswer ? "输入正确答案" : "输入干扰项",
              onInput: (event: Event) => setOptionValue(activeBlank, option, (event.target as HTMLInputElement).value),
            }),
            h("button", {
              type: "button",
              class: "WXE-flow-word-blank-option-delete",
              title: "删除选项",
              disabled: options.length <= 1,
              onClick: () => removeOption(activeBlank, index),
            }, "×"),
          ]))),
          h("div", { class: "WXE-flow-word-blank-actions" }, [
            h("button", {
              type: "button",
              class: "WXE-flow-word-blank-add",
              onClick: () => addOption(activeBlank),
            }, "＋添加选项"),
            h("button", {
              type: "button",
              class: "WXE-flow-word-blank-shuffle",
              onClick: () => shuffleOptions(activeBlank),
            }, "一键乱序"),
          ]),
        ]),
      ]);
    };
  },
});

const selectedNode = computed(() => draft.nodes.find((node) => node._key === selectedNodeKey.value) || null);
const selectedEdge = computed(() => draft.edges.find((edge) => edge._key === selectedEdgeKey.value) || null);
const emptyPropertiesNode = {
  _key: "",
  shape: "rectangle",
  bounds: { x: 0, y: 0, width: 180, height: 64 },
  styles: { fontSize: 16, fontWeight: 400, textAlign: "center" },
  children: [],
  markDefs: [],
};
const propertiesNode = computed<any>(() => selectedNode.value || emptyPropertiesNode);
const selectedNodeWordBlanks = computed(() => (selectedNode.value?.children || []).filter((child: any) => child._type === "wordBlank") as FlowChartWordBlank[]);
const selectedEdgeWordBlanks = computed(() => (selectedEdge.value?.label?.children || []).filter((child: any) => child._type === "wordBlank") as FlowChartWordBlank[]);
const normalizedNormalBlankStartIndex = computed(() =>
  normalizeNormalBlankStartIndex(props.normalBlankStartIndex)
);
const flowBlankLabels = computed(() => new Map(
  getNumberedFlowChartBlanks(draft).map((blank) => {
    const key = String(blank.id || blank._key || "");
    return [key, key];
  }),
));
const selectedNodeBlankStartIndex = computed(() => {
  let count = normalizedNormalBlankStartIndex.value;
  for (const node of draft.nodes) {
    if (node._key === selectedNodeKey.value) break;
    count += countNumberedNormalBlankChildren(node.children);
  }
  return count;
});
const selectedEdgeBlankStartIndex = computed(() => {
  let count = normalizedNormalBlankStartIndex.value;
  draft.nodes.forEach((node) => {
    count += countNumberedNormalBlankChildren(node.children);
  });
  for (const edge of draft.edges) {
    if (edge._key === selectedEdgeKey.value) break;
    count += countNumberedNormalBlankChildren(edge.label?.children);
  }
  return count;
});
const edgesWithLabels = computed(() => draft.edges.filter((edge) => edge.label?.children?.length));
const displayLayout = computed(() => layoutFlowChart(draft));
const displayNodes = computed(() => displayLayout.value.nodes);
const displayCanvas = computed(() => displayLayout.value.canvas);
const canvasZoomPercent = computed(() => Math.round(canvasZoom.value * 100));
const editorCanvasSize = computed(() => ({
  width: Math.max(displayCanvas.value.width, Math.ceil(viewportSize.width / canvasZoom.value)),
  height: Math.max(displayCanvas.value.height, Math.ceil(viewportSize.height / canvasZoom.value)),
}));
const editorCanvasStyle = computed(() => ({
  width: `${editorCanvasSize.value.width}px`,
  height: `${editorCanvasSize.value.height}px`,
  transform: `scale(${canvasZoom.value})`,
  transformOrigin: "top left",
}));
const canvasStageStyle = computed(() => ({
  width: `${editorCanvasSize.value.width * canvasZoom.value}px`,
  height: `${editorCanvasSize.value.height * canvasZoom.value}px`,
}));
const connectionPreviewPath = computed(() => {
  if (!connectionDrag.active) return "";
  const sourceNode = displayNodes.value.find((node) => node._key === connectionDrag.sourceKey);
  if (!sourceNode) return "";
  const start = getFlowChartNodeAnchor(sourceNode, connectionDrag.sourceAnchor, {
    x: connectionDrag.x,
    y: connectionDrag.y,
  });
  return `M ${start.x} ${start.y} L ${connectionDrag.x} ${connectionDrag.y}`;
});

function flowBlankLabel(blank: FlowChartBlank) {
  return flowBlankLabels.value.get(String(blank?.id || blank?._key || "")) || "";
}

function inlineEditorContent(sourceKey: string, children: any[] = [], markDefs: any[] = []) {
  return [{
    _type: "block",
    _key: `flow-content-${sourceKey}`,
    style: "normal",
    children,
    markDefs,
  }];
}

function extractInlineEditorContent(value: any) {
  const blocks = Array.isArray(value) ? value.filter((item) => item?._type === "block") : [];
  const children: any[] = [];
  const markDefs: any[] = [];
  blocks.forEach((block, index) => {
    if (index > 0) {
      children.push({
        _type: "span",
        _key: generateFlowChartKey("flow-break"),
        text: "\n",
        marks: [],
      });
    }
    if (Array.isArray(block.children)) children.push(...block.children);
    if (Array.isArray(block.markDefs)) markDefs.push(...block.markDefs);
  });
  return {
    children,
    markDefs,
  };
}

function mergeBlankMetadata(nextChildren: any[], previousChildren: any[]) {
  const previousBlanks = new Map(
    previousChildren
      .filter((child) => child?._type === "normalBlank")
      .map((child) => [String(child.id), child]),
  );
  const previousWordBlanks = new Map(
    previousChildren
      .filter((child) => child?._type === "wordBlank")
      .map((child) => [String(child.id), child]),
  );
  return nextChildren.map((child) => {
    if (child?._type === "normalBlank") {
      const previous = previousBlanks.get(String(child.id));
      return previous ? { ...previous, ...child } : child;
    }
    if (child?._type !== "wordBlank") return child;
    const previous = previousWordBlanks.get(String(child.id));
    if (!previous) return child;
    const merged = { ...previous, ...child, _key: previous._key };
    const options = Array.isArray(previous.options) ? previous.options.map((option: any) => ({ ...option })) : [];
    if (options.length && String(child.original || "") !== String(previous.original || "")) {
      const answer = options.find((option: any) => option.isAnswer === true) || options[0];
      if (answer) answer.value = String(child.original || "");
    }
    if (options.length) merged.options = options;
    return merged;
  });
}

const selectedNodeContent = computed(() => inlineEditorContent(
  selectedNode.value?._key || "empty-node",
  selectedNode.value?.children || [],
  selectedNode.value?.markDefs || [],
));

const selectedEdgeContent = computed(() => inlineEditorContent(
  selectedEdge.value?._key || "empty-edge",
  selectedEdge.value?.label?.children || [],
  selectedEdge.value?.label?.markDefs || [],
));

function updateSelectedNodeContent(value: any, sourceKey?: string) {
  if (!sourceKey) return;
  const node = draft.nodes.find((item) => item._key === sourceKey);
  if (!node) return;
  const content = extractInlineEditorContent(value);
  node.children = mergeBlankMetadata(content.children, node.children);
  node.markDefs = content.markDefs;
}

function updateSelectedEdgeContent(value: any, sourceKey?: string) {
  if (!sourceKey) return;
  const edge = draft.edges.find((item) => item._key === sourceKey);
  if (!edge) return;
  ensureEdgeLabel(edge);
  const content = extractInlineEditorContent(value);
  edge.label!.children = mergeBlankMetadata(content.children, edge.label!.children);
  edge.label!.markDefs = content.markDefs;
}

function structuredCloneSafe<T>(value: T): T {
  return JSON.parse(JSON.stringify(value));
}

function applyTemplate() {
  if (props.editing && draft.nodes.length && !window.confirm("应用模板会替换当前流程图，是否继续？")) return;
  const next = createFlowChartTemplate(template.value);
  Object.assign(draft, structuredCloneSafe(next));
  selectedNodeKey.value = draft.nodes[0]?._key || "";
  selectedEdgeKey.value = "";
  cancelConnect();
  closeContextMenu();
}

function nextNodePosition() {
  const index = draft.nodes.length;
  const x = 40 + (index % 4) * 220;
  const y = 40 + Math.floor(index / 4) * 120;
  return { x, y };
}

function addNode(shape: FlowChartShape) {
  const { x, y } = nextNodePosition();
  const text = shape === "diamond" ? "判断条件" : shape === "junction" ? "" : "新节点";
  const node = createFlowChartNode(shape, x, y, text);
  draft.nodes.push(node);
  selectedNodeKey.value = node._key;
  selectedEdgeKey.value = "";
}

function duplicateSelectedNode() {
  if (!selectedNode.value) return;
  const clone = structuredCloneSafe(selectedNode.value);
  clone._key = generateFlowChartKey("node");
  clone.bounds.x += 28;
  clone.bounds.y += 28;
  clone.children = clone.children.map((child: any) => {
    if (child._type === "normalBlank") {
      return { ...child, _key: generateFlowChartKey("blank"), id: generateFlowChartKey("flow-blank") };
    }
    if (child._type === "wordBlank") {
      return {
        ...child,
        _key: generateFlowChartKey("word-blank"),
        id: generateFlowChartKey("wb"),
        options: Array.isArray(child.options)
          ? child.options.map((option: FlowChartWordBlankOption) => ({ ...option, _key: generateFlowChartKey("word-option") }))
          : undefined,
      };
    }
    return { ...child, _key: generateFlowChartKey("span") };
  });
  draft.nodes.push(clone);
  selectedNodeKey.value = clone._key;
}

function beginConnect() {
  if (!selectedNode.value) return;
  if (connectFrom.value) {
    cancelConnect();
  } else {
    connectFrom.value = selectedNode.value._key;
    connectFromAnchor.value = "auto";
  }
}

function cancelConnect() {
  connectFrom.value = "";
  connectFromAnchor.value = null;
  if (connectionDrag.active) {
    connectionDrag.active = false;
    connectionDrag.sourceKey = "";
    connectionDrag.pointerId = null;
    window.removeEventListener("pointermove", moveNodeConnection);
    window.removeEventListener("pointerup", stopNodeConnection);
    window.removeEventListener("pointercancel", cancelNodeConnection);
  }
}

function addConnection(sourceKey: string, targetKey: string, sourceAnchor: FlowChartAnchor = "auto", targetAnchor: FlowChartAnchor = "auto") {
  if (sourceKey === targetKey) return;
  const duplicate = draft.edges.some((edge) => edge.source.nodeKey === sourceKey && edge.target.nodeKey === targetKey);
  if (duplicate) return;
  draft.edges.push(createFlowChartEdge(sourceKey, targetKey, {
    source: { nodeKey: sourceKey, anchor: sourceAnchor },
    target: { nodeKey: targetKey, anchor: targetAnchor },
  }));
}

function handleNodeAnchorClick(nodeKey: string, anchor: FlowChartAnchor) {
  if (!connectFrom.value) {
    selectedNodeKey.value = nodeKey;
    selectedEdgeKey.value = "";
    connectFrom.value = nodeKey;
    connectFromAnchor.value = anchor;
    return;
  }
  if (connectFrom.value === nodeKey) return;
  addConnection(connectFrom.value, nodeKey, connectFromAnchor.value || "auto", anchor);
  cancelConnect();
  selectedNodeKey.value = nodeKey;
  selectedEdgeKey.value = "";
}

function updateConnectionPointer(event: PointerEvent) {
  const rect = canvasRef.value?.getBoundingClientRect();
  if (!rect) return;
  const scale = canvasZoom.value || 1;
  connectionDrag.x = (event.clientX - rect.left) / scale;
  connectionDrag.y = (event.clientY - rect.top) / scale;
}

function startNodeConnectionDrag(event: PointerEvent, nodeKey: string, anchor: FlowChartAnchor) {
  if (event.button !== 0) return;
  selectedNodeKey.value = nodeKey;
  selectedEdgeKey.value = "";
  closeContextMenu();
  connectFrom.value = nodeKey;
  connectFromAnchor.value = anchor;
  connectionDrag.active = true;
  connectionDrag.sourceKey = nodeKey;
  connectionDrag.sourceAnchor = anchor;
  connectionDrag.pointerId = event.pointerId;
  updateConnectionPointer(event);
  window.addEventListener("pointermove", moveNodeConnection);
  window.addEventListener("pointerup", stopNodeConnection);
  window.addEventListener("pointercancel", cancelNodeConnection);
}

function moveNodeConnection(event: PointerEvent) {
  if (!connectionDrag.active || connectionDrag.pointerId !== event.pointerId) return;
  updateConnectionPointer(event);
}

function finishNodeConnection(event: PointerEvent, cancelled = false) {
  if (!connectionDrag.active || connectionDrag.pointerId !== event.pointerId) return;
  updateConnectionPointer(event);
  const sourceKey = connectionDrag.sourceKey;
  if (!cancelled) {
    const target = document.elementFromPoint(event.clientX, event.clientY) as HTMLElement | null;
    const targetHandle = target?.closest<HTMLElement>(".WXE-flow-node-handle[data-flow-node-key]");
    const targetNode = target?.closest<HTMLElement>("[data-flow-node-key]");
    const targetKey = targetHandle?.dataset.flowNodeKey || targetNode?.dataset.flowNodeKey;
    if (targetKey && targetKey !== sourceKey) {
      const targetAnchor = (targetHandle?.dataset.flowAnchor || "auto") as FlowChartAnchor;
      addConnection(sourceKey, targetKey, connectionDrag.sourceAnchor, targetAnchor);
      selectedNodeKey.value = targetKey;
      selectedEdgeKey.value = "";
    }
  }
  connectionDrag.active = false;
  connectionDrag.sourceKey = "";
  connectionDrag.pointerId = null;
  cancelConnect();
  window.removeEventListener("pointermove", moveNodeConnection);
  window.removeEventListener("pointerup", stopNodeConnection);
  window.removeEventListener("pointercancel", cancelNodeConnection);
}

function stopNodeConnection(event: PointerEvent) {
  finishNodeConnection(event);
}

function cancelNodeConnection(event: PointerEvent) {
  finishNodeConnection(event, true);
}

function selectOrConnectNode(nodeKey: string) {
  if (connectFrom.value) {
    addConnection(connectFrom.value, nodeKey, connectFromAnchor.value || "auto");
    cancelConnect();
  }
  selectedNodeKey.value = nodeKey;
  selectedEdgeKey.value = "";
  closeContextMenu();
}

function selectEdge(edgeKey: string) {
  selectedEdgeKey.value = edgeKey;
  selectedNodeKey.value = "";
  cancelConnect();
  closeContextMenu();
  const edge = draft.edges.find((item) => item._key === edgeKey);
  if (edge) ensureEdgeLabel(edge);
}

function clearSelection() {
  selectedNodeKey.value = "";
  selectedEdgeKey.value = "";
  cancelConnect();
  closeContextMenu();
}

function setCanvasZoom(next: number, anchor?: { x: number; y: number }) {
  const scroll = scrollRef.value;
  const canvas = canvasRef.value;
  const previousZoom = canvasZoom.value;
  const nextZoom = Math.min(2.5, Math.max(0.5, Math.round(next * 10) / 10));
  if (nextZoom === previousZoom) return;
  if (!scroll || !canvas) {
    canvasZoom.value = nextZoom;
    return;
  }
  const rect = canvas.getBoundingClientRect();
  const point = anchor || {
    x: rect.left + rect.width / 2,
    y: rect.top + rect.height / 2,
  };
  const logicalX = (point.x - rect.left) / previousZoom;
  const logicalY = (point.y - rect.top) / previousZoom;
  canvasZoom.value = nextZoom;
  nextTick(() => {
    const nextRect = canvas.getBoundingClientRect();
    scroll.scrollLeft += logicalX * nextZoom - (point.x - nextRect.left);
    scroll.scrollTop += logicalY * nextZoom - (point.y - nextRect.top);
  });
}

function resetCanvasZoom() {
  setCanvasZoom(1);
}

function handleCanvasWheel(event: WheelEvent) {
  if (!event.deltaY) return;
  const next = canvasZoom.value + (event.deltaY < 0 ? 0.1 : -0.1);
  setCanvasZoom(next, { x: event.clientX, y: event.clientY });
}

function startCanvasPan(event: PointerEvent) {
  if (event.button !== 0) return;
  const target = event.target as HTMLElement | null;
  if (target?.closest(
    ".WXE-flow-editor-node, .WXE-flow-node-handle, .WXE-flow-editor-edge-hit, .WXE-flow-editor-edge-label, .WXE-flow-context-menu",
  )) return;
  const scroll = scrollRef.value;
  if (!scroll) return;
  panState.active = true;
  panState.pointerId = event.pointerId;
  panState.startX = event.clientX;
  panState.startY = event.clientY;
  panState.scrollLeft = scroll.scrollLeft;
  panState.scrollTop = scroll.scrollTop;
  event.preventDefault();
  window.addEventListener("pointermove", moveCanvasPan);
  window.addEventListener("pointerup", stopCanvasPan);
  window.addEventListener("pointercancel", stopCanvasPan);
}

function moveCanvasPan(event: PointerEvent) {
  if (!panState.active || panState.pointerId !== event.pointerId) return;
  const scroll = scrollRef.value;
  if (!scroll) return;
  scroll.scrollLeft = panState.scrollLeft - (event.clientX - panState.startX);
  scroll.scrollTop = panState.scrollTop - (event.clientY - panState.startY);
}

function stopCanvasPan(event?: PointerEvent) {
  if (event && panState.pointerId !== event.pointerId) return;
  panState.active = false;
  panState.pointerId = null;
  window.removeEventListener("pointermove", moveCanvasPan);
  window.removeEventListener("pointerup", stopCanvasPan);
  window.removeEventListener("pointercancel", stopCanvasPan);
}

function startNodeResize(event: PointerEvent, node: FlowChartNodeData) {
  if (event.button !== 0) return;
  const rect = canvasRef.value?.getBoundingClientRect();
  resizeState.active = true;
  resizeState.pointerId = event.pointerId;
  resizeState.key = node._key;
  resizeState.startX = event.clientX;
  resizeState.startY = event.clientY;
  resizeState.originWidth = node.bounds.width;
  resizeState.originHeight = node.bounds.height;
  resizeState.scaleX = rect?.width ? editorCanvasSize.value.width / rect.width : 1;
  resizeState.scaleY = rect?.height ? editorCanvasSize.value.height / rect.height : 1;
  window.addEventListener("pointermove", moveNodeResize);
  window.addEventListener("pointerup", stopNodeResize);
  window.addEventListener("pointercancel", stopNodeResize);
}

function moveNodeResize(event: PointerEvent) {
  if (!resizeState.active || resizeState.pointerId !== event.pointerId) return;
  const node = draft.nodes.find((item) => item._key === resizeState.key);
  if (!node) return;
  node.bounds.width = Math.max(24, Math.round(
    resizeState.originWidth + (event.clientX - resizeState.startX) * resizeState.scaleX,
  ));
  node.bounds.height = Math.max(24, Math.round(
    resizeState.originHeight + (event.clientY - resizeState.startY) * resizeState.scaleY,
  ));
}

function stopNodeResize(event?: PointerEvent) {
  if (event && resizeState.pointerId !== event.pointerId) return;
  resizeState.active = false;
  resizeState.pointerId = null;
  resizeState.key = "";
  window.removeEventListener("pointermove", moveNodeResize);
  window.removeEventListener("pointerup", stopNodeResize);
  window.removeEventListener("pointercancel", stopNodeResize);
}

function deleteSelection() {
  if (selectedNode.value) {
    const key = selectedNode.value._key;
    draft.nodes = draft.nodes.filter((node) => node._key !== key);
    draft.edges = draft.edges.filter((edge) => edge.source.nodeKey !== key && edge.target.nodeKey !== key);
    selectedNodeKey.value = "";
    cancelConnect();
    closeContextMenu();
    return;
  }
  if (selectedEdge.value) {
    const key = selectedEdge.value._key;
    draft.edges = draft.edges.filter((edge) => edge._key !== key);
    selectedEdgeKey.value = "";
    closeContextMenu();
  }
}

function openContextMenu(event: MouseEvent, target: { nodeKey?: string; edgeKey?: string }) {
  const rect = canvasRef.value?.getBoundingClientRect();
  if (!rect) return;
  const menuWidth = 168;
  const menuHeight = target.nodeKey ? 126 : 52;
  contextMenu.visible = true;
  contextMenu.nodeKey = target.nodeKey || "";
  contextMenu.edgeKey = target.edgeKey || "";
  const scale = canvasZoom.value || 1;
  const x = (event.clientX - rect.left) / scale;
  const y = (event.clientY - rect.top) / scale;
  contextMenu.x = Math.max(4, Math.min(editorCanvasSize.value.width - menuWidth - 4, x));
  contextMenu.y = Math.max(4, Math.min(editorCanvasSize.value.height - menuHeight - 4, y));
  cancelConnect();
}

function openNodeContextMenu(event: MouseEvent, nodeKey: string) {
  selectedNodeKey.value = nodeKey;
  selectedEdgeKey.value = "";
  openContextMenu(event, { nodeKey });
}

function openEdgeContextMenu(event: MouseEvent, edgeKey: string) {
  selectedEdgeKey.value = edgeKey;
  selectedNodeKey.value = "";
  const edge = draft.edges.find((item) => item._key === edgeKey);
  if (edge) ensureEdgeLabel(edge);
  openContextMenu(event, { edgeKey });
}

function closeContextMenu() {
  contextMenu.visible = false;
  contextMenu.nodeKey = "";
  contextMenu.edgeKey = "";
}

function contextConnectNode() {
  const nodeKey = contextMenu.nodeKey;
  closeContextMenu();
  if (!nodeKey) return;
  selectedNodeKey.value = nodeKey;
  selectedEdgeKey.value = "";
  connectFrom.value = nodeKey;
  connectFromAnchor.value = "auto";
}

function contextDuplicateNode() {
  const nodeKey = contextMenu.nodeKey;
  closeContextMenu();
  if (!nodeKey) return;
  selectedNodeKey.value = nodeKey;
  selectedEdgeKey.value = "";
  duplicateSelectedNode();
}

function contextDeleteNode() {
  const nodeKey = contextMenu.nodeKey;
  closeContextMenu();
  if (!nodeKey) return;
  selectedNodeKey.value = nodeKey;
  selectedEdgeKey.value = "";
  deleteSelection();
}

function contextDeleteEdge() {
  const edgeKey = contextMenu.edgeKey;
  closeContextMenu();
  if (!edgeKey) return;
  selectedEdgeKey.value = edgeKey;
  selectedNodeKey.value = "";
  deleteSelection();
}

function nodeSummary(key: string) {
  const node = draft.nodes.find((item) => item._key === key);
  const summary = (node?.children || []).map((child: any) =>
    child?._type === "normalBlank" ? "[填空]" : String(child?.text || "")
  ).join("").replace(/\s+/g, " ");
  return summary.slice(0, 20) || "无文字节点";
}

function nodeStyle(node: FlowChartNodeData) {
  const borderColor = node.styles?.borderColor || "#64748b";
  const borderWidth = Number(node.styles?.borderWidth ?? (node.shape === "none" ? 0 : 1.5));
  const backgroundColor = node.styles?.backgroundColor || (node.shape === "none" ? "transparent" : "#fff");
  return {
    left: `${node.bounds.x}px`, top: `${node.bounds.y}px`,
    width: `${node.bounds.width}px`, height: `${node.bounds.height}px`,
    borderColor,
    borderWidth: `${borderWidth}px`,
    backgroundColor,
    "--flow-node-border-color": borderColor,
    "--flow-node-border-width": `${borderWidth}px`,
    "--flow-node-background": backgroundColor,
    color: node.styles?.color || "#0f172a",
    textAlign: node.styles?.textAlign || "center",
    fontSize: `${node.styles?.fontSize || 16}px`,
    fontWeight: node.styles?.fontWeight || 400,
  };
}

function nodeHandleStyle(node: FlowChartNodeData) {
  return {
    left: `${node.bounds.x}px`,
    top: `${node.bounds.y}px`,
    width: `${node.bounds.width}px`,
    height: `${node.bounds.height}px`,
  };
}

function edgePath(edge: FlowChartEdgeData) {
  return getFlowChartEdgePath(edge, displayNodes.value);
}

function edgeLabelStyle(edge: FlowChartEdgeData) {
  const point = getFlowChartEdgeLabelPoint(edge, displayNodes.value);
  return { left: `${point.x}px`, top: `${point.y}px` };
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

function ensureEdgeLabel(edge: FlowChartEdgeData) {
  if (!edge.label) edge.label = { position: 0.5, offsetX: 0, offsetY: 0, children: [], markDefs: [] };
  edge.label.position ??= 0.5;
  edge.label.offsetX ??= 0;
  edge.label.offsetY ??= 0;
}

function addEdgeWaypoint() {
  if (!selectedEdge.value) return;
  const point = getFlowChartEdgeLabelPoint(selectedEdge.value, displayNodes.value);
  selectedEdge.value.waypoints ||= [];
  selectedEdge.value.waypoints.push({ x: Math.round(point.x), y: Math.round(point.y) });
}

function removeEdgeWaypoint(index: number) {
  if (!selectedEdge.value?.waypoints) return;
  selectedEdge.value.waypoints.splice(index, 1);
}



function addAnswerItem() {
  draft.answerBank.push({ _key: generateFlowChartKey("answer"), label: "", value: "", maxUses: null });
}

function removeAnswerItem(key: string) {
  draft.answerBank = draft.answerBank.filter((item) => item._key !== key);
}

let dragState: null | {
  key: string;
  startX: number;
  startY: number;
  originX: number;
  originY: number;
  scaleX: number;
  scaleY: number;
} = null;

function startNodeDrag(event: PointerEvent, node: FlowChartNodeData) {
  if (event.button !== 0) return;
  const wasConnecting = Boolean(connectFrom.value);
  selectOrConnectNode(node._key);
  if (wasConnecting) return;
  const rect = canvasRef.value?.getBoundingClientRect();
  dragState = {
    key: node._key,
    startX: event.clientX,
    startY: event.clientY,
    originX: node.bounds.x,
    originY: node.bounds.y,
    scaleX: rect?.width ? editorCanvasSize.value.width / rect.width : 1,
    scaleY: rect?.height ? editorCanvasSize.value.height / rect.height : 1,
  };
  window.addEventListener("pointermove", moveNode);
  window.addEventListener("pointerup", stopNodeDrag, { once: true });
}

function moveNode(event: PointerEvent) {
  if (!dragState) return;
  const node = draft.nodes.find((item) => item._key === dragState!.key);
  if (!node) return;
  node.bounds.x = Math.max(0, Math.round(dragState.originX + (event.clientX - dragState.startX) * dragState.scaleX));
  node.bounds.y = Math.max(0, Math.round(dragState.originY + (event.clientY - dragState.startY) * dragState.scaleY));
  draft.canvas.width = Math.max(draft.canvas.width, node.bounds.x + node.bounds.width + 80);
  draft.canvas.height = Math.max(draft.canvas.height, node.bounds.y + node.bounds.height + 80);
}

function stopNodeDrag() {
  dragState = null;
  window.removeEventListener("pointermove", moveNode);
}

function save() {
  emit("save", normalizeFlowChart(structuredCloneSafe(draft)));
}

let viewportObserver: ResizeObserver | null = null;
function updateViewportSize() {
  const scroll = scrollRef.value;
  if (!scroll) return;
  viewportSize.width = scroll.clientWidth;
  viewportSize.height = scroll.clientHeight;
}

onMounted(() => {
  updateViewportSize();
  if (!selectedNodeKey.value && draft.nodes.length) selectedNodeKey.value = draft.nodes[0]._key;
  if (typeof ResizeObserver === "function" && scrollRef.value) {
    viewportObserver = new ResizeObserver(updateViewportSize);
    viewportObserver.observe(scrollRef.value);
  }
});

onBeforeUnmount(() => {
  window.removeEventListener("pointermove", moveNode);
  window.removeEventListener("pointermove", moveNode);
  window.removeEventListener("pointerup", stopNodeDrag);
  window.removeEventListener("pointermove", moveNodeConnection);
  window.removeEventListener("pointerup", stopNodeConnection);
  window.removeEventListener("pointercancel", cancelNodeConnection);
  stopCanvasPan();
  stopNodeResize();
  viewportObserver?.disconnect();
  viewportObserver = null;
});
</script>

<style scoped lang="scss">
.WXE-flow-editor-mask {
  position: fixed;
  z-index: 1200;
  inset: 0;
  display: grid;
  place-items: center;
  padding: 16px;
  background: rgba(15, 23, 42, .45);
}
.WXE-flow-editor-dialog {
  display: grid;
  grid-template-rows: auto minmax(0, 1fr) auto;
  width: min(1500px, calc(100vw - 32px));
  height: min(960px, calc(100vh - 24px));
  overflow: hidden;
  border: 1px solid #cbd5e1;
  border-radius: 12px;
  background: #fff;
  box-shadow: 0 24px 70px rgba(15, 23, 42, .3);
}
.WXE-flow-editor-header,
.WXE-flow-editor-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding: 12px 16px;
  border-bottom: 1px solid #e2e8f0;
}
.WXE-flow-editor-header > div,
.WXE-flow-editor-header-actions,
.WXE-flow-editor-footer > div { display: flex; align-items: center; gap: 12px; }
.WXE-flow-editor-header span,
.WXE-flow-editor-footer > span { color: #64748b; font-size: 12px; }
.WXE-flow-editor-footer { border-top: 1px solid #e2e8f0; border-bottom: 0; }
.WXE-flow-editor-body { display: grid; grid-template-columns: 190px minmax(0, 1fr) 320px; min-height: 0; }
.WXE-flow-editor-toolbox,
.WXE-flow-editor-properties { overflow-y: auto; padding: 12px; background: #f8fafc; }
.WXE-flow-editor-toolbox { border-right: 1px solid #e2e8f0; }
.WXE-flow-editor-properties { border-left: 1px solid #e2e8f0; padding: 15px; }
h3 { margin: 10px 0 8px; color: #334155; font-size: 13px; }
.WXE-flow-editor-properties > h3 { margin-top: 0; margin-bottom: 15px; padding-bottom: 8px; border-bottom: 2px solid #e2e8f0; font-size: 15px; }
button, select, input, textarea {
  box-sizing: border-box;
  border: 1px solid #cbd5e1;
  border-radius: 5px;
  background: #fff;
  color: #334155;
  font: inherit;
}
button { min-height: 30px; padding: 4px 10px; cursor: pointer; }
button:disabled { cursor: not-allowed; opacity: .5; }
button.primary { border-color: #2563eb; background: #2563eb; color: #fff; }
button.primary-soft, button.active { border-color: #93c5fd; background: #eff6ff; color: #1d4ed8; }
button.danger { color: #b91c1c; }
.WXE-flow-node-tool-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 7px; }
.WXE-flow-node-tool {
  display: flex;
  min-height: 66px;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 5px;
  padding: 7px 3px;
  color: #475569;
  font-size: 11px;
  text-align: center;
}
.WXE-flow-node-tool svg { width: 24px; height: 24px; fill: none; stroke: currentColor; stroke-linecap: round; stroke-linejoin: round; stroke-width: 1.8; }
.WXE-flow-node-tool:hover { border-color: #93c5fd; color: #1d4ed8; background: #eff6ff; }
.WXE-flow-editor-toolbox > button { width: 100%; margin-bottom: 6px; text-align: left; }
.WXE-flow-editor-toolbox small { display: block; margin-top: 6px; color: #64748b; line-height: 1.45; }
.WXE-flow-editor-workspace { position: relative; min-width: 0; min-height: 0; background: #e2e8f0; }
.WXE-flow-connect-tip { position: absolute; z-index: 20; left: 12px; top: 12px; padding: 8px 10px; border: 1px solid #93c5fd; border-radius: 6px; background: #eff6ff; color: #1d4ed8; font-size: 12px; }
.WXE-flow-canvas-controls { position: absolute; z-index: 25; top: 12px; right: 12px; display: flex; align-items: center; gap: 4px; padding: 4px; border: 1px solid #cbd5e1; border-radius: 7px; background: rgba(255, 255, 255, .94); box-shadow: 0 4px 12px rgba(15, 23, 42, .12); }
.WXE-flow-canvas-controls button { min-width: 28px; min-height: 28px; padding: 2px 6px; }
.WXE-flow-canvas-controls button:first-child,
.WXE-flow-canvas-controls button:nth-of-type(2) { font-size: 18px; line-height: 1; }
.WXE-flow-canvas-controls span { min-width: 44px; color: #475569; font-size: 12px; text-align: center; }
.WXE-flow-editor-scroll { width: 100%; height: 100%; overflow: auto; padding: 0; box-sizing: border-box; cursor: grab; }
.WXE-flow-editor-scroll.is-panning { cursor: grabbing; user-select: none; }
.WXE-flow-editor-canvas-stage { position: relative; flex: none; }
.WXE-flow-editor-canvas { position: absolute; left: 0; top: 0; box-sizing: content-box; overflow: visible; background-color: #fff; background-image: radial-gradient(#cbd5e1 1px, transparent 1px); background-size: 20px 20px; box-shadow: 0 2px 10px rgba(15, 23, 42, .12); }
.WXE-flow-editor-edges { position: absolute; z-index: 1; inset: 0; width: 100%; height: 100%; overflow: visible; }
.WXE-flow-editor-edge-hit { cursor: pointer; pointer-events: stroke; }
.WXE-flow-editor-edge { pointer-events: none; }
.WXE-flow-editor-connection-preview { pointer-events: none; }
.WXE-flow-editor-node {
  position: absolute;
  z-index: 2;
  display: flex;
  align-items: center;
  justify-content: center;
  border-style: solid;
  padding: 6px 10px;
  line-height: 1.35;
  user-select: none;
  cursor: move;
  overflow: visible;
}
.WXE-flow-node-handles {
  position: absolute;
  z-index: 5;
  pointer-events: none;
  opacity: 0;
  transition: opacity .12s ease;
}
.WXE-flow-editor-node:hover + .WXE-flow-node-handles,
.WXE-flow-node-handles:hover,
.WXE-flow-node-handles.active { opacity: 1; }
.WXE-flow-node-handle {
  position: absolute;
  display: block;
  width: 10px;
  height: 10px;
  box-sizing: border-box;
  border: 2px solid #2563eb;
  border-radius: 50%;
  background: #fff;
  pointer-events: auto;
  cursor: crosshair;
  transition: transform .12s ease, background-color .12s ease;
}
.WXE-flow-node-handle:hover { background: #dbeafe; transform: scale(1.25); }
.WXE-flow-node-handle.is-top { left: 50%; top: -5px; transform: translate(-50%, -50%); }
.WXE-flow-node-handle.is-right { right: -5px; top: 50%; transform: translate(50%, -50%); }
.WXE-flow-node-handle.is-bottom { left: 50%; bottom: -5px; transform: translate(-50%, 50%); }
.WXE-flow-node-handle.is-left { left: -5px; top: 50%; transform: translate(-50%, -50%); }
.WXE-flow-node-handle.is-top:hover { transform: translate(-50%, -50%) scale(1.25); }
.WXE-flow-node-handle.is-right:hover { transform: translate(50%, -50%) scale(1.25); }
.WXE-flow-node-handle.is-bottom:hover { transform: translate(-50%, 50%) scale(1.25); }
.WXE-flow-node-handle.is-left:hover { transform: translate(-50%, -50%) scale(1.25); }
.WXE-flow-editor-node.selected { box-shadow: 0 0 0 3px #bfdbfe; border-color: #2563eb !important; }
.WXE-flow-editor-node.is-roundedRectangle { border-radius: 8px; }
.WXE-flow-editor-node.is-ellipse { border-radius: 50%; }
.WXE-flow-editor-node.is-terminator { border-radius: 999px; }
.WXE-flow-editor-node.is-none { border-color: transparent !important; background: transparent !important; }
.WXE-flow-editor-node.is-junction { border-radius: 50%; padding: 0; background: #475569 !important; }
.WXE-flow-editor-node.is-diamond {
  border-color: transparent !important;
  border-width: 0 !important;
  background: transparent !important;
  clip-path: none;
  padding: 16px 24px;
}
.WXE-flow-editor-node.is-diamond::before,
.WXE-flow-editor-node.is-diamond::after {
  position: absolute;
  inset: 0;
  display: block;
  content: "";
  pointer-events: none;
  clip-path: polygon(50% 0, 100% 50%, 50% 100%, 0 50%);
}
.WXE-flow-editor-node.is-diamond::before { background: var(--flow-node-border-color); }
.WXE-flow-editor-node.is-diamond::after {
  inset: var(--flow-node-border-width);
  background: var(--flow-node-background);
}
.WXE-flow-editor-node-content { position: relative; z-index: 1; width: 100%; white-space: pre-wrap; overflow-wrap: anywhere; }
.WXE-flow-node-resizer { position: absolute; z-index: 6; right: -6px; bottom: -6px; width: 13px; height: 13px; box-sizing: border-box; border: 2px solid #2563eb; border-radius: 3px; background: #fff; cursor: nwse-resize; opacity: 0; transition: opacity .12s ease, transform .12s ease; }
.WXE-flow-editor-node:hover .WXE-flow-node-resizer,
.WXE-flow-editor-node.selected .WXE-flow-node-resizer,
.WXE-flow-node-resizer:focus-visible { opacity: 1; }
.WXE-flow-node-resizer:hover { transform: scale(1.15); }
.is-strong { font-weight: 700; }
.is-em { font-style: italic; }
.is-underline { text-decoration: underline; }
.is-strike { text-decoration: line-through; }
.is-code { padding: 1px 3px; border-radius: 3px; background: #f1f5f9; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; }
.WXE-flow-editor-word-blank { display: inline-block; margin: 0 3px; padding: 0 4px 2px; border-bottom: 2.5px solid #7c3aed; color: #7c3aed; font-weight: 500; }
.WXE-flow-editor-blank { display: inline-block; min-height: 18px; margin: 0 3px; vertical-align: baseline; }
.WXE-flow-editor-blank { min-width: 72px; box-sizing: border-box; padding: 7px 14px; border: 2px solid #fecaca; border-bottom: 3px solid #ef4444; border-radius: 7px; color: #dc2626; background: #fff7f7; font-weight: 600; line-height: 1.25; text-align: center; }
.WXE-flow-editor-edge-label { position: absolute; z-index: 3; display: inline-flex; align-items: center; transform: translate(-50%, -50%); min-height: 26px; padding: 2px 5px; background: #fff; white-space: nowrap; }
.WXE-flow-editor-edge-label.selected { border-color: #2563eb; box-shadow: 0 0 0 2px #bfdbfe; }
.WXE-flow-context-menu {
  position: absolute;
  z-index: 30;
  display: grid;
  width: 168px;
  padding: 4px;
  border: 1px solid #cbd5e1;
  border-radius: 7px;
  background: #fff;
  box-shadow: 0 8px 24px rgba(15, 23, 42, .18);
}
.WXE-flow-context-menu button { width: 100%; border: 0; border-radius: 4px; padding: 7px 9px; text-align: left; }
.WXE-flow-context-menu button:hover { background: #f1f5f9; }
.WXE-flow-context-menu button.danger:hover { background: #fef2f2; }
.WXE-flow-editor-properties > label { display: grid; gap: 4px; margin-bottom: 10px; color: #475569; font-size: 12px; }
.WXE-flow-editor-properties input,
.WXE-flow-editor-properties select,
.WXE-flow-editor-properties textarea { width: 100%; min-height: 30px; padding: 5px 7px; }
.WXE-flow-editor-properties textarea { resize: vertical; }
.WXE-flow-form-group { margin-bottom: 15px; }
.WXE-flow-form-group > label { display: block; margin-bottom: 6px; color: #475569; font-size: 13px; font-weight: 700; }
.WXE-flow-property-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 8px; margin-bottom: 10px; }
.WXE-flow-property-grid label { display: grid; gap: 3px; color: #64748b; font-size: 11px; }
.WXE-flow-empty-tip { color: #64748b; font-size: 12px; line-height: 1.6; }
.WXE-flow-properties-body.is-disabled { opacity: .55; pointer-events: none; user-select: none; }
.WXE-flow-answer-config { display: grid; grid-template-columns: 1fr 1fr 28px; gap: 5px; margin-bottom: 6px; }
.WXE-flow-waypoint-row { display: grid; grid-template-columns: 1fr 1fr 28px; gap: 5px; margin-bottom: 6px; }
.WXE-flow-answer-config input { min-width: 0; }
.danger-icon { width: 28px; min-height: 28px; padding: 0; color: #b91c1c; }

.WXE-flow-editor-properties :deep(.WXE-flow-word-blank-settings) {
  margin-top: 16px;
  border-top: 1px solid #e2e8f0;
  padding-top: 4px;
}
.WXE-flow-editor-properties :deep(.WXE-flow-word-blank-settings h4) {
  margin: 10px 0 15px;
  padding-bottom: 8px;
  border-bottom: 2px solid #e2e8f0;
  color: #334155;
  font-size: 15px;
}
.WXE-flow-editor-properties :deep(.WXE-flow-word-blank-marker-list) {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 14px;
}
.WXE-flow-editor-properties :deep(.WXE-flow-word-blank-marker-button) {
  min-height: 30px;
  padding: 7px 12px;
  border: 1px solid #ddd6fe;
  border-radius: 6px;
  background: #faf5ff;
  color: #7c3aed;
  font-weight: 600;
  cursor: pointer;
}
.WXE-flow-editor-properties :deep(.WXE-flow-word-blank-marker-button.active) {
  border-color: #8b5cf6;
  background: #ede9fe;
  box-shadow: 0 0 0 2px #ede9fe;
}
.WXE-flow-editor-properties :deep(.WXE-flow-word-blank-heading) {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin: 12px 0 10px;
}
.WXE-flow-editor-properties :deep(.WXE-flow-word-blank-heading strong) {
  padding: 5px 10px;
  border: 1px solid #ddd6fe;
  border-radius: 6px;
  color: #6d28d9;
  background: #faf5ff;
}
.WXE-flow-editor-properties :deep(.WXE-flow-word-blank-heading span) {
  overflow: hidden;
  color: #94a3b8;
  font-size: 12px;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.WXE-flow-editor-properties :deep(.WXE-flow-word-blank-origin) {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 14px;
  padding: 8px 10px;
  border: 1px solid #e2e8f0;
  border-radius: 6px;
  background: #f8fafc;
  color: #64748b;
  font-size: 12px;
}
.WXE-flow-editor-properties :deep(.WXE-flow-word-blank-origin code) {
  overflow: hidden;
  color: #334155;
  font-family: inherit;
  font-weight: 600;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.WXE-flow-editor-properties :deep(.WXE-flow-word-blank-options-label) {
  margin-bottom: 7px;
  color: #475569;
  font-size: 13px;
  font-weight: 700;
}
.WXE-flow-editor-properties :deep(.WXE-flow-word-blank-options) {
  display: grid;
  gap: 7px;
}
.WXE-flow-editor-properties :deep(.WXE-flow-word-blank-option-row) {
  display: grid;
  grid-template-columns: 56px minmax(0, 1fr) 28px;
  gap: 6px;
  align-items: center;
}
.WXE-flow-editor-properties :deep(.WXE-flow-word-blank-option-row input) {
  min-width: 0;
  min-height: 32px;
}
.WXE-flow-editor-properties :deep(.WXE-flow-word-blank-option-tag) {
  overflow: hidden;
  padding: 5px 4px;
  border-radius: 4px;
  font-size: 11px;
  font-weight: 600;
  text-align: center;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.WXE-flow-editor-properties :deep(.WXE-flow-word-blank-option-row.answer .WXE-flow-word-blank-option-tag) {
  color: #15803d;
  background: #dcfce7;
}
.WXE-flow-editor-properties :deep(.WXE-flow-word-blank-option-row:not(.answer) .WXE-flow-word-blank-option-tag) {
  color: #a16207;
  background: #fef3c7;
}
.WXE-flow-editor-properties :deep(.WXE-flow-word-blank-option-delete) {
  width: 28px;
  min-height: 28px;
  padding: 0;
  border-color: #fecaca;
  color: #b91c1c;
  background: #fff7f7;
  font-size: 16px;
  line-height: 1;
}
.WXE-flow-editor-properties :deep(.WXE-flow-word-blank-option-delete:disabled) {
  cursor: not-allowed;
  opacity: .45;
}
.WXE-flow-editor-properties :deep(.WXE-flow-word-blank-actions) {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 10px;
}
.WXE-flow-editor-properties :deep(.WXE-flow-word-blank-add),
.WXE-flow-editor-properties :deep(.WXE-flow-word-blank-shuffle) {
  min-height: 30px;
  padding: 6px 10px;
  border-radius: 6px;
  font-size: 12px;
  font-weight: 600;
}
.WXE-flow-editor-properties :deep(.WXE-flow-word-blank-add) {
  border-color: #ddd6fe;
  color: #6d28d9;
  background: #faf5ff;
}
.WXE-flow-editor-properties :deep(.WXE-flow-word-blank-shuffle) {
  border-color: #bfdbfe;
  color: #1d4ed8;
  background: #eff6ff;
}

@media (max-width: 980px) {
  .WXE-flow-editor-body { grid-template-columns: 170px minmax(520px, 1fr) 280px; overflow-x: auto; }
}
</style>
