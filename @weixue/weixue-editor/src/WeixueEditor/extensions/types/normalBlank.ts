import { Node, mergeAttributes } from "@tiptap/core";
import { VueNodeViewRenderer } from "@tiptap/vue-3";
import { NodeSelection } from "@tiptap/pm/state";
import NormalBlankNode from "../../nodes/NormalBlankNode.vue";
import { registerTransformer } from "../../utils/transformerRegistry";

export interface NormalBlankClickPayload {
  type: "normalBlank";
  id: string;
  variant?: "example";
  text?: string;
}

export interface NormalBlankExtensionOptions {
  onNormalBlankClick?: (payload: NormalBlankClickPayload) => void;
  getNormalBlankStartIndex?: () => number;
  getNormalBlankSequenceRevision?: () => number;
}

export const NormalBlank = Node.create<NormalBlankExtensionOptions>({
  name: "normalBlank",
  inline: true,
  group: "inline",
  atom: true,
  draggable: false,

  addOptions() {
    return {
      onNormalBlankClick: undefined,
      getNormalBlankStartIndex: undefined,
      getNormalBlankSequenceRevision: undefined,
    };
  },

  addAttributes() {
    return {
      id: { default: null },
      variant: { default: null },
      text: { default: null },
    };
  },

  parseHTML() {
    return [
      {
        tag: 'span[data-type="normal-blank"]',
        getAttrs: (node) => ({
          id: (node as HTMLElement).getAttribute("data-id") || null,
          variant: (node as HTMLElement).getAttribute("data-variant") || null,
          text: (node as HTMLElement).getAttribute("data-text") || null,
        }),
      },
    ];
  },

  renderHTML({ HTMLAttributes }) {
    return [
      "span",
      mergeAttributes(HTMLAttributes, {
        "data-type": "normal-blank",
        "data-id": HTMLAttributes.id || "",
        "data-variant": HTMLAttributes.variant || undefined,
        "data-text": HTMLAttributes.text || undefined,
      }),
    ];
  },

  addNodeView() {
    return VueNodeViewRenderer(NormalBlankNode);
  },

  addCommands() {
    return {
      insertNormalBlank:
        (id: string) =>
        ({ chain }: any) =>
          chain().insertContent({ type: this.name, attrs: { id } }).run(),
      markExampleBlank:
        (id: string, text?: string) =>
        ({ state, chain }: any) => {
          const { from, to, empty } = state.selection;
          const selectedText = (text ?? state.doc.textBetween(from, to, " ")).replace(/\u00A0/g, " ").trim();

          if (empty || !selectedText) return false;

          return chain()
            .focus()
            .insertContentAt({ from, to }, {
              type: this.name,
              attrs: { id, variant: "example", text: selectedText },
            })
            .run();
        },
      restoreExampleBlank:
        (pos: number) =>
        ({ state, chain }: any) => {
          const node = state.doc.nodeAt(pos);
          if (!node || node.type.name !== this.name || node.attrs.variant !== "example") return false;

          return chain()
            .focus()
            .insertContentAt(
              { from: pos, to: pos + node.nodeSize },
              node.attrs.text || "",
            )
            .run();
        },
    };
  },

  addKeyboardShortcuts() {
    const restoreExampleBlank = (direction: "before" | "after") => ({ editor }: any) => {
      const { state } = editor;
      const { selection } = state;

      if (selection instanceof NodeSelection && selection.node.type.name === this.name && selection.node.attrs.variant === "example") {
        return editor
          .chain()
          .focus()
          .insertContentAt(
            { from: selection.from, to: selection.to },
            selection.node.attrs.text || "",
          )
          .run();
      }

      if (!selection.empty) return false;

      const pos = direction === "before" ? selection.$from.pos - 1 : selection.$from.pos;
      const node = direction === "before" ? selection.$from.nodeBefore : selection.$from.nodeAfter;
      if (!node || node.type.name !== this.name || node.attrs.variant !== "example") return false;

      return editor.commands.restoreExampleBlank(pos);
    };

    return {
      Backspace: restoreExampleBlank("before"),
      Delete: restoreExampleBlank("after"),
    };
  },
});

registerTransformer("normalBlank", {
  toTiptap: (child) => ({
    type: "normalBlank",
    attrs: {
      id: child.id,
      variant: child.variant || null,
      text: child.text || null,
    },
  }),
  toPortableText: (node) => {
    if (node.attrs?.variant === "example") {
      return {
        _type: "normalBlank",
        variant: "example",
        id: node.attrs?.id,
        text: node.attrs?.text || "",
      };
    }

    return {
      _type: "normalBlank",
      id: node.attrs?.id,
    };
  },
});
