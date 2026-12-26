import { defineComponent, inject, computed, openBlock, createElementBlock, withModifiers, createElementVNode, createCommentVNode } from "vue";
import { f as generateDropdownBlankId } from "./weixue-editor-c9043257.js";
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
  __name: "DropdownBlankAction",
  setup(__props) {
    const editor = inject("editor");
    const injectedShowLabel = inject("showLabel", { value: true });
    const showLabel = computed(() => (injectedShowLabel == null ? void 0 : injectedShowLabel.value) !== false);
    const insertDropdownBlank = () => {
      const instance = editor == null ? void 0 : editor.value;
      if (!instance)
        return;
      const id = generateDropdownBlankId(instance);
      instance.chain().focus().insertDropdownBlank(id).run();
    };
    return (_ctx, _cache) => {
      return openBlock(), createElementBlock("div", {
        class: "WXE-toolbar-item dropdown-blank-action",
        role: "button",
        title: "插入下拉框",
        onMousedown: _cache[0] || (_cache[0] = withModifiers(() => {
        }, ["prevent"])),
        onClick: insertDropdownBlank
      }, [
        _cache[1] || (_cache[1] = createElementVNode("svg", {
          class: "WXE-icon-svg",
          viewBox: "0 0 24 24",
          fill: "none",
          stroke: "currentColor",
          "stroke-width": "2",
          "stroke-linecap": "round",
          "stroke-linejoin": "round",
          "aria-hidden": "true"
        }, [
          createElementVNode("rect", {
            x: "3",
            y: "5",
            width: "18",
            height: "14",
            rx: "2"
          }),
          createElementVNode("path", { d: "M7 10h6" }),
          createElementVNode("path", { d: "m15 10 2 2 2-2" })
        ], -1)),
        showLabel.value ? (openBlock(), createElementBlock("span", _hoisted_1, "插入下拉框")) : createCommentVNode("", true)
      ], 32);
    };
  }
});
const DropdownBlankAction_vue_vue_type_style_index_0_scoped_21aa943b_lang = "";
const DropdownBlankAction = /* @__PURE__ */ _export_sfc(_sfc_main, [["__scopeId", "data-v-21aa943b"]]);
export {
  DropdownBlankAction as default
};
