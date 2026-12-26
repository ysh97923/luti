import { Node, mergeAttributes } from "@tiptap/core";
import { VueNodeViewRenderer } from "@tiptap/vue-3";
import LatexFormulaNode from "../../nodes/LatexFormulaNode.vue";
import { registerTransformer } from "../../utils/transformerRegistry";

export const LatexFormula = Node.create({
  name: "latexFormula",
  inline: true,
  group: "inline",
  atom: true,
  selectable: true,
  draggable: true,

  addAttributes() {
    return {
      _key: { default: null },
      latex: { default: "" },
      displayMode: { default: "inline" },
      subject: { default: "math" },
      title: { default: "" },
      source: { default: "manual" },
      styles: { default: {} },
    };
  },

  parseHTML() {
    return [
      {
        tag: 'span[data-type="latexFormula"]',
        getAttrs: (node) => {
          const el = node as HTMLElement;
          const stylesAttr = el.getAttribute("data-styles");
          let styles = {};
          if (stylesAttr) {
            try {
              styles = JSON.parse(stylesAttr);
            } catch (error) {
              styles = {};
            }
          }
          return {
            _key: el.getAttribute("data-key"),
            latex: el.getAttribute("data-latex") || "",
            displayMode: el.getAttribute("data-display-mode") || "inline",
            subject: el.getAttribute("data-subject") || "math",
            title: el.getAttribute("data-title") || "",
            source: el.getAttribute("data-source") || "manual",
            styles,
          };
        },
      },
    ];
  },

  renderHTML({ HTMLAttributes }) {
    const { _key, latex, displayMode, subject, title, source, styles, ...restAttrs } = HTMLAttributes;
    return [
      "span",
      mergeAttributes(restAttrs, {
        "data-type": "latexFormula",
        "data-key": _key || "",
        "data-latex": latex || "",
        "data-display-mode": displayMode || "inline",
        "data-subject": subject || "math",
        "data-title": title || "",
        "data-source": source || "manual",
        "data-styles": JSON.stringify(styles || {}),
      }),
    ];
  },

  addNodeView() {
    return VueNodeViewRenderer(LatexFormulaNode);
  },

  addCommands() {
    return {
      insertLatexFormula:
        (attrs: any) =>
        ({ chain }: any) => {
          return chain().insertContent({ type: this.name, attrs }).run();
        },
    } as any;
  },
});

registerTransformer("latexFormula", {
  toTiptap: (child) => ({
    type: "latexFormula",
    attrs: {
      _key: child._key,
      latex: child.latex || "",
      displayMode: child.displayMode || "inline",
      subject: child.subject || "math",
      title: child.title || "",
      source: child.source || "manual",
      styles: child.styles || {},
    },
  }),
  toPortableText: (node) => ({
    _type: "latexFormula",
    latex: node.attrs?.latex || "",
    displayMode: node.attrs?.displayMode || "inline",
    subject: node.attrs?.subject || "math",
    title: node.attrs?.title || "",
    source: node.attrs?.source || "manual",
    styles: node.attrs?.styles || {},
  }),
});
