import { defineComponent, inject, computed, openBlock, createElementBlock, createElementVNode, createCommentVNode } from "vue";
import { a as generateSquareId } from "./weixue-editor-c9043257.js";
import { _ as _export_sfc } from "./html-6e5ab6be.js";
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
const _hoisted_1 = {
  key: 0,
  class: "WXE-label"
};
const _sfc_main = /* @__PURE__ */ defineComponent({
  __name: "InsertSquareAction",
  setup(__props) {
    const editor = inject("editor");
    const injectedShowLabel = inject("showLabel", { value: true });
    const showLabel = computed(() => injectedShowLabel == null ? void 0 : injectedShowLabel.value);
    const handleInsertSquare = () => {
      if (!editor.value)
        return;
      const squareId = generateSquareId(editor.value);
      editor.value.chain().focus().insertSquare(squareId).run();
    };
    return (_ctx, _cache) => {
      return openBlock(), createElementBlock("div", {
        class: "WXE-toolbar-item",
        onClick: handleInsertSquare,
        title: "插入句子插入方块 [■]"
      }, [
        _cache[0] || (_cache[0] = createElementVNode("span", { class: "WXE-icon" }, "■", -1)),
        showLabel.value ? (openBlock(), createElementBlock("span", _hoisted_1, "插入方块")) : createCommentVNode("", true)
      ]);
    };
  }
});
const InsertSquareAction_vue_vue_type_style_index_0_scoped_344e80b1_lang = "";
const InsertSquareAction = /* @__PURE__ */ _export_sfc(_sfc_main, [["__scopeId", "data-v-344e80b1"]]);
export {
  InsertSquareAction as default
};
