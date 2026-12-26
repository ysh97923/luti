import { Extension, type Editor, type JSONContent } from "@tiptap/core";
import { NodeSelection, Plugin, PluginKey, TextSelection } from "@tiptap/pm/state";
import type { EditorSelectionHandle, ToolbarInsertOptions } from "./types";

interface StoredSelection {
  from: number;
  to: number;
  kind: "node" | "text";
  valid: boolean;
}

type AnchorMeta =
  | { type: "capture"; id: string; selection: StoredSelection }
  | { type: "release"; id: string }
  | { type: "clear" };

function createId(): string {
  return `selection-${Math.random().toString(36).slice(2, 10)}`;
}

export class SelectionAnchorManager {
  readonly editorId: string;
  readonly pluginKey: PluginKey<Map<string, StoredSelection>>;
  readonly extension: Extension;

  constructor(editorId = `editor-${Math.random().toString(36).slice(2, 10)}`) {
    this.editorId = editorId;
    this.pluginKey = new PluginKey(`weixueSelectionAnchor:${editorId}`);
    const pluginKey = this.pluginKey;

    this.extension = Extension.create({
      name: `weixueSelectionAnchor_${editorId.replace(/[^a-z0-9_]/gi, "_")}`,
      addProseMirrorPlugins() {
        return [new Plugin<Map<string, StoredSelection>>({
          key: pluginKey,
          state: {
            init: () => new Map(),
            apply(transaction, previous) {
              const next = new Map<string, StoredSelection>();
              previous.forEach((stored, id) => {
                if (!stored.valid) {
                  next.set(id, stored);
                  return;
                }
                const isRange = stored.to > stored.from;
                // 范围两端向选区内部映射：前方 transaction 会平移锚点，只有原范围
                // 的两端都被删除时才失效。折叠光标始终映射到可解析的位置。
                const fromResult = transaction.mapping.mapResult(stored.from, 1);
                const toResult = transaction.mapping.mapResult(stored.to, isRange ? -1 : 1);
                const deleted = isRange && fromResult.deleted && toResult.deleted;
                next.set(id, {
                  ...stored,
                  from: fromResult.pos,
                  to: Math.max(fromResult.pos, toResult.pos),
                  valid: !deleted,
                });
              });

              const meta = transaction.getMeta(pluginKey) as AnchorMeta | undefined;
              if (meta?.type === "capture") next.set(meta.id, meta.selection);
              if (meta?.type === "release") next.delete(meta.id);
              if (meta?.type === "clear") next.clear();
              return next;
            },
          },
        })];
      },
    });
  }

  capture(editor: Editor | null): EditorSelectionHandle | null {
    if (!editor || (editor as any).isDestroyed) return null;
    const id = createId();
    const selection = editor.state.selection;
    editor.view.dispatch(editor.state.tr.setMeta(this.pluginKey, {
      type: "capture",
      id,
      selection: {
        from: selection.from,
        to: selection.to,
        kind: selection instanceof NodeSelection ? "node" : "text",
        valid: true,
      },
    } satisfies AnchorMeta));
    return Object.freeze({ id, editorId: this.editorId });
  }

  resolve(editor: Editor | null, handle: EditorSelectionHandle): StoredSelection | null {
    if (!editor || (editor as any).isDestroyed || handle.editorId !== this.editorId) return null;
    const stored = this.pluginKey.getState(editor.state)?.get(handle.id);
    if (!stored?.valid) return null;
    const max = editor.state.doc.content.size;
    if (stored.from < 0 || stored.to < stored.from || stored.to > max) return null;
    return stored;
  }

  restore(editor: Editor | null, handle: EditorSelectionHandle): boolean {
    const stored = this.resolve(editor, handle);
    if (!editor || !stored) return false;
    try {
      const selection = stored.kind === "node" && stored.from < editor.state.doc.content.size
        ? NodeSelection.create(editor.state.doc, stored.from)
        : TextSelection.create(editor.state.doc, stored.from, stored.to);
      editor.view.dispatch(editor.state.tr.setSelection(selection).scrollIntoView());
      return true;
    } catch {
      return false;
    }
  }

  release(editor: Editor | null, handle: EditorSelectionHandle): void {
    if (!editor || (editor as any).isDestroyed || handle.editorId !== this.editorId) return;
    editor.view.dispatch(editor.state.tr.setMeta(this.pluginKey, { type: "release", id: handle.id } satisfies AnchorMeta));
  }

  clear(editor: Editor | null): void {
    if (!editor || (editor as any).isDestroyed) return;
    editor.view.dispatch(editor.state.tr.setMeta(this.pluginKey, { type: "clear" } satisfies AnchorMeta));
  }

  insertContent(
    editor: Editor | null,
    content: JSONContent | JSONContent[],
    options: ToolbarInsertOptions = {},
  ): boolean {
    if (!editor || (editor as any).isDestroyed) return false;
    const stored = options.selection ? this.resolve(editor, options.selection) : null;
    if (options.selection && !stored) return false;

    const chain: any = editor.chain();
    if (options.focus !== false) chain.focus();
    if (stored) chain.insertContentAt({ from: stored.from, to: stored.to }, content);
    else chain.insertContent(content);
    const applied = chain.run();
    if (applied && options.selection) this.release(editor, options.selection);
    return applied;
  }
}
