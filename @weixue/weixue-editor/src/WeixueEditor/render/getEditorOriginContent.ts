import {
  normalizePortableTextContent,
  type PortableTextContentInput,
} from "../utils/portableTextContent";
import type { DropdownBlanks } from "../extensions/types/dropdownBlank";
import { normalizeFlowChart } from "../utils/flowChart";
import {
  getQuestionSequenceLabel,
  type QuestionSequenceSource,
} from "../utils/questionSequence";
import { createPluginHostSync, type PluginHost } from "../plugin/PluginHost";
import type { WeixueEditorPluginInput, WeixuePluginError } from "../plugin/types";
import { tiptapNodeToPortableTextValue } from "../utils/transformer";

export type EditorOriginContentInput =
  | PortableTextContentInput
  | Record<string, any>
  | null
  | undefined;

export interface EditorOriginContentOptions {
  blockSeparator?: string;
  columnSeparator?: string;
  tableCellSeparator?: string;
  tableRowSeparator?: string;
  dropdownBlanks?: DropdownBlanks;
  questionSequence?: QuestionSequenceSource;
  plugins?: readonly WeixueEditorPluginInput[];
  host?: PluginHost;
  onPluginError?: (error: WeixuePluginError) => void;
}

export interface EditorOriginContentCharacterCountOptions
  extends EditorOriginContentOptions {
  excludeWhitespace?: boolean;
}

export interface EditorOriginContentStats {
  content: string;
  characterCount: number;
  nonWhitespaceCharacterCount: number;
}

const DEFAULT_OPTIONS: Required<EditorOriginContentOptions> = {
  blockSeparator: "\n",
  columnSeparator: "\n",
  tableCellSeparator: "\t",
  tableRowSeparator: "\n",
  dropdownBlanks: {},
  questionSequence: {},
  plugins: [],
  host: undefined as unknown as PluginHost,
  onPluginError: () => undefined,
};

function normalizeOptions(options: EditorOriginContentOptions = {}) {
  const normalized = {
    ...DEFAULT_OPTIONS,
    ...options,
  };
  normalized.host = options.host || createPluginHostSync(options.plugins || [], {
    onError: options.onPluginError,
  });
  return normalized;
}

function renderPluginOrigin(
  value: any,
  options: Required<EditorOriginContentOptions>,
): string | undefined {
  const extractor = options.host.originExtractors.get(value?._type);
  if (!extractor) return undefined;
  const context = {
    options,
    getPluginApi: <T = unknown>(pluginId: string) => options.host.getPluginApi<T>(pluginId),
    render: (nested: unknown) => renderPortableValue(nested, options),
    renderChildren: (values: unknown[]) => (values || [])
      .map((nested) => renderPortableValue(nested, options))
      .join(""),
  };
  try {
    return extractor(value, context);
  } catch (cause) {
    options.host.report({
      pluginId: options.host.getContributionOwner("origin", value?._type || "unknown") || "@weixue/origin",
      phase: "render",
      code: "PLUGIN_ORIGIN_EXTRACT_FAILED",
      fatal: false,
      message: `插件原文 extractor 执行失败：${value?._type || "unknown"}`,
      cause,
    });
    return undefined;
  }
}

function renderPortableValue(
  value: any,
  options: Required<EditorOriginContentOptions>,
): string {
  if (Array.isArray(value)) return renderPortableBlocks(value, options);
  if (!value || typeof value !== "object") return toStringValue(value);
  const extracted = renderPluginOrigin(value, options);
  if (extracted !== undefined) return extracted;
  if (value._type === "block" || ["columns", "column", "freeLayoutContainer", "freeLayoutImage", "flowChart", "bulletList", "orderedList", "listItem", "table", "horizontalRule"].includes(value._type)) {
    return renderPortableBlock(value, options);
  }
  return renderPortableInline(value, options);
}

function toStringValue(value: unknown): string {
  return typeof value === "string" || typeof value === "number"
    ? String(value)
    : "";
}

function countUnicodeCharacters(value: string): number {
  return Array.from(value).length;
}

function removeWhitespace(value: string): string {
  return value.replace(/\s/gu, "");
}

function joinBlocks(parts: string[], separator: string): string {
  return parts.filter((part) => part !== "").join(separator);
}

function getDropdownBlankAnswer(id: unknown, options: Required<EditorOriginContentOptions>): string {
  const entries = Array.isArray(options.dropdownBlanks?.[String(id || "")])
    ? options.dropdownBlanks[String(id || "")]
    : [];
  return toStringValue(entries.find((option) => option?.is_right)?.text);
}

function renderPortableChildren(
  children: any[] = [],
  options: Required<EditorOriginContentOptions>,
): string {
  return children.map((child) => renderPortableInline(child, options)).join("");
}

function renderPortableInline(
  child: any,
  options: Required<EditorOriginContentOptions>,
): string {
  if (!child || typeof child !== "object") return "";
  const extracted = renderPluginOrigin(child, options);
  if (extracted !== undefined) return extracted;

  switch (child._type) {
    case "span":
      return toStringValue(child.text);
    case "image":
    case "inlineImage":
    case "mainImage":
    case "audio":
    case "video":
      return "";
    case "blank":
    case "wordBlank":
      return toStringValue(child.original || child.text || child.id);
    case "dropdownBlank":
      return getDropdownBlankAnswer(child.id, options);
    case "normalBlank":
      if (child.variant === "example") return toStringValue(child.text);
      return toStringValue(child.answer || child.id);
    case "questionSequence":
      return getQuestionSequenceLabel(child.variant, options.questionSequence);
    case "latexFormula":
      return toStringValue(child.latex || child.title);
    case "contentOptionBlock":
      return toStringValue(child.range_content || child.content || child.text);
    case "column":
      return renderPortableBlocks(child.children || [], options);
    case "columns":
    case "bulletList":
    case "orderedList":
    case "listItem":
    case "table":
      return renderPortableBlock(child, options);
    default:
      if (Array.isArray(child.children)) {
        return renderPortableChildren(child.children, options);
      }
      if (Array.isArray(child.content)) {
        return renderPortableBlocks(child.content, options);
      }
      return toStringValue(child.text || child.original || child.value || child.label);
  }
}

function renderPortableTable(
  block: any,
  options: Required<EditorOriginContentOptions>,
): string {
  return (block.rows || [])
    .map((row: any) =>
      (row.cells || [])
        .map((cell: any) =>
          renderPortableBlocks(cell.content || cell.children || [], options),
        )
        .join(options.tableCellSeparator),
    )
    .join(options.tableRowSeparator);
}

function renderPortableBlock(
  block: any,
  options: Required<EditorOriginContentOptions>,
): string {
  if (!block || typeof block !== "object") return "";
  const extracted = renderPluginOrigin(block, options);
  if (extracted !== undefined) return extracted;

  switch (block._type) {
    case 'freeLayoutContainer':
      return (block.content || []).map((child: any) => renderPortableValue(child, options)).join('\n');
    case 'freeLayoutImage':
      return (block.content || []).map((child: any) => renderPortableValue(child, options)).join('');
    case "block":
    case "quote":
      return renderPortableChildren(block.children || [], options);
    case "image":
    case "inlineImage":
    case "mainImage":
    case "audio":
    case "video":
      return "";
    case "columns":
      return joinBlocks(
        (block.columns || []).map((column: any) =>
          renderPortableBlocks(column.children || [], options),
        ),
        options.columnSeparator,
      );
    case "flowChart":
      {
        const chart = normalizeFlowChart(block);
        return joinBlocks(
          [
            ...chart.nodes.map((node) => renderPortableChildren(node.children || [], options)),
            ...chart.edges.map((edge) => renderPortableChildren(edge.label?.children || [], options)),
          ],
          options.blockSeparator,
        );
      }
    case "column":
      return renderPortableBlocks(block.children || [], options);
    case "bulletList":
    case "orderedList":
    case "listItem":
      return renderPortableBlocks(block.children || [], options);
    case "table":
      return renderPortableTable(block, options);
    case "horizontalRule":
      return "";
    default:
      if (Array.isArray(block.children)) {
        return renderPortableChildren(block.children, options);
      }
      if (Array.isArray(block.content)) {
        return renderPortableBlocks(block.content, options);
      }
      return toStringValue(block.text || block.original || block.value || block.label);
  }
}

function renderPortableBlocks(
  blocks: any[] = [],
  options: Required<EditorOriginContentOptions>,
): string {
  return joinBlocks(
    blocks.map((block) => renderPortableBlock(block, options)),
    options.blockSeparator,
  );
}

function renderTiptapInline(
  node: any,
  options: Required<EditorOriginContentOptions>,
): string {
  if (!node || typeof node !== "object") return "";
  const strategy = options.host.getTransformerForTiptap(node.type);
  if (strategy && options.host.originExtractors.has(strategy.portableType)) {
    const portable = tiptapNodeToPortableTextValue(node, "inline", { host: options.host });
    return renderPortableValue(portable, options);
  }

  switch (node.type) {
    case 'freeLayoutContainer':
      return (node.content || []).map((child: any) => renderTiptapBlock(child, options)).join('\n');
    case 'freeLayoutImage':
      return (node.content || []).map((child: any) => renderTiptapInline(child, options)).join('');
    case "text":
      return toStringValue(node.text);
    case "image":
    case "audio":
    case "video":
      return "";
    case "hardBreak":
      return "\n";
    case "blank":
    case "wordBlank":
      return toStringValue(node.attrs?.original || node.attrs?.id || node.text);
    case "dropdownBlank":
      return getDropdownBlankAnswer(node.attrs?.id, options);
    case "normalBlank":
      if (node.attrs?.variant === "example") return toStringValue(node.attrs?.text);
      return toStringValue(node.attrs?.id);
    case "questionSequence":
      return getQuestionSequenceLabel(node.attrs?.variant, options.questionSequence);
    case "latexFormula":
      return toStringValue(node.attrs?.latex || node.attrs?.title);
    case "contentOptionBlock":
      return toStringValue(
        node.attrs?.range_content || node.attrs?.content || node.attrs?.text,
      );
    default:
      if (Array.isArray(node.content)) {
        return node.content
          .map((child: any) => renderTiptapInline(child, options))
          .join("");
      }
      return toStringValue(node.text || node.attrs?.text || node.attrs?.label);
  }
}

function renderTiptapTable(
  node: any,
  options: Required<EditorOriginContentOptions>,
): string {
  return (node.content || [])
    .map((row: any) =>
      (row.content || [])
        .map((cell: any) => renderTiptapBlocks(cell.content || [], options))
        .join(options.tableCellSeparator),
    )
    .join(options.tableRowSeparator);
}

function renderTiptapBlock(
  node: any,
  options: Required<EditorOriginContentOptions>,
): string {
  if (!node || typeof node !== "object") return "";
  const strategy = options.host.getTransformerForTiptap(node.type);
  if (strategy && options.host.originExtractors.has(strategy.portableType)) {
    const portable = tiptapNodeToPortableTextValue(node, "block", { host: options.host });
    return renderPortableValue(portable, options);
  }

  switch (node.type) {
    case 'freeLayoutContainer':
      return (node.content || []).map((child: any) => renderTiptapBlock(child, options)).join('\n');
    case 'freeLayoutImage':
      return (node.content || []).map((child: any) => renderTiptapInline(child, options)).join('');
    case "doc":
      return renderTiptapBlocks(node.content || [], options);
    case "paragraph":
    case "heading":
    case "blockquote":
      return (node.content || [])
        .map((child: any) => renderTiptapInline(child, options))
        .join("");
    case "listItem":
      return renderTiptapBlocks(node.content || [], options);
    case "image":
    case "audio":
    case "video":
      return "";
    case "columns":
      return joinBlocks(
        (node.content || []).map((column: any) =>
          renderTiptapBlocks(column.content || [], options),
        ),
        options.columnSeparator,
      );
    case "flowChart":
      if (node.attrs?.chart) {
        const chart = normalizeFlowChart(node.attrs.chart);
        return joinBlocks(
          [
            ...chart.nodes.map((item) => renderPortableChildren(item.children || [], options)),
            ...chart.edges.map((edge) => renderPortableChildren(edge.label?.children || [], options)),
          ],
          options.blockSeparator,
        );
      }
      return joinBlocks(
        (node.content || []).map((step: any) =>
          (step.content || []).map((child: any) => renderTiptapInline(child, options)).join(""),
        ),
        options.blockSeparator,
      );
    case "flowChartStep":
      return (node.content || []).map((child: any) => renderTiptapInline(child, options)).join("");
    case "column":
    case "bulletList":
    case "orderedList":
      return renderTiptapBlocks(node.content || [], options);
    case "table":
      return renderTiptapTable(node, options);
    case "horizontalRule":
      return "";
    default:
      if (Array.isArray(node.content)) {
        return renderTiptapBlocks(node.content, options);
      }
      return renderTiptapInline(node, options);
  }
}

function renderTiptapBlocks(
  blocks: any[] = [],
  options: Required<EditorOriginContentOptions>,
): string {
  return joinBlocks(
    blocks.map((block) => renderTiptapBlock(block, options)),
    options.blockSeparator,
  );
}

/**
 * 将编辑器 JSON 内容转换为纯文本字符串，忽略图片、音频和视频节点。
 *
 * 优先面向当前对外的 Portable Text 数组，同时兼容 Tiptap editor.getJSON()。
 */
export function getEditorOriginContent(
  content: EditorOriginContentInput,
  options: EditorOriginContentOptions = {},
): string {
  const normalizedOptions = normalizeOptions(options);

  if (Array.isArray(content)) {
    return renderPortableBlocks(content, normalizedOptions);
  }

  if (typeof content === "string") {
    return renderPortableBlocks(
      normalizePortableTextContent(content),
      normalizedOptions,
    );
  }

  if (content && typeof content === "object") {
    if (content.type) {
      return renderTiptapBlock(content, normalizedOptions);
    }
    return renderPortableBlock(content, normalizedOptions);
  }

  return "";
}

/**
 * 统计编辑器纯文本的 Unicode 字符数，默认不计空白字符。
 */
export function getEditorOriginContentCharacterCount(
  content: EditorOriginContentInput,
  options: EditorOriginContentCharacterCountOptions = {},
): number {
  const { excludeWhitespace = true, ...contentOptions } = options;
  const originContent = getEditorOriginContent(content, contentOptions);
  const countableContent = excludeWhitespace
    ? removeWhitespace(originContent)
    : originContent;

  return countUnicodeCharacters(countableContent);
}

/**
 * 返回编辑器纯文本及含空白、不含空白的 Unicode 字符数。
 */
export function getEditorOriginContentStats(
  content: EditorOriginContentInput,
  options: EditorOriginContentOptions = {},
): EditorOriginContentStats {
  const originContent = getEditorOriginContent(content, options);

  return {
    content: originContent,
    characterCount: countUnicodeCharacters(originContent),
    nonWhitespaceCharacterCount: countUnicodeCharacters(
      removeWhitespace(originContent),
    ),
  };
}
