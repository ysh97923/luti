import type { JSONContent } from "@tiptap/core";
import { portableTextToTiptap } from "./transformer";
import { runPluginMarkdownHandlersSync } from "../plugin/hooks";
import {
  normalizePluginMarkdownResult,
  parseMarkdownLikeTextToPortableText,
  resolveMarkdownPluginHost,
  type MarkdownLikeParseOptions,
} from "./markdownParser";
import type {
  PortableTextBlockStyle,
  PortableTextContent,
} from "./types";

interface ParsedBlockResult {
  blocks: any[];
  next: number;
}

interface HtmlAttributeMap {
  [key: string]: string;
}

function createKey(): string {
  return Math.random().toString(36).substring(2, 10);
}

function normalizeInput(input: string): string {
  return String(input || "")
    .replace(/^\uFEFF/, "")
    .replace(/\r\n?/g, "\n");
}

function separateEmbeddedBlockTags(input: string): string {
  return input
    .replace(/(<\/?(?:grid|column|table|thead|tbody|tfoot|tr|td|th|colgroup|col)\b[^>]*>)/gi, "\n$1\n")
    .replace(/\n{3,}/g, "\n\n");
}

function decodeHtmlEntities(value: string): string {
  const named: Record<string, string> = {
    amp: "&",
    lt: "<",
    gt: ">",
    quot: "\"",
    apos: "'",
    nbsp: " ",
  };

  return value.replace(/&(#x?[0-9a-f]+|[a-z]+);/gi, (raw, entity) => {
    const key = String(entity).toLowerCase();
    if (key[0] === "#") {
      const radix = key[1] === "x" ? 16 : 10;
      const code = Number.parseInt(key.slice(radix === 16 ? 2 : 1), radix);
      return Number.isFinite(code) ? String.fromCodePoint(code) : raw;
    }
    return named[key] || raw;
  });
}

function parseAttributes(raw: string): HtmlAttributeMap {
  const attrs: HtmlAttributeMap = {};
  const attrPattern = /([:\w-]+)(?:\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s"'=<>`]+)))?/g;
  let match: RegExpExecArray | null;

  while ((match = attrPattern.exec(raw))) {
    attrs[match[1]] = decodeHtmlEntities(match[2] ?? match[3] ?? match[4] ?? "");
  }

  return attrs;
}

function createTextBlock(
  text: string,
  style: PortableTextBlockStyle = "normal",
) {
  return {
    _key: createKey(),
    _type: "block",
    style,
    children: [
      {
        _key: createKey(),
        _type: "span",
        text,
        marks: [],
      },
    ],
    markDefs: [],
  };
}

function isEscaped(text: string, index: number): boolean {
  let count = 0;
  let cursor = index - 1;
  while (cursor >= 0 && text[cursor] === "\\") {
    count += 1;
    cursor -= 1;
  }
  return count % 2 === 1;
}

function splitTableRow(line: string): string[] {
  const trimmed = line.trim().replace(/^\|/, "").replace(/\|$/, "");
  const cells: string[] = [];
  let current = "";

  for (let index = 0; index < trimmed.length; index += 1) {
    const char = trimmed[index];
    if (char === "|" && !isEscaped(trimmed, index)) {
      cells.push(current.trim().replace(/\\\|/g, "|"));
      current = "";
      continue;
    }
    current += char;
  }

  cells.push(current.trim().replace(/\\\|/g, "|"));
  return cells;
}

function isLikelyTableRow(line: string): boolean {
  return line.includes("|") && splitTableRow(line).length > 1;
}

function isRelaxedTableSeparator(line: string): boolean {
  const cells = splitTableRow(line);
  return cells.length > 0 && cells.every((cell) => /^:?-+:?$/.test(cell.trim()));
}

function collectTaggedBlock(
  lines: string[],
  start: number,
  tagName: string,
): { raw: string; next: number } {
  const closePattern = new RegExp(`</${tagName}>`, "i");
  const parts: string[] = [];
  let index = start;

  while (index < lines.length) {
    parts.push(lines[index]);
    if (closePattern.test(lines[index])) {
      return { raw: parts.join("\n"), next: index + 1 };
    }
    index += 1;
  }

  return { raw: parts.join("\n"), next: index };
}

function htmlFragmentToMarkdown(fragment: string): string {
  let output = String(fragment || "");

  output = output.replace(/<br\s*\/?>/gi, "\n");
  output = output.replace(/<img\b([^>]*)>/gi, (_raw, attrsRaw) => {
    const attrs = parseAttributes(attrsRaw);
    const src = attrs.src || attrs["data-src"] || "";
    if (!src) return "";
    const alt = attrs.alt || attrs.title || "";
    return `![${alt}](${src})`;
  });
  output = output.replace(/<a\b([^>]*)>([\s\S]*?)<\/a>/gi, (_raw, attrsRaw, inner) => {
    const attrs = parseAttributes(attrsRaw);
    const label = htmlFragmentToMarkdown(inner).trim() || attrs.href || "";
    if (!attrs.href) return label;
    return `[${label}](${attrs.href})`;
  });
  output = output.replace(/<(strong|b)\b[^>]*>([\s\S]*?)<\/\1>/gi, (_raw, _tag, inner) => {
    return `**${htmlFragmentToMarkdown(inner).trim()}**`;
  });
  output = output.replace(/<(em|i)\b[^>]*>([\s\S]*?)<\/\1>/gi, (_raw, _tag, inner) => {
    return `*${htmlFragmentToMarkdown(inner).trim()}*`;
  });
  output = output.replace(/<(del|s|strike)\b[^>]*>([\s\S]*?)<\/\1>/gi, (_raw, _tag, inner) => {
    return `~~${htmlFragmentToMarkdown(inner).trim()}~~`;
  });
  output = output.replace(/<code\b[^>]*>([\s\S]*?)<\/code>/gi, (_raw, inner) => {
    return `\`${htmlFragmentToMarkdown(inner).trim()}\``;
  });
  output = output.replace(/<li\b[^>]*>/gi, "- ");
  output = output.replace(/<\/(p|div|section|article|li|h[1-6])>/gi, "\n\n");
  output = output.replace(/<[^>]+>/g, "");

  return decodeHtmlEntities(output)
    .replace(/[ \t]+\n/g, "\n")
    .replace(/\n{3,}/g, "\n\n")
    .trim();
}

function normalizeMarkdownChunk(chunk: string): string {
  return htmlFragmentToMarkdown(chunk) || decodeHtmlEntities(chunk);
}

function parseCellContent(
  raw: string,
  options: MarkdownLikeParseOptions,
): PortableTextContent {
  const normalized = normalizeMarkdownChunk(raw);
  if (!normalized.trim()) return [createTextBlock("")];

  const content = parseFeishuMarkdownToPortableText(normalized, options);
  return content.length ? content : [createTextBlock("")];
}

function parseRelaxedMarkdownTable(
  lines: string[],
  start: number,
  options: MarkdownLikeParseOptions,
): ParsedBlockResult | null {
  if (options.enableTables === false) return null;
  if (!isLikelyTableRow(lines[start]) || !lines[start + 1] || !isRelaxedTableSeparator(lines[start + 1])) {
    return null;
  }

  const rows = [splitTableRow(lines[start])];
  let index = start + 2;
  while (index < lines.length && isLikelyTableRow(lines[index])) {
    rows.push(splitTableRow(lines[index]));
    index += 1;
  }

  const columnCount = Math.max(...rows.map((row) => row.length));

  return {
    next: index,
    blocks: [
      {
        _key: createKey(),
        _type: "table",
        rows: rows.map((row, rowIndex) => ({
          _key: createKey(),
          _type: "tableRow",
          cells: Array.from({ length: columnCount }, (_, cellIndex) => ({
            _key: createKey(),
            _type: "tableCell",
            type: rowIndex === 0 ? "header" : "cell",
            colspan: 1,
            rowspan: 1,
            content: parseCellContent(row[cellIndex] || "", options),
          })),
        })),
      },
    ],
  };
}

function parseHtmlTable(
  raw: string,
  options: MarkdownLikeParseOptions,
): any | null {
  if (options.enableTables === false) return null;

  const rows: any[] = [];
  const rowPattern = /<tr\b[^>]*>([\s\S]*?)<\/tr>/gi;
  let rowMatch: RegExpExecArray | null;

  while ((rowMatch = rowPattern.exec(raw))) {
    const cells: any[] = [];
    const cellPattern = /<(td|th)\b([^>]*)>([\s\S]*?)<\/\1>/gi;
    let cellMatch: RegExpExecArray | null;

    while ((cellMatch = cellPattern.exec(rowMatch[1]))) {
      const tagName = cellMatch[1].toLowerCase();
      const attrs = parseAttributes(cellMatch[2]);
      const colspan = Number.parseInt(attrs.colspan || "1", 10);
      const rowspan = Number.parseInt(attrs.rowspan || "1", 10);

      cells.push({
        _key: createKey(),
        _type: "tableCell",
        type: tagName === "th" ? "header" : "cell",
        colspan: Number.isFinite(colspan) && colspan > 0 ? colspan : 1,
        rowspan: Number.isFinite(rowspan) && rowspan > 0 ? rowspan : 1,
        content: parseCellContent(cellMatch[3], options),
      });
    }

    if (cells.length) {
      rows.push({
        _key: createKey(),
        _type: "tableRow",
        cells,
      });
    }
  }

  if (!rows.length) return null;

  return {
    _key: createKey(),
    _type: "table",
    rows,
  };
}

function parseHtmlTableBlock(
  lines: string[],
  start: number,
  options: MarkdownLikeParseOptions,
): ParsedBlockResult | null {
  const collected = collectTaggedBlock(lines, start, "table");
  const tableStart = collected.raw.search(/<table\b/i);
  const tableRaw = tableStart >= 0 ? collected.raw.slice(tableStart) : collected.raw;
  const table = parseHtmlTable(tableRaw, options);
  if (!table) return null;

  return {
    next: collected.next,
    blocks: [table],
  };
}

function parseGridBlock(
  lines: string[],
  start: number,
  options: MarkdownLikeParseOptions,
): ParsedBlockResult | null {
  const collected = collectTaggedBlock(lines, start, "grid");
  const columns: any[] = [];
  const ratios: number[] = [];
  const columnPattern = /<column\b([^>]*)>([\s\S]*?)<\/column>/gi;
  let match: RegExpExecArray | null;

  while ((match = columnPattern.exec(collected.raw))) {
    const attrs = parseAttributes(match[1]);
    const ratio = Number.parseFloat(attrs["width-ratio"] || "");
    ratios.push(Number.isFinite(ratio) && ratio > 0 ? ratio : 0);
    columns.push({
      _type: "column",
      styles: { verticalAlign: "top" },
      verticalAlign: "top",
      children: parseFeishuMarkdownToPortableText(match[2], options),
    });
  }

  if (!columns.length) return null;

  const fallbackRatio = 1 / columns.length;
  const safeRatios = ratios.map((ratio) => (ratio > 0 ? ratio : fallbackRatio));
  const sum = safeRatios.reduce((total, ratio) => total + ratio, 0) || 1;
  const layout = safeRatios.map((ratio) => Number(((ratio / sum) * 100).toFixed(6)));

  return {
    next: collected.next,
    blocks: [
      {
        _key: createKey(),
        _type: "columns",
        layout,
        styles: { layout },
        columns,
      },
    ],
  };
}

function parseTitleLine(line: string, options: MarkdownLikeParseOptions): any[] | null {
  const title = line.match(/^\s*<title>([\s\S]*?)<\/title>\s*$/i);
  if (!title) return null;

  const text = decodeHtmlEntities(title[1].trim());
  if (!text) return [];

  return parseMarkdownLikeTextToPortableText(`# ${text}`, options);
}

function parseSheetLine(line: string): any[] | null {
  const sheet = line.match(/^\s*<sheet\b([^>]*)>\s*<\/sheet>\s*$/i);
  if (!sheet) return null;

  const attrs = parseAttributes(sheet[1]);
  const sheetId = attrs["sheet-id"] || attrs.sheetId || attrs.id || "";
  const token = attrs.token || "";
  const details = [
    sheetId ? `sheet-id: ${sheetId}` : "",
    token ? `token: ${token}` : "",
  ].filter(Boolean).join(", ");

  return [createTextBlock(details ? `飞书表格（${details}）` : "飞书表格")];
}

function flushMarkdownBuffer(
  blocks: any[],
  buffer: string[],
  options: MarkdownLikeParseOptions,
) {
  if (!buffer.length) return;
  const chunk = normalizeMarkdownChunk(buffer.join("\n"));
  if (chunk.trim()) {
    blocks.push(...parseMarkdownLikeTextToPortableText(chunk, options));
  }
  buffer.length = 0;
}

/**
 * Converts Feishu-flavored Markdown export text into the editor Portable Text protocol.
 *
 * The output only uses existing protocol structures: block, image, table, columns,
 * list nodes, markDefs and known inline nodes from the regular Markdown parser.
 */
export function parseFeishuMarkdownToPortableText(
  input: string,
  options: MarkdownLikeParseOptions = {},
): PortableTextContent {
  const text = separateEmbeddedBlockTags(normalizeInput(input));
  if (!text.trim()) return [];

  const host = resolveMarkdownPluginHost(options);
  const pluginResult = normalizePluginMarkdownResult(
    runPluginMarkdownHandlersSync(host, text, "feishu-markdown"),
    host,
  );
  if (pluginResult) return pluginResult;

  const lines = text.split("\n");
  const blocks: any[] = [];
  const buffer: string[] = [];
  let index = 0;

  while (index < lines.length) {
    const line = lines[index];
    const trimmed = line.trim();

    const titleBlocks = parseTitleLine(line, options);
    if (titleBlocks) {
      flushMarkdownBuffer(blocks, buffer, options);
      blocks.push(...titleBlocks);
      index += 1;
      continue;
    }

    const sheetBlocks = parseSheetLine(line);
    if (sheetBlocks) {
      flushMarkdownBuffer(blocks, buffer, options);
      blocks.push(...sheetBlocks);
      index += 1;
      continue;
    }

    if (/^<grid\b/i.test(trimmed)) {
      flushMarkdownBuffer(blocks, buffer, options);
      const grid = parseGridBlock(lines, index, options);
      if (grid) {
        blocks.push(...grid.blocks);
        index = grid.next;
        continue;
      }
    }

    if (/<table\b/i.test(line)) {
      flushMarkdownBuffer(blocks, buffer, options);
      const table = parseHtmlTableBlock(lines, index, options);
      if (table) {
        blocks.push(...table.blocks);
        index = table.next;
        continue;
      }
    }

    const relaxedTable = parseRelaxedMarkdownTable(lines, index, options);
    if (relaxedTable) {
      flushMarkdownBuffer(blocks, buffer, options);
      blocks.push(...relaxedTable.blocks);
      index = relaxedTable.next;
      continue;
    }

    buffer.push(line);
    index += 1;
  }

  flushMarkdownBuffer(blocks, buffer, options);
  return blocks;
}

export function parseFeishuMarkdownToTiptap(
  input: string,
  options: MarkdownLikeParseOptions = {},
): JSONContent {
  const host = resolveMarkdownPluginHost(options);
  return portableTextToTiptap(
    parseFeishuMarkdownToPortableText(input, { ...options, host }),
    { host },
  );
}

export function shouldParseAsFeishuMarkdown(input: string): boolean {
  const text = normalizeInput(input).trim();
  if (!text) return false;

  return [
    /<title>[\s\S]*?<\/title>/i,
    /<sheet\b[^>]*><\/sheet>/i,
    /<grid\b[\s\S]*?<column\b[\s\S]*?<\/grid>/i,
    /<table\b[\s\S]*?<\/table>/i,
    /<img\b[^>]*(src|data-src)=/i,
    /<br\s*\/?>/i,
    /^\|?.+\|.+\n\|?\s*:?-{1,}:?\s*\|/m,
  ].some((pattern) => pattern.test(text));
}
