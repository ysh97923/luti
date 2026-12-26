<template>
  <div
    class="WXE-toolbar-item"
    :class="{ 'is-active': editor?.isActive('contentOptionBlock') }"
    @click="handleButtonClick()"
    title="创建/编辑内容选项组"
  >
    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
      <circle cx="6" cy="6" r="3"></circle>
      <circle cx="6" cy="18" r="3"></circle>
      <line x1="20" y1="4" x2="8.12" y2="15.88"></line>
      <line x1="14.47" y1="14.48" x2="20" y2="20"></line>
      <line x1="8.12" y1="8.12" x2="12" y2="12"></line>
    </svg>
    <span v-if="showLabel" class="WXE-label">内容选项</span>
  </div>

  <Teleport to="body">
    <div v-if="modal.visible" class="WXE-content-option-overlay" @click.self="closeModal">
      <div class="WXE-content-option-modal" role="dialog" aria-modal="true">
        <div class="modal-header">
          <div>
            <h3>{{ modal.editingKey ? "编辑内容组" : "创建内容组" }}</h3>
            <p>{{ modal.range_content }}</p>
          </div>
          <button class="icon-close" type="button" @click="closeModal">×</button>
        </div>

        <div class="modal-body">
          <section class="form-panel">
            <label class="field">
              <span>内容组名称</span>
              <input v-model.trim="modal.name" maxlength="80" />
            </label>

            <div class="control-row">
              <div class="field compact">
                <span>切片粒度</span>
                <div class="segmented">
                  <button type="button" :class="{ active: modal.granularity === 'sentence' }" @click="setGranularity('sentence')">按句子</button>
                  <button type="button" :class="{ active: modal.granularity === 'word' }" @click="setGranularity('word')">按单词</button>
                </div>
              </div>

              <div class="field compact">
                <span>作答模式</span>
                <div class="segmented">
                  <button type="button" :class="{ active: modal.mode === 'single' }" @click="setMode('single')">单选</button>
                  <button type="button" :class="{ active: modal.mode === 'multiple' }" @click="setMode('multiple')">多选</button>
                </div>
              </div>
            </div>

            <div class="option-list">
              <div class="option-list-title">
                <span>内容组选项</span>
                <small>正确答案可不选</small>
              </div>
              <div v-if="modal.options.length" class="option-rows">
                <div
                  v-for="option in modal.options"
                  :key="option.id"
                  class="option-row"
                  :class="{ right: option.is_right }"
                >
                  <span class="option-id">{{ option.id }}</span>
                  <span class="option-text">{{ option.text }}</span>
                  <button type="button" class="right-toggle" :class="{ active: option.is_right }" @click="toggleRight(option.id)">
                    {{ option.is_right ? "正确" : "设为" }}
                  </button>
                </div>
              </div>
              <div v-else class="empty-options">当前选区没有可切分的内容。</div>
            </div>
          </section>

          <aside class="preview-panel">
            <div class="preview-title">
              <h3>选项预览</h3>
              <span class="preview-badge blue">{{ previewModeLabel }}</span>
            </div>
            <div class="preview-range">{{ modal.range_content }}</div>
            <div class="preview-box">
              <template v-if="modal.options.length">
                <template
                  v-for="(part, index) in previewParts"
                  :key="`${part.type}-${index}-${part.id || ''}`"
                >
                  <span v-if="part.type === 'text'">{{ part.text }}</span>
                  <span
                    v-else
                    class="preview-chip"
                    :class="{ 'is-right': part.is_right }"
                    :data-id="part.id"
                    @click="toggleRight(part.id || '')"
                  >{{ part.text }}</span>
                </template>
              </template>
              <span v-else class="preview-empty">当前内容无法切出选项，请调整框选范围或切片粒度。</span>
            </div>
          </aside>
        </div>

        <div class="modal-footer">
          <button v-if="modal.editingKey" type="button" class="danger-btn" @click="removeCurrentGroup">删除内容组</button>
          <button type="button" class="ghost-btn" @click="closeModal">取消</button>
          <button type="button" class="primary-btn" @click="confirmOption">保存</button>
        </div>
      </div>
    </div>

  </Teleport>
</template>

<script setup lang="ts">
import { computed, inject, onBeforeUnmount, onMounted, ref, watch } from "vue";
import {
  type ContentOptionBlockData,
  type ContentOptionGranularity,
  type ContentOptionItem,
  type ContentOptionMode,
  createDefaultContentOptionStyles,
  getContentOptionGroups,
  getContentOptionInlineText,
  getContentOptionPalette,
  normalizeContentOptionBlock,
} from "../../extensions/types/contentOption";

const injectedShowLabel = inject<any>("showLabel", { value: true });
const showLabel = computed(() => injectedShowLabel?.value);
const editor = inject<any>("editor");

interface ModalState {
  visible: boolean;
  editingKey: string | null;
  from: number;
  to: number;
  _key: string;
  name: string;
  mode: ContentOptionMode;
  granularity: ContentOptionGranularity;
  range_content: string;
  options: ContentOptionItem[];
  styles: ContentOptionBlockData["styles"];
}

interface PreviewPart {
  type: "text" | "option";
  text: string;
  id?: string;
  is_right?: boolean;
}

const modal = ref<ModalState>({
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
  styles: createDefaultContentOptionStyles(0),
});

const previewModeLabel = computed(() => {
  const modeLabel = modal.value.mode === "single" ? "单选" : "多选";
  const granularityLabel = modal.value.granularity === "sentence" ? "按句子" : "按单词";
  return `${modeLabel} · ${granularityLabel}`;
});

const previewParts = computed<PreviewPart[]>(() => {
  const content = modal.value.range_content || "";
  if (!content || !modal.value.options.length) return [];

  const parts: PreviewPart[] = [];
  let cursor = 0;
  const pushTextPart = (text: string) => {
    if (!text) return;
    if (modal.value.granularity === "word") {
      const compact = text.replace(/\s+/g, "");
      if (!compact) return;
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
        is_right: option.is_right,
      });
      cursor = index + option.text.length;
      return;
    }

    parts.push({
      type: "option",
      id: option.id,
      text: option.text,
      is_right: option.is_right,
    });
  });

  if (cursor < content.length) {
    pushTextPart(content.slice(cursor));
  }

  return parts;
});

let cleanupEditorListeners: (() => void) | null = null;
let hoveredGroupKeys = "";
let hoverStyleEl: HTMLStyleElement | null = null;

function normalizeContent(text: string): string {
  return text.replace(/\s+/g, " ").trim();
}

function splitSentences(text: string): string[] {
  const normalized = normalizeContent(text);
  if (!normalized) return [];
  const matches = normalized.match(/[^.!?。？！]+[.!?。？！]+(?:["'”’)\]}》】」]+)?|[^.!?。？！]+$/g) || [normalized];
  return matches.map((item) => item.trim()).filter(Boolean);
}

function splitWords(text: string): string[] {
  const normalized = normalizeContent(text);
  if (!normalized) return [];
  return normalized.match(/[A-Za-z0-9]+(?:['-][A-Za-z0-9]+)*|[\u4e00-\u9fa5]/g) || [];
}

function getSelectionRangeContent(from: number, to: number): string {
  const currentEditor = editor?.value;
  if (!currentEditor) return "";

  const parts: string[] = [];
  currentEditor.state.doc.nodesBetween(from, to, (node: any, pos: number) => {
    if (node.isText) {
      const text = String(node.text || "");
      const start = Math.max(0, from - pos);
      const end = Math.min(text.length, to - pos);
      if (end > start) parts.push(text.slice(start, end));
      return;
    }

    if (node.type?.name === "latexFormula") {
      const text = getContentOptionInlineText(node);
      if (text) parts.push(text);
    }
  });

  return normalizeContent(parts.join(" "));
}

function getDefaultGroupName(text: string): string {
  const tokens = normalizeContent(text).match(/[A-Za-z0-9]+(?:['-][A-Za-z0-9]+)*|[\u4e00-\u9fa5]+/g) || [];
  if (tokens.length <= 6) return tokens.join(" ") || "内容组";
  return `${tokens.slice(0, 3).join(" ")}....${tokens.slice(-3).join(" ")}`;
}

function collectGroups(): ContentOptionBlockData[] {
  const map = new Map<string, ContentOptionBlockData>();
  const currentEditor = editor?.value;
  if (!currentEditor) return [];

  currentEditor.state.doc.descendants((node: any) => {
    node.marks?.forEach((mark: any) => {
      if (mark.type.name !== "contentOptionBlock") return;
      getContentOptionGroups(mark.attrs).forEach((group) => {
        if (!map.has(group._key)) map.set(group._key, group);
      });
    });
  });

  return Array.from(map.values());
}

function collectGroupKeys(): Set<string> {
  return new Set(collectGroups().map((group) => group._key));
}

function createGroupKey(): string {
  const used = collectGroupKeys();
  let key = Math.random().toString(36).substring(2, 10);
  while (used.has(key)) key = Math.random().toString(36).substring(2, 10);
  return key;
}

function collectUsedOptionIds(excludeKey?: string): Set<string> {
  const ids = new Set<string>();
  collectGroups().forEach((group) => {
    if (excludeKey && group._key === excludeKey) return;
    group.options.forEach((option) => ids.add(option.id));
  });
  return ids;
}

function nextOptionId(used: Set<string>): string {
  let max = 0;
  used.forEach((id) => {
    const match = /^copt-(\d+)$/.exec(id);
    if (match) max = Math.max(max, Number(match[1]));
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

function buildOptions(
  rangeContent: string,
  granularity: ContentOptionGranularity,
  oldOptions: ContentOptionItem[] = [],
  excludeKey?: string,
): ContentOptionItem[] {
  const parts = granularity === "word" ? splitWords(rangeContent) : splitSentences(rangeContent);
  const normalizedParts = parts.length ? parts : (rangeContent ? [rangeContent] : []);
  const used = collectUsedOptionIds(excludeKey);
  const consumedOldIds = new Set<string>();

  return normalizedParts.map((text) => {
    const reusable = oldOptions.find((option) => option.text === text && !consumedOldIds.has(option.id));
    if (reusable) consumedOldIds.add(reusable.id);

    const id = reusable?.id && !used.has(reusable.id) ? reusable.id : nextOptionId(used);
    used.add(id);
    return {
      id,
      text,
      is_right: Boolean(reusable?.is_right),
    };
  });
}

function getSelectionGroups(): ContentOptionBlockData[] {
  const currentEditor = editor?.value;
  if (!currentEditor) return [];

  const { state } = currentEditor;
  const { empty, from, to, $from } = state.selection;
  const map = new Map<string, ContentOptionBlockData>();
  const addMarks = (marks: any[]) => {
    marks.forEach((mark: any) => {
      if (mark.type.name !== "contentOptionBlock") return;
      getContentOptionGroups(mark.attrs).forEach((group) => {
        if (!map.has(group._key)) map.set(group._key, group);
      });
    });
  };

  if (empty) {
    addMarks(state.storedMarks || $from.marks());
  } else {
    state.doc.nodesBetween(from, to, (node: any) => addMarks(node.marks || []));
  }

  return Array.from(map.values());
}

function openModalForCreate(from: number, to: number, granularity: ContentOptionGranularity = "sentence") {
  const currentEditor = editor?.value;
  if (!currentEditor) return;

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
    styles: createDefaultContentOptionStyles(groupCount),
  };
  clearHoveredMarks();
}

function openModalForEdit(group: ContentOptionBlockData) {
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
    styles: data.styles,
  };
  clearHoveredMarks();
}

function handleButtonClick(granularity: ContentOptionGranularity = "sentence") {
  const currentEditor = editor?.value;
  if (!currentEditor) return;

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

function setGranularity(granularity: ContentOptionGranularity) {
  if (modal.value.granularity === granularity) return;
  modal.value.granularity = granularity;
  modal.value.options = buildOptions(modal.value.range_content, granularity, modal.value.options, modal.value._key);
  normalizeRightAnswers();
}

function setMode(mode: ContentOptionMode) {
  modal.value.mode = mode;
  normalizeRightAnswers();
}

function normalizeRightAnswers() {
  if (modal.value.mode !== "single") return;
  let firstRightFound = false;
  modal.value.options = modal.value.options.map((option) => {
    if (!option.is_right) return option;
    if (!firstRightFound) {
      firstRightFound = true;
      return option;
    }
    return { ...option, is_right: false };
  });
}

function toggleRight(id: string) {
  modal.value.options = modal.value.options.map((option) => {
    if (option.id !== id) {
      return modal.value.mode === "single" ? { ...option, is_right: false } : option;
    }
    return { ...option, is_right: !option.is_right };
  });
}

function currentDraft(): ContentOptionBlockData {
  return normalizeContentOptionBlock({
    _type: "contentOptionBlock",
    _key: modal.value._key,
    name: modal.value.name || getDefaultGroupName(modal.value.range_content),
    mode: modal.value.mode,
    granularity: modal.value.granularity,
    range_content: modal.value.range_content,
    options: modal.value.options,
    styles: modal.value.styles,
  });
}

function confirmOption() {
  const currentEditor = editor?.value;
  if (!currentEditor) return;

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
    currentEditor
      .chain()
      .focus()
      .setTextSelection({ from: modal.value.from, to: modal.value.to })
      .addContentOptionBlock(data)
      .run();
  }
  closeModal();
}

function removeGroup(_key: string) {
  const currentEditor = editor?.value;
  if (!currentEditor) return;
  currentEditor.commands.removeContentOptionBlock(_key);
  clearHoveredMarks();
}

function removeCurrentGroup() {
  if (!modal.value.editingKey) return;
  removeGroup(modal.value.editingKey);
  closeModal();
}

function closeModal() {
  modal.value.visible = false;
}

function parseGroupFromElement(el: HTMLElement): ContentOptionBlockData | null {
  const payload = el.getAttribute("data-content-option");
  if (!payload) return null;
  try {
    return normalizeContentOptionBlock(JSON.parse(payload));
  } catch {
    return null;
  }
}

function parseGroupsFromElement(el: HTMLElement): ContentOptionBlockData[] {
  const payloads = el.getAttribute("data-content-options");
  if (payloads) {
    try {
      const groups = JSON.parse(payloads);
      if (Array.isArray(groups)) {
        return groups.map((group) => normalizeContentOptionBlock(group));
      }
    } catch {
      // Fall back to the single-group payload below.
    }
  }

  const group = parseGroupFromElement(el);
  return group ? [group] : [];
}

function parseLineMetaFromElement(el: HTMLElement | null): Array<{ key: string; lane: number; lineSize: number }> {
  const payload = el?.closest?.("[data-content-option-lines]")?.getAttribute("data-content-option-lines");
  if (!payload) return [];
  try {
    const lines = JSON.parse(payload);
    if (!Array.isArray(lines)) return [];
    return lines
      .map((line: any) => ({
        key: String(line?.key || ""),
        lane: Number(line?.lane || 0),
        lineSize: Number(line?.lineSize || (line?.isRight ? 4 : 2)),
      }))
      .filter((line) => line.key);
  } catch {
    return [];
  }
}

function reorderGroupsByPointerLane(
  anchor: HTMLElement,
  groups: ContentOptionBlockData[],
  clientY?: number,
): ContentOptionBlockData[] {
  if (clientY === undefined || groups.length <= 1) return groups;

  const lineMeta = parseLineMetaFromElement(anchor);
  if (lineMeta.length <= 1) return groups;

  const groupByKey = new Map(groups.map((group) => [group._key, group]));
  const rects = Array.from(anchor.getClientRects()).filter((rect) => rect.width > 0 && rect.height > 0);
  if (!rects.length) return groups;

  let bestKey = "";
  let bestDistance = Number.POSITIVE_INFINITY;
  lineMeta.forEach((line) => {
    if (!groupByKey.has(line.key)) return;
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
  if (!selected) return groups;
  return [selected, ...groups.filter((group) => group._key !== selected._key)];
}

function collectGroupsNearDomTarget(target: EventTarget | null): ContentOptionBlockData[] {
  const currentEditor = editor?.value;
  const root = currentEditor?.view?.dom as HTMLElement | undefined;
  if (!currentEditor || !root || !target) return [];

  const node = target as Node;
  try {
    const pos = currentEditor.view.posAtDOM(
      node.nodeType === Node.TEXT_NODE ? node : (node.firstChild || node),
      0,
    );
    const groups = new Map<string, ContentOptionBlockData>();
    const addMarks = (marks: any[] = []) => {
      marks.forEach((mark: any) => {
        if (mark.type.name !== "contentOptionBlock") return;
        getContentOptionGroups(mark.attrs).forEach((group) => {
          groups.set(group._key, group);
        });
      });
    };

    const safeFrom = Math.max(0, pos - 1);
    const safeTo = Math.min(currentEditor.state.doc.content.size, pos + 1);
    currentEditor.state.doc.nodesBetween(safeFrom, safeTo, (docNode: any) => {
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

function findContentOptionTarget(target: EventTarget | null, clientY?: number) {
  const currentEditor = editor?.value;
  const root = currentEditor?.view?.dom as HTMLElement | undefined;
  if (!root || !target) return null;

  const node = target as Node;
  let el = node.nodeType === Node.TEXT_NODE ? node.parentElement : (node as HTMLElement);
  const anchor =
    (el?.closest?.('[data-content-option-key]') as HTMLElement | null) ||
    (el?.closest?.('[data-type="content-option-block"]') as HTMLElement | null);
  if (!anchor || !root.contains(anchor)) {
    const stateGroups = collectGroupsNearDomTarget(target);
    return stateGroups.length && el
      ? { anchor: el, groups: reorderGroupsByPointerLane(el, stateGroups, clientY) }
      : null;
  }

  const groups: ContentOptionBlockData[] = [];
  const seen = new Set<string>();
  const isLabelTarget = Boolean(anchor.closest?.("[data-content-option-label]"));
  el = anchor;
  while (el && root.contains(el)) {
    if (el.matches?.('[data-content-option-key], [data-type="content-option-block"]')) {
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

function hasActiveTextSelection(): boolean {
  const selection = window.getSelection();
  return Boolean(selection && !selection.isCollapsed && selection.toString());
}

function getGroupKeys(groups: ContentOptionBlockData[]): string {
  return groups.map((group) => group._key).filter(Boolean).sort().join("|");
}

function getHoverHost(): HTMLElement | null {
  const root = editor?.value?.view?.dom as HTMLElement | undefined;
  return (root?.closest(".WXE-editor-wrapper") as HTMLElement | null) || null;
}

function clearHoveredMarks() {
  if (!hoveredGroupKeys && !hoverStyleEl) return;

  getHoverHost()?.removeAttribute("data-wxe-content-option-hover-keys");
  hoverStyleEl?.remove();
  hoverStyleEl = null;
  hoveredGroupKeys = "";
}

function cssEscape(value: string) {
  if (typeof CSS !== "undefined" && typeof CSS.escape === "function") {
    return CSS.escape(value);
  }
  return value.replace(/["\\]/g, "\\$&");
}

function setHoveredMarks(groups: ContentOptionBlockData[]) {
  const host = getHoverHost();
  if (!host) return;

  const keys = groups.map((group) => group._key).filter(Boolean).sort();
  const nextKeys = getGroupKeys(groups);
  if (nextKeys === hoveredGroupKeys) return;

  if (!keys.length) {
    clearHoveredMarks();
    return;
  }

  host.setAttribute("data-wxe-content-option-hover-keys", nextKeys);

  const selectors = keys
    .map((key) => {
      const escaped = cssEscape(key);
      const group = groups.find((item) => item._key === key);
      const hoverBg = getContentOptionPalette(group?.styles).hoverBg;
      return [
        `[data-wxe-content-option-hover-keys] .ProseMirror [data-content-option-key="${escaped}"]`,
        `[data-wxe-content-option-hover-keys] .ProseMirror [data-content-option-keys~="${escaped}"]`,
        `[data-wxe-content-option-hover-keys] .ProseMirror .WXE-content-option-line[data-content-option-key="${escaped}"]:hover`,
        `[data-wxe-content-option-hover-keys] .ProseMirror .WXE-content-option-line[data-content-option-keys~="${escaped}"]:hover`,
      ].join(",\n") + ` { background-color: ${hoverBg} !important; }`;
    })
    .join("\n");

  if (!hoverStyleEl) {
    hoverStyleEl = document.createElement("style");
    hoverStyleEl.setAttribute("data-wxe-content-option-hover-style", "");
    document.head.appendChild(hoverStyleEl);
  }
  hoverStyleEl.textContent = selectors;
  hoveredGroupKeys = nextKeys;
}

function syncHoverFromEvent(event: MouseEvent) {
  const target = findContentOptionTarget(event.target, event.clientY);
  if (!target) {
    clearHoveredMarks();
    return;
  }
  setHoveredMarks(target.groups[0] ? [target.groups[0]] : target.groups);
}

function handleEditorMouseOver(event: MouseEvent) {
  syncHoverFromEvent(event);
}

function handleEditorMouseMove(event: MouseEvent) {
  syncHoverFromEvent(event);
}

function handleEditorClick(event: MouseEvent) {
  if (modal.value.visible) return;
  const rawTarget = event.target as HTMLElement | null;
  const removeTarget = rawTarget?.closest?.("[data-content-option-remove]") as HTMLElement | null;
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
  if (!target?.groups.length) return;
  const isLabelClick = Boolean(rawTarget?.closest?.("[data-content-option-label]"));
  if (!isLabelClick && hasActiveTextSelection()) return;

  event.preventDefault();
  event.stopPropagation();
  openModalForEdit(target.groups[0]);
}

function handleCreateRequest(event: Event) {
  const detail = (event as CustomEvent).detail || {};
  handleButtonClick(detail.granularity === "word" ? "word" : "sentence");
}

function installEditorListeners() {
  cleanupEditorListeners?.();
  const root = editor?.value?.view?.dom as HTMLElement | undefined;
  if (!root) return;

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
  () => editor?.value,
  () => installEditorListeners(),
);

onBeforeUnmount(() => {
  cleanupEditorListeners?.();
  window.removeEventListener("editor-content-option-create-requested", handleCreateRequest);
  clearHoveredMarks();
});
</script>

<style scoped lang="scss">
.WXE-content-option-overlay {
  position: fixed;
  inset: 0;
  z-index: 9999;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 24px;
  background: rgba(15, 23, 42, 0.42);
  backdrop-filter: blur(3px);
}

.WXE-content-option-modal {
  --line: #d9dee8;
  --line-strong: #aab4c5;
  --blue: #2563eb;
  --blue-soft: #dbeafe;
  --green: #15803d;
  --green-soft: #dcfce7;
  --green-line: #86efac;
  --gray-soft: #f1f5f9;
  --gray-line: #cbd5e1;
  --red: #dc2626;
  width: min(1040px, calc(100vw - 48px));
  max-height: calc(100vh - 48px);
  display: flex;
  flex-direction: column;
  overflow: hidden;
  background: #ffffff;
  border: 1px solid #dbe3ef;
  border-radius: 10px;
  box-shadow: 0 24px 70px rgba(15, 23, 42, 0.24);
}

.modal-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
  padding: 14px 20px;
  border-bottom: 1px solid #e2e8f0;

  h3 {
    margin: 0;
    color: #0f172a;
    font-size: 16px;
    line-height: 1.3;
  }

  p {
    max-width: 760px;
    margin: 6px 0 0;
    overflow: hidden;
    color: #64748b;
    font-size: 13px;
    line-height: 1.5;
    text-overflow: ellipsis;
    white-space: nowrap;
  }
}

.icon-close {
  width: 30px;
  height: 30px;
  border: 1px solid #dbe3ef;
  border-radius: 6px;
  background: #ffffff;
  color: #475569;
  cursor: pointer;
  font-size: 20px;
  line-height: 1;

  &:hover {
    background: #f8fafc;
  }
}

.modal-body {
  display: grid;
  grid-template-columns: 360px minmax(0, 1fr);
  min-height: 0;
  overflow: hidden;
}

.form-panel,
.preview-panel {
  min-width: 0;
  padding: 16px;
}

.form-panel {
  overflow: auto;
  border-right: 1px solid #e2e8f0;
}

.field {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-bottom: 16px;

  > span {
    color: #334155;
    font-size: 13px;
    font-weight: 700;
  }

  input,
  textarea {
    width: 100%;
    box-sizing: border-box;
    border: 1px solid #cbd5e1;
    border-radius: 7px;
    outline: none;
    background: #ffffff;
    color: #0f172a;
    font: inherit;
    font-size: 14px;
    transition: border-color 0.15s ease, box-shadow 0.15s ease;

    &:focus {
      border-color: #3b82f6;
      box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.14);
    }
  }

  input {
    height: 36px;
    padding: 0 10px;
  }

  textarea {
    resize: vertical;
    min-height: 76px;
    padding: 9px 10px;
    line-height: 1.5;
  }
}

.control-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
}

.field.compact {
  margin-bottom: 14px;
}

.segmented {
  display: grid;
  grid-template-columns: 1fr 1fr;
  padding: 3px;
  border: 1px solid #dbe3ef;
  border-radius: 8px;
  background: #f8fafc;

  button {
    height: 30px;
    border: 0;
    border-radius: 6px;
    background: transparent;
    color: #475569;
    cursor: pointer;
    font-size: 13px;
    font-weight: 700;

    &.active {
      background: #ffffff;
      color: #1d4ed8;
      box-shadow: 0 1px 4px rgba(15, 23, 42, 0.12);
    }
  }
}

.option-list-title {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 10px;

  span {
    color: #334155;
    font-size: 13px;
    font-weight: 800;
  }

  small {
    color: #64748b;
    font-size: 12px;
  }
}

.preview-title {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  margin-bottom: 10px;
}

.preview-title h3 {
  margin: 0;
  color: #202733;
  font-size: 15px;
  font-weight: 750;
}

.preview-badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: 24px;
  padding: 2px 8px;
  border-radius: 6px;
  font-size: 12px;
  font-weight: 700;
  white-space: nowrap;
}

.preview-badge.blue {
  background: var(--blue-soft);
  color: #1d4ed8;
}

.option-rows {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.option-row {
  display: grid;
  grid-template-columns: 72px minmax(0, 1fr) 54px;
  align-items: center;
  gap: 10px;
  min-height: 38px;
  padding: 8px;
  border: 1px solid #dbe3ef;
  border-radius: 7px;
  background: #f8fafc;

  &.right {
    border-color: #86efac;
    background: #f0fdf4;
  }
}

.option-id {
  color: #64748b;
  font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
  font-size: 12px;
  font-weight: 800;
}

.option-text {
  min-width: 0;
  overflow: hidden;
  color: #1e293b;
  font-size: 13px;
  line-height: 1.45;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.right-toggle {
  height: 28px;
  border: 1px solid #cbd5e1;
  border-radius: 6px;
  background: #ffffff;
  color: #475569;
  cursor: pointer;
  font-size: 12px;
  font-weight: 800;

  &.active {
    border-color: #22c55e;
    background: #dcfce7;
    color: #166534;
  }
}

.empty-options {
  padding: 18px;
  border: 1px dashed #cbd5e1;
  border-radius: 8px;
  color: #64748b;
  text-align: center;
}

.preview-panel {
  overflow: auto;
  background: #ffffff;
}

.preview-range {
  max-height: 92px;
  margin-bottom: 12px;
  overflow: auto;
  padding: 10px;
  border: 1px solid var(--line);
  border-radius: 7px;
  background: #fbfcfe;
  color: #475569;
  font-size: 13px;
  line-height: 1.6;
  white-space: pre-wrap;
}

.preview-box {
  min-height: 330px;
  max-height: 54vh;
  overflow: auto;
  padding: 14px;
  border: 1px solid var(--line);
  border-radius: 8px;
  background: #ffffff;
  font-size: 13px;
  line-height: 1.9;
  overflow-wrap: anywhere;
  white-space: normal;
}

.preview-chip {
  display: inline;
  margin: 0 2px;
  padding: 3px 8px 3px 30px;
  border: 1px solid var(--gray-line);
  border-radius: 6px;
  background: var(--gray-soft);
  color: #475569;
  cursor: pointer;
  font-size: 13px;
  box-decoration-break: clone;
  -webkit-box-decoration-break: clone;
  transition: border-color 0.14s, background 0.14s, color 0.14s;
}

.preview-chip::before {
  content: attr(data-id);
  display: inline-flex;
  min-width: 56px;
  height: 20px;
  align-items: center;
  justify-content: center;
  margin: 0 7px 0 -24px;
  padding: 0 5px;
  border-radius: 5px;
  background: #e2e8f0;
  color: #475569;
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 11px;
  line-height: 20px;
  vertical-align: 1px;
  user-select: none;
}

.preview-chip:hover {
  border-color: var(--line-strong);
  background: #e8edf5;
}

.preview-chip.is-right {
  border-color: var(--green-line);
  background: var(--green-soft);
  color: #166534;
  font-weight: 650;
}

.preview-chip.is-right::before {
  background: var(--green);
  color: #ffffff;
}

.preview-empty {
  color: var(--red);
}

.modal-footer {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
  padding: 14px 20px;
  border-top: 1px solid #e2e8f0;
}

.ghost-btn,
.primary-btn,
.danger-btn {
  height: 34px;
  padding: 0 14px;
  border-radius: 7px;
  cursor: pointer;
  font-size: 13px;
  font-weight: 800;
}

.ghost-btn {
  border: 1px solid #cbd5e1;
  background: #ffffff;
  color: #475569;
}

.primary-btn {
  border: 1px solid #1d4ed8;
  background: #2563eb;
  color: #ffffff;
}

.danger-btn {
  margin-right: auto;
  border: 1px solid #fecaca;
  background: #fef2f2;
  color: #dc2626;
}

@media (max-width: 760px) {
  .WXE-content-option-overlay {
    padding: 12px;
  }

  .WXE-content-option-modal {
    width: calc(100vw - 24px);
  }

  .modal-body {
    grid-template-columns: 1fr;
  }

  .form-panel {
    border-right: 0;
    border-bottom: 1px solid #e2e8f0;
  }

  .control-row {
    grid-template-columns: 1fr;
  }
}
</style>
