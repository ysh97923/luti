import { defineComponent, inject, computed, ref, onBeforeUnmount, openBlock, createElementBlock, withKeys, createElementVNode, createCommentVNode, withModifiers } from "vue";
import { _ as _export_sfc } from "./html-6e5ab6be.js";
import "@tiptap/core";
import "@tiptap/pm/state";
import "@tiptap/pm/view";
const _hoisted_1 = {
  key: 0,
  class: "WXE-label"
};
const _hoisted_2 = ["disabled"];
const _hoisted_3 = ["disabled"];
const _hoisted_4 = ["disabled"];
const _sfc_main = /* @__PURE__ */ defineComponent({
  __name: "QuestionSequenceAction",
  setup(__props) {
    const editor = inject("editor");
    const injectedShowLabel = inject("showLabel", { value: true });
    const injectedCanInsert = inject(
      "canInsertQuestionSequence",
      () => true
    );
    const showLabel = computed(() => (injectedShowLabel == null ? void 0 : injectedShowLabel.value) !== false);
    const canInsert = ref({
      range: true,
      single: true,
      paragraphSingle: true
    });
    const menuOpen = ref(false);
    let closeTimer = null;
    const refreshCanInsert = () => {
      canInsert.value = {
        range: injectedCanInsert("range"),
        single: injectedCanInsert("single"),
        paragraphSingle: injectedCanInsert("paragraphSingle")
      };
    };
    const clearCloseTimer = () => {
      if (!closeTimer)
        return;
      clearTimeout(closeTimer);
      closeTimer = null;
    };
    const openMenu = () => {
      clearCloseTimer();
      refreshCanInsert();
      menuOpen.value = true;
    };
    const scheduleClose = () => {
      clearCloseTimer();
      closeTimer = setTimeout(() => {
        menuOpen.value = false;
        closeTimer = null;
      }, 120);
    };
    const closeMenu = () => {
      clearCloseTimer();
      menuOpen.value = false;
    };
    const insert = (variant) => {
      const instance = editor == null ? void 0 : editor.value;
      if (!instance || !injectedCanInsert(variant))
        return;
      instance.chain().focus().insertQuestionSequence(variant).run();
      refreshCanInsert();
      closeMenu();
    };
    onBeforeUnmount(clearCloseTimer);
    return (_ctx, _cache) => {
      return openBlock(), createElementBlock("div", {
        class: "WXE-toolbar-item WXE-question-sequence-action",
        role: "button",
        tabindex: "0",
        title: "插入题序",
        onMouseenter: openMenu,
        onMouseleave: scheduleClose,
        onFocusin: openMenu,
        onFocusout: scheduleClose,
        onKeydown: withKeys(closeMenu, ["esc"])
      }, [
        _cache[6] || (_cache[6] = createElementVNode("svg", {
          class: "WXE-question-sequence-icon",
          viewBox: "0 0 24 24",
          fill: "none",
          stroke: "currentColor",
          "stroke-width": "2",
          "stroke-linecap": "round",
          "stroke-linejoin": "round",
          "aria-hidden": "true"
        }, [
          createElementVNode("rect", {
            x: "4",
            y: "3",
            width: "16",
            height: "18",
            rx: "2"
          }),
          createElementVNode("path", { d: "M8 8h8M8 12h5M8 16h4" })
        ], -1)),
        showLabel.value ? (openBlock(), createElementBlock("span", _hoisted_1, "题序")) : createCommentVNode("", true),
        _cache[7] || (_cache[7] = createElementVNode("svg", {
          class: "WXE-question-sequence-chevron",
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
          class: "WXE-question-sequence-menu",
          onMouseenter: openMenu,
          onMouseleave: scheduleClose
        }, [
          createElementVNode("button", {
            type: "button",
            disabled: !canInsert.value.range,
            onMousedown: _cache[0] || (_cache[0] = withModifiers(() => {
            }, ["prevent"])),
            onClick: _cache[1] || (_cache[1] = withModifiers(($event) => insert("range"), ["stop"]))
          }, " 区间题序 ", 40, _hoisted_2),
          createElementVNode("button", {
            type: "button",
            disabled: !canInsert.value.single,
            onMousedown: _cache[2] || (_cache[2] = withModifiers(() => {
            }, ["prevent"])),
            onClick: _cache[3] || (_cache[3] = withModifiers(($event) => insert("single"), ["stop"]))
          }, " 单题题序 ", 40, _hoisted_3),
          createElementVNode("button", {
            type: "button",
            disabled: !canInsert.value.paragraphSingle,
            onMousedown: _cache[4] || (_cache[4] = withModifiers(() => {
            }, ["prevent"])),
            onClick: _cache[5] || (_cache[5] = withModifiers(($event) => insert("paragraphSingle"), ["stop"]))
          }, " 段落单题题序 ", 40, _hoisted_4)
        ], 32)) : createCommentVNode("", true)
      ], 32);
    };
  }
});
const QuestionSequenceAction_vue_vue_type_style_index_0_scoped_81193eb9_lang = "";
const QuestionSequenceAction = /* @__PURE__ */ _export_sfc(_sfc_main, [["__scopeId", "data-v-81193eb9"]]);
export {
  QuestionSequenceAction as default
};
