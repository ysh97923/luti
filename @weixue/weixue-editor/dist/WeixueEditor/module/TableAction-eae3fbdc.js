import { defineComponent, inject, computed, ref, watch, nextTick, onBeforeUnmount, openBlock, createElementBlock, normalizeClass, withModifiers, createElementVNode, createCommentVNode, withDirectives, normalizeStyle, toDisplayString, Fragment, renderList, vShow } from "vue";
const _hoisted_1 = {
  key: 0,
  class: "WXE-label"
};
const _hoisted_2 = { class: "WXE-table-picker-header" };
const _hoisted_3 = { class: "WXE-table-picker-size" };
const _hoisted_4 = ["onMouseenter", "onClick"];
const MAX_SIZE = 10;
const DEFAULT_SIZE = 3;
const VIEWPORT_PADDING = 8;
const _sfc_main = /* @__PURE__ */ defineComponent({
  __name: "TableAction",
  setup(__props) {
    const editor = inject("editor");
    const injectedShowLabel = inject("showLabel", { value: true });
    const showLabel = computed(() => injectedShowLabel == null ? void 0 : injectedShowLabel.value);
    const pickerVisible = ref(false);
    const hoveredRows = ref(DEFAULT_SIZE);
    const hoveredCols = ref(DEFAULT_SIZE);
    const triggerRef = ref(null);
    const pickerRef = ref(null);
    const pickerStyle = ref({ left: "0px", top: "0px" });
    const hoverCell = (row, col) => {
      hoveredRows.value = row;
      hoveredCols.value = col;
    };
    const resetHover = () => {
      hoveredRows.value = DEFAULT_SIZE;
      hoveredCols.value = DEFAULT_SIZE;
    };
    const updatePickerPosition = () => {
      const trigger = triggerRef.value;
      const picker = pickerRef.value;
      if (!trigger || !picker)
        return;
      const triggerRect = trigger.getBoundingClientRect();
      const pickerRect = picker.getBoundingClientRect();
      const centeredLeft = triggerRect.left + triggerRect.width / 2 - pickerRect.width / 2;
      const maxLeft = window.innerWidth - pickerRect.width - VIEWPORT_PADDING;
      const left = Math.max(VIEWPORT_PADDING, Math.min(centeredLeft, Math.max(VIEWPORT_PADDING, maxLeft)));
      const below = triggerRect.bottom - triggerRect.top + 6;
      const above = -(pickerRect.height + 6);
      const hasRoomBelow = triggerRect.bottom + pickerRect.height + VIEWPORT_PADDING <= window.innerHeight;
      pickerStyle.value = {
        left: `${left - triggerRect.left}px`,
        top: `${hasRoomBelow ? below : above}px`
      };
    };
    const openPicker = () => {
      resetHover();
      pickerVisible.value = true;
    };
    const closePicker = () => {
      pickerVisible.value = false;
    };
    const togglePicker = () => {
      if (pickerVisible.value) {
        closePicker();
      } else {
        openPicker();
      }
    };
    const insertTable = (rows, cols) => {
      const instance = editor == null ? void 0 : editor.value;
      if (!instance)
        return;
      closePicker();
      const focusPos = instance.isFocused ? void 0 : "end";
      instance.chain().focus(focusPos).insertTable({ rows, cols, withHeaderRow: true }).run();
    };
    const handleDocumentMouseDown = (event) => {
      var _a;
      const target = event.target;
      if (target && ((_a = triggerRef.value) == null ? void 0 : _a.contains(target)))
        return;
      closePicker();
    };
    const handleKeyDown = (event) => {
      if (event.key === "Escape")
        closePicker();
    };
    const bindGlobalListeners = () => {
      document.addEventListener("mousedown", handleDocumentMouseDown, true);
      document.addEventListener("keydown", handleKeyDown);
      window.addEventListener("resize", closePicker);
      window.addEventListener("scroll", closePicker, true);
    };
    const unbindGlobalListeners = () => {
      document.removeEventListener("mousedown", handleDocumentMouseDown, true);
      document.removeEventListener("keydown", handleKeyDown);
      window.removeEventListener("resize", closePicker);
      window.removeEventListener("scroll", closePicker, true);
    };
    watch(pickerVisible, async (visible) => {
      if (visible) {
        bindGlobalListeners();
        await nextTick();
        updatePickerPosition();
      } else {
        unbindGlobalListeners();
      }
    });
    onBeforeUnmount(() => {
      unbindGlobalListeners();
    });
    return (_ctx, _cache) => {
      return openBlock(), createElementBlock("div", {
        ref_key: "triggerRef",
        ref: triggerRef,
        class: normalizeClass(["WXE-toolbar-item WXE-table-action", { "is-open": pickerVisible.value }]),
        title: "插入表格",
        onMousedown: _cache[2] || (_cache[2] = withModifiers(() => {
        }, ["prevent"])),
        onClick: togglePicker
      }, [
        _cache[4] || (_cache[4] = createElementVNode("svg", {
          class: "WXE-icon-svg",
          viewBox: "0 0 24 24",
          fill: "none",
          stroke: "currentColor",
          "stroke-width": "2"
        }, [
          createElementVNode("rect", {
            x: "3",
            y: "3",
            width: "18",
            height: "18",
            rx: "2"
          }),
          createElementVNode("path", { d: "M3 9h18M3 15h18M9 3v18M15 3v18" })
        ], -1)),
        showLabel.value ? (openBlock(), createElementBlock("span", _hoisted_1, "表格")) : createCommentVNode("", true),
        withDirectives(createElementVNode("div", {
          ref_key: "pickerRef",
          ref: pickerRef,
          class: "WXE-table-picker",
          style: normalizeStyle(pickerStyle.value),
          onMousedown: _cache[0] || (_cache[0] = withModifiers(() => {
          }, ["prevent", "stop"])),
          onClick: _cache[1] || (_cache[1] = withModifiers(() => {
          }, ["stop"]))
        }, [
          createElementVNode("div", _hoisted_2, [
            _cache[3] || (_cache[3] = createElementVNode("span", null, "插入表格", -1)),
            createElementVNode("span", _hoisted_3, toDisplayString(hoveredRows.value) + " x " + toDisplayString(hoveredCols.value), 1)
          ]),
          createElementVNode("div", {
            class: "WXE-table-picker-grid",
            onMouseleave: resetHover
          }, [
            (openBlock(), createElementBlock(Fragment, null, renderList(MAX_SIZE, (row) => {
              return createElementVNode("div", {
                key: "row-" + row,
                class: "WXE-table-grid-row"
              }, [
                (openBlock(), createElementBlock(Fragment, null, renderList(MAX_SIZE, (col) => {
                  return createElementVNode("div", {
                    key: "col-" + col,
                    class: normalizeClass(["WXE-table-grid-cell", { "is-active": row <= hoveredRows.value && col <= hoveredCols.value }]),
                    onMouseenter: ($event) => hoverCell(row, col),
                    onClick: withModifiers(($event) => insertTable(row, col), ["stop"])
                  }, null, 42, _hoisted_4);
                }), 64))
              ]);
            }), 64))
          ], 32)
        ], 36), [
          [vShow, pickerVisible.value]
        ])
      ], 34);
    };
  }
});
const TableAction_vue_vue_type_style_index_0_lang = "";
export {
  _sfc_main as default
};
