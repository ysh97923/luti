import type { FormulaDisplayMode } from "./types";
import { renderLatexHtml } from "./katex";

export function escapeHtml(value: string): string {
  return String(value || "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;");
}

export function escapeFormulaAttr(value: string): string {
  return escapeHtml(value).replace(/"/g, "&quot;");
}

export function renderLatexFallbackHtml(latex: string, displayMode: FormulaDisplayMode = "inline") {
  const tag = displayMode === "block" ? "div" : "span";
  return `<${tag} class="WXE-latex-formula WXE-latex-formula-${displayMode}" data-latex="${escapeFormulaAttr(latex)}" data-display-mode="${displayMode}">${renderLatexHtml(latex, displayMode)}</${tag}>`;
}
