import katex from "katex";
import "katex/contrib/mhchem";
import "katex/dist/katex.min.css";
import type { FormulaDisplayMode } from "./types";

function normalizeLatexForRender(latex: string): string {
  return String(latex || "").replace(/\\placeholder(?:\{[^{}]*\})?/g, "\\Box");
}

function escapeHtml(value: string): string {
  return String(value || "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;");
}

function isEscaped(source: string, index: number): boolean {
  let slashCount = 0;
  for (let i = index - 1; i >= 0 && source[i] === "\\"; i -= 1) slashCount += 1;
  return slashCount % 2 === 1;
}

function findDelimiter(source: string, delimiter: string, start: number): number {
  for (let index = start; index < source.length; index += 1) {
    if (source.startsWith(delimiter, index) && !isEscaped(source, index)) return index;
  }
  return -1;
}

function stripWrappingDelimiters(source: string): { source: string; displayMode?: FormulaDisplayMode } {
  const trimmed = source.trim();
  if (trimmed.startsWith("$$") && trimmed.endsWith("$$") && findDelimiter(trimmed, "$$", 2) === trimmed.length - 2) {
    return { source: trimmed.slice(2, -2).trim(), displayMode: "block" };
  }
  if (trimmed.startsWith("$") && trimmed.endsWith("$") && findDelimiter(trimmed, "$", 1) === trimmed.length - 1) {
    return { source: trimmed.slice(1, -1).trim(), displayMode: "inline" };
  }
  if (trimmed.startsWith("\\[") && trimmed.endsWith("\\]")) {
    return { source: trimmed.slice(2, -2).trim(), displayMode: "block" };
  }
  if (trimmed.startsWith("\\(") && trimmed.endsWith("\\)")) {
    return { source: trimmed.slice(2, -2).trim(), displayMode: "inline" };
  }
  return { source };
}

function renderMathSource(source: string, displayMode: FormulaDisplayMode): string {
  if (!source) return "";

  try {
    return katex.renderToString(source, {
      displayMode: displayMode === "block",
      throwOnError: false,
      strict: false,
      trust: false,
      output: "htmlAndMathml",
      macros: {
        "\\placeholder": "\\Box",
      },
    });
  } catch (error) {
    return `<span class="WXE-latex-render-error">${escapeHtml(source)}</span>`;
  }
}

function renderTextSegment(text: string): string {
  if (!text) return "";
  return `<span class="WXE-latex-mixed-text">${escapeHtml(text)}</span>`;
}

function renderDelimitedLatex(source: string): string | null {
  let index = 0;
  let output = "";
  let hasDelimiter = false;

  while (index < source.length) {
    const displayStart = findDelimiter(source, "$$", index);
    const inlineStart = findDelimiter(source, "$", index);
    const parenStart = findDelimiter(source, "\\(", index);
    const bracketStart = findDelimiter(source, "\\[", index);
    const starts = [
      displayStart >= 0 ? { index: displayStart, open: "$$", close: "$$", mode: "block" as FormulaDisplayMode } : null,
      inlineStart >= 0 ? { index: inlineStart, open: "$", close: "$", mode: "inline" as FormulaDisplayMode } : null,
      parenStart >= 0 ? { index: parenStart, open: "\\(", close: "\\)", mode: "inline" as FormulaDisplayMode } : null,
      bracketStart >= 0 ? { index: bracketStart, open: "\\[", close: "\\]", mode: "block" as FormulaDisplayMode } : null,
    ].filter(Boolean) as Array<{ index: number; open: string; close: string; mode: FormulaDisplayMode }>;

    starts.sort((a, b) => a.index - b.index || b.open.length - a.open.length);
    const next = starts[0];
    if (!next) {
      output += renderTextSegment(source.slice(index));
      break;
    }

    output += renderTextSegment(source.slice(index, next.index));
    const closeIndex = findDelimiter(source, next.close, next.index + next.open.length);
    if (closeIndex < 0) {
      output += renderTextSegment(source.slice(next.index));
      break;
    }

    hasDelimiter = true;
    const math = source.slice(next.index + next.open.length, closeIndex).trim();
    output += renderMathSource(normalizeLatexForRender(math), next.mode);
    index = closeIndex + next.close.length;
  }

  return hasDelimiter ? `<span class="WXE-latex-mixed">${output}</span>` : null;
}

export function renderLatexHtml(latex: string, displayMode: FormulaDisplayMode = "inline"): string {
  const rawSource = String(latex || "").trim();
  if (!rawSource) return "";

  const wrapped = stripWrappingDelimiters(rawSource);
  if (wrapped.source !== rawSource) {
    return renderMathSource(normalizeLatexForRender(wrapped.source), wrapped.displayMode || displayMode);
  }

  const mixed = renderDelimitedLatex(rawSource);
  if (mixed) return mixed;

  const source = normalizeLatexForRender(rawSource).trim();
  return renderMathSource(source, displayMode);
}

export function renderLatexElement(
  element: HTMLElement | null,
  latex: string,
  displayMode: FormulaDisplayMode = "inline",
): void {
  if (!element) return;
  element.innerHTML = renderLatexHtml(latex, displayMode);
}
