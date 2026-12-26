import { defineComponent, inject, ref, computed, watch, onBeforeUnmount, openBlock, createElementBlock, Fragment, createElementVNode, normalizeClass, withModifiers, createCommentVNode, createBlock, Teleport, createTextVNode, withDirectives, vModelText, toDisplayString, normalizeStyle, unref, nextTick } from "vue";
import { c as getParagraphNumberTarget } from "./weixue-editor-c9043257.js";
import { f as normalizeParagraphNumberAppearance, j as paragraphNumberTextStyle, e as paragraphNumberStyle, i as paragraphNumberLabelStyle, b as normalizeParagraphNumber, _ as _export_sfc } from "./html-6e5ab6be.js";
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
const _hoisted_1 = ["disabled", "title"];
const _hoisted_2 = {
  key: 0,
  class: "WXE-label"
};
const _hoisted_3 = { class: "WXE-paragraph-number-fields" };
const _hoisted_4 = { class: "WXE-paragraph-number-color" };
const _hoisted_5 = ["value"];
const _hoisted_6 = {
  class: "WXE-paragraph-number-format",
  role: "group",
  "aria-label": "编号字形"
};
const _hoisted_7 = ["aria-pressed"];
const _hoisted_8 = ["aria-pressed"];
const _hoisted_9 = ["aria-pressed"];
const _hoisted_10 = {
  key: 0,
  class: "WXE-paragraph-number-error",
  role: "alert"
};
const _hoisted_11 = { class: "WXE-paragraph-number-actions" };
const _hoisted_12 = ["disabled"];
const _sfc_main = /* @__PURE__ */ defineComponent({
  __name: "ParagraphNumberAction",
  setup(__props) {
    const editor = inject("editor", ref(null));
    const toolbarContext = inject("toolbarContext", ref(null));
    const injectedShowLabel = inject("showLabel", ref(true));
    const showLabel = computed(() => injectedShowLabel.value !== false);
    const canEdit = ref(false);
    const hasNumber = ref(false);
    const visible = ref(false);
    const dialog = ref(null);
    const value = ref("");
    const fontSize = ref("");
    const color = ref("");
    const bold = ref(false);
    const italic = ref(false);
    const underline = ref(false);
    const appearance = computed(() => normalizeParagraphNumberAppearance({
      fontSize: fontSize.value === "" ? void 0 : Number(fontSize.value),
      color: color.value,
      bold: bold.value,
      italic: italic.value,
      underline: underline.value
    }));
    const previewTextStyle = computed(() => paragraphNumberTextStyle(appearance.value));
    const previewLayout = computed(() => paragraphNumberStyle(value.value || "1", appearance.value));
    function resetAppearance() {
      fontSize.value = "";
      color.value = "";
      bold.value = italic.value = underline.value = false;
    }
    const editingNumber = ref(false);
    const error = ref("");
    let savedContext = null;
    let savedSelection = null;
    let targetKey = null;
    watch(editor, (instance, _previous, onCleanup) => {
      const refresh = () => {
        const target = instance && !instance.isDestroyed ? getParagraphNumberTarget(instance.state) : null;
        canEdit.value = !!target && !!(instance == null ? void 0 : instance.isEditable);
        hasNumber.value = normalizeParagraphNumber(target == null ? void 0 : target.node.attrs.paragraphNumber) !== null;
      };
      refresh();
      instance == null ? void 0 : instance.on("transaction", refresh);
      onCleanup(() => instance == null ? void 0 : instance.off("transaction", refresh));
    }, { immediate: true });
    function releaseSelection() {
      if (savedSelection)
        savedContext == null ? void 0 : savedContext.releaseSelection(savedSelection);
      savedSelection = null;
      savedContext = null;
      targetKey = null;
    }
    function closeDialog() {
      var _a;
      (_a = dialog.value) == null ? void 0 : _a.close();
      if (savedSelection)
        savedContext == null ? void 0 : savedContext.restoreSelection(savedSelection);
      releaseSelection();
      visible.value = false;
    }
    async function openDialog() {
      var _a;
      const instance = editor.value;
      const target = instance && getParagraphNumberTarget(instance.state);
      if (!(instance == null ? void 0 : instance.isEditable) || !target || !toolbarContext.value)
        return;
      savedContext = toolbarContext.value;
      savedSelection = savedContext.captureSelection();
      if (!savedSelection) {
        releaseSelection();
        return;
      }
      targetKey = target.node.attrs._key;
      value.value = normalizeParagraphNumber(target.node.attrs.paragraphNumber) ?? "";
      const style = normalizeParagraphNumberAppearance(target.node.attrs.paragraphNumberStyle);
      fontSize.value = (style == null ? void 0 : style.fontSize) ?? "";
      color.value = (style == null ? void 0 : style.color) ?? "";
      bold.value = (style == null ? void 0 : style.bold) ?? false;
      italic.value = (style == null ? void 0 : style.italic) ?? false;
      underline.value = (style == null ? void 0 : style.underline) ?? false;
      editingNumber.value = value.value !== "";
      error.value = "";
      visible.value = true;
      await nextTick();
      (_a = dialog.value) == null ? void 0 : _a.showModal();
    }
    function applyNumber(remove) {
      const instance = editor.value;
      if (!(instance == null ? void 0 : instance.isEditable) || !savedSelection || !(savedContext == null ? void 0 : savedContext.restoreSelection(savedSelection))) {
        error.value = "原段落已不可用，请关闭后重新选择段落。";
        return;
      }
      const target = getParagraphNumberTarget(instance.state);
      if (!target || target.node.attrs._key !== targetKey) {
        error.value = "原段落已发生变化，请关闭后重新选择段落。";
        return;
      }
      const applied = remove ? instance.commands.unsetParagraphNumber() : instance.commands.setParagraphNumber(value.value, appearance.value);
      if (applied) {
        closeDialog();
        instance.commands.focus();
      }
    }
    onBeforeUnmount(() => {
      var _a;
      (_a = dialog.value) == null ? void 0 : _a.close();
      releaseSelection();
    });
    return (_ctx, _cache) => {
      return openBlock(), createElementBlock(Fragment, null, [
        createElementVNode("button", {
          type: "button",
          class: normalizeClass(["WXE-toolbar-item", { "is-active": hasNumber.value }]),
          disabled: !canEdit.value,
          title: canEdit.value ? "设置段落序号" : "请将光标放在单个普通正文段落中",
          "aria-label": "段落序号",
          onMousedown: _cache[0] || (_cache[0] = withModifiers(() => {
          }, ["prevent"])),
          onClick: openDialog
        }, [
          _cache[10] || (_cache[10] = createElementVNode("svg", {
            class: "WXE-icon-svg",
            viewBox: "0 0 24 24",
            fill: "none",
            stroke: "currentColor",
            "aria-hidden": "true"
          }, [
            createElementVNode("path", { d: "M3 5h2v5M3 10h4M11 6h10M11 10h10M11 15h10M11 19h10M3 15h4l-4 4h4" })
          ], -1)),
          showLabel.value ? (openBlock(), createElementBlock("span", _hoisted_2, "段落序号")) : createCommentVNode("", true)
        ], 42, _hoisted_1),
        (openBlock(), createBlock(Teleport, { to: "body" }, [
          visible.value ? (openBlock(), createElementBlock("dialog", {
            key: 0,
            ref_key: "dialog",
            ref: dialog,
            class: "WXE-paragraph-number-dialog",
            "aria-label": "设置段落序号",
            onCancel: withModifiers(closeDialog, ["prevent"])
          }, [
            createElementVNode("form", {
              onSubmit: _cache[9] || (_cache[9] = withModifiers(($event) => applyNumber(false), ["prevent"]))
            }, [
              _cache[18] || (_cache[18] = createElementVNode("h3", null, "段落序号", -1)),
              createElementVNode("label", null, [
                _cache[11] || (_cache[11] = createTextVNode(" 编号 ", -1)),
                withDirectives(createElementVNode("input", {
                  "onUpdate:modelValue": _cache[1] || (_cache[1] = ($event) => value.value = $event),
                  autofocus: "",
                  type: "text",
                  autocomplete: "off",
                  placeholder: "例如：1、05、[3]、A"
                }, null, 512), [
                  [vModelText, value.value]
                ])
              ]),
              _cache[19] || (_cache[19] = createElementVNode("p", null, "按输入内容原样显示在段落左侧，不自动重排。", -1)),
              createElementVNode("div", _hoisted_3, [
                createElementVNode("label", null, [
                  _cache[12] || (_cache[12] = createTextVNode(" 字号（px） ", -1)),
                  withDirectives(createElementVNode("input", {
                    "onUpdate:modelValue": _cache[2] || (_cache[2] = ($event) => fontSize.value = $event),
                    type: "number",
                    min: "8",
                    max: "72",
                    step: "any",
                    placeholder: "跟随正文",
                    "aria-label": "编号字号"
                  }, null, 512), [
                    [vModelText, fontSize.value]
                  ])
                ]),
                createElementVNode("label", null, [
                  _cache[13] || (_cache[13] = createTextVNode(" 文字颜色 ", -1)),
                  createElementVNode("div", _hoisted_4, [
                    createElementVNode("input", {
                      value: color.value || "#334155",
                      type: "color",
                      "aria-label": "编号颜色",
                      onInput: _cache[3] || (_cache[3] = ($event) => color.value = $event.target.value)
                    }, null, 40, _hoisted_5),
                    createElementVNode("button", {
                      type: "button",
                      onClick: _cache[4] || (_cache[4] = ($event) => color.value = "")
                    }, toDisplayString(color.value ? "跟随正文" : "默认"), 1)
                  ])
                ])
              ]),
              createElementVNode("div", _hoisted_6, [
                createElementVNode("button", {
                  type: "button",
                  "aria-pressed": bold.value,
                  "aria-label": "编号加粗",
                  onClick: _cache[5] || (_cache[5] = ($event) => bold.value = !bold.value)
                }, [..._cache[14] || (_cache[14] = [
                  createElementVNode("b", null, "B", -1),
                  createTextVNode(" 加粗", -1)
                ])], 8, _hoisted_7),
                createElementVNode("button", {
                  type: "button",
                  "aria-pressed": italic.value,
                  "aria-label": "编号斜体",
                  onClick: _cache[6] || (_cache[6] = ($event) => italic.value = !italic.value)
                }, [..._cache[15] || (_cache[15] = [
                  createElementVNode("i", null, "I", -1),
                  createTextVNode(" 斜体", -1)
                ])], 8, _hoisted_8),
                createElementVNode("button", {
                  type: "button",
                  "aria-pressed": underline.value,
                  "aria-label": "编号下划线",
                  onClick: _cache[7] || (_cache[7] = ($event) => underline.value = !underline.value)
                }, [..._cache[16] || (_cache[16] = [
                  createElementVNode("u", null, "U", -1),
                  createTextVNode(" 下划线", -1)
                ])], 8, _hoisted_9),
                createElementVNode("button", {
                  type: "button",
                  class: "WXE-paragraph-number-reset",
                  onClick: resetAppearance
                }, "恢复默认")
              ]),
              createElementVNode("div", {
                class: "WXE-paragraph-number-preview",
                "aria-label": "编号样式预览",
                style: normalizeStyle(previewLayout.value)
              }, [
                createElementVNode("span", {
                  style: normalizeStyle(unref(paragraphNumberLabelStyle))
                }, [
                  createElementVNode("span", {
                    style: normalizeStyle(previewTextStyle.value)
                  }, toDisplayString(value.value || "1"), 5)
                ], 4),
                _cache[17] || (_cache[17] = createTextVNode(" 正文示例 ", -1))
              ], 4),
              error.value ? (openBlock(), createElementBlock("p", _hoisted_10, toDisplayString(error.value), 1)) : createCommentVNode("", true),
              createElementVNode("div", _hoisted_11, [
                editingNumber.value ? (openBlock(), createElementBlock("button", {
                  key: 0,
                  type: "button",
                  class: "is-danger",
                  onClick: _cache[8] || (_cache[8] = ($event) => applyNumber(true))
                }, "移除编号")) : createCommentVNode("", true),
                createElementVNode("button", {
                  type: "button",
                  onClick: closeDialog
                }, "取消"),
                createElementVNode("button", {
                  type: "submit",
                  class: "is-primary",
                  disabled: !value.value.trim()
                }, "确认", 8, _hoisted_12)
              ])
            ], 32)
          ], 544)) : createCommentVNode("", true)
        ]))
      ], 64);
    };
  }
});
const ParagraphNumberAction_vue_vue_type_style_index_0_scoped_f1756bf7_lang = "";
const ParagraphNumberAction = /* @__PURE__ */ _export_sfc(_sfc_main, [["__scopeId", "data-v-f1756bf7"]]);
export {
  ParagraphNumberAction as default
};
