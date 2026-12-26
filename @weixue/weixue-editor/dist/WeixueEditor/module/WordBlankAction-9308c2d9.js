import { defineComponent, inject, computed, ref, onMounted, onBeforeUnmount, openBlock, createElementBlock, Fragment, createElementVNode, normalizeClass, unref, createCommentVNode, createBlock, Teleport, toDisplayString, renderList, withDirectives, withKeys, vModelText, createTextVNode, normalizeStyle, nextTick } from "vue";
import { e as generateWordBlankId } from "./weixue-editor-c9043257.js";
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
const _hoisted_2 = {
  key: 0,
  class: "WXE-custom-modal-overlay"
};
const _hoisted_3 = { class: "WXE-custom-modal" };
const _hoisted_4 = { class: "WXE-form-group" };
const _hoisted_5 = { key: 0 };
const _hoisted_6 = { key: 1 };
const _hoisted_7 = { class: "words-list" };
const _hoisted_8 = { class: "word-index" };
const _hoisted_9 = ["onUpdate:modelValue"];
const _hoisted_10 = ["onClick"];
const _hoisted_11 = {
  key: 0,
  class: "preview-area"
};
const _hoisted_12 = { class: "preview-chips" };
const _hoisted_13 = {
  key: 0,
  class: "preview-chip"
};
const _hoisted_14 = { class: "WXE-modal-actions" };
const _sfc_main = /* @__PURE__ */ defineComponent({
  __name: "WordBlankAction",
  setup(__props) {
    const editor = inject("editor");
    const injectedShowLabel = inject("showLabel", { value: true });
    const showLabel = computed(() => injectedShowLabel == null ? void 0 : injectedShowLabel.value);
    const inputRefs = ref([]);
    const modal = ref({
      visible: false,
      editingNodeId: null,
      from: 0,
      to: 0,
      words: []
    });
    const getPreviewWidth = (word) => {
      const len = word.length || 4;
      return `${Math.max(40, len * 10)}px`;
    };
    const handleButtonClick = () => {
      if (!editor.value)
        return;
      const { state } = editor.value;
      const { empty, from, to } = state.selection;
      let existingNode = null;
      state.doc.nodesBetween(from, to, (node) => {
        if (node.type.name === "wordBlank") {
          existingNode = node;
          return false;
        }
      });
      if (existingNode) {
        openForEdit(existingNode.attrs);
        return;
      }
      if (!empty) {
        const selectedText = state.doc.textBetween(from, to, " ").trim();
        openForCreate(from, to, selectedText);
        return;
      }
      openForCreate(from, to, "");
    };
    const openForCreate = (from, to, prefill) => {
      const normalizedPrefill = prefill.replace(/\u00A0/g, " ");
      let words = normalizedPrefill.split(/\s{2,}/).filter((w) => w.trim() !== "");
      if (words.length === 0)
        words = [""];
      modal.value = { visible: true, editingNodeId: null, from, to, words };
      nextTick(() => {
        var _a;
        return (_a = inputRefs.value[0]) == null ? void 0 : _a.focus();
      });
    };
    const openForEdit = (attrs) => {
      modal.value = {
        visible: true,
        editingNodeId: attrs.id,
        from: 0,
        to: 0,
        words: [attrs.original || ""]
      };
      nextTick(() => {
        var _a;
        return (_a = inputRefs.value[0]) == null ? void 0 : _a.focus();
      });
    };
    const removeWord = (index) => {
      modal.value.words.splice(index, 1);
    };
    const confirmWordBlank = () => {
      const validWords = modal.value.words.filter((w) => w.trim() !== "");
      if (!validWords.length) {
        if (inputRefs.value[0])
          inputRefs.value[0].focus();
        return;
      }
      if (modal.value.editingNodeId) {
        if (validWords.length === 1) {
          editor.value.commands.updateWordBlank({
            id: modal.value.editingNodeId,
            original: validWords[0]
          });
        } else {
          const targetId = modal.value.editingNodeId;
          editor.value.state.doc.descendants((node, pos) => {
            if (node.type.name === "wordBlank" && node.attrs.id === targetId) {
              const contentToInsert = [];
              const startIdStr = generateWordBlankId(editor.value);
              const baseNum = parseInt(startIdStr.split("-")[1], 10);
              validWords.forEach((word, index) => {
                const nextId = `wb-${String(
                  Math.min(baseNum + index, 999)
                ).padStart(3, "0")}`;
                contentToInsert.push({
                  type: "wordBlank",
                  attrs: { id: nextId, original: word }
                });
                if (index < validWords.length - 1) {
                  contentToInsert.push({ type: "text", text: "  " });
                }
              });
              editor.value.chain().focus().insertContentAt(
                { from: pos, to: pos + node.nodeSize },
                contentToInsert
              ).run();
              return false;
            }
          });
        }
      } else {
        const { from, to } = modal.value;
        const hasSelection = from !== to;
        const contentToInsert = [];
        const startIdStr = generateWordBlankId(editor.value);
        const baseNum = parseInt(startIdStr.split("-")[1], 10);
        validWords.forEach((word, index) => {
          const nextId = `wb-${String(Math.min(baseNum + index, 999)).padStart(
            3,
            "0"
          )}`;
          contentToInsert.push({
            type: "wordBlank",
            attrs: { id: nextId, original: word }
          });
          if (index < validWords.length - 1) {
            contentToInsert.push({ type: "text", text: "  " });
          }
        });
        if (hasSelection) {
          editor.value.chain().focus().insertContentAt({ from, to }, contentToInsert).run();
        } else {
          editor.value.chain().focus().insertContent(contentToInsert).run();
        }
      }
      closeModal();
    };
    const restoreToText = () => {
      if (!modal.value.editingNodeId)
        return;
      const targetId = modal.value.editingNodeId;
      const originalWord = modal.value.words[0] || "";
      editor.value.state.doc.descendants((node, pos) => {
        if (node.type.name === "wordBlank" && node.attrs.id === targetId) {
          editor.value.chain().focus().insertContentAt({ from: pos, to: pos + node.nodeSize }, originalWord).run();
          return false;
        }
      });
      closeModal();
    };
    const closeModal = () => {
      modal.value.visible = false;
    };
    const handleSingleClick = (e) => {
      const { attrs, editor: sourceEditor } = e.detail || {};
      if (sourceEditor !== editor.value || !attrs)
        return;
      openForEdit(attrs);
    };
    onMounted(
      () => window.addEventListener("editor-word-blank-clicked", handleSingleClick)
    );
    onBeforeUnmount(
      () => window.removeEventListener("editor-word-blank-clicked", handleSingleClick)
    );
    return (_ctx, _cache) => {
      var _a;
      return openBlock(), createElementBlock(Fragment, null, [
        createElementVNode("div", {
          class: normalizeClass(["WXE-toolbar-item", { "is-active": (_a = unref(editor)) == null ? void 0 : _a.isActive("wordBlank") }]),
          onClick: handleButtonClick,
          title: "词汇整词挖空 (选中单词或光标处插入)"
        }, [
          _cache[0] || (_cache[0] = createElementVNode("svg", {
            class: "WXE-icon-svg",
            viewBox: "0 0 24 24",
            fill: "none",
            xmlns: "http://www.w3.org/2000/svg"
          }, [
            createElementVNode("rect", {
              x: "3",
              y: "6",
              width: "18",
              height: "9",
              rx: "2",
              stroke: "currentColor",
              "stroke-width": "2"
            }),
            createElementVNode("line", {
              x1: "3",
              y1: "19",
              x2: "21",
              y2: "19",
              stroke: "currentColor",
              "stroke-width": "2.5",
              "stroke-linecap": "round"
            })
          ], -1)),
          showLabel.value ? (openBlock(), createElementBlock("span", _hoisted_1, "词汇插空")) : createCommentVNode("", true)
        ], 2),
        (openBlock(), createBlock(Teleport, { to: "body" }, [
          modal.value.visible ? (openBlock(), createElementBlock("div", _hoisted_2, [
            createElementVNode("div", _hoisted_3, [
              createElementVNode("h3", null, toDisplayString(modal.value.editingNodeId ? "编辑词汇挖空" : "插入词汇挖空"), 1),
              createElementVNode("div", _hoisted_4, [
                modal.value.words.length === 1 ? (openBlock(), createElementBlock("label", _hoisted_5, "答案词：")) : (openBlock(), createElementBlock("label", _hoisted_6, "答案词（共 " + toDisplayString(modal.value.words.length) + " 空）：", 1)),
                createElementVNode("div", _hoisted_7, [
                  (openBlock(true), createElementBlock(Fragment, null, renderList(modal.value.words, (word, index) => {
                    return openBlock(), createElementBlock("div", {
                      key: index,
                      class: "word-item"
                    }, [
                      createElementVNode("span", _hoisted_8, toDisplayString(Number(index) + 1) + ".", 1),
                      withDirectives(createElementVNode("input", {
                        ref_for: true,
                        ref: (el) => {
                          if (el)
                            inputRefs.value[index] = el;
                        },
                        "onUpdate:modelValue": ($event) => modal.value.words[index] = $event,
                        class: "word-input",
                        placeholder: "输入要挖空的单词",
                        onKeydown: withKeys(confirmWordBlank, ["enter"])
                      }, null, 40, _hoisted_9), [
                        [vModelText, modal.value.words[index]]
                      ]),
                      modal.value.words.length > 1 ? (openBlock(), createElementBlock("div", {
                        key: 0,
                        onClick: ($event) => removeWord(index),
                        class: "btn-remove",
                        title: "删除此空"
                      }, [..._cache[1] || (_cache[1] = [
                        createElementVNode("svg", {
                          viewBox: "0 0 24 24",
                          width: "16",
                          height: "16",
                          stroke: "currentColor",
                          "stroke-width": "2",
                          fill: "none"
                        }, [
                          createElementVNode("line", {
                            x1: "18",
                            y1: "6",
                            x2: "6",
                            y2: "18"
                          }),
                          createElementVNode("line", {
                            x1: "6",
                            y1: "6",
                            x2: "18",
                            y2: "18"
                          })
                        ], -1)
                      ])], 8, _hoisted_10)) : createCommentVNode("", true)
                    ]);
                  }), 128))
                ]),
                _cache[2] || (_cache[2] = createElementVNode("p", { class: "helper-text" }, " 💡 学生将看到与该词等宽的空白输入框 [      ]，需填写完整单词。 ", -1))
              ]),
              modal.value.words.some((w) => w) ? (openBlock(), createElementBlock("div", _hoisted_11, [
                _cache[5] || (_cache[5] = createElementVNode("span", { class: "preview-label" }, "预览效果：", -1)),
                createElementVNode("div", _hoisted_12, [
                  (openBlock(true), createElementBlock(Fragment, null, renderList(modal.value.words, (word, index) => {
                    return openBlock(), createElementBlock(Fragment, { key: index }, [
                      word ? (openBlock(), createElementBlock("span", _hoisted_13, [
                        _cache[3] || (_cache[3] = createTextVNode(" [", -1)),
                        createElementVNode("span", {
                          class: "preview-underline",
                          style: normalizeStyle({ minWidth: getPreviewWidth(word) })
                        }, toDisplayString(word), 5),
                        _cache[4] || (_cache[4] = createTextVNode("] ", -1))
                      ])) : createCommentVNode("", true)
                    ], 64);
                  }), 128))
                ])
              ])) : createCommentVNode("", true),
              createElementVNode("div", _hoisted_14, [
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
                  onClick: confirmWordBlank
                }, toDisplayString(modal.value.editingNodeId ? "更新" : "确认挖空"), 1)
              ])
            ])
          ])) : createCommentVNode("", true)
        ]))
      ], 64);
    };
  }
});
const WordBlankAction_vue_vue_type_style_index_0_scoped_c5ec83de_lang = "";
const WordBlankAction = /* @__PURE__ */ _export_sfc(_sfc_main, [["__scopeId", "data-v-c5ec83de"]]);
export {
  WordBlankAction as default
};
