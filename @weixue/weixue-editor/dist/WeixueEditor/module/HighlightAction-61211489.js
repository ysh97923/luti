import { defineComponent, inject, computed, openBlock, createElementBlock, withModifiers, createStaticVNode, createCommentVNode } from "vue";
import { d as generateHighlightId } from "./weixue-editor-c9043257.js";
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
  __name: "HighlightAction",
  setup(__props) {
    const editor = inject("editor");
    const injectedShowLabel = inject("showLabel", { value: true });
    const showLabel = computed(() => (injectedShowLabel == null ? void 0 : injectedShowLabel.value) !== false);
    const addQuestionHighlight = () => {
      const instance = editor == null ? void 0 : editor.value;
      if (!instance)
        return;
      instance.chain().focus().addQuestionHighlight(generateHighlightId(instance)).run();
    };
    return (_ctx, _cache) => {
      return openBlock(), createElementBlock("div", {
        class: "WXE-toolbar-item question-highlight-action",
        role: "button",
        title: "标记高亮",
        onMousedown: _cache[0] || (_cache[0] = withModifiers(() => {
        }, ["prevent"])),
        onClick: addQuestionHighlight
      }, [
        _cache[1] || (_cache[1] = createStaticVNode('<svg class="WXE-icon-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" data-v-50c49ff6><path d="m9 11 4 4" data-v-50c49ff6></path><path d="m4 20 5-1 10-10a2.12 2.12 0 0 0-3-3L6 16l-2 4Z" data-v-50c49ff6></path><path d="m14.5 7.5 3 3" data-v-50c49ff6></path><path d="M3 22h12" data-v-50c49ff6></path></svg>', 1)),
        showLabel.value ? (openBlock(), createElementBlock("span", _hoisted_1, "标记高亮")) : createCommentVNode("", true)
      ], 32);
    };
  }
});
const HighlightAction_vue_vue_type_style_index_0_scoped_50c49ff6_lang = "";
const HighlightAction = /* @__PURE__ */ _export_sfc(_sfc_main, [["__scopeId", "data-v-50c49ff6"]]);
export {
  HighlightAction as default
};
