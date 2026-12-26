import { computed, ref, toValue, watch } from "vue";
import type { MaybeRefOrGetter, Ref, WritableComputedRef } from "vue";
import type { JSONContent } from "@tiptap/core";
import type { EditorState } from "@tiptap/pm/state";

/** 兜底缓存 key：未传 editorId 的编辑器实例共用这一份状态 */
const DEFAULT_STORAGE_KEY = "weixue-editor:plain-text-paste";
/** 特殊标识前缀：传入 editorId 时，缓存 key 为 `${STORAGE_KEY_PREFIX}:${editorId}` */
const STORAGE_KEY_PREFIX = "weixue-editor:plain-text-paste";

function getPlainTextPasteStorageKey(editorId?: string | null): string {
  const normalized = (editorId || "").trim();
  return normalized ? `${STORAGE_KEY_PREFIX}:${normalized}` : DEFAULT_STORAGE_KEY;
}

function getStorage(): Storage | null {
  try {
    if (typeof window === "undefined" || !window.localStorage) return null;
    return window.localStorage;
  } catch {
    // 隐私模式 / 禁用 storage 的场景直接降级为未持久化
    return null;
  }
}

function readStoredValue(storageKey: string): boolean {
  const storage = getStorage();
  if (!storage) return false;

  try {
    return storage.getItem(storageKey) === "true";
  } catch {
    return false;
  }
}

function persist(storageKey: string, value: boolean) {
  const storage = getStorage();
  if (!storage) return;

  try {
    storage.setItem(storageKey, String(value));
  } catch {
    // 写入失败不影响当前会话内的状态
  }
}

interface PlainTextPasteStore {
  enabled: Ref<boolean>;
  setEnabled(value: boolean): void;
}

// 同一个缓存 key 只保留一份状态：相同 editorId 的多个实例依然保持同步
const storeMap = new Map<string, PlainTextPasteStore>();

function getStore(storageKey: string): PlainTextPasteStore {
  const existing = storeMap.get(storageKey);
  if (existing) return existing;

  const enabled = ref(readStoredValue(storageKey));
  // 兜底：即使外部直接改 ref.value 也能落盘
  watch(enabled, (value) => persist(storageKey, value));

  const store: PlainTextPasteStore = {
    enabled,
    setEnabled(value: boolean) {
      const next = Boolean(value);
      enabled.value = next;
      // 同步写盘，避免用户切完开关立刻关闭页面时丢失状态
      persist(storageKey, next);
    },
  };
  storeMap.set(storageKey, store);
  return store;
}

/**
 * 无格式粘贴开关状态（写回 localStorage 做长久缓存）。
 *
 * - 传入 editorId：该编辑器实例独立开关，缓存 key = 特殊标识 + editorId（`weixue-editor:plain-text-paste:<editorId>`）。
 * - 不传 editorId：回退到兜底缓存 key（`weixue-editor:plain-text-paste`），多个编辑器实例共用同一状态。
 */
export function usePlainTextPasteEnabled(
  editorId?: MaybeRefOrGetter<string | undefined | null>,
): WritableComputedRef<boolean> {
  return computed({
    get: () => getStore(getPlainTextPasteStorageKey(toValue(editorId))).enabled.value,
    set: (value: boolean) =>
      getStore(getPlainTextPasteStorageKey(toValue(editorId))).setEnabled(value),
  });
}

/** 兼容旧用法：不带 editorId 的共享状态（兜底缓存 key） */
export const plainTextPasteEnabled: Ref<boolean> = getStore(DEFAULT_STORAGE_KEY).enabled;

export function setPlainTextPasteEnabled(value: boolean) {
  getStore(DEFAULT_STORAGE_KEY).setEnabled(value);
}

/**
 * 判断多行纯文本能否在当前选区拆成多个段落。
 *
 * 只有「光标位于普通段落内部」时才拆块。标题、代码块这类行内文本块如果被
 * paragraph 数组替换，ProseMirror 会把它们劈成两个节点：

 * - `<h1>标题</h1>` + 两行 → 变成两个 heading 夹两个 paragraph
 * - `<pre>代码</pre>` + 两行 → 代码块被拆开，代码彻底失去 codeBlock 语义
 */
export function canInsertParagraphBlocks(state: EditorState): boolean {
  const paragraphType = state.schema.nodes.paragraph;
  if (!paragraphType) return false;

  const $from = state.selection.$from;
  // NodeSelection 等场景下 parent 不是文本块，此时交给 ProseMirror 自行包裹
  if (!$from.parent.isTextblock || $from.parent.type !== paragraphType) return false;

  const container = $from.depth > 0 ? $from.node($from.depth - 1) : null;
  if (!container) return false;

  return Boolean(container.type.contentMatch.matchType(paragraphType));
}

/**
 * 把剪贴板纯文本转成可直接插入的 Tiptap JSON。
 * - allowBlocks 为 false 或单行：返回单个文本节点，走 insertText，换行原样保留。
 * - allowBlocks 为 true 且多行：按行拆成段落，空行保留为空白段落。
 */
export function createPlainTextPasteContent(
  text: string,
  options: { allowBlocks?: boolean } = {},
): JSONContent[] {
  const normalized = (text || "")
    .replace(/\r\n?/g, "\n")
    .replace(/^\n+/, "")
    .replace(/\n+$/, "");

  if (!normalized) return [];

  if (!options.allowBlocks) {
    return [{ type: "text", text: normalized }];
  }

  const lines = normalized.replace(/\n{3,}/g, "\n\n").split("\n");
  if (lines.length === 1) {
    return [{ type: "text", text: lines[0] }];
  }

  return lines.map((line) => ({
    type: "paragraph",
    content: line ? [{ type: "text", text: line }] : [],
  }));
}
