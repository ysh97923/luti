import { defineComponent, openBlock, createElementBlock, createVNode, reactive, ref, h, computed, onMounted, onBeforeUnmount, withModifiers, createElementVNode, toDisplayString, createTextVNode, withDirectives, createStaticVNode, vModelSelect, createCommentVNode, normalizeClass, normalizeStyle, Fragment, renderList, withKeys, createBlock, vModelText, unref, nextTick, inject, Teleport } from "vue";
import { _ as _sfc_main$3 } from "./weixue-editor-c9043257.js";
import { _ as _export_sfc, n as normalizeFlowChart, A as normalizeNormalBlankStartIndex, aF as getNumberedFlowChartBlanks, aG as countNumberedNormalBlankChildren, aC as layoutFlowChart, aH as getFlowChartNodeAnchor, D as generateFlowChartKey, E as createFlowChartTemplate, aI as createFlowChartNode, aD as getFlowChartEdgePath, aE as getFlowChartEdgeLabelPoint, aJ as createFlowChartEdge, B as countNumberedNormalBlanksBeforePosition } from "./html-6e5ab6be.js";
import "@tiptap/core";
import "@tiptap/pm/state";
import "@tiptap/vue-3";
import "@tiptap/starter-kit";
import "@tiptap/extension-underline";
import "@tiptap/extension-highlight";
import "@tiptap/extension-color";
import "@tiptap/extension-text-style";
import "@tiptap/extension-placeholder";
import "@tiptap/extension-link";
import "@tiptap/extension-text-align";
import "@tiptap/extension-task-item";
import "@tiptap/pm/history";
import "@tiptap/pm/model";
import "@tiptap/pm/transform";
import "@tiptap/pm/view";
import "@tiptap/pm/tables";
import "@tiptap/extension-table";
import "@tiptap/extension-table-row";
import "@tiptap/extension-table-cell";
import "@tiptap/extension-table-header";
const _hoisted_1$2 = { class: "WXE-flow-inline-editor" };
const _sfc_main$2 = /* @__PURE__ */ defineComponent({
  __name: "FlowChartInlineEditor",
  props: {
    modelValue: {},
    sourceKey: {},
    normalBlankStartIndex: {}
  },
  emits: ["update:modelValue"],
  setup(__props, { emit: __emit }) {
    const emit = __emit;
    const defaultTools = ["bold", "italic"];
    const enabledTools = ["underline", "video", "normalBlank"];
    return (_ctx, _cache) => {
      return openBlock(), createElementBlock("div", _hoisted_1$2, [
        createVNode(_sfc_main$3, {
          "model-value": __props.modelValue,
          "default-tools": defaultTools,
          "enabled-tools": enabledTools,
          "show-label": false,
          "show-character-count": false,
          "show-plain-text-paste-switch": false,
          "model-update-delay": 0,
          "markers-update-delay": 0,
          "normal-blank-start-index": __props.normalBlankStartIndex,
          placeholder: "请输入内容...",
          "onUpdate:modelValue": _cache[0] || (_cache[0] = ($event) => emit("update:modelValue", $event, __props.sourceKey))
        }, null, 8, ["model-value", "normal-blank-start-index"])
      ]);
    };
  }
});
const FlowChartInlineEditor_vue_vue_type_style_index_0_scoped_89e1cf7e_lang = "";
const FlowChartInlineEditor = /* @__PURE__ */ _export_sfc(_sfc_main$2, [["__scopeId", "data-v-89e1cf7e"]]);
const _hoisted_1$1 = { class: "WXE-flow-editor-header" };
const _hoisted_2 = { class: "WXE-flow-editor-header-actions" };
const _hoisted_3 = { class: "WXE-flow-editor-body" };
const _hoisted_4 = { class: "WXE-flow-editor-toolbox" };
const _hoisted_5 = { class: "WXE-flow-node-tool-grid" };
const _hoisted_6 = { class: "WXE-flow-editor-workspace" };
const _hoisted_7 = {
  key: 0,
  class: "WXE-flow-connect-tip"
};
const _hoisted_8 = {
  class: "WXE-flow-canvas-controls",
  "aria-label": "画布缩放"
};
const _hoisted_9 = ["viewBox"];
const _hoisted_10 = ["d", "onMousedown", "onContextmenu"];
const _hoisted_11 = ["d", "stroke", "stroke-width", "stroke-dasharray", "marker-start", "marker-end"];
const _hoisted_12 = ["d"];
const _hoisted_13 = ["data-flow-node-key", "onPointerdown", "onClick", "onContextmenu"];
const _hoisted_14 = { class: "WXE-flow-editor-node-content" };
const _hoisted_15 = {
  key: 1,
  class: "WXE-flow-editor-word-blank"
};
const _hoisted_16 = ["onPointerdown"];
const _hoisted_17 = ["onContextmenu"];
const _hoisted_18 = ["data-flow-node-key", "data-flow-anchor", "aria-label", "title", "onPointerdown", "onKeydown"];
const _hoisted_19 = ["onClick", "onContextmenu"];
const _hoisted_20 = {
  key: 1,
  class: "WXE-flow-editor-word-blank"
};
const _hoisted_21 = { class: "WXE-flow-editor-properties" };
const _hoisted_22 = { class: "WXE-flow-form-group" };
const _hoisted_23 = { class: "WXE-flow-property-grid" };
const _hoisted_24 = { class: "WXE-flow-property-grid" };
const _hoisted_25 = {
  key: 0,
  class: "WXE-flow-empty-tip"
};
const _hoisted_26 = { class: "WXE-flow-property-grid" };
const _hoisted_27 = ["value"];
const _hoisted_28 = ["value"];
const _hoisted_29 = ["onUpdate:modelValue"];
const _hoisted_30 = ["onUpdate:modelValue"];
const _hoisted_31 = ["onClick"];
const _hoisted_32 = { class: "WXE-flow-form-group" };
const _hoisted_33 = { class: "WXE-flow-property-grid" };
const _hoisted_34 = { class: "WXE-flow-editor-footer" };
const _sfc_main$1 = /* @__PURE__ */ defineComponent({
  __name: "FlowChartEditorDialog",
  props: {
    modelValue: {},
    editing: { type: Boolean, default: false },
    normalBlankStartIndex: { default: 0 }
  },
  emits: ["save", "cancel"],
  setup(__props, { emit: __emit }) {
    const props = __props;
    const emit = __emit;
    const draft = reactive(normalizeFlowChart(structuredCloneSafe(props.modelValue)));
    const template = ref(props.editing ? "blank" : "linear");
    const selectedNodeKey = ref("");
    const selectedEdgeKey = ref("");
    const connectFrom = ref("");
    const connectFromAnchor = ref(null);
    const contextMenu = reactive({
      visible: false,
      x: 0,
      y: 0,
      nodeKey: "",
      edgeKey: ""
    });
    const connectionDrag = reactive({
      active: false,
      sourceKey: "",
      sourceAnchor: "auto",
      pointerId: null,
      x: 0,
      y: 0
    });
    const canvasRef = ref(null);
    const scrollRef = ref(null);
    const viewportSize = reactive({ width: 0, height: 0 });
    const canvasZoom = ref(1);
    const panState = reactive({
      active: false,
      pointerId: null,
      startX: 0,
      startY: 0,
      scrollLeft: 0,
      scrollTop: 0
    });
    const resizeState = reactive({
      active: false,
      pointerId: null,
      key: "",
      startX: 0,
      startY: 0,
      originWidth: 0,
      originHeight: 0,
      scaleX: 1,
      scaleY: 1
    });
    const markerSeed = Math.random().toString(36).slice(2, 9);
    const endMarkerId = `wxe-flow-edit-end-${markerSeed}`;
    const startMarkerId = `wxe-flow-edit-start-${markerSeed}`;
    const anchors = [
      { value: "auto", label: "自动" },
      { value: "top", label: "上" },
      { value: "right", label: "右" },
      { value: "bottom", label: "下" },
      { value: "left", label: "左" }
    ];
    const nodeAnchors = [
      { value: "top", label: "上方" },
      { value: "right", label: "右侧" },
      { value: "bottom", label: "下方" },
      { value: "left", label: "左侧" }
    ];
    const WordBlankSettings = defineComponent({
      name: "FlowChartWordBlankSettings",
      props: { blanks: { type: Array, default: () => [] } },
      setup(blankProps) {
        const activeBlankKey = ref("");
        const ensureOptions = (blank) => {
          const hasOptions = Array.isArray(blank.options) && blank.options.length > 0;
          const source = hasOptions ? blank.options : [{ _key: generateFlowChartKey("word-option"), value: blank.original || "", isAnswer: true }];
          const answerIndex = Math.max(0, source.findIndex((option) => (option == null ? void 0 : option.isAnswer) === true));
          if (hasOptions && source.every((option, index) => Boolean(option == null ? void 0 : option._key) && typeof option.value === "string" && typeof option.isAnswer === "boolean" && option.isAnswer === (index === answerIndex)))
            return blank.options;
          const options = source.map((option, index) => ({
            _key: (option == null ? void 0 : option._key) || generateFlowChartKey("word-option"),
            value: String((option == null ? void 0 : option.value) ?? ""),
            isAnswer: index === answerIndex
          }));
          if (blank.options !== options)
            blank.options = options;
          return options;
        };
        const setOptionValue = (blank, option, value) => {
          option.value = value;
          if (option.isAnswer)
            blank.original = value;
        };
        const addOption = (blank) => {
          const options = ensureOptions(blank);
          blank.options = [...options, {
            _key: generateFlowChartKey("word-option"),
            value: "",
            isAnswer: false
          }];
        };
        const removeOption = (blank, index) => {
          var _a;
          const options = ensureOptions(blank);
          if (options.length <= 1)
            return;
          const removed = options[index];
          const next = options.filter((_, optionIndex) => optionIndex !== index);
          if (removed == null ? void 0 : removed.isAnswer) {
            const answerIndex = Math.min(index, next.length - 1);
            next.forEach((option, optionIndex) => {
              option.isAnswer = optionIndex === answerIndex;
            });
            blank.original = ((_a = next[answerIndex]) == null ? void 0 : _a.value) || "";
          }
          blank.options = next;
        };
        const shuffleOptions = (blank) => {
          const options = [...ensureOptions(blank)];
          for (let index = options.length - 1; index > 0; index -= 1) {
            const swapIndex = Math.floor(Math.random() * (index + 1));
            [options[index], options[swapIndex]] = [options[swapIndex], options[index]];
          }
          blank.options = options;
        };
        return () => {
          const blanks = blankProps.blanks;
          if (!blanks.length)
            return null;
          const activeBlank = blanks.find((blank) => blank._key === activeBlankKey.value) || blanks[0];
          const activeIndex = Math.max(0, blanks.findIndex((blank) => blank._key === activeBlank._key));
          if (activeBlankKey.value !== activeBlank._key)
            activeBlankKey.value = activeBlank._key;
          const options = ensureOptions(activeBlank);
          return h("div", { class: "WXE-flow-word-blank-settings" }, [
            h("h4", {}, "小题选项配置"),
            h("div", { class: "WXE-flow-word-blank-marker-list" }, blanks.map((blank, index) => h("button", {
              type: "button",
              class: ["WXE-flow-word-blank-marker-button", { active: blank._key === activeBlank._key }],
              key: blank._key,
              onClick: () => {
                activeBlankKey.value = blank._key;
              }
            }, `小题 ${index + 1}`))),
            h("div", { class: "WXE-flow-word-blank-setting", key: activeBlank._key }, [
              h("div", { class: "WXE-flow-word-blank-heading" }, [
                h("strong", {}, `第 ${activeIndex + 1} 小题`),
                h("span", {}, activeBlank.id)
              ]),
              h("div", { class: "WXE-flow-word-blank-origin" }, [
                h("span", {}, "原词"),
                h("code", {}, activeBlank.original || "未设置")
              ]),
              h("div", { class: "WXE-flow-word-blank-options-label" }, "选项（正确答案与干扰项）"),
              h("div", { class: "WXE-flow-word-blank-options" }, options.map((option, index) => h("div", {
                class: ["WXE-flow-word-blank-option-row", { answer: option.isAnswer }],
                key: option._key
              }, [
                h("span", { class: "WXE-flow-word-blank-option-tag" }, option.isAnswer ? "正确答案" : "干扰项"),
                h("input", {
                  value: option.value,
                  placeholder: option.isAnswer ? "输入正确答案" : "输入干扰项",
                  onInput: (event) => setOptionValue(activeBlank, option, event.target.value)
                }),
                h("button", {
                  type: "button",
                  class: "WXE-flow-word-blank-option-delete",
                  title: "删除选项",
                  disabled: options.length <= 1,
                  onClick: () => removeOption(activeBlank, index)
                }, "×")
              ]))),
              h("div", { class: "WXE-flow-word-blank-actions" }, [
                h("button", {
                  type: "button",
                  class: "WXE-flow-word-blank-add",
                  onClick: () => addOption(activeBlank)
                }, "＋添加选项"),
                h("button", {
                  type: "button",
                  class: "WXE-flow-word-blank-shuffle",
                  onClick: () => shuffleOptions(activeBlank)
                }, "一键乱序")
              ])
            ])
          ]);
        };
      }
    });
    const selectedNode = computed(() => draft.nodes.find((node) => node._key === selectedNodeKey.value) || null);
    const selectedEdge = computed(() => draft.edges.find((edge) => edge._key === selectedEdgeKey.value) || null);
    const emptyPropertiesNode = {
      _key: "",
      shape: "rectangle",
      bounds: { x: 0, y: 0, width: 180, height: 64 },
      styles: { fontSize: 16, fontWeight: 400, textAlign: "center" },
      children: [],
      markDefs: []
    };
    const propertiesNode = computed(() => selectedNode.value || emptyPropertiesNode);
    const selectedNodeWordBlanks = computed(() => {
      var _a;
      return (((_a = selectedNode.value) == null ? void 0 : _a.children) || []).filter((child) => child._type === "wordBlank");
    });
    const selectedEdgeWordBlanks = computed(() => {
      var _a, _b;
      return (((_b = (_a = selectedEdge.value) == null ? void 0 : _a.label) == null ? void 0 : _b.children) || []).filter((child) => child._type === "wordBlank");
    });
    const normalizedNormalBlankStartIndex = computed(
      () => normalizeNormalBlankStartIndex(props.normalBlankStartIndex)
    );
    const flowBlankLabels = computed(() => new Map(
      getNumberedFlowChartBlanks(draft).map((blank) => {
        const key = String(blank.id || blank._key || "");
        return [key, key];
      })
    ));
    const selectedNodeBlankStartIndex = computed(() => {
      let count = normalizedNormalBlankStartIndex.value;
      for (const node of draft.nodes) {
        if (node._key === selectedNodeKey.value)
          break;
        count += countNumberedNormalBlankChildren(node.children);
      }
      return count;
    });
    const selectedEdgeBlankStartIndex = computed(() => {
      var _a;
      let count = normalizedNormalBlankStartIndex.value;
      draft.nodes.forEach((node) => {
        count += countNumberedNormalBlankChildren(node.children);
      });
      for (const edge of draft.edges) {
        if (edge._key === selectedEdgeKey.value)
          break;
        count += countNumberedNormalBlankChildren((_a = edge.label) == null ? void 0 : _a.children);
      }
      return count;
    });
    const edgesWithLabels = computed(() => draft.edges.filter((edge) => {
      var _a, _b;
      return (_b = (_a = edge.label) == null ? void 0 : _a.children) == null ? void 0 : _b.length;
    }));
    const displayLayout = computed(() => layoutFlowChart(draft));
    const displayNodes = computed(() => displayLayout.value.nodes);
    const displayCanvas = computed(() => displayLayout.value.canvas);
    const canvasZoomPercent = computed(() => Math.round(canvasZoom.value * 100));
    const editorCanvasSize = computed(() => ({
      width: Math.max(displayCanvas.value.width, Math.ceil(viewportSize.width / canvasZoom.value)),
      height: Math.max(displayCanvas.value.height, Math.ceil(viewportSize.height / canvasZoom.value))
    }));
    const editorCanvasStyle = computed(() => ({
      width: `${editorCanvasSize.value.width}px`,
      height: `${editorCanvasSize.value.height}px`,
      transform: `scale(${canvasZoom.value})`,
      transformOrigin: "top left"
    }));
    const canvasStageStyle = computed(() => ({
      width: `${editorCanvasSize.value.width * canvasZoom.value}px`,
      height: `${editorCanvasSize.value.height * canvasZoom.value}px`
    }));
    const connectionPreviewPath = computed(() => {
      if (!connectionDrag.active)
        return "";
      const sourceNode = displayNodes.value.find((node) => node._key === connectionDrag.sourceKey);
      if (!sourceNode)
        return "";
      const start = getFlowChartNodeAnchor(sourceNode, connectionDrag.sourceAnchor, {
        x: connectionDrag.x,
        y: connectionDrag.y
      });
      return `M ${start.x} ${start.y} L ${connectionDrag.x} ${connectionDrag.y}`;
    });
    function flowBlankLabel(blank) {
      return flowBlankLabels.value.get(String((blank == null ? void 0 : blank.id) || (blank == null ? void 0 : blank._key) || "")) || "";
    }
    function inlineEditorContent(sourceKey, children = [], markDefs = []) {
      return [{
        _type: "block",
        _key: `flow-content-${sourceKey}`,
        style: "normal",
        children,
        markDefs
      }];
    }
    function extractInlineEditorContent(value) {
      const blocks = Array.isArray(value) ? value.filter((item) => (item == null ? void 0 : item._type) === "block") : [];
      const children = [];
      const markDefs = [];
      blocks.forEach((block, index) => {
        if (index > 0) {
          children.push({
            _type: "span",
            _key: generateFlowChartKey("flow-break"),
            text: "\n",
            marks: []
          });
        }
        if (Array.isArray(block.children))
          children.push(...block.children);
        if (Array.isArray(block.markDefs))
          markDefs.push(...block.markDefs);
      });
      return {
        children,
        markDefs
      };
    }
    function mergeBlankMetadata(nextChildren, previousChildren) {
      const previousBlanks = new Map(
        previousChildren.filter((child) => (child == null ? void 0 : child._type) === "normalBlank").map((child) => [String(child.id), child])
      );
      const previousWordBlanks = new Map(
        previousChildren.filter((child) => (child == null ? void 0 : child._type) === "wordBlank").map((child) => [String(child.id), child])
      );
      return nextChildren.map((child) => {
        if ((child == null ? void 0 : child._type) === "normalBlank") {
          const previous2 = previousBlanks.get(String(child.id));
          return previous2 ? { ...previous2, ...child } : child;
        }
        if ((child == null ? void 0 : child._type) !== "wordBlank")
          return child;
        const previous = previousWordBlanks.get(String(child.id));
        if (!previous)
          return child;
        const merged = { ...previous, ...child, _key: previous._key };
        const options = Array.isArray(previous.options) ? previous.options.map((option) => ({ ...option })) : [];
        if (options.length && String(child.original || "") !== String(previous.original || "")) {
          const answer = options.find((option) => option.isAnswer === true) || options[0];
          if (answer)
            answer.value = String(child.original || "");
        }
        if (options.length)
          merged.options = options;
        return merged;
      });
    }
    const selectedNodeContent = computed(() => {
      var _a, _b, _c;
      return inlineEditorContent(
        ((_a = selectedNode.value) == null ? void 0 : _a._key) || "empty-node",
        ((_b = selectedNode.value) == null ? void 0 : _b.children) || [],
        ((_c = selectedNode.value) == null ? void 0 : _c.markDefs) || []
      );
    });
    const selectedEdgeContent = computed(() => {
      var _a, _b, _c, _d, _e;
      return inlineEditorContent(
        ((_a = selectedEdge.value) == null ? void 0 : _a._key) || "empty-edge",
        ((_c = (_b = selectedEdge.value) == null ? void 0 : _b.label) == null ? void 0 : _c.children) || [],
        ((_e = (_d = selectedEdge.value) == null ? void 0 : _d.label) == null ? void 0 : _e.markDefs) || []
      );
    });
    function updateSelectedNodeContent(value, sourceKey) {
      if (!sourceKey)
        return;
      const node = draft.nodes.find((item) => item._key === sourceKey);
      if (!node)
        return;
      const content = extractInlineEditorContent(value);
      node.children = mergeBlankMetadata(content.children, node.children);
      node.markDefs = content.markDefs;
    }
    function updateSelectedEdgeContent(value, sourceKey) {
      if (!sourceKey)
        return;
      const edge = draft.edges.find((item) => item._key === sourceKey);
      if (!edge)
        return;
      ensureEdgeLabel(edge);
      const content = extractInlineEditorContent(value);
      edge.label.children = mergeBlankMetadata(content.children, edge.label.children);
      edge.label.markDefs = content.markDefs;
    }
    function structuredCloneSafe(value) {
      return JSON.parse(JSON.stringify(value));
    }
    function applyTemplate() {
      var _a;
      if (props.editing && draft.nodes.length && !window.confirm("应用模板会替换当前流程图，是否继续？"))
        return;
      const next = createFlowChartTemplate(template.value);
      Object.assign(draft, structuredCloneSafe(next));
      selectedNodeKey.value = ((_a = draft.nodes[0]) == null ? void 0 : _a._key) || "";
      selectedEdgeKey.value = "";
      cancelConnect();
      closeContextMenu();
    }
    function nextNodePosition() {
      const index = draft.nodes.length;
      const x = 40 + index % 4 * 220;
      const y = 40 + Math.floor(index / 4) * 120;
      return { x, y };
    }
    function addNode(shape) {
      const { x, y } = nextNodePosition();
      const text = shape === "diamond" ? "判断条件" : shape === "junction" ? "" : "新节点";
      const node = createFlowChartNode(shape, x, y, text);
      draft.nodes.push(node);
      selectedNodeKey.value = node._key;
      selectedEdgeKey.value = "";
    }
    function duplicateSelectedNode() {
      if (!selectedNode.value)
        return;
      const clone = structuredCloneSafe(selectedNode.value);
      clone._key = generateFlowChartKey("node");
      clone.bounds.x += 28;
      clone.bounds.y += 28;
      clone.children = clone.children.map((child) => {
        if (child._type === "normalBlank") {
          return { ...child, _key: generateFlowChartKey("blank"), id: generateFlowChartKey("flow-blank") };
        }
        if (child._type === "wordBlank") {
          return {
            ...child,
            _key: generateFlowChartKey("word-blank"),
            id: generateFlowChartKey("wb"),
            options: Array.isArray(child.options) ? child.options.map((option) => ({ ...option, _key: generateFlowChartKey("word-option") })) : void 0
          };
        }
        return { ...child, _key: generateFlowChartKey("span") };
      });
      draft.nodes.push(clone);
      selectedNodeKey.value = clone._key;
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
    function addConnection(sourceKey, targetKey, sourceAnchor = "auto", targetAnchor = "auto") {
      if (sourceKey === targetKey)
        return;
      const duplicate = draft.edges.some((edge) => edge.source.nodeKey === sourceKey && edge.target.nodeKey === targetKey);
      if (duplicate)
        return;
      draft.edges.push(createFlowChartEdge(sourceKey, targetKey, {
        source: { nodeKey: sourceKey, anchor: sourceAnchor },
        target: { nodeKey: targetKey, anchor: targetAnchor }
      }));
    }
    function handleNodeAnchorClick(nodeKey, anchor) {
      if (!connectFrom.value) {
        selectedNodeKey.value = nodeKey;
        selectedEdgeKey.value = "";
        connectFrom.value = nodeKey;
        connectFromAnchor.value = anchor;
        return;
      }
      if (connectFrom.value === nodeKey)
        return;
      addConnection(connectFrom.value, nodeKey, connectFromAnchor.value || "auto", anchor);
      cancelConnect();
      selectedNodeKey.value = nodeKey;
      selectedEdgeKey.value = "";
    }
    function updateConnectionPointer(event) {
      var _a;
      const rect = (_a = canvasRef.value) == null ? void 0 : _a.getBoundingClientRect();
      if (!rect)
        return;
      const scale = canvasZoom.value || 1;
      connectionDrag.x = (event.clientX - rect.left) / scale;
      connectionDrag.y = (event.clientY - rect.top) / scale;
    }
    function startNodeConnectionDrag(event, nodeKey, anchor) {
      if (event.button !== 0)
        return;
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
    function moveNodeConnection(event) {
      if (!connectionDrag.active || connectionDrag.pointerId !== event.pointerId)
        return;
      updateConnectionPointer(event);
    }
    function finishNodeConnection(event, cancelled = false) {
      if (!connectionDrag.active || connectionDrag.pointerId !== event.pointerId)
        return;
      updateConnectionPointer(event);
      const sourceKey = connectionDrag.sourceKey;
      if (!cancelled) {
        const target = document.elementFromPoint(event.clientX, event.clientY);
        const targetHandle = target == null ? void 0 : target.closest(".WXE-flow-node-handle[data-flow-node-key]");
        const targetNode = target == null ? void 0 : target.closest("[data-flow-node-key]");
        const targetKey = (targetHandle == null ? void 0 : targetHandle.dataset.flowNodeKey) || (targetNode == null ? void 0 : targetNode.dataset.flowNodeKey);
        if (targetKey && targetKey !== sourceKey) {
          const targetAnchor = (targetHandle == null ? void 0 : targetHandle.dataset.flowAnchor) || "auto";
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
    function stopNodeConnection(event) {
      finishNodeConnection(event);
    }
    function cancelNodeConnection(event) {
      finishNodeConnection(event, true);
    }
    function selectOrConnectNode(nodeKey) {
      if (connectFrom.value) {
        addConnection(connectFrom.value, nodeKey, connectFromAnchor.value || "auto");
        cancelConnect();
      }
      selectedNodeKey.value = nodeKey;
      selectedEdgeKey.value = "";
      closeContextMenu();
    }
    function selectEdge(edgeKey) {
      selectedEdgeKey.value = edgeKey;
      selectedNodeKey.value = "";
      cancelConnect();
      closeContextMenu();
      const edge = draft.edges.find((item) => item._key === edgeKey);
      if (edge)
        ensureEdgeLabel(edge);
    }
    function clearSelection() {
      selectedNodeKey.value = "";
      selectedEdgeKey.value = "";
      cancelConnect();
      closeContextMenu();
    }
    function setCanvasZoom(next, anchor) {
      const scroll = scrollRef.value;
      const canvas = canvasRef.value;
      const previousZoom = canvasZoom.value;
      const nextZoom = Math.min(2.5, Math.max(0.5, Math.round(next * 10) / 10));
      if (nextZoom === previousZoom)
        return;
      if (!scroll || !canvas) {
        canvasZoom.value = nextZoom;
        return;
      }
      const rect = canvas.getBoundingClientRect();
      const point = anchor || {
        x: rect.left + rect.width / 2,
        y: rect.top + rect.height / 2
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
    function handleCanvasWheel(event) {
      if (!event.deltaY)
        return;
      const next = canvasZoom.value + (event.deltaY < 0 ? 0.1 : -0.1);
      setCanvasZoom(next, { x: event.clientX, y: event.clientY });
    }
    function startCanvasPan(event) {
      if (event.button !== 0)
        return;
      const target = event.target;
      if (target == null ? void 0 : target.closest(
        ".WXE-flow-editor-node, .WXE-flow-node-handle, .WXE-flow-editor-edge-hit, .WXE-flow-editor-edge-label, .WXE-flow-context-menu"
      ))
        return;
      const scroll = scrollRef.value;
      if (!scroll)
        return;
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
    function moveCanvasPan(event) {
      if (!panState.active || panState.pointerId !== event.pointerId)
        return;
      const scroll = scrollRef.value;
      if (!scroll)
        return;
      scroll.scrollLeft = panState.scrollLeft - (event.clientX - panState.startX);
      scroll.scrollTop = panState.scrollTop - (event.clientY - panState.startY);
    }
    function stopCanvasPan(event) {
      if (event && panState.pointerId !== event.pointerId)
        return;
      panState.active = false;
      panState.pointerId = null;
      window.removeEventListener("pointermove", moveCanvasPan);
      window.removeEventListener("pointerup", stopCanvasPan);
      window.removeEventListener("pointercancel", stopCanvasPan);
    }
    function startNodeResize(event, node) {
      var _a;
      if (event.button !== 0)
        return;
      const rect = (_a = canvasRef.value) == null ? void 0 : _a.getBoundingClientRect();
      resizeState.active = true;
      resizeState.pointerId = event.pointerId;
      resizeState.key = node._key;
      resizeState.startX = event.clientX;
      resizeState.startY = event.clientY;
      resizeState.originWidth = node.bounds.width;
      resizeState.originHeight = node.bounds.height;
      resizeState.scaleX = (rect == null ? void 0 : rect.width) ? editorCanvasSize.value.width / rect.width : 1;
      resizeState.scaleY = (rect == null ? void 0 : rect.height) ? editorCanvasSize.value.height / rect.height : 1;
      window.addEventListener("pointermove", moveNodeResize);
      window.addEventListener("pointerup", stopNodeResize);
      window.addEventListener("pointercancel", stopNodeResize);
    }
    function moveNodeResize(event) {
      if (!resizeState.active || resizeState.pointerId !== event.pointerId)
        return;
      const node = draft.nodes.find((item) => item._key === resizeState.key);
      if (!node)
        return;
      node.bounds.width = Math.max(24, Math.round(
        resizeState.originWidth + (event.clientX - resizeState.startX) * resizeState.scaleX
      ));
      node.bounds.height = Math.max(24, Math.round(
        resizeState.originHeight + (event.clientY - resizeState.startY) * resizeState.scaleY
      ));
    }
    function stopNodeResize(event) {
      if (event && resizeState.pointerId !== event.pointerId)
        return;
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
    function openContextMenu(event, target) {
      var _a;
      const rect = (_a = canvasRef.value) == null ? void 0 : _a.getBoundingClientRect();
      if (!rect)
        return;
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
    function openNodeContextMenu(event, nodeKey) {
      selectedNodeKey.value = nodeKey;
      selectedEdgeKey.value = "";
      openContextMenu(event, { nodeKey });
    }
    function openEdgeContextMenu(event, edgeKey) {
      selectedEdgeKey.value = edgeKey;
      selectedNodeKey.value = "";
      const edge = draft.edges.find((item) => item._key === edgeKey);
      if (edge)
        ensureEdgeLabel(edge);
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
      if (!nodeKey)
        return;
      selectedNodeKey.value = nodeKey;
      selectedEdgeKey.value = "";
      connectFrom.value = nodeKey;
      connectFromAnchor.value = "auto";
    }
    function contextDuplicateNode() {
      const nodeKey = contextMenu.nodeKey;
      closeContextMenu();
      if (!nodeKey)
        return;
      selectedNodeKey.value = nodeKey;
      selectedEdgeKey.value = "";
      duplicateSelectedNode();
    }
    function contextDeleteNode() {
      const nodeKey = contextMenu.nodeKey;
      closeContextMenu();
      if (!nodeKey)
        return;
      selectedNodeKey.value = nodeKey;
      selectedEdgeKey.value = "";
      deleteSelection();
    }
    function contextDeleteEdge() {
      const edgeKey = contextMenu.edgeKey;
      closeContextMenu();
      if (!edgeKey)
        return;
      selectedEdgeKey.value = edgeKey;
      selectedNodeKey.value = "";
      deleteSelection();
    }
    function nodeSummary(key) {
      const node = draft.nodes.find((item) => item._key === key);
      const summary = ((node == null ? void 0 : node.children) || []).map(
        (child) => (child == null ? void 0 : child._type) === "normalBlank" ? "[填空]" : String((child == null ? void 0 : child.text) || "")
      ).join("").replace(/\s+/g, " ");
      return summary.slice(0, 20) || "无文字节点";
    }
    function nodeStyle(node) {
      var _a, _b, _c, _d, _e, _f, _g;
      const borderColor = ((_a = node.styles) == null ? void 0 : _a.borderColor) || "#64748b";
      const borderWidth = Number(((_b = node.styles) == null ? void 0 : _b.borderWidth) ?? (node.shape === "none" ? 0 : 1.5));
      const backgroundColor = ((_c = node.styles) == null ? void 0 : _c.backgroundColor) || (node.shape === "none" ? "transparent" : "#fff");
      return {
        left: `${node.bounds.x}px`,
        top: `${node.bounds.y}px`,
        width: `${node.bounds.width}px`,
        height: `${node.bounds.height}px`,
        borderColor,
        borderWidth: `${borderWidth}px`,
        backgroundColor,
        "--flow-node-border-color": borderColor,
        "--flow-node-border-width": `${borderWidth}px`,
        "--flow-node-background": backgroundColor,
        color: ((_d = node.styles) == null ? void 0 : _d.color) || "#0f172a",
        textAlign: ((_e = node.styles) == null ? void 0 : _e.textAlign) || "center",
        fontSize: `${((_f = node.styles) == null ? void 0 : _f.fontSize) || 16}px`,
        fontWeight: ((_g = node.styles) == null ? void 0 : _g.fontWeight) || 400
      };
    }
    function nodeHandleStyle(node) {
      return {
        left: `${node.bounds.x}px`,
        top: `${node.bounds.y}px`,
        width: `${node.bounds.width}px`,
        height: `${node.bounds.height}px`
      };
    }
    function edgePath(edge) {
      return getFlowChartEdgePath(edge, displayNodes.value);
    }
    function edgeLabelStyle(edge) {
      const point = getFlowChartEdgeLabelPoint(edge, displayNodes.value);
      return { left: `${point.x}px`, top: `${point.y}px` };
    }
    function inlineSpanClass(child) {
      var _a, _b, _c, _d, _e;
      return {
        "is-strong": (_a = child.marks) == null ? void 0 : _a.includes("strong"),
        "is-em": (_b = child.marks) == null ? void 0 : _b.includes("em"),
        "is-underline": (_c = child.marks) == null ? void 0 : _c.includes("underline"),
        "is-strike": (_d = child.marks) == null ? void 0 : _d.includes("strike"),
        "is-code": (_e = child.marks) == null ? void 0 : _e.includes("code")
      };
    }
    function ensureEdgeLabel(edge) {
      var _a, _b, _c;
      if (!edge.label)
        edge.label = { position: 0.5, offsetX: 0, offsetY: 0, children: [], markDefs: [] };
      (_a = edge.label).position ?? (_a.position = 0.5);
      (_b = edge.label).offsetX ?? (_b.offsetX = 0);
      (_c = edge.label).offsetY ?? (_c.offsetY = 0);
    }
    function addEdgeWaypoint() {
      var _a;
      if (!selectedEdge.value)
        return;
      const point = getFlowChartEdgeLabelPoint(selectedEdge.value, displayNodes.value);
      (_a = selectedEdge.value).waypoints || (_a.waypoints = []);
      selectedEdge.value.waypoints.push({ x: Math.round(point.x), y: Math.round(point.y) });
    }
    function removeEdgeWaypoint(index) {
      var _a;
      if (!((_a = selectedEdge.value) == null ? void 0 : _a.waypoints))
        return;
      selectedEdge.value.waypoints.splice(index, 1);
    }
    let dragState = null;
    function startNodeDrag(event, node) {
      var _a;
      if (event.button !== 0)
        return;
      const wasConnecting = Boolean(connectFrom.value);
      selectOrConnectNode(node._key);
      if (wasConnecting)
        return;
      const rect = (_a = canvasRef.value) == null ? void 0 : _a.getBoundingClientRect();
      dragState = {
        key: node._key,
        startX: event.clientX,
        startY: event.clientY,
        originX: node.bounds.x,
        originY: node.bounds.y,
        scaleX: (rect == null ? void 0 : rect.width) ? editorCanvasSize.value.width / rect.width : 1,
        scaleY: (rect == null ? void 0 : rect.height) ? editorCanvasSize.value.height / rect.height : 1
      };
      window.addEventListener("pointermove", moveNode);
      window.addEventListener("pointerup", stopNodeDrag, { once: true });
    }
    function moveNode(event) {
      if (!dragState)
        return;
      const node = draft.nodes.find((item) => item._key === dragState.key);
      if (!node)
        return;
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
    let viewportObserver = null;
    function updateViewportSize() {
      const scroll = scrollRef.value;
      if (!scroll)
        return;
      viewportSize.width = scroll.clientWidth;
      viewportSize.height = scroll.clientHeight;
    }
    onMounted(() => {
      updateViewportSize();
      if (!selectedNodeKey.value && draft.nodes.length)
        selectedNodeKey.value = draft.nodes[0]._key;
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
      viewportObserver == null ? void 0 : viewportObserver.disconnect();
      viewportObserver = null;
    });
    return (_ctx, _cache) => {
      return openBlock(), createElementBlock("div", {
        class: "WXE-flow-editor-mask",
        onMousedown: _cache[29] || (_cache[29] = withModifiers(($event) => _ctx.$emit("cancel"), ["self"]))
      }, [
        createElementVNode("section", {
          class: "WXE-flow-editor-dialog",
          role: "dialog",
          "aria-modal": "true",
          "aria-label": "流程图编辑器",
          onMousedown: closeContextMenu
        }, [
          createElementVNode("header", _hoisted_1$1, [
            createElementVNode("div", null, [
              createElementVNode("strong", null, toDisplayString(__props.editing ? "编辑流程图题" : "插入流程图题"), 1),
              createElementVNode("span", null, toDisplayString(draft.nodes.length) + " 个节点 · " + toDisplayString(draft.edges.length) + " 条连线", 1)
            ]),
            createElementVNode("div", _hoisted_2, [
              createElementVNode("label", null, [
                _cache[31] || (_cache[31] = createTextVNode(" 初始模板 ", -1)),
                withDirectives(createElementVNode("select", {
                  "onUpdate:modelValue": _cache[0] || (_cache[0] = ($event) => template.value = $event),
                  onChange: applyTemplate
                }, [..._cache[30] || (_cache[30] = [
                  createStaticVNode('<option value="linear" data-v-a8ace614>线性流程</option><option value="rail" data-v-a8ace614>侧边工序</option><option value="branch" data-v-a8ace614>判断分支</option><option value="cycle" data-v-a8ace614>循环流程</option><option value="textBranch" data-v-a8ace614>文字分支</option><option value="blank" data-v-a8ace614>空白画布</option>', 6)
                ])], 544), [
                  [vModelSelect, template.value]
                ])
              ]),
              createElementVNode("button", {
                type: "button",
                onClick: _cache[1] || (_cache[1] = ($event) => _ctx.$emit("cancel"))
              }, "关闭")
            ])
          ]),
          createElementVNode("div", _hoisted_3, [
            createElementVNode("aside", _hoisted_4, [
              _cache[38] || (_cache[38] = createElementVNode("h3", null, "添加节点", -1)),
              createElementVNode("div", _hoisted_5, [
                createElementVNode("button", {
                  type: "button",
                  class: "WXE-flow-node-tool",
                  title: "添加文字节点",
                  onClick: _cache[2] || (_cache[2] = ($event) => addNode("none"))
                }, [..._cache[32] || (_cache[32] = [
                  createElementVNode("svg", {
                    viewBox: "0 0 24 24",
                    "aria-hidden": "true"
                  }, [
                    createElementVNode("path", { d: "M5 5h14M12 5v14M8 19h8" })
                  ], -1),
                  createElementVNode("span", null, "文字", -1)
                ])]),
                createElementVNode("button", {
                  type: "button",
                  class: "WXE-flow-node-tool",
                  title: "添加矩形节点",
                  onClick: _cache[3] || (_cache[3] = ($event) => addNode("rectangle"))
                }, [..._cache[33] || (_cache[33] = [
                  createElementVNode("svg", {
                    viewBox: "0 0 24 24",
                    "aria-hidden": "true"
                  }, [
                    createElementVNode("rect", {
                      x: "4",
                      y: "5",
                      width: "16",
                      height: "14",
                      rx: "1"
                    })
                  ], -1),
                  createElementVNode("span", null, "矩形", -1)
                ])]),
                createElementVNode("button", {
                  type: "button",
                  class: "WXE-flow-node-tool",
                  title: "添加圆角矩形节点",
                  onClick: _cache[4] || (_cache[4] = ($event) => addNode("roundedRectangle"))
                }, [..._cache[34] || (_cache[34] = [
                  createElementVNode("svg", {
                    viewBox: "0 0 24 24",
                    "aria-hidden": "true"
                  }, [
                    createElementVNode("rect", {
                      x: "4",
                      y: "5",
                      width: "16",
                      height: "14",
                      rx: "4"
                    })
                  ], -1),
                  createElementVNode("span", null, "圆角矩形", -1)
                ])]),
                createElementVNode("button", {
                  type: "button",
                  class: "WXE-flow-node-tool",
                  title: "添加菱形判断节点",
                  onClick: _cache[5] || (_cache[5] = ($event) => addNode("diamond"))
                }, [..._cache[35] || (_cache[35] = [
                  createElementVNode("svg", {
                    viewBox: "0 0 24 24",
                    "aria-hidden": "true"
                  }, [
                    createElementVNode("path", { d: "m12 3 8 9-8 9-8-9 8-9Z" })
                  ], -1),
                  createElementVNode("span", null, "菱形判断", -1)
                ])]),
                createElementVNode("button", {
                  type: "button",
                  class: "WXE-flow-node-tool",
                  title: "添加圆形/椭圆节点",
                  onClick: _cache[6] || (_cache[6] = ($event) => addNode("ellipse"))
                }, [..._cache[36] || (_cache[36] = [
                  createElementVNode("svg", {
                    viewBox: "0 0 24 24",
                    "aria-hidden": "true"
                  }, [
                    createElementVNode("ellipse", {
                      cx: "12",
                      cy: "12",
                      rx: "8",
                      ry: "6"
                    })
                  ], -1),
                  createElementVNode("span", null, "圆形/椭圆", -1)
                ])]),
                createElementVNode("button", {
                  type: "button",
                  class: "WXE-flow-node-tool",
                  title: "添加起止节点",
                  onClick: _cache[7] || (_cache[7] = ($event) => addNode("terminator"))
                }, [..._cache[37] || (_cache[37] = [
                  createElementVNode("svg", {
                    viewBox: "0 0 24 24",
                    "aria-hidden": "true"
                  }, [
                    createElementVNode("rect", {
                      x: "3",
                      y: "6",
                      width: "18",
                      height: "12",
                      rx: "6"
                    })
                  ], -1),
                  createElementVNode("span", null, "起止节点", -1)
                ])])
              ])
            ]),
            createElementVNode("main", _hoisted_6, [
              connectFrom.value ? (openBlock(), createElementBlock("div", _hoisted_7, [
                createTextVNode(" 正在从“" + toDisplayString(nodeSummary(connectFrom.value)) + "”连线：拖动至另一个节点后松开，按取消停止。 ", 1),
                createElementVNode("button", {
                  type: "button",
                  onClick: cancelConnect
                }, "取消")
              ])) : createCommentVNode("", true),
              createElementVNode("div", _hoisted_8, [
                createElementVNode("button", {
                  type: "button",
                  title: "缩小画布",
                  "aria-label": "缩小画布",
                  onClick: _cache[8] || (_cache[8] = ($event) => setCanvasZoom(canvasZoom.value - 0.1))
                }, "−"),
                createElementVNode("span", null, toDisplayString(canvasZoomPercent.value) + "%", 1),
                createElementVNode("button", {
                  type: "button",
                  title: "放大画布",
                  "aria-label": "放大画布",
                  onClick: _cache[9] || (_cache[9] = ($event) => setCanvasZoom(canvasZoom.value + 0.1))
                }, "＋"),
                createElementVNode("button", {
                  type: "button",
                  title: "重置画布比例",
                  "aria-label": "重置画布比例",
                  onClick: resetCanvasZoom
                }, "重置")
              ]),
              createElementVNode("div", {
                ref_key: "scrollRef",
                ref: scrollRef,
                class: normalizeClass(["WXE-flow-editor-scroll", { "is-panning": panState.active }]),
                onWheel: withModifiers(handleCanvasWheel, ["prevent"])
              }, [
                createElementVNode("div", {
                  class: "WXE-flow-editor-canvas-stage",
                  style: normalizeStyle(canvasStageStyle.value)
                }, [
                  createElementVNode("div", {
                    ref_key: "canvasRef",
                    ref: canvasRef,
                    class: "WXE-flow-editor-canvas",
                    style: normalizeStyle(editorCanvasStyle.value),
                    onPointerdown: startCanvasPan,
                    onClick: withModifiers(clearSelection, ["self"])
                  }, [
                    (openBlock(), createElementBlock("svg", {
                      class: "WXE-flow-editor-edges",
                      viewBox: `0 0 ${editorCanvasSize.value.width} ${editorCanvasSize.value.height}`,
                      preserveAspectRatio: "none"
                    }, [
                      createElementVNode("defs", null, [
                        createElementVNode("marker", {
                          id: endMarkerId,
                          viewBox: "0 0 10 10",
                          refX: "9",
                          refY: "5",
                          markerWidth: "7",
                          markerHeight: "7",
                          orient: "auto-start-reverse"
                        }, [..._cache[39] || (_cache[39] = [
                          createElementVNode("path", {
                            d: "M 0 0 L 10 5 L 0 10 z",
                            fill: "context-stroke"
                          }, null, -1)
                        ])]),
                        createElementVNode("marker", {
                          id: startMarkerId,
                          viewBox: "0 0 10 10",
                          refX: "1",
                          refY: "5",
                          markerWidth: "7",
                          markerHeight: "7",
                          orient: "auto-start-reverse"
                        }, [..._cache[40] || (_cache[40] = [
                          createElementVNode("path", {
                            d: "M 10 0 L 0 5 L 10 10 z",
                            fill: "context-stroke"
                          }, null, -1)
                        ])])
                      ]),
                      (openBlock(true), createElementBlock(Fragment, null, renderList(draft.edges, (edge) => {
                        return openBlock(), createElementBlock("path", {
                          key: edge._key,
                          class: "WXE-flow-editor-edge-hit",
                          d: edgePath(edge),
                          fill: "none",
                          stroke: "transparent",
                          "stroke-width": "14",
                          onMousedown: withModifiers(($event) => selectEdge(edge._key), ["stop", "prevent"]),
                          onContextmenu: withModifiers(($event) => openEdgeContextMenu($event, edge._key), ["stop", "prevent"])
                        }, null, 40, _hoisted_10);
                      }), 128)),
                      (openBlock(true), createElementBlock(Fragment, null, renderList(draft.edges, (edge) => {
                        var _a, _b, _c;
                        return openBlock(), createElementBlock("path", {
                          key: `${edge._key}-visible`,
                          class: normalizeClass(["WXE-flow-editor-edge", { selected: selectedEdgeKey.value === edge._key }]),
                          d: edgePath(edge),
                          fill: "none",
                          stroke: selectedEdgeKey.value === edge._key ? "#2563eb" : ((_a = edge.styles) == null ? void 0 : _a.color) || "#475569",
                          "stroke-width": selectedEdgeKey.value === edge._key ? 2.5 : ((_b = edge.styles) == null ? void 0 : _b.width) || 1.5,
                          "stroke-dasharray": ((_c = edge.styles) == null ? void 0 : _c.dashed) ? "7 5" : void 0,
                          "marker-start": edge.arrow === "both" ? `url(#${startMarkerId})` : void 0,
                          "marker-end": edge.arrow === "end" || edge.arrow === "both" ? `url(#${endMarkerId})` : void 0,
                          "vector-effect": "non-scaling-stroke"
                        }, null, 10, _hoisted_11);
                      }), 128)),
                      connectionDrag.active ? (openBlock(), createElementBlock("path", {
                        key: 0,
                        class: "WXE-flow-editor-connection-preview",
                        d: connectionPreviewPath.value,
                        fill: "none",
                        stroke: "#2563eb",
                        "stroke-width": "2",
                        "stroke-dasharray": "6 4",
                        "pointer-events": "none"
                      }, null, 8, _hoisted_12)) : createCommentVNode("", true)
                    ], 8, _hoisted_9)),
                    (openBlock(true), createElementBlock(Fragment, null, renderList(displayNodes.value, (node) => {
                      return openBlock(), createElementBlock(Fragment, {
                        key: node._key
                      }, [
                        createElementVNode("button", {
                          type: "button",
                          class: normalizeClass(["WXE-flow-editor-node", [`is-${node.shape}`, { selected: selectedNodeKey.value === node._key }]]),
                          "data-flow-node-key": node._key,
                          style: normalizeStyle(nodeStyle(node)),
                          onPointerdown: ($event) => startNodeDrag($event, node),
                          onClick: withModifiers(($event) => selectOrConnectNode(node._key), ["stop"]),
                          onContextmenu: withModifiers(($event) => openNodeContextMenu($event, node._key), ["stop", "prevent"]),
                          onDblclick: _cache[10] || (_cache[10] = withModifiers(() => {
                          }, ["stop"]))
                        }, [
                          createElementVNode("span", _hoisted_14, [
                            (openBlock(true), createElementBlock(Fragment, null, renderList(node.children, (child) => {
                              return openBlock(), createElementBlock(Fragment, {
                                key: child._key
                              }, [
                                child._type === "span" ? (openBlock(), createElementBlock("span", {
                                  key: 0,
                                  class: normalizeClass(inlineSpanClass(child))
                                }, toDisplayString(child.text), 3)) : child._type === "wordBlank" ? (openBlock(), createElementBlock("span", _hoisted_15, "[" + toDisplayString(child.original || child.id || "") + "]", 1)) : child._type === "normalBlank" ? (openBlock(), createElementBlock("span", {
                                  key: 2,
                                  class: normalizeClass(["WXE-flow-editor-blank", `is-${child.presentation || "dotted"}`]),
                                  style: normalizeStyle({ minWidth: `${child.minWidth || 96}px` })
                                }, toDisplayString(child.placeholder || flowBlankLabel(child)), 7)) : createCommentVNode("", true)
                              ], 64);
                            }), 128))
                          ]),
                          createElementVNode("span", {
                            class: "WXE-flow-node-resizer",
                            role: "button",
                            tabindex: "0",
                            "aria-label": "调整节点大小",
                            title: "拖动调整节点大小",
                            onPointerdown: withModifiers(($event) => startNodeResize($event, node), ["stop", "prevent"])
                          }, null, 40, _hoisted_16)
                        ], 46, _hoisted_13),
                        createElementVNode("div", {
                          class: normalizeClass(["WXE-flow-node-handles", { active: connectFrom.value === node._key }]),
                          style: normalizeStyle(nodeHandleStyle(node)),
                          onPointerdown: _cache[11] || (_cache[11] = withModifiers(() => {
                          }, ["stop"])),
                          onContextmenu: withModifiers(($event) => openNodeContextMenu($event, node._key), ["stop", "prevent"])
                        }, [
                          (openBlock(), createElementBlock(Fragment, null, renderList(nodeAnchors, (anchor) => {
                            return createElementVNode("span", {
                              key: anchor.value,
                              class: normalizeClass(["WXE-flow-node-handle", `is-${anchor.value}`]),
                              "data-flow-node-key": node._key,
                              "data-flow-anchor": anchor.value,
                              role: "button",
                              tabindex: "0",
                              "aria-label": `从${anchor.label}连接节点`,
                              title: `从${anchor.label}连接`,
                              onPointerdown: withModifiers(($event) => startNodeConnectionDrag($event, node._key, anchor.value), ["stop", "prevent"]),
                              onKeydown: withKeys(withModifiers(($event) => handleNodeAnchorClick(node._key, anchor.value), ["stop", "prevent"]), ["enter"])
                            }, null, 42, _hoisted_18);
                          }), 64))
                        ], 46, _hoisted_17)
                      ], 64);
                    }), 128)),
                    (openBlock(true), createElementBlock(Fragment, null, renderList(edgesWithLabels.value, (edge) => {
                      var _a;
                      return openBlock(), createElementBlock("button", {
                        key: `${edge._key}-label`,
                        type: "button",
                        class: normalizeClass(["WXE-flow-editor-edge-label", { selected: selectedEdgeKey.value === edge._key }]),
                        style: normalizeStyle(edgeLabelStyle(edge)),
                        onClick: withModifiers(($event) => selectEdge(edge._key), ["stop"]),
                        onContextmenu: withModifiers(($event) => openEdgeContextMenu($event, edge._key), ["stop", "prevent"])
                      }, [
                        (openBlock(true), createElementBlock(Fragment, null, renderList(((_a = edge.label) == null ? void 0 : _a.children) || [], (child) => {
                          return openBlock(), createElementBlock(Fragment, {
                            key: child._key
                          }, [
                            child._type === "span" ? (openBlock(), createElementBlock("span", {
                              key: 0,
                              class: normalizeClass(inlineSpanClass(child))
                            }, toDisplayString(child.text), 3)) : child._type === "wordBlank" ? (openBlock(), createElementBlock("span", _hoisted_20, "[" + toDisplayString(child.original || child.id || "") + "]", 1)) : child._type === "normalBlank" ? (openBlock(), createElementBlock("span", {
                              key: 2,
                              class: normalizeClass(["WXE-flow-editor-blank", `is-${child.presentation || "dotted"}`]),
                              style: normalizeStyle({ minWidth: `${child.minWidth || 96}px` })
                            }, toDisplayString(child.placeholder || flowBlankLabel(child)), 7)) : createCommentVNode("", true)
                          ], 64);
                        }), 128))
                      ], 46, _hoisted_19);
                    }), 128)),
                    contextMenu.visible ? (openBlock(), createElementBlock("div", {
                      key: 0,
                      class: "WXE-flow-context-menu",
                      style: normalizeStyle({
                        left: `${contextMenu.x}px`,
                        top: `${contextMenu.y}px`,
                        transform: `scale(${1 / canvasZoom.value})`,
                        transformOrigin: "top left"
                      }),
                      onMousedown: _cache[12] || (_cache[12] = withModifiers(() => {
                      }, ["stop"]))
                    }, [
                      contextMenu.nodeKey ? (openBlock(), createElementBlock(Fragment, { key: 0 }, [
                        createElementVNode("button", {
                          type: "button",
                          onClick: contextConnectNode
                        }, "从此节点连线"),
                        createElementVNode("button", {
                          type: "button",
                          onClick: contextDuplicateNode
                        }, "复制节点"),
                        createElementVNode("button", {
                          type: "button",
                          class: "danger",
                          onClick: contextDeleteNode
                        }, "删除节点")
                      ], 64)) : contextMenu.edgeKey ? (openBlock(), createElementBlock("button", {
                        key: 1,
                        type: "button",
                        class: "danger",
                        onClick: contextDeleteEdge
                      }, "删除连线")) : createCommentVNode("", true)
                    ], 36)) : createCommentVNode("", true)
                  ], 36)
                ], 4)
              ], 34)
            ]),
            createElementVNode("aside", _hoisted_21, [
              !selectedEdge.value ? (openBlock(), createElementBlock(Fragment, { key: 0 }, [
                _cache[53] || (_cache[53] = createElementVNode("h3", null, "节点属性", -1)),
                createElementVNode("div", {
                  class: normalizeClass(["WXE-flow-properties-body", { "is-disabled": !selectedNode.value }])
                }, [
                  createElementVNode("label", null, [
                    _cache[42] || (_cache[42] = createTextVNode("图形 ", -1)),
                    withDirectives(createElementVNode("select", {
                      "onUpdate:modelValue": _cache[13] || (_cache[13] = ($event) => propertiesNode.value.shape = $event)
                    }, [..._cache[41] || (_cache[41] = [
                      createStaticVNode('<option value="none" data-v-a8ace614>无边框文字</option><option value="rectangle" data-v-a8ace614>矩形</option><option value="roundedRectangle" data-v-a8ace614>圆角矩形</option><option value="diamond" data-v-a8ace614>菱形判断</option><option value="ellipse" data-v-a8ace614>圆形/椭圆</option><option value="terminator" data-v-a8ace614>起止节点</option><option value="junction" data-v-a8ace614>连接点</option>', 7)
                    ])], 512), [
                      [vModelSelect, propertiesNode.value.shape]
                    ])
                  ]),
                  createElementVNode("div", _hoisted_22, [
                    _cache[43] || (_cache[43] = createElementVNode("label", null, "内容", -1)),
                    selectedNode.value ? (openBlock(), createBlock(FlowChartInlineEditor, {
                      key: `node-editor-${propertiesNode.value._key}`,
                      "model-value": selectedNodeContent.value,
                      "source-key": propertiesNode.value._key,
                      "normal-blank-start-index": selectedNodeBlankStartIndex.value,
                      "onUpdate:modelValue": updateSelectedNodeContent
                    }, null, 8, ["model-value", "source-key", "normal-blank-start-index"])) : createCommentVNode("", true)
                  ]),
                  createElementVNode("div", _hoisted_23, [
                    createElementVNode("label", null, [
                      _cache[44] || (_cache[44] = createTextVNode("X ", -1)),
                      withDirectives(createElementVNode("input", {
                        "onUpdate:modelValue": _cache[14] || (_cache[14] = ($event) => propertiesNode.value.bounds.x = $event),
                        type: "number",
                        min: "0"
                      }, null, 512), [
                        [
                          vModelText,
                          propertiesNode.value.bounds.x,
                          void 0,
                          { number: true }
                        ]
                      ])
                    ]),
                    createElementVNode("label", null, [
                      _cache[45] || (_cache[45] = createTextVNode("Y ", -1)),
                      withDirectives(createElementVNode("input", {
                        "onUpdate:modelValue": _cache[15] || (_cache[15] = ($event) => propertiesNode.value.bounds.y = $event),
                        type: "number",
                        min: "0"
                      }, null, 512), [
                        [
                          vModelText,
                          propertiesNode.value.bounds.y,
                          void 0,
                          { number: true }
                        ]
                      ])
                    ]),
                    createElementVNode("label", null, [
                      _cache[46] || (_cache[46] = createTextVNode("宽 ", -1)),
                      withDirectives(createElementVNode("input", {
                        "onUpdate:modelValue": _cache[16] || (_cache[16] = ($event) => propertiesNode.value.bounds.width = $event),
                        type: "number",
                        min: "12"
                      }, null, 512), [
                        [
                          vModelText,
                          propertiesNode.value.bounds.width,
                          void 0,
                          { number: true }
                        ]
                      ])
                    ]),
                    createElementVNode("label", null, [
                      _cache[47] || (_cache[47] = createTextVNode("高 ", -1)),
                      withDirectives(createElementVNode("input", {
                        "onUpdate:modelValue": _cache[17] || (_cache[17] = ($event) => propertiesNode.value.bounds.height = $event),
                        type: "number",
                        min: "12"
                      }, null, 512), [
                        [
                          vModelText,
                          propertiesNode.value.bounds.height,
                          void 0,
                          { number: true }
                        ]
                      ])
                    ])
                  ]),
                  createElementVNode("div", _hoisted_24, [
                    createElementVNode("label", null, [
                      _cache[48] || (_cache[48] = createTextVNode("字号 ", -1)),
                      withDirectives(createElementVNode("input", {
                        "onUpdate:modelValue": _cache[18] || (_cache[18] = ($event) => propertiesNode.value.styles.fontSize = $event),
                        type: "number",
                        min: "10",
                        max: "48"
                      }, null, 512), [
                        [
                          vModelText,
                          propertiesNode.value.styles.fontSize,
                          void 0,
                          { number: true }
                        ]
                      ])
                    ]),
                    createElementVNode("label", null, [
                      _cache[50] || (_cache[50] = createTextVNode("字重 ", -1)),
                      withDirectives(createElementVNode("select", {
                        "onUpdate:modelValue": _cache[19] || (_cache[19] = ($event) => propertiesNode.value.styles.fontWeight = $event)
                      }, [..._cache[49] || (_cache[49] = [
                        createElementVNode("option", { value: 400 }, "常规", -1),
                        createElementVNode("option", { value: 600 }, "半粗", -1),
                        createElementVNode("option", { value: 700 }, "加粗", -1)
                      ])], 512), [
                        [
                          vModelSelect,
                          propertiesNode.value.styles.fontWeight,
                          void 0,
                          { number: true }
                        ]
                      ])
                    ]),
                    createElementVNode("label", null, [
                      _cache[52] || (_cache[52] = createTextVNode("对齐 ", -1)),
                      withDirectives(createElementVNode("select", {
                        "onUpdate:modelValue": _cache[20] || (_cache[20] = ($event) => propertiesNode.value.styles.textAlign = $event)
                      }, [..._cache[51] || (_cache[51] = [
                        createElementVNode("option", { value: "left" }, "左", -1),
                        createElementVNode("option", { value: "center" }, "中", -1),
                        createElementVNode("option", { value: "right" }, "右", -1)
                      ])], 512), [
                        [vModelSelect, propertiesNode.value.styles.textAlign]
                      ])
                    ])
                  ]),
                  createVNode(unref(WordBlankSettings), { blanks: selectedNodeWordBlanks.value }, null, 8, ["blanks"])
                ], 2),
                !selectedNode.value ? (openBlock(), createElementBlock("p", _hoisted_25, "当前未选中节点，属性暂不可编辑；点击画布中的节点后即可修改。")) : createCommentVNode("", true)
              ], 64)) : (openBlock(), createElementBlock(Fragment, { key: 1 }, [
                _cache[64] || (_cache[64] = createElementVNode("h3", null, "连线属性", -1)),
                createElementVNode("label", null, [
                  _cache[55] || (_cache[55] = createTextVNode("线型 ", -1)),
                  withDirectives(createElementVNode("select", {
                    "onUpdate:modelValue": _cache[21] || (_cache[21] = ($event) => selectedEdge.value.route = $event)
                  }, [..._cache[54] || (_cache[54] = [
                    createElementVNode("option", { value: "straight" }, "直线", -1),
                    createElementVNode("option", { value: "orthogonal" }, "正交折线", -1),
                    createElementVNode("option", { value: "bezier" }, "曲线", -1)
                  ])], 512), [
                    [vModelSelect, selectedEdge.value.route]
                  ])
                ]),
                createElementVNode("label", null, [
                  _cache[57] || (_cache[57] = createTextVNode("箭头 ", -1)),
                  withDirectives(createElementVNode("select", {
                    "onUpdate:modelValue": _cache[22] || (_cache[22] = ($event) => selectedEdge.value.arrow = $event)
                  }, [..._cache[56] || (_cache[56] = [
                    createElementVNode("option", { value: "none" }, "无箭头", -1),
                    createElementVNode("option", { value: "end" }, "尾部箭头", -1),
                    createElementVNode("option", { value: "both" }, "双向箭头", -1)
                  ])], 512), [
                    [vModelSelect, selectedEdge.value.arrow]
                  ])
                ]),
                createElementVNode("div", _hoisted_26, [
                  createElementVNode("label", null, [
                    _cache[58] || (_cache[58] = createTextVNode("起点 ", -1)),
                    withDirectives(createElementVNode("select", {
                      "onUpdate:modelValue": _cache[23] || (_cache[23] = ($event) => selectedEdge.value.source.anchor = $event)
                    }, [
                      (openBlock(), createElementBlock(Fragment, null, renderList(anchors, (anchor) => {
                        return createElementVNode("option", {
                          key: anchor.value,
                          value: anchor.value
                        }, toDisplayString(anchor.label), 9, _hoisted_27);
                      }), 64))
                    ], 512), [
                      [vModelSelect, selectedEdge.value.source.anchor]
                    ])
                  ]),
                  createElementVNode("label", null, [
                    _cache[59] || (_cache[59] = createTextVNode("终点 ", -1)),
                    withDirectives(createElementVNode("select", {
                      "onUpdate:modelValue": _cache[24] || (_cache[24] = ($event) => selectedEdge.value.target.anchor = $event)
                    }, [
                      (openBlock(), createElementBlock(Fragment, null, renderList(anchors, (anchor) => {
                        return createElementVNode("option", {
                          key: anchor.value,
                          value: anchor.value
                        }, toDisplayString(anchor.label), 9, _hoisted_28);
                      }), 64))
                    ], 512), [
                      [vModelSelect, selectedEdge.value.target.anchor]
                    ])
                  ])
                ]),
                _cache[65] || (_cache[65] = createElementVNode("h3", null, "折点/曲线控制点", -1)),
                (openBlock(true), createElementBlock(Fragment, null, renderList(selectedEdge.value.waypoints || [], (point, index) => {
                  return openBlock(), createElementBlock("div", {
                    key: index,
                    class: "WXE-flow-waypoint-row"
                  }, [
                    withDirectives(createElementVNode("input", {
                      "onUpdate:modelValue": ($event) => point.x = $event,
                      type: "number",
                      "aria-label": "控制点 X"
                    }, null, 8, _hoisted_29), [
                      [
                        vModelText,
                        point.x,
                        void 0,
                        { number: true }
                      ]
                    ]),
                    withDirectives(createElementVNode("input", {
                      "onUpdate:modelValue": ($event) => point.y = $event,
                      type: "number",
                      "aria-label": "控制点 Y"
                    }, null, 8, _hoisted_30), [
                      [
                        vModelText,
                        point.y,
                        void 0,
                        { number: true }
                      ]
                    ]),
                    createElementVNode("button", {
                      type: "button",
                      class: "danger-icon",
                      title: "删除控制点",
                      onClick: ($event) => removeEdgeWaypoint(index)
                    }, "×", 8, _hoisted_31)
                  ]);
                }), 128)),
                createElementVNode("button", {
                  type: "button",
                  class: "primary-soft",
                  onClick: addEdgeWaypoint
                }, "＋添加控制点"),
                createElementVNode("div", _hoisted_32, [
                  _cache[60] || (_cache[60] = createElementVNode("label", null, "连线文字/填空", -1)),
                  (openBlock(), createBlock(FlowChartInlineEditor, {
                    key: `edge-editor-${selectedEdge.value._key}`,
                    "model-value": selectedEdgeContent.value,
                    "source-key": selectedEdge.value._key,
                    "normal-blank-start-index": selectedEdgeBlankStartIndex.value,
                    "onUpdate:modelValue": updateSelectedEdgeContent
                  }, null, 8, ["model-value", "source-key", "normal-blank-start-index"]))
                ]),
                createElementVNode("div", _hoisted_33, [
                  createElementVNode("label", null, [
                    _cache[61] || (_cache[61] = createTextVNode("位置 ", -1)),
                    withDirectives(createElementVNode("input", {
                      "onUpdate:modelValue": _cache[25] || (_cache[25] = ($event) => selectedEdge.value.label.position = $event),
                      type: "number",
                      min: "0",
                      max: "1",
                      step: "0.05"
                    }, null, 512), [
                      [
                        vModelText,
                        selectedEdge.value.label.position,
                        void 0,
                        { number: true }
                      ]
                    ])
                  ]),
                  createElementVNode("label", null, [
                    _cache[62] || (_cache[62] = createTextVNode("水平偏移 ", -1)),
                    withDirectives(createElementVNode("input", {
                      "onUpdate:modelValue": _cache[26] || (_cache[26] = ($event) => selectedEdge.value.label.offsetX = $event),
                      type: "number"
                    }, null, 512), [
                      [
                        vModelText,
                        selectedEdge.value.label.offsetX,
                        void 0,
                        { number: true }
                      ]
                    ])
                  ]),
                  createElementVNode("label", null, [
                    _cache[63] || (_cache[63] = createTextVNode("垂直偏移 ", -1)),
                    withDirectives(createElementVNode("input", {
                      "onUpdate:modelValue": _cache[27] || (_cache[27] = ($event) => selectedEdge.value.label.offsetY = $event),
                      type: "number"
                    }, null, 512), [
                      [
                        vModelText,
                        selectedEdge.value.label.offsetY,
                        void 0,
                        { number: true }
                      ]
                    ])
                  ])
                ]),
                createVNode(unref(WordBlankSettings), { blanks: selectedEdgeWordBlanks.value }, null, 8, ["blanks"])
              ], 64))
            ])
          ]),
          createElementVNode("footer", _hoisted_34, [
            _cache[66] || (_cache[66] = createElementVNode("span", null, "提示：双击流程图块可再次编辑；保存后可使用主编辑器撤销。", -1)),
            createElementVNode("div", null, [
              createElementVNode("button", {
                type: "button",
                onClick: _cache[28] || (_cache[28] = ($event) => _ctx.$emit("cancel"))
              }, "取消"),
              createElementVNode("button", {
                type: "button",
                class: "primary",
                onClick: save
              }, "保存流程图")
            ])
          ])
        ], 32)
      ], 32);
    };
  }
});
const FlowChartEditorDialog_vue_vue_type_style_index_0_scoped_a8ace614_lang = "";
const FlowChartEditorDialog = /* @__PURE__ */ _export_sfc(_sfc_main$1, [["__scopeId", "data-v-a8ace614"]]);
const _hoisted_1 = {
  key: 0,
  class: "WXE-label"
};
const _sfc_main = /* @__PURE__ */ defineComponent({
  __name: "FlowChartAction",
  setup(__props) {
    const editor = inject("editor");
    const flowChartDialogOpener = inject("flowChartDialogOpener", null);
    const injectedNormalBlankStartIndex = inject("normalBlankStartIndex", { value: 0 });
    const injectedShowLabel = inject("showLabel", { value: true });
    const showLabel = computed(() => (injectedShowLabel == null ? void 0 : injectedShowLabel.value) !== false);
    const dialogVisible = ref(false);
    const dialogKey = ref(0);
    const editingPosition = ref(null);
    const dialogNormalBlankStartIndex = ref(0);
    const draftChart = ref(createFlowChartTemplate("linear"));
    const resolveNormalBlankStartIndex = (position) => {
      const instance = editor == null ? void 0 : editor.value;
      const baseIndex = normalizeNormalBlankStartIndex(injectedNormalBlankStartIndex == null ? void 0 : injectedNormalBlankStartIndex.value);
      return instance ? baseIndex + countNumberedNormalBlanksBeforePosition(instance.state.doc, position) : baseIndex;
    };
    const openInsertDialog = () => {
      if (!(editor == null ? void 0 : editor.value))
        return;
      editingPosition.value = null;
      dialogNormalBlankStartIndex.value = resolveNormalBlankStartIndex(
        editor.value.state.selection.from
      );
      draftChart.value = createFlowChartTemplate("linear");
      dialogKey.value += 1;
      dialogVisible.value = true;
    };
    const openStructureDialog = (payload) => {
      if (!(editor == null ? void 0 : editor.value) || typeof (payload == null ? void 0 : payload.position) !== "number")
        return;
      editingPosition.value = payload.position;
      dialogNormalBlankStartIndex.value = resolveNormalBlankStartIndex(payload.position);
      draftChart.value = normalizeFlowChart(payload.chart);
      dialogKey.value += 1;
      dialogVisible.value = true;
    };
    onMounted(() => {
      if (flowChartDialogOpener)
        flowChartDialogOpener.value = openStructureDialog;
    });
    onBeforeUnmount(() => {
      if ((flowChartDialogOpener == null ? void 0 : flowChartDialogOpener.value) === openStructureDialog)
        flowChartDialogOpener.value = null;
    });
    const closeDialog = () => {
      dialogVisible.value = false;
      editingPosition.value = null;
      dialogNormalBlankStartIndex.value = 0;
    };
    const saveChart = (chart) => {
      const instance = editor == null ? void 0 : editor.value;
      if (!instance)
        return;
      if (editingPosition.value === null) {
        instance.chain().focus().insertFlowChart(chart).run();
      } else {
        instance.chain().focus().updateFlowChartAt(editingPosition.value, chart).run();
      }
      closeDialog();
    };
    return (_ctx, _cache) => {
      return openBlock(), createElementBlock(Fragment, null, [
        createElementVNode("div", {
          class: "WXE-toolbar-item",
          title: "插入流程图题",
          onMousedown: _cache[0] || (_cache[0] = withModifiers(() => {
          }, ["prevent"])),
          onClick: openInsertDialog
        }, [
          _cache[1] || (_cache[1] = createStaticVNode('<svg class="WXE-icon-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><rect x="4" y="3" width="16" height="4" rx="1"></rect><path d="M12 7v4m0 0-2-2m2 2 2-2"></path><path d="M12 11H7v3m5-3h5v3"></path><rect x="3" y="15" width="8" height="5" rx="1"></rect><path d="m17 14 4 3.5-4 3.5-4-3.5z"></path></svg>', 1)),
          showLabel.value ? (openBlock(), createElementBlock("span", _hoisted_1, "流程图题")) : createCommentVNode("", true)
        ], 32),
        (openBlock(), createBlock(Teleport, { to: "body" }, [
          dialogVisible.value ? (openBlock(), createBlock(FlowChartEditorDialog, {
            key: dialogKey.value,
            "model-value": draftChart.value,
            editing: editingPosition.value !== null,
            "normal-blank-start-index": dialogNormalBlankStartIndex.value,
            onSave: saveChart,
            onCancel: closeDialog
          }, null, 8, ["model-value", "editing", "normal-blank-start-index"])) : createCommentVNode("", true)
        ]))
      ], 64);
    };
  }
});
export {
  _sfc_main as default
};
