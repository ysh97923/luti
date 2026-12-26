import { defineComponent, inject, computed, openBlock, createElementBlock, createElementVNode, createCommentVNode } from "vue";
const _hoisted_1 = {
  key: 0,
  class: "WXE-label"
};
const _sfc_main = /* @__PURE__ */ defineComponent({
  __name: "AudioAction",
  setup(__props) {
    const editor = inject("editor");
    const injectedShowLabel = inject("showLabel", { value: true });
    const showLabel = computed(() => injectedShowLabel == null ? void 0 : injectedShowLabel.value);
    const insertAudioPlaceHolder = () => {
      if (!editor.value)
        return;
      const focusPos = editor.value.isFocused ? void 0 : "end";
      editor.value.chain().focus(focusPos).insertContent({
        type: "audio",
        attrs: {
          status: "idle",
          src: null,
          asset: null,
          alignment: "center",
          width: "auto"
        }
      }).run();
    };
    return (_ctx, _cache) => {
      return openBlock(), createElementBlock("div", {
        class: "WXE-toolbar-item",
        onMousedown: insertAudioPlaceHolder,
        title: "插入音频"
      }, [
        _cache[0] || (_cache[0] = createElementVNode("svg", {
          class: "WXE-icon-svg",
          viewBox: "0 0 24 24",
          fill: "none",
          stroke: "currentColor",
          "stroke-width": "2.5"
        }, [
          createElementVNode("path", { d: "M9 18V5l12-2v13" }),
          createElementVNode("circle", {
            cx: "6",
            cy: "18",
            r: "3"
          }),
          createElementVNode("circle", {
            cx: "18",
            cy: "16",
            r: "3"
          })
        ], -1)),
        showLabel.value ? (openBlock(), createElementBlock("span", _hoisted_1, "音频")) : createCommentVNode("", true)
      ], 32);
    };
  }
});
export {
  _sfc_main as default
};
