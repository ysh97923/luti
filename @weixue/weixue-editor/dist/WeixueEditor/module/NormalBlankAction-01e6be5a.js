import { defineComponent, inject, computed, ref, onBeforeUnmount, openBlock, createElementBlock, withModifiers, createStaticVNode, createCommentVNode, createElementVNode } from "vue";
import { h as generateNormalBlankId } from "./weixue-editor-c9043257.js";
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
const _hoisted_2 = ["disabled"];
const _sfc_main = /* @__PURE__ */ defineComponent({
  __name: "NormalBlankAction",
  setup(__props) {
    const editor = inject("editor");
    const injectedShowLabel = inject("showLabel", { value: true });
    const showLabel = computed(() => (injectedShowLabel == null ? void 0 : injectedShowLabel.value) !== false);
    const menuOpen = ref(false);
    const hasTextSelection = computed(() => {
      const instance = editor == null ? void 0 : editor.value;
      if (!instance)
        return false;
      const { from, to, empty } = instance.state.selection;
      if (empty)
        return false;
      return !!instance.state.doc.textBetween(from, to, " ").replace(/\u00A0/g, " ").trim();
    });
    const closeMenu = () => {
      menuOpen.value = false;
    };
    const toggleMenu = () => {
      menuOpen.value = !menuOpen.value;
      if (menuOpen.value) {
        window.addEventListener("click", closeMenu, { once: true });
      }
    };
    const insertNormalBlank = () => {
      const instance = editor == null ? void 0 : editor.value;
      if (!instance)
        return;
      const id = generateNormalBlankId(instance);
      instance.chain().focus().insertNormalBlank(id).run();
      closeMenu();
    };
    const markExampleBlank = () => {
      const instance = editor == null ? void 0 : editor.value;
      if (!instance || !hasTextSelection.value)
        return;
      const id = generateNormalBlankId(instance);
      instance.chain().focus().markExampleBlank(id).run();
      closeMenu();
    };
    onBeforeUnmount(() => {
      window.removeEventListener("click", closeMenu);
    });
    return (_ctx, _cache) => {
      return openBlock(), createElementBlock("div", {
        class: "WXE-toolbar-item normal-blank-action",
        role: "button",
        title: "填空",
        onMousedown: _cache[2] || (_cache[2] = withModifiers(() => {
        }, ["prevent"])),
        onClick: withModifiers(toggleMenu, ["stop"])
      }, [
        _cache[3] || (_cache[3] = createStaticVNode('<svg class="WXE-icon-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" data-v-9f1a6cbc><path d="M4 5h16" data-v-9f1a6cbc></path><path d="M4 19h16" data-v-9f1a6cbc></path><path d="M7 12h10" data-v-9f1a6cbc></path><path d="m14 9 3 3-3 3" data-v-9f1a6cbc></path></svg>', 1)),
        showLabel.value ? (openBlock(), createElementBlock("span", _hoisted_1, "插入填空")) : createCommentVNode("", true),
        _cache[4] || (_cache[4] = createElementVNode("svg", {
          class: "normal-blank-chevron",
          viewBox: "0 0 24 24",
          fill: "none",
          stroke: "currentColor",
          "stroke-width": "2",
          "stroke-linecap": "round",
          "stroke-linejoin": "round",
          "aria-hidden": "true"
        }, [
          createElementVNode("path", { d: "m6 9 6 6 6-6" })
        ], -1)),
        menuOpen.value ? (openBlock(), createElementBlock("div", {
          key: 1,
          class: "normal-blank-menu",
          onMousedown: _cache[0] || (_cache[0] = withModifiers(() => {
          }, ["prevent"])),
          onClick: _cache[1] || (_cache[1] = withModifiers(() => {
          }, ["stop"]))
        }, [
          createElementVNode("button", {
            type: "button",
            class: "normal-blank-option",
            disabled: !hasTextSelection.value,
            onClick: markExampleBlank
          }, " 标记示例空 ", 8, _hoisted_2),
          createElementVNode("button", {
            type: "button",
            class: "normal-blank-option",
            onClick: insertNormalBlank
          }, " 插入填空 ")
        ], 32)) : createCommentVNode("", true)
      ], 32);
    };
  }
});
const NormalBlankAction_vue_vue_type_style_index_0_scoped_9f1a6cbc_lang = "";
const NormalBlankAction = /* @__PURE__ */ _export_sfc(_sfc_main, [["__scopeId", "data-v-9f1a6cbc"]]);
export {
  NormalBlankAction as default
};
