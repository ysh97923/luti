import { defineComponent, ref, onBeforeUnmount, watch, openBlock, createElementBlock, createElementVNode, normalizeClass, withModifiers, toDisplayString, createCommentVNode, inject, unref, createBlock } from "vue";
import { i as isSelectionInFreeLayout, j as insertEmptyContainer, w as wrapSelectedParagraphs } from "./weixue-editor-c9043257.js";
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
const _hoisted_1 = { class: "free-layout-toolbar" };
const _hoisted_2 = ["disabled", "title", "aria-pressed"];
const _hoisted_3 = {
  key: 0,
  role: "status"
};
const _sfc_main$1 = /* @__PURE__ */ defineComponent({
  __name: "FreeLayoutToolbar",
  props: {
    toolbar: {}
  },
  setup(__props) {
    const props = __props;
    let selection = null;
    const message = ref("");
    const active = ref(false);
    onBeforeUnmount(() => {
      if (selection)
        props.toolbar.releaseSelection(selection);
    });
    watch(() => props.toolbar.editor, (editor, _previous, onCleanup) => {
      const sync = () => {
        active.value = !!editor && !editor.isDestroyed && isSelectionInFreeLayout(editor);
      };
      sync();
      editor == null ? void 0 : editor.on("selectionUpdate", sync);
      editor == null ? void 0 : editor.on("transaction", sync);
      onCleanup(() => {
        editor == null ? void 0 : editor.off("selectionUpdate", sync);
        editor == null ? void 0 : editor.off("transaction", sync);
      });
    }, { immediate: true });
    const capture = () => {
      if (selection)
        props.toolbar.releaseSelection(selection);
      selection = props.toolbar.captureSelection();
    };
    const run = () => {
      const handle = selection ?? props.toolbar.captureSelection();
      selection = null;
      if (!handle) {
        message.value = "请先把光标放在正文中。";
        return;
      }
      if (!props.toolbar.restoreSelection(handle) || !props.toolbar.editor) {
        props.toolbar.releaseSelection(handle);
        message.value = "原选区已失效，请重新选择正文。";
        return;
      }
      if (isSelectionInFreeLayout(props.toolbar.editor)) {
        props.toolbar.releaseSelection(handle);
        active.value = true;
        message.value = "当前已在自由布局区域中。";
        return;
      }
      const empty = props.toolbar.editor.state.selection.empty;
      const action = empty ? insertEmptyContainer : wrapSelectedParagraphs;
      message.value = action(props.toolbar, handle) ? "" : empty ? "" : "当前选区不能转换为自由布局，请选择连续的普通段落或标题。";
    };
    return (_ctx, _cache) => {
      return openBlock(), createElementBlock("span", _hoisted_1, [
        createElementVNode("button", {
          type: "button",
          class: normalizeClass({ active: active.value }),
          disabled: !__props.toolbar.ready,
          title: active.value ? "当前处于自由布局区域" : "自由布局",
          "aria-label": "自由布局",
          "aria-pressed": active.value,
          onMousedown: withModifiers(capture, ["prevent"]),
          onClick: run
        }, [..._cache[0] || (_cache[0] = [
          createElementVNode("svg", {
            "aria-hidden": "true",
            width: "18",
            height: "18",
            viewBox: "0 0 24 24",
            fill: "none",
            stroke: "currentColor",
            "stroke-width": "1.8",
            "stroke-linecap": "round",
            "stroke-linejoin": "round"
          }, [
            createElementVNode("rect", {
              x: "3",
              y: "3",
              width: "18",
              height: "18",
              rx: "2",
              "stroke-dasharray": "3 3"
            }),
            createElementVNode("rect", {
              x: "9",
              y: "8",
              width: "7",
              height: "7",
              rx: "1",
              fill: "currentColor",
              stroke: "none"
            })
          ], -1)
        ])], 42, _hoisted_2),
        message.value ? (openBlock(), createElementBlock("span", _hoisted_3, toDisplayString(message.value), 1)) : createCommentVNode("", true)
      ]);
    };
  }
});
const FreeLayoutToolbar_vue_vue_type_style_index_0_scoped_00cd38e9_lang = "";
const FreeLayoutToolbar = /* @__PURE__ */ _export_sfc(_sfc_main$1, [["__scopeId", "data-v-00cd38e9"]]);
const _sfc_main = /* @__PURE__ */ defineComponent({
  __name: "FreeLayoutAction",
  setup(__props) {
    const toolbar = inject("toolbarContext");
    return (_ctx, _cache) => {
      return unref(toolbar) ? (openBlock(), createBlock(FreeLayoutToolbar, {
        key: 0,
        toolbar: unref(toolbar)
      }, null, 8, ["toolbar"])) : createCommentVNode("", true);
    };
  }
});
export {
  _sfc_main as default
};
