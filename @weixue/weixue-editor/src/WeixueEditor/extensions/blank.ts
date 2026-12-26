import { Node, mergeAttributes } from "@tiptap/core";
import { VueNodeViewRenderer } from "@tiptap/vue-3";
import BlankNode from "../nodes/BlankNode.vue";

export const Blank = Node.create({
  name: "blank",
  inline: true,
  group: "inline",
  atom: true,
  draggable: true,

  addAttributes() {
    return {
      id: { default: null },
      mark: { default: [] }, // 🚀 核心：存储切片数组
      original: { default: "" },
    };
  },

  parseHTML() {
    return [
      {
        tag: 'span[data-type="blank"]',
        getAttrs: (node) => {
          const el = node as HTMLElement;
          return {
            id: el.getAttribute("data-id") || null,
            mark: el.getAttribute("data-mark")
              ? JSON.parse(el.getAttribute("data-mark")!)
              : [],
            original: el.getAttribute("data-original") || "",
          };
        },
      },
    ];
  },

  renderHTML({ HTMLAttributes }) {
    const { id, mark, original, ...restAttrs } = HTMLAttributes;
    return [
      "span",
      mergeAttributes(restAttrs, {
        "data-type": "blank",
        "data-id": id || "",
        "data-mark": Array.isArray(mark) ? JSON.stringify(mark) : "[]",
        "data-original": original || "",
      }),
    ];
  },

  addNodeView() {
    return VueNodeViewRenderer(BlankNode);
  },

  addCommands() {
    return {
      insertBlank:
        (options: { id: string; mark: any[]; original: string }) =>
        ({ chain }) => {
          return chain()
            .insertContent({ type: this.name, attrs: options })
            .run();
        },
      updateBlank:
        (options: { id: string; mark: any[]; original: string }) =>
        ({ tr, state, dispatch }) => {
          let found = false;
          state.doc.nodesBetween(
            0,
            state.doc.content.size,
            (node: any, pos: number) => {
              if (found) return;
              if (node.type.name === "blank" && node.attrs.id === options.id) {
                if (dispatch) {
                  tr.setNodeMarkup(pos, undefined, {
                    ...node.attrs,
                    mark: options.mark,
                    original: options.original,
                  });
                }
                found = true;
              }
            }
          );
          return found;
        },
    };
  },
});
