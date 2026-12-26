import type { JSONContent } from "@tiptap/core";
import { portableTextToTiptap, tiptapToPortableText } from "./transformer";
import { createPluginHostSync, type PluginHost } from "../plugin/PluginHost";
import { createCorePlugin } from "../plugin/corePlugin";
import { runPluginMarkdownHandlersSync } from "../plugin/hooks";
import type { WeixueEditorPluginInput } from "../plugin/types";
import type {
  PortableTextBlockStyle,
  PortableTextChild,
  PortableTextContent,
  PortableTextMarkDef,
} from "./types";

export interface MarkdownLikeParseOptions {
  enableLatexFormula?: boolean;
  enableImages?: boolean;
  enableTables?: boolean;
  plugins?: readonly WeixueEditorPluginInput[];
  host?: PluginHost;
}

interface InlineParseResult {
  children: PortableTextChild[];
  markDefs: PortableTextMarkDef[];
}

interface MarkdownDestination {
  href: string;
  title?: string;
}

const DEFAULT_OPTIONS: Required<MarkdownLikeParseOptions> = {
  enableLatexFormula: true,
  enableImages: true,
  enableTables: true,
  plugins: [],
  host: undefined as unknown as PluginHost,
};

const SPECIAL_INLINE_CHARS = new Set(["!", "[", "$", "\\", "`", "*", "_", "~"]);

function createKey(): string {
  return Math.random().toString(36).substring(2, 10);
}

function normalizeInput(input: string): string {
  return String(input || "")
    .replace(/^\uFEFF/, "")
    .replace(/\r\n?/g, "\n");
}

function mergeOptions(options: MarkdownLikeParseOptions = {}) {
  return { ...DEFAULT_OPTIONS, ...options };
}

export function resolveMarkdownPluginHost(options: MarkdownLikeParseOptions = {}): PluginHost {
  return options.host || createPluginHostSync([createCorePlugin(), ...(options.plugins || [])]);
}

export function normalizePluginMarkdownResult(
  result: unknown,
  host: PluginHost,
): PortableTextContent | null {
  if (Array.isArray(result)) return result as PortableTextContent;
  if (result && typeof result === "object" && (result as any).type === "doc") {
    return tiptapToPortableText(result as JSONContent, { host });
  }
  if (result && typeof result === "object" && Array.isArray((result as any).content)) {
    const format = (result as any).format;
    if (format === "tiptap") {
      return tiptapToPortableText((result as any).content, { host });
    }
    if (format === "portableText") return (result as any).content;
  }
  return null;
}

function sameMarks(a: string[], b: string[]): boolean {
  return a.length === b.length && a.every((value, index) => value === b[index]);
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

function findUnescaped(text: string, needle: string, from: number): number {
  let cursor = from;
  while (cursor < text.length) {
    const index = text.indexOf(needle, cursor);
    if (index === -1) return -1;
    if (!isEscaped(text, index)) return index;
    cursor = index + needle.length;
  }
  return -1;
}

function findClosingBracket(text: string, from: number): number {
  for (let index = from; index < text.length; index += 1) {
    if (text[index] === "]" && !isEscaped(text, index)) return index;
  }
  return -1;
}

function findClosingParen(text: string, from: number): number {
  let depth = 0;
  for (let index = from; index < text.length; index += 1) {
    const char = text[index];
    if (isEscaped(text, index)) continue;
    if (char === "(") depth += 1;
    if (char === ")") {
      if (depth === 0) return index;
      depth -= 1;
    }
  }
  return -1;
}

function parseDestination(raw: string): MarkdownDestination | null {
  const value = raw.trim();
  if (!value) return null;

  const quoted = value.match(/^<([^>]+)>(?:\s+["']([^"']+)["'])?$/);
  if (quoted) {
    return { href: quoted[1], title: quoted[2] };
  }

  const match = value.match(/^(\S+)(?:\s+["']([^"']+)["'])?$/);
  if (!match) return null;

  return { href: match[1], title: match[2] };
}

function findNextSpecial(text: string, from: number): number {
  for (let index = from; index < text.length; index += 1) {
    if (SPECIAL_INLINE_CHARS.has(text[index]) && !isEscaped(text, index)) {
      return index;
    }
  }
  return text.length;
}

function isWordChar(char: string | undefined): boolean {
  return Boolean(char && /[A-Za-z0-9]/.test(char));
}

function canOpenEmphasis(text: string, index: number, marker: "*" | "_"): boolean {
  const next = text[index + 1];
  if (!next || /\s/.test(next)) return false;
  if (marker === "_" && isWordChar(text[index - 1]) && isWordChar(next)) return false;
  return true;
}

function createTextBlock(
  children: PortableTextChild[],
  markDefs: PortableTextMarkDef[],
  style: PortableTextBlockStyle = "normal",
) {
  return {
    _key: createKey(),
    _type: "block",
    style,
    children: children.length
      ? children
      : [{ _key: createKey(), _type: "span", text: "", marks: [] }],
    markDefs,
  };
}

function isOnlyImageBlock(children: PortableTextChild[]): boolean {
  const meaningful = children.filter((child: any) => {
    return child._type !== "span" || String(child.text || "").trim() !== "";
  });
  return meaningful.length === 1 && meaningful[0]?._type === "image";
}

function markOnlyImageAsBlock(children: PortableTextChild[]) {
  if (!isOnlyImageBlock(children)) return;
  const image = children.find((child: any) => child._type === "image") as any;
  if (!image) return;
  image.display = "block";
  image.styles = {
    ...(image.styles || {}),
    display: "block",
    alignment: image.alignment || image.styles?.alignment || "center",
  };
}

class InlineParser {
  private markDefs: PortableTextMarkDef[] = [];
  private options: Required<MarkdownLikeParseOptions>;

  constructor(options: Required<MarkdownLikeParseOptions>) {
    this.options = options;
  }

  parse(text: string): InlineParseResult {
    const children = this.parseSegment(text, []);
    return { children, markDefs: this.markDefs };
  }

  private parseSegment(text: string, marks: string[]): PortableTextChild[] {
    const children: PortableTextChild[] = [];
    let index = 0;

    while (index < text.length) {
      if (text.startsWith("![", index)) {
        const image = this.parseImage(text, index);
        if (image) {
          if (this.options.enableImages) {
            children.push(image.child);
          } else {
            this.pushText(children, image.raw, marks);
          }
          index = image.end;
          continue;
        }
      }

      if (text[index] === "[") {
        const link = this.parseLink(text, index, marks);
        if (link) {
          children.push(...link.children);
          index = link.end;
          continue;
        }
      }

      const displayDollar = this.parseDelimitedFormula(text, index, "$$", "$$", "block");
      if (displayDollar) {
        this.pushFormulaOrText(children, displayDollar, marks);
        index = displayDollar.end;
        continue;
      }

      const displayBracket = this.parseDelimitedFormula(text, index, "\\[", "\\]", "block");
      if (displayBracket) {
        this.pushFormulaOrText(children, displayBracket, marks);
        index = displayBracket.end;
        continue;
      }

      const inlineParen = this.parseDelimitedFormula(text, index, "\\(", "\\)", "inline");
      if (inlineParen) {
        this.pushFormulaOrText(children, inlineParen, marks);
        index = inlineParen.end;
        continue;
      }

      const inlineDollar = this.parseInlineDollarFormula(text, index);
      if (inlineDollar) {
        this.pushFormulaOrText(children, inlineDollar, marks);
        index = inlineDollar.end;
        continue;
      }

      const code = this.parseDelimitedText(text, index, "`");
      if (code) {
        this.pushText(children, code.inner, [...marks, "code"]);
        index = code.end;
        continue;
      }

      const strike = this.parseDelimitedText(text, index, "~~");
      if (strike) {
        children.push(...this.parseSegment(strike.inner, [...marks, "strike"]));
        index = strike.end;
        continue;
      }

      const boldStar = this.parseDelimitedText(text, index, "**");
      if (boldStar) {
        children.push(...this.parseSegment(boldStar.inner, [...marks, "strong"]));
        index = boldStar.end;
        continue;
      }

      const boldUnderscore = this.parseDelimitedText(text, index, "__");
      if (boldUnderscore) {
        children.push(...this.parseSegment(boldUnderscore.inner, [...marks, "strong"]));
        index = boldUnderscore.end;
        continue;
      }

      if ((text[index] === "*" || text[index] === "_") && canOpenEmphasis(text, index, text[index] as "*" | "_")) {
        const em = this.parseDelimitedText(text, index, text[index]);
        if (em) {
          children.push(...this.parseSegment(em.inner, [...marks, "em"]));
          index = em.end;
          continue;
        }
      }

      const next = findNextSpecial(text, index + 1);
      this.pushText(children, text.slice(index, next), marks);
      index = next;
    }

    return children;
  }

  private pushText(children: PortableTextChild[], text: string, marks: string[]) {
    if (!text) return;

    const last = children[children.length - 1] as any;
    if (last?._type === "span" && sameMarks(last.marks || [], marks)) {
      last.text += text;
      return;
    }

    children.push({
      _key: createKey(),
      _type: "span",
      text,
      marks: [...marks],
    } as PortableTextChild);
  }

  private addLinkMarkDef(destination: MarkdownDestination): string {
    const sameLink = this.markDefs.find((mark: any) => {
      return mark._type === "link" && mark.href === destination.href && mark.title === destination.title;
    });
    if (sameLink) return sameLink._key;

    const key = createKey();
    this.markDefs.push({
      _key: key,
      _type: "link",
      href: destination.href,
      title: destination.title || "",
      blank: true,
    } as PortableTextMarkDef);
    return key;
  }

  private parseImage(text: string, start: number) {
    const labelEnd = findClosingBracket(text, start + 2);
    if (labelEnd === -1 || text[labelEnd + 1] !== "(") return null;
    const destinationEnd = findClosingParen(text, labelEnd + 2);
    if (destinationEnd === -1) return null;

    const destination = parseDestination(text.slice(labelEnd + 2, destinationEnd));
    if (!destination) return null;

    const caption = text.slice(start + 2, labelEnd);
    const raw = text.slice(start, destinationEnd + 1);
    return {
      raw,
      end: destinationEnd + 1,
      child: {
        _key: createKey(),
        _type: "image",
        src: destination.href,
        asset: null,
        caption,
        alt: caption,
        display: "inline",
        alignment: "center",
        width: "auto",
        height: "auto",
        styles: {
          display: "inline",
          alignment: "center",
          width: "auto",
          height: "auto",
        },
      } as PortableTextChild,
    };
  }

  private parseLink(text: string, start: number, marks: string[]) {
    const labelEnd = findClosingBracket(text, start + 1);
    if (labelEnd === -1 || text[labelEnd + 1] !== "(") return null;
    const destinationEnd = findClosingParen(text, labelEnd + 2);
    if (destinationEnd === -1) return null;

    const destination = parseDestination(text.slice(labelEnd + 2, destinationEnd));
    if (!destination) return null;

    const key = this.addLinkMarkDef(destination);
    const label = text.slice(start + 1, labelEnd);
    return {
      end: destinationEnd + 1,
      children: this.parseSegment(label, [...marks, key]),
    };
  }

  private parseDelimitedText(text: string, start: number, delimiter: string) {
    if (!text.startsWith(delimiter, start)) return null;
    const close = findUnescaped(text, delimiter, start + delimiter.length);
    if (close === -1) return null;
    const inner = text.slice(start + delimiter.length, close);
    if (!inner) return null;
    return { inner, end: close + delimiter.length };
  }

  private parseDelimitedFormula(
    text: string,
    start: number,
    open: string,
    closeDelimiter: string,
    displayMode: "inline" | "block",
  ) {
    if (!text.startsWith(open, start)) return null;
    const close = findUnescaped(text, closeDelimiter, start + open.length);
    if (close === -1) return null;
    const latex = text.slice(start + open.length, close).trim();
    if (!latex) return null;
    return {
      latex,
      displayMode,
      raw: text.slice(start, close + closeDelimiter.length),
      end: close + closeDelimiter.length,
    };
  }

  private parseInlineDollarFormula(text: string, start: number) {
    if (text[start] !== "$" || text[start + 1] === "$") return null;
    const close = findUnescaped(text, "$", start + 1);
    if (close === -1) return null;
    const latex = text.slice(start + 1, close).trim();
    if (!latex) return null;
    return {
      latex,
      displayMode: "inline" as const,
      raw: text.slice(start, close + 1),
      end: close + 1,
    };
  }

  private pushFormulaOrText(
    children: PortableTextChild[],
    formula: { latex: string; displayMode: "inline" | "block"; raw: string },
    marks: string[],
  ) {
    if (!this.options.enableLatexFormula) {
      this.pushText(children, formula.raw, marks);
      return;
    }

    children.push({
      _key: createKey(),
      _type: "latexFormula",
      latex: formula.latex,
      displayMode: formula.displayMode,
      subject: "math",
      title: "",
      source: "markdown",
      styles: {},
    } as PortableTextChild);
  }
}

function parseInline(text: string, options: Required<MarkdownLikeParseOptions>): InlineParseResult {
  return new InlineParser(options).parse(text);
}

function createBlockFromLine(
  rawLine: string,
  options: Required<MarkdownLikeParseOptions>,
) {
  const heading = rawLine.match(/^\s{0,3}(#{1,6})\s+(.+?)\s*#*\s*$/);
  if (heading) {
    const parsed = parseInline(heading[2], options);
    return createTextBlock(parsed.children, parsed.markDefs, `h${heading[1].length}` as PortableTextBlockStyle);
  }

  const quote = rawLine.match(/^\s{0,3}>\s?(.*)$/);
  if (quote) {
    const parsed = parseInline(quote[1], options);
    return createTextBlock(parsed.children, parsed.markDefs, "blockquote");
  }

  const parsed = parseInline(rawLine, options);
  markOnlyImageAsBlock(parsed.children);
  return createTextBlock(parsed.children, parsed.markDefs, "normal");
}

function isHorizontalRule(line: string): boolean {
  return /^\s{0,3}(([-*_])\s*){3,}$/.test(line);
}

function matchListItem(line: string) {
  const bullet = line.match(/^\s{0,3}[-+*]\s+(.+)$/);
  if (bullet) return { type: "bulletList" as const, text: bullet[1] };

  const ordered = line.match(/^\s{0,3}\d+[.)]\s+(.+)$/);
  if (ordered) return { type: "orderedList" as const, text: ordered[1] };

  return null;
}

function parseList(
  lines: string[],
  start: number,
  options: Required<MarkdownLikeParseOptions>,
) {
  const first = matchListItem(lines[start]);
  if (!first) return null;

  const children: any[] = [];
  let index = start;

  while (index < lines.length) {
    const item = matchListItem(lines[index]);
    if (!item || item.type !== first.type) break;

    const block = createBlockFromLine(item.text, options);
    children.push({
      _key: createKey(),
      _type: "listItem",
      children: [block],
    });
    index += 1;
  }

  return {
    next: index,
    block: {
      _key: createKey(),
      _type: first.type,
      children,
    },
  };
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

function isTableSeparator(line: string): boolean {
  const cells = splitTableRow(line);
  return cells.length > 0 && cells.every((cell) => /^:?-{3,}:?$/.test(cell.trim()));
}

function isLikelyTableRow(line: string): boolean {
  return line.includes("|") && splitTableRow(line).length > 1;
}

function parseTable(
  lines: string[],
  start: number,
  options: Required<MarkdownLikeParseOptions>,
) {
  if (!options.enableTables) return null;
  if (!isLikelyTableRow(lines[start]) || !lines[start + 1] || !isTableSeparator(lines[start + 1])) {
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
    block: {
      _key: createKey(),
      _type: "table",
      rows: rows.map((row, rowIndex) => ({
        _key: createKey(),
        _type: "tableRow",
        cells: Array.from({ length: columnCount }, (_, cellIndex) => {
          const cellText = row[cellIndex] || "";
          return {
            _key: createKey(),
            _type: "tableCell",
            type: rowIndex === 0 ? "header" : "cell",
            colspan: 1,
            rowspan: 1,
            content: [createBlockFromLine(cellText, options)],
          };
        }),
      })),
    },
  };
}

function parseFence(
  lines: string[],
  start: number,
  options: Required<MarkdownLikeParseOptions>,
) {
  const open = lines[start].match(/^\s{0,3}(```|~~~)/);
  if (!open) return null;

  const delimiter = open[1];
  const blocks = [];
  let index = start + 1;
  while (index < lines.length && !lines[index].trim().startsWith(delimiter)) {
    const parsed = parseInline(lines[index], options);
    parsed.children.forEach((child: any) => {
      if (child._type === "span") {
        child.marks = Array.from(new Set([...(child.marks || []), "code"]));
      }
    });
    blocks.push(createTextBlock(parsed.children, parsed.markDefs, "normal"));
    index += 1;
  }

  return {
    next: index < lines.length ? index + 1 : index,
    blocks,
  };
}

function parseDisplayFormulaLines(lines: string[], start: number) {
  const trimmed = lines[start].trim();
  const delimiter = trimmed.startsWith("$$") ? "$$" : trimmed.startsWith("\\[") ? "\\]" : null;
  const openLength = trimmed.startsWith("\\[") ? 2 : 2;
  if (!delimiter) return null;

  const opening = trimmed.startsWith("$$") ? "$$" : "\\[";
  let latex = trimmed.slice(openLength);
  const sameLineClose = findUnescaped(latex, delimiter, 0);
  if (sameLineClose !== -1) {
    return {
      next: start + 1,
      latex: latex.slice(0, sameLineClose).trim(),
      raw: trimmed.slice(0, openLength + sameLineClose + delimiter.length),
    };
  }

  const parts = [latex];
  let index = start + 1;
  while (index < lines.length) {
    const close = findUnescaped(lines[index], delimiter, 0);
    if (close !== -1) {
      parts.push(lines[index].slice(0, close));
      return {
        next: index + 1,
        latex: parts.join("\n").trim(),
        raw: `${opening}${parts.join("\n")}${delimiter}`,
      };
    }
    parts.push(lines[index]);
    index += 1;
  }

  return null;
}

function createFormulaBlock(latex: string) {
  return createTextBlock(
    [
      {
        _key: createKey(),
        _type: "latexFormula",
        latex,
        displayMode: "block",
        subject: "math",
        title: "",
        source: "markdown",
        styles: {},
      } as PortableTextChild,
    ],
    [],
    "normal",
  );
}

/**
 * Parses pasted Markdown-like text into the editor's Portable Text protocol.
 *
 * The parser intentionally supports the Markdown constructs common in imported
 * teaching material: headings, blockquotes, flat lists, pipe tables, images,
 * links, inline styles, code spans and LaTeX formulas.
 */
export function parseMarkdownLikeTextToPortableText(
  input: string,
  options: MarkdownLikeParseOptions = {},
): PortableTextContent {
  const text = normalizeInput(input);
  if (!text.trim()) return [];

  const host = resolveMarkdownPluginHost(options);
  const pluginResult = normalizePluginMarkdownResult(
    runPluginMarkdownHandlersSync(host, text, "markdown"),
    host,
  );
  if (pluginResult) return pluginResult;

  const mergedOptions = mergeOptions(options);
  const lines = text.split("\n");
  const blocks: any[] = [];
  let index = 0;

  while (index < lines.length) {
    const line = lines[index];
    if (!line.trim()) {
      index += 1;
      continue;
    }

    const fence = parseFence(lines, index, mergedOptions);
    if (fence) {
      blocks.push(...fence.blocks);
      index = fence.next;
      continue;
    }

    const formula = mergedOptions.enableLatexFormula ? parseDisplayFormulaLines(lines, index) : null;
    if (formula?.latex) {
      blocks.push(createFormulaBlock(formula.latex));
      index = formula.next;
      continue;
    }

    if (isHorizontalRule(line)) {
      blocks.push({ _key: createKey(), _type: "horizontalRule" });
      index += 1;
      continue;
    }

    const table = parseTable(lines, index, mergedOptions);
    if (table) {
      blocks.push(table.block);
      index = table.next;
      continue;
    }

    const list = parseList(lines, index, mergedOptions);
    if (list) {
      blocks.push(list.block);
      index = list.next;
      continue;
    }

    blocks.push(createBlockFromLine(line, mergedOptions));
    index += 1;
  }

  return blocks;
}

export function parseMarkdownLikeTextToTiptap(
  input: string,
  options: MarkdownLikeParseOptions = {},
): JSONContent {
  const host = resolveMarkdownPluginHost(options);
  return portableTextToTiptap(
    parseMarkdownLikeTextToPortableText(input, { ...options, host }),
    { host },
  );
}

export function shouldParseAsMarkdownLikeText(input: string): boolean {
  const text = normalizeInput(input).trim();
  if (!text) return false;

  return [
    /^#{1,6}\s+\S/m,
    /^\s{0,3}>\s+\S/m,
    /^\s{0,3}[-+*]\s+\S/m,
    /^\s{0,3}\d+[.)]\s+\S/m,
    /^\s{0,3}(```|~~~)/m,
    /^\s{0,3}\|?.+\|.+\n\s{0,3}\|?\s*:?-{3,}:?\s*\|/m,
    /!\[[^\]]*]\([^)]+\)/,
    /\[[^\]]+]\([^)]+\)/,
    /(^|[^\\])\$\$[\s\S]+?\$\$/,
    /(^|[^\\])\$[^$\n]+\$/,
    /\\\([^\n]+?\\\)/,
    /\\\[[\s\S]+?\\\]/,
    /(\*\*|__)[\s\S]+?\1/,
    /~~[\s\S]+?~~/,
    /(^|[^\\])`[^`\n]+`/,
  ].some((pattern) => pattern.test(text));
}
