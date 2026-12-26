import type { JSONContent } from "@tiptap/core";
import { Extension } from "@tiptap/core";
import { Plugin, PluginKey } from "@tiptap/pm/state";
import { portableTextToTiptap, tiptapToPortableText } from "../utils/transformer";
import { closeHistory } from "@tiptap/pm/history";
import { repairFreeLayoutPaste } from '../freeLayout/paste';
import { repairPluginPastedReferences } from "../plugin/hooks";
import { regeneratePastedContentIdentities } from "../utils/pastedContentIdentity";
import type { PortableTextContent } from "../utils/types";
import type { PluginHost } from "../plugin/PluginHost";
import { CORE_PLUGIN_ID } from "../plugin/corePlugin";
import { runPluginClipboardHandlers } from "../plugin/hooks";

const MIME_PORTABLE_TEXT = "application/x-weixue-editor-portable-text";
const MIME_PORTABLE_TEXT_LEGACY = "text/x-weixue-editor-portable-text";
const HTML_PAYLOAD_ATTR = "data-weixue-editor-portable-text";

interface PortableTextClipboardPayload {
  version: 1;
  content: PortableTextContent;
}

function isTableishNode(node: any): boolean {
  return ["table", "tableRow", "tableCell", "tableHeader"].includes(node?.type);
}

function containsTableNode(value: any): boolean {
  if (!value) return false;
  if (Array.isArray(value)) return value.some(containsTableNode);
  if (isTableishNode(value)) return true;
  return containsTableNode(value.content);
}

function containsFreeLayoutNode(value: any): boolean {
  if (Array.isArray(value)) return value.some(containsFreeLayoutNode);
  if (!value) return false;
  return (
    ['freeLayoutContainer', 'freeLayoutImage'].includes(value.type || value._type) ||
    ['content', 'children', 'columns', 'rows'].some((key) => containsFreeLayoutNode(value[key]))
  );
}

function normalizeClipboardContent(content: any[]): JSONContent[] {
  if (!Array.isArray(content) || !content.length) return [];

  if (content.every((node) => node?.type === "tableRow")) {
    return [{ type: "table", content }];
  }

  if (content.every((node) => node?.type === "tableCell" || node?.type === "tableHeader")) {
    return [{ type: "table", content: [{ type: "tableRow", content }] }];
  }

  return content;
}

function sliceToPortableText(slice: any, host?: PluginHost): PortableTextContent {
  const content = normalizeClipboardContent(slice?.content?.toJSON?.() || []);
  const hasExternalPlugins = host?.pluginIds.some((id) => id !== CORE_PLUGIN_ID);
  if (!containsTableNode(content) && !hasExternalPlugins && !containsFreeLayoutNode(content)) return [];

  const portableText = tiptapToPortableText({
    type: "doc",
    content,
  }, { host });
  const transformed = host
    ? runPluginClipboardHandlers(host, portableText, "serialize")
    : portableText;
  return Array.isArray(transformed) ? transformed as PortableTextContent : portableText;
}

function createPayload(content: PortableTextContent): string {
  return JSON.stringify({
    version: 1,
    content,
  } satisfies PortableTextClipboardPayload);
}

function parsePayload(raw: string): PortableTextContent | null {
  if (!raw) return null;

  try {
    const payload = JSON.parse(raw) as PortableTextClipboardPayload | PortableTextContent;
    if (Array.isArray(payload)) return payload;
    if (payload?.version === 1 && Array.isArray(payload.content)) return payload.content;
  } catch {
    return null;
  }

  return null;
}

function appendHtmlPayload(html: string, payload: string): string {
  try {
    const template = document.createElement("template");
    template.innerHTML = html;
    const target = template.content.firstElementChild;

    if (target) {
      target.setAttribute(HTML_PAYLOAD_ATTR, encodeURIComponent(payload));
      return template.innerHTML;
    }
  } catch {
    // Keep the normal clipboard HTML if DOM parsing is not available.
  }

  return html;
}

function extractPayloadFromHtml(html: string): PortableTextContent | null {
  if (!html || !html.includes(HTML_PAYLOAD_ATTR)) return null;

  try {
    const doc = new DOMParser().parseFromString(html, "text/html");
    const encoded = doc.querySelector(`[${HTML_PAYLOAD_ATTR}]`)?.getAttribute(HTML_PAYLOAD_ATTR);
    return encoded ? parsePayload(decodeURIComponent(encoded)) : null;
  } catch {
    return null;
  }
}

function readClipboardPayload(data: DataTransfer | null): PortableTextContent | null {
  if (!data) return null;

  return (
    parsePayload(data.getData(MIME_PORTABLE_TEXT)) ||
    parsePayload(data.getData(MIME_PORTABLE_TEXT_LEGACY)) ||
    extractPayloadFromHtml(data.getData("text/html"))
  );
}

function writeClipboardPayload(data: DataTransfer, html: string, text: string, payload: string) {
  data.clearData();
  data.setData("text/html", appendHtmlPayload(html, payload));
  data.setData("text/plain", text);
  try {
    data.setData(MIME_PORTABLE_TEXT, payload);
    data.setData(MIME_PORTABLE_TEXT_LEGACY, payload);
  } catch {
    // Some clipboard implementations only accept text/html and text/plain.
    // The hidden HTML payload above keeps same-editor paste lossless there.
  }
}

function containsPortableTable(value: any): boolean {
  if (!value) return false;
  if (Array.isArray(value)) return value.some(containsPortableTable);
  if (value._type === "table") return true;

  return (
    containsPortableTable(value.children) ||
    containsPortableTable(value.content) ||
    containsPortableTable(value.columns) ||
    containsPortableTable(value.rows)
  );
}

export const PortableTextClipboard = Extension.create({
  name: "portableTextClipboard",

  addOptions() {
    return {
      // 编辑器传入的合并工具列表（defaultTools + enabledTools）
      enabledTools: [] as string[],
      getPluginHost: undefined as (() => PluginHost | undefined) | undefined,
    };
  },

  addProseMirrorPlugins() {
    return [
      new Plugin({
        key: new PluginKey("portableTextClipboard"),
        props: {
          handleDOMEvents: {
            copy: (view, event) => {
              const clipboardEvent = event as ClipboardEvent;
              const { selection } = view.state;
              const data = clipboardEvent.clipboardData;

              if (selection.empty || !data) return false;

              const serialized = (view as any).serializeForClipboard(selection.content());
              const portableText = sliceToPortableText(serialized.slice, this.options.getPluginHost?.());
              if (!portableText.length) return false;

              const payload = createPayload(portableText);

              clipboardEvent.preventDefault();
              writeClipboardPayload(data, serialized.dom.innerHTML, serialized.text, payload);
              return true;
            },
            cut: (view, event) => {
              const clipboardEvent = event as ClipboardEvent;
              const { selection } = view.state;
              const data = clipboardEvent.clipboardData;

              if (selection.empty || !data) return false;

              const serialized = (view as any).serializeForClipboard(selection.content());
              const portableText = sliceToPortableText(serialized.slice, this.options.getPluginHost?.());
              if (!portableText.length) return false;

              const payload = createPayload(portableText);

              clipboardEvent.preventDefault();
              writeClipboardPayload(data, serialized.dom.innerHTML, serialized.text, payload);
              view.dispatch(view.state.tr.deleteSelection().scrollIntoView().setMeta("uiEvent", "cut"));
              return true;
            },
          },
          handlePaste: (view, event) => {
            const clipboardEvent = event as ClipboardEvent;
            const rawPortableText = readClipboardPayload(clipboardEvent.clipboardData);
            const host = this.options.getPluginHost?.();
            const transformed = host && rawPortableText
              ? runPluginClipboardHandlers(host, rawPortableText, "parse")
              : rawPortableText;
            const portableText = Array.isArray(transformed)
              ? transformed as PortableTextContent
              : rawPortableText;

            if (!portableText?.length) return false;
            const hasExternalPlugins = host?.pluginIds.some((id) => id !== CORE_PLUGIN_ID);
            if (!containsPortableTable(portableText) && !hasExternalPlugins && !containsFreeLayoutNode(portableText)) return false;
            if (containsPortableTable(portableText) && !this.options.enabledTools?.includes("table")) return false;

            const doc = portableTextToTiptap(portableText, { host });
            const content = regeneratePastedContentIdentities(doc.content || [], view.state.doc, (content,mappings) => {const builtIn=repairFreeLayoutPaste(content,{mappings,editor:this.editor});return builtIn && repairPluginPastedReferences(host,builtIn,mappings,this.editor);});
            if (!content.length) { clipboardEvent.preventDefault(); return true; }

            clipboardEvent.preventDefault();

            return this.editor
              .chain()
              .focus()
              .command(({tr}) => { closeHistory(tr); return true; })
              .insertContentAt(
                { from: view.state.selection.from, to: view.state.selection.to },
                content,
                { updateSelection: true },
              )
              .run();
          },
        },
      }),
    ];
  },
});
