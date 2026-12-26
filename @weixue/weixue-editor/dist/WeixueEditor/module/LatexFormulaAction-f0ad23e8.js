import { defineComponent, inject, computed, ref, openBlock, createElementBlock, Fragment, createElementVNode, withModifiers, createCommentVNode, createBlock } from "vue";
import { L as LatexFormulaDialog } from "./weixue-editor-c9043257.js";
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
import "./html-6e5ab6be.js";
import "@tiptap/pm/view";
import "@tiptap/pm/history";
import "@tiptap/pm/model";
import "@tiptap/pm/transform";
import "@tiptap/pm/tables";
import "@tiptap/extension-table";
import "@tiptap/extension-table-row";
import "@tiptap/extension-table-cell";
import "@tiptap/extension-table-header";
const _hoisted_1 = {
  key: 0,
  class: "WXE-label"
};
const _sfc_main = /* @__PURE__ */ defineComponent({
  __name: "LatexFormulaAction",
  setup(__props) {
    const editor = inject("editor");
    const injectedShowLabel = inject("showLabel", { value: true });
    const showLabel = computed(() => injectedShowLabel == null ? void 0 : injectedShowLabel.value);
    const dialogVisible = ref(false);
    const initialValue = ref({});
    const savedSelection = ref(null);
    function generateFormulaKey() {
      if (typeof crypto !== "undefined" && "randomUUID" in crypto) {
        return crypto.randomUUID().slice(0, 8);
      }
      return Math.random().toString(36).slice(2, 10);
    }
    const openDialog = () => {
      var _a, _b, _c;
      const instance = editor.value;
      if (!instance)
        return;
      const { state } = instance;
      const selectedNode = (_a = state.selection) == null ? void 0 : _a.node;
      savedSelection.value = {
        from: state.selection.from,
        to: state.selection.to,
        isFormulaNode: ((_b = selectedNode == null ? void 0 : selectedNode.type) == null ? void 0 : _b.name) === "latexFormula"
      };
      if (((_c = selectedNode == null ? void 0 : selectedNode.type) == null ? void 0 : _c.name) === "latexFormula") {
        initialValue.value = { ...selectedNode.attrs };
      } else {
        initialValue.value = {};
      }
      dialogVisible.value = true;
    };
    const insertFormula = (attrs) => {
      const instance = editor.value;
      if (!instance)
        return;
      const selection = savedSelection.value;
      const nextAttrs = {
        ...attrs,
        _key: attrs._key || generateFormulaKey()
      };
      if (selection == null ? void 0 : selection.isFormulaNode) {
        instance.chain().focus().setNodeSelection(Math.max(0, selection.from)).updateAttributes("latexFormula", nextAttrs).run();
      } else {
        const docSize = instance.state.doc.content.size;
        const from = selection ? Math.max(1, Math.min(selection.from, docSize)) : docSize;
        const to = selection ? Math.max(from, Math.min(selection.to, docSize)) : docSize;
        instance.chain().focus().setTextSelection({ from, to }).insertContent({ type: "latexFormula", attrs: nextAttrs }).run();
      }
      dialogVisible.value = false;
      savedSelection.value = null;
    };
    return (_ctx, _cache) => {
      return openBlock(), createElementBlock(Fragment, null, [
        createElementVNode("div", {
          class: "WXE-toolbar-item",
          title: "插入 LaTeX 公式",
          onMousedown: withModifiers(openDialog, ["prevent"])
        }, [
          _cache[1] || (_cache[1] = createElementVNode("svg", {
            class: "WXE-icon-svg",
            viewBox: "0 0 24 24",
            fill: "none",
            stroke: "currentColor",
            "stroke-width": "2.5"
          }, [
            createElementVNode("path", { d: "M18 7V5a1 1 0 0 0-1-1H6.5a.5.5 0 0 0-.4.8l4.5 6a2 2 0 0 1 0 2.4l-4.5 6a.5.5 0 0 0 .4.8H17a1 1 0 0 0 1-1v-2" })
          ], -1)),
          showLabel.value ? (openBlock(), createElementBlock("span", _hoisted_1, "公式")) : createCommentVNode("", true)
        ], 32),
        dialogVisible.value ? (openBlock(), createBlock(LatexFormulaDialog, {
          key: 0,
          visible: dialogVisible.value,
          "initial-value": initialValue.value,
          onConfirm: insertFormula,
          onCancel: _cache[0] || (_cache[0] = ($event) => dialogVisible.value = false)
        }, null, 8, ["visible", "initial-value"])) : createCommentVNode("", true)
      ], 64);
    };
  }
});
export {
  _sfc_main as default
};
