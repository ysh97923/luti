import { Extension } from "@tiptap/core";
import { Plugin, PluginKey } from "@tiptap/pm/state";
import {
  normalizePluginMarkdownResult,
  parseMarkdownLikeTextToTiptap,
  shouldParseAsMarkdownLikeText,
} from "../utils/markdownParser";
import {
  parseFeishuMarkdownToTiptap,
  shouldParseAsFeishuMarkdown,
} from "../utils/feishuMarkdownParser";
import {
  createImageUploadId,
  type EditorImageUploadHandler,
  uploadEditorImage,
} from "../utils/imageUpload";
import { runPluginMarkdownHandlersSync } from "../plugin/hooks";
import { portableTextToTiptap } from "../utils/transformer";

const markdownPastePluginKey = new PluginKey("markdownPaste");
const INTERNAL_CLIPBOARD_PAYLOAD_ATTR = "data-weixue-editor-portable-text";
const FORMULA_HTML_PATTERN = /<math\b|<mjx-container\b|class=(?:"|')[^"']*\bkatex\b|data-latex=|data-tex=|<annotation\b[^>]*encoding=(?:"|')application\/x-(?:tex|latex)(?:"|')|<script\b[^>]*type=(?:"|')math\/tex/i;

function hasClipboardImageFiles(event: ClipboardEvent): boolean {
  return Array.from(event.clipboardData?.files || []).some((file) => {
    return file.type.startsWith("image/");
  });
}

function isInternalEditorHtml(html: string): boolean {
  return html.includes("data-pm-slice") || html.includes(INTERNAL_CLIPBOARD_PAYLOAD_ATTR);
}

function containsLatexFormulaSyntax(text: string): boolean {
  if (!text) return false;

  return [
    /(^|[^\\])\$\$[\s\S]+?\$\$/,
    /(^|[^\\])\$[^$\n]+\$/,
    /\\\([^\n]+?\\\)/,
    /\\\[[\s\S]+?\\\]/,
  ].some((pattern) => pattern.test(text));
}

function getFormulaHost(candidate: Element): Element {
  return candidate.closest(
    [
      ".katex-display",
      ".katex",
      "mjx-container",
      "math",
      "script[type^='math/tex']",
      "[data-latex]",
      "[data-tex]",
      "[data-type='latexFormula']",
    ].join(","),
  ) || candidate;
}

function getFormulaLatex(candidate: Element): string {
  return (
    candidate.getAttribute("data-latex")
    || candidate.getAttribute("data-tex")
    || candidate.textContent
    || ""
  ).trim();
}

function getFormulaDisplayMode(candidate: Element): "inline" | "block" {
  const host = getFormulaHost(candidate);
  const attr = (
    host.getAttribute("data-display-mode")
    || host.getAttribute("display")
    || host.getAttribute("mode")
    || ""
  ).toLowerCase();

  if (attr === "block" || attr === "display" || attr === "true") {
    return "block";
  }

  if (host.closest(".katex-display, mjx-container[display='true']")) {
    return "block";
  }

  return "inline";
}

function extractFormulaAwareTextFromHtml(html: string): string {
  if (!html || typeof DOMParser === "undefined" || !FORMULA_HTML_PATTERN.test(html)) {
    return "";
  }

  try {
    const doc = new DOMParser().parseFromString(html, "text/html");
    const candidates = doc.querySelectorAll(
      [
        "annotation[encoding='application/x-tex']",
        "annotation[encoding='application/x-latex']",
        "script[type^='math/tex']",
        "[data-latex]",
        "[data-tex]",
        "[data-type='latexFormula']",
      ].join(","),
    );

    const handled = new Set<Element>();

    candidates.forEach((candidate) => {
      if (!candidate.isConnected) return;

      const latex = getFormulaLatex(candidate);
      if (!latex) return;

      const host = getFormulaHost(candidate);
      if (handled.has(host)) return;

      handled.add(host);
      const placeholder = getFormulaDisplayMode(candidate) === "block"
        ? `\n$$${latex}$$\n`
        : `$${latex}$`;

      host.replaceWith(doc.createTextNode(placeholder));
    });

    const extracted = (doc.body as HTMLElement).innerText || doc.body.textContent || "";
    return extracted
      .replace(/\u00a0/g, " ")
      .replace(/\r\n?/g, "\n")
      .replace(/\n{3,}/g, "\n\n")
      .trim();
  } catch {
    return "";
  }
}

function isWeixueOssUrl(src: string): boolean {
  return src.includes("weixue-public.oss");
}

function shouldUploadImageSrc(src: string | null | undefined): src is string {
  if (!src) return false;
  if (src.startsWith("data:image/") || src.startsWith("blob:")) return true;
  if (src.startsWith("http://") || src.startsWith("https://") || src.startsWith("//")) {
    return !isWeixueOssUrl(src);
  }
  return false;
}

function getExtensionFromMimeType(mimeType: string) {
  const subtype = mimeType.split("/")[1]?.split(";")[0]?.trim();
  if (!subtype) return "png";
  if (subtype === "jpeg") return "jpg";
  if (/^[a-z0-9]+$/i.test(subtype)) return subtype;
  return "png";
}

function normalizeRemoteImageSrc(src: string) {
  if (src.startsWith("//")) return `https:${src}`;
  return src;
}

async function imageSrcToFile(src: string, index: number): Promise<File> {
  const response = await fetch(normalizeRemoteImageSrc(src), { credentials: "omit" });
  if (!response.ok) {
    throw new Error(`图片下载失败：${response.status}`);
  }

  const blob = await response.blob();
  const type = blob.type || "image/png";
  const extension = getExtensionFromMimeType(type);
  return new File([blob], `pasted-image-${Date.now()}-${index}.${extension}`, { type });
}

function findImageNodeByUploadId(doc: any, uploadId: string) {
  let match: { node: any; pos: number } | null = null;

  doc.descendants((node: any, pos: number) => {
    if (node.type.name === "image" && node.attrs.uploadId === uploadId) {
      match = { node, pos };
      return false;
    }

    return true;
  });

  return match;
}

function updateImageNodeByUploadId(editor: any, uploadId: string, attrs: Record<string, any>) {
  const match = findImageNodeByUploadId(editor.state.doc, uploadId);
  if (!match) return false;

  const tr = editor.state.tr.setNodeMarkup(match.pos, undefined, {
    ...match.node.attrs,
    ...attrs,
  });

  editor.view.dispatch(tr);
  return true;
}

function prepareRemoteImageUploads(
  nodes: any[],
  uploadHandler?: EditorImageUploadHandler | null,
) {
  const tasks: Array<{ uploadId: string; src: string }> = [];

  const visit = (node: any) => {
    if (!node) return;

    if (node.type === "image" && shouldUploadImageSrc(node.attrs?.src) && uploadHandler) {
      const uploadId = createImageUploadId();
      tasks.push({ uploadId, src: node.attrs.src });
      node.attrs = {
        ...node.attrs,
        status: "uploading",
        uploadId,
      };
      return;
    }

    if (Array.isArray(node.content)) {
      node.content.forEach(visit);
    }
  };

  nodes.forEach(visit);
  return tasks;
}

function uploadPreparedImages(
  editor: any,
  tasks: Array<{ uploadId: string; src: string }>,
  options: {
    uploadHandler?: EditorImageUploadHandler | null;
    uploadApi?: string | null;
    uploadPath?: string | null;
  },
) {
  tasks.forEach((task, index) => {
    void imageSrcToFile(task.src, index)
      .then((file) => uploadEditorImage(file, options))
      .then((result) => {
        updateImageNodeByUploadId(editor, task.uploadId, {
          src: result.url,
          asset: result.asset ?? null,
          status: "success",
          uploadId: null,
        });
      })
      .catch(() => {
        updateImageNodeByUploadId(editor, task.uploadId, {
          status: "error",
        });
      });
  });
}

export const MarkdownPaste = Extension.create({
  name: "markdownPaste",

  addOptions() {
    return {
      // 编辑器传入的合并工具列表（defaultTools + enabledTools）
      enabledTools: [] as string[],
      uploadHandler: null as EditorImageUploadHandler | null,
      uploadApi: null as string | null,
      uploadPath: null as string | null,
      getPluginHost: undefined as (() => import("../plugin/PluginHost").PluginHost | undefined) | undefined,
    };
  },

  addProseMirrorPlugins() {
    return [
      new Plugin({
        key: markdownPastePluginKey,
        props: {
          handlePaste: (view, event) => {
            const text = event.clipboardData?.getData("text/plain") || "";
            const html = event.clipboardData?.getData("text/html") || "";
            if ((!text && !html) || hasClipboardImageFiles(event)) {
              return false;
            }
            if (html && isInternalEditorHtml(html)) {
              return false;
            }

            const enabledTools = this.options.enabledTools || [];
            const options = {
              enableLatexFormula: enabledTools.includes("latexFormula"),
              enableImages: enabledTools.includes("image"),
              enableTables: enabledTools.includes("table"),
              host: this.options.getPluginHost?.(),
            };
            const formulaHtmlText = options.enableLatexFormula
              ? extractFormulaAwareTextFromHtml(html)
              : "";
            const shouldPreferFormulaHtml = Boolean(
              formulaHtmlText
              && shouldParseAsMarkdownLikeText(formulaHtmlText)
              && !containsLatexFormulaSyntax(text),
            );

            const pluginInput = text || html;
            const pluginPortableText = options.host && pluginInput
              ? normalizePluginMarkdownResult(
                  runPluginMarkdownHandlersSync(options.host, pluginInput, "paste"),
                  options.host,
                )
              : null;
            const doc = pluginPortableText
              ? portableTextToTiptap(pluginPortableText, { host: options.host })
              : text && shouldParseAsFeishuMarkdown(text)
              ? parseFeishuMarkdownToTiptap(text, options)
              : shouldPreferFormulaHtml
                ? parseMarkdownLikeTextToTiptap(formulaHtmlText, options)
              : text && shouldParseAsMarkdownLikeText(text)
                ? parseMarkdownLikeTextToTiptap(text, options)
                : html && shouldParseAsFeishuMarkdown(html)
                  ? parseFeishuMarkdownToTiptap(html, options)
                  : formulaHtmlText && shouldParseAsMarkdownLikeText(formulaHtmlText)
                    ? parseMarkdownLikeTextToTiptap(formulaHtmlText, options)
                  : null;

            if (!doc) return false;

            const content = doc.content || [];
            if (!content.length) return false;
            const uploadTasks = prepareRemoteImageUploads(content, this.options.uploadHandler);

            event.preventDefault();

            const inserted = this.editor
              .chain()
              .focus()
              .insertContentAt(
                { from: view.state.selection.from, to: view.state.selection.to },
                content,
                { updateSelection: true },
              )
              .run();

            if (inserted && uploadTasks.length) {
              uploadPreparedImages(this.editor, uploadTasks, this.options);
            }

            return inserted;
          },
        },
      }),
    ];
  },
});
