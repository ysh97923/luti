import { defineComponent, inject, computed, openBlock, createElementBlock, createElementVNode, createCommentVNode } from "vue";
const _hoisted_1 = {
  key: 0,
  class: "WXE-label"
};
const _sfc_main = /* @__PURE__ */ defineComponent({
  __name: "VideoAction",
  setup(__props) {
    const editor = inject("editor");
    const injectedShowLabel = inject("showLabel", { value: true });
    const showLabel = computed(() => injectedShowLabel == null ? void 0 : injectedShowLabel.value);
    const insertVideoPlaceHolder = () => {
      if (!editor.value)
        return;
      const focusPos = editor.value.isFocused ? void 0 : "end";
      editor.value.chain().focus(focusPos).insertContent({
        type: "video",
        attrs: {
          status: "idle",
          source: "upload",
          src: null,
          url: null,
          asset: null,
          alignment: "center",
          width: "auto",
          height: "auto",
          caption: ""
        }
      }).run();
    };
    return (_ctx, _cache) => {
      return openBlock(), createElementBlock("div", {
        class: "WXE-toolbar-item",
        onMousedown: insertVideoPlaceHolder,
        title: "插入视频"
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
            y: "5",
            width: "18",
            height: "14",
            rx: "2",
            ry: "2"
          }),
          createElementVNode("path", { d: "m10 9 5 3-5 3V9Z" })
        ], -1)),
        showLabel.value ? (openBlock(), createElementBlock("span", _hoisted_1, "视频")) : createCommentVNode("", true)
      ], 32);
    };
  }
});
export {
  _sfc_main as default
};
