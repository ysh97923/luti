import { defineComponent, inject, computed, openBlock, createElementBlock, normalizeClass, withModifiers, unref, createElementVNode, toDisplayString, createCommentVNode } from "vue";
import { _ as _export_sfc } from "./html-6e5ab6be.js";
import "@tiptap/core";
import "@tiptap/pm/state";
import "@tiptap/pm/view";
const _hoisted_1 = ["title", "aria-label"];
const _hoisted_2 = {
  key: 0,
  class: "WXE-icon-svg",
  viewBox: "0 0 24 24",
  fill: "none",
  stroke: "currentColor",
  "stroke-width": "2",
  "stroke-linecap": "round",
  "stroke-linejoin": "round",
  "aria-hidden": "true"
};
const _hoisted_3 = {
  key: 1,
  class: "WXE-icon-svg",
  viewBox: "0 0 24 24",
  fill: "none",
  stroke: "currentColor",
  "stroke-width": "2",
  "stroke-linecap": "round",
  "stroke-linejoin": "round",
  "aria-hidden": "true"
};
const _hoisted_4 = {
  key: 2,
  class: "WXE-label"
};
const _sfc_main = /* @__PURE__ */ defineComponent({
  __name: "FullscreenAction",
  setup(__props) {
    const injectedShowLabel = inject("showLabel", { value: true });
    const fullscreenState = inject("fullscreenState", { value: false });
    const toggleFullscreen = inject("toggleFullscreen", () => void 0);
    const showLabel = computed(() => (injectedShowLabel == null ? void 0 : injectedShowLabel.value) !== false);
    const isFullscreen = computed(() => (fullscreenState == null ? void 0 : fullscreenState.value) === true);
    return (_ctx, _cache) => {
      return openBlock(), createElementBlock("button", {
        type: "button",
        class: normalizeClass(["WXE-toolbar-item WXE-fullscreen-action", { "is-active": isFullscreen.value }]),
        title: isFullscreen.value ? "退出全屏" : "全屏",
        "aria-label": isFullscreen.value ? "退出全屏" : "全屏",
        onMousedown: _cache[0] || (_cache[0] = withModifiers(() => {
        }, ["prevent"])),
        onClick: _cache[1] || (_cache[1] = //@ts-ignore
        (...args) => unref(toggleFullscreen) && unref(toggleFullscreen)(...args))
      }, [
        !isFullscreen.value ? (openBlock(), createElementBlock("svg", _hoisted_2, [..._cache[2] || (_cache[2] = [
          createElementVNode("path", { d: "M8 3H5a2 2 0 0 0-2 2v3" }, null, -1),
          createElementVNode("path", { d: "M16 3h3a2 2 0 0 1 2 2v3" }, null, -1),
          createElementVNode("path", { d: "M8 21H5a2 2 0 0 1-2-2v-3" }, null, -1),
          createElementVNode("path", { d: "M16 21h3a2 2 0 0 0 2-2v-3" }, null, -1)
        ])])) : (openBlock(), createElementBlock("svg", _hoisted_3, [..._cache[3] || (_cache[3] = [
          createElementVNode("path", { d: "M8 3v3a2 2 0 0 1-2 2H3" }, null, -1),
          createElementVNode("path", { d: "M16 3v3a2 2 0 0 0 2 2h3" }, null, -1),
          createElementVNode("path", { d: "M8 21v-3a2 2 0 0 0-2-2H3" }, null, -1),
          createElementVNode("path", { d: "M16 21v-3a2 2 0 0 1 2-2h3" }, null, -1)
        ])])),
        showLabel.value ? (openBlock(), createElementBlock("span", _hoisted_4, toDisplayString(isFullscreen.value ? "退出全屏" : "全屏"), 1)) : createCommentVNode("", true)
      ], 42, _hoisted_1);
    };
  }
});
const FullscreenAction_vue_vue_type_style_index_0_scoped_5f74eb82_lang = "";
const FullscreenAction = /* @__PURE__ */ _export_sfc(_sfc_main, [["__scopeId", "data-v-5f74eb82"]]);
export {
  FullscreenAction as default
};
