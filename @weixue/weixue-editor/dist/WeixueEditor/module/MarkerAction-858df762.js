import { defineComponent, inject, computed, openBlock, createElementBlock, createElementVNode, createCommentVNode } from "vue";
import { b as generateParagraphId } from "./weixue-editor-c9043257.js";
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
  __name: "MarkerAction",
  setup(__props) {
    const editor = inject("editor");
    const injectedShowLabel = inject("showLabel", { value: true });
    const showLabel = computed(() => injectedShowLabel == null ? void 0 : injectedShowLabel.value);
    const handleInsertMarker = () => {
      if (!editor.value)
        return;
      const markerId = generateParagraphId(editor.value);
      editor.value.chain().focus().insertParagraphMarker(markerId).run();
    };
    return (_ctx, _cache) => {
      return openBlock(), createElementBlock("div", {
        class: "WXE-toolbar-item",
        onClick: handleInsertMarker,
        title: "插入段落锚点 (📍)"
      }, [
        _cache[0] || (_cache[0] = createElementVNode("span", { class: "WXE-icon" }, "📍", -1)),
        showLabel.value ? (openBlock(), createElementBlock("span", _hoisted_1, "段落锚点")) : createCommentVNode("", true)
      ]);
    };
  }
});
const MarkerAction_vue_vue_type_style_index_0_scoped_385a1614_lang = "";
const MarkerAction = /* @__PURE__ */ _export_sfc(_sfc_main, [["__scopeId", "data-v-385a1614"]]);
export {
  MarkerAction as default
};
