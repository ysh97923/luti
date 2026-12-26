import { Mark, Node, mergeAttributes } from "@tiptap/core";

function safeRawValue(value: unknown): unknown {
  if (typeof value !== "string") return value ?? null;
  try {
    return JSON.parse(value);
  } catch {
    return value;
  }
}

const commonAttributes = {
  portableType: { default: "unknown" },
  rawValue: { default: null },
};

export const UnsupportedBlock = Node.create({
  name: "unsupportedBlock",
  group: "block",
  atom: true,
  selectable: true,
  draggable: false,
  addAttributes: () => commonAttributes,
  parseHTML() {
    return [{
      tag: 'div[data-type="wxe-unsupported-block"]',
      getAttrs: (element) => ({
        portableType: (element as HTMLElement).dataset.portableType || "unknown",
        rawValue: safeRawValue((element as HTMLElement).dataset.rawValue),
      }),
    }];
  },
  renderHTML({ HTMLAttributes }) {
    return ["div", mergeAttributes({
      "data-type": "wxe-unsupported-block",
      "data-portable-type": HTMLAttributes.portableType || "unknown",
      class: "WXE-unsupported-content WXE-unsupported-block",
      contenteditable: "false",
    }), `缺少内容插件：${String(HTMLAttributes.portableType || "unknown")}`];
  },
});

export const UnsupportedInline = Node.create({
  name: "unsupportedInline",
  inline: true,
  group: "inline",
  atom: true,
  selectable: true,
  draggable: false,
  addAttributes: () => commonAttributes,
  parseHTML() {
    return [{
      tag: 'span[data-type="wxe-unsupported-inline"]',
      getAttrs: (element) => ({
        portableType: (element as HTMLElement).dataset.portableType || "unknown",
        rawValue: safeRawValue((element as HTMLElement).dataset.rawValue),
      }),
    }];
  },
  renderHTML({ HTMLAttributes }) {
    return ["span", mergeAttributes({
      "data-type": "wxe-unsupported-inline",
      "data-portable-type": HTMLAttributes.portableType || "unknown",
      class: "WXE-unsupported-content WXE-unsupported-inline",
      contenteditable: "false",
    }), `缺少插件：${String(HTMLAttributes.portableType || "unknown")}`];
  },
});

export const UnsupportedMark = Mark.create({
  name: "unsupportedMark",
  inclusive: true,
  addAttributes() {
    return {
      markKey: { default: null },
      portableType: { default: "unknown" },
      rawValue: { default: null },
    };
  },
  parseHTML() {
    return [{
      tag: 'span[data-type="wxe-unsupported-mark"]',
      getAttrs: (element) => ({
        markKey: (element as HTMLElement).dataset.markKey || null,
        portableType: (element as HTMLElement).dataset.portableType || "unknown",
        rawValue: safeRawValue((element as HTMLElement).dataset.rawValue),
      }),
    }];
  },
  renderHTML({ HTMLAttributes }) {
    return ["span", mergeAttributes({
      "data-type": "wxe-unsupported-mark",
      "data-mark-key": HTMLAttributes.markKey || "",
      "data-portable-type": HTMLAttributes.portableType || "unknown",
      class: "WXE-unsupported-mark",
    }), 0];
  },
});

export const UnsupportedContentExtensions = [UnsupportedBlock, UnsupportedInline, UnsupportedMark];

