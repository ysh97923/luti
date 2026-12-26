import { Node, mergeAttributes } from "@tiptap/core";
import { VueNodeViewRenderer } from "@tiptap/vue-3";
import DropdownBlankNode from "../../nodes/DropdownBlankNode.vue";
import { registerTransformer } from "../../utils/transformerRegistry";

export interface DropdownBlankOption {
  id: string;
  text: string;
  is_right: boolean;
}

export type DropdownBlanks = Record<string, DropdownBlankOption[]>;

export interface DropdownBlankClickPayload {
  type: "dropdownBlank";
  id: string;
  data: DropdownBlankOption[] | null;
}

export interface DropdownBlankExtensionOptions {
  getDropdownBlanks?: () => DropdownBlanks;
  onDropdownBlankClick?: (payload: DropdownBlankClickPayload) => void;
}

export function hasDropdownBlankNode(doc: any): boolean {
  let found = false;

  doc?.descendants?.((node: any) => {
    if (node?.type?.name === "dropdownBlank") {
      found = true;
      return false;
    }
    return undefined;
  });

  return found;
}

export function editorHasDropdownBlank(editor: any): boolean {
  return hasDropdownBlankNode(editor?.state?.doc);
}

export const DropdownBlank = Node.create<DropdownBlankExtensionOptions>({
  name: "dropdownBlank",
  inline: true,
  group: "inline",
  atom: true,
  draggable: false,

  addOptions() {
    return {
      getDropdownBlanks: () => ({}),
      onDropdownBlankClick: undefined,
    };
  },

  addAttributes() {
    return {
      id: { default: null },
    };
  },

  parseHTML() {
    return [
      {
        tag: 'span[data-type="dropdown-blank"]',
        getAttrs: (node) => ({
          id: (node as HTMLElement).getAttribute("data-id") || null,
        }),
      },
    ];
  },

  renderHTML({ HTMLAttributes }) {
    return [
      "span",
      mergeAttributes(HTMLAttributes, {
        "data-type": "dropdown-blank",
        "data-id": HTMLAttributes.id || "",
      }),
    ];
  },

  addNodeView() {
    return VueNodeViewRenderer(DropdownBlankNode);
  },

  addCommands() {
    return {
      insertDropdownBlank:
        (id: string) =>
        ({ chain }: any) =>
          chain().insertContent({ type: this.name, attrs: { id } }).run(),
    };
  },
});

registerTransformer("dropdownBlank", {
  toTiptap: (child) => ({
    type: "dropdownBlank",
    attrs: { id: child.id },
  }),
  toPortableText: (node) => ({
    _type: "dropdownBlank",
    id: node.attrs?.id,
  }),
});
