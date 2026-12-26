import { defineComponent, inject, openBlock, createElementBlock, createElementVNode } from "vue";
import { s as getDefaultColumnsLayout, _ as _export_sfc } from "./html-6e5ab6be.js";
import "@tiptap/core";
import "@tiptap/pm/state";
import "@tiptap/pm/view";
const _sfc_main = /* @__PURE__ */ defineComponent({
  __name: "ColumnsAction",
  setup(__props) {
    const editor = inject("editor");
    const insertColumns = () => {
      if (!editor.value)
        return;
      editor.value.chain().focus().insertContent({
        type: "columns",
        attrs: { layout: getDefaultColumnsLayout(2) },
        content: [
          {
            type: "column",
            content: [{ type: "paragraph" }]
          },
          {
            type: "column",
            content: [{ type: "paragraph" }]
          }
        ]
      }).run();
    };
    return (_ctx, _cache) => {
      return openBlock(), createElementBlock("div", {
        class: "WXE-toolbar-item",
        onClick: insertColumns,
        title: "插入分栏"
      }, [..._cache[0] || (_cache[0] = [
        createElementVNode("svg", {
          class: "WXE-icon-svg",
          viewBox: "0 0 24 24",
          width: "16",
          height: "16",
          stroke: "currentColor",
          "stroke-width": "2",
          fill: "none"
        }, [
          createElementVNode("rect", {
            x: "3",
            y: "3",
            width: "18",
            height: "18",
            rx: "2",
            ry: "2"
          }),
          createElementVNode("line", {
            x1: "12",
            y1: "3",
            x2: "12",
            y2: "21"
          })
        ], -1)
      ])]);
    };
  }
});
const ColumnsAction_vue_vue_type_style_index_0_scoped_ee587667_lang = "";
const ColumnsAction = /* @__PURE__ */ _export_sfc(_sfc_main, [["__scopeId", "data-v-ee587667"]]);
export {
  ColumnsAction as default
};
