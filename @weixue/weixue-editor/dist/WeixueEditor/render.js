import { u as renderLatexHtml, ar as escapeAttr, aB as layoutMetadata, ag as normalizePortableTextContent, c as createPluginHostSync, d as paragraphNumberStyleText, g as paragraphNumberGutterStyle, h as paragraphNumberGutterWidth, M as paragraphLayoutStyle, b as normalizeParagraphNumber, e as paragraphNumberStyle, f as normalizeParagraphNumberAppearance, i as paragraphNumberLabelStyle, j as paragraphNumberTextStyle, as as escapeHtml$1, q as parseColumnsLayout, aC as layoutFlowChart, n as normalizeFlowChart, aD as getFlowChartEdgePath, aE as getFlowChartEdgeLabelPoint, a5 as assignContentOptionLanes, x as findContentOptionRightRanges, y as isContentOptionRightRange, z as contentOptionLinesStyle, at as sanitizeUrl, k as normalizeImageBlankRegions, G as normalizeQuestionSequenceVariant, H as normalizeQuestionSequenceSource, I as getQuestionSequenceLabel, ac as normalizeContentOptionBlock, a7 as contentOptionMarkStyle, a6 as contentOptionLineStyle, l as imageBlankAnswerLabel, am as WeixueRenderVue, av as getEditorOriginContent, af as getEditorOriginContentCharacterCount, aw as getEditorOriginContentStats } from "./module/html-6e5ab6be.js";
import { az, ax, ay, a3, aA } from "./module/html-6e5ab6be.js";
import "vue";
import "@tiptap/core";
import "@tiptap/pm/state";
import "@tiptap/pm/view";
function escapeHtml(value) {
  return String(value || "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}
function escapeFormulaAttr(value) {
  return escapeHtml(value).replace(/"/g, "&quot;");
}
function renderLatexFallbackHtml(latex, displayMode = "inline") {
  const tag = displayMode === "block" ? "div" : "span";
  return `<${tag} class="WXE-latex-formula WXE-latex-formula-${displayMode}" data-latex="${escapeFormulaAttr(latex)}" data-display-mode="${displayMode}">${renderLatexHtml(latex, displayMode)}</${tag}>`;
}
function renderFreeLayoutHtml(value, context) {
  var _a;
  const children = context.renderChildren(Array.isArray(value.content) ? value.content : []);
  return value._type === "freeLayoutContainer" ? `<section class="wxe-free-layout-container" data-free-layout-container="${escapeAttr(value._key)}" data-free-layout-meta="${escapeAttr(JSON.stringify(layoutMetadata(value)))}">${children}</section>` : `<div class="wxe-free-layout-image" data-wrap-mode="${escapeAttr(((_a = value.wrap) == null ? void 0 : _a.mode) || "rectangular-both")}" data-free-layout-image="${escapeAttr(value._key)}">${children}</div>`;
}
function safeEnum(value, allowed, fallback) {
  const normalized = String(value ?? "");
  return allowed.includes(normalized) ? normalized : fallback;
}
function safeCssColor(value, fallback) {
  const normalized = String(value ?? "").trim();
  if (/^#[0-9a-f]{3,8}$/i.test(normalized))
    return normalized;
  if (/^(?:rgb|hsl)a?\([\d\s.,%+-]+\)$/i.test(normalized))
    return normalized;
  if (/^var\(--[a-z0-9_-]+\)$/i.test(normalized))
    return normalized;
  if (/^[a-z]+$/i.test(normalized))
    return normalized;
  return fallback;
}
function safeCssLength(value, fallback) {
  if (typeof value === "number" && Number.isFinite(value))
    return `${Math.max(0, value)}px`;
  const normalized = String(value ?? "").trim();
  if (normalized === "auto")
    return normalized;
  return /^\d+(?:\.\d+)?(?:px|%|em|rem|vh|vw)$/.test(normalized) ? normalized : fallback;
}
function safePositiveNumber(value, fallback, max = 1e5) {
  const normalized = Number(value);
  return Number.isFinite(normalized) ? Math.min(max, Math.max(0, normalized)) : fallback;
}
function WeixueRenderHtml(content, options = {}) {
  const normalizedContent = normalizePortableTextContent(content);
  if (normalizedContent.length === 0) {
    return "";
  }
  const renderOptions = {
    ...options,
    __pluginHost: createPluginHostSync(options.plugins || [], {
      onError: options.onPluginError
    })
  };
  const blocks = normalizedContent.map((block) => renderBlock(block, renderOptions));
  const gutterStyle = paragraphNumberStyleText(paragraphNumberGutterStyle(paragraphNumberGutterWidth(normalizedContent)));
  return `<div class="WXE-render-wrapper" style="white-space: pre-wrap; word-break: break-word;${gutterStyle}">${blocks.join("")}</div>`;
}
function getPluginHost(options) {
  return options.__pluginHost;
}
function createHtmlRenderContext(options, markDefs = []) {
  const host = getPluginHost(options);
  return {
    options,
    getPluginApi: (pluginId) => host.getPluginApi(pluginId),
    render: (value) => renderPluginValue(value, options, markDefs),
    renderChildren: (values) => (values || []).map((value) => renderPluginValue(value, options, markDefs)).join(""),
    escapeHtml: escapeHtml$1,
    escapeAttr,
    sanitizeUrl
  };
}
function reportHtmlRenderError(options, kind, name, cause) {
  const host = getPluginHost(options);
  host.report({
    pluginId: host.getContributionOwner(kind, name) || "@weixue/render",
    phase: "render",
    code: "PLUGIN_HTML_RENDER_FAILED",
    fatal: false,
    message: `插件 HTML renderer 执行失败：${name}`,
    cause
  });
}
function renderPluginType(value, options, markDefs = []) {
  const renderer = getPluginHost(options).htmlTypes.get(value == null ? void 0 : value._type);
  if (!renderer)
    return void 0;
  try {
    return renderer(value, createHtmlRenderContext(options, markDefs));
  } catch (cause) {
    reportHtmlRenderError(options, "html-type", (value == null ? void 0 : value._type) || "unknown", cause);
    return `<span class="WXE-plugin-render-error">${escapeHtml$1(`无法渲染：${(value == null ? void 0 : value._type) || "unknown"}`)}</span>`;
  }
}
function renderPluginMark(children, markDef, options, markDefs = []) {
  const renderer = getPluginHost(options).htmlMarks.get(markDef == null ? void 0 : markDef._type);
  if (!renderer)
    return void 0;
  try {
    return renderer(children, markDef, createHtmlRenderContext(options, markDefs));
  } catch (cause) {
    reportHtmlRenderError(options, "html-mark", (markDef == null ? void 0 : markDef._type) || "unknown", cause);
    return children;
  }
}
function renderPluginValue(value, options, markDefs = []) {
  if (Array.isArray(value))
    return value.map((entry) => renderPluginValue(entry, options, markDefs)).join("");
  if (!value || typeof value !== "object")
    return escapeHtml$1(value);
  const contributed = renderPluginType(value, options, markDefs);
  if (contributed !== void 0)
    return contributed;
  if (value._type === "span")
    return renderSpan(value, markDefs, options);
  if (["block", "image", "inlineImage", "mainImage", "audio", "video", "columns", "freeLayoutContainer", "freeLayoutImage", "flowChart", "bulletList", "orderedList", "listItem", "table", "horizontalRule"].includes(value._type)) {
    return renderBlock(value, options);
  }
  return renderNonSpanChildHtml(value, markDefs, options);
}
function renderBlock(block, options) {
  var _a, _b, _c;
  if ((_a = options.types) == null ? void 0 : _a[block._type]) {
    return options.types[block._type](block);
  }
  const pluginRendered = renderPluginType(block, options, block.markDefs || []);
  if (pluginRendered !== void 0)
    return pluginRendered;
  if (block._type === "block") {
    const blockStyle = safeEnum(block.style, ["normal", "h1", "h2", "h3", "h4", "h5", "h6", "blockquote"], "normal");
    const textAlign = safeEnum((_b = block.styles) == null ? void 0 : _b.textAlign, ["left", "center", "right", "justify"], "");
    const paragraphStyle = Object.entries(paragraphLayoutStyle(block.layoutParagraph)).map(([k, v]) => `${k}:${v}`).join(";");
    const number = normalizeParagraphNumber(block.paragraphNumber);
    const combinedStyle = [textAlign ? `text-align:${textAlign}` : "", paragraphStyle, paragraphNumberStyleText(paragraphNumberStyle(number, block.paragraphNumberStyle))].filter(Boolean).join(";");
    const styleStr = combinedStyle ? ` style="${combinedStyle}"` : "";
    const appearance = normalizeParagraphNumberAppearance(block.paragraphNumberStyle);
    const appearanceAttr = number !== null && appearance ? ` data-paragraph-number-style="${escapeAttr(JSON.stringify(appearance))}"` : "";
    const numberAttr = number === null ? "" : ` data-paragraph-number="${escapeAttr(number)}"`;
    const label = number === null ? "" : `<span data-wxe-paragraph-number-label aria-hidden="true" style="${paragraphNumberStyleText(paragraphNumberLabelStyle)}"><span style="${paragraphNumberStyleText(paragraphNumberTextStyle(appearance))}">${escapeHtml$1(number)}</span></span>`;
    return `<div class="WXE-block-${blockStyle}"${numberAttr}${appearanceAttr}${styleStr}>${label}${renderChildren(
      block.children,
      block.markDefs,
      options
    )}</div>`;
  }
  if (block._type === "image" || block._type === "inlineImage" || block._type === "mainImage") {
    return renderImage(block, options);
  }
  if (block._type === "audio") {
    return renderAudio(block);
  }
  if (block._type === "video") {
    return renderVideo(block);
  }
  if (block._type === "columns") {
    const columns = block.columns || [];
    const layout = parseColumnsLayout(((_c = block.styles) == null ? void 0 : _c.layout) || block.layout, columns.length || 2);
    const colsHtml = columns.map((col, idx) => {
      var _a2;
      const vAlign = safeEnum(((_a2 = col.styles) == null ? void 0 : _a2.verticalAlign) || col.verticalAlign, ["top", "middle", "bottom"], "top");
      let colStyle = `flex: 0 0 ${layout[idx]}%; min-width: 0; display: flex; flex-direction: row; align-items: flex-start;`;
      if (vAlign === "middle") {
        colStyle = `flex: 0 0 ${layout[idx]}%; min-width: 0; display: flex; flex-direction: row; align-items: center;`;
      } else if (vAlign === "bottom") {
        colStyle = `flex: 0 0 ${layout[idx]}%; min-width: 0; display: flex; flex-direction: row; align-items: flex-end;`;
      }
      return `<div class="WXE-column" style="${colStyle}"><div class="wxe-column-inner" style="width: 100%;">${(col.children || []).map((b) => renderBlock(b, options)).join("")}</div></div>`;
    }).join("");
    return `<div class="WXE-columns" style="display: flex; gap: 16px; width: 100%; margin: 16px 0;">${colsHtml}</div>`;
  }
  if (block._type === "freeLayoutContainer" || block._type === "freeLayoutImage") {
    return renderFreeLayoutHtml(block, createHtmlRenderContext(options, block.markDefs || []));
  }
  if (block._type === "flowChart") {
    return renderFlowChart(block, options);
  }
  if (block._type === "bulletList") {
    return `<ul class="WXE-list WXE-bullet-list" style="margin: 1em 0; padding-left: 2em; list-style-type: disc;">${(block.children || []).map((b) => renderBlock(b, options)).join("")}</ul>`;
  }
  if (block._type === "orderedList") {
    return `<ol class="WXE-list WXE-ordered-list" style="margin: 1em 0; padding-left: 2em; list-style-type: decimal;">${(block.children || []).map((b) => renderBlock(b, options)).join("")}</ol>`;
  }
  if (block._type === "listItem") {
    return `<li class="WXE-list-item" style="margin-bottom: 0.5em;">${(block.children || []).map((b) => renderBlock(b, options)).join("")}</li>`;
  }
  if (block._type === "horizontalRule") {
    return `<hr class="WXE-horizontal-rule" style="border: none; border-top: 2px solid #e2e8f0; margin: 2em 0;" />`;
  }
  if (block._type === "table") {
    const rowsHtml = (block.rows || []).map((row) => {
      var _a2;
      const cellsHtml = (row.cells || []).map((cell) => {
        var _a3, _b2, _c2, _d;
        const isHeader = cell.type === "header";
        const cellTag = isHeader ? "th" : "td";
        const bgColor = safeCssColor(((_a3 = cell.styles) == null ? void 0 : _a3.backgroundColor) || cell.backgroundColor, isHeader ? "#f5f6f7" : "transparent");
        const vAlign = safeEnum(((_b2 = cell.styles) == null ? void 0 : _b2.verticalAlign) || cell.verticalAlign, ["top", "middle", "bottom", "baseline"], "top");
        const fontWeight = isHeader ? "500" : "normal";
        const colwidth = ((_c2 = cell.styles) == null ? void 0 : _c2.colwidth) || cell.colwidth;
        let styleStr = `border: 1px solid #dee0e3; padding: 8px 12px; background-color: ${bgColor}; vertical-align: ${vAlign}; font-weight: ${fontWeight}; min-width: 50px; color: #1f2329; line-height: 1.5;`;
        if ((_d = row.styles) == null ? void 0 : _d.height) {
          styleStr += ` height: ${safeCssLength(row.styles.height, "auto")};`;
        }
        if (colwidth && colwidth.length > 0) {
          styleStr += ` width: ${safePositiveNumber(colwidth[0], 50)}px;`;
        }
        const safeColwidth = Array.isArray(colwidth) ? colwidth.map((value) => safePositiveNumber(value, 50)) : [];
        const datacolwidthStr = safeColwidth.length ? ` data-colwidth="${safeColwidth.join(",")}"` : "";
        const colspan = Math.max(1, Math.floor(safePositiveNumber(cell.colspan, 1, 100)));
        const rowspan = Math.max(1, Math.floor(safePositiveNumber(cell.rowspan, 1, 100)));
        return `<${cellTag} class="WXE-table-cell ${isHeader ? "WXE-table-header" : ""}" style="${escapeAttr(styleStr)}" colspan="${colspan}" rowspan="${rowspan}"${datacolwidthStr}>${(cell.content || []).map((b) => renderBlock(b, options)).join("")}</${cellTag}>`;
      }).join("");
      const rowStyle = ((_a2 = row.styles) == null ? void 0 : _a2.height) ? ` style="height: ${escapeAttr(safeCssLength(row.styles.height, "auto"))};"` : "";
      return `<tr class="WXE-table-row"${rowStyle}>${cellsHtml}</tr>`;
    }).join("");
    return `<div class="WXE-table-wrapper" style="overflow-x: auto; margin: 1em 0;"><table class="WXE-table" style="border-collapse: collapse; table-layout: fixed; width: 100%;"><tbody>${rowsHtml}</tbody></table></div>`;
  }
  return `<div>${renderChildren(
    block.children || [],
    block.markDefs || [],
    options
  )}</div>`;
}
function renderFlowChartInline(children = [], markDefs = [], options) {
  return children.map((child) => {
    var _a;
    if ((child == null ? void 0 : child._type) !== "normalBlank") {
      const safeChild = (child == null ? void 0 : child._type) === "span" ? { ...child, text: escapeAttr(String(child.text || "")) } : child;
      return renderChildren([safeChild], markDefs, options);
    }
    const id = String(child.id || "");
    const value = String(((_a = options.flowChartResponses) == null ? void 0 : _a[id]) || "");
    const mode = options.flowChartMode || "display";
    const width = Math.max(32, Number(child.minWidth || 96));
    const label = child.placeholder || String(child.id || child._key || "");
    const presentation = ["dotted", "underline", "box"].includes(child.presentation) ? child.presentation : "dotted";
    if (mode === "answer" || mode === "review") {
      return `<span class="WXE-flow-blank is-${presentation}" data-blank-id="${escapeAttr(id)}" data-allow-drag="${child.allowDrag !== false}" style="position:relative;display:inline-flex;min-width:${width}px;min-height:24px;box-sizing:border-box;align-items:center;justify-content:center;margin:0 3px;padding:7px 14px;border:2px solid #fecaca;border-bottom:3px solid #ef4444;border-radius:7px;color:#dc2626;background:#fff7f7;font-weight:600;line-height:1.25;"><input type="text" value="${escapeAttr(value)}"${mode === "review" || child.allowInput === false ? " disabled" : ""} aria-label="流程图填空" style="width:100%;min-width:0;height:24px;box-sizing:border-box;border:0;outline:0;padding:1px 4px;background:transparent;color:inherit;text-align:center;font:inherit;" /></span>`;
    }
    return `<span class="WXE-flow-blank is-${presentation}" data-blank-id="${escapeAttr(id)}" style="position:relative;display:inline-flex;min-width:${width}px;min-height:24px;box-sizing:border-box;align-items:center;justify-content:center;margin:0 3px;padding:7px 14px;border:2px solid #fecaca;border-bottom:3px solid #ef4444;border-radius:7px;color:#dc2626;background:#fff7f7;font-weight:600;line-height:1.25;">${escapeAttr(String(label))}</span>`;
  }).join("");
}
function renderFlowChart(block, options) {
  const chart = layoutFlowChart(normalizeFlowChart(block));
  const markerSeed = String(chart._key || "chart").replace(/[^a-zA-Z0-9_-]/g, "");
  const markerId = `wxe-flow-html-arrow-${markerSeed}`;
  const paths = chart.edges.map((edge) => {
    var _a, _b, _c;
    const path = getFlowChartEdgePath(edge, chart.nodes);
    const color = safeCssColor((_a = edge.styles) == null ? void 0 : _a.color, "#475569");
    const markerStart = edge.arrow === "both" ? ` marker-start="url(#${markerId})"` : "";
    const markerEnd = edge.arrow === "end" || edge.arrow === "both" ? ` marker-end="url(#${markerId})"` : "";
    return `<path d="${escapeAttr(path)}" fill="none" stroke="${color}" stroke-width="${safePositiveNumber((_b = edge.styles) == null ? void 0 : _b.width, 1.5, 20)}"${((_c = edge.styles) == null ? void 0 : _c.dashed) ? ' stroke-dasharray="7 5"' : ""}${markerStart}${markerEnd} vector-effect="non-scaling-stroke" />`;
  }).join("");
  const svg = `<svg class="WXE-flow-edges" viewBox="0 0 ${chart.canvas.width} ${chart.canvas.height}" preserveAspectRatio="none" aria-hidden="true" style="position:absolute;z-index:1;inset:0;width:100%;height:100%;overflow:visible;pointer-events:none;"><defs><marker id="${markerId}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" fill="context-stroke"></path></marker></defs>${paths}</svg>`;
  const nodes = chart.nodes.map((node) => {
    var _a, _b, _c, _d, _e, _f, _g, _h;
    const left = node.bounds.x / chart.canvas.width * 100;
    const top = node.bounds.y / chart.canvas.height * 100;
    const width = node.bounds.width / chart.canvas.width * 100;
    const height = node.bounds.height / chart.canvas.height * 100;
    const radius = node.shape === "roundedRectangle" ? "border-radius:8px;" : node.shape === "ellipse" ? "border-radius:50%;" : node.shape === "terminator" ? "border-radius:999px;" : "";
    const clip = node.shape === "diamond" ? "clip-path:polygon(50% 0,100% 50%,50% 100%,0 50%);padding:16px 24px;" : "";
    const borderWidth = safePositiveNumber((_a = node.styles) == null ? void 0 : _a.borderWidth, node.shape === "none" ? 0 : 1.5, 20);
    const diamondOutline = node.shape === "diamond" ? `filter:drop-shadow(0 0 ${Math.max(1, borderWidth)}px ${safeCssColor((_b = node.styles) == null ? void 0 : _b.borderColor, "#64748b")});` : "";
    const borderColor = safeCssColor((_c = node.styles) == null ? void 0 : _c.borderColor, "#64748b");
    const backgroundColor = safeCssColor((_d = node.styles) == null ? void 0 : _d.backgroundColor, node.shape === "none" ? "transparent" : "#fff");
    const color = safeCssColor((_e = node.styles) == null ? void 0 : _e.color, "#0f172a");
    const textAlign = safeEnum((_f = node.styles) == null ? void 0 : _f.textAlign, ["left", "center", "right"], "center");
    const fontSize = safePositiveNumber((_g = node.styles) == null ? void 0 : _g.fontSize, 16, 200);
    const fontWeight = safePositiveNumber((_h = node.styles) == null ? void 0 : _h.fontWeight, 400, 1e3);
    const style = `position:absolute;z-index:2;display:flex;box-sizing:border-box;align-items:center;justify-content:center;left:${left}%;top:${top}%;width:${width}%;height:${height}%;padding:6px 10px;border:${borderWidth}px solid ${borderColor};background:${backgroundColor};color:${color};text-align:${textAlign};font-size:${fontSize}px;font-weight:${fontWeight};line-height:1.35;overflow:visible;${radius}${clip}${diamondOutline}`;
    return `<div class="WXE-flow-node is-${escapeAttr(node.shape)}" data-node-key="${escapeAttr(node._key)}" style="${escapeAttr(style)}"><div style="width:100%;white-space:pre-wrap;overflow-wrap:anywhere;">${renderFlowChartInline(node.children, node.markDefs, options)}</div></div>`;
  }).join("");
  const labels = chart.edges.filter((edge) => {
    var _a, _b;
    return (_b = (_a = edge.label) == null ? void 0 : _a.children) == null ? void 0 : _b.length;
  }).map((edge) => {
    var _a, _b;
    const point = getFlowChartEdgeLabelPoint(edge, chart.nodes);
    return `<div class="WXE-flow-edge-label" data-edge-key="${escapeAttr(edge._key)}" style="position:absolute;z-index:3;left:${point.x / chart.canvas.width * 100}%;top:${point.y / chart.canvas.height * 100}%;transform:translate(-50%,-50%);padding:2px 5px;background:#fff;white-space:pre-wrap;">${renderFlowChartInline(((_a = edge.label) == null ? void 0 : _a.children) || [], ((_b = edge.label) == null ? void 0 : _b.markDefs) || [], options)}</div>`;
  }).join("");
  const answerBank = options.flowChartMode === "answer" && chart.answerBank.length ? `<div class="WXE-flow-answer-bank" style="display:flex;align-items:center;flex-wrap:wrap;gap:8px;margin-top:12px;padding:10px 12px;border:1px solid #e2e8f0;border-radius:8px;background:#f8fafc;"><span style="color:#475569;font-size:13px;">备选答案</span>${chart.answerBank.map((item) => `<button type="button" draggable="true" data-flow-answer-value="${escapeAttr(item.value)}" style="border:1px solid #93c5fd;border-radius:6px;padding:5px 10px;background:#eff6ff;color:#1d4ed8;">${escapeAttr(item.label)}</button>`).join("")}</div>` : "";
  return `<div class="WXE-flow-chart" data-flow-chart-version="2" style="width:100%;overflow-x:auto;"><div class="WXE-flow-canvas" style="position:relative;width:100%;min-width:560px;aspect-ratio:${chart.canvas.width}/${chart.canvas.height};overflow:hidden;background:#fff;">${svg}${nodes}${labels}</div>${answerBank}</div>`;
}
function renderChildren(children, markDefs = [], options) {
  if (!children || !children.length) {
    return "<br>";
  }
  if (children.every((child) => child._type === "span" && !child.text)) {
    return "<br>";
  }
  if (hasContentOptionMarks(markDefs)) {
    return renderChildrenWithContentOptions(children, markDefs, options);
  }
  return children.map((child) => {
    var _a, _b, _c;
    if ((_a = options.types) == null ? void 0 : _a[child._type]) {
      return options.types[child._type](child);
    }
    const pluginRendered = renderPluginType(child, options, markDefs);
    if (pluginRendered !== void 0)
      return pluginRendered;
    switch (child._type) {
      case "span":
        return renderSpan(child, markDefs, options);
      case "blank":
        return renderBlank(child);
      case "wordBlank":
        return renderWordBlank(child);
      case "dropdownBlank":
        return renderDropdownBlank(child, options);
      case "normalBlank":
        return renderNormalBlank(child);
      case "questionSequence":
        return renderQuestionSequence(child, options);
      case "contentOptionBlock":
        return renderContentOptionBlock(child);
      case "insertSquare":
        return renderSquare(child);
      case "latexFormula":
        return renderLatexFormula(child);
      case "paragraphMarker":
        return renderMarker(child);
      case "image":
      case "inlineImage":
      case "mainImage":
        return renderImage(child, options);
      case "audio":
        return renderAudio(child);
      case "video":
        return renderVideo(child);
      case "code":
        return `<pre><code>${escapeHtml$1(child.code)}</code></pre>`;
      case "columns": {
        const columns = child.columns || [];
        const layout = parseColumnsLayout(((_b = child.styles) == null ? void 0 : _b.layout) || child.layout, columns.length || 2);
        const colsHtml = columns.map((col, idx) => {
          var _a2;
          const vAlign = safeEnum(((_a2 = col.styles) == null ? void 0 : _a2.verticalAlign) || col.verticalAlign, ["top", "middle", "bottom"], "top");
          let colStyle = `flex: 0 0 ${layout[idx]}%; min-width: 0; display: flex; flex-direction: row; align-items: flex-start;`;
          if (vAlign === "middle") {
            colStyle = `flex: 0 0 ${layout[idx]}%; min-width: 0; display: flex; flex-direction: row; align-items: center;`;
          } else if (vAlign === "bottom") {
            colStyle = `flex: 0 0 ${layout[idx]}%; min-width: 0; display: flex; flex-direction: row; align-items: flex-end;`;
          }
          return `<div class="WXE-column" style="${colStyle}"><div class="wxe-column-inner" style="width: 100%;">${(col.children || []).map((b) => renderBlock(b, options)).join("")}</div></div>`;
        }).join("");
        return `<div class="WXE-columns" style="display: flex; gap: 16px; width: 100%; margin: 16px 0;">${colsHtml}</div>`;
      }
      case "freeLayoutContainer":
      case "freeLayoutImage":
        return renderFreeLayoutHtml(child, createHtmlRenderContext(options, markDefs));
      case "flowChart":
        return renderBlock(child, options);
      case "column": {
        const vAlign = safeEnum(((_c = child.styles) == null ? void 0 : _c.verticalAlign) || child.verticalAlign, ["top", "middle", "bottom"], "top");
        let colStyle = `display: flex; flex-direction: row; align-items: flex-start;`;
        if (vAlign === "middle") {
          colStyle = `display: flex; flex-direction: row; align-items: center;`;
        } else if (vAlign === "bottom") {
          colStyle = `display: flex; flex-direction: row; align-items: flex-end;`;
        }
        return `<div class="WXE-column" style="${colStyle}"><div class="wxe-column-inner" style="width: 100%;">${renderChildren(child.children || [], [], options)}</div></div>`;
      }
      case "bulletList":
      case "orderedList":
      case "listItem":
      case "table":
        return renderBlock(child, options);
      default:
        return escapeHtml$1(child.text || "");
    }
  }).join("");
}
function hasContentOptionMarks(markDefs = []) {
  return markDefs.some((markDef) => (markDef == null ? void 0 : markDef._type) === "contentOptionBlock");
}
function getContentOptionDefMap(markDefs = []) {
  const map = /* @__PURE__ */ new Map();
  markDefs.forEach((markDef) => {
    if ((markDef == null ? void 0 : markDef._type) !== "contentOptionBlock")
      return;
    const group = normalizeContentOptionBlock(markDef);
    map.set(group._key, group);
    if (markDef._key)
      map.set(markDef._key, group);
  });
  return map;
}
function getContentOptionRenderText(child) {
  if ((child == null ? void 0 : child._type) === "span")
    return String(child.text || "");
  if ((child == null ? void 0 : child._type) === "latexFormula")
    return String(child.latex || child.title || "");
  return "";
}
function splitInlineRenderText(text) {
  return String(text || "").match(/\S+\s*|\s+/g) || [text];
}
function renderNonSpanChildHtml(child, markDefs, options) {
  var _a;
  if ((_a = options.types) == null ? void 0 : _a[child._type]) {
    return options.types[child._type](child);
  }
  const pluginRendered = renderPluginType(child, options, markDefs);
  if (pluginRendered !== void 0)
    return pluginRendered;
  switch (child._type) {
    case "blank":
      return renderBlank(child);
    case "wordBlank":
      return renderWordBlank(child);
    case "dropdownBlank":
      return renderDropdownBlank(child, options);
    case "normalBlank":
      return renderNormalBlank(child);
    case "questionSequence":
      return renderQuestionSequence(child, options);
    case "contentOptionBlock":
      return renderContentOptionBlock(child);
    case "insertSquare":
      return renderSquare(child);
    case "latexFormula":
      return renderLatexFormula(child);
    case "paragraphMarker":
      return renderMarker(child);
    case "image":
    case "inlineImage":
    case "mainImage":
      return renderImage(child, options);
    case "audio":
      return renderAudio(child);
    case "video":
      return renderVideo(child);
    case "code":
      return `<pre><code>${escapeHtml$1(child.code)}</code></pre>`;
    case "freeLayoutContainer":
    case "freeLayoutImage":
      return renderFreeLayoutHtml(child, createHtmlRenderContext(options, markDefs));
    case "columns":
    case "flowChart":
    case "bulletList":
    case "orderedList":
    case "listItem":
    case "table":
      return renderBlock(child, options);
    case "column":
      return `<div class="WXE-column"><div class="wxe-column-inner" style="width: 100%;">${renderChildren(child.children || [], markDefs, options)}</div></div>`;
    default:
      return escapeHtml$1(child.text || "");
  }
}
function renderTextWithNonContentMarks(text, marks = [], markDefs, options) {
  const markDefMap = new Map((markDefs == null ? void 0 : markDefs.map((m) => [m._key, m])) || []);
  return marks.reduce((acc, markKey) => {
    var _a;
    const markDef = markDefMap.get(markKey);
    if ((markDef == null ? void 0 : markDef._type) === "contentOptionBlock")
      return acc;
    if ((_a = options.mark) == null ? void 0 : _a[markKey]) {
      return options.mark[markKey](acc, markDef);
    }
    const pluginRendered = renderPluginMark(acc, markDef, options, markDefs);
    if (pluginRendered !== void 0)
      return pluginRendered;
    switch (markKey) {
      case "strong":
        return `<strong>${acc}</strong>`;
      case "em":
        return `<em>${acc}</em>`;
      case "underline":
        return `<u>${acc}</u>`;
      case "strike":
        return `<s>${acc}</s>`;
      case "code":
        return `<code>${acc}</code>`;
      default:
        if (markKey.startsWith("color:"))
          return `<span style="color: ${safeCssColor(markKey.replace("color:", ""), "inherit")}">${acc}</span>`;
        if (markKey.startsWith("bg:"))
          return `<span style="background-color: ${safeCssColor(markKey.replace("bg:", ""), "transparent")}">${acc}</span>`;
        if (markKey.startsWith("valign:"))
          return `<span style="vertical-align: ${safeEnum(markKey.replace("valign:", ""), ["baseline", "sub", "super", "top", "text-top", "middle", "bottom", "text-bottom"], "baseline")}">${acc}</span>`;
        if (markDef && markDef._type === "link" && markDef.href) {
          const href = sanitizeUrl(markDef.href);
          if (!href)
            return acc;
          const targetAttr = markDef.blank === false ? "" : ` target="_blank" rel="noopener noreferrer"`;
          const titleAttr = markDef.title ? ` title="${escapeAttr(markDef.title)}"` : "";
          return `<a href="${href}"${titleAttr}${targetAttr}>${acc}</a>`;
        }
        if (markDef && markDef._type === "questionHighlight") {
          return `<mark class="toefl-highlight" data-highlight-id="${escapeAttr(markDef._key)}" style="background-color: #fef3c7; padding: 0 2px; border-radius: 2px;">${acc}</mark>`;
        }
        return acc;
    }
  }, text);
}
function renderChildrenWithContentOptions(children, markDefs, options) {
  const contentOptionMap = getContentOptionDefMap(markDefs);
  const intervals = /* @__PURE__ */ new Map();
  let cursor = 0;
  children.forEach((child) => {
    const text = getContentOptionRenderText(child);
    if (!text)
      return;
    const start = cursor;
    const end = start + text.length;
    cursor = end;
    (child.marks || []).forEach((markKey) => {
      const group = contentOptionMap.get(markKey);
      if (!group || !text)
        return;
      const cached = intervals.get(group._key) || {
        group,
        start,
        end,
        textParts: []
      };
      cached.start = Math.min(cached.start, start);
      cached.end = Math.max(cached.end, end);
      cached.textParts.push(text);
      intervals.set(group._key, cached);
    });
  });
  const laneMap = new Map(
    assignContentOptionLanes(Array.from(intervals.values())).map((item) => [
      item.group._key,
      item.lane
    ])
  );
  const trackSpace = Math.max(
    5,
    ...Array.from(laneMap.values()).map((lane) => lane * 7 + 7)
  );
  const rightRangeMap = new Map(
    Array.from(intervals.values()).map((item) => [
      item.group._key,
      findContentOptionRightRanges(item.group, item.textParts.join("")).map((range) => ({
        start: item.start + range.start,
        end: item.start + range.end
      }))
    ])
  );
  cursor = 0;
  return children.flatMap((child) => {
    const text = getContentOptionRenderText(child);
    if (!text && child._type !== "span") {
      return [renderNonSpanChildHtml(child, markDefs, options)];
    }
    const start = cursor;
    const end = start + text.length;
    cursor = end;
    if (!text)
      return child._type === "span" ? [""] : [renderNonSpanChildHtml(child, markDefs, options)];
    const activeGroups = (child.marks || []).map((markKey) => contentOptionMap.get(markKey)).filter(Boolean).map((group) => ({
      group,
      lane: laneMap.get(group._key) || 0,
      rightRanges: rightRangeMap.get(group._key) || []
    }));
    if (!activeGroups.length) {
      return [
        child._type === "span" ? renderTextWithNonContentMarks(text, child.marks || [], markDefs, options) : renderNonSpanChildHtml(child, markDefs, options)
      ];
    }
    if (child._type !== "span") {
      const lines = activeGroups.map(({ group, lane, rightRanges }) => ({
        group,
        lane,
        isRight: isContentOptionRightRange(rightRanges, start, end)
      })).sort((a, b) => a.lane - b.lane || a.group._key.localeCompare(b.group._key));
      const [primary] = lines;
      const lineMeta = lines.map((line) => ({
        key: line.group._key,
        lane: line.lane,
        isRight: Boolean(line.isRight),
        lineSize: line.isRight ? 4 : 2
      }));
      const attrs = `class="WXE-render-content-option WXE-content-option-line${lines.some((line) => line.isRight) ? " is-right" : ""}" data-type="content-option-block" data-content-option-key="${escapeAttr(primary.group._key)}" data-content-option-keys="${escapeAttr(lines.map((line) => line.group._key).join(" "))}" data-content-option-lines="${escapeAttr(JSON.stringify(lineMeta))}" data-content-option-name="${escapeAttr(primary.group.name)}" data-content-option="${escapeAttr(JSON.stringify(primary.group))}" data-content-option-lane="${primary.lane}" data-content-option-count="${lines.length}" data-mode="${escapeAttr(primary.group.mode)}" style="${escapeAttr(contentOptionLinesStyle(lines, trackSpace))}"`;
      return [`<span ${attrs}>${renderNonSpanChildHtml(child, markDefs, options)}</span>`];
    }
    const boundaries = /* @__PURE__ */ new Set([0, text.length]);
    activeGroups.forEach(({ rightRanges }) => {
      rightRanges.forEach((range) => {
        const localStart = Math.max(0, range.start - start);
        const localEnd = Math.min(text.length, range.end - start);
        if (localEnd > localStart) {
          boundaries.add(localStart);
          boundaries.add(localEnd);
        }
      });
    });
    const points = Array.from(boundaries).sort((a, b) => a - b);
    const parts = [];
    for (let i = 0; i < points.length - 1; i += 1) {
      const point = points[i];
      const nextPoint = points[i + 1];
      const segmentText = text.slice(point, nextPoint);
      const globalStart = start + point;
      const globalEnd = start + nextPoint;
      const lines = activeGroups.map(({ group, lane, rightRanges }) => ({
        group,
        lane,
        isRight: isContentOptionRightRange(rightRanges, globalStart, globalEnd)
      })).sort((a, b) => a.lane - b.lane || a.group._key.localeCompare(b.group._key));
      const [primary] = lines;
      const lineMeta = lines.map((line) => ({
        key: line.group._key,
        lane: line.lane,
        isRight: Boolean(line.isRight),
        lineSize: line.isRight ? 4 : 2
      }));
      const attrs = `class="WXE-render-content-option WXE-content-option-line${lines.some((line) => line.isRight) ? " is-right" : ""}" data-type="content-option-block" data-content-option-key="${escapeAttr(primary.group._key)}" data-content-option-keys="${escapeAttr(lines.map((line) => line.group._key).join(" "))}" data-content-option-lines="${escapeAttr(JSON.stringify(lineMeta))}" data-content-option-name="${escapeAttr(primary.group.name)}" data-content-option="${escapeAttr(JSON.stringify(primary.group))}" data-content-option-lane="${primary.lane}" data-content-option-count="${lines.length}" data-mode="${escapeAttr(primary.group.mode)}" style="${escapeAttr(contentOptionLinesStyle(lines, trackSpace))}"`;
      splitInlineRenderText(segmentText).forEach((textPart) => {
        const html = renderTextWithNonContentMarks(textPart, child.marks || [], markDefs, options);
        parts.push(`<span ${attrs}>${html}</span>`);
      });
    }
    return parts;
  }).join("");
}
function imageBlankResponseValue(blank, options) {
  var _a;
  return String(((_a = options.imageBlankResponses) == null ? void 0 : _a[String((blank == null ? void 0 : blank.id) || "")]) || "");
}
function imageBlankIsCorrect(blank, value) {
  const normalizedValue = String(value || "").trim().toLocaleLowerCase();
  if (!normalizedValue)
    return false;
  return [blank == null ? void 0 : blank.answer, ...(blank == null ? void 0 : blank.acceptedAnswers) || []].map((answer) => String(answer || "").trim().toLocaleLowerCase()).filter(Boolean).includes(normalizedValue);
}
function renderImageBlank(blank, options) {
  const mode = options.imageBlankMode || "display";
  const value = imageBlankResponseValue(blank, options);
  const isCorrect = imageBlankIsCorrect(blank, value);
  const stateClass = mode === "review" ? isCorrect ? "is-correct" : "is-wrong" : "";
  const border = mode === "display" ? "1px solid rgba(239, 68, 68, .8)" : "2px solid #fecaca";
  const borderBottom = mode === "display" ? border : "3px solid #ef4444";
  const borderRadius = mode === "display" ? "2px" : "7px";
  const color = mode === "display" ? "#b91c1c" : "#dc2626";
  const background = mode === "display" ? "rgba(248, 113, 113, .2)" : "#fff7f7";
  let stateStyle = "";
  if (stateClass === "is-correct") {
    stateStyle = "border-color:#16a34a;border-bottom-color:#15803d;color:#15803d;background:#f0fdf4;";
  } else if (stateClass === "is-wrong") {
    stateStyle = "border-color:#dc2626;border-bottom-color:#b91c1c;color:#b91c1c;background:#fef2f2;";
  }
  const style = `position:absolute;left:${blank.x}%;top:${blank.y}%;width:${blank.width}%;height:${blank.height}%;box-sizing:border-box;display:flex;align-items:center;justify-content:center;overflow:hidden;pointer-events:auto;border:${border};border-bottom:${borderBottom};border-radius:${borderRadius};color:${color};background:${background};font-size:12px;font-weight:600;line-height:1.25;${stateStyle}`;
  const id = escapeAttr(String((blank == null ? void 0 : blank.id) || ""));
  const content = mode === "answer" || mode === "review" ? `<input type="text" value="${escapeAttr(value)}"${mode === "review" ? " disabled" : ""} placeholder="${escapeAttr(imageBlankAnswerLabel(blank))}" aria-label="${escapeAttr(imageBlankAnswerLabel(blank))}" style="width:100%;min-width:0;height:100%;box-sizing:border-box;border:0;outline:0;padding:1px 4px;background:transparent;color:inherit;text-align:center;font:inherit;" />` : `<span class="WXE-image-blank-label" title="${escapeAttr(imageBlankAnswerLabel(blank))}">${escapeAttr(imageBlankAnswerLabel(blank))}</span>`;
  const className = stateClass ? `WXE-image-blank-region ${stateClass}` : "WXE-image-blank-region";
  return `<div class="${className}" data-type="image-blank" data-image-blank-id="${id}" style="${style}">${content}</div>`;
}
function renderImageBlankLayer(child, options) {
  const blanks = normalizeImageBlankRegions(child == null ? void 0 : child.blanks);
  if (!blanks.length)
    return "";
  return `<div class="WXE-image-blank-layer" style="position:absolute;inset:0;pointer-events:none;">${blanks.map((blank) => renderImageBlank(blank, options)).join("")}</div>`;
}
function renderImage(child, options) {
  var _a, _b, _c, _d, _e;
  const display = safeEnum(((_a = child.styles) == null ? void 0 : _a.display) || child.display, ["block", "inline"], "block");
  const isInlineImage = display === "inline";
  const imageAlignment = safeEnum(((_b = child.styles) == null ? void 0 : _b.alignment) || child.alignment, ["left", "center", "right"], "center");
  const verticalAlign = safeEnum(((_c = child.styles) == null ? void 0 : _c.verticalAlign) || child.verticalAlign, ["baseline", "top", "middle", "bottom"], "baseline");
  const childWidth = ((_d = child.styles) == null ? void 0 : _d.width) || child.width;
  const childHeight = ((_e = child.styles) == null ? void 0 : _e.height) || child.height;
  const widthStr = safeCssLength(childWidth, isInlineImage ? "auto" : "100%");
  const heightStr = safeCssLength(childHeight, "auto");
  const src = sanitizeUrl(child.src);
  const caption = String(child.caption || "");
  const imgHtml = `<img src="${src}" alt="${escapeAttr(caption)}" style="display: inline-block; max-width: 100%; width: ${widthStr}; height: ${heightStr}; vertical-align: ${verticalAlign};">`;
  const blanks = normalizeImageBlankRegions(child == null ? void 0 : child.blanks);
  const imageHtml = blanks.length ? `<span class="WXE-image-blank-image" style="position:relative;display:inline-block;max-width:100%;width:${widthStr};line-height:0;vertical-align:top;">${imgHtml}${renderImageBlankLayer(child, options)}</span>` : imgHtml;
  const captionHtml = caption ? `<div style="font-size: 14px; color: #64748b; margin-top: 8px; text-align: center;">${escapeHtml$1(caption)}</div>` : "";
  if (isInlineImage) {
    return captionHtml ? `<span style="display: inline-flex; flex-direction: column; align-items: center;">${imageHtml}${captionHtml}</span>` : imageHtml;
  }
  return `<div class="WXE-image-block align-${imageAlignment}" style="text-align: ${imageAlignment}; margin-bottom: 1em;">${imageHtml}${captionHtml}</div>`;
}
function resolveMediaSrc(child) {
  var _a, _b;
  return String((child == null ? void 0 : child.src) || (child == null ? void 0 : child.url) || ((_a = child == null ? void 0 : child.asset) == null ? void 0 : _a.url) || ((_b = child == null ? void 0 : child.asset) == null ? void 0 : _b.src) || "");
}
function formatMediaSize(value, fallback) {
  return safeCssLength(value, fallback);
}
function renderAudio(child) {
  var _a, _b;
  const src = sanitizeUrl(resolveMediaSrc(child));
  const alignment = safeEnum(((_a = child.styles) == null ? void 0 : _a.alignment) || child.alignment, ["left", "center", "right"], "center");
  const width = formatMediaSize(((_b = child.styles) == null ? void 0 : _b.width) || child.width, "620px");
  const audioHtml = src ? `<audio src="${src}" controls preload="metadata" style="display: inline-block; width: ${width}; max-width: 100%;"></audio>` : "";
  return `<div class="WXE-audio-block align-${escapeAttr(String(alignment))}" style="margin: 1em 0; text-align: ${escapeAttr(String(alignment))};">${audioHtml}</div>`;
}
function renderVideo(child) {
  var _a, _b, _c;
  const src = sanitizeUrl(resolveMediaSrc(child));
  const alignment = safeEnum(((_a = child.styles) == null ? void 0 : _a.alignment) || child.alignment, ["left", "center", "right"], "center");
  const width = formatMediaSize(((_b = child.styles) == null ? void 0 : _b.width) || child.width, "100%");
  const height = formatMediaSize(((_c = child.styles) == null ? void 0 : _c.height) || child.height, "auto");
  const caption = child.caption || "";
  const safePoster = sanitizeUrl(child.poster);
  const posterAttr = safePoster ? ` poster="${safePoster}"` : "";
  const videoHtml = src ? `<video src="${src}"${posterAttr} controls preload="metadata" style="display: inline-block; max-width: 100%; width: ${width}; height: ${height};"></video>` : "";
  const captionHtml = caption ? `<div style="margin-top: 8px; color: #64748b; font-size: 14px; text-align: center;">${escapeAttr(String(caption))}</div>` : "";
  return `<div class="WXE-video-block align-${escapeAttr(String(alignment))}" style="margin: 1em 0; text-align: ${escapeAttr(String(alignment))};">${videoHtml}${captionHtml}</div>`;
}
function renderLatexFormula(child) {
  return renderLatexFallbackHtml(child.latex || "", child.displayMode || "inline");
}
function renderQuestionSequence(child, options) {
  const variant = normalizeQuestionSequenceVariant(child == null ? void 0 : child.variant);
  const values = normalizeQuestionSequenceSource(options.questionSequence);
  const renderBox = (value) => `<span class="WXE-question-sequence-box" style="display:inline-flex;min-width:24px;height:22px;box-sizing:border-box;align-items:center;justify-content:center;padding:1px 5px;border-bottom:1px dashed #ef4444;background:#fff7f7;color:#dc2626;font-size:13px;line-height:1;">${escapeAttr(value || " ")}</span>`;
  const content = variant === "range" ? `${renderBox(values.start)}<span class="WXE-question-sequence-separator" style="color:#64748b;line-height:1;">-</span>${renderBox(values.end)}` : renderBox(variant === "paragraphSingle" ? values.paragraph : values.start);
  return `<span class="WXE-question-sequence is-${variant}" data-type="question-sequence" data-variant="${variant}" aria-label="${escapeAttr(`题序 ${getQuestionSequenceLabel(variant, options.questionSequence)}`)}" style="display:inline-flex;align-items:center;gap:4px;margin:0 3px;color:#475569;user-select:none;white-space:nowrap;vertical-align:baseline;">${content}</span>`;
}
function renderSpan(span, markDefs, options) {
  let text = span.text || "";
  let renderedText = escapeHtml$1(text);
  if (span.marks && span.marks.length) {
    const markDefMap = new Map((markDefs == null ? void 0 : markDefs.map((m) => [m._key, m])) || []);
    renderedText = span.marks.reduce((acc, markKey) => {
      var _a;
      if ((_a = options.mark) == null ? void 0 : _a[markKey]) {
        return options.mark[markKey](acc, markDefMap.get(markKey));
      }
      const markDef = markDefMap.get(markKey);
      const pluginRendered = renderPluginMark(acc, markDef, options, markDefs);
      if (pluginRendered !== void 0)
        return pluginRendered;
      switch (markKey) {
        case "strong":
          return `<strong>${acc}</strong>`;
        case "em":
          return `<em>${acc}</em>`;
        case "underline":
          return `<u>${acc}</u>`;
        case "strike":
          return `<s>${acc}</s>`;
        case "code":
          return `<code>${acc}</code>`;
        default:
          if (markKey.startsWith("color:"))
            return `<span style="color: ${safeCssColor(markKey.replace("color:", ""), "inherit")}">${acc}</span>`;
          if (markKey.startsWith("bg:"))
            return `<span style="background-color: ${safeCssColor(markKey.replace("bg:", ""), "transparent")}">${acc}</span>`;
          if (markKey.startsWith("valign:"))
            return `<span style="vertical-align: ${safeEnum(markKey.replace("valign:", ""), ["baseline", "sub", "super", "top", "text-top", "middle", "bottom", "text-bottom"], "baseline")}">${acc}</span>`;
          if (markDef && markDef._type === "link" && markDef.href) {
            const href = sanitizeUrl(markDef.href);
            if (!href)
              return acc;
            const targetAttr = markDef.blank === false ? "" : ` target="_blank" rel="noopener noreferrer"`;
            const titleAttr = markDef.title ? ` title="${escapeAttr(markDef.title)}"` : "";
            return `<a href="${href}"${titleAttr}${targetAttr}>${acc}</a>`;
          }
          if (markDef && markDef._type === "questionHighlight") {
            return `<mark class="toefl-highlight" data-highlight-id="${escapeAttr(markDef._key)}" style="background-color: #fef3c7; padding: 0 2px; border-radius: 2px;">${acc}</mark>`;
          }
          if (markDef && markDef._type === "contentOptionBlock") {
            const group = normalizeContentOptionBlock(markDef);
            return `<span class="WXE-render-content-option WXE-content-option-mark" data-type="content-option-block" data-content-option-key="${escapeAttr(group._key)}" data-content-option-name="${escapeAttr(group.name)}" data-content-option="${escapeAttr(JSON.stringify(group))}" data-mode="${escapeAttr(group.mode)}" style="${escapeAttr(contentOptionMarkStyle(group.styles))}">${acc}</span>`;
          }
          return acc;
      }
    }, renderedText);
  }
  return renderedText;
}
function renderBlank(blank) {
  if (!blank.mark || !Array.isArray(blank.mark) || !blank.mark.length) {
    return `<span class="WXE-blank WXE-blank-simple" style="border-bottom: 2px solid #3b82f6; padding: 0 4px; margin: 0 2px;">${escapeHtml$1(blank.original || "")}</span>`;
  }
  const blankChars = blank.mark.map((item) => {
    return `<span class="WXE-blank-char ${item.is_input ? "WXE-blank-input" : "WXE-blank-hint"}" style="display: inline-block; min-width: 16px; text-align: center; padding-bottom: 2px; font-weight: bold; color: ${item.is_input ? "#3b82f6" : "#1e293b"}; border-bottom: ${item.is_input ? "2px solid #ef4444" : "2px solid #94a3b8"};">${item.is_input ? "" : escapeHtml$1(item.value)}</span>`;
  }).join("");
  return `<span class="WXE-blank WXE-blank-container" style="display: inline-flex; align-items: flex-end; gap: 2px; margin: 0 4px;">${blankChars}</span>`;
}
function renderNormalBlank(blank) {
  const id = escapeAttr(String((blank == null ? void 0 : blank.id) || ""));
  if ((blank == null ? void 0 : blank.variant) === "example") {
    const text = escapeHtml$1(String((blank == null ? void 0 : blank.text) || ""));
    return '<span class="WXE-normal-blank WXE-normal-blank-example" data-type="normal-blank" data-id="' + id + '" data-variant="example" style="display: inline-flex; align-items: center; justify-content: center; box-sizing: border-box; margin: 0 3px; padding: 5px 20px; border: 2px solid #cbd5e1; border-bottom: 3px solid #94a3b8; border-radius: 6px; color: #667085; background: #f8fafc; font-weight: 600; line-height: 1.25; box-shadow: inset 0 -1px 0 rgba(148, 163, 184, 0.35);">' + text + "</span>";
  }
  return '<span class="WXE-normal-blank" data-type="normal-blank" data-id="' + id + '" style="display: inline-flex; align-items: center; justify-content: center; min-width: 72px; box-sizing: border-box; margin: 0 3px; padding: 7px 14px; border: 2px solid #fecaca; border-bottom: 3px solid #ef4444; border-radius: 7px; color: #dc2626; background: #fff7f7; font-weight: 600; line-height: 1.25;">' + escapeHtml$1(String((blank == null ? void 0 : blank.id) || (blank == null ? void 0 : blank._key) || "")) + "</span>";
}
function renderSquare(square) {
  const id = escapeHtml$1(square.id || "");
  return `<span class="toefl-square-wrapper" style="display: inline-block; margin: 0 4px;"><span class="square-icon" style="cursor: pointer; font-size: 14px; color: #000; padding: 0 2px;">[■ <span style="color: #eb6b59;">${id}</span>]</span></span>`;
}
function renderMarker(marker) {
  const markerId = marker.id ? `<span style="font-size: 14px; font-weight: normal; opacity: 0.8;">${escapeHtml$1(marker.id)}</span>` : "";
  return `<span class="WXE-marker" style="display: inline-flex; align-items: center; gap: 4px; padding: 2px 6px; margin: 0 4px; background-color: #e0e7ff; color: #f03a17; border-radius: 4px; font-weight: bold; font-size: 14px; vertical-align: baseline;">📍${markerId}</span>`;
}
function renderWordBlank(wordBlank) {
  const displayContent = escapeHtml$1(wordBlank.original || wordBlank.id || "");
  return `<span class="WXE-word-blank" style="display: inline-block; position: relative; vertical-align: bottom; margin: 0 3px;"><span class="word-blank-chip" style="display: inline-flex; align-items: flex-end; cursor: pointer; user-select: none; border-radius: 4px; padding: 0 2px;"><span class="blank-underline" style="display: inline-block; border-bottom: 2.5px solid #7c3aed; padding: 0 4px 2px; position: relative;"><span style="color: #7c3aed; font-weight: bold; margin-right: 1px; font-size: 0.9em;">[</span><span class="blank-placeholder" style="font-size: 1em; letter-spacing: 0.05em;">${displayContent}</span><span style="color: #7c3aed; font-weight: bold; margin-left: 1px; font-size: 0.9em;">]</span></span></span></span>`;
}
function renderDropdownBlank(dropdownBlank, options) {
  var _a;
  const dropdownId = String((dropdownBlank == null ? void 0 : dropdownBlank.id) || "");
  const dropdownOptions = Array.isArray((_a = options.dropdownBlanks) == null ? void 0 : _a[dropdownId]) ? options.dropdownBlanks[dropdownId] : [];
  const escapedId = escapeAttr(dropdownId);
  const optionHtml = dropdownOptions.map((option) => {
    const optionId = escapeAttr(String((option == null ? void 0 : option.id) || ""));
    const text = escapeAttr(String((option == null ? void 0 : option.text) || ""));
    const right = (option == null ? void 0 : option.is_right) ? "true" : "false";
    return `<option value="${optionId}" data-is-right="${right}">${text}</option>`;
  }).join("");
  return `<select class="WXE-dropdown-blank" data-type="dropdown-blank" data-dropdown-blank-id="${escapedId}" aria-label="下拉空 (${escapedId})"><option value="" disabled selected>下拉空</option>${optionHtml}</select>`;
}
function renderContentOptionBlock(child) {
  const group = normalizeContentOptionBlock(child);
  const content = escapeHtml$1(group.range_content || child.content || "");
  return `<span class="WXE-render-content-option WXE-content-option-line" data-type="content-option-block" data-content-option-key="${escapeAttr(group._key)}" data-content-option-name="${escapeAttr(group.name)}" data-content-option="${escapeAttr(JSON.stringify(group))}" data-content-option-lane="0" data-mode="${escapeAttr(group.mode)}" style="${escapeAttr(contentOptionLineStyle(group, 0, group.options.some((option) => option.is_right)))}" onclick="
    // 单选逻辑：移除所有其他的选中状态
    document.querySelectorAll('.WXE-render-content-option.is-selected').forEach(el => {
      if (el !== this) el.classList.remove('is-selected');
    });
    this.classList.toggle('is-selected');
  "><span style="font-size: inherit;">${content}</span></span>`;
}
const render = {
  WeixueRenderVue,
  WeixueRenderHtml,
  getEditorOriginContent,
  getEditorOriginContentCharacterCount,
  getEditorOriginContentStats
};
export {
  az as FREE_LAYOUT_VERSION,
  WeixueRenderHtml,
  WeixueRenderVue,
  ax as createEmptyLayout,
  ay as createLayoutImage,
  render as default,
  escapeAttr,
  escapeHtml$1 as escapeHtml,
  getEditorOriginContent,
  getEditorOriginContentCharacterCount,
  getEditorOriginContentStats,
  a3 as inspectFreeLayout,
  aA as mountFreeLayout,
  renderLatexHtml,
  sanitizeUrl
};
