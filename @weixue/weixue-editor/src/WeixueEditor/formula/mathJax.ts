import type { FormulaDisplayMode } from "./types";

let loadingPromise: Promise<any> | null = null;

declare global {
  interface Window {
    MathJax?: any;
  }
}

function configureMathJax() {
  if (window.MathJax) return;
  window.MathJax = {
    loader: { load: ["[tex]/mhchem"] },
    tex: {
      packages: { "[+]": ["mhchem"] },
      inlineMath: [["\\(", "\\)"], ["$", "$"]],
      displayMath: [["\\[", "\\]"], ["$$", "$$"]],
      processEscapes: true,
      macros: {
        placeholder: "\\square",
      },
    },
    options: {
      enableMenu: false,
    },
    startup: {
      typeset: false,
    },
  };
}

export function ensureMathJax(): Promise<any> {
  if (typeof window === "undefined") return Promise.resolve(null);
  if (window.MathJax?.typesetPromise) return Promise.resolve(window.MathJax);
  if (loadingPromise) return loadingPromise;

  configureMathJax();
  loadingPromise = new Promise((resolve, reject) => {
    const existing = document.querySelector<HTMLScriptElement>("script[data-wxe-mathjax]");
    if (existing) {
      existing.addEventListener("load", () => resolve(window.MathJax));
      existing.addEventListener("error", reject);
      return;
    }

    const script = document.createElement("script");
    script.src = "https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-chtml.js";
    script.async = true;
    script.dataset.wxeMathjax = "true";
    script.onload = () => resolve(window.MathJax);
    script.onerror = reject;
    document.head.appendChild(script);
  });

  return loadingPromise;
}

export function latexToDelimitedText(latex: string, displayMode: FormulaDisplayMode = "inline") {
  const source = latex || "";
  if (displayMode === "block") return `\\[${source}\\]`;
  return `\\(${source}\\)`;
}

export async function typesetLatexElement(
  element: HTMLElement | null,
  latex: string,
  displayMode: FormulaDisplayMode = "inline",
) {
  if (!element) return;
  element.textContent = latexToDelimitedText(latex, displayMode);

  try {
    const mathJax = await ensureMathJax();
    if (mathJax?.typesetPromise) {
      await mathJax.typesetPromise([element]);
    }
  } catch (error) {
    element.textContent = latex || "";
    element.classList.add("WXE-latex-render-error");
  }
}

