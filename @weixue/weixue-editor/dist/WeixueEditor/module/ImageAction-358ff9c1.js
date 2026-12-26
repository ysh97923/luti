import { defineComponent, inject, computed, openBlock, createElementBlock, withModifiers, createElementVNode, createCommentVNode } from "vue";
const _hoisted_1 = {
  key: 0,
  class: "WXE-label"
};
const _sfc_main = /* @__PURE__ */ defineComponent({
  __name: "ImageAction",
  setup(__props) {
    const editor = inject("editor");
    const injectedShowLabel = inject("showLabel", { value: true });
    const showLabel = computed(() => injectedShowLabel == null ? void 0 : injectedShowLabel.value);
    const insertImagePlaceHolder = () => {
      var _a, _b;
      if (!editor.value)
        return;
      if ((_b = (_a = editor.value.commands).insertImagePlaceholder) == null ? void 0 : _b.call(_a))
        return;
      const focusPos = editor.value.isFocused ? void 0 : "end";
      editor.value.chain().focus(focusPos).insertContent({
        type: "image",
        attrs: {
          status: "idle",
          // 触发 NodeView 的"占位 UI"模式
          src: null,
          asset: null,
          display: "block",
          alignment: "center"
        }
      }).run();
    };
    return (_ctx, _cache) => {
      return openBlock(), createElementBlock("div", {
        class: "WXE-toolbar-item",
        onMousedown: withModifiers(insertImagePlaceHolder, ["prevent"]),
        title: "插入图片"
      }, [
        _cache[0] || (_cache[0] = createElementVNode("svg", {
          class: "WXE-icon-svg",
          viewBox: "0 0 24 24",
          fill: "none",
          stroke: "currentColor",
          "stroke-width": "2.5"
        }, [
          createElementVNode("rect", {
            x: "3",
            y: "3",
            width: "18",
            height: "18",
            rx: "2",
            ry: "2"
          }),
          createElementVNode("circle", {
            cx: "8.5",
            cy: "8.5",
            r: "1.5"
          }),
          createElementVNode("polyline", { points: "21 15 16 10 5 21" })
        ], -1)),
        showLabel.value ? (openBlock(), createElementBlock("span", _hoisted_1, "图片块")) : createCommentVNode("", true)
      ], 32);
    };
  }
});
export {
  _sfc_main as default
};
