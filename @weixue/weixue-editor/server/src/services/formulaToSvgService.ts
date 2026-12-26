import { createHash } from "node:crypto";
import { mathjax } from "@mathjax/src/js/mathjax.js";
import { liteAdaptor } from "@mathjax/src/js/adaptors/liteAdaptor.js";
import { RegisterHTMLHandler } from "@mathjax/src/js/handlers/html.js";
import { TeX } from "@mathjax/src/js/input/tex.js";
import type TexError from "@mathjax/src/js/input/tex/TexError.js";
import "@mathjax/src/js/input/tex/ams/AmsConfiguration.js";
import "@mathjax/src/js/input/tex/base/BaseConfiguration.js";
import "@mathjax/src/js/input/tex/mhchem/MhchemConfiguration.js";
import "@mathjax/src/js/input/tex/newcommand/NewcommandConfiguration.js";
import "@mathjax/src/js/input/tex/noundefined/NoUndefinedConfiguration.js";
import { SVG } from "@mathjax/src/js/output/svg.js";
import "@mathjax/src/js/util/asyncLoad/esm.js";
import baseConfig from "../config/base-config.js";
import { HttpError } from "../utils/http/httpError.js";
import { FormulaSvgCache } from "./formulaSvgCache.js";

const EM_SIZE = 16;
const EX_SIZE = 8;
const CJK_TEXT_PATTERN = /[\u2e80-\u9fff\uf900-\ufaff]/u;
const DISPLAY_STYLE_PATTERN = /^\\(?:displaystyle|textstyle|scriptstyle|scriptscriptstyle)\b/;
const CJK_FONT_FAMILY =
  "PingFang SC, Microsoft YaHei, Noto Sans CJK SC, Source Han Sans SC, sans-serif";

const adaptor = liteAdaptor({
  fontSize: EM_SIZE,
  cjkCharWidth: 1,
});

RegisterHTMLHandler(adaptor);

const tex = new TeX({
  packages: ["base", "ams", "newcommand", "noundefined", "mhchem"],
  maxBuffer: 5 * 1024,
  maxMacros: 500,
  maxTemplateSubtitutions: 5_000,
  formatError(_jax: unknown, error: TexError) {
    throw new Error(error.message);
  },
});

const svgOutput = new SVG({
  // Each response must contain its own glyph paths; a global cache would make
  // the returned SVG depend on markup outside the image.
  fontCache: "local",
  exFactor: EX_SIZE / EM_SIZE,
  // MathJax 4 splits inline formulas into several sibling SVG elements by
  // default. An image response must remain one self-contained SVG.
  linebreaks: {
    inline: false,
  },
});

const document = mathjax.document("", {
  InputJax: tex,
  OutputJax: svgOutput,
});

// Bump when the MathJax version, packages, fonts or rendering settings change.
const CACHE_VERSION = "mathjax-4.1.3-svg-v1";
const cache = new FormulaSvgCache();
const inFlight = new Map<string, Promise<FormulaSvgResult>>();
let renderQueue: Promise<void> = Promise.resolve();
let pendingRenders = 0;

export interface FormulaSvgResult {
  svg: string;
  cache: "MEMORY" | "DISK" | "MISS" | "COALESCED";
}

export class FormulaToSvgService {
  async formulaToSvg(formula: string, beforeRender?: () => void): Promise<FormulaSvgResult> {
    const normalized = formula.trim();
    const key = createHash("sha256").update(`${CACHE_VERSION}\0${normalized}`).digest("hex");
    const existing = inFlight.get(key);
    if (existing) return { ...(await existing), cache: "COALESCED" };

    const task = this.resolveFormula(key, normalized, beforeRender);
    inFlight.set(key, task);
    try {
      return await task;
    } finally {
      inFlight.delete(key);
    }
  }

  private async resolveFormula(key: string, formula: string, beforeRender?: () => void): Promise<FormulaSvgResult> {
    const cached = await cache.get(key);
    if (cached) return cached;
    if (pendingRenders >= baseConfig.FORMULA.MAX_PENDING_RENDERS) {
      throw new HttpError(503, "Formula render queue is full; retry shortly");
    }
    beforeRender?.();
    pendingRenders += 1;
    // The MathJax document is process-wide, so its queue must also be process-wide.
    const render = renderQueue.then(() => this.render(formula));
    renderQueue = render.then(() => undefined, () => undefined);
    let svg: string;
    try {
      svg = await render;
    } finally {
      pendingRenders -= 1;
    }
    await cache.set(key, svg);
    return { svg, cache: "MISS" };
  }

  private async render(formula: string): Promise<string> {
    const normalizedFormula = this.withDisplayStyle(formula);
    const node = await document.convertPromise(normalizedFormula, {
      display: false,
      em: EM_SIZE,
      ex: EX_SIZE,
      family: CJK_FONT_FAMILY,
    });
    const svg = adaptor.tags(node, "svg")[0];

    if (!svg) {
      throw new Error("MathJax did not produce an SVG element");
    }

    adaptor.setAttribute(svg, "aria-label", formula);
    adaptor.setStyle(svg, "color", "#000");

    // Math glyphs are paths, while characters not provided by the MathJax font
    // (notably Chinese) remain text and need an explicit system-font fallback.
    adaptor.tags(svg, "text").forEach((textNode) => {
      if (CJK_TEXT_PATTERN.test(adaptor.textContent(textNode))) {
        adaptor.setAttribute(textNode, "font-family", CJK_FONT_FAMILY);
      }
    });

    return adaptor.serializeXML(svg);
  }

  private withDisplayStyle(formula: string): string {
    const trimmedFormula = formula.trimStart();

    if (DISPLAY_STYLE_PATTERN.test(trimmedFormula)) {
      return formula;
    }

    return `\\displaystyle ${formula}`;
  }
}
