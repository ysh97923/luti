import { defineComponent, inject, computed, ref, onMounted, watch, onBeforeUnmount, openBlock, createElementBlock, Fragment, createElementVNode, normalizeClass, unref, createStaticVNode, createCommentVNode, createBlock, Teleport, withModifiers, toDisplayString, withDirectives, vModelText, renderList } from "vue";
import { a9 as createDefaultContentOptionStyles, ac as normalizeContentOptionBlock, aa as getContentOptionInlineText, w as getContentOptionGroups, ab as getContentOptionPalette, _ as _export_sfc } from "./html-6e5ab6be.js";
import "@tiptap/core";
import "@tiptap/pm/state";
import "@tiptap/pm/view";
const _hoisted_1 = {
  key: 0,
  class: "WXE-label"
};
const _hoisted_2 = {
  class: "WXE-content-option-modal",
  role: "dialog",
  "aria-modal": "true"
};
const _hoisted_3 = { class: "modal-header" };
const _hoisted_4 = { class: "modal-body" };
const _hoisted_5 = { class: "form-panel" };
const _hoisted_6 = { class: "field" };
const _hoisted_7 = { class: "control-row" };
const _hoisted_8 = { class: "field compact" };
const _hoisted_9 = { class: "segmented" };
const _hoisted_10 = { class: "field compact" };
const _hoisted_11 = { class: "segmented" };
const _hoisted_12 = { class: "option-list" };
const _hoisted_13 = {
  key: 0,
  class: "option-rows"
};
const _hoisted_14 = { class: "option-id" };
const _hoisted_15 = { class: "option-text" };
const _hoisted_16 = ["onClick"];
const _hoisted_17 = {
  key: 1,
  class: "empty-options"
};
const _hoisted_18 = { class: "preview-panel" };
const _hoisted_19 = { class: "preview-title" };
const _hoisted_20 = { class: "preview-badge blue" };
const _hoisted_21 = { class: "preview-range" };
const _hoisted_22 = { class: "preview-box" };
const _hoisted_23 = { key: 0 };
const _hoisted_24 = ["data-id", "onClick"];
const _hoisted_25 = {
  key: 1,
  class: "preview-empty"
};
const _hoisted_26 = { class: "modal-footer" };
const _sfc_main = /* @__PURE__ */ defineComponent({
  __name: "ContentOptionAction",
  setup(__props) {
    const injectedShowLabel = inject("showLabel", { value: true });
    const showLabel = computed(() => injectedShowLabel == null ? void 0 : injectedShowLabel.value);
    const editor = inject("editor");
    const modal = ref({
      visible: false,
      editingKey: null,
      from: 0,
      to: 0,
      _key: "",
      name: "",
      mode: "single",
      granularity: "sentence",
      range_content: "",
      options: [],
      styles: createDefaultContentOptionStyles(0)
    });
    const previewModeLabel = computed(() => {
      const modeLabel = modal.value.mode === "single" ? "单选" : "多选";
      const granularityLabel = modal.value.granularity === "sentence" ? "按句子" : "按单词";
      return `${modeLabel} · ${granularityLabel}`;
    });
    const previewParts = computed(() => {
      const content = modal.value.range_content || "";
      if (!content || !modal.value.options.length)
        return [];
      const parts = [];
      let cursor = 0;
      const pushTextPart = (text) => {
        if (!text)
          return;
        if (modal.value.granularity === "word") {
          const compact = text.replace(/\s+/g, "");
          if (!compact)
            return;
          parts.push({ type: "text", text: compact });
          return;
        }
        parts.push({ type: "text", text });
      };
      modal.value.options.forEach((option) => {
        const index = content.indexOf(option.text, cursor);
        if (index >= cursor) {
          if (index > cursor) {
            pushTextPart(content.slice(cursor, index));
          }
          parts.push({
            type: "option",
            id: option.id,
            text: option.text,
            is_right: option.is_right
          });
          cursor = index + option.text.length;
          return;
        }
        parts.push({
          type: "option",
          id: option.id,
          text: option.text,
          is_right: option.is_right
        });
      });
      if (cursor < content.length) {
        pushTextPart(content.slice(cursor));
      }
      return parts;
    });
    let cleanupEditorListeners = null;
    let hoveredGroupKeys = "";
    let hoverStyleEl = null;
    function normalizeContent(text) {
      return text.replace(/\s+/g, " ").trim();
    }
    function splitSentences(text) {
      const normalized = normalizeContent(text);
      if (!normalized)
        return [];
      const matches = normalized.match(/[^.!?。？！]+[.!?。？！]+(?:["'”’)\]}》】」]+)?|[^.!?。？！]+$/g) || [normalized];
      return matches.map((item) => item.trim()).filter(Boolean);
    }
    function splitWords(text) {
      const normalized = normalizeContent(text);
      if (!normalized)
        return [];
      return normalized.match(/[A-Za-z0-9]+(?:['-][A-Za-z0-9]+)*|[\u4e00-\u9fa5]/g) || [];
    }
    function getSelectionRangeContent(from, to) {
      const currentEditor = editor == null ? void 0 : editor.value;
      if (!currentEditor)
        return "";
      const parts = [];
      currentEditor.state.doc.nodesBetween(from, to, (node, pos) => {
        var _a;
        if (node.isText) {
          const text = String(node.text || "");
          const start = Math.max(0, from - pos);
          const end = Math.min(text.length, to - pos);
          if (end > start)
            parts.push(text.slice(start, end));
          return;
        }
        if (((_a = node.type) == null ? void 0 : _a.name) === "latexFormula") {
          const text = getContentOptionInlineText(node);
          if (text)
            parts.push(text);
        }
      });
      return normalizeContent(parts.join(" "));
    }
    function getDefaultGroupName(text) {
      const tokens = normalizeContent(text).match(/[A-Za-z0-9]+(?:['-][A-Za-z0-9]+)*|[\u4e00-\u9fa5]+/g) || [];
      if (tokens.length <= 6)
        return tokens.join(" ") || "内容组";
      return `${tokens.slice(0, 3).join(" ")}....${tokens.slice(-3).join(" ")}`;
    }
    function collectGroups() {
      const map = /* @__PURE__ */ new Map();
      const currentEditor = editor == null ? void 0 : editor.value;
      if (!currentEditor)
        return [];
      currentEditor.state.doc.descendants((node) => {
        var _a;
        (_a = node.marks) == null ? void 0 : _a.forEach((mark) => {
          if (mark.type.name !== "contentOptionBlock")
            return;
          getContentOptionGroups(mark.attrs).forEach((group) => {
            if (!map.has(group._key))
              map.set(group._key, group);
          });
        });
      });
      return Array.from(map.values());
    }
    function collectGroupKeys() {
      return new Set(collectGroups().map((group) => group._key));
    }
    function createGroupKey() {
      const used = collectGroupKeys();
      let key = Math.random().toString(36).substring(2, 10);
      while (used.has(key))
        key = Math.random().toString(36).substring(2, 10);
      return key;
    }
    function collectUsedOptionIds(excludeKey) {
      const ids = /* @__PURE__ */ new Set();
      collectGroups().forEach((group) => {
        if (excludeKey && group._key === excludeKey)
          return;
        group.options.forEach((option) => ids.add(option.id));
      });
      return ids;
    }
    function nextOptionId(used) {
      let max = 0;
      used.forEach((id2) => {
        const match = /^copt-(\d+)$/.exec(id2);
        if (match)
          max = Math.max(max, Number(match[1]));
      });
      let next = max + 1;
      let id = `copt-${String(next).padStart(3, "0")}`;
      while (used.has(id)) {
        next += 1;
        id = `copt-${String(next).padStart(3, "0")}`;
      }
      used.add(id);
      return id;
    }
    function buildOptions(rangeContent, granularity, oldOptions = [], excludeKey) {
      const parts = granularity === "word" ? splitWords(rangeContent) : splitSentences(rangeContent);
      const normalizedParts = parts.length ? parts : rangeContent ? [rangeContent] : [];
      const used = collectUsedOptionIds(excludeKey);
      const consumedOldIds = /* @__PURE__ */ new Set();
      return normalizedParts.map((text) => {
        const reusable = oldOptions.find((option) => option.text === text && !consumedOldIds.has(option.id));
        if (reusable)
          consumedOldIds.add(reusable.id);
        const id = (reusable == null ? void 0 : reusable.id) && !used.has(reusable.id) ? reusable.id : nextOptionId(used);
        used.add(id);
        return {
          id,
          text,
          is_right: Boolean(reusable == null ? void 0 : reusable.is_right)
        };
      });
    }
    function getSelectionGroups() {
      const currentEditor = editor == null ? void 0 : editor.value;
      if (!currentEditor)
        return [];
      const { state } = currentEditor;
      const { empty, from, to, $from } = state.selection;
      const map = /* @__PURE__ */ new Map();
      const addMarks = (marks) => {
        marks.forEach((mark) => {
          if (mark.type.name !== "contentOptionBlock")
            return;
          getContentOptionGroups(mark.attrs).forEach((group) => {
            if (!map.has(group._key))
              map.set(group._key, group);
          });
        });
      };
      if (empty) {
        addMarks(state.storedMarks || $from.marks());
      } else {
        state.doc.nodesBetween(from, to, (node) => addMarks(node.marks || []));
      }
      return Array.from(map.values());
    }
    function openModalForCreate(from, to, granularity = "sentence") {
      const currentEditor = editor == null ? void 0 : editor.value;
      if (!currentEditor)
        return;
      const rangeContent = getSelectionRangeContent(from, to);
      if (!rangeContent) {
        alert("请选择有效的正文内容。");
        return;
      }
      const groupCount = collectGroups().length;
      const _key = createGroupKey();
      modal.value = {
        visible: true,
        editingKey: null,
        from,
        to,
        _key,
        name: getDefaultGroupName(rangeContent),
        mode: "single",
        granularity,
        range_content: rangeContent,
        options: buildOptions(rangeContent, granularity, [], _key),
        styles: createDefaultContentOptionStyles(groupCount)
      };
      clearHoveredMarks();
    }
    function openModalForEdit(group) {
      const data = normalizeContentOptionBlock(group);
      modal.value = {
        visible: true,
        editingKey: data._key,
        from: 0,
        to: 0,
        _key: data._key,
        name: data.name,
        mode: data.mode,
        granularity: data.granularity,
        range_content: data.range_content,
        options: data.options.length ? data.options : buildOptions(data.range_content, data.granularity, [], data._key),
        styles: data.styles
      };
      clearHoveredMarks();
    }
    function handleButtonClick(granularity = "sentence") {
      const currentEditor = editor == null ? void 0 : editor.value;
      if (!currentEditor)
        return;
      const { empty, from, to } = currentEditor.state.selection;
      if (!empty) {
        openModalForCreate(from, to, granularity);
        return;
      }
      const [group] = getSelectionGroups();
      if (group) {
        openModalForEdit(group);
        return;
      }
      alert("请先框选需要创建内容选项组的正文。");
    }
    function setGranularity(granularity) {
      if (modal.value.granularity === granularity)
        return;
      modal.value.granularity = granularity;
      modal.value.options = buildOptions(modal.value.range_content, granularity, modal.value.options, modal.value._key);
      normalizeRightAnswers();
    }
    function setMode(mode) {
      modal.value.mode = mode;
      normalizeRightAnswers();
    }
    function normalizeRightAnswers() {
      if (modal.value.mode !== "single")
        return;
      let firstRightFound = false;
      modal.value.options = modal.value.options.map((option) => {
        if (!option.is_right)
          return option;
        if (!firstRightFound) {
          firstRightFound = true;
          return option;
        }
        return { ...option, is_right: false };
      });
    }
    function toggleRight(id) {
      modal.value.options = modal.value.options.map((option) => {
        if (option.id !== id) {
          return modal.value.mode === "single" ? { ...option, is_right: false } : option;
        }
        return { ...option, is_right: !option.is_right };
      });
    }
    function currentDraft() {
      return normalizeContentOptionBlock({
        _type: "contentOptionBlock",
        _key: modal.value._key,
        name: modal.value.name || getDefaultGroupName(modal.value.range_content),
        mode: modal.value.mode,
        granularity: modal.value.granularity,
        range_content: modal.value.range_content,
        options: modal.value.options,
        styles: modal.value.styles
      });
    }
    function confirmOption() {
      const currentEditor = editor == null ? void 0 : editor.value;
      if (!currentEditor)
        return;
      normalizeRightAnswers();
      const data = currentDraft();
      if (!data.name.trim()) {
        alert("请填写内容组名称。");
        return;
      }
      if (!data.options.length) {
        alert("当前内容没有生成可用选项。");
        return;
      }
      if (modal.value.editingKey) {
        currentEditor.commands.updateContentOptionBlock(data);
      } else {
        currentEditor.chain().focus().setTextSelection({ from: modal.value.from, to: modal.value.to }).addContentOptionBlock(data).run();
      }
      closeModal();
    }
    function removeGroup(_key) {
      const currentEditor = editor == null ? void 0 : editor.value;
      if (!currentEditor)
        return;
      currentEditor.commands.removeContentOptionBlock(_key);
      clearHoveredMarks();
    }
    function removeCurrentGroup() {
      if (!modal.value.editingKey)
        return;
      removeGroup(modal.value.editingKey);
      closeModal();
    }
    function closeModal() {
      modal.value.visible = false;
    }
    function parseGroupFromElement(el) {
      const payload = el.getAttribute("data-content-option");
      if (!payload)
        return null;
      try {
        return normalizeContentOptionBlock(JSON.parse(payload));
      } catch {
        return null;
      }
    }
    function parseGroupsFromElement(el) {
      const payloads = el.getAttribute("data-content-options");
      if (payloads) {
        try {
          const groups = JSON.parse(payloads);
          if (Array.isArray(groups)) {
            return groups.map((group2) => normalizeContentOptionBlock(group2));
          }
        } catch {
        }
      }
      const group = parseGroupFromElement(el);
      return group ? [group] : [];
    }
    function parseLineMetaFromElement(el) {
      var _a, _b;
      const payload = (_b = (_a = el == null ? void 0 : el.closest) == null ? void 0 : _a.call(el, "[data-content-option-lines]")) == null ? void 0 : _b.getAttribute("data-content-option-lines");
      if (!payload)
        return [];
      try {
        const lines = JSON.parse(payload);
        if (!Array.isArray(lines))
          return [];
        return lines.map((line) => ({
          key: String((line == null ? void 0 : line.key) || ""),
          lane: Number((line == null ? void 0 : line.lane) || 0),
          lineSize: Number((line == null ? void 0 : line.lineSize) || ((line == null ? void 0 : line.isRight) ? 4 : 2))
        })).filter((line) => line.key);
      } catch {
        return [];
      }
    }
    function reorderGroupsByPointerLane(anchor, groups, clientY) {
      if (clientY === void 0 || groups.length <= 1)
        return groups;
      const lineMeta = parseLineMetaFromElement(anchor);
      if (lineMeta.length <= 1)
        return groups;
      const groupByKey = new Map(groups.map((group) => [group._key, group]));
      const rects = Array.from(anchor.getClientRects()).filter((rect) => rect.width > 0 && rect.height > 0);
      if (!rects.length)
        return groups;
      let bestKey = "";
      let bestDistance = Number.POSITIVE_INFINITY;
      lineMeta.forEach((line) => {
        if (!groupByKey.has(line.key))
          return;
        rects.forEach((rect) => {
          const lineY = rect.bottom - line.lane * 7 - line.lineSize / 2;
          const distance = Math.abs(clientY - lineY);
          if (distance < bestDistance) {
            bestDistance = distance;
            bestKey = line.key;
          }
        });
      });
      const selected = bestKey ? groupByKey.get(bestKey) : null;
      if (!selected)
        return groups;
      return [selected, ...groups.filter((group) => group._key !== selected._key)];
    }
    function collectGroupsNearDomTarget(target) {
      var _a;
      const currentEditor = editor == null ? void 0 : editor.value;
      const root = (_a = currentEditor == null ? void 0 : currentEditor.view) == null ? void 0 : _a.dom;
      if (!currentEditor || !root || !target)
        return [];
      const node = target;
      try {
        const pos = currentEditor.view.posAtDOM(
          node.nodeType === Node.TEXT_NODE ? node : node.firstChild || node,
          0
        );
        const groups = /* @__PURE__ */ new Map();
        const addMarks = (marks = []) => {
          marks.forEach((mark) => {
            if (mark.type.name !== "contentOptionBlock")
              return;
            getContentOptionGroups(mark.attrs).forEach((group) => {
              groups.set(group._key, group);
            });
          });
        };
        const safeFrom = Math.max(0, pos - 1);
        const safeTo = Math.min(currentEditor.state.doc.content.size, pos + 1);
        currentEditor.state.doc.nodesBetween(safeFrom, safeTo, (docNode) => {
          addMarks(docNode.marks || []);
        });
        if (!groups.size) {
          const resolved = currentEditor.state.doc.resolve(Math.min(pos, currentEditor.state.doc.content.size));
          addMarks(resolved.marks());
        }
        return Array.from(groups.values());
      } catch {
        return [];
      }
    }
    function findContentOptionTarget(target, clientY) {
      var _a, _b, _c, _d, _e;
      const currentEditor = editor == null ? void 0 : editor.value;
      const root = (_a = currentEditor == null ? void 0 : currentEditor.view) == null ? void 0 : _a.dom;
      if (!root || !target)
        return null;
      const node = target;
      let el = node.nodeType === Node.TEXT_NODE ? node.parentElement : node;
      const anchor = ((_b = el == null ? void 0 : el.closest) == null ? void 0 : _b.call(el, "[data-content-option-key]")) || ((_c = el == null ? void 0 : el.closest) == null ? void 0 : _c.call(el, '[data-type="content-option-block"]'));
      if (!anchor || !root.contains(anchor)) {
        const stateGroups = collectGroupsNearDomTarget(target);
        return stateGroups.length && el ? { anchor: el, groups: reorderGroupsByPointerLane(el, stateGroups, clientY) } : null;
      }
      const groups = [];
      const seen = /* @__PURE__ */ new Set();
      const isLabelTarget = Boolean((_d = anchor.closest) == null ? void 0 : _d.call(anchor, "[data-content-option-label]"));
      el = anchor;
      while (el && root.contains(el)) {
        if ((_e = el.matches) == null ? void 0 : _e.call(el, '[data-content-option-key], [data-type="content-option-block"]')) {
          parseGroupsFromElement(el).forEach((group) => {
            if (!seen.has(group._key)) {
              seen.add(group._key);
              groups.push(group);
            }
          });
        }
        el = el.parentElement;
      }
      if (!isLabelTarget) {
        collectGroupsNearDomTarget(target).forEach((group) => {
          if (!seen.has(group._key)) {
            seen.add(group._key);
            groups.push(group);
          }
        });
      }
      return groups.length ? { anchor, groups: reorderGroupsByPointerLane(anchor, groups, clientY) } : null;
    }
    function hasActiveTextSelection() {
      const selection = window.getSelection();
      return Boolean(selection && !selection.isCollapsed && selection.toString());
    }
    function getGroupKeys(groups) {
      return groups.map((group) => group._key).filter(Boolean).sort().join("|");
    }
    function getHoverHost() {
      var _a, _b;
      const root = (_b = (_a = editor == null ? void 0 : editor.value) == null ? void 0 : _a.view) == null ? void 0 : _b.dom;
      return (root == null ? void 0 : root.closest(".WXE-editor-wrapper")) || null;
    }
    function clearHoveredMarks() {
      var _a;
      if (!hoveredGroupKeys && !hoverStyleEl)
        return;
      (_a = getHoverHost()) == null ? void 0 : _a.removeAttribute("data-wxe-content-option-hover-keys");
      hoverStyleEl == null ? void 0 : hoverStyleEl.remove();
      hoverStyleEl = null;
      hoveredGroupKeys = "";
    }
    function cssEscape(value) {
      if (typeof CSS !== "undefined" && typeof CSS.escape === "function") {
        return CSS.escape(value);
      }
      return value.replace(/["\\]/g, "\\$&");
    }
    function setHoveredMarks(groups) {
      const host = getHoverHost();
      if (!host)
        return;
      const keys = groups.map((group) => group._key).filter(Boolean).sort();
      const nextKeys = getGroupKeys(groups);
      if (nextKeys === hoveredGroupKeys)
        return;
      if (!keys.length) {
        clearHoveredMarks();
        return;
      }
      host.setAttribute("data-wxe-content-option-hover-keys", nextKeys);
      const selectors = keys.map((key) => {
        const escaped = cssEscape(key);
        const group = groups.find((item) => item._key === key);
        const hoverBg = getContentOptionPalette(group == null ? void 0 : group.styles).hoverBg;
        return [
          `[data-wxe-content-option-hover-keys] .ProseMirror [data-content-option-key="${escaped}"]`,
          `[data-wxe-content-option-hover-keys] .ProseMirror [data-content-option-keys~="${escaped}"]`,
          `[data-wxe-content-option-hover-keys] .ProseMirror .WXE-content-option-line[data-content-option-key="${escaped}"]:hover`,
          `[data-wxe-content-option-hover-keys] .ProseMirror .WXE-content-option-line[data-content-option-keys~="${escaped}"]:hover`
        ].join(",\n") + ` { background-color: ${hoverBg} !important; }`;
      }).join("\n");
      if (!hoverStyleEl) {
        hoverStyleEl = document.createElement("style");
        hoverStyleEl.setAttribute("data-wxe-content-option-hover-style", "");
        document.head.appendChild(hoverStyleEl);
      }
      hoverStyleEl.textContent = selectors;
      hoveredGroupKeys = nextKeys;
    }
    function syncHoverFromEvent(event) {
      const target = findContentOptionTarget(event.target, event.clientY);
      if (!target) {
        clearHoveredMarks();
        return;
      }
      setHoveredMarks(target.groups[0] ? [target.groups[0]] : target.groups);
    }
    function handleEditorMouseOver(event) {
      syncHoverFromEvent(event);
    }
    function handleEditorMouseMove(event) {
      syncHoverFromEvent(event);
    }
    function handleEditorClick(event) {
      var _a, _b;
      if (modal.value.visible)
        return;
      const rawTarget = event.target;
      const removeTarget = (_a = rawTarget == null ? void 0 : rawTarget.closest) == null ? void 0 : _a.call(rawTarget, "[data-content-option-remove]");
      if (removeTarget) {
        const key = removeTarget.getAttribute("data-content-option-remove");
        if (key) {
          event.preventDefault();
          event.stopPropagation();
          removeGroup(key);
        }
        return;
      }
      const target = findContentOptionTarget(event.target, event.clientY);
      if (!(target == null ? void 0 : target.groups.length))
        return;
      const isLabelClick = Boolean((_b = rawTarget == null ? void 0 : rawTarget.closest) == null ? void 0 : _b.call(rawTarget, "[data-content-option-label]"));
      if (!isLabelClick && hasActiveTextSelection())
        return;
      event.preventDefault();
      event.stopPropagation();
      openModalForEdit(target.groups[0]);
    }
    function handleCreateRequest(event) {
      const detail = event.detail || {};
      handleButtonClick(detail.granularity === "word" ? "word" : "sentence");
    }
    function installEditorListeners() {
      var _a, _b;
      cleanupEditorListeners == null ? void 0 : cleanupEditorListeners();
      const root = (_b = (_a = editor == null ? void 0 : editor.value) == null ? void 0 : _a.view) == null ? void 0 : _b.dom;
      if (!root)
        return;
      root.addEventListener("mouseover", handleEditorMouseOver);
      root.addEventListener("mousemove", handleEditorMouseMove);
      root.addEventListener("click", handleEditorClick);
      root.addEventListener("mouseleave", clearHoveredMarks);
      document.addEventListener("selectionchange", clearHoveredMarks);
      cleanupEditorListeners = () => {
        root.removeEventListener("mouseover", handleEditorMouseOver);
        root.removeEventListener("mousemove", handleEditorMouseMove);
        root.removeEventListener("click", handleEditorClick);
        root.removeEventListener("mouseleave", clearHoveredMarks);
        document.removeEventListener("selectionchange", clearHoveredMarks);
        cleanupEditorListeners = null;
      };
    }
    onMounted(() => {
      installEditorListeners();
      window.addEventListener("editor-content-option-create-requested", handleCreateRequest);
    });
    watch(
      () => editor == null ? void 0 : editor.value,
      () => installEditorListeners()
    );
    onBeforeUnmount(() => {
      cleanupEditorListeners == null ? void 0 : cleanupEditorListeners();
      window.removeEventListener("editor-content-option-create-requested", handleCreateRequest);
      clearHoveredMarks();
    });
    return (_ctx, _cache) => {
      var _a;
      return openBlock(), createElementBlock(Fragment, null, [
        createElementVNode("div", {
          class: normalizeClass(["WXE-toolbar-item", { "is-active": (_a = unref(editor)) == null ? void 0 : _a.isActive("contentOptionBlock") }]),
          onClick: _cache[0] || (_cache[0] = ($event) => handleButtonClick()),
          title: "创建/编辑内容选项组"
        }, [
          _cache[6] || (_cache[6] = createStaticVNode('<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" data-v-c56db079><circle cx="6" cy="6" r="3" data-v-c56db079></circle><circle cx="6" cy="18" r="3" data-v-c56db079></circle><line x1="20" y1="4" x2="8.12" y2="15.88" data-v-c56db079></line><line x1="14.47" y1="14.48" x2="20" y2="20" data-v-c56db079></line><line x1="8.12" y1="8.12" x2="12" y2="12" data-v-c56db079></line></svg>', 1)),
          showLabel.value ? (openBlock(), createElementBlock("span", _hoisted_1, "内容选项")) : createCommentVNode("", true)
        ], 2),
        (openBlock(), createBlock(Teleport, { to: "body" }, [
          modal.value.visible ? (openBlock(), createElementBlock("div", {
            key: 0,
            class: "WXE-content-option-overlay",
            onClick: withModifiers(closeModal, ["self"])
          }, [
            createElementVNode("div", _hoisted_2, [
              createElementVNode("div", _hoisted_3, [
                createElementVNode("div", null, [
                  createElementVNode("h3", null, toDisplayString(modal.value.editingKey ? "编辑内容组" : "创建内容组"), 1),
                  createElementVNode("p", null, toDisplayString(modal.value.range_content), 1)
                ]),
                createElementVNode("button", {
                  class: "icon-close",
                  type: "button",
                  onClick: closeModal
                }, "×")
              ]),
              createElementVNode("div", _hoisted_4, [
                createElementVNode("section", _hoisted_5, [
                  createElementVNode("label", _hoisted_6, [
                    _cache[7] || (_cache[7] = createElementVNode("span", null, "内容组名称", -1)),
                    withDirectives(createElementVNode("input", {
                      "onUpdate:modelValue": _cache[1] || (_cache[1] = ($event) => modal.value.name = $event),
                      maxlength: "80"
                    }, null, 512), [
                      [
                        vModelText,
                        modal.value.name,
                        void 0,
                        { trim: true }
                      ]
                    ])
                  ]),
                  createElementVNode("div", _hoisted_7, [
                    createElementVNode("div", _hoisted_8, [
                      _cache[8] || (_cache[8] = createElementVNode("span", null, "切片粒度", -1)),
                      createElementVNode("div", _hoisted_9, [
                        createElementVNode("button", {
                          type: "button",
                          class: normalizeClass({ active: modal.value.granularity === "sentence" }),
                          onClick: _cache[2] || (_cache[2] = ($event) => setGranularity("sentence"))
                        }, "按句子", 2),
                        createElementVNode("button", {
                          type: "button",
                          class: normalizeClass({ active: modal.value.granularity === "word" }),
                          onClick: _cache[3] || (_cache[3] = ($event) => setGranularity("word"))
                        }, "按单词", 2)
                      ])
                    ]),
                    createElementVNode("div", _hoisted_10, [
                      _cache[9] || (_cache[9] = createElementVNode("span", null, "作答模式", -1)),
                      createElementVNode("div", _hoisted_11, [
                        createElementVNode("button", {
                          type: "button",
                          class: normalizeClass({ active: modal.value.mode === "single" }),
                          onClick: _cache[4] || (_cache[4] = ($event) => setMode("single"))
                        }, "单选", 2),
                        createElementVNode("button", {
                          type: "button",
                          class: normalizeClass({ active: modal.value.mode === "multiple" }),
                          onClick: _cache[5] || (_cache[5] = ($event) => setMode("multiple"))
                        }, "多选", 2)
                      ])
                    ])
                  ]),
                  createElementVNode("div", _hoisted_12, [
                    _cache[10] || (_cache[10] = createElementVNode("div", { class: "option-list-title" }, [
                      createElementVNode("span", null, "内容组选项"),
                      createElementVNode("small", null, "正确答案可不选")
                    ], -1)),
                    modal.value.options.length ? (openBlock(), createElementBlock("div", _hoisted_13, [
                      (openBlock(true), createElementBlock(Fragment, null, renderList(modal.value.options, (option) => {
                        return openBlock(), createElementBlock("div", {
                          key: option.id,
                          class: normalizeClass(["option-row", { right: option.is_right }])
                        }, [
                          createElementVNode("span", _hoisted_14, toDisplayString(option.id), 1),
                          createElementVNode("span", _hoisted_15, toDisplayString(option.text), 1),
                          createElementVNode("button", {
                            type: "button",
                            class: normalizeClass(["right-toggle", { active: option.is_right }]),
                            onClick: ($event) => toggleRight(option.id)
                          }, toDisplayString(option.is_right ? "正确" : "设为"), 11, _hoisted_16)
                        ], 2);
                      }), 128))
                    ])) : (openBlock(), createElementBlock("div", _hoisted_17, "当前选区没有可切分的内容。"))
                  ])
                ]),
                createElementVNode("aside", _hoisted_18, [
                  createElementVNode("div", _hoisted_19, [
                    _cache[11] || (_cache[11] = createElementVNode("h3", null, "选项预览", -1)),
                    createElementVNode("span", _hoisted_20, toDisplayString(previewModeLabel.value), 1)
                  ]),
                  createElementVNode("div", _hoisted_21, toDisplayString(modal.value.range_content), 1),
                  createElementVNode("div", _hoisted_22, [
                    modal.value.options.length ? (openBlock(true), createElementBlock(Fragment, { key: 0 }, renderList(previewParts.value, (part, index) => {
                      return openBlock(), createElementBlock(Fragment, {
                        key: `${part.type}-${index}-${part.id || ""}`
                      }, [
                        part.type === "text" ? (openBlock(), createElementBlock("span", _hoisted_23, toDisplayString(part.text), 1)) : (openBlock(), createElementBlock("span", {
                          key: 1,
                          class: normalizeClass(["preview-chip", { "is-right": part.is_right }]),
                          "data-id": part.id,
                          onClick: ($event) => toggleRight(part.id || "")
                        }, toDisplayString(part.text), 11, _hoisted_24))
                      ], 64);
                    }), 128)) : (openBlock(), createElementBlock("span", _hoisted_25, "当前内容无法切出选项，请调整框选范围或切片粒度。"))
                  ])
                ])
              ]),
              createElementVNode("div", _hoisted_26, [
                modal.value.editingKey ? (openBlock(), createElementBlock("button", {
                  key: 0,
                  type: "button",
                  class: "danger-btn",
                  onClick: removeCurrentGroup
                }, "删除内容组")) : createCommentVNode("", true),
                createElementVNode("button", {
                  type: "button",
                  class: "ghost-btn",
                  onClick: closeModal
                }, "取消"),
                createElementVNode("button", {
                  type: "button",
                  class: "primary-btn",
                  onClick: confirmOption
                }, "保存")
              ])
            ])
          ])) : createCommentVNode("", true)
        ]))
      ], 64);
    };
  }
});
const ContentOptionAction_vue_vue_type_style_index_0_scoped_c56db079_lang = "";
const ContentOptionAction = /* @__PURE__ */ _export_sfc(_sfc_main, [["__scopeId", "data-v-c56db079"]]);
export {
  ContentOptionAction as default
};
