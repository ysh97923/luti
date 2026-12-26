import { defineComponent, inject, computed, ref, onMounted, onBeforeUnmount, openBlock, createElementBlock, Fragment, createElementVNode, normalizeClass, unref, createCommentVNode, createBlock, Teleport, withModifiers, createTextVNode, toDisplayString, renderList } from "vue";
import { g as generateBlankId } from "./weixue-editor-c9043257.js";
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
const _hoisted_2 = { class: "WXE-custom-modal" };
const _hoisted_3 = { class: "WXE-form-group" };
const _hoisted_4 = { class: "original-text-highlight" };
const _hoisted_5 = ["onMousedown", "onMouseenter"];
const _hoisted_6 = { class: "WXE-char-text" };
const _hoisted_7 = {
  key: 0,
  class: "WXE-blank-line"
};
const _hoisted_8 = {
  key: 1,
  class: "WXE-hint-line"
};
const _hoisted_9 = { class: "WXE-modal-actions" };
const _sfc_main = /* @__PURE__ */ defineComponent({
  __name: "BlankAction",
  setup(__props) {
    const injectedShowLabel = inject("showLabel", { value: true });
    const showLabel = computed(() => injectedShowLabel == null ? void 0 : injectedShowLabel.value);
    const editor = inject("editor");
    const isDragging = ref(false);
    const dragTargetState = ref(false);
    const startDrag = (index) => {
      isDragging.value = true;
      modal.value.charConfigs[index].isBlank = !modal.value.charConfigs[index].isBlank;
      dragTargetState.value = modal.value.charConfigs[index].isBlank;
      window.addEventListener("mouseup", stopDrag);
    };
    const onDragEnter = (index) => {
      if (isDragging.value) {
        modal.value.charConfigs[index].isBlank = dragTargetState.value;
      }
    };
    const stopDrag = () => {
      isDragging.value = false;
      window.removeEventListener("mouseup", stopDrag);
    };
    const modal = ref({
      visible: false,
      originalText: "",
      charConfigs: [],
      editingNodeId: null,
      from: 0,
      to: 0
    });
    const handleButtonClick = () => {
      if (!editor.value)
        return;
      const { state } = editor.value;
      const { empty, from, to } = state.selection;
      let existingNode = null;
      state.doc.nodesBetween(from, to, (node) => {
        if (node.type.name === "blank") {
          existingNode = node;
          return false;
        }
      });
      if (existingNode) {
        openModalForEdit(existingNode.attrs);
      } else {
        if (empty) {
          alert("请先选择需要插空的单词！");
          return;
        }
        openModalForCreate(from, to);
      }
    };
    const openModalForCreate = (from, to) => {
      const selectedText = editor.value.state.doc.textBetween(from, to, " ").trim();
      modal.value = {
        visible: true,
        editingNodeId: null,
        from,
        to,
        originalText: selectedText,
        charConfigs: selectedText.split("").map((char) => ({ char, isBlank: true }))
      };
    };
    const openModalForEdit = (attrs) => {
      modal.value = {
        visible: true,
        editingNodeId: attrs.id,
        from: 0,
        to: 0,
        originalText: attrs.original || "",
        charConfigs: (attrs.mark || []).map((m) => ({
          char: m.value,
          isBlank: m.is_input
        }))
      };
    };
    const confirmBlank = () => {
      const markArray = modal.value.charConfigs.map((item) => ({
        value: item.char,
        is_input: item.isBlank
      }));
      if (modal.value.editingNodeId) {
        editor.value.commands.updateBlank({
          id: modal.value.editingNodeId,
          mark: markArray,
          original: modal.value.originalText
        });
      } else {
        editor.value.chain().focus().setTextSelection({ from: modal.value.from, to: modal.value.to }).insertBlank({
          id: generateBlankId(editor.value),
          mark: markArray,
          original: modal.value.originalText
        }).run();
      }
      closeModal();
    };
    const restoreToText = () => {
      if (modal.value.editingNodeId) {
        editor.value.state.doc.descendants((node, pos) => {
          if (node.type.name === "blank" && node.attrs.id === modal.value.editingNodeId) {
            editor.value.chain().focus().insertContentAt({ from: pos, to: pos + node.nodeSize }, modal.value.originalText).run();
            return false;
          }
        });
      }
      closeModal();
    };
    const closeModal = () => {
      modal.value.visible = false;
      stopDrag();
    };
    const handleGlobalClick = (e) => openModalForEdit(e.detail);
    onMounted(() => {
      window.addEventListener("editor-blank-clicked", handleGlobalClick);
    });
    onBeforeUnmount(() => {
      window.removeEventListener("editor-blank-clicked", handleGlobalClick);
    });
    return (_ctx, _cache) => {
      var _a;
      return openBlock(), createElementBlock(Fragment, null, [
        createElementVNode("div", {
          class: normalizeClass(["WXE-toolbar-item", { "is-active": (_a = unref(editor)) == null ? void 0 : _a.isActive("blank") }]),
          onClick: handleButtonClick,
          title: "字符格填空 (选中单词后点击)"
        }, [
          _cache[0] || (_cache[0] = createElementVNode("svg", {
            class: "WXE-icon-svg",
            viewBox: "0 0 24 24",
            fill: "none",
            xmlns: "http://www.w3.org/2000/svg"
          }, [
            createElementVNode("path", {
              d: "M11 4H4C2.89543 4 2 4.89543 2 6V20C2 21.1046 2.89543 22 4 22H18C19.1046 22 20 21.1046 20 20V13",
              stroke: "currentColor",
              "stroke-width": "2",
              "stroke-linecap": "round"
            }),
            createElementVNode("path", {
              d: "M18.5 2.5C19.8807 1.11929 22.1193 1.11929 23.5 2.5C24.8807 3.88071 24.8807 6.11929 23.5 7.5L14.5 16.5L9 18L10.5 12.5L19.5 3.5",
              stroke: "currentColor",
              "stroke-width": "2",
              "stroke-linecap": "round",
              "stroke-linejoin": "round"
            })
          ], -1)),
          showLabel.value ? (openBlock(), createElementBlock("span", _hoisted_1, "字符格插空")) : createCommentVNode("", true)
        ], 2),
        (openBlock(), createBlock(Teleport, { to: "body" }, [
          modal.value.visible ? (openBlock(), createElementBlock("div", {
            key: 0,
            class: "WXE-custom-modal-overlay",
            onClick: withModifiers(closeModal, ["self"])
          }, [
            createElementVNode("div", _hoisted_2, [
              _cache[4] || (_cache[4] = createElementVNode("h3", null, "配置填空坑位", -1)),
              createElementVNode("div", _hoisted_3, [
                createElementVNode("label", null, [
                  _cache[1] || (_cache[1] = createTextVNode(" 原词: ", -1)),
                  createElementVNode("span", _hoisted_4, toDisplayString(modal.value.originalText), 1)
                ]),
                _cache[2] || (_cache[2] = createElementVNode("label", { style: { "margin-top": "15px" } }, "🖱️ 点击或拖选字母切换 挖空(红线) / 提示(黑字)：", -1)),
                createElementVNode("div", {
                  class: "WXE-interactive-blank-config",
                  onMouseleave: stopDrag
                }, [
                  (openBlock(true), createElementBlock(Fragment, null, renderList(modal.value.charConfigs, (item, index) => {
                    return openBlock(), createElementBlock("div", {
                      key: index,
                      class: normalizeClass(["WXE-config-char-box", { "WXE-is-blank": item.isBlank }]),
                      onMousedown: withModifiers(($event) => startDrag(index), ["prevent"]),
                      onMouseenter: ($event) => onDragEnter(index)
                    }, [
                      createElementVNode("span", _hoisted_6, toDisplayString(item.char), 1),
                      item.isBlank ? (openBlock(), createElementBlock("span", _hoisted_7)) : (openBlock(), createElementBlock("span", _hoisted_8))
                    ], 42, _hoisted_5);
                  }), 128))
                ], 32),
                _cache[3] || (_cache[3] = createElementVNode("p", { class: "helper-text" }, " 💡 提示：红色下划线代表将被挖空，黑色字母代表将作为提示保留。 ", -1))
              ]),
              createElementVNode("div", _hoisted_9, [
                createElementVNode("div", {
                  class: "WXE-btn-cancel",
                  onClick: closeModal
                }, "取消"),
                modal.value.editingNodeId ? (openBlock(), createElementBlock("div", {
                  key: 0,
                  class: "WXE-btn-confirm WXE-btn-danger",
                  onClick: restoreToText
                }, " 还原为文本 ")) : createCommentVNode("", true),
                createElementVNode("div", {
                  class: "WXE-btn-confirm",
                  onClick: confirmBlank
                }, toDisplayString(modal.value.editingNodeId ? "更新配置" : "确认挖空"), 1)
              ])
            ])
          ])) : createCommentVNode("", true)
        ]))
      ], 64);
    };
  }
});
const BlankAction_vue_vue_type_style_index_0_scoped_9738789d_lang = "";
const BlankAction = /* @__PURE__ */ _export_sfc(_sfc_main, [["__scopeId", "data-v-9738789d"]]);
export {
  BlankAction as default
};
