import { openBlock, createBlock, unref, withCtx, createElementVNode, normalizeClass, createElementBlock, Fragment as Fragment$1, renderList, toDisplayString, createCommentVNode, createTextVNode, defineComponent, ref, watch, nextTick, onMounted, onUnmounted, computed, normalizeStyle, withModifiers, withKeys, createVNode, onBeforeUnmount, Teleport, withDirectives, vModelText, vShow, resolveDynamicComponent, inject, defineAsyncComponent, renderSlot, mergeProps, toValue, reactive, createStaticVNode, Transition, useSlots, shallowRef, provide, createSlots, normalizeProps, guardReactiveProps, isRef, createApp, h } from "vue";
import { Mark, mergeAttributes, Extension, Node, posToDOMRect, getSchema } from "@tiptap/core";
import { PluginKey, Plugin, TextSelection, NodeSelection, Selection } from "@tiptap/pm/state";
import { nodeViewProps, NodeViewWrapper, VueNodeViewRenderer, NodeViewContent, FloatingMenu, BubbleMenu, EditorContent, Editor } from "@tiptap/vue-3";
import StarterKit from "@tiptap/starter-kit";
import Underline from "@tiptap/extension-underline";
import Highlight from "@tiptap/extension-highlight";
import Color from "@tiptap/extension-color";
import TextStyle from "@tiptap/extension-text-style";
import Placeholder from "@tiptap/extension-placeholder";
import Link from "@tiptap/extension-link";
import TextAlign from "@tiptap/extension-text-align";
import TaskItem from "@tiptap/extension-task-item";
import { r as registerTransformer, t as tiptapToPortableText, p as portableTextToTiptap, c as createPluginHostSync, a as createCorePlugin, n as normalizeFlowChart, C as CORE_PLUGIN_ID, _ as _export_sfc, b as normalizeParagraphNumber, d as paragraphNumberStyleText, e as paragraphNumberStyle, f as normalizeParagraphNumberAppearance, g as paragraphNumberGutterStyle, h as paragraphNumberGutterWidth, i as paragraphNumberLabelStyle, j as paragraphNumberTextStyle, k as normalizeImageBlankRegions, l as imageBlankAnswerLabel, m as nextImageBlankOrder, o as generateImageBlankKey, q as parseColumnsLayout, s as getDefaultColumnsLayout, u as renderLatexHtml, v as renderLatexElement, w as getContentOptionGroups$1, x as findContentOptionRightRanges, y as isContentOptionRightRange, z as contentOptionLinesStyle, A as normalizeNormalBlankStartIndex, B as countNumberedNormalBlanksBeforePosition, F as FlowChartCanvas, D as generateFlowChartKey, E as createFlowChartTemplate, G as normalizeQuestionSequenceVariant, H as normalizeQuestionSequenceSource, I as getQuestionSequenceLabel, J as DEFAULT_QUESTION_SEQUENCE_LIMITS, K as createQuestionSequenceCounts, L as canInsertQuestionSequenceVariant, M as paragraphLayoutStyle, N as createTextMeter, O as imageFrame, P as isOverlay, Q as framesOverlap, R as imageObstacle, S as createLineMeter, T as paragraphLayoutSettings, U as layoutAlignedParagraph, V as createLayoutWidget, W as segmentTextForLayout, X as canStretchAfter, Y as activeContour, Z as validContour, $ as imageFingerprint, a0 as detectContour, a1 as rectangleContour, a2 as createLayoutKey, a3 as inspectFreeLayout, a4 as ContentOptionBlock, a5 as assignContentOptionLanes, a6 as contentOptionLineStyle, a7 as contentOptionMarkStyle, a8 as contentOptionTagStyle, a9 as createDefaultContentOptionStyles, aa as getContentOptionInlineText, ab as getContentOptionPalette, ac as normalizeContentOptionBlock, ad as getFlowChartBlanks, ae as tiptapNodeToPortableTextValue, af as getEditorOriginContentCharacterCount, ag as normalizePortableTextContent, ah as getPluginsSignature, ai as getQuestionSequenceTotalCount, aj as QUESTION_SEQUENCE_VARIANTS, ak as isPortableTextStringInput, al as createPluginHost, am as WeixueRenderVue, an as countPortableTextNumberedNormalBlanks } from "./html-6e5ab6be.js";
import { closeHistory, isHistoryTransaction } from "@tiptap/pm/history";
import { Slice, Fragment } from "@tiptap/pm/model";
import { ReplaceStep, Mapping } from "@tiptap/pm/transform";
import { Decoration, DecorationSet } from "@tiptap/pm/view";
import { goToNextCell, TableView, CellSelection } from "@tiptap/pm/tables";
import { Table } from "@tiptap/extension-table";
import { TableRow } from "@tiptap/extension-table-row";
import { TableCell } from "@tiptap/extension-table-cell";
import { TableHeader } from "@tiptap/extension-table-header";
const QuestionHighlight = Mark.create({
  name: "questionHighlight",
  inclusive: false,
  excludes: "",
  // 允许重叠标记
  addAttributes() {
    return {
      id: {
        default: null,
        parseHTML: (element) => element.getAttribute("data-highlight-id"),
        renderHTML: (attributes) => {
          if (!attributes.id)
            return {};
          return { "data-highlight-id": attributes.id };
        }
      }
    };
  },
  parseHTML() {
    return [{ tag: "mark[data-highlight-id]" }];
  },
  renderHTML({ HTMLAttributes }) {
    return ["mark", mergeAttributes(HTMLAttributes, {
      class: "toefl-highlight",
      style: "background-color: rgba(254, 240, 138, 0.5); border-bottom: 2px solid #eab308; padding: 2px 0; cursor: pointer;"
    }), 0];
  },
  addCommands() {
    return {
      addQuestionHighlight: (id) => ({ tr, state, dispatch }) => {
        const { selection } = state;
        const { empty, from, to } = selection;
        if (empty)
          return false;
        let hasExistingMark = false;
        state.doc.nodesBetween(from, to, (node) => {
          if (node.isText && node.marks.some((m2) => m2.type === this.type)) {
            hasExistingMark = true;
            return false;
          }
        });
        if (hasExistingMark) {
          return false;
        }
        if (dispatch) {
          const mark = this.type.create({ id });
          tr.addMark(from, to, mark);
        }
        return true;
      },
      removeQuestionHighlight: (id) => ({ tr, state, dispatch }) => {
        const { selection } = state;
        const { empty, from, to } = selection;
        if (empty)
          return false;
        if (dispatch) {
          state.doc.nodesBetween(from, to, (node, pos) => {
            if (node.isText) {
              const mark = node.marks.find((m2) => m2.type === this.type && m2.attrs.id === id);
              if (mark) {
                tr.removeMark(Math.max(pos, from), Math.min(pos + node.nodeSize, to), mark);
              }
            } else if (node.isInline && node.marks) {
              const mark = node.marks.find((m2) => m2.type === this.type && m2.attrs.id === id);
              if (mark) {
                tr.removeMark(pos, pos + node.nodeSize, mark);
              }
            }
          });
        }
        return true;
      }
    };
  }
});
registerTransformer("questionHighlight", {
  // 从后端 MarkDef 还原回 Tiptap Mark
  toTiptap: (def) => ({
    type: "questionHighlight",
    attrs: { id: def._key }
  }),
  // 从 Tiptap Mark 转换回后端 MarkDef 结构
  toPortableText: (node) => {
    var _a;
    return {
      _type: "questionHighlight",
      _key: (_a = node.attrs) == null ? void 0 : _a.id
    };
  }
});
const VerticalAlign = Extension.create({
  name: "verticalAlign",
  addOptions() {
    return {
      types: ["textStyle", "image"],
      alignments: ["top", "middle", "bottom", "baseline", "text-top", "text-bottom"],
      defaultAlignment: null
    };
  },
  addGlobalAttributes() {
    return [
      {
        types: this.options.types,
        attributes: {
          verticalAlign: {
            default: this.options.defaultAlignment,
            parseHTML: (element) => element.style.verticalAlign || this.options.defaultAlignment,
            renderHTML: (attributes) => {
              if (attributes.verticalAlign === this.options.defaultAlignment) {
                return {};
              }
              return { style: `vertical-align: ${attributes.verticalAlign}` };
            }
          }
        }
      }
    ];
  },
  addCommands() {
    return {
      setVerticalAlign: (alignment) => ({ commands, chain }) => {
        if (!this.options.alignments.includes(alignment)) {
          return false;
        }
        return chain().setMark("textStyle", { verticalAlign: alignment }).updateAttributes("image", { verticalAlign: alignment }).run();
      },
      unsetVerticalAlign: () => ({ chain }) => {
        return chain().setMark("textStyle", { verticalAlign: null }).updateAttributes("image", { verticalAlign: null }).removeEmptyTextStyle().run();
      }
    };
  }
});
function reportHookError(host, pluginId, code, message, cause) {
  host.report({
    pluginId,
    phase: "runtime",
    code,
    fatal: false,
    message,
    cause
  });
}
function runPluginMarkdownHandlersSync(host, text, source) {
  const context = {
    source,
    getPluginApi: (id) => host.getPluginApi(id)
  };
  for (const { pluginId, handler } of host.markdownHandlers) {
    try {
      if (!handler.test(text, context))
        continue;
      const result = handler.parse(text, context);
      if (result && typeof result.then === "function") {
        reportHookError(host, pluginId, "ASYNC_MARKDOWN_IN_SYNC_API", `插件 ${pluginId} 的 ${handler.name} 返回 Promise，当前同步解析入口已跳过`, void 0);
        continue;
      }
      if (result != null)
        return result;
    } catch (cause) {
      reportHookError(host, pluginId, "PLUGIN_MARKDOWN_HANDLER_FAILED", `插件 ${pluginId} 的 Markdown handler ${handler.name} 执行失败`, cause);
    }
  }
  return null;
}
function runPluginClipboardHandlers(host, value, direction) {
  const context = {
    direction,
    getPluginApi: (id) => host.getPluginApi(id)
  };
  let current = value;
  host.clipboardHandlers.forEach(({ pluginId, handler }) => {
    const hook = direction === "serialize" ? handler.serialize : handler.parse;
    if (!hook)
      return;
    try {
      const next = hook(current, context);
      if (next !== void 0)
        current = next;
    } catch (cause) {
      reportHookError(host, pluginId, "PLUGIN_CLIPBOARD_HANDLER_FAILED", `插件 ${pluginId} 的 clipboard handler ${handler.name} 执行失败`, cause);
    }
  });
  return current;
}
function repairPluginPastedReferences(host, content, mappings, editor) {
  let result = content;
  for (const { pluginId, handler } of (host == null ? void 0 : host.pasteReferenceHandlers) || []) {
    try {
      const next = handler.repair(result, { mappings, editor, getPluginApi: (id) => host.getPluginApi(id) });
      if (next === null) {
        reportHookError(host, pluginId, "PASTE_REFERENCE_REJECTED", "粘贴内容的引用无法在目标位置恢复", void 0);
        return null;
      }
      if (!Array.isArray(next))
        throw new TypeError("引用修复必须返回内容数组或 null");
      result = next;
    } catch (cause) {
      reportHookError(host, pluginId, "PASTE_REFERENCE_FAILED", "粘贴引用修复失败，未插入内容", cause);
      return null;
    }
  }
  return result;
}
const DEFAULT_OPTIONS = {
  enableLatexFormula: true,
  enableImages: true,
  enableTables: true,
  plugins: [],
  host: void 0
};
const SPECIAL_INLINE_CHARS = /* @__PURE__ */ new Set(["!", "[", "$", "\\", "`", "*", "_", "~"]);
function createKey$2() {
  return Math.random().toString(36).substring(2, 10);
}
function normalizeInput$1(input) {
  return String(input || "").replace(/^\uFEFF/, "").replace(/\r\n?/g, "\n");
}
function mergeOptions(options = {}) {
  return { ...DEFAULT_OPTIONS, ...options };
}
function resolveMarkdownPluginHost(options = {}) {
  return options.host || createPluginHostSync([createCorePlugin(), ...options.plugins || []]);
}
function normalizePluginMarkdownResult(result, host) {
  if (Array.isArray(result))
    return result;
  if (result && typeof result === "object" && result.type === "doc") {
    return tiptapToPortableText(result, { host });
  }
  if (result && typeof result === "object" && Array.isArray(result.content)) {
    const format = result.format;
    if (format === "tiptap") {
      return tiptapToPortableText(result.content, { host });
    }
    if (format === "portableText")
      return result.content;
  }
  return null;
}
function sameMarks(a, b) {
  return a.length === b.length && a.every((value, index) => value === b[index]);
}
function isEscaped$1(text, index) {
  let count = 0;
  let cursor = index - 1;
  while (cursor >= 0 && text[cursor] === "\\") {
    count += 1;
    cursor -= 1;
  }
  return count % 2 === 1;
}
function findUnescaped(text, needle, from) {
  let cursor = from;
  while (cursor < text.length) {
    const index = text.indexOf(needle, cursor);
    if (index === -1)
      return -1;
    if (!isEscaped$1(text, index))
      return index;
    cursor = index + needle.length;
  }
  return -1;
}
function findClosingBracket(text, from) {
  for (let index = from; index < text.length; index += 1) {
    if (text[index] === "]" && !isEscaped$1(text, index))
      return index;
  }
  return -1;
}
function findClosingParen(text, from) {
  let depth = 0;
  for (let index = from; index < text.length; index += 1) {
    const char = text[index];
    if (isEscaped$1(text, index))
      continue;
    if (char === "(")
      depth += 1;
    if (char === ")") {
      if (depth === 0)
        return index;
      depth -= 1;
    }
  }
  return -1;
}
function parseDestination(raw2) {
  const value = raw2.trim();
  if (!value)
    return null;
  const quoted = value.match(/^<([^>]+)>(?:\s+["']([^"']+)["'])?$/);
  if (quoted) {
    return { href: quoted[1], title: quoted[2] };
  }
  const match = value.match(/^(\S+)(?:\s+["']([^"']+)["'])?$/);
  if (!match)
    return null;
  return { href: match[1], title: match[2] };
}
function findNextSpecial(text, from) {
  for (let index = from; index < text.length; index += 1) {
    if (SPECIAL_INLINE_CHARS.has(text[index]) && !isEscaped$1(text, index)) {
      return index;
    }
  }
  return text.length;
}
function isWordChar(char) {
  return Boolean(char && /[A-Za-z0-9]/.test(char));
}
function canOpenEmphasis(text, index, marker) {
  const next = text[index + 1];
  if (!next || /\s/.test(next))
    return false;
  if (marker === "_" && isWordChar(text[index - 1]) && isWordChar(next))
    return false;
  return true;
}
function createTextBlock$1(children2, markDefs, style = "normal") {
  return {
    _key: createKey$2(),
    _type: "block",
    style,
    children: children2.length ? children2 : [{ _key: createKey$2(), _type: "span", text: "", marks: [] }],
    markDefs
  };
}
function isOnlyImageBlock(children2) {
  var _a;
  const meaningful = children2.filter((child) => {
    return child._type !== "span" || String(child.text || "").trim() !== "";
  });
  return meaningful.length === 1 && ((_a = meaningful[0]) == null ? void 0 : _a._type) === "image";
}
function markOnlyImageAsBlock(children2) {
  var _a;
  if (!isOnlyImageBlock(children2))
    return;
  const image = children2.find((child) => child._type === "image");
  if (!image)
    return;
  image.display = "block";
  image.styles = {
    ...image.styles || {},
    display: "block",
    alignment: image.alignment || ((_a = image.styles) == null ? void 0 : _a.alignment) || "center"
  };
}
class InlineParser {
  constructor(options) {
    this.markDefs = [];
    this.options = options;
  }
  parse(text) {
    const children2 = this.parseSegment(text, []);
    return { children: children2, markDefs: this.markDefs };
  }
  parseSegment(text, marks) {
    const children2 = [];
    let index = 0;
    while (index < text.length) {
      if (text.startsWith("![", index)) {
        const image = this.parseImage(text, index);
        if (image) {
          if (this.options.enableImages) {
            children2.push(image.child);
          } else {
            this.pushText(children2, image.raw, marks);
          }
          index = image.end;
          continue;
        }
      }
      if (text[index] === "[") {
        const link = this.parseLink(text, index, marks);
        if (link) {
          children2.push(...link.children);
          index = link.end;
          continue;
        }
      }
      const displayDollar = this.parseDelimitedFormula(text, index, "$$", "$$", "block");
      if (displayDollar) {
        this.pushFormulaOrText(children2, displayDollar, marks);
        index = displayDollar.end;
        continue;
      }
      const displayBracket = this.parseDelimitedFormula(text, index, "\\[", "\\]", "block");
      if (displayBracket) {
        this.pushFormulaOrText(children2, displayBracket, marks);
        index = displayBracket.end;
        continue;
      }
      const inlineParen = this.parseDelimitedFormula(text, index, "\\(", "\\)", "inline");
      if (inlineParen) {
        this.pushFormulaOrText(children2, inlineParen, marks);
        index = inlineParen.end;
        continue;
      }
      const inlineDollar = this.parseInlineDollarFormula(text, index);
      if (inlineDollar) {
        this.pushFormulaOrText(children2, inlineDollar, marks);
        index = inlineDollar.end;
        continue;
      }
      const code = this.parseDelimitedText(text, index, "`");
      if (code) {
        this.pushText(children2, code.inner, [...marks, "code"]);
        index = code.end;
        continue;
      }
      const strike = this.parseDelimitedText(text, index, "~~");
      if (strike) {
        children2.push(...this.parseSegment(strike.inner, [...marks, "strike"]));
        index = strike.end;
        continue;
      }
      const boldStar = this.parseDelimitedText(text, index, "**");
      if (boldStar) {
        children2.push(...this.parseSegment(boldStar.inner, [...marks, "strong"]));
        index = boldStar.end;
        continue;
      }
      const boldUnderscore = this.parseDelimitedText(text, index, "__");
      if (boldUnderscore) {
        children2.push(...this.parseSegment(boldUnderscore.inner, [...marks, "strong"]));
        index = boldUnderscore.end;
        continue;
      }
      if ((text[index] === "*" || text[index] === "_") && canOpenEmphasis(text, index, text[index])) {
        const em = this.parseDelimitedText(text, index, text[index]);
        if (em) {
          children2.push(...this.parseSegment(em.inner, [...marks, "em"]));
          index = em.end;
          continue;
        }
      }
      const next = findNextSpecial(text, index + 1);
      this.pushText(children2, text.slice(index, next), marks);
      index = next;
    }
    return children2;
  }
  pushText(children2, text, marks) {
    if (!text)
      return;
    const last = children2[children2.length - 1];
    if ((last == null ? void 0 : last._type) === "span" && sameMarks(last.marks || [], marks)) {
      last.text += text;
      return;
    }
    children2.push({
      _key: createKey$2(),
      _type: "span",
      text,
      marks: [...marks]
    });
  }
  addLinkMarkDef(destination) {
    const sameLink = this.markDefs.find((mark) => {
      return mark._type === "link" && mark.href === destination.href && mark.title === destination.title;
    });
    if (sameLink)
      return sameLink._key;
    const key = createKey$2();
    this.markDefs.push({
      _key: key,
      _type: "link",
      href: destination.href,
      title: destination.title || "",
      blank: true
    });
    return key;
  }
  parseImage(text, start) {
    const labelEnd = findClosingBracket(text, start + 2);
    if (labelEnd === -1 || text[labelEnd + 1] !== "(")
      return null;
    const destinationEnd = findClosingParen(text, labelEnd + 2);
    if (destinationEnd === -1)
      return null;
    const destination = parseDestination(text.slice(labelEnd + 2, destinationEnd));
    if (!destination)
      return null;
    const caption = text.slice(start + 2, labelEnd);
    const raw2 = text.slice(start, destinationEnd + 1);
    return {
      raw: raw2,
      end: destinationEnd + 1,
      child: {
        _key: createKey$2(),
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
          height: "auto"
        }
      }
    };
  }
  parseLink(text, start, marks) {
    const labelEnd = findClosingBracket(text, start + 1);
    if (labelEnd === -1 || text[labelEnd + 1] !== "(")
      return null;
    const destinationEnd = findClosingParen(text, labelEnd + 2);
    if (destinationEnd === -1)
      return null;
    const destination = parseDestination(text.slice(labelEnd + 2, destinationEnd));
    if (!destination)
      return null;
    const key = this.addLinkMarkDef(destination);
    const label = text.slice(start + 1, labelEnd);
    return {
      end: destinationEnd + 1,
      children: this.parseSegment(label, [...marks, key])
    };
  }
  parseDelimitedText(text, start, delimiter) {
    if (!text.startsWith(delimiter, start))
      return null;
    const close = findUnescaped(text, delimiter, start + delimiter.length);
    if (close === -1)
      return null;
    const inner = text.slice(start + delimiter.length, close);
    if (!inner)
      return null;
    return { inner, end: close + delimiter.length };
  }
  parseDelimitedFormula(text, start, open, closeDelimiter, displayMode) {
    if (!text.startsWith(open, start))
      return null;
    const close = findUnescaped(text, closeDelimiter, start + open.length);
    if (close === -1)
      return null;
    const latex = text.slice(start + open.length, close).trim();
    if (!latex)
      return null;
    return {
      latex,
      displayMode,
      raw: text.slice(start, close + closeDelimiter.length),
      end: close + closeDelimiter.length
    };
  }
  parseInlineDollarFormula(text, start) {
    if (text[start] !== "$" || text[start + 1] === "$")
      return null;
    const close = findUnescaped(text, "$", start + 1);
    if (close === -1)
      return null;
    const latex = text.slice(start + 1, close).trim();
    if (!latex)
      return null;
    return {
      latex,
      displayMode: "inline",
      raw: text.slice(start, close + 1),
      end: close + 1
    };
  }
  pushFormulaOrText(children2, formula, marks) {
    if (!this.options.enableLatexFormula) {
      this.pushText(children2, formula.raw, marks);
      return;
    }
    children2.push({
      _key: createKey$2(),
      _type: "latexFormula",
      latex: formula.latex,
      displayMode: formula.displayMode,
      subject: "math",
      title: "",
      source: "markdown",
      styles: {}
    });
  }
}
function parseInline(text, options) {
  return new InlineParser(options).parse(text);
}
function createBlockFromLine(rawLine, options) {
  const heading = rawLine.match(/^\s{0,3}(#{1,6})\s+(.+?)\s*#*\s*$/);
  if (heading) {
    const parsed2 = parseInline(heading[2], options);
    return createTextBlock$1(parsed2.children, parsed2.markDefs, `h${heading[1].length}`);
  }
  const quote = rawLine.match(/^\s{0,3}>\s?(.*)$/);
  if (quote) {
    const parsed2 = parseInline(quote[1], options);
    return createTextBlock$1(parsed2.children, parsed2.markDefs, "blockquote");
  }
  const parsed = parseInline(rawLine, options);
  markOnlyImageAsBlock(parsed.children);
  return createTextBlock$1(parsed.children, parsed.markDefs, "normal");
}
function isHorizontalRule(line) {
  return /^\s{0,3}(([-*_])\s*){3,}$/.test(line);
}
function matchListItem(line) {
  const bullet = line.match(/^\s{0,3}[-+*]\s+(.+)$/);
  if (bullet)
    return { type: "bulletList", text: bullet[1] };
  const ordered = line.match(/^\s{0,3}\d+[.)]\s+(.+)$/);
  if (ordered)
    return { type: "orderedList", text: ordered[1] };
  return null;
}
function parseList(lines, start, options) {
  const first = matchListItem(lines[start]);
  if (!first)
    return null;
  const children2 = [];
  let index = start;
  while (index < lines.length) {
    const item = matchListItem(lines[index]);
    if (!item || item.type !== first.type)
      break;
    const block = createBlockFromLine(item.text, options);
    children2.push({
      _key: createKey$2(),
      _type: "listItem",
      children: [block]
    });
    index += 1;
  }
  return {
    next: index,
    block: {
      _key: createKey$2(),
      _type: first.type,
      children: children2
    }
  };
}
function splitTableRow$1(line) {
  const trimmed = line.trim().replace(/^\|/, "").replace(/\|$/, "");
  const cells = [];
  let current = "";
  for (let index = 0; index < trimmed.length; index += 1) {
    const char = trimmed[index];
    if (char === "|" && !isEscaped$1(trimmed, index)) {
      cells.push(current.trim().replace(/\\\|/g, "|"));
      current = "";
      continue;
    }
    current += char;
  }
  cells.push(current.trim().replace(/\\\|/g, "|"));
  return cells;
}
function isTableSeparator(line) {
  const cells = splitTableRow$1(line);
  return cells.length > 0 && cells.every((cell) => /^:?-{3,}:?$/.test(cell.trim()));
}
function isLikelyTableRow$1(line) {
  return line.includes("|") && splitTableRow$1(line).length > 1;
}
function parseTable(lines, start, options) {
  if (!options.enableTables)
    return null;
  if (!isLikelyTableRow$1(lines[start]) || !lines[start + 1] || !isTableSeparator(lines[start + 1])) {
    return null;
  }
  const rows = [splitTableRow$1(lines[start])];
  let index = start + 2;
  while (index < lines.length && isLikelyTableRow$1(lines[index])) {
    rows.push(splitTableRow$1(lines[index]));
    index += 1;
  }
  const columnCount = Math.max(...rows.map((row) => row.length));
  return {
    next: index,
    block: {
      _key: createKey$2(),
      _type: "table",
      rows: rows.map((row, rowIndex) => ({
        _key: createKey$2(),
        _type: "tableRow",
        cells: Array.from({ length: columnCount }, (_, cellIndex) => {
          const cellText = row[cellIndex] || "";
          return {
            _key: createKey$2(),
            _type: "tableCell",
            type: rowIndex === 0 ? "header" : "cell",
            colspan: 1,
            rowspan: 1,
            content: [createBlockFromLine(cellText, options)]
          };
        })
      }))
    }
  };
}
function parseFence(lines, start, options) {
  const open = lines[start].match(/^\s{0,3}(```|~~~)/);
  if (!open)
    return null;
  const delimiter = open[1];
  const blocks = [];
  let index = start + 1;
  while (index < lines.length && !lines[index].trim().startsWith(delimiter)) {
    const parsed = parseInline(lines[index], options);
    parsed.children.forEach((child) => {
      if (child._type === "span") {
        child.marks = Array.from(/* @__PURE__ */ new Set([...child.marks || [], "code"]));
      }
    });
    blocks.push(createTextBlock$1(parsed.children, parsed.markDefs, "normal"));
    index += 1;
  }
  return {
    next: index < lines.length ? index + 1 : index,
    blocks
  };
}
function parseDisplayFormulaLines(lines, start) {
  const trimmed = lines[start].trim();
  const delimiter = trimmed.startsWith("$$") ? "$$" : trimmed.startsWith("\\[") ? "\\]" : null;
  const openLength = trimmed.startsWith("\\[") ? 2 : 2;
  if (!delimiter)
    return null;
  const opening = trimmed.startsWith("$$") ? "$$" : "\\[";
  let latex = trimmed.slice(openLength);
  const sameLineClose = findUnescaped(latex, delimiter, 0);
  if (sameLineClose !== -1) {
    return {
      next: start + 1,
      latex: latex.slice(0, sameLineClose).trim(),
      raw: trimmed.slice(0, openLength + sameLineClose + delimiter.length)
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
        raw: `${opening}${parts.join("\n")}${delimiter}`
      };
    }
    parts.push(lines[index]);
    index += 1;
  }
  return null;
}
function createFormulaBlock(latex) {
  return createTextBlock$1(
    [
      {
        _key: createKey$2(),
        _type: "latexFormula",
        latex,
        displayMode: "block",
        subject: "math",
        title: "",
        source: "markdown",
        styles: {}
      }
    ],
    [],
    "normal"
  );
}
function parseMarkdownLikeTextToPortableText(input, options = {}) {
  const text = normalizeInput$1(input);
  if (!text.trim())
    return [];
  const host = resolveMarkdownPluginHost(options);
  const pluginResult = normalizePluginMarkdownResult(
    runPluginMarkdownHandlersSync(host, text, "markdown"),
    host
  );
  if (pluginResult)
    return pluginResult;
  const mergedOptions = mergeOptions(options);
  const lines = text.split("\n");
  const blocks = [];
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
    if (formula == null ? void 0 : formula.latex) {
      blocks.push(createFormulaBlock(formula.latex));
      index = formula.next;
      continue;
    }
    if (isHorizontalRule(line)) {
      blocks.push({ _key: createKey$2(), _type: "horizontalRule" });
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
function parseMarkdownLikeTextToTiptap(input, options = {}) {
  const host = resolveMarkdownPluginHost(options);
  return portableTextToTiptap(
    parseMarkdownLikeTextToPortableText(input, { ...options, host }),
    { host }
  );
}
function shouldParseAsMarkdownLikeText(input) {
  const text = normalizeInput$1(input).trim();
  if (!text)
    return false;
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
    /(^|[^\\])`[^`\n]+`/
  ].some((pattern) => pattern.test(text));
}
function createKey$1() {
  return Math.random().toString(36).substring(2, 10);
}
function normalizeInput(input) {
  return String(input || "").replace(/^\uFEFF/, "").replace(/\r\n?/g, "\n");
}
function separateEmbeddedBlockTags(input) {
  return input.replace(/(<\/?(?:grid|column|table|thead|tbody|tfoot|tr|td|th|colgroup|col)\b[^>]*>)/gi, "\n$1\n").replace(/\n{3,}/g, "\n\n");
}
function decodeHtmlEntities(value) {
  const named = {
    amp: "&",
    lt: "<",
    gt: ">",
    quot: '"',
    apos: "'",
    nbsp: " "
  };
  return value.replace(/&(#x?[0-9a-f]+|[a-z]+);/gi, (raw2, entity) => {
    const key = String(entity).toLowerCase();
    if (key[0] === "#") {
      const radix = key[1] === "x" ? 16 : 10;
      const code = Number.parseInt(key.slice(radix === 16 ? 2 : 1), radix);
      return Number.isFinite(code) ? String.fromCodePoint(code) : raw2;
    }
    return named[key] || raw2;
  });
}
function parseAttributes(raw2) {
  const attrs = {};
  const attrPattern = /([:\w-]+)(?:\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s"'=<>`]+)))?/g;
  let match;
  while (match = attrPattern.exec(raw2)) {
    attrs[match[1]] = decodeHtmlEntities(match[2] ?? match[3] ?? match[4] ?? "");
  }
  return attrs;
}
function createTextBlock(text, style = "normal") {
  return {
    _key: createKey$1(),
    _type: "block",
    style,
    children: [
      {
        _key: createKey$1(),
        _type: "span",
        text,
        marks: []
      }
    ],
    markDefs: []
  };
}
function isEscaped(text, index) {
  let count = 0;
  let cursor = index - 1;
  while (cursor >= 0 && text[cursor] === "\\") {
    count += 1;
    cursor -= 1;
  }
  return count % 2 === 1;
}
function splitTableRow(line) {
  const trimmed = line.trim().replace(/^\|/, "").replace(/\|$/, "");
  const cells = [];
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
function isLikelyTableRow(line) {
  return line.includes("|") && splitTableRow(line).length > 1;
}
function isRelaxedTableSeparator(line) {
  const cells = splitTableRow(line);
  return cells.length > 0 && cells.every((cell) => /^:?-+:?$/.test(cell.trim()));
}
function collectTaggedBlock(lines, start, tagName) {
  const closePattern = new RegExp(`</${tagName}>`, "i");
  const parts = [];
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
function htmlFragmentToMarkdown(fragment) {
  let output2 = String(fragment || "");
  output2 = output2.replace(/<br\s*\/?>/gi, "\n");
  output2 = output2.replace(/<img\b([^>]*)>/gi, (_raw, attrsRaw) => {
    const attrs = parseAttributes(attrsRaw);
    const src = attrs.src || attrs["data-src"] || "";
    if (!src)
      return "";
    const alt = attrs.alt || attrs.title || "";
    return `![${alt}](${src})`;
  });
  output2 = output2.replace(/<a\b([^>]*)>([\s\S]*?)<\/a>/gi, (_raw, attrsRaw, inner) => {
    const attrs = parseAttributes(attrsRaw);
    const label = htmlFragmentToMarkdown(inner).trim() || attrs.href || "";
    if (!attrs.href)
      return label;
    return `[${label}](${attrs.href})`;
  });
  output2 = output2.replace(/<(strong|b)\b[^>]*>([\s\S]*?)<\/\1>/gi, (_raw, _tag, inner) => {
    return `**${htmlFragmentToMarkdown(inner).trim()}**`;
  });
  output2 = output2.replace(/<(em|i)\b[^>]*>([\s\S]*?)<\/\1>/gi, (_raw, _tag, inner) => {
    return `*${htmlFragmentToMarkdown(inner).trim()}*`;
  });
  output2 = output2.replace(/<(del|s|strike)\b[^>]*>([\s\S]*?)<\/\1>/gi, (_raw, _tag, inner) => {
    return `~~${htmlFragmentToMarkdown(inner).trim()}~~`;
  });
  output2 = output2.replace(/<code\b[^>]*>([\s\S]*?)<\/code>/gi, (_raw, inner) => {
    return `\`${htmlFragmentToMarkdown(inner).trim()}\``;
  });
  output2 = output2.replace(/<li\b[^>]*>/gi, "- ");
  output2 = output2.replace(/<\/(p|div|section|article|li|h[1-6])>/gi, "\n\n");
  output2 = output2.replace(/<[^>]+>/g, "");
  return decodeHtmlEntities(output2).replace(/[ \t]+\n/g, "\n").replace(/\n{3,}/g, "\n\n").trim();
}
function normalizeMarkdownChunk(chunk) {
  return htmlFragmentToMarkdown(chunk) || decodeHtmlEntities(chunk);
}
function parseCellContent(raw2, options) {
  const normalized = normalizeMarkdownChunk(raw2);
  if (!normalized.trim())
    return [createTextBlock("")];
  const content = parseFeishuMarkdownToPortableText(normalized, options);
  return content.length ? content : [createTextBlock("")];
}
function parseRelaxedMarkdownTable(lines, start, options) {
  if (options.enableTables === false)
    return null;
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
        _key: createKey$1(),
        _type: "table",
        rows: rows.map((row, rowIndex) => ({
          _key: createKey$1(),
          _type: "tableRow",
          cells: Array.from({ length: columnCount }, (_, cellIndex) => ({
            _key: createKey$1(),
            _type: "tableCell",
            type: rowIndex === 0 ? "header" : "cell",
            colspan: 1,
            rowspan: 1,
            content: parseCellContent(row[cellIndex] || "", options)
          }))
        }))
      }
    ]
  };
}
function parseHtmlTable(raw2, options) {
  if (options.enableTables === false)
    return null;
  const rows = [];
  const rowPattern = /<tr\b[^>]*>([\s\S]*?)<\/tr>/gi;
  let rowMatch;
  while (rowMatch = rowPattern.exec(raw2)) {
    const cells = [];
    const cellPattern = /<(td|th)\b([^>]*)>([\s\S]*?)<\/\1>/gi;
    let cellMatch;
    while (cellMatch = cellPattern.exec(rowMatch[1])) {
      const tagName = cellMatch[1].toLowerCase();
      const attrs = parseAttributes(cellMatch[2]);
      const colspan = Number.parseInt(attrs.colspan || "1", 10);
      const rowspan = Number.parseInt(attrs.rowspan || "1", 10);
      cells.push({
        _key: createKey$1(),
        _type: "tableCell",
        type: tagName === "th" ? "header" : "cell",
        colspan: Number.isFinite(colspan) && colspan > 0 ? colspan : 1,
        rowspan: Number.isFinite(rowspan) && rowspan > 0 ? rowspan : 1,
        content: parseCellContent(cellMatch[3], options)
      });
    }
    if (cells.length) {
      rows.push({
        _key: createKey$1(),
        _type: "tableRow",
        cells
      });
    }
  }
  if (!rows.length)
    return null;
  return {
    _key: createKey$1(),
    _type: "table",
    rows
  };
}
function parseHtmlTableBlock(lines, start, options) {
  const collected = collectTaggedBlock(lines, start, "table");
  const tableStart = collected.raw.search(/<table\b/i);
  const tableRaw = tableStart >= 0 ? collected.raw.slice(tableStart) : collected.raw;
  const table = parseHtmlTable(tableRaw, options);
  if (!table)
    return null;
  return {
    next: collected.next,
    blocks: [table]
  };
}
function parseGridBlock(lines, start, options) {
  const collected = collectTaggedBlock(lines, start, "grid");
  const columns = [];
  const ratios = [];
  const columnPattern = /<column\b([^>]*)>([\s\S]*?)<\/column>/gi;
  let match;
  while (match = columnPattern.exec(collected.raw)) {
    const attrs = parseAttributes(match[1]);
    const ratio = Number.parseFloat(attrs["width-ratio"] || "");
    ratios.push(Number.isFinite(ratio) && ratio > 0 ? ratio : 0);
    columns.push({
      _type: "column",
      styles: { verticalAlign: "top" },
      verticalAlign: "top",
      children: parseFeishuMarkdownToPortableText(match[2], options)
    });
  }
  if (!columns.length)
    return null;
  const fallbackRatio = 1 / columns.length;
  const safeRatios = ratios.map((ratio) => ratio > 0 ? ratio : fallbackRatio);
  const sum = safeRatios.reduce((total, ratio) => total + ratio, 0) || 1;
  const layout = safeRatios.map((ratio) => Number((ratio / sum * 100).toFixed(6)));
  return {
    next: collected.next,
    blocks: [
      {
        _key: createKey$1(),
        _type: "columns",
        layout,
        styles: { layout },
        columns
      }
    ]
  };
}
function parseTitleLine(line, options) {
  const title = line.match(/^\s*<title>([\s\S]*?)<\/title>\s*$/i);
  if (!title)
    return null;
  const text = decodeHtmlEntities(title[1].trim());
  if (!text)
    return [];
  return parseMarkdownLikeTextToPortableText(`# ${text}`, options);
}
function parseSheetLine(line) {
  const sheet = line.match(/^\s*<sheet\b([^>]*)>\s*<\/sheet>\s*$/i);
  if (!sheet)
    return null;
  const attrs = parseAttributes(sheet[1]);
  const sheetId = attrs["sheet-id"] || attrs.sheetId || attrs.id || "";
  const token = attrs.token || "";
  const details = [
    sheetId ? `sheet-id: ${sheetId}` : "",
    token ? `token: ${token}` : ""
  ].filter(Boolean).join(", ");
  return [createTextBlock(details ? `飞书表格（${details}）` : "飞书表格")];
}
function flushMarkdownBuffer(blocks, buffer, options) {
  if (!buffer.length)
    return;
  const chunk = normalizeMarkdownChunk(buffer.join("\n"));
  if (chunk.trim()) {
    blocks.push(...parseMarkdownLikeTextToPortableText(chunk, options));
  }
  buffer.length = 0;
}
function parseFeishuMarkdownToPortableText(input, options = {}) {
  const text = separateEmbeddedBlockTags(normalizeInput(input));
  if (!text.trim())
    return [];
  const host = resolveMarkdownPluginHost(options);
  const pluginResult = normalizePluginMarkdownResult(
    runPluginMarkdownHandlersSync(host, text, "feishu-markdown"),
    host
  );
  if (pluginResult)
    return pluginResult;
  const lines = text.split("\n");
  const blocks = [];
  const buffer = [];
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
function parseFeishuMarkdownToTiptap(input, options = {}) {
  const host = resolveMarkdownPluginHost(options);
  return portableTextToTiptap(
    parseFeishuMarkdownToPortableText(input, { ...options, host }),
    { host }
  );
}
function shouldParseAsFeishuMarkdown(input) {
  const text = normalizeInput(input).trim();
  if (!text)
    return false;
  return [
    /<title>[\s\S]*?<\/title>/i,
    /<sheet\b[^>]*><\/sheet>/i,
    /<grid\b[\s\S]*?<column\b[\s\S]*?<\/grid>/i,
    /<table\b[\s\S]*?<\/table>/i,
    /<img\b[^>]*(src|data-src)=/i,
    /<br\s*\/?>/i,
    /^\|?.+\|.+\n\|?\s*:?-{1,}:?\s*\|/m
  ].some((pattern) => pattern.test(text));
}
const defaultImageAttrs = {
  src: null,
  asset: null,
  status: "idle",
  display: "block",
  alignment: "center",
  width: "auto"
};
function createImageAttrs(attrs = {}) {
  return {
    ...defaultImageAttrs,
    ...attrs
  };
}
function createImageUploadId() {
  return `image-upload-${Date.now()}-${Math.random().toString(36).slice(2, 8)}`;
}
function createMediaUploadId(mediaType) {
  return `${mediaType}-upload-${Date.now()}-${Math.random().toString(36).slice(2, 8)}`;
}
function isImageFile(file) {
  return Boolean(file && file.type.startsWith("image/"));
}
function isAudioFile(file) {
  return Boolean(file && file.type.startsWith("audio/"));
}
function isVideoFile(file) {
  return Boolean(file && file.type.startsWith("video/"));
}
function extractImageFiles(fileList) {
  return Array.from(fileList || []).filter(isImageFile);
}
function extractAudioFiles(fileList) {
  return Array.from(fileList || []).filter(isAudioFile);
}
function extractVideoFiles(fileList) {
  return Array.from(fileList || []).filter(isVideoFile);
}
async function uploadEditorMedia(file, options) {
  if (!options.uploadHandler) {
    throw new Error("缺少 uploadHandler");
  }
  return options.uploadHandler(file, {
    uploadApi: options.uploadApi ?? null,
    uploadPath: options.uploadPath ?? null,
    mediaType: options.mediaType
  });
}
async function uploadEditorImage(file, options) {
  return uploadEditorMedia(file, {
    uploadHandler: options.uploadHandler,
    uploadApi: options.uploadApi,
    uploadPath: options.uploadPath,
    mediaType: "image"
  });
}
const imageUpload = /* @__PURE__ */ Object.freeze(/* @__PURE__ */ Object.defineProperty({
  __proto__: null,
  createImageAttrs,
  createImageUploadId,
  createMediaUploadId,
  defaultImageAttrs,
  extractAudioFiles,
  extractImageFiles,
  extractVideoFiles,
  isAudioFile,
  isImageFile,
  isVideoFile,
  uploadEditorImage,
  uploadEditorMedia
}, Symbol.toStringTag, { value: "Module" }));
const markdownPastePluginKey = new PluginKey("markdownPaste");
const INTERNAL_CLIPBOARD_PAYLOAD_ATTR = "data-weixue-editor-portable-text";
const FORMULA_HTML_PATTERN = /<math\b|<mjx-container\b|class=(?:"|')[^"']*\bkatex\b|data-latex=|data-tex=|<annotation\b[^>]*encoding=(?:"|')application\/x-(?:tex|latex)(?:"|')|<script\b[^>]*type=(?:"|')math\/tex/i;
function hasClipboardImageFiles(event) {
  var _a;
  return Array.from(((_a = event.clipboardData) == null ? void 0 : _a.files) || []).some((file) => {
    return file.type.startsWith("image/");
  });
}
function isInternalEditorHtml(html) {
  return html.includes("data-pm-slice") || html.includes(INTERNAL_CLIPBOARD_PAYLOAD_ATTR);
}
function containsLatexFormulaSyntax(text) {
  if (!text)
    return false;
  return [
    /(^|[^\\])\$\$[\s\S]+?\$\$/,
    /(^|[^\\])\$[^$\n]+\$/,
    /\\\([^\n]+?\\\)/,
    /\\\[[\s\S]+?\\\]/
  ].some((pattern) => pattern.test(text));
}
function getFormulaHost(candidate) {
  return candidate.closest(
    [
      ".katex-display",
      ".katex",
      "mjx-container",
      "math",
      "script[type^='math/tex']",
      "[data-latex]",
      "[data-tex]",
      "[data-type='latexFormula']"
    ].join(",")
  ) || candidate;
}
function getFormulaLatex(candidate) {
  return (candidate.getAttribute("data-latex") || candidate.getAttribute("data-tex") || candidate.textContent || "").trim();
}
function getFormulaDisplayMode(candidate) {
  const host = getFormulaHost(candidate);
  const attr = (host.getAttribute("data-display-mode") || host.getAttribute("display") || host.getAttribute("mode") || "").toLowerCase();
  if (attr === "block" || attr === "display" || attr === "true") {
    return "block";
  }
  if (host.closest(".katex-display, mjx-container[display='true']")) {
    return "block";
  }
  return "inline";
}
function extractFormulaAwareTextFromHtml(html) {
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
        "[data-type='latexFormula']"
      ].join(",")
    );
    const handled = /* @__PURE__ */ new Set();
    candidates.forEach((candidate) => {
      if (!candidate.isConnected)
        return;
      const latex = getFormulaLatex(candidate);
      if (!latex)
        return;
      const host = getFormulaHost(candidate);
      if (handled.has(host))
        return;
      handled.add(host);
      const placeholder = getFormulaDisplayMode(candidate) === "block" ? `
$$${latex}$$
` : `$${latex}$`;
      host.replaceWith(doc.createTextNode(placeholder));
    });
    const extracted = doc.body.innerText || doc.body.textContent || "";
    return extracted.replace(/\u00a0/g, " ").replace(/\r\n?/g, "\n").replace(/\n{3,}/g, "\n\n").trim();
  } catch {
    return "";
  }
}
function isWeixueOssUrl(src) {
  return src.includes("weixue-public.oss");
}
function shouldUploadImageSrc(src) {
  if (!src)
    return false;
  if (src.startsWith("data:image/") || src.startsWith("blob:"))
    return true;
  if (src.startsWith("http://") || src.startsWith("https://") || src.startsWith("//")) {
    return !isWeixueOssUrl(src);
  }
  return false;
}
function getExtensionFromMimeType(mimeType) {
  var _a, _b;
  const subtype = (_b = (_a = mimeType.split("/")[1]) == null ? void 0 : _a.split(";")[0]) == null ? void 0 : _b.trim();
  if (!subtype)
    return "png";
  if (subtype === "jpeg")
    return "jpg";
  if (/^[a-z0-9]+$/i.test(subtype))
    return subtype;
  return "png";
}
function normalizeRemoteImageSrc(src) {
  if (src.startsWith("//"))
    return `https:${src}`;
  return src;
}
async function imageSrcToFile(src, index) {
  const response = await fetch(normalizeRemoteImageSrc(src), { credentials: "omit" });
  if (!response.ok) {
    throw new Error(`图片下载失败：${response.status}`);
  }
  const blob = await response.blob();
  const type = blob.type || "image/png";
  const extension = getExtensionFromMimeType(type);
  return new File([blob], `pasted-image-${Date.now()}-${index}.${extension}`, { type });
}
function findImageNodeByUploadId$1(doc, uploadId) {
  let match = null;
  doc.descendants((node, pos) => {
    if (node.type.name === "image" && node.attrs.uploadId === uploadId) {
      match = { node, pos };
      return false;
    }
    return true;
  });
  return match;
}
function updateImageNodeByUploadId$1(editor, uploadId, attrs) {
  const match = findImageNodeByUploadId$1(editor.state.doc, uploadId);
  if (!match)
    return false;
  const tr = editor.state.tr.setNodeMarkup(match.pos, void 0, {
    ...match.node.attrs,
    ...attrs
  });
  editor.view.dispatch(tr);
  return true;
}
function prepareRemoteImageUploads(nodes, uploadHandler) {
  const tasks = [];
  const visit = (node) => {
    var _a;
    if (!node)
      return;
    if (node.type === "image" && shouldUploadImageSrc((_a = node.attrs) == null ? void 0 : _a.src) && uploadHandler) {
      const uploadId = createImageUploadId();
      tasks.push({ uploadId, src: node.attrs.src });
      node.attrs = {
        ...node.attrs,
        status: "uploading",
        uploadId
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
function uploadPreparedImages(editor, tasks, options) {
  tasks.forEach((task, index) => {
    void imageSrcToFile(task.src, index).then((file) => uploadEditorImage(file, options)).then((result) => {
      updateImageNodeByUploadId$1(editor, task.uploadId, {
        src: result.url,
        asset: result.asset ?? null,
        status: "success",
        uploadId: null
      });
    }).catch(() => {
      updateImageNodeByUploadId$1(editor, task.uploadId, {
        status: "error"
      });
    });
  });
}
const MarkdownPaste = Extension.create({
  name: "markdownPaste",
  addOptions() {
    return {
      // 编辑器传入的合并工具列表（defaultTools + enabledTools）
      enabledTools: [],
      uploadHandler: null,
      uploadApi: null,
      uploadPath: null,
      getPluginHost: void 0
    };
  },
  addProseMirrorPlugins() {
    return [
      new Plugin({
        key: markdownPastePluginKey,
        props: {
          handlePaste: (view, event) => {
            var _a, _b, _c, _d;
            const text = ((_a = event.clipboardData) == null ? void 0 : _a.getData("text/plain")) || "";
            const html = ((_b = event.clipboardData) == null ? void 0 : _b.getData("text/html")) || "";
            if (!text && !html || hasClipboardImageFiles(event)) {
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
              host: (_d = (_c = this.options).getPluginHost) == null ? void 0 : _d.call(_c)
            };
            const formulaHtmlText = options.enableLatexFormula ? extractFormulaAwareTextFromHtml(html) : "";
            const shouldPreferFormulaHtml = Boolean(
              formulaHtmlText && shouldParseAsMarkdownLikeText(formulaHtmlText) && !containsLatexFormulaSyntax(text)
            );
            const pluginInput = text || html;
            const pluginPortableText = options.host && pluginInput ? normalizePluginMarkdownResult(
              runPluginMarkdownHandlersSync(options.host, pluginInput, "paste"),
              options.host
            ) : null;
            const doc = pluginPortableText ? portableTextToTiptap(pluginPortableText, { host: options.host }) : text && shouldParseAsFeishuMarkdown(text) ? parseFeishuMarkdownToTiptap(text, options) : shouldPreferFormulaHtml ? parseMarkdownLikeTextToTiptap(formulaHtmlText, options) : text && shouldParseAsMarkdownLikeText(text) ? parseMarkdownLikeTextToTiptap(text, options) : html && shouldParseAsFeishuMarkdown(html) ? parseFeishuMarkdownToTiptap(html, options) : formulaHtmlText && shouldParseAsMarkdownLikeText(formulaHtmlText) ? parseMarkdownLikeTextToTiptap(formulaHtmlText, options) : null;
            if (!doc)
              return false;
            const content = doc.content || [];
            if (!content.length)
              return false;
            const uploadTasks = prepareRemoteImageUploads(content, this.options.uploadHandler);
            event.preventDefault();
            const inserted = this.editor.chain().focus().insertContentAt(
              { from: view.state.selection.from, to: view.state.selection.to },
              content,
              { updateSelection: true }
            ).run();
            if (inserted && uploadTasks.length) {
              uploadPreparedImages(this.editor, uploadTasks, this.options);
            }
            return inserted;
          }
        }
      })
    ];
  }
});
function repairFreeLayoutPaste(content, context) {
  let valid = true;
  const selection = context.editor.state.selection.$from;
  const target = selection.depth > 1 && ["paragraph", "heading"].includes(selection.parent.type.name) && selection.node(selection.depth - 1).type.name === "freeLayoutContainer" ? selection.parent.attrs._key : null;
  const visit = (node, path, scope) => {
    const containerScope = node.type === "freeLayoutContainer" ? path : scope;
    let attrs = node.attrs;
    if (node.type === "freeLayoutImage") {
      let anchorKey = null;
      if (scope) {
        const candidates = context.mappings.filter((mapping) => {
          var _a;
          return mapping.path.length === scope.length + 1 && scope.every((part, index) => mapping.path[index] === part) && ["paragraph", "heading"].includes(mapping.type) && mapping.sourceKey === ((_a = node.attrs) == null ? void 0 : _a.anchorKey);
        });
        if (candidates.length === 1)
          anchorKey = candidates[0].targetKey || null;
      } else
        anchorKey = target;
      if (!anchorKey)
        valid = false;
      else
        attrs = { ...attrs, anchorKey };
    }
    return { ...node, ...attrs ? { attrs } : {}, ...node.content ? { content: node.content.map((child, index) => visit(child, [...path, index], containerScope)) } : {} };
  };
  const next = content.map((node, index) => visit(node, [index]));
  return valid ? next : null;
}
const KEYED_NODE_TYPES$1 = /* @__PURE__ */ new Set([
  "paragraph",
  "heading",
  "blockquote",
  "listItem",
  "image",
  "audio",
  "video",
  "columns",
  "column",
  "latexFormula",
  "flowChart",
  "flowChartStep",
  "table",
  "tableRow",
  "tableCell",
  "tableHeader"
]);
const NODE_ID_PREFIXES = {
  blank: "blank",
  wordBlank: "wb",
  insertSquare: "sq",
  paragraphMarker: "parag",
  normalBlank: "nb"
};
function asNonEmptyString(value) {
  if (typeof value !== "string")
    return null;
  const normalized = value.trim();
  return normalized || null;
}
function registerId(state, value) {
  const id = asNonEmptyString(value);
  if (!id)
    return;
  state.usedIds.add(id);
  const match = /^(.*)-(\d+)$/.exec(id);
  if (!match)
    return;
  const prefix = match[1];
  const number = Number(match[2]);
  if (!Number.isFinite(number))
    return;
  state.maxIdByPrefix.set(prefix, Math.max(state.maxIdByPrefix.get(prefix) || 0, number));
}
function getContentOptionGroups(attrs) {
  if (Array.isArray(attrs.groups) && attrs.groups.length)
    return attrs.groups;
  return [attrs];
}
function collectContentOptionIdentities(state, attrs) {
  getContentOptionGroups(attrs).forEach((group) => {
    const key = asNonEmptyString((group == null ? void 0 : group._key) || (group == null ? void 0 : group.key));
    if (key)
      state.usedKeys.add(key);
    if (Array.isArray(group == null ? void 0 : group.options)) {
      group.options.forEach((option) => registerId(state, option == null ? void 0 : option.id));
    }
  });
}
function collectFlowChartIdentities(state, chartInput) {
  if (!chartInput)
    return;
  const chart = normalizeFlowChart(chartInput);
  state.usedKeys.add(chart._key);
  chart.nodes.forEach((node) => {
    state.usedKeys.add(node._key);
    node.children.forEach((child) => {
      const key = asNonEmptyString(child == null ? void 0 : child._key);
      if (key)
        state.usedKeys.add(key);
      if ((child == null ? void 0 : child._type) === "normalBlank")
        registerId(state, child.id);
    });
  });
  chart.edges.forEach((edge) => {
    var _a, _b;
    state.usedKeys.add(edge._key);
    (_b = (_a = edge.label) == null ? void 0 : _a.children) == null ? void 0 : _b.forEach((child) => {
      const key = asNonEmptyString(child == null ? void 0 : child._key);
      if (key)
        state.usedKeys.add(key);
      if ((child == null ? void 0 : child._type) === "normalBlank")
        registerId(state, child.id);
    });
  });
  chart.answerBank.forEach((item) => state.usedKeys.add(item._key));
}
function collectImageBlankIdentities(state, attrs) {
  if (!Array.isArray(attrs == null ? void 0 : attrs.blanks))
    return;
  attrs.blanks.forEach((blank) => {
    const key = asNonEmptyString(blank == null ? void 0 : blank._key);
    if (key)
      state.usedKeys.add(key);
    registerId(state, blank == null ? void 0 : blank.id);
  });
}
function createIdentityState(doc) {
  var _a;
  const state = {
    mappings: [],
    usedKeys: /* @__PURE__ */ new Set(),
    usedIds: /* @__PURE__ */ new Set(),
    maxIdByPrefix: /* @__PURE__ */ new Map(),
    highlightIds: /* @__PURE__ */ new Map(),
    contentOptionKeys: /* @__PURE__ */ new Map(),
    contentOptionIds: /* @__PURE__ */ new Map()
  };
  (_a = doc == null ? void 0 : doc.descendants) == null ? void 0 : _a.call(doc, (node) => {
    var _a2, _b, _c, _d, _e, _f;
    const key = asNonEmptyString((_a2 = node.attrs) == null ? void 0 : _a2._key);
    if (key)
      state.usedKeys.add(key);
    registerId(state, (_b = node.attrs) == null ? void 0 : _b.id);
    if (((_c = node.type) == null ? void 0 : _c.name) === "flowChart")
      collectFlowChartIdentities(state, (_d = node.attrs) == null ? void 0 : _d.chart);
    if (((_e = node.type) == null ? void 0 : _e.name) === "image")
      collectImageBlankIdentities(state, node.attrs || {});
    (_f = node.marks) == null ? void 0 : _f.forEach((mark) => {
      var _a3, _b2, _c2;
      if (((_a3 = mark.type) == null ? void 0 : _a3.name) === "questionHighlight")
        registerId(state, (_b2 = mark.attrs) == null ? void 0 : _b2.id);
      if (((_c2 = mark.type) == null ? void 0 : _c2.name) === "contentOptionBlock") {
        collectContentOptionIdentities(state, mark.attrs || {});
      }
    });
  });
  return state;
}
function createKey(state) {
  let key = "";
  do {
    key = Math.random().toString(36).substring(2, 10);
  } while (!key || state.usedKeys.has(key));
  state.usedKeys.add(key);
  return key;
}
function createId$1(state, prefix) {
  let next = (state.maxIdByPrefix.get(prefix) || 0) + 1;
  let id = `${prefix}-${String(next).padStart(3, "0")}`;
  while (state.usedIds.has(id)) {
    next += 1;
    id = `${prefix}-${String(next).padStart(3, "0")}`;
  }
  state.maxIdByPrefix.set(prefix, next);
  state.usedIds.add(id);
  return id;
}
function mappedIdentity(map, source, create, fallbackKey) {
  const mapKey = asNonEmptyString(source) || fallbackKey;
  const existing = map.get(mapKey);
  if (existing)
    return existing;
  const next = create();
  map.set(mapKey, next);
  return next;
}
function rekeyContentOptionAttrs(state, attrs) {
  const sourceGroups = getContentOptionGroups(attrs);
  const groups = sourceGroups.map((sourceGroup, groupIndex) => {
    const group = { ...sourceGroup };
    const sourceKey = asNonEmptyString(group._key || group.key);
    const signature = sourceKey || JSON.stringify([
      group.name || "",
      group.range_content || "",
      group.options || [],
      groupIndex
    ]);
    const nextKey = mappedIdentity(
      state.contentOptionKeys,
      sourceKey,
      () => createKey(state),
      `missing-content-option:${signature}`
    );
    group._key = nextKey;
    if ("key" in group)
      group.key = nextKey;
    if (Array.isArray(group.options)) {
      group.options = group.options.map((sourceOption, optionIndex) => {
        const option = { ...sourceOption };
        const sourceId = asNonEmptyString(option.id);
        const optionMapKey = `${signature}:${sourceId || optionIndex}`;
        option.id = mappedIdentity(
          state.contentOptionIds,
          optionMapKey,
          () => createId$1(state, "copt"),
          optionMapKey
        );
        return option;
      });
    }
    return group;
  });
  return {
    ...attrs,
    ...groups[0],
    groups
  };
}
function rekeyMark(state, mark, markIndex) {
  if (!(mark == null ? void 0 : mark.attrs))
    return mark;
  if (mark.type === "questionHighlight") {
    const sourceId = asNonEmptyString(mark.attrs.id);
    return {
      ...mark,
      attrs: {
        ...mark.attrs,
        id: mappedIdentity(
          state.highlightIds,
          sourceId,
          () => createId$1(state, "high"),
          `missing-highlight:${markIndex}`
        )
      }
    };
  }
  if (mark.type === "contentOptionBlock") {
    return {
      ...mark,
      attrs: rekeyContentOptionAttrs(state, mark.attrs)
    };
  }
  return mark;
}
function rekeyNode(state, node, path) {
  var _a, _b;
  const attrs = node.attrs ? { ...node.attrs } : void 0;
  if (attrs && (KEYED_NODE_TYPES$1.has(node.type || "") || "_key" in attrs)) {
    attrs._key = createKey(state);
  }
  const idPrefix = node.type ? NODE_ID_PREFIXES[node.type] : void 0;
  if (attrs && idPrefix)
    attrs.id = createId$1(state, idPrefix);
  if (attrs && node.type === "flowChart" && attrs.chart) {
    const chart = normalizeFlowChart(attrs.chart);
    const nodeKeyMap = /* @__PURE__ */ new Map();
    chart.nodes.forEach((flowNode) => nodeKeyMap.set(flowNode._key, createKey(state)));
    const rekeyInline = (child) => ({
      ...child,
      _key: createKey(state),
      ...(child == null ? void 0 : child._type) === "normalBlank" ? { id: createId$1(state, "fb") } : {},
      ...(child == null ? void 0 : child._type) === "wordBlank" ? {
        id: createId$1(state, "wb"),
        ...Array.isArray(child.options) ? {
          options: child.options.map((option) => ({ ...option, _key: createKey(state) }))
        } : {}
      } : {}
    });
    const nextChart = {
      ...chart,
      _key: attrs._key,
      nodes: chart.nodes.map((flowNode) => ({
        ...flowNode,
        _key: nodeKeyMap.get(flowNode._key),
        children: flowNode.children.map(rekeyInline)
      })),
      edges: chart.edges.map((edge) => ({
        ...edge,
        _key: createKey(state),
        source: { ...edge.source, nodeKey: nodeKeyMap.get(edge.source.nodeKey) },
        target: { ...edge.target, nodeKey: nodeKeyMap.get(edge.target.nodeKey) },
        ...edge.label ? {
          label: { ...edge.label, children: edge.label.children.map(rekeyInline) }
        } : {}
      })),
      answerBank: chart.answerBank.map((item) => ({ ...item, _key: createKey(state) }))
    };
    attrs.chart = nextChart;
  }
  if (attrs && node.type === "image" && Array.isArray(attrs.blanks)) {
    attrs.blanks = attrs.blanks.map((blank) => ({
      ...blank,
      _key: createKey(state),
      id: createId$1(state, "image-blank")
    }));
  }
  state.mappings.push({ path: [...path], type: node.type || "", sourceKey: (_a = node.attrs) == null ? void 0 : _a._key, targetKey: attrs == null ? void 0 : attrs._key, sourceId: (_b = node.attrs) == null ? void 0 : _b.id, targetId: attrs == null ? void 0 : attrs.id });
  return {
    ...node,
    ...attrs ? { attrs } : {},
    ...node.marks ? { marks: node.marks.map((mark, markIndex) => rekeyMark(state, mark, markIndex)) } : {},
    ...node.content ? { content: node.content.map((child, index) => rekeyNode(state, child, [...path, index])) } : {}
  };
}
function regeneratePastedContentIdentities(content, existingDoc, repair) {
  const state = createIdentityState(existingDoc);
  const result = content.map((node, index) => rekeyNode(state, node, [index]));
  return repair ? repair(result, state.mappings) || [] : result;
}
function regeneratePastedSliceIdentities(slice2, existingDoc, repair) {
  const content = regeneratePastedContentIdentities(
    slice2.content.toJSON() || [],
    existingDoc,
    repair
  );
  if (!content.length)
    return Slice.empty;
  return new Slice(Fragment.fromJSON(existingDoc.type.schema, content), slice2.openStart, slice2.openEnd);
}
const MIME_PORTABLE_TEXT = "application/x-weixue-editor-portable-text";
const MIME_PORTABLE_TEXT_LEGACY = "text/x-weixue-editor-portable-text";
const HTML_PAYLOAD_ATTR = "data-weixue-editor-portable-text";
function isTableishNode(node) {
  return ["table", "tableRow", "tableCell", "tableHeader"].includes(node == null ? void 0 : node.type);
}
function containsTableNode(value) {
  if (!value)
    return false;
  if (Array.isArray(value))
    return value.some(containsTableNode);
  if (isTableishNode(value))
    return true;
  return containsTableNode(value.content);
}
function containsFreeLayoutNode(value) {
  if (Array.isArray(value))
    return value.some(containsFreeLayoutNode);
  if (!value)
    return false;
  return ["freeLayoutContainer", "freeLayoutImage"].includes(value.type || value._type) || ["content", "children", "columns", "rows"].some((key) => containsFreeLayoutNode(value[key]));
}
function normalizeClipboardContent(content) {
  if (!Array.isArray(content) || !content.length)
    return [];
  if (content.every((node) => (node == null ? void 0 : node.type) === "tableRow")) {
    return [{ type: "table", content }];
  }
  if (content.every((node) => (node == null ? void 0 : node.type) === "tableCell" || (node == null ? void 0 : node.type) === "tableHeader")) {
    return [{ type: "table", content: [{ type: "tableRow", content }] }];
  }
  return content;
}
function sliceToPortableText(slice2, host) {
  var _a, _b;
  const content = normalizeClipboardContent(((_b = (_a = slice2 == null ? void 0 : slice2.content) == null ? void 0 : _a.toJSON) == null ? void 0 : _b.call(_a)) || []);
  const hasExternalPlugins = host == null ? void 0 : host.pluginIds.some((id) => id !== CORE_PLUGIN_ID);
  if (!containsTableNode(content) && !hasExternalPlugins && !containsFreeLayoutNode(content))
    return [];
  const portableText = tiptapToPortableText({
    type: "doc",
    content
  }, { host });
  const transformed = host ? runPluginClipboardHandlers(host, portableText, "serialize") : portableText;
  return Array.isArray(transformed) ? transformed : portableText;
}
function createPayload(content) {
  return JSON.stringify({
    version: 1,
    content
  });
}
function parsePayload(raw2) {
  if (!raw2)
    return null;
  try {
    const payload = JSON.parse(raw2);
    if (Array.isArray(payload))
      return payload;
    if ((payload == null ? void 0 : payload.version) === 1 && Array.isArray(payload.content))
      return payload.content;
  } catch {
    return null;
  }
  return null;
}
function appendHtmlPayload(html, payload) {
  try {
    const template2 = document.createElement("template");
    template2.innerHTML = html;
    const target = template2.content.firstElementChild;
    if (target) {
      target.setAttribute(HTML_PAYLOAD_ATTR, encodeURIComponent(payload));
      return template2.innerHTML;
    }
  } catch {
  }
  return html;
}
function extractPayloadFromHtml(html) {
  var _a;
  if (!html || !html.includes(HTML_PAYLOAD_ATTR))
    return null;
  try {
    const doc = new DOMParser().parseFromString(html, "text/html");
    const encoded = (_a = doc.querySelector(`[${HTML_PAYLOAD_ATTR}]`)) == null ? void 0 : _a.getAttribute(HTML_PAYLOAD_ATTR);
    return encoded ? parsePayload(decodeURIComponent(encoded)) : null;
  } catch {
    return null;
  }
}
function readClipboardPayload(data) {
  if (!data)
    return null;
  return parsePayload(data.getData(MIME_PORTABLE_TEXT)) || parsePayload(data.getData(MIME_PORTABLE_TEXT_LEGACY)) || extractPayloadFromHtml(data.getData("text/html"));
}
function writeClipboardPayload(data, html, text, payload) {
  data.clearData();
  data.setData("text/html", appendHtmlPayload(html, payload));
  data.setData("text/plain", text);
  try {
    data.setData(MIME_PORTABLE_TEXT, payload);
    data.setData(MIME_PORTABLE_TEXT_LEGACY, payload);
  } catch {
  }
}
function containsPortableTable(value) {
  if (!value)
    return false;
  if (Array.isArray(value))
    return value.some(containsPortableTable);
  if (value._type === "table")
    return true;
  return containsPortableTable(value.children) || containsPortableTable(value.content) || containsPortableTable(value.columns) || containsPortableTable(value.rows);
}
const PortableTextClipboard = Extension.create({
  name: "portableTextClipboard",
  addOptions() {
    return {
      // 编辑器传入的合并工具列表（defaultTools + enabledTools）
      enabledTools: [],
      getPluginHost: void 0
    };
  },
  addProseMirrorPlugins() {
    return [
      new Plugin({
        key: new PluginKey("portableTextClipboard"),
        props: {
          handleDOMEvents: {
            copy: (view, event) => {
              var _a, _b;
              const clipboardEvent = event;
              const { selection } = view.state;
              const data = clipboardEvent.clipboardData;
              if (selection.empty || !data)
                return false;
              const serialized = view.serializeForClipboard(selection.content());
              const portableText = sliceToPortableText(serialized.slice, (_b = (_a = this.options).getPluginHost) == null ? void 0 : _b.call(_a));
              if (!portableText.length)
                return false;
              const payload = createPayload(portableText);
              clipboardEvent.preventDefault();
              writeClipboardPayload(data, serialized.dom.innerHTML, serialized.text, payload);
              return true;
            },
            cut: (view, event) => {
              var _a, _b;
              const clipboardEvent = event;
              const { selection } = view.state;
              const data = clipboardEvent.clipboardData;
              if (selection.empty || !data)
                return false;
              const serialized = view.serializeForClipboard(selection.content());
              const portableText = sliceToPortableText(serialized.slice, (_b = (_a = this.options).getPluginHost) == null ? void 0 : _b.call(_a));
              if (!portableText.length)
                return false;
              const payload = createPayload(portableText);
              clipboardEvent.preventDefault();
              writeClipboardPayload(data, serialized.dom.innerHTML, serialized.text, payload);
              view.dispatch(view.state.tr.deleteSelection().scrollIntoView().setMeta("uiEvent", "cut"));
              return true;
            }
          },
          handlePaste: (view, event) => {
            var _a, _b, _c;
            const clipboardEvent = event;
            const rawPortableText = readClipboardPayload(clipboardEvent.clipboardData);
            const host = (_b = (_a = this.options).getPluginHost) == null ? void 0 : _b.call(_a);
            const transformed = host && rawPortableText ? runPluginClipboardHandlers(host, rawPortableText, "parse") : rawPortableText;
            const portableText = Array.isArray(transformed) ? transformed : rawPortableText;
            if (!(portableText == null ? void 0 : portableText.length))
              return false;
            const hasExternalPlugins = host == null ? void 0 : host.pluginIds.some((id) => id !== CORE_PLUGIN_ID);
            if (!containsPortableTable(portableText) && !hasExternalPlugins && !containsFreeLayoutNode(portableText))
              return false;
            if (containsPortableTable(portableText) && !((_c = this.options.enabledTools) == null ? void 0 : _c.includes("table")))
              return false;
            const doc = portableTextToTiptap(portableText, { host });
            const content = regeneratePastedContentIdentities(doc.content || [], view.state.doc, (content2, mappings) => {
              const builtIn = repairFreeLayoutPaste(content2, { mappings, editor: this.editor });
              return builtIn && repairPluginPastedReferences(host, builtIn, mappings, this.editor);
            });
            if (!content.length) {
              clipboardEvent.preventDefault();
              return true;
            }
            clipboardEvent.preventDefault();
            return this.editor.chain().focus().command(({ tr }) => {
              closeHistory(tr);
              return true;
            }).insertContentAt(
              { from: view.state.selection.from, to: view.state.selection.to },
              content,
              { updateSelection: true }
            ).run();
          }
        }
      })
    ];
  }
});
function safeRawValue(value) {
  if (typeof value !== "string")
    return value ?? null;
  try {
    return JSON.parse(value);
  } catch {
    return value;
  }
}
const commonAttributes = {
  portableType: { default: "unknown" },
  rawValue: { default: null }
};
const UnsupportedBlock = Node.create({
  name: "unsupportedBlock",
  group: "block",
  atom: true,
  selectable: true,
  draggable: false,
  addAttributes: () => commonAttributes,
  parseHTML() {
    return [{
      tag: 'div[data-type="wxe-unsupported-block"]',
      getAttrs: (element) => ({
        portableType: element.dataset.portableType || "unknown",
        rawValue: safeRawValue(element.dataset.rawValue)
      })
    }];
  },
  renderHTML({ HTMLAttributes }) {
    return ["div", mergeAttributes({
      "data-type": "wxe-unsupported-block",
      "data-portable-type": HTMLAttributes.portableType || "unknown",
      class: "WXE-unsupported-content WXE-unsupported-block",
      contenteditable: "false"
    }), `缺少内容插件：${String(HTMLAttributes.portableType || "unknown")}`];
  }
});
const UnsupportedInline = Node.create({
  name: "unsupportedInline",
  inline: true,
  group: "inline",
  atom: true,
  selectable: true,
  draggable: false,
  addAttributes: () => commonAttributes,
  parseHTML() {
    return [{
      tag: 'span[data-type="wxe-unsupported-inline"]',
      getAttrs: (element) => ({
        portableType: element.dataset.portableType || "unknown",
        rawValue: safeRawValue(element.dataset.rawValue)
      })
    }];
  },
  renderHTML({ HTMLAttributes }) {
    return ["span", mergeAttributes({
      "data-type": "wxe-unsupported-inline",
      "data-portable-type": HTMLAttributes.portableType || "unknown",
      class: "WXE-unsupported-content WXE-unsupported-inline",
      contenteditable: "false"
    }), `缺少插件：${String(HTMLAttributes.portableType || "unknown")}`];
  }
});
const UnsupportedMark = Mark.create({
  name: "unsupportedMark",
  inclusive: true,
  addAttributes() {
    return {
      markKey: { default: null },
      portableType: { default: "unknown" },
      rawValue: { default: null }
    };
  },
  parseHTML() {
    return [{
      tag: 'span[data-type="wxe-unsupported-mark"]',
      getAttrs: (element) => ({
        markKey: element.dataset.markKey || null,
        portableType: element.dataset.portableType || "unknown",
        rawValue: safeRawValue(element.dataset.rawValue)
      })
    }];
  },
  renderHTML({ HTMLAttributes }) {
    return ["span", mergeAttributes({
      "data-type": "wxe-unsupported-mark",
      "data-mark-key": HTMLAttributes.markKey || "",
      "data-portable-type": HTMLAttributes.portableType || "unknown",
      class: "WXE-unsupported-mark"
    }), 0];
  }
});
const UnsupportedContentExtensions = [UnsupportedBlock, UnsupportedInline, UnsupportedMark];
const BlankNode_vue_vue_type_style_index_0_scoped_e477a2b2_lang = "";
const _hoisted_1$k = {
  key: 0,
  class: "hover-tooltip"
};
const _sfc_main$o = {
  __name: "BlankNode",
  props: nodeViewProps,
  setup(__props) {
    const props = __props;
    const handleClick = () => {
      window.dispatchEvent(
        new CustomEvent("editor-blank-clicked", {
          detail: { ...props.node.attrs }
        })
      );
    };
    return (_ctx, _cache) => {
      return openBlock(), createBlock(unref(NodeViewWrapper), {
        as: "span",
        class: "toefl-blank-wrapper"
      }, {
        default: withCtx(() => [
          createElementVNode("span", {
            class: normalizeClass(["blank-container", { "is-selected": _ctx.selected }]),
            onClick: handleClick
          }, [
            (openBlock(true), createElementBlock(Fragment$1, null, renderList(_ctx.node.attrs.mark, (item, index) => {
              return openBlock(), createElementBlock("span", {
                key: index,
                class: normalizeClass(["char-box", { "is-input": item.is_input }])
              }, toDisplayString(item.is_input ? "　" : item.value), 3);
            }), 128)),
            _ctx.selected && _ctx.node.attrs.original ? (openBlock(), createElementBlock("span", _hoisted_1$k, " 原词: " + toDisplayString(_ctx.node.attrs.original), 1)) : createCommentVNode("", true)
          ], 2)
        ]),
        _: 1
      });
    };
  }
};
const BlankNode = /* @__PURE__ */ _export_sfc(_sfc_main$o, [["__scopeId", "data-v-e477a2b2"]]);
const Blank = Node.create({
  name: "blank",
  inline: true,
  group: "inline",
  atom: true,
  draggable: true,
  addAttributes() {
    return {
      id: { default: null },
      mark: { default: [] },
      // 🚀 核心：存储切片数组
      original: { default: "" },
      status: { default: "idle" }
      // 🚀 补上状态字段，用于 UI 表现（如 loading）
    };
  },
  parseHTML() {
    return [
      {
        tag: 'span[data-type="blank"]',
        getAttrs: (node) => {
          const el = node;
          return {
            id: el.getAttribute("data-id") || null,
            mark: el.getAttribute("data-mark") ? JSON.parse(el.getAttribute("data-mark")) : [],
            original: el.getAttribute("data-original") || ""
          };
        }
      }
    ];
  },
  renderHTML({ HTMLAttributes }) {
    const { id, mark, original, ...restAttrs } = HTMLAttributes;
    return [
      "span",
      mergeAttributes(restAttrs, {
        "data-type": "blank",
        "data-id": id || "",
        "data-mark": Array.isArray(mark) ? JSON.stringify(mark) : "[]",
        "data-original": original || ""
      })
    ];
  },
  addNodeView() {
    return VueNodeViewRenderer(BlankNode);
  },
  addCommands() {
    return {
      insertBlank: (options) => ({ chain }) => {
        return chain().insertContent({ type: this.name, attrs: options }).run();
      },
      updateBlank: (options) => ({ tr, state, dispatch }) => {
        let found = false;
        state.doc.nodesBetween(
          0,
          state.doc.content.size,
          (node, pos) => {
            if (found)
              return;
            if (node.type.name === "blank" && node.attrs.id === options.id) {
              if (dispatch) {
                tr.setNodeMarkup(pos, void 0, {
                  ...node.attrs,
                  mark: options.mark,
                  original: options.original
                });
              }
              found = true;
            }
          }
        );
        return found;
      }
    };
  }
});
registerTransformer("blank", {
  // 处理数据回显：将后端存储的 blank 转换为 Tiptap 节点
  toTiptap: (child) => ({
    type: "blank",
    attrs: {
      id: child.id,
      mark: child.mark || [],
      // V2.0 引入的字母级切片数据
      original: child.original,
      status: "success"
    }
  }),
  // 处理数据保存：将 Tiptap 节点转换回后端存储格式
  toPortableText: (node) => {
    var _a, _b, _c;
    return {
      _type: "blank",
      id: (_a = node.attrs) == null ? void 0 : _a.id,
      mark: ((_b = node.attrs) == null ? void 0 : _b.mark) || [],
      original: (_c = node.attrs) == null ? void 0 : _c.original
      // 原词冗余用于快速还原
    };
  }
});
const InsertSquareNode_vue_vue_type_style_index_0_scoped_3a53a0de_lang = "";
const _sfc_main$n = {
  __name: "InsertSquareNode",
  props: nodeViewProps,
  setup(__props) {
    const props = __props;
    const handleClick = () => {
      window.dispatchEvent(
        new CustomEvent("editor-square-clicked", {
          detail: { id: props.node.attrs.id }
        })
      );
    };
    return (_ctx, _cache) => {
      return openBlock(), createBlock(unref(NodeViewWrapper), {
        as: "span",
        class: "toefl-square-wrapper"
      }, {
        default: withCtx(() => [
          createElementVNode("span", {
            class: normalizeClass(["square-icon", { "is-selected": _ctx.selected }]),
            onClick: handleClick,
            title: "句子插入题位置",
            contenteditable: "false"
          }, [
            _cache[0] || (_cache[0] = createTextVNode(" [■ ", -1)),
            createElementVNode("span", null, toDisplayString(_ctx.node.attrs.id), 1),
            _cache[1] || (_cache[1] = createTextVNode("] ", -1))
          ], 2)
        ]),
        _: 1
      });
    };
  }
};
const SquareNode = /* @__PURE__ */ _export_sfc(_sfc_main$n, [["__scopeId", "data-v-3a53a0de"]]);
const InsertSquare = Node.create({
  name: "insertSquare",
  inline: true,
  group: "inline",
  atom: true,
  addAttributes() {
    return { id: { default: null } };
  },
  parseHTML() {
    return [{ tag: 'span[data-type="insertSquare"]' }];
  },
  renderHTML({ HTMLAttributes }) {
    return ["span", mergeAttributes(HTMLAttributes, { "data-type": "insertSquare" })];
  },
  // 绑定 Vue 渲染器
  addNodeView() {
    return VueNodeViewRenderer(SquareNode);
  },
  addCommands() {
    return {
      insertSquare: (id) => ({ chain }) => {
        return chain().insertContent({ type: this.name, attrs: { id } }).run();
      }
    };
  }
});
registerTransformer("insertSquare", {
  toTiptap: (child) => ({
    type: "insertSquare",
    attrs: { id: child.id, status: "success" }
  }),
  toPortableText: (node) => {
    var _a;
    return {
      _type: "insertSquare",
      id: (_a = node.attrs) == null ? void 0 : _a.id
    };
  }
});
const MarkerNode_vue_vue_type_style_index_0_scoped_ffcf8cbf_lang = "";
const _hoisted_1$j = { class: "marker-id" };
const _sfc_main$m = {
  __name: "MarkerNode",
  props: nodeViewProps,
  setup(__props) {
    const props = __props;
    const handleClick = () => {
      window.dispatchEvent(
        new CustomEvent("editor-marker-clicked", {
          detail: { id: props.node.attrs.id }
        })
      );
    };
    return (_ctx, _cache) => {
      return openBlock(), createBlock(unref(NodeViewWrapper), {
        as: "span",
        class: "toefl-marker-wrapper"
      }, {
        default: withCtx(() => [
          createElementVNode("span", {
            class: normalizeClass(["marker-icon", { "is-selected": _ctx.selected }]),
            onClick: handleClick
          }, [
            _cache[0] || (_cache[0] = createTextVNode(" 📍 ", -1)),
            createElementVNode("span", _hoisted_1$j, toDisplayString(_ctx.node.attrs.id), 1)
          ], 2)
        ]),
        _: 1
      });
    };
  }
};
const MarkerNode = /* @__PURE__ */ _export_sfc(_sfc_main$m, [["__scopeId", "data-v-ffcf8cbf"]]);
const ParagraphMarker = Node.create({
  name: "paragraphMarker",
  inline: true,
  group: "inline",
  atom: true,
  draggable: true,
  addAttributes() {
    return {
      id: { default: null }
    };
  },
  parseHTML() {
    return [{ tag: 'span[data-type="paragraphMarker"]' }];
  },
  renderHTML({ HTMLAttributes }) {
    return ["span", mergeAttributes(HTMLAttributes, { "data-type": "paragraphMarker" })];
  },
  // 绑定 Vue 渲染器
  addNodeView() {
    return VueNodeViewRenderer(MarkerNode);
  },
  addCommands() {
    return {
      insertParagraphMarker: (id) => ({ chain }) => {
        return chain().insertContent({
          type: this.name,
          attrs: { id }
        }).run();
      }
    };
  }
});
registerTransformer("paragraphMarker", {
  toTiptap: (child) => ({
    type: "paragraphMarker",
    attrs: { id: child.id, status: "success" }
  }),
  toPortableText: (node) => {
    var _a;
    return {
      _type: "paragraphMarker",
      id: (_a = node.attrs) == null ? void 0 : _a.id
    };
  }
});
function getParagraphNumberTarget(state) {
  const { selection } = state;
  const { $from, $to } = selection;
  if (!(selection instanceof TextSelection) || !$from.sameParent($to))
    return null;
  if ($from.parent.type.name !== "paragraph")
    return null;
  for (let depth = 1; depth < $from.depth; depth += 1) {
    if (!["columns", "column"].includes($from.node(depth).type.name))
      return null;
  }
  return { node: $from.parent, pos: $from.before() };
}
function getGutterWidth(doc) {
  const labels = [];
  doc.descendants((node) => {
    if (node.isTextblock)
      labels.push({ paragraphNumber: node.attrs.paragraphNumber, paragraphNumberStyle: node.attrs.paragraphNumberStyle });
  });
  return paragraphNumberGutterWidth(labels);
}
function numberDecorations(doc) {
  const decorations = [];
  doc.descendants((node, pos) => {
    const label = normalizeParagraphNumber(node.attrs.paragraphNumber);
    if (!node.isTextblock || label === null)
      return;
    decorations.push(Decoration.widget(pos + 1, (view) => {
      const element = view.dom.ownerDocument.createElement("span");
      element.setAttribute("data-wxe-paragraph-number-label", "");
      element.contentEditable = "false";
      element.style.cssText = paragraphNumberStyleText(paragraphNumberLabelStyle);
      const text = view.dom.ownerDocument.createElement("span");
      text.style.cssText = paragraphNumberStyleText(paragraphNumberTextStyle(node.attrs.paragraphNumberStyle));
      text.textContent = label;
      element.append(text);
      return element;
    }, {
      key: JSON.stringify([node.attrs._key || pos, label, normalizeParagraphNumberAppearance(node.attrs.paragraphNumberStyle)]),
      side: -1,
      ignoreSelection: true,
      stopEvent: () => true
    }));
  });
  return DecorationSet.create(doc, decorations);
}
const ParagraphNumber = Extension.create({
  name: "paragraphNumber",
  addGlobalAttributes() {
    return [{
      // 保留段落转标题后再转回正文时的编号；工具栏只对普通正文开放。
      types: ["paragraph", "heading", "blockquote"],
      attributes: {
        paragraphNumber: {
          default: null,
          keepOnSplit: false,
          parseHTML: (element) => normalizeParagraphNumber(element.getAttribute("data-paragraph-number")),
          renderHTML: (attributes) => {
            const label = normalizeParagraphNumber(attributes.paragraphNumber);
            return label === null ? {} : {
              "data-paragraph-number": label,
              class: "WXE-numbered-paragraph",
              style: paragraphNumberStyleText(paragraphNumberStyle(label, attributes.paragraphNumberStyle))
            };
          }
        },
        paragraphNumberStyle: {
          default: null,
          keepOnSplit: false,
          parseHTML: (element) => {
            try {
              return normalizeParagraphNumberAppearance(JSON.parse(element.getAttribute("data-paragraph-number-style") || "null"));
            } catch {
              return null;
            }
          },
          renderHTML: (attributes) => {
            const appearance = normalizeParagraphNumberAppearance(attributes.paragraphNumberStyle);
            return normalizeParagraphNumber(attributes.paragraphNumber) !== null && appearance ? { "data-paragraph-number-style": JSON.stringify(appearance) } : {};
          }
        }
      }
    }];
  },
  addCommands() {
    return {
      setParagraphNumber: (value, appearance) => ({ state, tr, dispatch, editor }) => {
        const label = normalizeParagraphNumber(value);
        const target = getParagraphNumberTarget(state);
        if (!editor.isEditable || !target || label === null)
          return false;
        const style = normalizeParagraphNumberAppearance(appearance === void 0 ? target.node.attrs.paragraphNumberStyle : appearance);
        if (dispatch && (target.node.attrs.paragraphNumber !== label || JSON.stringify(target.node.attrs.paragraphNumberStyle) !== JSON.stringify(style))) {
          closeHistory(tr).setNodeMarkup(target.pos, void 0, { ...target.node.attrs, paragraphNumber: label, paragraphNumberStyle: style });
        }
        return true;
      },
      unsetParagraphNumber: () => ({ state, tr, dispatch, editor }) => {
        const target = getParagraphNumberTarget(state);
        if (!editor.isEditable || !target)
          return false;
        if (dispatch && target.node.attrs.paragraphNumber !== null) {
          closeHistory(tr).setNodeMarkup(target.pos, void 0, { ...target.node.attrs, paragraphNumber: null, paragraphNumberStyle: null });
        }
        return true;
      }
    };
  },
  addProseMirrorPlugins() {
    const key = new PluginKey("paragraphNumberSplit");
    return [new Plugin({
      key,
      state: {
        init: (_config, state) => ({ width: getGutterWidth(state.doc), decorations: numberDecorations(state.doc) }),
        apply: (tr, previous) => tr.docChanged ? { width: getGutterWidth(tr.doc), decorations: numberDecorations(tr.doc) } : previous
      },
      props: {
        attributes: (state) => {
          var _a;
          return { style: paragraphNumberStyleText(paragraphNumberGutterStyle(((_a = key.getState(state)) == null ? void 0 : _a.width) || "0em")) };
        },
        decorations: (state) => {
          var _a;
          return ((_a = key.getState(state)) == null ? void 0 : _a.decorations) || null;
        },
        transformPasted(slice2) {
          if (slice2.openStart > 1 || slice2.openEnd > 1)
            return slice2;
          let numbered = false;
          slice2.content.forEach((node) => {
            if (node.isTextblock && normalizeParagraphNumber(node.attrs.paragraphNumber) !== null)
              numbered = true;
          });
          return numbered ? new Slice(slice2.content, 0, 0) : slice2;
        },
        transformPastedHTML(html) {
          if (!html.includes("data-paragraph-number"))
            return html;
          const template2 = document.createElement("template");
          template2.innerHTML = html;
          template2.content.querySelectorAll("[data-wxe-paragraph-number-label]").forEach((label) => label.remove());
          template2.content.querySelectorAll("div[data-paragraph-number]").forEach((block) => {
            const heading = Array.from(block.classList).find((name) => /^WXE-block-h[1-6]$/.test(name));
            const paragraph = document.createElement(heading ? heading.slice("WXE-block-".length) : "p");
            Array.from(block.attributes).forEach((attribute) => paragraph.setAttribute(attribute.name, attribute.value));
            paragraph.append(...Array.from(block.childNodes));
            block.replaceWith(paragraph);
          });
          return template2.innerHTML;
        }
      },
      appendTransaction(transactions, _oldState, newState) {
        const tr = newState.tr;
        transactions.forEach((transaction, transactionIndex) => {
          if (isHistoryTransaction(transaction))
            return;
          transaction.steps.forEach((step, stepIndex) => {
            if (!(step instanceof ReplaceStep) || !step.structure || step.from !== step.to || step.slice.openStart !== 1 || step.slice.openEnd !== 1 || step.slice.content.childCount !== 2)
              return;
            const right = step.slice.content.lastChild;
            if ((right == null ? void 0 : right.type.name) !== "paragraph" || normalizeParagraphNumber(right.attrs.paragraphNumber) === null)
              return;
            const mapping = new Mapping(transaction.mapping.maps.slice(stepIndex + 1));
            transactions.slice(transactionIndex + 1).forEach((later) => mapping.appendMapping(later.mapping));
            const mapped = mapping.mapResult(step.from + 2, 1);
            if (mapped.deleted)
              return;
            const $pos = tr.doc.resolve(mapped.pos);
            const node = $pos.parent;
            if (node.type.name === "paragraph" && node.attrs.paragraphNumber === right.attrs.paragraphNumber) {
              tr.setNodeMarkup($pos.before(), void 0, { ...node.attrs, paragraphNumber: null, paragraphNumberStyle: null });
            }
          });
        });
        return tr.docChanged ? tr : null;
      }
    })];
  }
});
/*!
 * Cropper.js v1.7.0
 * https://fengyuanchen.github.io/cropperjs
 *
 * Copyright 2015-present Chen Fengyuan
 * Released under the MIT license
 *
 * Date: 2026-10-07T07:21:57.525Z
 */
function _arrayLikeToArray(r2, a) {
  (null == a || a > r2.length) && (a = r2.length);
  for (var e2 = 0, n2 = Array(a); e2 < a; e2++)
    n2[e2] = r2[e2];
  return n2;
}
function _arrayWithHoles(r2) {
  if (Array.isArray(r2))
    return r2;
}
function _arrayWithoutHoles(r2) {
  if (Array.isArray(r2))
    return _arrayLikeToArray(r2);
}
function _classCallCheck(a, n2) {
  if (!(a instanceof n2))
    throw new TypeError("Cannot call a class as a function");
}
function _defineProperties(e2, r2) {
  for (var t2 = 0; t2 < r2.length; t2++) {
    var o = r2[t2];
    o.enumerable = o.enumerable || false, o.configurable = true, "value" in o && (o.writable = true), Object.defineProperty(e2, _toPropertyKey(o.key), o);
  }
}
function _createClass(e2, r2, t2) {
  return r2 && _defineProperties(e2.prototype, r2), t2 && _defineProperties(e2, t2), Object.defineProperty(e2, "prototype", {
    writable: false
  }), e2;
}
function _defineProperty(e2, r2, t2) {
  return (r2 = _toPropertyKey(r2)) in e2 ? Object.defineProperty(e2, r2, {
    value: t2,
    enumerable: true,
    configurable: true,
    writable: true
  }) : e2[r2] = t2, e2;
}
function _iterableToArray(r2) {
  if ("undefined" != typeof Symbol && null != r2[Symbol.iterator] || null != r2["@@iterator"])
    return Array.from(r2);
}
function _iterableToArrayLimit(r2, l2) {
  var t2 = null == r2 ? null : "undefined" != typeof Symbol && r2[Symbol.iterator] || r2["@@iterator"];
  if (null != t2) {
    var e2, n2, i2, u, a = [], f = true, o = false;
    try {
      if (i2 = (t2 = t2.call(r2)).next, 0 === l2) {
        if (Object(t2) !== t2)
          return;
        f = false;
      } else
        for (; !(f = (e2 = i2.call(t2)).done) && (a.push(e2.value), a.length !== l2); f = true)
          ;
    } catch (r3) {
      o = true, n2 = r3;
    } finally {
      try {
        if (!f && null != t2.return && (u = t2.return(), Object(u) !== u))
          return;
      } finally {
        if (o)
          throw n2;
      }
    }
    return a;
  }
}
function _nonIterableRest() {
  throw new TypeError("Invalid attempt to destructure non-iterable instance.\nIn order to be iterable, non-array objects must have a [Symbol.iterator]() method.");
}
function _nonIterableSpread() {
  throw new TypeError("Invalid attempt to spread non-iterable instance.\nIn order to be iterable, non-array objects must have a [Symbol.iterator]() method.");
}
function ownKeys(e2, r2) {
  var t2 = Object.keys(e2);
  if (Object.getOwnPropertySymbols) {
    var o = Object.getOwnPropertySymbols(e2);
    r2 && (o = o.filter(function(r3) {
      return Object.getOwnPropertyDescriptor(e2, r3).enumerable;
    })), t2.push.apply(t2, o);
  }
  return t2;
}
function _objectSpread2(e2) {
  for (var r2 = 1; r2 < arguments.length; r2++) {
    var t2 = null != arguments[r2] ? arguments[r2] : {};
    r2 % 2 ? ownKeys(Object(t2), true).forEach(function(r3) {
      _defineProperty(e2, r3, t2[r3]);
    }) : Object.getOwnPropertyDescriptors ? Object.defineProperties(e2, Object.getOwnPropertyDescriptors(t2)) : ownKeys(Object(t2)).forEach(function(r3) {
      Object.defineProperty(e2, r3, Object.getOwnPropertyDescriptor(t2, r3));
    });
  }
  return e2;
}
function _slicedToArray(r2, e2) {
  return _arrayWithHoles(r2) || _iterableToArrayLimit(r2, e2) || _unsupportedIterableToArray(r2, e2) || _nonIterableRest();
}
function _toConsumableArray(r2) {
  return _arrayWithoutHoles(r2) || _iterableToArray(r2) || _unsupportedIterableToArray(r2) || _nonIterableSpread();
}
function _toPrimitive(t2, r2) {
  if ("object" != typeof t2 || !t2)
    return t2;
  var e2 = t2[Symbol.toPrimitive];
  if (void 0 !== e2) {
    var i2 = e2.call(t2, r2 || "default");
    if ("object" != typeof i2)
      return i2;
    throw new TypeError("@@toPrimitive must return a primitive value.");
  }
  return ("string" === r2 ? String : Number)(t2);
}
function _toPropertyKey(t2) {
  var i2 = _toPrimitive(t2, "string");
  return "symbol" == typeof i2 ? i2 : i2 + "";
}
function _typeof(o) {
  "@babel/helpers - typeof";
  return _typeof = "function" == typeof Symbol && "symbol" == typeof Symbol.iterator ? function(o2) {
    return typeof o2;
  } : function(o2) {
    return o2 && "function" == typeof Symbol && o2.constructor === Symbol && o2 !== Symbol.prototype ? "symbol" : typeof o2;
  }, _typeof(o);
}
function _unsupportedIterableToArray(r2, a) {
  if (r2) {
    if ("string" == typeof r2)
      return _arrayLikeToArray(r2, a);
    var t2 = {}.toString.call(r2).slice(8, -1);
    return "Object" === t2 && r2.constructor && (t2 = r2.constructor.name), "Map" === t2 || "Set" === t2 ? Array.from(r2) : "Arguments" === t2 || /^(?:Ui|I)nt(?:8|16|32)(?:Clamped)?Array$/.test(t2) ? _arrayLikeToArray(r2, a) : void 0;
  }
}
var IS_BROWSER = typeof window !== "undefined" && typeof window.document !== "undefined";
var WINDOW = IS_BROWSER ? window : {};
var IS_TOUCH_DEVICE = IS_BROWSER && WINDOW.document.documentElement ? "ontouchstart" in WINDOW.document.documentElement : false;
var HAS_POINTER_EVENT = IS_BROWSER ? "PointerEvent" in WINDOW : false;
var NAMESPACE = "cropper";
var ACTION_ALL = "all";
var ACTION_CROP = "crop";
var ACTION_MOVE = "move";
var ACTION_ZOOM = "zoom";
var ACTION_EAST = "e";
var ACTION_WEST = "w";
var ACTION_SOUTH = "s";
var ACTION_NORTH = "n";
var ACTION_NORTH_EAST = "ne";
var ACTION_NORTH_WEST = "nw";
var ACTION_SOUTH_EAST = "se";
var ACTION_SOUTH_WEST = "sw";
var CLASS_CROP = "".concat(NAMESPACE, "-crop");
var CLASS_DISABLED = "".concat(NAMESPACE, "-disabled");
var CLASS_HIDDEN = "".concat(NAMESPACE, "-hidden");
var CLASS_HIDE = "".concat(NAMESPACE, "-hide");
var CLASS_INVISIBLE = "".concat(NAMESPACE, "-invisible");
var CLASS_MODAL = "".concat(NAMESPACE, "-modal");
var CLASS_MOVE = "".concat(NAMESPACE, "-move");
var DATA_ACTION = "".concat(NAMESPACE, "Action");
var DATA_PREVIEW = "".concat(NAMESPACE, "Preview");
var DRAG_MODE_CROP = "crop";
var DRAG_MODE_MOVE = "move";
var DRAG_MODE_NONE = "none";
var EVENT_BLUR = "blur";
var EVENT_CROP = "crop";
var EVENT_CROP_END = "cropend";
var EVENT_CROP_MOVE = "cropmove";
var EVENT_CROP_START = "cropstart";
var EVENT_DBLCLICK = "dblclick";
var EVENT_ERROR = "error";
var EVENT_TOUCH_START = IS_TOUCH_DEVICE ? "touchstart" : "mousedown";
var EVENT_TOUCH_MOVE = IS_TOUCH_DEVICE ? "touchmove" : "mousemove";
var EVENT_TOUCH_END = IS_TOUCH_DEVICE ? "touchend touchcancel" : "mouseup";
var EVENT_POINTER_DOWN = HAS_POINTER_EVENT ? "pointerdown" : EVENT_TOUCH_START;
var EVENT_POINTER_MOVE = HAS_POINTER_EVENT ? "pointermove" : EVENT_TOUCH_MOVE;
var EVENT_POINTER_UP = HAS_POINTER_EVENT ? "pointerup pointercancel" : EVENT_TOUCH_END;
var EVENT_READY = "ready";
var EVENT_RESIZE = "resize";
var EVENT_WHEEL = "wheel";
var EVENT_ZOOM = "zoom";
var MIME_TYPE_JPEG = "image/jpeg";
var REGEXP_ACTIONS = /^(e|w|s|n|se|sw|ne|nw|all|crop|move|zoom)$/;
var REGEXP_DATA_URL = /^data:/;
var REGEXP_DATA_URL_JPEG = /^data:image\/jpeg;base64,/;
var REGEXP_SPACES = /\s+/;
var REGEXP_TAG_NAME = /^(img|canvas)$/i;
var MIN_CONTAINER_WIDTH = 200;
var MIN_CONTAINER_HEIGHT = 100;
var DEFAULTS = {
  // Define the view mode of the cropper
  viewMode: 0,
  // 0, 1, 2, 3
  // Define the dragging mode of the cropper
  dragMode: DRAG_MODE_CROP,
  // 'crop', 'move' or 'none'
  // Define the initial aspect ratio of the crop box
  initialAspectRatio: NaN,
  // Define the aspect ratio of the crop box
  aspectRatio: NaN,
  // Define the border radius of the crop box
  borderRadius: 0,
  // An object with the previous cropping result data
  data: null,
  // A selector for adding extra containers to preview
  preview: "",
  // Re-render the cropper when resize the window
  responsive: true,
  // Restore the cropped area after resize the window
  restore: true,
  // Check if the current image is a cross-origin image
  checkCrossOrigin: true,
  // Check the current image's Exif Orientation information
  checkOrientation: true,
  // Show the black modal
  modal: true,
  // Show the dashed lines for guiding
  guides: true,
  // Show the center indicator for guiding
  center: true,
  // Show the white modal to highlight the crop box
  highlight: true,
  // Show the grid background
  background: true,
  // Enable to crop the image automatically when initialize
  autoCrop: true,
  // Define the percentage of automatic cropping area when initialized
  autoCropArea: 0.8,
  // Enable to move the image
  movable: true,
  // Enable to rotate the image
  rotatable: true,
  // Enable to scale the image
  scalable: true,
  // Enable to zoom the image
  zoomable: true,
  // Enable to zoom the image by dragging touch
  zoomOnTouch: true,
  // Enable to zoom the image by wheeling mouse
  zoomOnWheel: true,
  // Zoom the image around the center of the cropper
  zoomAroundCenter: false,
  // Define zoom ratio when zooming the image by mouse wheel
  wheelZoomRatio: 0.1,
  // Enable to move the crop box
  cropBoxMovable: true,
  // Define the crop box movement mode
  cropBoxMoveMode: "cursor",
  // Enable to resize the crop box
  cropBoxResizable: true,
  // Keep the center of the crop box fixed when resizing
  cropBoxResizeAroundCenter: false,
  // Toggle drag mode between "crop" and "move" when click twice on the cropper
  toggleDragModeOnDblclick: true,
  // Size limitation
  minCanvasWidth: 0,
  minCanvasHeight: 0,
  minCropBoxWidth: 0,
  minCropBoxHeight: 0,
  minContainerWidth: MIN_CONTAINER_WIDTH,
  minContainerHeight: MIN_CONTAINER_HEIGHT,
  // Shortcuts of events
  ready: null,
  error: null,
  cropstart: null,
  cropmove: null,
  cropend: null,
  crop: null,
  zoom: null
};
var TEMPLATE = '<div class="cropper-container" touch-action="none"><div class="cropper-wrap-box"><div class="cropper-canvas"></div></div><div class="cropper-drag-box"></div><div class="cropper-crop-box"><span class="cropper-view-box"></span><span class="cropper-dashed dashed-h"></span><span class="cropper-dashed dashed-v"></span><span class="cropper-center"></span><span class="cropper-face"></span><span class="cropper-line line-e" data-cropper-action="e"></span><span class="cropper-line line-n" data-cropper-action="n"></span><span class="cropper-line line-w" data-cropper-action="w"></span><span class="cropper-line line-s" data-cropper-action="s"></span><span class="cropper-point point-e" data-cropper-action="e"></span><span class="cropper-point point-n" data-cropper-action="n"></span><span class="cropper-point point-w" data-cropper-action="w"></span><span class="cropper-point point-s" data-cropper-action="s"></span><span class="cropper-point point-ne" data-cropper-action="ne"></span><span class="cropper-point point-nw" data-cropper-action="nw"></span><span class="cropper-point point-sw" data-cropper-action="sw"></span><span class="cropper-point point-se" data-cropper-action="se"></span></div></div>';
var isNaN$1 = Number.isNaN || WINDOW.isNaN;
var isFinite = Number.isFinite || WINDOW.isFinite;
function isNumber(value) {
  return typeof value === "number" && !isNaN$1(value);
}
var isPositiveNumber = function isPositiveNumber2(value) {
  return value > 0 && value < Infinity;
};
function isUndefined(value) {
  return typeof value === "undefined";
}
function isObject(value) {
  return _typeof(value) === "object" && value !== null;
}
var hasOwnProperty = Object.prototype.hasOwnProperty;
function isPlainObject(value) {
  if (!isObject(value)) {
    return false;
  }
  try {
    var constructor = value.constructor;
    var prototype = constructor.prototype;
    return constructor && prototype && hasOwnProperty.call(prototype, "isPrototypeOf");
  } catch (error) {
    return false;
  }
}
function isFunction(value) {
  return typeof value === "function";
}
var slice = Array.prototype.slice;
function toArray(value) {
  return Array.from ? Array.from(value) : slice.call(value);
}
function forEach(data, callback) {
  if (data && isFunction(callback)) {
    if (Array.isArray(data) || isNumber(data.length)) {
      toArray(data).forEach(function(value, key) {
        callback.call(data, value, key, data);
      });
    } else if (isObject(data)) {
      Object.keys(data).forEach(function(key) {
        callback.call(data, data[key], key, data);
      });
    }
  }
  return data;
}
var assign = Object.assign || function assign2(target) {
  for (var _len = arguments.length, args = new Array(_len > 1 ? _len - 1 : 0), _key = 1; _key < _len; _key++) {
    args[_key - 1] = arguments[_key];
  }
  if (isObject(target) && args.length > 0) {
    args.forEach(function(arg) {
      if (isObject(arg)) {
        Object.keys(arg).forEach(function(key) {
          target[key] = arg[key];
        });
      }
    });
  }
  return target;
};
var REGEXP_DECIMALS = /\.\d*(?:0|9){12}\d*$/;
function normalizeDecimalNumber(value) {
  var times = arguments.length > 1 && arguments[1] !== void 0 ? arguments[1] : 1e11;
  return Math.abs(value) < 1 / times || REGEXP_DECIMALS.test(value) ? Math.round(value * times) / times : value;
}
var REGEXP_SUFFIX = /^width|height|left|top|marginLeft|marginTop$/;
function setStyle(element, styles) {
  var style = element.style;
  forEach(styles, function(value, property) {
    if (REGEXP_SUFFIX.test(property) && isNumber(value)) {
      value = "".concat(value, "px");
    }
    style[property] = value;
  });
}
function hasClass(element, value) {
  return element.classList ? element.classList.contains(value) : element.className.split(REGEXP_SPACES).indexOf(value) > -1;
}
function addClass(element, value) {
  if (!value) {
    return;
  }
  if (isNumber(element.length)) {
    forEach(element, function(elem) {
      addClass(elem, value);
    });
    return;
  }
  if (element.classList) {
    element.classList.add(value);
    return;
  }
  var className = element.className.trim();
  if (!className) {
    element.className = value;
  } else if (className.indexOf(value) < 0) {
    element.className = "".concat(className, " ").concat(value);
  }
}
function removeClass(element, value) {
  if (!value) {
    return;
  }
  if (isNumber(element.length)) {
    forEach(element, function(elem) {
      removeClass(elem, value);
    });
    return;
  }
  if (element.classList) {
    element.classList.remove(value);
    return;
  }
  if (element.className.indexOf(value) >= 0) {
    element.className = element.className.split(REGEXP_SPACES).filter(function(item) {
      return item && item !== value;
    }).join(" ");
  }
}
function toggleClass(element, value, added) {
  if (!value) {
    return;
  }
  if (isNumber(element.length)) {
    forEach(element, function(elem) {
      toggleClass(elem, value, added);
    });
    return;
  }
  if (added) {
    addClass(element, value);
  } else {
    removeClass(element, value);
  }
}
var REGEXP_CAMEL_CASE = /([a-z\d])([A-Z])/g;
function toParamCase(value) {
  return typeof value === "string" ? value.replace(REGEXP_CAMEL_CASE, "$1-$2").toLowerCase() : "";
}
function getData(element, name) {
  if (isObject(element[name])) {
    return element[name];
  }
  if (element.dataset) {
    return element.dataset[name];
  }
  return element.getAttribute("data-".concat(toParamCase(name)));
}
function setData(element, name, data) {
  if (isObject(data)) {
    element[name] = data;
  } else if (element.dataset) {
    element.dataset[name] = data;
  } else {
    element.setAttribute("data-".concat(toParamCase(name)), data);
  }
}
function removeData(element, name) {
  if (isObject(element[name])) {
    try {
      delete element[name];
    } catch (error) {
      element[name] = void 0;
    }
  } else if (element.dataset) {
    try {
      delete element.dataset[name];
    } catch (error) {
      element.dataset[name] = void 0;
    }
  } else {
    element.removeAttribute("data-".concat(toParamCase(name)));
  }
}
var onceSupported = function() {
  var supported = false;
  if (IS_BROWSER) {
    var once = false;
    var listener = function listener2() {
    };
    var options = Object.defineProperty({}, "once", {
      get: function get() {
        supported = true;
        return once;
      },
      /**
       * This setter can fix a `TypeError` in strict mode
       * {@link https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Errors/Getter_only}
       * @param {boolean} value - The value to set
       */
      set: function set(value) {
        once = value;
      }
    });
    WINDOW.addEventListener("test", listener, options);
    WINDOW.removeEventListener("test", listener, options);
  }
  return supported;
}();
function removeListener(element, type, listener) {
  var options = arguments.length > 3 && arguments[3] !== void 0 ? arguments[3] : {};
  if (!element || !type || !isFunction(element.removeEventListener)) {
    return;
  }
  var handler = listener;
  type.trim().split(REGEXP_SPACES).forEach(function(event) {
    if (!onceSupported) {
      var listeners = element.__cropperListeners__ || {};
      if (listeners[event] && listeners[event][listener]) {
        handler = listeners[event][listener];
        delete listeners[event][listener];
        if (Object.keys(listeners[event]).length === 0) {
          delete listeners[event];
        }
        if (Object.keys(listeners).length === 0) {
          delete element.__cropperListeners__;
        }
      }
    }
    element.removeEventListener(event, handler, options);
  });
}
function addListener(element, type, listener) {
  var options = arguments.length > 3 && arguments[3] !== void 0 ? arguments[3] : {};
  if (!element || !type || !isFunction(element.addEventListener) || !isFunction(listener)) {
    return;
  }
  var _handler = listener;
  type.trim().split(REGEXP_SPACES).forEach(function(event) {
    if (options.once && !onceSupported) {
      var listeners = element.__cropperListeners__ || {};
      _handler = function handler() {
        if (listeners[event] && listeners[event][listener]) {
          delete listeners[event][listener];
        }
        element.removeEventListener(event, _handler, options);
        for (var _len2 = arguments.length, args = new Array(_len2), _key2 = 0; _key2 < _len2; _key2++) {
          args[_key2] = arguments[_key2];
        }
        listener.apply(element, args);
      };
      if (!listeners[event]) {
        listeners[event] = {};
      }
      if (listeners[event][listener]) {
        element.removeEventListener(event, listeners[event][listener], options);
      }
      listeners[event][listener] = _handler;
      element.__cropperListeners__ = listeners;
    }
    element.addEventListener(event, _handler, options);
  });
}
function dispatchEvent(element, type, data) {
  if (!element || !type || !isFunction(element.dispatchEvent)) {
    return false;
  }
  var event;
  if (isFunction(Event) && isFunction(CustomEvent)) {
    event = new CustomEvent(type, {
      detail: data,
      bubbles: true,
      cancelable: true
    });
  } else if (isObject(document) && isFunction(document.createEvent)) {
    event = document.createEvent("CustomEvent");
    event.initCustomEvent(type, true, true, data);
  } else {
    return false;
  }
  return element.dispatchEvent(event);
}
function getOffset(element) {
  if (!element || !isFunction(element.getBoundingClientRect)) {
    return {
      left: 0,
      top: 0
    };
  }
  var box = element.getBoundingClientRect();
  var _ref = document || {}, _ref$documentElement = _ref.documentElement, documentElement = _ref$documentElement === void 0 ? {} : _ref$documentElement;
  var pageXOffset = WINDOW.pageXOffset || 0;
  var pageYOffset = WINDOW.pageYOffset || 0;
  return {
    left: box.left + (pageXOffset - (documentElement.clientLeft || 0)),
    top: box.top + (pageYOffset - (documentElement.clientTop || 0))
  };
}
var location = WINDOW.location;
var REGEXP_ORIGINS = /^(\w+:)\/\/([^:/?#]*):?(\d*)/i;
function isCrossOriginURL(url) {
  var parts = url.match(REGEXP_ORIGINS);
  return parts !== null && (parts[1] !== location.protocol || parts[2] !== location.hostname || parts[3] !== location.port);
}
function addTimestamp(url) {
  var hashIndex = url.indexOf("#");
  var hash = hashIndex >= 0 ? url.slice(hashIndex) : "";
  var baseUrl = hashIndex >= 0 ? url.slice(0, hashIndex) : url;
  var timestamp = "timestamp=".concat((/* @__PURE__ */ new Date()).getTime());
  return "".concat(baseUrl).concat(baseUrl.indexOf("?") === -1 ? "?" : "&").concat(timestamp).concat(hash);
}
function getTransforms(_ref2) {
  var rotate2 = _ref2.rotate, scaleX2 = _ref2.scaleX, scaleY2 = _ref2.scaleY, translateX = _ref2.translateX, translateY = _ref2.translateY;
  var values = [];
  if (isNumber(translateX) && translateX !== 0) {
    values.push("translateX(".concat(translateX, "px)"));
  }
  if (isNumber(translateY) && translateY !== 0) {
    values.push("translateY(".concat(translateY, "px)"));
  }
  if (isNumber(rotate2) && rotate2 !== 0) {
    values.push("rotate(".concat(rotate2, "deg)"));
  }
  if (isNumber(scaleX2) && scaleX2 !== 1) {
    values.push("scaleX(".concat(scaleX2, ")"));
  }
  if (isNumber(scaleY2) && scaleY2 !== 1) {
    values.push("scaleY(".concat(scaleY2, ")"));
  }
  var transform = values.length ? values.join(" ") : "none";
  return {
    WebkitTransform: transform,
    msTransform: transform,
    transform
  };
}
function getMaxZoomRatio(pointers) {
  var pointers2 = _objectSpread2({}, pointers);
  var maxRatio = 0;
  forEach(pointers, function(pointer, pointerId) {
    delete pointers2[pointerId];
    forEach(pointers2, function(pointer2) {
      var x1 = Math.abs(pointer.startX - pointer2.startX);
      var y1 = Math.abs(pointer.startY - pointer2.startY);
      var x2 = Math.abs(pointer.endX - pointer2.endX);
      var y2 = Math.abs(pointer.endY - pointer2.endY);
      var z1 = Math.sqrt(x1 * x1 + y1 * y1);
      var z2 = Math.sqrt(x2 * x2 + y2 * y2);
      if (!isFinite(z1) || !isFinite(z2) || z1 === 0 || z2 === z1) {
        return;
      }
      var ratio = (z2 - z1) / z1;
      if (isFinite(ratio) && Math.abs(ratio) > Math.abs(maxRatio)) {
        maxRatio = ratio;
      }
    });
  });
  return maxRatio;
}
function getPointer(_ref3, endOnly) {
  var pageX = _ref3.pageX, pageY = _ref3.pageY;
  var end = {
    endX: pageX,
    endY: pageY
  };
  return endOnly ? end : _objectSpread2({
    startX: pageX,
    startY: pageY
  }, end);
}
function getPointersCenter(pointers) {
  var pageX = 0;
  var pageY = 0;
  var count = 0;
  forEach(pointers, function(_ref4) {
    var startX = _ref4.startX, startY = _ref4.startY;
    pageX += startX;
    pageY += startY;
    count += 1;
  });
  pageX /= count;
  pageY /= count;
  return {
    pageX,
    pageY
  };
}
function getAdjustedSizes(_ref5) {
  var aspectRatio = _ref5.aspectRatio, height = _ref5.height, width = _ref5.width;
  var type = arguments.length > 1 && arguments[1] !== void 0 ? arguments[1] : "contain";
  var isValidWidth = isPositiveNumber(width);
  var isValidHeight = isPositiveNumber(height);
  if (isValidWidth && isValidHeight) {
    var adjustedWidth = height * aspectRatio;
    if (type === "contain" && adjustedWidth > width || type === "cover" && adjustedWidth < width) {
      height = width / aspectRatio;
    } else {
      width = height * aspectRatio;
    }
  } else if (isValidWidth) {
    height = width / aspectRatio;
  } else if (isValidHeight) {
    width = height * aspectRatio;
  }
  return {
    width,
    height
  };
}
function getRotatedSizes(_ref6) {
  var width = _ref6.width, height = _ref6.height, degree = _ref6.degree;
  degree = Math.abs(degree) % 180;
  if (degree === 90) {
    return {
      width: height,
      height: width
    };
  }
  var arc = degree % 90 * Math.PI / 180;
  var sinArc = Math.sin(arc);
  var cosArc = Math.cos(arc);
  var newWidth = width * cosArc + height * sinArc;
  var newHeight = width * sinArc + height * cosArc;
  return degree > 90 ? {
    width: newHeight,
    height: newWidth
  } : {
    width: newWidth,
    height: newHeight
  };
}
function getSourceCanvas(image, _ref7, _ref8, _ref9) {
  var imageAspectRatio = _ref7.aspectRatio, imageNaturalWidth = _ref7.naturalWidth, imageNaturalHeight = _ref7.naturalHeight, _ref7$rotate = _ref7.rotate, rotate2 = _ref7$rotate === void 0 ? 0 : _ref7$rotate, _ref7$scaleX = _ref7.scaleX, scaleX2 = _ref7$scaleX === void 0 ? 1 : _ref7$scaleX, _ref7$scaleY = _ref7.scaleY, scaleY2 = _ref7$scaleY === void 0 ? 1 : _ref7$scaleY;
  var aspectRatio = _ref8.aspectRatio, naturalWidth = _ref8.naturalWidth, naturalHeight = _ref8.naturalHeight;
  var _ref9$fillColor = _ref9.fillColor, fillColor = _ref9$fillColor === void 0 ? "transparent" : _ref9$fillColor, _ref9$imageSmoothingE = _ref9.imageSmoothingEnabled, imageSmoothingEnabled = _ref9$imageSmoothingE === void 0 ? true : _ref9$imageSmoothingE, _ref9$imageSmoothingQ = _ref9.imageSmoothingQuality, imageSmoothingQuality = _ref9$imageSmoothingQ === void 0 ? "low" : _ref9$imageSmoothingQ, _ref9$maxWidth = _ref9.maxWidth, maxWidth = _ref9$maxWidth === void 0 ? Infinity : _ref9$maxWidth, _ref9$maxHeight = _ref9.maxHeight, maxHeight = _ref9$maxHeight === void 0 ? Infinity : _ref9$maxHeight, _ref9$minWidth = _ref9.minWidth, minWidth = _ref9$minWidth === void 0 ? 0 : _ref9$minWidth, _ref9$minHeight = _ref9.minHeight, minHeight = _ref9$minHeight === void 0 ? 0 : _ref9$minHeight;
  var canvas = document.createElement("canvas");
  var context = canvas.getContext("2d");
  var maxSizes = getAdjustedSizes({
    aspectRatio,
    width: maxWidth,
    height: maxHeight
  });
  var minSizes = getAdjustedSizes({
    aspectRatio,
    width: minWidth,
    height: minHeight
  }, "cover");
  var width = Math.min(maxSizes.width, Math.max(minSizes.width, naturalWidth));
  var height = Math.min(maxSizes.height, Math.max(minSizes.height, naturalHeight));
  var destMaxSizes = getAdjustedSizes({
    aspectRatio: imageAspectRatio,
    width: maxWidth,
    height: maxHeight
  });
  var destMinSizes = getAdjustedSizes({
    aspectRatio: imageAspectRatio,
    width: minWidth,
    height: minHeight
  }, "cover");
  var destWidth = Math.min(destMaxSizes.width, Math.max(destMinSizes.width, imageNaturalWidth));
  var destHeight = Math.min(destMaxSizes.height, Math.max(destMinSizes.height, imageNaturalHeight));
  var params = [-destWidth / 2, -destHeight / 2, destWidth, destHeight];
  canvas.width = normalizeDecimalNumber(width);
  canvas.height = normalizeDecimalNumber(height);
  context.fillStyle = fillColor;
  context.fillRect(0, 0, width, height);
  context.save();
  context.translate(width / 2, height / 2);
  context.rotate(rotate2 * Math.PI / 180);
  context.scale(scaleX2, scaleY2);
  context.imageSmoothingEnabled = imageSmoothingEnabled;
  context.imageSmoothingQuality = imageSmoothingQuality;
  context.drawImage.apply(context, [image].concat(_toConsumableArray(params.map(function(param) {
    return Math.floor(normalizeDecimalNumber(param));
  }))));
  context.restore();
  return canvas;
}
var fromCharCode = String.fromCharCode;
function getStringFromCharCode(dataView, start, length) {
  var str = "";
  length += start;
  for (var i2 = start; i2 < length; i2 += 1) {
    str += fromCharCode(dataView.getUint8(i2));
  }
  return str;
}
var REGEXP_DATA_URL_HEAD = /^data:.*,/;
function dataURLToArrayBuffer(dataURL) {
  var base64 = dataURL.replace(REGEXP_DATA_URL_HEAD, "");
  var binary = atob(base64);
  var arrayBuffer = new ArrayBuffer(binary.length);
  var uint8 = new Uint8Array(arrayBuffer);
  forEach(uint8, function(value, i2) {
    uint8[i2] = binary.charCodeAt(i2);
  });
  return arrayBuffer;
}
function arrayBufferToDataURL(arrayBuffer, mimeType) {
  var chunks = [];
  var chunkSize = 8192;
  var uint8 = new Uint8Array(arrayBuffer);
  while (uint8.length > 0) {
    chunks.push(fromCharCode.apply(null, toArray(uint8.subarray(0, chunkSize))));
    uint8 = uint8.subarray(chunkSize);
  }
  return "data:".concat(mimeType, ";base64,").concat(btoa(chunks.join("")));
}
function resetAndGetOrientation(arrayBuffer) {
  var dataView = new DataView(arrayBuffer);
  var orientation;
  try {
    var littleEndian;
    var app1Start;
    var ifdStart;
    if (dataView.getUint8(0) === 255 && dataView.getUint8(1) === 216) {
      var length = dataView.byteLength;
      var offset = 2;
      while (offset + 1 < length) {
        if (dataView.getUint8(offset) === 255 && dataView.getUint8(offset + 1) === 225) {
          app1Start = offset;
          break;
        }
        offset += 1;
      }
    }
    if (app1Start) {
      var exifIDCode = app1Start + 4;
      var tiffOffset = app1Start + 10;
      if (getStringFromCharCode(dataView, exifIDCode, 4) === "Exif") {
        var endianness = dataView.getUint16(tiffOffset);
        littleEndian = endianness === 18761;
        if (littleEndian || endianness === 19789) {
          if (dataView.getUint16(tiffOffset + 2, littleEndian) === 42) {
            var firstIFDOffset = dataView.getUint32(tiffOffset + 4, littleEndian);
            if (firstIFDOffset >= 8) {
              ifdStart = tiffOffset + firstIFDOffset;
            }
          }
        }
      }
    }
    if (ifdStart) {
      var _length = dataView.getUint16(ifdStart, littleEndian);
      var _offset;
      var i2;
      for (i2 = 0; i2 < _length; i2 += 1) {
        _offset = ifdStart + i2 * 12 + 2;
        if (dataView.getUint16(_offset, littleEndian) === 274) {
          _offset += 8;
          orientation = dataView.getUint16(_offset, littleEndian);
          dataView.setUint16(_offset, 1, littleEndian);
          break;
        }
      }
    }
  } catch (error) {
    orientation = 1;
  }
  return orientation;
}
function parseOrientation(orientation) {
  var rotate2 = 0;
  var scaleX2 = 1;
  var scaleY2 = 1;
  switch (orientation) {
    case 2:
      scaleX2 = -1;
      break;
    case 3:
      rotate2 = -180;
      break;
    case 4:
      scaleY2 = -1;
      break;
    case 5:
      rotate2 = 90;
      scaleY2 = -1;
      break;
    case 6:
      rotate2 = 90;
      break;
    case 7:
      rotate2 = 90;
      scaleX2 = -1;
      break;
    case 8:
      rotate2 = -90;
      break;
  }
  return {
    rotate: rotate2,
    scaleX: scaleX2,
    scaleY: scaleY2
  };
}
var render = {
  render: function render2() {
    this.initContainer();
    this.initCanvas();
    this.initCropBox();
    this.renderCanvas();
    if (this.cropped) {
      this.renderCropBox();
    }
  },
  initContainer: function initContainer() {
    var element = this.element, options = this.options, container = this.container, cropper2 = this.cropper;
    var minWidth = Number(options.minContainerWidth);
    var minHeight = Number(options.minContainerHeight);
    addClass(cropper2, CLASS_HIDDEN);
    removeClass(element, CLASS_HIDDEN);
    var containerData = {
      width: Math.max(container.offsetWidth, minWidth >= 0 ? minWidth : MIN_CONTAINER_WIDTH),
      height: Math.max(container.offsetHeight, minHeight >= 0 ? minHeight : MIN_CONTAINER_HEIGHT)
    };
    this.containerData = containerData;
    setStyle(cropper2, {
      width: containerData.width,
      height: containerData.height
    });
    addClass(element, CLASS_HIDDEN);
    removeClass(cropper2, CLASS_HIDDEN);
  },
  // Canvas (image wrapper)
  initCanvas: function initCanvas() {
    var containerData = this.containerData, imageData = this.imageData;
    var viewMode = this.options.viewMode;
    var rotated = Math.abs(imageData.rotate) % 180 === 90;
    var naturalWidth = rotated ? imageData.naturalHeight : imageData.naturalWidth;
    var naturalHeight = rotated ? imageData.naturalWidth : imageData.naturalHeight;
    var aspectRatio = naturalWidth / naturalHeight;
    var canvasWidth = containerData.width;
    var canvasHeight = containerData.height;
    if (containerData.height * aspectRatio > containerData.width) {
      if (viewMode === 3) {
        canvasWidth = containerData.height * aspectRatio;
      } else {
        canvasHeight = containerData.width / aspectRatio;
      }
    } else if (viewMode === 3) {
      canvasHeight = containerData.width / aspectRatio;
    } else {
      canvasWidth = containerData.height * aspectRatio;
    }
    var canvasData = {
      aspectRatio,
      naturalWidth,
      naturalHeight,
      width: canvasWidth,
      height: canvasHeight
    };
    this.canvasData = canvasData;
    this.limited = viewMode === 1 || viewMode === 2;
    this.limitCanvas(true, true);
    canvasData.width = Math.min(Math.max(canvasData.width, canvasData.minWidth), canvasData.maxWidth);
    canvasData.height = Math.min(Math.max(canvasData.height, canvasData.minHeight), canvasData.maxHeight);
    canvasData.left = (containerData.width - canvasData.width) / 2;
    canvasData.top = (containerData.height - canvasData.height) / 2;
    canvasData.oldLeft = canvasData.left;
    canvasData.oldTop = canvasData.top;
    this.initialCanvasData = assign({}, canvasData);
  },
  limitCanvas: function limitCanvas(sizeLimited, positionLimited) {
    var options = this.options, containerData = this.containerData, canvasData = this.canvasData, cropBoxData = this.cropBoxData;
    var viewMode = options.viewMode;
    var aspectRatio = canvasData.aspectRatio;
    var cropped = this.cropped && cropBoxData;
    if (sizeLimited) {
      var minCanvasWidth = Number(options.minCanvasWidth) || 0;
      var minCanvasHeight = Number(options.minCanvasHeight) || 0;
      if (viewMode > 1) {
        minCanvasWidth = Math.max(minCanvasWidth, containerData.width);
        minCanvasHeight = Math.max(minCanvasHeight, containerData.height);
        if (viewMode === 3) {
          if (minCanvasHeight * aspectRatio > minCanvasWidth) {
            minCanvasWidth = minCanvasHeight * aspectRatio;
          } else {
            minCanvasHeight = minCanvasWidth / aspectRatio;
          }
        }
      } else if (viewMode > 0) {
        if (minCanvasWidth) {
          minCanvasWidth = Math.max(minCanvasWidth, cropped ? cropBoxData.width : 0);
        } else if (minCanvasHeight) {
          minCanvasHeight = Math.max(minCanvasHeight, cropped ? cropBoxData.height : 0);
        } else if (cropped) {
          minCanvasWidth = cropBoxData.width;
          minCanvasHeight = cropBoxData.height;
          if (minCanvasHeight * aspectRatio > minCanvasWidth) {
            minCanvasWidth = minCanvasHeight * aspectRatio;
          } else {
            minCanvasHeight = minCanvasWidth / aspectRatio;
          }
        }
      }
      var _getAdjustedSizes = getAdjustedSizes({
        aspectRatio,
        width: minCanvasWidth,
        height: minCanvasHeight
      });
      minCanvasWidth = _getAdjustedSizes.width;
      minCanvasHeight = _getAdjustedSizes.height;
      canvasData.minWidth = minCanvasWidth;
      canvasData.minHeight = minCanvasHeight;
      canvasData.maxWidth = Infinity;
      canvasData.maxHeight = Infinity;
    }
    if (positionLimited) {
      if (viewMode > (cropped ? 0 : 1)) {
        var newCanvasLeft = containerData.width - canvasData.width;
        var newCanvasTop = containerData.height - canvasData.height;
        canvasData.minLeft = Math.min(0, newCanvasLeft);
        canvasData.minTop = Math.min(0, newCanvasTop);
        canvasData.maxLeft = Math.max(0, newCanvasLeft);
        canvasData.maxTop = Math.max(0, newCanvasTop);
        if (cropped && this.limited) {
          canvasData.minLeft = Math.min(cropBoxData.left, cropBoxData.left + (cropBoxData.width - canvasData.width));
          canvasData.minTop = Math.min(cropBoxData.top, cropBoxData.top + (cropBoxData.height - canvasData.height));
          canvasData.maxLeft = cropBoxData.left;
          canvasData.maxTop = cropBoxData.top;
          if (viewMode === 2) {
            if (canvasData.width >= containerData.width) {
              canvasData.minLeft = Math.min(0, newCanvasLeft);
              canvasData.maxLeft = Math.max(0, newCanvasLeft);
            }
            if (canvasData.height >= containerData.height) {
              canvasData.minTop = Math.min(0, newCanvasTop);
              canvasData.maxTop = Math.max(0, newCanvasTop);
            }
          }
        }
      } else {
        canvasData.minLeft = -canvasData.width;
        canvasData.minTop = -canvasData.height;
        canvasData.maxLeft = containerData.width;
        canvasData.maxTop = containerData.height;
      }
    }
  },
  renderCanvas: function renderCanvas(changed, transformed) {
    var canvasData = this.canvasData, imageData = this.imageData;
    if (transformed) {
      var _getRotatedSizes = getRotatedSizes({
        width: imageData.naturalWidth * Math.abs(imageData.scaleX || 1),
        height: imageData.naturalHeight * Math.abs(imageData.scaleY || 1),
        degree: imageData.rotate || 0
      }), naturalWidth = _getRotatedSizes.width, naturalHeight = _getRotatedSizes.height;
      var width = canvasData.width * (naturalWidth / canvasData.naturalWidth);
      var height = canvasData.height * (naturalHeight / canvasData.naturalHeight);
      canvasData.left -= (width - canvasData.width) / 2;
      canvasData.top -= (height - canvasData.height) / 2;
      canvasData.width = width;
      canvasData.height = height;
      canvasData.aspectRatio = naturalWidth / naturalHeight;
      canvasData.naturalWidth = naturalWidth;
      canvasData.naturalHeight = naturalHeight;
      this.limitCanvas(true, false);
    }
    if (canvasData.width > canvasData.maxWidth || canvasData.width < canvasData.minWidth) {
      canvasData.left = canvasData.oldLeft;
    }
    if (canvasData.height > canvasData.maxHeight || canvasData.height < canvasData.minHeight) {
      canvasData.top = canvasData.oldTop;
    }
    canvasData.width = Math.min(Math.max(canvasData.width, canvasData.minWidth), canvasData.maxWidth);
    canvasData.height = Math.min(Math.max(canvasData.height, canvasData.minHeight), canvasData.maxHeight);
    this.limitCanvas(false, true);
    canvasData.left = Math.min(Math.max(canvasData.left, canvasData.minLeft), canvasData.maxLeft);
    canvasData.top = Math.min(Math.max(canvasData.top, canvasData.minTop), canvasData.maxTop);
    canvasData.oldLeft = canvasData.left;
    canvasData.oldTop = canvasData.top;
    setStyle(this.canvas, assign({
      width: canvasData.width,
      height: canvasData.height
    }, getTransforms({
      translateX: canvasData.left,
      translateY: canvasData.top
    })));
    this.renderImage(changed);
    if (this.cropped && this.limited) {
      this.limitCropBox(true, true);
    }
  },
  renderImage: function renderImage(changed) {
    var canvasData = this.canvasData, imageData = this.imageData;
    var width = imageData.naturalWidth * (canvasData.width / canvasData.naturalWidth);
    var height = imageData.naturalHeight * (canvasData.height / canvasData.naturalHeight);
    assign(imageData, {
      width,
      height,
      left: (canvasData.width - width) / 2,
      top: (canvasData.height - height) / 2
    });
    setStyle(this.image, assign({
      width: imageData.width,
      height: imageData.height
    }, getTransforms(assign({
      translateX: imageData.left,
      translateY: imageData.top
    }, imageData))));
    if (changed) {
      this.output();
    }
  },
  initCropBox: function initCropBox() {
    var options = this.options, canvasData = this.canvasData;
    var aspectRatio = options.aspectRatio || options.initialAspectRatio;
    var autoCropArea = Number(options.autoCropArea) || 0.8;
    var cropBoxData = {
      width: canvasData.width,
      height: canvasData.height
    };
    if (aspectRatio) {
      if (canvasData.height * aspectRatio > canvasData.width) {
        cropBoxData.height = cropBoxData.width / aspectRatio;
      } else {
        cropBoxData.width = cropBoxData.height * aspectRatio;
      }
    }
    this.cropBoxData = cropBoxData;
    this.limitCropBox(true, true);
    cropBoxData.width = Math.min(Math.max(cropBoxData.width, cropBoxData.minWidth), cropBoxData.maxWidth);
    cropBoxData.height = Math.min(Math.max(cropBoxData.height, cropBoxData.minHeight), cropBoxData.maxHeight);
    cropBoxData.width = Math.max(cropBoxData.minWidth, cropBoxData.width * autoCropArea);
    cropBoxData.height = Math.max(cropBoxData.minHeight, cropBoxData.height * autoCropArea);
    cropBoxData.left = canvasData.left + (canvasData.width - cropBoxData.width) / 2;
    cropBoxData.top = canvasData.top + (canvasData.height - cropBoxData.height) / 2;
    cropBoxData.oldLeft = cropBoxData.left;
    cropBoxData.oldTop = cropBoxData.top;
    this.initialCropBoxData = assign({}, cropBoxData);
  },
  limitCropBox: function limitCropBox(sizeLimited, positionLimited) {
    var options = this.options, containerData = this.containerData, canvasData = this.canvasData, cropBoxData = this.cropBoxData, limited = this.limited;
    var aspectRatio = options.aspectRatio;
    if (sizeLimited) {
      var minCropBoxWidth = Number(options.minCropBoxWidth) || 0;
      var minCropBoxHeight = Number(options.minCropBoxHeight) || 0;
      var maxCropBoxWidth = limited ? Math.min(containerData.width, canvasData.width, canvasData.width + canvasData.left, containerData.width - canvasData.left) : containerData.width;
      var maxCropBoxHeight = limited ? Math.min(containerData.height, canvasData.height, canvasData.height + canvasData.top, containerData.height - canvasData.top) : containerData.height;
      minCropBoxWidth = Math.min(minCropBoxWidth, containerData.width);
      minCropBoxHeight = Math.min(minCropBoxHeight, containerData.height);
      if (aspectRatio) {
        if (minCropBoxWidth && minCropBoxHeight) {
          if (minCropBoxHeight * aspectRatio > minCropBoxWidth) {
            minCropBoxHeight = minCropBoxWidth / aspectRatio;
          } else {
            minCropBoxWidth = minCropBoxHeight * aspectRatio;
          }
        } else if (minCropBoxWidth) {
          minCropBoxHeight = minCropBoxWidth / aspectRatio;
        } else if (minCropBoxHeight) {
          minCropBoxWidth = minCropBoxHeight * aspectRatio;
        }
        if (maxCropBoxHeight * aspectRatio > maxCropBoxWidth) {
          maxCropBoxHeight = maxCropBoxWidth / aspectRatio;
        } else {
          maxCropBoxWidth = maxCropBoxHeight * aspectRatio;
        }
      }
      cropBoxData.minWidth = Math.min(minCropBoxWidth, maxCropBoxWidth);
      cropBoxData.minHeight = Math.min(minCropBoxHeight, maxCropBoxHeight);
      cropBoxData.maxWidth = maxCropBoxWidth;
      cropBoxData.maxHeight = maxCropBoxHeight;
    }
    if (positionLimited) {
      if (limited) {
        cropBoxData.minLeft = Math.max(0, canvasData.left);
        cropBoxData.minTop = Math.max(0, canvasData.top);
        cropBoxData.maxLeft = Math.min(containerData.width, canvasData.left + canvasData.width) - cropBoxData.width;
        cropBoxData.maxTop = Math.min(containerData.height, canvasData.top + canvasData.height) - cropBoxData.height;
      } else {
        cropBoxData.minLeft = 0;
        cropBoxData.minTop = 0;
        cropBoxData.maxLeft = containerData.width - cropBoxData.width;
        cropBoxData.maxTop = containerData.height - cropBoxData.height;
      }
    }
  },
  renderCropBox: function renderCropBox() {
    var options = this.options, containerData = this.containerData, cropBoxData = this.cropBoxData;
    if (cropBoxData.width > cropBoxData.maxWidth || cropBoxData.width < cropBoxData.minWidth) {
      cropBoxData.left = cropBoxData.oldLeft;
    }
    if (cropBoxData.height > cropBoxData.maxHeight || cropBoxData.height < cropBoxData.minHeight) {
      cropBoxData.top = cropBoxData.oldTop;
    }
    cropBoxData.width = Math.min(Math.max(cropBoxData.width, cropBoxData.minWidth), cropBoxData.maxWidth);
    cropBoxData.height = Math.min(Math.max(cropBoxData.height, cropBoxData.minHeight), cropBoxData.maxHeight);
    this.limitCropBox(false, true);
    cropBoxData.left = Math.min(Math.max(cropBoxData.left, cropBoxData.minLeft), cropBoxData.maxLeft);
    cropBoxData.top = Math.min(Math.max(cropBoxData.top, cropBoxData.minTop), cropBoxData.maxTop);
    cropBoxData.oldLeft = cropBoxData.left;
    cropBoxData.oldTop = cropBoxData.top;
    if (options.movable && options.cropBoxMovable) {
      setData(this.face, DATA_ACTION, cropBoxData.width >= containerData.width && cropBoxData.height >= containerData.height ? ACTION_MOVE : ACTION_ALL);
    }
    setStyle(this.cropBox, assign({
      width: cropBoxData.width,
      height: cropBoxData.height,
      borderRadius: options.borderRadius
    }, getTransforms({
      translateX: cropBoxData.left,
      translateY: cropBoxData.top
    })));
    if (this.cropped && this.limited) {
      this.limitCanvas(true, true);
    }
    if (!this.disabled) {
      this.output();
    }
  },
  output: function output() {
    this.preview();
    dispatchEvent(this.element, EVENT_CROP, this.getData());
  }
};
var preview = {
  initPreview: function initPreview() {
    var element = this.element, crossOrigin = this.crossOrigin;
    var preview3 = this.options.preview;
    var url = crossOrigin ? this.crossOriginUrl : this.url;
    var alt = element.alt || "The image to preview";
    var image = document.createElement("img");
    if (crossOrigin) {
      image.crossOrigin = crossOrigin;
    }
    image.src = url;
    image.alt = alt;
    this.viewBox.appendChild(image);
    this.viewBoxImage = image;
    if (!preview3) {
      return;
    }
    var previews = preview3;
    if (typeof preview3 === "string") {
      previews = element.ownerDocument.querySelectorAll(preview3);
    } else if (preview3.querySelector) {
      previews = [preview3];
    }
    this.previews = previews;
    forEach(previews, function(el) {
      var img = document.createElement("img");
      setData(el, DATA_PREVIEW, {
        width: el.offsetWidth,
        height: el.offsetHeight,
        html: el.innerHTML
      });
      if (crossOrigin) {
        img.crossOrigin = crossOrigin;
      }
      img.src = url;
      img.alt = alt;
      img.style.cssText = "display:block;width:100%;height:auto;min-width:0!important;min-height:0!important;max-width:none!important;max-height:none!important;image-orientation:0deg!important;";
      el.innerHTML = "";
      el.appendChild(img);
    });
  },
  resetPreview: function resetPreview() {
    forEach(this.previews, function(element) {
      var data = getData(element, DATA_PREVIEW);
      setStyle(element, {
        width: data.width,
        height: data.height
      });
      element.innerHTML = data.html;
      removeData(element, DATA_PREVIEW);
    });
  },
  preview: function preview2() {
    var imageData = this.imageData, canvasData = this.canvasData, cropBoxData = this.cropBoxData;
    var cropBoxWidth = cropBoxData.width, cropBoxHeight = cropBoxData.height;
    var width = imageData.width, height = imageData.height;
    var left = cropBoxData.left - canvasData.left - imageData.left;
    var top = cropBoxData.top - canvasData.top - imageData.top;
    if (!this.cropped || this.disabled) {
      return;
    }
    setStyle(this.viewBoxImage, assign({
      width,
      height
    }, getTransforms(assign({
      translateX: -left,
      translateY: -top
    }, imageData))));
    forEach(this.previews, function(element) {
      var data = getData(element, DATA_PREVIEW);
      var originalWidth = data.width;
      var originalHeight = data.height;
      var newWidth = originalWidth;
      var newHeight = originalHeight;
      var ratio = 1;
      if (cropBoxWidth) {
        ratio = originalWidth / cropBoxWidth;
        newHeight = cropBoxHeight * ratio;
      }
      if (cropBoxHeight && newHeight > originalHeight) {
        ratio = originalHeight / cropBoxHeight;
        newWidth = cropBoxWidth * ratio;
        newHeight = originalHeight;
      }
      setStyle(element, {
        width: newWidth,
        height: newHeight
      });
      setStyle(element.getElementsByTagName("img")[0], assign({
        width: width * ratio,
        height: height * ratio
      }, getTransforms(assign({
        translateX: -left * ratio,
        translateY: -top * ratio
      }, imageData))));
    });
  }
};
var events = {
  bind: function bind() {
    var element = this.element, options = this.options, cropper2 = this.cropper;
    if (isFunction(options.cropstart)) {
      addListener(element, EVENT_CROP_START, options.cropstart);
    }
    if (isFunction(options.cropmove)) {
      addListener(element, EVENT_CROP_MOVE, options.cropmove);
    }
    if (isFunction(options.cropend)) {
      addListener(element, EVENT_CROP_END, options.cropend);
    }
    if (isFunction(options.crop)) {
      addListener(element, EVENT_CROP, options.crop);
    }
    if (isFunction(options.zoom)) {
      addListener(element, EVENT_ZOOM, options.zoom);
    }
    addListener(cropper2, EVENT_POINTER_DOWN, this.onCropStart = this.cropStart.bind(this));
    if (options.zoomable && options.zoomOnWheel) {
      addListener(cropper2, EVENT_WHEEL, this.onWheel = this.wheel.bind(this), {
        passive: false,
        capture: true
      });
    }
    if (options.toggleDragModeOnDblclick) {
      addListener(cropper2, EVENT_DBLCLICK, this.onDblclick = this.dblclick.bind(this));
    }
    addListener(element.ownerDocument, EVENT_POINTER_MOVE, this.onCropMove = this.cropMove.bind(this));
    addListener(element.ownerDocument, EVENT_POINTER_UP, this.onCropEnd = this.cropEnd.bind(this));
    addListener(element.ownerDocument.defaultView, EVENT_BLUR, this.onCropBlur = this.cropEnd.bind(this));
    if (options.responsive) {
      addListener(window, EVENT_RESIZE, this.onResize = this.resize.bind(this));
    }
  },
  unbind: function unbind() {
    var element = this.element, options = this.options, cropper2 = this.cropper;
    if (isFunction(options.cropstart)) {
      removeListener(element, EVENT_CROP_START, options.cropstart);
    }
    if (isFunction(options.cropmove)) {
      removeListener(element, EVENT_CROP_MOVE, options.cropmove);
    }
    if (isFunction(options.cropend)) {
      removeListener(element, EVENT_CROP_END, options.cropend);
    }
    if (isFunction(options.crop)) {
      removeListener(element, EVENT_CROP, options.crop);
    }
    if (isFunction(options.zoom)) {
      removeListener(element, EVENT_ZOOM, options.zoom);
    }
    removeListener(cropper2, EVENT_POINTER_DOWN, this.onCropStart);
    if (options.zoomable && options.zoomOnWheel) {
      removeListener(cropper2, EVENT_WHEEL, this.onWheel, {
        passive: false,
        capture: true
      });
    }
    if (options.toggleDragModeOnDblclick) {
      removeListener(cropper2, EVENT_DBLCLICK, this.onDblclick);
    }
    removeListener(element.ownerDocument, EVENT_POINTER_MOVE, this.onCropMove);
    removeListener(element.ownerDocument, EVENT_POINTER_UP, this.onCropEnd);
    removeListener(element.ownerDocument.defaultView, EVENT_BLUR, this.onCropBlur);
    if (options.responsive) {
      removeListener(window, EVENT_RESIZE, this.onResize);
    }
  }
};
var BORDER_RADIUS_CORNER_FACTOR = 0.5522848;
function expandBorderRadiusValues(values) {
  if (values.length === 1) {
    return [values[0], values[0], values[0], values[0]];
  }
  if (values.length === 2) {
    return [values[0], values[1], values[0], values[1]];
  }
  if (values.length === 3) {
    return [values[0], values[1], values[2], values[1]];
  }
  return values.slice(0, 4);
}
function parseBorderRadiusValues(value, size, scale2) {
  return value.trim().split(/\s+/).map(function(part) {
    var number = Number.parseFloat(part);
    if (part.endsWith("%")) {
      return number * size / 100;
    }
    return (number || 0) * scale2;
  });
}
function getBorderRadii(borderRadius, width, height, scale2) {
  var value = String(borderRadius || 0).trim();
  var parts = value.split("/");
  var horizontal = expandBorderRadiusValues(parseBorderRadiusValues(parts[0], width, scale2));
  var vertical = expandBorderRadiusValues(parseBorderRadiusValues(parts[1] || parts[0], height, scale2));
  var radii = [{
    x: horizontal[0],
    y: vertical[0]
  }, {
    x: horizontal[1],
    y: vertical[1]
  }, {
    x: horizontal[2],
    y: vertical[2]
  }, {
    x: horizontal[3],
    y: vertical[3]
  }];
  var radiusScale = Math.min(1, width / (radii[0].x + radii[1].x || 1), width / (radii[3].x + radii[2].x || 1), height / (radii[0].y + radii[3].y || 1), height / (radii[1].y + radii[2].y || 1));
  return radii.map(function(_ref) {
    var x = _ref.x, y2 = _ref.y;
    return {
      x: x * radiusScale,
      y: y2 * radiusScale
    };
  });
}
function drawRoundedRect(context, width, height, borderRadius, scale2) {
  var _getBorderRadii = getBorderRadii(borderRadius, width, height, scale2), _getBorderRadii2 = _slicedToArray(_getBorderRadii, 4), topLeft = _getBorderRadii2[0], topRight = _getBorderRadii2[1], bottomRight = _getBorderRadii2[2], bottomLeft = _getBorderRadii2[3];
  var factor = BORDER_RADIUS_CORNER_FACTOR;
  context.beginPath();
  context.moveTo(topLeft.x, 0);
  context.lineTo(width - topRight.x, 0);
  context.bezierCurveTo(width - topRight.x + topRight.x * factor, 0, width, topRight.y - topRight.y * factor, width, topRight.y);
  context.lineTo(width, height - bottomRight.y);
  context.bezierCurveTo(width, height - bottomRight.y + bottomRight.y * factor, width - bottomRight.x + bottomRight.x * factor, height, width - bottomRight.x, height);
  context.lineTo(bottomLeft.x, height);
  context.bezierCurveTo(bottomLeft.x - bottomLeft.x * factor, height, 0, height - bottomLeft.y + bottomLeft.y * factor, 0, height - bottomLeft.y);
  context.lineTo(0, topLeft.y);
  context.bezierCurveTo(0, topLeft.y - topLeft.y * factor, topLeft.x - topLeft.x * factor, 0, topLeft.x, 0);
  context.closePath();
  context.fill();
}
function _zoomTo(ratio, pivot, originalEvent) {
  var options = this.options, canvasData = this.canvasData, containerData = this.containerData;
  var width = canvasData.width, height = canvasData.height, naturalWidth = canvasData.naturalWidth, naturalHeight = canvasData.naturalHeight;
  ratio = Number(ratio);
  if (ratio >= 0 && this.ready && !this.disabled && options.zoomable) {
    var newWidth = naturalWidth * ratio;
    var newHeight = naturalHeight * ratio;
    if (dispatchEvent(this.element, EVENT_ZOOM, {
      ratio,
      oldRatio: width / naturalWidth,
      originalEvent
    }) === false) {
      return this;
    }
    if (isPlainObject(pivot) && isNumber(pivot.x) && isNumber(pivot.y)) {
      canvasData.left -= (newWidth - width) * ((pivot.x - canvasData.left) / width);
      canvasData.top -= (newHeight - height) * ((pivot.y - canvasData.top) / height);
    } else if (options.zoomAroundCenter) {
      var centerX = containerData.width / 2;
      var centerY = containerData.height / 2;
      canvasData.left -= (newWidth - width) * ((centerX - canvasData.left) / width);
      canvasData.top -= (newHeight - height) * ((centerY - canvasData.top) / height);
    } else if (originalEvent) {
      var pointers = this.pointers;
      var offset = getOffset(this.cropper);
      var center = pointers && Object.keys(pointers).length ? getPointersCenter(pointers) : {
        pageX: originalEvent.pageX,
        pageY: originalEvent.pageY
      };
      canvasData.left -= (newWidth - width) * ((center.pageX - offset.left - canvasData.left) / width);
      canvasData.top -= (newHeight - height) * ((center.pageY - offset.top - canvasData.top) / height);
    } else {
      canvasData.left -= (newWidth - width) / 2;
      canvasData.top -= (newHeight - height) / 2;
    }
    canvasData.width = newWidth;
    canvasData.height = newHeight;
    this.renderCanvas(true);
  }
  return this;
}
function _zoom(ratio, originalEvent) {
  var canvasData = this.canvasData;
  ratio = Number(ratio);
  if (ratio < 0) {
    ratio = 1 / (1 - ratio);
  } else {
    ratio = 1 + ratio;
  }
  return _zoomTo.call(this, canvasData.width * ratio / canvasData.naturalWidth, null, originalEvent);
}
function zoomWithEvent(ratio, originalEvent) {
  return _zoom.call(this, ratio, originalEvent);
}
var methods = {
  // Show the crop box manually
  crop: function crop() {
    if (this.ready && !this.cropped && !this.disabled) {
      this.cropped = true;
      this.limitCropBox(true, true);
      if (this.options.modal) {
        addClass(this.dragBox, CLASS_MODAL);
      }
      removeClass(this.cropBox, CLASS_HIDDEN);
      this.setCropBoxData(this.initialCropBoxData);
    }
    return this;
  },
  // Reset the image and crop box to their initial states
  reset: function reset() {
    if (this.ready && !this.disabled) {
      this.imageData = assign({}, this.initialImageData);
      this.canvasData = assign({}, this.initialCanvasData);
      this.cropBoxData = assign({}, this.initialCropBoxData);
      this.renderCanvas();
      if (this.cropped) {
        this.renderCropBox();
      }
    }
    return this;
  },
  // Clear the crop box
  clear: function clear() {
    if (this.cropped && !this.disabled) {
      assign(this.cropBoxData, {
        left: 0,
        top: 0,
        width: 0,
        height: 0
      });
      this.cropped = false;
      this.renderCropBox();
      this.limitCanvas(true, true);
      this.renderCanvas();
      removeClass(this.dragBox, CLASS_MODAL);
      addClass(this.cropBox, CLASS_HIDDEN);
    }
    return this;
  },
  /**
   * Replace the image's src and rebuild the cropper
   * @param {string} url - The new URL.
   * @param {boolean} [hasSameSize] - Indicate if the new image has the same size as the old one.
   * @returns {Cropper} this
   */
  replace: function replace(url) {
    var hasSameSize = arguments.length > 1 && arguments[1] !== void 0 ? arguments[1] : false;
    if (!this.disabled && url) {
      if (this.isImg) {
        this.element.src = url;
      }
      if (hasSameSize) {
        this.url = url;
        this.image.src = url;
        if (this.ready) {
          this.viewBoxImage.src = url;
          forEach(this.previews, function(element) {
            element.getElementsByTagName("img")[0].src = url;
          });
        }
      } else {
        if (this.isImg) {
          this.replaced = true;
        }
        this.options.data = null;
        this.uncreate();
        this.load(url);
      }
    }
    return this;
  },
  // Enable (unfreeze) the cropper
  enable: function enable() {
    if (this.ready && this.disabled) {
      this.disabled = false;
      removeClass(this.cropper, CLASS_DISABLED);
    }
    return this;
  },
  // Disable (freeze) the cropper
  disable: function disable() {
    if (this.ready && !this.disabled) {
      this.disabled = true;
      addClass(this.cropper, CLASS_DISABLED);
    }
    return this;
  },
  /**
   * Destroy the cropper and remove the instance from the image
   * @returns {Cropper} this
   */
  destroy: function destroy() {
    var element = this.element;
    if (!element[NAMESPACE]) {
      return this;
    }
    element[NAMESPACE] = void 0;
    if (this.isImg && this.replaced) {
      element.src = this.originalUrl;
    }
    this.uncreate();
    return this;
  },
  /**
   * Move the canvas with relative offsets
   * @param {number} offsetX - The relative offset distance on the x-axis.
   * @param {number} [offsetY=offsetX] - The relative offset distance on the y-axis.
   * @returns {Cropper} this
   */
  move: function move(offsetX) {
    var offsetY = arguments.length > 1 && arguments[1] !== void 0 ? arguments[1] : offsetX;
    var _this$canvasData = this.canvasData, left = _this$canvasData.left, top = _this$canvasData.top;
    return this.moveTo(isUndefined(offsetX) ? offsetX : left + Number(offsetX), isUndefined(offsetY) ? offsetY : top + Number(offsetY));
  },
  /**
   * Move the canvas to an absolute point
   * @param {number} x - The x-axis coordinate.
   * @param {number} [y=x] - The y-axis coordinate.
   * @returns {Cropper} this
   */
  moveTo: function moveTo(x) {
    var y2 = arguments.length > 1 && arguments[1] !== void 0 ? arguments[1] : x;
    var canvasData = this.canvasData;
    var changed = false;
    x = Number(x);
    y2 = Number(y2);
    if (this.ready && !this.disabled && this.options.movable) {
      if (isNumber(x)) {
        canvasData.left = x;
        changed = true;
      }
      if (isNumber(y2)) {
        canvasData.top = y2;
        changed = true;
      }
      if (changed) {
        this.renderCanvas(true);
      }
    }
    return this;
  },
  /**
   * Zoom the canvas with a relative ratio
   * @param {number} ratio - The target ratio.
   * @returns {Cropper} this
   */
  zoom: function zoom(ratio) {
    return _zoom.call(this, ratio);
  },
  /**
   * Zoom the canvas to an absolute ratio
   * @param {number} ratio - The target ratio.
   * @param {Object} pivot - The zoom pivot point coordinate.
   * @returns {Cropper} this
   */
  zoomTo: function zoomTo(ratio, pivot) {
    return _zoomTo.call(this, ratio, pivot);
  },
  /**
   * Rotate the canvas with a relative degree
   * @param {number} degree - The rotate degree.
   * @returns {Cropper} this
   */
  rotate: function rotate(degree) {
    return this.rotateTo((this.imageData.rotate || 0) + Number(degree));
  },
  /**
   * Rotate the canvas to an absolute degree
   * @param {number} degree - The rotate degree.
   * @returns {Cropper} this
   */
  rotateTo: function rotateTo(degree) {
    degree = Number(degree);
    if (isNumber(degree) && this.ready && !this.disabled && this.options.rotatable) {
      this.imageData.rotate = degree % 360;
      this.renderCanvas(true, true);
    }
    return this;
  },
  /**
   * Scale the image on the x-axis.
   * @param {number} scaleX - The scale ratio on the x-axis.
   * @returns {Cropper} this
   */
  scaleX: function scaleX(_scaleX) {
    var scaleY2 = this.imageData.scaleY;
    return this.scale(_scaleX, isNumber(scaleY2) ? scaleY2 : 1);
  },
  /**
   * Scale the image on the y-axis.
   * @param {number} scaleY - The scale ratio on the y-axis.
   * @returns {Cropper} this
   */
  scaleY: function scaleY(_scaleY) {
    var scaleX2 = this.imageData.scaleX;
    return this.scale(isNumber(scaleX2) ? scaleX2 : 1, _scaleY);
  },
  /**
   * Scale the image
   * @param {number} scaleX - The scale ratio on the x-axis.
   * @param {number} [scaleY=scaleX] - The scale ratio on the y-axis.
   * @returns {Cropper} this
   */
  scale: function scale(scaleX2) {
    var scaleY2 = arguments.length > 1 && arguments[1] !== void 0 ? arguments[1] : scaleX2;
    var imageData = this.imageData;
    var transformed = false;
    scaleX2 = Number(scaleX2);
    scaleY2 = Number(scaleY2);
    if (this.ready && !this.disabled && this.options.scalable) {
      if (isNumber(scaleX2)) {
        imageData.scaleX = scaleX2;
        transformed = true;
      }
      if (isNumber(scaleY2)) {
        imageData.scaleY = scaleY2;
        transformed = true;
      }
      if (transformed) {
        this.renderCanvas(true, true);
      }
    }
    return this;
  },
  /**
   * Get the cropped area position and size data (base on the original image)
   * @param {boolean} [rounded=false] - Indicate if round the data values or not.
   * @returns {Object} The result cropped data.
   */
  getData: function getData2() {
    var rounded = arguments.length > 0 && arguments[0] !== void 0 ? arguments[0] : false;
    var options = this.options, imageData = this.imageData, canvasData = this.canvasData, cropBoxData = this.cropBoxData;
    var data;
    if (this.ready && this.cropped) {
      data = {
        x: cropBoxData.left - canvasData.left,
        y: cropBoxData.top - canvasData.top,
        width: cropBoxData.width,
        height: cropBoxData.height
      };
      var ratio = imageData.width / imageData.naturalWidth;
      forEach(data, function(n2, i2) {
        data[i2] = normalizeDecimalNumber(n2 / ratio);
      });
      if (rounded) {
        var bottom = Math.round(data.y + data.height);
        var right = Math.round(data.x + data.width);
        data.x = Math.round(data.x);
        data.y = Math.round(data.y);
        data.width = right - data.x;
        data.height = bottom - data.y;
      }
    } else {
      data = {
        x: 0,
        y: 0,
        width: 0,
        height: 0
      };
    }
    if (options.rotatable) {
      data.rotate = imageData.rotate || 0;
    }
    if (options.scalable) {
      data.scaleX = imageData.scaleX || 1;
      data.scaleY = imageData.scaleY || 1;
    }
    return data;
  },
  /**
   * Set the cropped area position and size with new data
   * @param {Object} data - The new data.
   * @returns {Cropper} this
   */
  setData: function setData2(data) {
    var options = this.options, imageData = this.imageData, canvasData = this.canvasData;
    var cropBoxData = {};
    if (this.ready && !this.disabled && isPlainObject(data)) {
      var transformed = false;
      if (options.rotatable) {
        if (isNumber(data.rotate) && data.rotate !== imageData.rotate) {
          imageData.rotate = data.rotate;
          transformed = true;
        }
      }
      if (options.scalable) {
        if (isNumber(data.scaleX) && data.scaleX !== imageData.scaleX) {
          imageData.scaleX = data.scaleX;
          transformed = true;
        }
        if (isNumber(data.scaleY) && data.scaleY !== imageData.scaleY) {
          imageData.scaleY = data.scaleY;
          transformed = true;
        }
      }
      if (transformed) {
        this.renderCanvas(true, true);
      }
      var ratio = imageData.width / imageData.naturalWidth;
      if (isNumber(data.x)) {
        cropBoxData.left = data.x * ratio + canvasData.left;
      }
      if (isNumber(data.y)) {
        cropBoxData.top = data.y * ratio + canvasData.top;
      }
      if (isNumber(data.width)) {
        cropBoxData.width = data.width * ratio;
      }
      if (isNumber(data.height)) {
        cropBoxData.height = data.height * ratio;
      }
      this.setCropBoxData(cropBoxData);
    }
    return this;
  },
  /**
   * Get the container size data.
   * @returns {Object} The result container data.
   */
  getContainerData: function getContainerData() {
    return this.ready ? assign({}, this.containerData) : {};
  },
  /**
   * Get the image position and size data.
   * @returns {Object} The result image data.
   */
  getImageData: function getImageData() {
    return this.sized ? assign({}, this.imageData) : {};
  },
  /**
   * Get the canvas position and size data.
   * @returns {Object} The result canvas data.
   */
  getCanvasData: function getCanvasData() {
    var canvasData = this.canvasData;
    var data = {};
    if (this.ready) {
      forEach(["left", "top", "width", "height", "naturalWidth", "naturalHeight"], function(n2) {
        data[n2] = canvasData[n2];
      });
    }
    return data;
  },
  /**
   * Set the canvas position and size with new data.
   * @param {Object} data - The new canvas data.
   * @returns {Cropper} this
   */
  setCanvasData: function setCanvasData(data) {
    var canvasData = this.canvasData;
    var aspectRatio = canvasData.aspectRatio;
    if (this.ready && !this.disabled && isPlainObject(data)) {
      if (isNumber(data.left)) {
        canvasData.left = data.left;
      }
      if (isNumber(data.top)) {
        canvasData.top = data.top;
      }
      if (isNumber(data.width)) {
        canvasData.width = data.width;
        canvasData.height = data.width / aspectRatio;
      } else if (isNumber(data.height)) {
        canvasData.height = data.height;
        canvasData.width = data.height * aspectRatio;
      }
      this.renderCanvas(true);
    }
    return this;
  },
  /**
   * Get the crop box position and size data.
   * @returns {Object} The result crop box data.
   */
  getCropBoxData: function getCropBoxData() {
    var cropBoxData = this.cropBoxData;
    var data;
    if (this.ready && this.cropped) {
      data = {
        left: cropBoxData.left,
        top: cropBoxData.top,
        width: cropBoxData.width,
        height: cropBoxData.height
      };
    }
    return data || {};
  },
  /**
   * Set the crop box position and size with new data.
   * @param {Object} data - The new crop box data.
   * @returns {Cropper} this
   */
  setCropBoxData: function setCropBoxData(data) {
    var cropBoxData = this.cropBoxData;
    var aspectRatio = this.options.aspectRatio;
    var widthChanged;
    var heightChanged;
    if (this.ready && this.cropped && !this.disabled && isPlainObject(data)) {
      if (isNumber(data.left)) {
        cropBoxData.left = data.left;
      }
      if (isNumber(data.top)) {
        cropBoxData.top = data.top;
      }
      if (isNumber(data.width) && data.width !== cropBoxData.width) {
        widthChanged = true;
        cropBoxData.width = data.width;
      }
      if (isNumber(data.height) && data.height !== cropBoxData.height) {
        heightChanged = true;
        cropBoxData.height = data.height;
      }
      if (aspectRatio) {
        if (widthChanged) {
          cropBoxData.height = cropBoxData.width / aspectRatio;
        } else if (heightChanged) {
          cropBoxData.width = cropBoxData.height * aspectRatio;
        }
      }
      this.renderCropBox();
    }
    return this;
  },
  /**
   * Get a canvas drawn the cropped image.
   * @param {Object} [options={}] - The config options.
   * @returns {HTMLCanvasElement} - The result canvas.
   */
  getCroppedCanvas: function getCroppedCanvas() {
    var options = arguments.length > 0 && arguments[0] !== void 0 ? arguments[0] : {};
    if (!this.ready || !window.HTMLCanvasElement) {
      return null;
    }
    var canvasData = this.canvasData;
    var source = getSourceCanvas(this.image, this.imageData, canvasData, options);
    if (!this.cropped) {
      return source;
    }
    var _this$getData = this.getData(options.rounded), initialX = _this$getData.x, initialY = _this$getData.y, initialWidth = _this$getData.width, initialHeight = _this$getData.height;
    var ratio = source.width / Math.floor(canvasData.naturalWidth);
    if (ratio !== 1) {
      initialX *= ratio;
      initialY *= ratio;
      initialWidth *= ratio;
      initialHeight *= ratio;
    }
    var aspectRatio = initialWidth / initialHeight;
    var maxSizes = getAdjustedSizes({
      aspectRatio,
      width: options.maxWidth || Infinity,
      height: options.maxHeight || Infinity
    });
    var minSizes = getAdjustedSizes({
      aspectRatio,
      width: options.minWidth || 0,
      height: options.minHeight || 0
    }, "cover");
    var _getAdjustedSizes = getAdjustedSizes({
      aspectRatio,
      width: options.width || (ratio !== 1 ? source.width : initialWidth),
      height: options.height || (ratio !== 1 ? source.height : initialHeight)
    }), width = _getAdjustedSizes.width, height = _getAdjustedSizes.height;
    width = Math.min(maxSizes.width, Math.max(minSizes.width, width));
    height = Math.min(maxSizes.height, Math.max(minSizes.height, height));
    var canvas = document.createElement("canvas");
    var context = canvas.getContext("2d");
    canvas.width = normalizeDecimalNumber(width);
    canvas.height = normalizeDecimalNumber(height);
    context.fillStyle = options.fillColor || "transparent";
    context.fillRect(0, 0, width, height);
    var _options$imageSmoothi = options.imageSmoothingEnabled, imageSmoothingEnabled = _options$imageSmoothi === void 0 ? true : _options$imageSmoothi, imageSmoothingQuality = options.imageSmoothingQuality;
    context.imageSmoothingEnabled = imageSmoothingEnabled;
    if (imageSmoothingQuality) {
      context.imageSmoothingQuality = imageSmoothingQuality;
    }
    if (isFunction(options.beforeDraw)) {
      options.beforeDraw.call(this, context, canvas);
    }
    var sourceWidth = source.width;
    var sourceHeight = source.height;
    var srcX = initialX;
    var srcY = initialY;
    var srcWidth;
    var srcHeight;
    var dstX;
    var dstY;
    var dstWidth;
    var dstHeight;
    if (srcX <= -initialWidth || srcX > sourceWidth) {
      srcX = 0;
      srcWidth = 0;
      dstX = 0;
      dstWidth = 0;
    } else if (srcX <= 0) {
      dstX = -srcX;
      srcX = 0;
      srcWidth = Math.min(sourceWidth, initialWidth + srcX);
      dstWidth = srcWidth;
    } else if (srcX <= sourceWidth) {
      dstX = 0;
      srcWidth = Math.min(initialWidth, sourceWidth - srcX);
      dstWidth = srcWidth;
    }
    if (srcWidth <= 0 || srcY <= -initialHeight || srcY > sourceHeight) {
      srcY = 0;
      srcHeight = 0;
      dstY = 0;
      dstHeight = 0;
    } else if (srcY <= 0) {
      dstY = -srcY;
      srcY = 0;
      srcHeight = Math.min(sourceHeight, initialHeight + srcY);
      dstHeight = srcHeight;
    } else if (srcY <= sourceHeight) {
      dstY = 0;
      srcHeight = Math.min(initialHeight, sourceHeight - srcY);
      dstHeight = srcHeight;
    }
    var params = [srcX, srcY, srcWidth, srcHeight];
    if (dstWidth > 0 && dstHeight > 0) {
      var scale2 = width / initialWidth;
      params.push(dstX * scale2, dstY * scale2, dstWidth * scale2, dstHeight * scale2);
    }
    context.drawImage.apply(context, [source].concat(_toConsumableArray(params.map(function(param) {
      return Math.floor(normalizeDecimalNumber(param));
    }))));
    if (this.options.borderRadius) {
      context.globalCompositeOperation = "destination-in";
      context.fillStyle = "#000";
      drawRoundedRect(context, width, height, this.options.borderRadius, width / this.cropBoxData.width);
    }
    return canvas;
  },
  /**
   * Change the aspect ratio of the crop box.
   * @param {number} aspectRatio - The new aspect ratio.
   * @returns {Cropper} this
   */
  setAspectRatio: function setAspectRatio(aspectRatio) {
    var options = this.options;
    if (!this.disabled && !isUndefined(aspectRatio)) {
      options.aspectRatio = Math.max(0, aspectRatio) || NaN;
      if (this.ready) {
        this.initCropBox();
        if (this.cropped) {
          this.renderCropBox();
        }
      }
    }
    return this;
  },
  /**
   * Change the drag mode.
   * @param {string} mode - The new drag mode.
   * @returns {Cropper} this
   */
  setDragMode: function setDragMode(mode) {
    var options = this.options, dragBox = this.dragBox, face = this.face;
    if (this.ready && !this.disabled) {
      var croppable = mode === DRAG_MODE_CROP;
      var movable = options.movable && mode === DRAG_MODE_MOVE;
      mode = croppable || movable ? mode : DRAG_MODE_NONE;
      options.dragMode = mode;
      setData(dragBox, DATA_ACTION, mode);
      toggleClass(dragBox, CLASS_CROP, croppable);
      toggleClass(dragBox, CLASS_MOVE, movable);
      if (!options.cropBoxMovable) {
        setData(face, DATA_ACTION, mode);
        toggleClass(face, CLASS_CROP, croppable);
        toggleClass(face, CLASS_MOVE, movable);
      }
    }
    return this;
  }
};
var handlers = {
  resize: function resize() {
    if (this.disabled) {
      return;
    }
    var options = this.options, container = this.container, containerData = this.containerData;
    var ratioX = container.offsetWidth / containerData.width;
    var ratioY = container.offsetHeight / containerData.height;
    var ratio = Math.abs(ratioX - 1) > Math.abs(ratioY - 1) ? ratioX : ratioY;
    if (ratio !== 1) {
      var canvasData;
      var cropBoxData;
      if (options.restore) {
        canvasData = this.getCanvasData();
        cropBoxData = this.getCropBoxData();
      }
      this.render();
      if (options.restore) {
        this.setCanvasData(forEach(canvasData, function(n2, i2) {
          canvasData[i2] = n2 * ratio;
        }));
        this.setCropBoxData(forEach(cropBoxData, function(n2, i2) {
          cropBoxData[i2] = n2 * ratio;
        }));
      }
    }
  },
  dblclick: function dblclick() {
    if (this.disabled || this.options.dragMode === DRAG_MODE_NONE) {
      return;
    }
    this.setDragMode(hasClass(this.dragBox, CLASS_CROP) ? DRAG_MODE_MOVE : DRAG_MODE_CROP);
  },
  wheel: function wheel(event) {
    var _this = this;
    var ratio = Number(this.options.wheelZoomRatio) || 0.1;
    var delta = 1;
    if (this.disabled) {
      return;
    }
    event.preventDefault();
    if (this.wheeling) {
      return;
    }
    this.wheeling = true;
    setTimeout(function() {
      _this.wheeling = false;
    }, 50);
    if (event.deltaY) {
      delta = event.deltaY > 0 ? 1 : -1;
    } else if (event.wheelDelta) {
      delta = -event.wheelDelta / 120;
    } else if (event.detail) {
      delta = event.detail > 0 ? 1 : -1;
    }
    zoomWithEvent.call(this, -delta * ratio, event);
  },
  cropStart: function cropStart(event) {
    var buttons = event.buttons, button = event.button;
    if (this.disabled || (event.type === "mousedown" || event.type === "pointerdown" && event.pointerType === "mouse") && // No primary button (Usually the left button)
    (isNumber(buttons) && buttons !== 1 || isNumber(button) && button !== 0 || event.ctrlKey)) {
      return;
    }
    var options = this.options, pointers = this.pointers;
    var action;
    if (event.changedTouches) {
      forEach(event.changedTouches, function(touch) {
        pointers[touch.identifier] = getPointer(touch);
      });
    } else {
      pointers[event.pointerId || 0] = getPointer(event);
    }
    if (Object.keys(pointers).length > 1 && options.zoomable && options.zoomOnTouch) {
      action = ACTION_ZOOM;
    } else {
      action = getData(event.target, DATA_ACTION);
    }
    if (!REGEXP_ACTIONS.test(action)) {
      return;
    }
    if (dispatchEvent(this.element, EVENT_CROP_START, {
      originalEvent: event,
      action
    }) === false) {
      return;
    }
    event.preventDefault();
    this.action = action;
    this.cropping = false;
    this.cropBoxDragStartData = null;
    this.cropBoxDragStartAction = options.cropBoxMoveMode === "dragStart" && action !== ACTION_CROP && action !== ACTION_MOVE && action !== ACTION_ZOOM ? action : "";
    if (action === ACTION_CROP) {
      this.cropping = true;
      addClass(this.dragBox, CLASS_MODAL);
    }
  },
  cropMove: function cropMove(event) {
    var action = this.action;
    if (this.disabled || !action) {
      return;
    }
    var pointers = this.pointers;
    event.preventDefault();
    if (dispatchEvent(this.element, EVENT_CROP_MOVE, {
      originalEvent: event,
      action
    }) === false) {
      return;
    }
    if (event.changedTouches) {
      forEach(event.changedTouches, function(touch) {
        assign(pointers[touch.identifier] || {}, getPointer(touch, true));
      });
    } else {
      assign(pointers[event.pointerId || 0] || {}, getPointer(event, true));
    }
    this.change(event);
  },
  cropEnd: function cropEnd(event) {
    if (this.disabled) {
      return;
    }
    var action = this.action, pointers = this.pointers;
    if (event.type === EVENT_BLUR) {
      Object.keys(pointers).forEach(function(pointerId) {
        delete pointers[pointerId];
      });
    } else if (event.changedTouches) {
      forEach(event.changedTouches, function(touch) {
        delete pointers[touch.identifier];
      });
    } else {
      delete pointers[event.pointerId || 0];
    }
    if (!action) {
      return;
    }
    event.preventDefault();
    if (!Object.keys(pointers).length) {
      this.action = "";
      this.cropBoxDragStartData = null;
      this.cropBoxDragStartAction = "";
    }
    if (this.cropping) {
      this.cropping = false;
      toggleClass(this.dragBox, CLASS_MODAL, this.cropped && this.options.modal);
    }
    dispatchEvent(this.element, EVENT_CROP_END, {
      originalEvent: event,
      action
    });
  }
};
function resizeCropBoxFromCenter(action, range, aspectRatio, cropBoxData, bounds) {
  var centerX = cropBoxData.left + cropBoxData.width / 2;
  var centerY = cropBoxData.top + cropBoxData.height / 2;
  var isEast = action === ACTION_EAST || action === ACTION_NORTH_EAST || action === ACTION_SOUTH_EAST;
  var isSouth = action === ACTION_SOUTH || action === ACTION_SOUTH_EAST || action === ACTION_SOUTH_WEST;
  var isHorizontal = action === ACTION_EAST || action === ACTION_WEST;
  var isVertical = action === ACTION_NORTH || action === ACTION_SOUTH;
  var width = cropBoxData.width, height = cropBoxData.height;
  if (aspectRatio) {
    if (isHorizontal || !isVertical && isSouth) {
      width += (isEast ? 2 : -2) * range.x;
      height = width / aspectRatio;
    } else {
      height += (isSouth ? 2 : -2) * range.y;
      width = height * aspectRatio;
    }
  } else {
    width += (isEast ? 2 : -2) * range.x;
    height += (isSouth ? 2 : -2) * range.y;
  }
  if (width < 0) {
    width = -width;
    if (!aspectRatio || isHorizontal || !isVertical && isSouth) {
      isEast = !isEast;
    }
  }
  if (height < 0) {
    height = -height;
    if (!aspectRatio || isVertical || !isVertical && !isSouth) {
      isSouth = !isSouth;
    }
  }
  var maxWidth = Math.max(0, 2 * Math.min(centerX - bounds.minLeft, bounds.maxWidth - centerX));
  var maxHeight = Math.max(0, 2 * Math.min(centerY - bounds.minTop, bounds.maxHeight - centerY));
  var minWidth = Math.min(cropBoxData.minWidth, maxWidth);
  var minHeight = Math.min(cropBoxData.minHeight, maxHeight);
  if (aspectRatio) {
    var minScale = Math.max(width ? minWidth / width : 0, height ? minHeight / height : 0, 1);
    var maxScale = Math.min(width ? maxWidth / width : 0, height ? maxHeight / height : 0);
    var scale2 = Math.min(minScale, maxScale);
    width *= scale2;
    height *= scale2;
  } else {
    width = Math.min(Math.max(width, minWidth), maxWidth);
    height = Math.min(Math.max(height, minHeight), maxHeight);
  }
  if (isEast) {
    action = isSouth ? ACTION_SOUTH_EAST : ACTION_NORTH_EAST;
  } else {
    action = isSouth ? ACTION_SOUTH_WEST : ACTION_NORTH_WEST;
  }
  if (isHorizontal) {
    action = isEast ? ACTION_EAST : ACTION_WEST;
  } else if (isVertical) {
    action = isSouth ? ACTION_SOUTH : ACTION_NORTH;
  }
  return {
    action,
    left: centerX - width / 2,
    top: centerY - height / 2,
    width,
    height
  };
}
var change = {
  change: function change2(event) {
    var options = this.options, canvasData = this.canvasData, containerData = this.containerData, cropBoxData = this.cropBoxData, pointers = this.pointers;
    var action = this.action;
    var aspectRatio = options.aspectRatio;
    var left = cropBoxData.left, top = cropBoxData.top, width = cropBoxData.width, height = cropBoxData.height;
    var right = left + width;
    var bottom = top + height;
    var minLeft = 0;
    var minTop = 0;
    var maxWidth = containerData.width;
    var maxHeight = containerData.height;
    var renderable = true;
    var offset;
    if (!aspectRatio && event.shiftKey) {
      aspectRatio = width && height ? width / height : 1;
    }
    if (this.limited) {
      minLeft = cropBoxData.minLeft;
      minTop = cropBoxData.minTop;
      maxWidth = minLeft + Math.min(containerData.width, canvasData.width, canvasData.left + canvasData.width);
      maxHeight = minTop + Math.min(containerData.height, canvasData.height, canvasData.top + canvasData.height);
    }
    var pointer = pointers[Object.keys(pointers)[0]];
    var isCropBoxDrag = options.cropBoxMoveMode === "dragStart" && this.cropBoxDragStartAction && [ACTION_ALL, ACTION_EAST, ACTION_NORTH, ACTION_SOUTH, ACTION_WEST, ACTION_NORTH_EAST, ACTION_NORTH_WEST, ACTION_SOUTH_EAST, ACTION_SOUTH_WEST].includes(action);
    if (isCropBoxDrag) {
      if (!this.cropBoxDragStartData) {
        this.cropBoxDragStartData = _objectSpread2({}, cropBoxData);
      }
      Object.assign(cropBoxData, this.cropBoxDragStartData);
      left = cropBoxData.left;
      top = cropBoxData.top;
      width = cropBoxData.width;
      height = cropBoxData.height;
      right = left + width;
      bottom = top + height;
      action = this.cropBoxDragStartAction;
    }
    var range = {
      x: pointer.endX - pointer.startX,
      y: pointer.endY - pointer.startY
    };
    if (options.cropBoxResizeAroundCenter && [ACTION_EAST, ACTION_NORTH, ACTION_SOUTH, ACTION_WEST, ACTION_NORTH_EAST, ACTION_NORTH_WEST, ACTION_SOUTH_EAST, ACTION_SOUTH_WEST].includes(action)) {
      var cropBox = resizeCropBoxFromCenter(action, range, aspectRatio, cropBoxData, {
        minLeft,
        minTop,
        maxWidth,
        maxHeight
      });
      cropBoxData.left = cropBox.left;
      cropBoxData.top = cropBox.top;
      cropBoxData.width = cropBox.width;
      cropBoxData.height = cropBox.height;
      this.action = cropBox.action;
      this.renderCropBox();
      if (!isCropBoxDrag) {
        forEach(pointers, function(p2) {
          p2.startX = p2.endX;
          p2.startY = p2.endY;
        });
      }
      return;
    }
    var check = function check2(side) {
      switch (side) {
        case ACTION_EAST:
          if (right + range.x > maxWidth) {
            range.x = maxWidth - right;
          }
          break;
        case ACTION_WEST:
          if (left + range.x < minLeft) {
            range.x = minLeft - left;
          }
          break;
        case ACTION_NORTH:
          if (top + range.y < minTop) {
            range.y = minTop - top;
          }
          break;
        case ACTION_SOUTH:
          if (bottom + range.y > maxHeight) {
            range.y = maxHeight - bottom;
          }
          break;
      }
    };
    switch (action) {
      case ACTION_ALL:
        left += range.x;
        top += range.y;
        break;
      case ACTION_EAST:
        if (range.x >= 0 && (right >= maxWidth || aspectRatio && (top <= minTop || bottom >= maxHeight))) {
          renderable = false;
          break;
        }
        check(ACTION_EAST);
        width += range.x;
        if (width < 0) {
          action = ACTION_WEST;
          width = -width;
          left -= width;
          if (width < cropBoxData.minWidth) {
            width = cropBoxData.minWidth;
            left = cropBoxData.left - width;
          }
        }
        if (aspectRatio) {
          height = width / aspectRatio;
          top += (cropBoxData.height - height) / 2;
        }
        break;
      case ACTION_NORTH:
        if (range.y <= 0 && (top <= minTop || aspectRatio && (left <= minLeft || right >= maxWidth))) {
          renderable = false;
          break;
        }
        check(ACTION_NORTH);
        height -= range.y;
        top += range.y;
        if (height < 0) {
          action = ACTION_SOUTH;
          height = -height;
          top -= height;
          if (height < cropBoxData.minHeight) {
            height = cropBoxData.minHeight;
            top = bottom;
          }
        }
        if (aspectRatio) {
          width = height * aspectRatio;
          left += (cropBoxData.width - width) / 2;
        }
        break;
      case ACTION_WEST:
        if (range.x <= 0 && (left <= minLeft || aspectRatio && (top <= minTop || bottom >= maxHeight))) {
          renderable = false;
          break;
        }
        check(ACTION_WEST);
        width -= range.x;
        left += range.x;
        if (width < 0) {
          action = ACTION_EAST;
          width = -width;
          left -= width;
          if (width < cropBoxData.minWidth) {
            width = cropBoxData.minWidth;
            left = right;
          }
        }
        if (aspectRatio) {
          height = width / aspectRatio;
          top += (cropBoxData.height - height) / 2;
        }
        break;
      case ACTION_SOUTH:
        if (range.y >= 0 && (bottom >= maxHeight || aspectRatio && (left <= minLeft || right >= maxWidth))) {
          renderable = false;
          break;
        }
        check(ACTION_SOUTH);
        height += range.y;
        if (height < 0) {
          action = ACTION_NORTH;
          height = -height;
          top -= height;
          if (height < cropBoxData.minHeight) {
            height = cropBoxData.minHeight;
            top = cropBoxData.top - height;
          }
        }
        if (aspectRatio) {
          width = height * aspectRatio;
          left += (cropBoxData.width - width) / 2;
        }
        break;
      case ACTION_NORTH_EAST:
        if (aspectRatio) {
          if (range.y <= 0 && (top <= minTop || right >= maxWidth)) {
            renderable = false;
            break;
          }
          check(ACTION_NORTH);
          height -= range.y;
          top += range.y;
          width = height * aspectRatio;
        } else {
          check(ACTION_NORTH);
          check(ACTION_EAST);
          if (range.x >= 0) {
            if (right < maxWidth) {
              width += range.x;
            } else if (range.y <= 0 && top <= minTop) {
              renderable = false;
            }
          } else {
            width += range.x;
          }
          if (range.y <= 0) {
            if (top > minTop) {
              height -= range.y;
              top += range.y;
            }
          } else {
            height -= range.y;
            top += range.y;
          }
        }
        if (width < 0 && height < 0) {
          action = ACTION_SOUTH_WEST;
          height = -height;
          width = -width;
          top -= height;
          left -= width;
        } else if (width < 0) {
          action = ACTION_NORTH_WEST;
          width = -width;
          left -= width;
        } else if (height < 0) {
          action = ACTION_SOUTH_EAST;
          height = -height;
          top -= height;
        }
        break;
      case ACTION_NORTH_WEST:
        if (aspectRatio) {
          if (range.y <= 0 && (top <= minTop || left <= minLeft)) {
            renderable = false;
            break;
          }
          check(ACTION_NORTH);
          height -= range.y;
          top += range.y;
          width = height * aspectRatio;
          left += cropBoxData.width - width;
        } else {
          check(ACTION_NORTH);
          check(ACTION_WEST);
          if (range.x <= 0) {
            if (left > minLeft) {
              width -= range.x;
              left += range.x;
            } else if (range.y <= 0 && top <= minTop) {
              renderable = false;
            }
          } else {
            width -= range.x;
            left += range.x;
          }
          if (range.y <= 0) {
            if (top > minTop) {
              height -= range.y;
              top += range.y;
            }
          } else {
            height -= range.y;
            top += range.y;
          }
        }
        if (width < 0 && height < 0) {
          action = ACTION_SOUTH_EAST;
          height = -height;
          width = -width;
          top -= height;
          left -= width;
        } else if (width < 0) {
          action = ACTION_NORTH_EAST;
          width = -width;
          left -= width;
        } else if (height < 0) {
          action = ACTION_SOUTH_WEST;
          height = -height;
          top -= height;
        }
        break;
      case ACTION_SOUTH_WEST:
        if (aspectRatio) {
          if (range.x <= 0 && (left <= minLeft || bottom >= maxHeight)) {
            renderable = false;
            break;
          }
          check(ACTION_WEST);
          width -= range.x;
          left += range.x;
          height = width / aspectRatio;
        } else {
          check(ACTION_SOUTH);
          check(ACTION_WEST);
          if (range.x <= 0) {
            if (left > minLeft) {
              width -= range.x;
              left += range.x;
            } else if (range.y >= 0 && bottom >= maxHeight) {
              renderable = false;
            }
          } else {
            width -= range.x;
            left += range.x;
          }
          if (range.y >= 0) {
            if (bottom < maxHeight) {
              height += range.y;
            }
          } else {
            height += range.y;
          }
        }
        if (width < 0 && height < 0) {
          action = ACTION_NORTH_EAST;
          height = -height;
          width = -width;
          top -= height;
          left -= width;
        } else if (width < 0) {
          action = ACTION_SOUTH_EAST;
          width = -width;
          left -= width;
        } else if (height < 0) {
          action = ACTION_NORTH_WEST;
          height = -height;
          top -= height;
        }
        break;
      case ACTION_SOUTH_EAST:
        if (aspectRatio) {
          if (range.x >= 0 && (right >= maxWidth || bottom >= maxHeight)) {
            renderable = false;
            break;
          }
          check(ACTION_EAST);
          width += range.x;
          height = width / aspectRatio;
        } else {
          check(ACTION_SOUTH);
          check(ACTION_EAST);
          if (range.x >= 0) {
            if (right < maxWidth) {
              width += range.x;
            } else if (range.y >= 0 && bottom >= maxHeight) {
              renderable = false;
            }
          } else {
            width += range.x;
          }
          if (range.y >= 0) {
            if (bottom < maxHeight) {
              height += range.y;
            }
          } else {
            height += range.y;
          }
        }
        if (width < 0 && height < 0) {
          action = ACTION_NORTH_WEST;
          height = -height;
          width = -width;
          top -= height;
          left -= width;
        } else if (width < 0) {
          action = ACTION_SOUTH_WEST;
          width = -width;
          left -= width;
        } else if (height < 0) {
          action = ACTION_NORTH_EAST;
          height = -height;
          top -= height;
        }
        break;
      case ACTION_MOVE:
        this.move(range.x, range.y);
        renderable = false;
        break;
      case ACTION_ZOOM:
        zoomWithEvent.call(this, getMaxZoomRatio(pointers), event);
        renderable = false;
        break;
      case ACTION_CROP:
        if (!range.x || !range.y) {
          renderable = false;
          break;
        }
        offset = getOffset(this.cropper);
        left = pointer.startX - offset.left;
        top = pointer.startY - offset.top;
        if (aspectRatio) {
          width = Math.max(Math.abs(range.x), Math.abs(range.y) * aspectRatio, cropBoxData.minWidth, cropBoxData.minHeight * aspectRatio);
          height = width / aspectRatio;
        } else {
          width = Math.max(Math.abs(range.x), cropBoxData.minWidth);
          height = Math.max(Math.abs(range.y), cropBoxData.minHeight);
        }
        if (range.x > 0) {
          action = range.y > 0 ? ACTION_SOUTH_EAST : ACTION_NORTH_EAST;
        } else if (range.x < 0) {
          left -= width;
          action = range.y > 0 ? ACTION_SOUTH_WEST : ACTION_NORTH_WEST;
        }
        if (range.y < 0) {
          top -= height;
        }
        if (!this.cropped) {
          removeClass(this.cropBox, CLASS_HIDDEN);
          this.cropped = true;
          if (this.limited) {
            this.limitCropBox(true, true);
          }
        }
        break;
    }
    if (renderable) {
      cropBoxData.width = width;
      cropBoxData.height = height;
      cropBoxData.left = left;
      cropBoxData.top = top;
      this.action = action;
      this.renderCropBox();
    }
    forEach(pointers, function(p2) {
      if (action !== ACTION_CROP && !isCropBoxDrag) {
        p2.startX = p2.endX;
        p2.startY = p2.endY;
      }
    });
  }
};
var AnotherCropper = WINDOW.Cropper;
var Cropper = /* @__PURE__ */ function() {
  function Cropper2(element) {
    var options = arguments.length > 1 && arguments[1] !== void 0 ? arguments[1] : {};
    _classCallCheck(this, Cropper2);
    if (!element || !REGEXP_TAG_NAME.test(element.tagName)) {
      throw new Error("The first argument is required and must be an <img> or <canvas> element.");
    }
    this.element = element;
    this.options = assign({}, DEFAULTS, isPlainObject(options) && options);
    this.cropped = false;
    this.disabled = false;
    this.pointers = {};
    this.ready = false;
    this.reloading = false;
    this.replaced = false;
    this.sized = false;
    this.sizing = false;
    this.init();
  }
  return _createClass(Cropper2, [{
    key: "init",
    value: function init() {
      var element = this.element;
      var tagName = element.tagName.toLowerCase();
      var url;
      if (element[NAMESPACE]) {
        return;
      }
      element[NAMESPACE] = this;
      if (tagName === "img") {
        this.isImg = true;
        url = element.getAttribute("src") || "";
        this.originalUrl = url;
        if (!url) {
          return;
        }
        url = element.src;
      } else if (tagName === "canvas" && window.HTMLCanvasElement) {
        url = element.toDataURL();
      }
      this.load(url);
    }
  }, {
    key: "load",
    value: function load(url) {
      var _this = this;
      if (!url) {
        return;
      }
      this.url = url;
      this.imageData = {};
      var element = this.element, options = this.options;
      if (!options.rotatable && !options.scalable) {
        options.checkOrientation = false;
      }
      if (!options.checkOrientation || !window.ArrayBuffer) {
        this.clone();
        return;
      }
      if (REGEXP_DATA_URL.test(url)) {
        if (REGEXP_DATA_URL_JPEG.test(url)) {
          this.read(dataURLToArrayBuffer(url));
        } else {
          this.clone();
        }
        return;
      }
      var xhr = new XMLHttpRequest();
      var clone = this.clone.bind(this);
      this.reloading = true;
      this.xhr = xhr;
      xhr.onabort = clone;
      xhr.onerror = clone;
      xhr.ontimeout = clone;
      xhr.onprogress = function() {
        if (xhr.getResponseHeader("content-type") !== MIME_TYPE_JPEG) {
          xhr.abort();
        }
      };
      xhr.onload = function() {
        _this.read(xhr.response);
      };
      xhr.onloadend = function() {
        _this.reloading = false;
        _this.xhr = null;
      };
      if (options.checkCrossOrigin && isCrossOriginURL(url) && element.crossOrigin) {
        url = addTimestamp(url);
      }
      xhr.open("GET", url, true);
      xhr.responseType = "arraybuffer";
      xhr.withCredentials = element.crossOrigin === "use-credentials";
      xhr.send();
    }
  }, {
    key: "read",
    value: function read(arrayBuffer) {
      var options = this.options, imageData = this.imageData;
      var orientation = resetAndGetOrientation(arrayBuffer);
      var rotate2 = 0;
      var scaleX2 = 1;
      var scaleY2 = 1;
      if (orientation > 1) {
        this.url = arrayBufferToDataURL(arrayBuffer, MIME_TYPE_JPEG);
        var _parseOrientation = parseOrientation(orientation);
        rotate2 = _parseOrientation.rotate;
        scaleX2 = _parseOrientation.scaleX;
        scaleY2 = _parseOrientation.scaleY;
      }
      if (options.rotatable) {
        imageData.rotate = rotate2;
      }
      if (options.scalable) {
        imageData.scaleX = scaleX2;
        imageData.scaleY = scaleY2;
      }
      this.clone();
    }
  }, {
    key: "clone",
    value: function clone() {
      var _this2 = this;
      var element = this.element, options = this.options, url = this.url;
      var crossOrigin = element.crossOrigin;
      var crossOriginUrl = url;
      if (this.options.checkCrossOrigin && isCrossOriginURL(url)) {
        if (!crossOrigin) {
          crossOrigin = "anonymous";
        }
        crossOriginUrl = addTimestamp(url);
      }
      this.crossOrigin = crossOrigin;
      this.crossOriginUrl = crossOriginUrl;
      var image = document.createElement("img");
      if (crossOrigin) {
        image.crossOrigin = crossOrigin;
      }
      image.src = crossOriginUrl || url;
      image.alt = element.alt || "The image to crop";
      this.image = image;
      image.onload = this.start.bind(this);
      if (isFunction(options.error)) {
        addListener(element, EVENT_ERROR, options.error, {
          once: true
        });
      }
      image.onerror = function(error) {
        dispatchEvent(element, EVENT_ERROR, error);
        _this2.stop();
      };
      addClass(image, CLASS_HIDE);
      element.parentNode.insertBefore(image, element.nextSibling);
    }
  }, {
    key: "start",
    value: function start() {
      var _this3 = this;
      var image = this.image;
      image.onload = null;
      image.onerror = null;
      this.sizing = true;
      var isIOSWebKit = WINDOW.navigator && /(?:iPad|iPhone|iPod).*?AppleWebKit/i.test(WINDOW.navigator.userAgent);
      var done = function done2(naturalWidth, naturalHeight) {
        assign(_this3.imageData, {
          naturalWidth,
          naturalHeight,
          aspectRatio: naturalWidth / naturalHeight
        });
        _this3.initialImageData = assign({}, _this3.imageData);
        _this3.sizing = false;
        _this3.sized = true;
        _this3.build();
      };
      var sizingImage = document.createElement("img");
      var body = document.body || document.documentElement;
      this.sizingImage = sizingImage;
      sizingImage.onload = function() {
        done(sizingImage.width, sizingImage.height);
        if (!isIOSWebKit) {
          body.removeChild(sizingImage);
        }
      };
      sizingImage.src = image.src;
      if (!isIOSWebKit) {
        sizingImage.style.cssText = "left:0;max-height:none!important;max-width:none!important;min-height:0!important;min-width:0!important;opacity:0;image-orientation:0deg;position:absolute;top:0;z-index:-1;";
        body.appendChild(sizingImage);
      }
    }
  }, {
    key: "stop",
    value: function stop() {
      var image = this.image;
      image.onload = null;
      image.onerror = null;
      image.parentNode.removeChild(image);
      this.image = null;
    }
  }, {
    key: "build",
    value: function build() {
      if (!this.sized || this.ready) {
        return;
      }
      var element = this.element, options = this.options, image = this.image;
      var container = element.parentNode;
      var template2 = document.createElement("div");
      template2.innerHTML = TEMPLATE;
      var cropper2 = template2.querySelector(".".concat(NAMESPACE, "-container"));
      var canvas = cropper2.querySelector(".".concat(NAMESPACE, "-canvas"));
      var dragBox = cropper2.querySelector(".".concat(NAMESPACE, "-drag-box"));
      var cropBox = cropper2.querySelector(".".concat(NAMESPACE, "-crop-box"));
      var face = cropBox.querySelector(".".concat(NAMESPACE, "-face"));
      this.container = container;
      this.cropper = cropper2;
      this.canvas = canvas;
      this.dragBox = dragBox;
      this.cropBox = cropBox;
      this.viewBox = cropper2.querySelector(".".concat(NAMESPACE, "-view-box"));
      this.face = face;
      canvas.appendChild(image);
      addClass(element, CLASS_HIDDEN);
      container.insertBefore(cropper2, element.nextSibling);
      removeClass(image, CLASS_HIDE);
      this.initPreview();
      this.bind();
      options.initialAspectRatio = Math.max(0, options.initialAspectRatio) || NaN;
      options.aspectRatio = Math.max(0, options.aspectRatio) || NaN;
      options.viewMode = Math.max(0, Math.min(3, Math.round(options.viewMode))) || 0;
      addClass(cropBox, CLASS_HIDDEN);
      if (!options.guides) {
        addClass(cropBox.getElementsByClassName("".concat(NAMESPACE, "-dashed")), CLASS_HIDDEN);
      }
      if (!options.center) {
        addClass(cropBox.getElementsByClassName("".concat(NAMESPACE, "-center")), CLASS_HIDDEN);
      }
      if (options.background) {
        addClass(cropper2, "".concat(NAMESPACE, "-bg"));
      }
      if (!options.highlight) {
        addClass(face, CLASS_INVISIBLE);
      }
      if (options.cropBoxMovable) {
        addClass(face, CLASS_MOVE);
        setData(face, DATA_ACTION, ACTION_ALL);
      }
      if (!options.cropBoxResizable) {
        addClass(cropBox.getElementsByClassName("".concat(NAMESPACE, "-line")), CLASS_HIDDEN);
        addClass(cropBox.getElementsByClassName("".concat(NAMESPACE, "-point")), CLASS_HIDDEN);
      }
      this.render();
      this.ready = true;
      this.setDragMode(options.dragMode);
      if (options.autoCrop) {
        this.crop();
      }
      this.setData(options.data);
      if (isFunction(options.ready)) {
        addListener(element, EVENT_READY, options.ready, {
          once: true
        });
      }
      dispatchEvent(element, EVENT_READY);
    }
  }, {
    key: "unbuild",
    value: function unbuild() {
      if (!this.ready) {
        return;
      }
      this.ready = false;
      this.unbind();
      this.resetPreview();
      var parentNode = this.cropper.parentNode;
      if (parentNode) {
        parentNode.removeChild(this.cropper);
      }
      removeClass(this.element, CLASS_HIDDEN);
    }
  }, {
    key: "uncreate",
    value: function uncreate() {
      if (this.ready) {
        this.unbuild();
        this.ready = false;
        this.cropped = false;
      } else if (this.sizing) {
        this.sizingImage.onload = null;
        this.sizing = false;
        this.sized = false;
      } else if (this.reloading) {
        this.xhr.onabort = null;
        this.xhr.abort();
      } else if (this.image) {
        this.stop();
      }
    }
    /**
     * Create a new Cropper instance.
     * @param {Element} element - The target image or canvas element to crop.
     * @param {Object} [options={}] - The configuration options.
     * @returns {Cropper} A new Cropper instance.
     */
  }], [{
    key: "create",
    value: function create(element, options) {
      return new Cropper2(element, options);
    }
    /**
     * Change the default options.
     * @param {Object} options - The new default options.
     */
  }, {
    key: "setDefaults",
    value: function setDefaults(options) {
      assign(DEFAULTS, isPlainObject(options) && options);
    }
    /**
     * Get the no conflict cropper class.
     * @returns {Cropper} The cropper class.
     */
  }, {
    key: "noConflict",
    value: function noConflict() {
      window.Cropper = AnotherCropper;
      return Cropper2;
    }
  }]);
}();
assign(Cropper.prototype, render, preview, events, handlers, change, methods);
const cropper = "";
const _hoisted_1$i = {
  key: 0,
  class: "image-editor-modal"
};
const _hoisted_2$f = { class: "modal-content" };
const _hoisted_3$d = { class: "modal-body" };
const _hoisted_4$8 = { class: "editor-container" };
const _hoisted_5$7 = ["src"];
const _hoisted_6$7 = { class: "modal-footer" };
const _hoisted_7$7 = { class: "tools" };
const _hoisted_8$6 = { class: "actions" };
const _hoisted_9$6 = ["disabled"];
const _sfc_main$l = /* @__PURE__ */ defineComponent({
  __name: "ImageEditorModal",
  props: {
    visible: { type: Boolean },
    src: {},
    uploadOptions: {}
  },
  emits: ["close", "save"],
  setup(__props, { emit: __emit }) {
    const props = __props;
    const emit = __emit;
    const imageRef = ref(null);
    const cropper2 = ref(null);
    const saving = ref(false);
    watch(() => props.visible, async (newVal) => {
      if (newVal) {
        await nextTick();
        initCropper();
      } else {
        destroyCropper();
      }
    }, { immediate: true });
    onMounted(() => {
      if (props.visible) {
        nextTick(() => {
          initCropper();
        });
      }
    });
    const initCropper = () => {
      if (imageRef.value && !cropper2.value) {
        if (!imageRef.value.complete) {
          imageRef.value.addEventListener("load", initCropper, { once: true });
          return;
        }
        cropper2.value = new Cropper(imageRef.value, {
          viewMode: 1,
          dragMode: "move",
          autoCropArea: 1,
          restore: false,
          guides: true,
          center: true,
          highlight: false,
          cropBoxMovable: true,
          cropBoxResizable: true,
          toggleDragModeOnDblclick: false
        });
      }
    };
    const destroyCropper = () => {
      if (cropper2.value) {
        cropper2.value.destroy();
        cropper2.value = null;
      }
    };
    onUnmounted(() => {
      destroyCropper();
    });
    const rotate2 = (degree) => {
      var _a;
      (_a = cropper2.value) == null ? void 0 : _a.rotate(degree);
    };
    const zoom2 = (ratio) => {
      var _a;
      (_a = cropper2.value) == null ? void 0 : _a.zoom(ratio);
    };
    const reset2 = () => {
      var _a;
      (_a = cropper2.value) == null ? void 0 : _a.reset();
    };
    const close = () => {
      emit("close");
    };
    const save = async () => {
      if (!cropper2.value)
        return;
      saving.value = true;
      try {
        const canvas = cropper2.value.getCroppedCanvas({
          maxWidth: 2048,
          maxHeight: 2048,
          imageSmoothingEnabled: true,
          imageSmoothingQuality: "high"
        });
        const newWidth = canvas.width;
        const newHeight = canvas.height;
        canvas.toBlob(async (blob) => {
          var _a;
          if (!blob) {
            saving.value = false;
            return;
          }
          if ((_a = props.uploadOptions) == null ? void 0 : _a.uploadHandler) {
            const file = new File([blob], "cropped-image.png", { type: "image/png" });
            try {
              const { uploadEditorImage: uploadEditorImage2 } = await Promise.resolve().then(() => imageUpload);
              const result = await uploadEditorImage2(file, {
                uploadHandler: props.uploadOptions.uploadHandler,
                uploadApi: props.uploadOptions.uploadApi,
                uploadPath: props.uploadOptions.uploadPath
              });
              emit("save", { src: result.url, asset: result.asset, width: newWidth, height: newHeight });
            } catch (error) {
              console.error("Failed to upload cropped image", error);
              const url = URL.createObjectURL(blob);
              emit("save", { src: url, width: newWidth, height: newHeight });
            }
          } else {
            const url = URL.createObjectURL(blob);
            emit("save", { src: url, width: newWidth, height: newHeight });
          }
          saving.value = false;
          close();
        }, "image/png");
      } catch (error) {
        console.error("Failed to crop image", error);
        saving.value = false;
      }
    };
    return (_ctx, _cache) => {
      return __props.visible ? (openBlock(), createElementBlock("div", _hoisted_1$i, [
        createElementVNode("div", {
          class: "modal-overlay",
          onClick: close
        }),
        createElementVNode("div", _hoisted_2$f, [
          createElementVNode("div", { class: "modal-header" }, [
            _cache[4] || (_cache[4] = createElementVNode("h3", null, "图片编辑", -1)),
            createElementVNode("button", {
              type: "button",
              class: "close-btn",
              onClick: close
            }, "×")
          ]),
          createElementVNode("div", _hoisted_3$d, [
            createElementVNode("div", _hoisted_4$8, [
              createElementVNode("img", {
                ref_key: "imageRef",
                ref: imageRef,
                src: __props.src,
                alt: "Editor Image",
                class: "editor-image",
                crossorigin: "anonymous"
              }, null, 8, _hoisted_5$7)
            ])
          ]),
          createElementVNode("div", _hoisted_6$7, [
            createElementVNode("div", _hoisted_7$7, [
              createElementVNode("button", {
                type: "button",
                class: "tool-btn",
                onClick: _cache[0] || (_cache[0] = ($event) => rotate2(-90))
              }, "↺ 左转"),
              createElementVNode("button", {
                type: "button",
                class: "tool-btn",
                onClick: _cache[1] || (_cache[1] = ($event) => rotate2(90))
              }, "↻ 右转"),
              createElementVNode("button", {
                type: "button",
                class: "tool-btn",
                onClick: _cache[2] || (_cache[2] = ($event) => zoom2(0.1))
              }, "+ 放大"),
              createElementVNode("button", {
                type: "button",
                class: "tool-btn",
                onClick: _cache[3] || (_cache[3] = ($event) => zoom2(-0.1))
              }, "- 缩小"),
              createElementVNode("button", {
                type: "button",
                class: "tool-btn",
                onClick: reset2
              }, "⟲ 重置")
            ]),
            createElementVNode("div", _hoisted_8$6, [
              createElementVNode("button", {
                type: "button",
                class: "btn btn-secondary",
                onClick: close
              }, "取消"),
              createElementVNode("button", {
                type: "button",
                class: "btn btn-primary",
                onClick: save,
                disabled: saving.value
              }, toDisplayString(saving.value ? "保存中..." : "保存修改"), 9, _hoisted_9$6)
            ])
          ])
        ])
      ])) : createCommentVNode("", true);
    };
  }
});
const ImageEditorModal_vue_vue_type_style_index_0_scoped_d085b938_lang = "";
const ImageEditorModal = /* @__PURE__ */ _export_sfc(_sfc_main$l, [["__scopeId", "data-v-d085b938"]]);
const ImageBlockNode_vue_vue_type_style_index_0_scoped_6c23d6a5_lang = "";
const _hoisted_1$h = {
  key: 0,
  class: "placeholder-box",
  contenteditable: "false"
};
const _hoisted_2$e = { class: "actions" };
const _hoisted_3$c = { class: "btn btn-primary" };
const _hoisted_4$7 = ["src"];
const _hoisted_5$6 = ["onPointerdown", "onClick"];
const _hoisted_6$6 = { class: "image-blank-label" };
const _hoisted_7$6 = ["onClick"];
const _hoisted_8$5 = ["onPointerdown"];
const _hoisted_9$5 = {
  key: 5,
  class: "status-overlay"
};
const _hoisted_10$5 = {
  key: 6,
  class: "status-overlay error"
};
const _hoisted_11$5 = { class: "error-actions" };
const _hoisted_12$5 = { class: "btn btn-primary" };
const _hoisted_13$4 = {
  key: 2,
  class: "caption-container",
  contenteditable: "false"
};
const _hoisted_14$4 = ["value"];
const _hoisted_15$4 = { class: "menu-inner" };
const _hoisted_16$3 = {
  class: "size-mode-tabs",
  role: "tablist"
};
const _hoisted_17$3 = ["aria-selected"];
const _hoisted_18$3 = ["aria-selected"];
const _hoisted_19$3 = { class: "size-inputs" };
const _hoisted_20$3 = ["value"];
const _hoisted_21$3 = ["value"];
const _hoisted_22$2 = { class: "size-inputs" };
const _hoisted_23$2 = ["value"];
const _hoisted_24$2 = ["disabled", "title"];
const MIN_BLANK_WIDTH_PX = 32;
const MIN_BLANK_HEIGHT_PX = 24;
const _sfc_main$k = {
  __name: "ImageBlockNode",
  props: nodeViewProps,
  setup(__props) {
    const props = __props;
    const imageElement = ref(null);
    const toolbarRef = ref(null);
    const toolbarStyles = ref({ visibility: "hidden" });
    const blankMode = ref(false);
    const selectedBlankId = ref(null);
    const blankResizeHandles = ["nw", "sw", "se"];
    const blankInteraction = ref(null);
    const blankRegions = computed(() => normalizeImageBlankRegions(props.node.attrs.blanks));
    const getImageRect = () => {
      var _a, _b;
      return ((_b = (_a = imageElement.value) == null ? void 0 : _a.getBoundingClientRect) == null ? void 0 : _b.call(_a)) || null;
    };
    const clamp = (value, min, max) => Math.min(max, Math.max(min, value));
    const updateBlankRegions = (regions) => {
      props.updateAttributes({ blanks: normalizeImageBlankRegions(regions) });
    };
    const toggleBlankMode = () => {
      if (sizeMode.value !== "fixed")
        return;
      blankMode.value = !blankMode.value;
      if (!blankMode.value)
        selectedBlankId.value = null;
    };
    const selectBlank = (id) => {
      selectedBlankId.value = id;
    };
    const clearBlankSelection = () => {
      if (blankInteraction.value)
        return;
      selectedBlankId.value = null;
    };
    const handleBlankSelectionPointerDown = (event) => {
      if (!selectedBlankId.value)
        return;
      const target = event.target;
      if (target instanceof Element && target.closest(".image-blank-region"))
        return;
      clearBlankSelection();
    };
    const imageBlankStyle = (blank) => ({
      left: `${blank.x}%`,
      top: `${blank.y}%`,
      width: `${blank.width}%`,
      height: `${blank.height}%`
    });
    const handleImageClick = (event) => {
      if (!blankMode.value || sizeMode.value !== "fixed" || !imageElement.value)
        return;
      event.preventDefault();
      event.stopPropagation();
      const rect = getImageRect();
      if (!(rect == null ? void 0 : rect.width) || !rect.height)
        return;
      const width = Math.min(80, rect.width);
      const height = Math.min(40, rect.height);
      const x = clamp(event.clientX - rect.left - width / 2, 0, rect.width - width) / rect.width * 100;
      const y2 = clamp(event.clientY - rect.top - height / 2, 0, rect.height - height) / rect.height * 100;
      const order = nextImageBlankOrder(props.node.attrs.blanks);
      const id = generateImageBlankKey();
      const blank = {
        _type: "imageBlank",
        _key: id,
        id,
        order,
        x,
        y: y2,
        width: width / rect.width * 100,
        height: height / rect.height * 100,
        answer: "",
        acceptedAnswers: []
      };
      updateBlankRegions([...blankRegions.value, blank]);
      selectedBlankId.value = id;
      blankMode.value = false;
    };
    const removeImageBlank = (id) => {
      updateBlankRegions(blankRegions.value.filter((blank) => blank.id !== id));
      if (selectedBlankId.value === id)
        selectedBlankId.value = null;
    };
    const startBlankMove = (event, blank) => {
      selectedBlankId.value = blank.id;
      const rect = getImageRect();
      if (!(rect == null ? void 0 : rect.width) || !rect.height)
        return;
      blankInteraction.value = {
        type: "move",
        pointerId: event.pointerId,
        id: blank.id,
        startX: event.clientX,
        startY: event.clientY,
        origin: { x: blank.x, y: blank.y, width: blank.width, height: blank.height },
        imageWidth: rect.width,
        imageHeight: rect.height
      };
      window.addEventListener("pointermove", moveBlankInteraction);
      window.addEventListener("pointerup", stopBlankInteraction);
      window.addEventListener("pointercancel", stopBlankInteraction);
    };
    const startBlankResize = (event, blank, handle) => {
      selectedBlankId.value = blank.id;
      const rect = getImageRect();
      if (!(rect == null ? void 0 : rect.width) || !rect.height)
        return;
      blankInteraction.value = {
        type: "resize",
        handle,
        pointerId: event.pointerId,
        id: blank.id,
        startX: event.clientX,
        startY: event.clientY,
        origin: { x: blank.x, y: blank.y, width: blank.width, height: blank.height },
        imageWidth: rect.width,
        imageHeight: rect.height
      };
      window.addEventListener("pointermove", moveBlankInteraction);
      window.addEventListener("pointerup", stopBlankInteraction);
      window.addEventListener("pointercancel", stopBlankInteraction);
    };
    const moveBlankInteraction = (event) => {
      const interaction = blankInteraction.value;
      if (!interaction || interaction.pointerId !== event.pointerId)
        return;
      const dx = (event.clientX - interaction.startX) / interaction.imageWidth * 100;
      const dy = (event.clientY - interaction.startY) / interaction.imageHeight * 100;
      const minWidth = MIN_BLANK_WIDTH_PX / interaction.imageWidth * 100;
      const minHeight = MIN_BLANK_HEIGHT_PX / interaction.imageHeight * 100;
      const origin = interaction.origin;
      let next = { ...origin };
      if (interaction.type === "move") {
        next.x = clamp(origin.x + dx, 0, 100 - origin.width);
        next.y = clamp(origin.y + dy, 0, 100 - origin.height);
      } else {
        const handle = interaction.handle;
        if (handle.includes("w")) {
          const nextX = clamp(origin.x + dx, 0, origin.x + origin.width - minWidth);
          next.x = nextX;
          next.width = origin.width + origin.x - nextX;
        } else {
          next.width = clamp(origin.width + dx, minWidth, 100 - origin.x);
        }
        if (handle.includes("n")) {
          const nextY = clamp(origin.y + dy, 0, origin.y + origin.height - minHeight);
          next.y = nextY;
          next.height = origin.height + origin.y - nextY;
        } else {
          next.height = clamp(origin.height + dy, minHeight, 100 - origin.y);
        }
      }
      updateBlankRegions(blankRegions.value.map((blank) => blank.id === interaction.id ? { ...blank, ...next } : blank));
    };
    const stopBlankInteraction = (event) => {
      var _a;
      if (event && ((_a = blankInteraction.value) == null ? void 0 : _a.pointerId) !== event.pointerId)
        return;
      blankInteraction.value = null;
      window.removeEventListener("pointermove", moveBlankInteraction);
      window.removeEventListener("pointerup", stopBlankInteraction);
      window.removeEventListener("pointercancel", stopBlankInteraction);
    };
    const handleBlankModeKeydown = (event) => {
      if (event.key !== "Escape" || !blankMode.value)
        return;
      blankMode.value = false;
      selectedBlankId.value = null;
    };
    const hasExplicitSize = (value) => {
      return value !== null && value !== void 0 && value !== "" && value !== "auto";
    };
    const toNumericSize = (value) => {
      if (typeof value === "number" && Number.isFinite(value))
        return value;
      if (typeof value !== "string")
        return null;
      const trimmed = value.trim();
      if (/^\d+(\.\d+)?$/.test(trimmed))
        return Number(trimmed);
      if (/^\d+(\.\d+)?px$/.test(trimmed))
        return Number(trimmed.slice(0, -2));
      return null;
    };
    const roundSize = (value) => Math.round(value * 100) / 100;
    const getNaturalImageSize = () => {
      var _a, _b;
      const naturalWidth = toNumericSize(actualWidth.value) || ((_a = imageElement.value) == null ? void 0 : _a.naturalWidth) || null;
      const naturalHeight = toNumericSize(actualHeight.value) || ((_b = imageElement.value) == null ? void 0 : _b.naturalHeight) || null;
      if (!naturalWidth || !naturalHeight)
        return null;
      return { width: naturalWidth, height: naturalHeight };
    };
    const sizeMode = computed(
      () => hasExplicitSize(props.node.attrs.width) || hasExplicitSize(props.node.attrs.height) ? "fixed" : "auto"
    );
    const computedWidth = computed(() => {
      const width = props.node.attrs.width;
      if (width && width !== "auto") {
        return typeof width === "number" ? `${width}px` : width;
      }
      return "auto";
    });
    const computedHeight = computed(() => {
      const height = props.node.attrs.height;
      if (height && height !== "auto") {
        return typeof height === "number" ? `${height}px` : height;
      }
      return "auto";
    });
    const computedDisplay = computed(() => sizeMode.value === "auto" ? "inline-block" : "block");
    const containerStyles = computed(() => {
      if (sizeMode.value === "auto")
        return {};
      const width = props.node.attrs.width;
      if (props.node.attrs.display === "block" && (!width || width === "100%")) {
        return { width: "100%" };
      }
      return {};
    });
    const setSizeMode = (mode) => {
      if (mode === sizeMode.value)
        return;
      if (mode === "auto") {
        if (blankMode.value) {
          blankMode.value = false;
          selectedBlankId.value = null;
        }
        props.updateAttributes({ width: "auto", height: "auto" });
        nextTick(scheduleToolbarPosition);
        return;
      }
      setFixedSizeFromRendered();
    };
    const setFixedSizeFromRendered = () => {
      const naturalSize = getNaturalImageSize();
      const width = renderedWidth.value || (naturalSize == null ? void 0 : naturalSize.width) || null;
      if (!width)
        return;
      let height = renderedHeight.value;
      if (!height && naturalSize) {
        height = roundSize(width / naturalSize.width * naturalSize.height);
      }
      props.updateAttributes({
        width: roundSize(width),
        height: height ? roundSize(height) : "auto"
      });
      nextTick(scheduleToolbarPosition);
    };
    const actualWidth = ref("auto");
    const actualHeight = ref("auto");
    const renderedWidth = ref(0);
    const renderedHeight = ref(0);
    let resizeObserver = null;
    let toolbarFrame = 0;
    let pendingAutoScale = false;
    const scheduleToolbarPosition = () => {
      if (toolbarFrame) {
        cancelAnimationFrame(toolbarFrame);
      }
      toolbarFrame = requestAnimationFrame(() => {
        toolbarFrame = 0;
        updateToolbarPosition();
      });
    };
    const updateToolbarPosition = () => {
      var _a;
      const toolbarEl = toolbarRef.value;
      const imageEl = imageElement.value;
      if (!toolbarEl || !imageEl || !props.selected || props.node.attrs.status !== "success") {
        toolbarStyles.value = { visibility: "hidden" };
        return;
      }
      const toolbarRect = toolbarEl.getBoundingClientRect();
      const imageRect = imageEl.getBoundingClientRect();
      const viewportWidth = window.innerWidth || document.documentElement.clientWidth;
      const viewportHeight = window.innerHeight || document.documentElement.clientHeight;
      const editorRect = (_a = imageEl.closest(".ProseMirror")) == null ? void 0 : _a.getBoundingClientRect();
      const margin = 8;
      if (!toolbarRect.width || !toolbarRect.height || !imageRect.width || !imageRect.height) {
        toolbarStyles.value = { visibility: "hidden" };
        return;
      }
      const minLeft = editorRect ? Math.max(margin, editorRect.left + margin) : margin;
      const maxRight = editorRect ? Math.min(viewportWidth - margin, editorRect.right - margin) : viewportWidth - margin;
      const availableWidth = Math.max(160, maxRight - minLeft);
      const toolbarWidth = Math.min(toolbarRect.width, availableWidth);
      let left = imageRect.left + imageRect.width / 2 - toolbarRect.width / 2;
      left = Math.min(Math.max(left, minLeft), Math.max(minLeft, maxRight - toolbarWidth));
      const topAbove = imageRect.top - toolbarRect.height - margin;
      const topBelow = imageRect.bottom + margin;
      let top = topAbove;
      if (topAbove < margin && topBelow + toolbarRect.height <= viewportHeight - margin) {
        top = topBelow;
      } else if (topAbove < margin) {
        top = Math.min(Math.max(imageRect.top + margin, margin), viewportHeight - toolbarRect.height - margin);
      }
      toolbarStyles.value = {
        visibility: "visible",
        left: `${Math.round(left)}px`,
        top: `${Math.round(top)}px`,
        maxWidth: `${Math.round(availableWidth)}px`
      };
    };
    const setupImageResizeObserver = () => {
      if (resizeObserver) {
        resizeObserver.disconnect();
        resizeObserver = null;
      }
      if (!imageElement.value)
        return;
      resizeObserver = new ResizeObserver((entries) => {
        for (let entry of entries) {
          renderedWidth.value = roundSize(entry.contentRect.width);
          renderedHeight.value = roundSize(entry.contentRect.height);
        }
        scheduleToolbarPosition();
      });
      resizeObserver.observe(imageElement.value);
    };
    const applyLargeImageDefaultScale = () => {
      if (!pendingAutoScale)
        return;
      if (props.node.attrs.status !== "success" || !props.node.attrs.src)
        return;
      if (hasExplicitSize(props.node.attrs.width) || hasExplicitSize(props.node.attrs.height)) {
        pendingAutoScale = false;
        return;
      }
      const naturalSize = getNaturalImageSize();
      if (!naturalSize)
        return;
      pendingAutoScale = false;
      if (naturalSize.width < 1e3 && naturalSize.height < 1e3)
        return;
      props.updateAttributes({
        width: roundSize(naturalSize.width / 10),
        height: roundSize(naturalSize.height / 10)
      });
    };
    onMounted(() => {
      setupImageResizeObserver();
      window.addEventListener("keydown", handleBlankModeKeydown);
      window.addEventListener("pointerdown", handleBlankSelectionPointerDown);
      window.addEventListener("resize", scheduleToolbarPosition);
      window.addEventListener("scroll", scheduleToolbarPosition, true);
      nextTick(scheduleToolbarPosition);
    });
    watch(
      () => props.node.attrs.status,
      (next, prev) => {
        if (next !== "success" || !prev || prev === "success")
          return;
        pendingAutoScale = true;
        nextTick(applyLargeImageDefaultScale);
      }
    );
    onUnmounted(() => {
      if (resizeObserver) {
        resizeObserver.disconnect();
      }
      if (toolbarFrame) {
        cancelAnimationFrame(toolbarFrame);
      }
      window.removeEventListener("resize", scheduleToolbarPosition);
      window.removeEventListener("scroll", scheduleToolbarPosition, true);
      window.removeEventListener("keydown", handleBlankModeKeydown);
      window.removeEventListener("pointerdown", handleBlankSelectionPointerDown);
      stopBlankInteraction();
      document.removeEventListener("mousemove", onMouseMove);
      document.removeEventListener("mouseup", onMouseUp);
    });
    const displayWidth = computed(() => {
      const attrWidth = props.node.attrs.width;
      if (hasExplicitSize(attrWidth)) {
        const numericWidth = toNumericSize(attrWidth);
        return numericWidth !== null ? roundSize(numericWidth) : attrWidth;
      }
      const attrHeight = toNumericSize(props.node.attrs.height);
      const naturalSize = getNaturalImageSize();
      if (attrHeight !== null && naturalSize) {
        return roundSize(attrHeight / naturalSize.height * naturalSize.width);
      }
      return renderedWidth.value || actualWidth.value;
    });
    const displayHeight = computed(() => {
      const attrHeight = props.node.attrs.height;
      if (hasExplicitSize(attrHeight)) {
        const numericHeight = toNumericSize(attrHeight);
        return numericHeight !== null ? roundSize(numericHeight) : attrHeight;
      }
      const attrWidth = toNumericSize(props.node.attrs.width);
      const naturalSize = getNaturalImageSize();
      if (attrWidth !== null && naturalSize) {
        return roundSize(attrWidth / naturalSize.width * naturalSize.height);
      }
      return renderedHeight.value || actualHeight.value;
    });
    const currentScalePercent = computed(() => {
      const naturalSize = getNaturalImageSize();
      if (!naturalSize)
        return null;
      const attrWidth = toNumericSize(props.node.attrs.width);
      if (attrWidth !== null) {
        return attrWidth / naturalSize.width * 100;
      }
      const attrHeight = toNumericSize(props.node.attrs.height);
      if (attrHeight !== null) {
        return attrHeight / naturalSize.height * 100;
      }
      if (renderedWidth.value) {
        return renderedWidth.value / naturalSize.width * 100;
      }
      return 100;
    });
    const displayScale = computed(() => {
      const scale2 = currentScalePercent.value;
      return scale2 === null ? "" : roundSize(scale2);
    });
    const onImageLoad = (e2) => {
      if (e2.target) {
        actualWidth.value = e2.target.naturalWidth;
        actualHeight.value = e2.target.naturalHeight;
        applyLargeImageDefaultScale();
        scheduleToolbarPosition();
      }
    };
    const updateSize = (dim, value) => {
      const trimmedValue = String(value ?? "").trim();
      let parsedValue = trimmedValue;
      if (trimmedValue && trimmedValue !== "auto" && !isNaN(Number(trimmedValue))) {
        parsedValue = Number(trimmedValue);
      }
      if (!trimmedValue)
        parsedValue = "auto";
      props.updateAttributes({ [dim]: parsedValue });
      nextTick(scheduleToolbarPosition);
    };
    const updateScale = (value) => {
      const scale2 = Number(String(value ?? "").replace("%", "").trim());
      const naturalSize = getNaturalImageSize();
      if (!Number.isFinite(scale2) || scale2 <= 0 || !naturalSize)
        return;
      props.updateAttributes({
        width: roundSize(naturalSize.width * scale2 / 100),
        height: roundSize(naturalSize.height * scale2 / 100)
      });
      nextTick(scheduleToolbarPosition);
    };
    const showEditor = ref(false);
    const openImageEditor = () => {
      if (props.node.attrs.status === "success") {
        showEditor.value = true;
      }
    };
    const onEditorSave = (data) => {
      const scale2 = currentScalePercent.value ?? 100;
      const newWidth = data.width ? roundSize(data.width * scale2 / 100) : displayWidth.value;
      const newHeight = data.height ? roundSize(data.height * scale2 / 100) : displayHeight.value;
      props.updateAttributes({
        src: data.src,
        asset: data.asset || props.node.attrs.asset,
        width: newWidth,
        height: newHeight
      });
      nextTick(scheduleToolbarPosition);
    };
    const updateMeta = (key, value) => {
      props.updateAttributes({ [key]: value });
      nextTick(scheduleToolbarPosition);
    };
    let startX = 0;
    let startWidth = 0;
    let currentHandle = "";
    const onMouseMove = (e2) => {
      if (!startWidth)
        return;
      let dx = e2.clientX - startX;
      if (currentHandle === "tl" || currentHandle === "bl") {
        dx = -dx;
      }
      const newWidth = Math.max(50, startWidth + dx);
      const naturalSize = getNaturalImageSize();
      const nextAttrs = { width: newWidth };
      if (naturalSize) {
        nextAttrs.height = roundSize(newWidth / naturalSize.width * naturalSize.height);
      }
      props.updateAttributes(nextAttrs);
      scheduleToolbarPosition();
    };
    const onMouseUp = () => {
      document.removeEventListener("mousemove", onMouseMove);
      document.removeEventListener("mouseup", onMouseUp);
      startWidth = 0;
      document.body.style.userSelect = "";
      document.body.style.cursor = "";
    };
    const startResize = (e2, handle) => {
      if (!imageElement.value)
        return;
      startX = e2.clientX;
      startWidth = imageElement.value.offsetWidth;
      currentHandle = handle;
      document.addEventListener("mousemove", onMouseMove);
      document.addEventListener("mouseup", onMouseUp);
      document.body.style.userSelect = "none";
      if (handle === "tl" || handle === "br") {
        document.body.style.cursor = "nwse-resize";
      } else {
        document.body.style.cursor = "nesw-resize";
      }
    };
    onUnmounted(() => {
      if (resizeObserver) {
        resizeObserver.disconnect();
      }
      if (toolbarFrame) {
        cancelAnimationFrame(toolbarFrame);
      }
      document.removeEventListener("mousemove", onMouseMove);
      document.removeEventListener("mouseup", onMouseUp);
    });
    watch(imageElement, () => {
      setupImageResizeObserver();
      nextTick(scheduleToolbarPosition);
    });
    watch(
      () => props.selected,
      (selected) => {
        if (!selected) {
          blankMode.value = false;
          selectedBlankId.value = null;
          stopBlankInteraction();
        }
      }
    );
    watch(
      () => [
        props.selected,
        props.node.attrs.status,
        props.node.attrs.src,
        props.node.attrs.width,
        props.node.attrs.height,
        props.node.attrs.display,
        props.node.attrs.alignment
      ],
      () => {
        nextTick(scheduleToolbarPosition);
      },
      { flush: "post" }
    );
    const onFileSelect = async (event) => {
      var _a;
      const file = (_a = event.target.files) == null ? void 0 : _a[0];
      event.target.value = "";
      if (!isImageFile(file) || !props.extension.options.uploadHandler)
        return;
      const localPreview = URL.createObjectURL(file);
      props.updateAttributes({ src: localPreview, status: "uploading" });
      try {
        const result = await uploadEditorImage(file, {
          uploadHandler: props.extension.options.uploadHandler,
          uploadApi: props.extension.options.uploadApi,
          uploadPath: props.extension.options.uploadPath
        });
        props.updateAttributes({
          src: result.url,
          asset: result.asset,
          status: "success"
        });
      } catch (error) {
        props.updateAttributes({ status: "error" });
      } finally {
        URL.revokeObjectURL(localPreview);
      }
    };
    return (_ctx, _cache) => {
      return openBlock(), createBlock(unref(NodeViewWrapper), {
        class: normalizeClass([
          "custom-image-wrapper",
          _ctx.node.attrs.display,
          `align-${_ctx.node.attrs.alignment}`
        ])
      }, {
        default: withCtx(() => [
          createElementVNode("figure", {
            class: normalizeClass({ "is-selected": _ctx.selected })
          }, [
            !_ctx.node.attrs.src && _ctx.node.attrs.status !== "uploading" ? (openBlock(), createElementBlock("div", _hoisted_1$h, [
              _cache[26] || (_cache[26] = createElementVNode("div", { class: "icon" }, "🖼️", -1)),
              _cache[27] || (_cache[27] = createElementVNode("div", { class: "tips" }, "支持点击上传、拖拽图片到编辑器、直接粘贴截图", -1)),
              createElementVNode("div", _hoisted_2$e, [
                createElementVNode("label", _hoisted_3$c, [
                  _cache[25] || (_cache[25] = createTextVNode(" 上传图片 ", -1)),
                  createElementVNode("input", {
                    type: "file",
                    accept: "image/*",
                    onChange: onFileSelect,
                    hidden: ""
                  }, null, 32)
                ])
              ])
            ])) : (openBlock(), createElementBlock("div", {
              key: 1,
              class: normalizeClass(["media-container", [_ctx.node.attrs.status, { "is-blank-mode": blankMode.value }]]),
              style: normalizeStyle(containerStyles.value),
              contenteditable: "false",
              onClick: clearBlankSelection
            }, [
              createElementVNode("img", {
                src: _ctx.node.attrs.src,
                style: normalizeStyle({ width: computedWidth.value, height: computedHeight.value, display: computedDisplay.value }),
                class: "main-img",
                ref_key: "imageElement",
                ref: imageElement,
                onClick: handleImageClick,
                onDblclick: openImageEditor,
                onLoad: onImageLoad
              }, null, 44, _hoisted_4$7),
              blankRegions.value.length ? (openBlock(), createElementBlock("div", {
                key: 0,
                class: normalizeClass(["image-blank-layer", { "is-drawing": blankMode.value }])
              }, [
                (openBlock(true), createElementBlock(Fragment$1, null, renderList(blankRegions.value, (blank) => {
                  return openBlock(), createElementBlock("div", {
                    key: blank._key,
                    class: normalizeClass(["image-blank-region", { "is-selected": selectedBlankId.value === blank.id }]),
                    style: normalizeStyle(imageBlankStyle(blank)),
                    onPointerdown: withModifiers(($event) => startBlankMove($event, blank), ["stop", "prevent"]),
                    onClick: withModifiers(($event) => selectBlank(blank.id), ["stop"])
                  }, [
                    createElementVNode("span", _hoisted_6$6, toDisplayString(unref(imageBlankAnswerLabel)(blank)), 1),
                    createElementVNode("button", {
                      type: "button",
                      class: "image-blank-delete",
                      title: "删除挖空",
                      "aria-label": "删除挖空",
                      onPointerdown: _cache[0] || (_cache[0] = withModifiers(() => {
                      }, ["stop"])),
                      onClick: withModifiers(($event) => removeImageBlank(blank.id), ["stop", "prevent"])
                    }, "×", 40, _hoisted_7$6),
                    (openBlock(), createElementBlock(Fragment$1, null, renderList(blankResizeHandles, (handle) => {
                      return createElementVNode("span", {
                        key: handle,
                        class: normalizeClass(["image-blank-handle", `is-${handle}`]),
                        onPointerdown: withModifiers(($event) => startBlankResize($event, blank, handle), ["stop", "prevent"])
                      }, null, 42, _hoisted_8$5);
                    }), 64))
                  ], 46, _hoisted_5$6);
                }), 128))
              ], 2)) : createCommentVNode("", true),
              _ctx.selected && _ctx.node.attrs.status === "success" ? (openBlock(), createElementBlock("div", {
                key: 1,
                class: "image-resizer resizer-tl",
                onMousedown: _cache[1] || (_cache[1] = withModifiers(($event) => startResize($event, "tl"), ["prevent"]))
              }, null, 32)) : createCommentVNode("", true),
              _ctx.selected && _ctx.node.attrs.status === "success" ? (openBlock(), createElementBlock("div", {
                key: 2,
                class: "image-resizer resizer-tr",
                onMousedown: _cache[2] || (_cache[2] = withModifiers(($event) => startResize($event, "tr"), ["prevent"]))
              }, null, 32)) : createCommentVNode("", true),
              _ctx.selected && _ctx.node.attrs.status === "success" ? (openBlock(), createElementBlock("div", {
                key: 3,
                class: "image-resizer resizer-bl",
                onMousedown: _cache[3] || (_cache[3] = withModifiers(($event) => startResize($event, "bl"), ["prevent"]))
              }, null, 32)) : createCommentVNode("", true),
              _ctx.selected && _ctx.node.attrs.status === "success" ? (openBlock(), createElementBlock("div", {
                key: 4,
                class: "image-resizer resizer-br",
                onMousedown: _cache[4] || (_cache[4] = withModifiers(($event) => startResize($event, "br"), ["prevent"]))
              }, null, 32)) : createCommentVNode("", true),
              _ctx.node.attrs.status === "uploading" ? (openBlock(), createElementBlock("div", _hoisted_9$5, [..._cache[28] || (_cache[28] = [
                createElementVNode("div", { class: "loader" }, null, -1),
                createElementVNode("span", null, "正在同步至云端...", -1)
              ])])) : createCommentVNode("", true),
              _ctx.node.attrs.status === "error" ? (openBlock(), createElementBlock("div", _hoisted_10$5, [
                _cache[30] || (_cache[30] = createElementVNode("p", null, "⚠️ 上传失败", -1)),
                createElementVNode("div", _hoisted_11$5, [
                  createElementVNode("button", {
                    type: "button",
                    onClick: _cache[5] || (_cache[5] = (...args) => _ctx.deleteNode && _ctx.deleteNode(...args)),
                    class: "btn btn-danger"
                  }, "删除"),
                  createElementVNode("label", _hoisted_12$5, [
                    _cache[29] || (_cache[29] = createTextVNode("重试 ", -1)),
                    createElementVNode("input", {
                      type: "file",
                      onChange: onFileSelect,
                      hidden: ""
                    }, null, 32)
                  ])
                ])
              ])) : createCommentVNode("", true)
            ], 6)),
            _ctx.node.attrs.status === "success" && (_ctx.node.attrs.caption || _ctx.selected) ? (openBlock(), createElementBlock("div", _hoisted_13$4, [
              createElementVNode("input", {
                type: "text",
                class: "caption-input",
                placeholder: "编辑描述",
                value: _ctx.node.attrs.caption,
                onInput: _cache[6] || (_cache[6] = ($event) => updateMeta("caption", $event.target.value))
              }, null, 40, _hoisted_14$4)
            ])) : createCommentVNode("", true),
            _ctx.node.attrs.status === "success" && _ctx.selected ? (openBlock(), createElementBlock("div", {
              key: 3,
              ref_key: "toolbarRef",
              ref: toolbarRef,
              class: "WXE-format-bubble-menu floating-toolbar",
              style: normalizeStyle(toolbarStyles.value),
              contenteditable: "false"
            }, [
              createElementVNode("div", _hoisted_15$4, [
                createElementVNode("div", _hoisted_16$3, [
                  createElementVNode("button", {
                    type: "button",
                    class: normalizeClass(["size-mode-tab", { "is-active": sizeMode.value === "auto" }]),
                    role: "tab",
                    "aria-selected": sizeMode.value === "auto",
                    title: "按图片原始尺寸显示（最大不超过容器宽度）",
                    onClick: _cache[7] || (_cache[7] = ($event) => setSizeMode("auto"))
                  }, " 自适应 ", 10, _hoisted_17$3),
                  createElementVNode("button", {
                    type: "button",
                    class: normalizeClass(["size-mode-tab", { "is-active": sizeMode.value === "fixed" }]),
                    role: "tab",
                    "aria-selected": sizeMode.value === "fixed",
                    title: "指定具体像素尺寸，可选择后插入图片框",
                    onClick: _cache[8] || (_cache[8] = ($event) => setSizeMode("fixed"))
                  }, " 具体尺寸 ", 10, _hoisted_18$3)
                ]),
                sizeMode.value === "fixed" ? (openBlock(), createElementBlock(Fragment$1, { key: 0 }, [
                  _cache[33] || (_cache[33] = createElementVNode("div", { class: "divider" }, null, -1)),
                  _cache[34] || (_cache[34] = createElementVNode("span", { class: "menu-label" }, "尺寸", -1)),
                  createElementVNode("div", _hoisted_19$3, [
                    createElementVNode("input", {
                      type: "text",
                      class: "size-input",
                      placeholder: "宽",
                      value: displayWidth.value,
                      onChange: _cache[9] || (_cache[9] = ($event) => updateSize("width", $event.target.value)),
                      onKeydown: _cache[10] || (_cache[10] = withKeys(withModifiers(($event) => updateSize("width", $event.target.value), ["prevent"]), ["enter"]))
                    }, null, 40, _hoisted_20$3),
                    _cache[31] || (_cache[31] = createElementVNode("span", { class: "size-separator" }, "×", -1)),
                    createElementVNode("input", {
                      type: "text",
                      class: "size-input",
                      placeholder: "高",
                      value: displayHeight.value,
                      onChange: _cache[11] || (_cache[11] = ($event) => updateSize("height", $event.target.value)),
                      onKeydown: _cache[12] || (_cache[12] = withKeys(withModifiers(($event) => updateSize("height", $event.target.value), ["prevent"]), ["enter"]))
                    }, null, 40, _hoisted_21$3)
                  ]),
                  _cache[35] || (_cache[35] = createElementVNode("div", { class: "divider" }, null, -1)),
                  _cache[36] || (_cache[36] = createElementVNode("span", { class: "menu-label" }, "比例", -1)),
                  createElementVNode("div", _hoisted_22$2, [
                    createElementVNode("input", {
                      type: "text",
                      class: "size-input scale-input",
                      placeholder: "%",
                      value: displayScale.value,
                      onChange: _cache[13] || (_cache[13] = ($event) => updateScale($event.target.value)),
                      onKeydown: _cache[14] || (_cache[14] = withKeys(withModifiers(($event) => updateScale($event.target.value), ["prevent"]), ["enter"]))
                    }, null, 40, _hoisted_23$2),
                    _cache[32] || (_cache[32] = createElementVNode("span", { class: "size-separator" }, "%", -1))
                  ])
                ], 64)) : createCommentVNode("", true),
                _cache[46] || (_cache[46] = createElementVNode("div", { class: "divider" }, null, -1)),
                _cache[47] || (_cache[47] = createElementVNode("span", { class: "menu-label" }, "显示", -1)),
                createElementVNode("button", {
                  type: "button",
                  onClick: _cache[15] || (_cache[15] = ($event) => updateMeta("display", "block")),
                  class: normalizeClass(["menu-btn", { "is-active": _ctx.node.attrs.display === "block" }])
                }, " 块状 ", 2),
                createElementVNode("button", {
                  type: "button",
                  onClick: _cache[16] || (_cache[16] = ($event) => updateMeta("display", "inline")),
                  class: normalizeClass(["menu-btn", { "is-active": _ctx.node.attrs.display === "inline" }])
                }, " 行内 ", 2),
                _cache[48] || (_cache[48] = createElementVNode("div", { class: "divider" }, null, -1)),
                createElementVNode("button", {
                  type: "button",
                  class: normalizeClass(["menu-btn image-blank-toggle", { "is-active": blankMode.value }]),
                  disabled: sizeMode.value !== "fixed",
                  title: sizeMode.value === "fixed" ? "在图片上绘制挖空区域" : "切换到「具体尺寸」后才能插入图片框",
                  onClick: withModifiers(toggleBlankMode, ["stop"])
                }, [..._cache[37] || (_cache[37] = [
                  createElementVNode("svg", {
                    width: "16",
                    height: "16",
                    viewBox: "0 0 24 24",
                    fill: "none",
                    stroke: "currentColor",
                    "stroke-width": "2"
                  }, [
                    createElementVNode("rect", {
                      x: "4",
                      y: "5",
                      width: "16",
                      height: "14",
                      rx: "1"
                    })
                  ], -1),
                  createElementVNode("span", null, "图片框", -1)
                ])], 10, _hoisted_24$2),
                _ctx.node.attrs.display === "block" ? (openBlock(), createElementBlock(Fragment$1, { key: 1 }, [
                  _cache[41] || (_cache[41] = createElementVNode("div", { class: "divider" }, null, -1)),
                  _cache[42] || (_cache[42] = createElementVNode("span", { class: "menu-label" }, "对齐", -1)),
                  createElementVNode("button", {
                    type: "button",
                    onClick: _cache[17] || (_cache[17] = ($event) => updateMeta("alignment", "left")),
                    class: normalizeClass(["menu-btn", { "is-active": _ctx.node.attrs.alignment === "left" }]),
                    title: "左对齐"
                  }, [..._cache[38] || (_cache[38] = [
                    createElementVNode("svg", {
                      width: "16",
                      height: "16",
                      viewBox: "0 0 24 24",
                      fill: "none",
                      stroke: "currentColor",
                      "stroke-width": "2"
                    }, [
                      createElementVNode("line", {
                        x1: "3",
                        y1: "6",
                        x2: "15",
                        y2: "6"
                      }),
                      createElementVNode("line", {
                        x1: "3",
                        y1: "12",
                        x2: "21",
                        y2: "12"
                      }),
                      createElementVNode("line", {
                        x1: "3",
                        y1: "18",
                        x2: "15",
                        y2: "18"
                      })
                    ], -1)
                  ])], 2),
                  createElementVNode("button", {
                    type: "button",
                    onClick: _cache[18] || (_cache[18] = ($event) => updateMeta("alignment", "center")),
                    class: normalizeClass(["menu-btn", { "is-active": _ctx.node.attrs.alignment === "center" }]),
                    title: "居中对齐"
                  }, [..._cache[39] || (_cache[39] = [
                    createElementVNode("svg", {
                      width: "16",
                      height: "16",
                      viewBox: "0 0 24 24",
                      fill: "none",
                      stroke: "currentColor",
                      "stroke-width": "2"
                    }, [
                      createElementVNode("line", {
                        x1: "6",
                        y1: "6",
                        x2: "18",
                        y2: "6"
                      }),
                      createElementVNode("line", {
                        x1: "3",
                        y1: "12",
                        x2: "21",
                        y2: "12"
                      }),
                      createElementVNode("line", {
                        x1: "6",
                        y1: "18",
                        x2: "18",
                        y2: "18"
                      })
                    ], -1)
                  ])], 2),
                  createElementVNode("button", {
                    type: "button",
                    onClick: _cache[19] || (_cache[19] = ($event) => updateMeta("alignment", "right")),
                    class: normalizeClass(["menu-btn", { "is-active": _ctx.node.attrs.alignment === "right" }]),
                    title: "右对齐"
                  }, [..._cache[40] || (_cache[40] = [
                    createElementVNode("svg", {
                      width: "16",
                      height: "16",
                      viewBox: "0 0 24 24",
                      fill: "none",
                      stroke: "currentColor",
                      "stroke-width": "2"
                    }, [
                      createElementVNode("line", {
                        x1: "9",
                        y1: "6",
                        x2: "21",
                        y2: "6"
                      }),
                      createElementVNode("line", {
                        x1: "3",
                        y1: "12",
                        x2: "21",
                        y2: "12"
                      }),
                      createElementVNode("line", {
                        x1: "9",
                        y1: "18",
                        x2: "21",
                        y2: "18"
                      })
                    ], -1)
                  ])], 2)
                ], 64)) : createCommentVNode("", true),
                _ctx.node.attrs.display === "inline" ? (openBlock(), createElementBlock(Fragment$1, { key: 2 }, [
                  _cache[43] || (_cache[43] = createElementVNode("div", { class: "divider" }, null, -1)),
                  _cache[44] || (_cache[44] = createElementVNode("span", { class: "menu-label" }, "垂直对齐", -1)),
                  createElementVNode("button", {
                    type: "button",
                    onClick: _cache[20] || (_cache[20] = ($event) => updateMeta("verticalAlign", "top")),
                    class: normalizeClass(["menu-btn", { "is-active": _ctx.node.attrs.verticalAlign === "top" }])
                  }, " 顶 ", 2),
                  createElementVNode("button", {
                    type: "button",
                    onClick: _cache[21] || (_cache[21] = ($event) => updateMeta("verticalAlign", "middle")),
                    class: normalizeClass(["menu-btn", { "is-active": _ctx.node.attrs.verticalAlign === "middle" }])
                  }, " 中 ", 2),
                  createElementVNode("button", {
                    type: "button",
                    onClick: _cache[22] || (_cache[22] = ($event) => updateMeta("verticalAlign", "bottom")),
                    class: normalizeClass(["menu-btn", { "is-active": _ctx.node.attrs.verticalAlign === "bottom" }])
                  }, " 底 ", 2)
                ], 64)) : createCommentVNode("", true),
                _cache[49] || (_cache[49] = createElementVNode("div", { class: "divider" }, null, -1)),
                createElementVNode("button", {
                  type: "button",
                  onClick: _cache[23] || (_cache[23] = (...args) => _ctx.deleteNode && _ctx.deleteNode(...args)),
                  class: "menu-btn text-red",
                  title: "删除"
                }, [..._cache[45] || (_cache[45] = [
                  createElementVNode("svg", {
                    width: "16",
                    height: "16",
                    viewBox: "0 0 24 24",
                    fill: "none",
                    stroke: "currentColor",
                    "stroke-width": "2",
                    "stroke-linecap": "round",
                    "stroke-linejoin": "round"
                  }, [
                    createElementVNode("path", { d: "M3 6h18" }),
                    createElementVNode("path", { d: "M19 6v14c0 1-1 2-2 2H7c-1 0-2-1-2-2V6" }),
                    createElementVNode("path", { d: "M8 6V4c0-1 1-2 2-2h4c1 0 2 1 2 2v2" })
                  ], -1)
                ])])
              ])
            ], 4)) : createCommentVNode("", true)
          ], 2),
          showEditor.value ? (openBlock(), createBlock(ImageEditorModal, {
            key: 0,
            visible: showEditor.value,
            src: _ctx.node.attrs.src,
            uploadOptions: _ctx.extension.options,
            onClose: _cache[24] || (_cache[24] = ($event) => showEditor.value = false),
            onSave: onEditorSave
          }, null, 8, ["visible", "src", "uploadOptions"])) : createCommentVNode("", true)
        ]),
        _: 1
      }, 8, ["class"]);
    };
  }
};
const ImageBlockNode = /* @__PURE__ */ _export_sfc(_sfc_main$k, [["__scopeId", "data-v-6c23d6a5"]]);
const imageUploadPluginKey = new PluginKey("imageUpload");
function findImageNodeByUploadId(doc, uploadId) {
  let match = null;
  doc.descendants((node, pos) => {
    if (node.type.name === "image" && node.attrs.uploadId === uploadId) {
      match = { node, pos };
      return false;
    }
    return true;
  });
  return match;
}
function updateImageNodeByUploadId(editor, uploadId, attrs) {
  const match = findImageNodeByUploadId(editor.state.doc, uploadId);
  if (!match)
    return false;
  const tr = editor.state.tr.setNodeMarkup(match.pos, void 0, {
    ...match.node.attrs,
    ...attrs
  });
  editor.view.dispatch(tr);
  return true;
}
function insertImageFromFile(editor, file, options, position) {
  if (!options.uploadHandler)
    return false;
  const uploadId = createImageUploadId();
  const localPreview = URL.createObjectURL(file);
  const selection = editor.state.selection;
  const insertRange = typeof position === "number" ? { from: position, to: position } : position || { from: selection.from, to: selection.to };
  const inserted = editor.chain().focus().insertContentAt(
    insertRange,
    {
      type: "image",
      attrs: createImageAttrs({
        src: localPreview,
        status: "uploading",
        uploadId
      })
    },
    { updateSelection: false }
  ).run();
  if (!inserted) {
    URL.revokeObjectURL(localPreview);
    return false;
  }
  void uploadEditorImage(file, options).then((result) => {
    updateImageNodeByUploadId(editor, uploadId, {
      src: result.url,
      asset: result.asset ?? null,
      status: "success",
      uploadId: null
    });
  }).catch(() => {
    updateImageNodeByUploadId(editor, uploadId, {
      status: "error"
    });
  }).finally(() => {
    URL.revokeObjectURL(localPreview);
  });
  return true;
}
const ImageBlock = Node.create({
  name: "image",
  // 图片节点属于段落内联元素（可穿插于文本中）
  group: "inline",
  inline: true,
  atom: true,
  draggable: true,
  addOptions() {
    return {
      uploadHandler: null,
      uploadApi: null,
      uploadPath: null
    };
  },
  addAttributes() {
    return {
      // 后端资产引用对象（OSS asset 信息）
      asset: { default: null },
      // 图片的 CDN/预览 URL
      src: { default: null },
      // 上传状态：'idle' | 'uploading' | 'success' | 'error'
      status: { default: "idle" },
      uploadId: { default: null, rendered: false },
      // 显示模式：'block'（整行）| 'inline'（随文）
      display: {
        default: "block",
        parseHTML: (element) => element.getAttribute("data-display") || "block",
        renderHTML: (attributes) => ({ "data-display": attributes.display })
      },
      // 对齐方式（仅 block 模式有效）
      alignment: {
        default: "center",
        parseHTML: (element) => element.getAttribute("data-alignment") || "center",
        renderHTML: (attributes) => ({ "data-alignment": attributes.alignment })
      },
      // 宽度（行内模式可指定固定宽度）
      width: {
        default: "auto",
        parseHTML: (element) => element.getAttribute("width") || "auto",
        renderHTML: (attributes) => ({ width: attributes.width })
      },
      // 高度
      height: {
        default: "auto",
        parseHTML: (element) => element.getAttribute("height") || "auto",
        renderHTML: (attributes) => ({ height: attributes.height })
      },
      // 图片描述
      caption: { default: "" },
      // 图片挖空区域，坐标使用图片百分比
      blanks: { default: [], rendered: false }
    };
  },
  parseHTML() {
    return [{ tag: 'figure[data-type="image"]' }];
  },
  renderHTML({ HTMLAttributes }) {
    return ["figure", mergeAttributes(HTMLAttributes, { "data-type": "image" })];
  },
  addNodeView() {
    return VueNodeViewRenderer(ImageBlockNode);
  },
  addProseMirrorPlugins() {
    return [
      new Plugin({
        key: imageUploadPluginKey,
        props: {
          handlePaste: (view, event) => {
            var _a;
            const imageFiles = extractImageFiles((_a = event.clipboardData) == null ? void 0 : _a.files);
            if (!imageFiles.length || !this.options.uploadHandler) {
              return false;
            }
            event.preventDefault();
            let insertPos = view.state.selection.from;
            imageFiles.forEach((file, index) => {
              const handled = insertImageFromFile(this.editor, file, this.options, index === 0 ? { from: view.state.selection.from, to: view.state.selection.to } : insertPos);
              if (handled) {
                insertPos += 1;
              }
            });
            return true;
          },
          handleDrop: (view, event) => {
            var _a;
            const imageFiles = extractImageFiles((_a = event.dataTransfer) == null ? void 0 : _a.files);
            if (!imageFiles.length || !this.options.uploadHandler) {
              return false;
            }
            const coords = view.posAtCoords({
              left: event.clientX,
              top: event.clientY
            });
            event.preventDefault();
            let insertPos = (coords == null ? void 0 : coords.pos) ?? view.state.selection.from;
            imageFiles.forEach((file) => {
              const handled = insertImageFromFile(this.editor, file, this.options, insertPos);
              if (handled) {
                insertPos += 1;
              }
            });
            return true;
          }
        }
      })
    ];
  }
});
const imageToTiptap = (block) => {
  var _a, _b, _c, _d, _e;
  return {
    type: "image",
    attrs: {
      _key: block._key,
      src: block.src || null,
      asset: block.asset || null,
      status: block.src ? "success" : "idle",
      // 有 src 则表示已上传成功
      display: ((_a = block.styles) == null ? void 0 : _a.display) || block.display || "block",
      alignment: ((_b = block.styles) == null ? void 0 : _b.alignment) || block.alignment || "center",
      verticalAlign: ((_c = block.styles) == null ? void 0 : _c.verticalAlign) || block.verticalAlign || null,
      width: ((_d = block.styles) == null ? void 0 : _d.width) || block.width || "auto",
      height: ((_e = block.styles) == null ? void 0 : _e.height) || block.height || "auto",
      caption: block.caption || "",
      blanks: normalizeImageBlankRegions(block.blanks)
    }
  };
};
const imageToPortableText = (node) => {
  var _a, _b, _c, _d, _e, _f, _g, _h, _i, _j, _k, _l, _m, _n;
  if (((_a = node.attrs) == null ? void 0 : _a.status) !== "success")
    return null;
  const styles = {};
  if ((_b = node.attrs) == null ? void 0 : _b.display)
    styles.display = node.attrs.display;
  if ((_c = node.attrs) == null ? void 0 : _c.alignment)
    styles.alignment = node.attrs.alignment;
  if ((_d = node.attrs) == null ? void 0 : _d.verticalAlign)
    styles.verticalAlign = node.attrs.verticalAlign;
  if ((_e = node.attrs) == null ? void 0 : _e.width)
    styles.width = node.attrs.width;
  if ((_f = node.attrs) == null ? void 0 : _f.height)
    styles.height = node.attrs.height;
  const blanks = normalizeImageBlankRegions((_g = node.attrs) == null ? void 0 : _g.blanks);
  const imageData = {
    _type: "image",
    src: ((_h = node.attrs) == null ? void 0 : _h.src) || null,
    asset: ((_i = node.attrs) == null ? void 0 : _i.asset) || null,
    caption: ((_j = node.attrs) == null ? void 0 : _j.caption) || ""
  };
  if (blanks.length > 0)
    imageData.blanks = blanks;
  if (Object.keys(styles).length > 0) {
    imageData.styles = styles;
  }
  imageData.display = ((_k = node.attrs) == null ? void 0 : _k.display) || "block";
  imageData.alignment = ((_l = node.attrs) == null ? void 0 : _l.alignment) || "center";
  imageData.width = ((_m = node.attrs) == null ? void 0 : _m.width) || "auto";
  imageData.height = ((_n = node.attrs) == null ? void 0 : _n.height) || "auto";
  return imageData;
};
registerTransformer("image", {
  toTiptap: imageToTiptap,
  toPortableText: imageToPortableText
});
const LEGACY_IMAGE_TYPES = {
  inlineImage: "inline",
  mainImage: "block"
};
Object.entries(LEGACY_IMAGE_TYPES).forEach(([legacyType, fallbackDisplay]) => {
  registerTransformer(legacyType, {
    toTiptap: (block) => {
      var _a;
      return imageToTiptap({
        ...block,
        display: ((_a = block.styles) == null ? void 0 : _a.display) || block.display || fallbackDisplay
      });
    },
    toPortableText: imageToPortableText
  });
});
const AudioBlockNode_vue_vue_type_style_index_0_scoped_aa1a0294_lang = "";
const _hoisted_1$g = {
  key: 0,
  class: "placeholder-box",
  contenteditable: "false"
};
const _hoisted_2$d = { class: "actions" };
const _hoisted_3$b = { class: "btn btn-primary" };
const _hoisted_4$6 = ["src"];
const _hoisted_5$5 = {
  key: 0,
  class: "status-overlay"
};
const _hoisted_6$5 = {
  key: 1,
  class: "status-overlay error"
};
const _hoisted_7$5 = { class: "error-actions" };
const _hoisted_8$4 = { class: "btn btn-primary" };
const _hoisted_9$4 = {
  key: 2,
  class: "WXE-format-bubble-menu floating-toolbar",
  contenteditable: "false"
};
const _hoisted_10$4 = { class: "menu-inner" };
const _hoisted_11$4 = { class: "size-inputs" };
const _hoisted_12$4 = ["value"];
const _sfc_main$j = {
  __name: "AudioBlockNode",
  props: nodeViewProps,
  setup(__props) {
    const props = __props;
    let localPreview = null;
    const computedWidth = computed(() => {
      const width = props.node.attrs.width;
      if (width && width !== "auto") {
        return typeof width === "number" ? `${width}px` : width;
      }
      return "620px";
    });
    const displayWidth = computed(() => {
      if (props.node.attrs.width && props.node.attrs.width !== "auto") {
        return Math.round(Number(props.node.attrs.width) * 100) / 100;
      }
      return "auto";
    });
    const revokeLocalPreview = () => {
      if (localPreview) {
        URL.revokeObjectURL(localPreview);
        localPreview = null;
      }
    };
    onUnmounted(revokeLocalPreview);
    const updateMeta = (key, value) => {
      props.updateAttributes({ [key]: value });
    };
    const updateSize = (dim, value) => {
      let parsedValue = value;
      if (value && value !== "auto" && !isNaN(Number(value))) {
        parsedValue = Number(value);
      }
      if (!value)
        parsedValue = "auto";
      props.updateAttributes({ [dim]: parsedValue });
    };
    const onFileSelect = async (event) => {
      var _a;
      const file = (_a = event.target.files) == null ? void 0 : _a[0];
      event.target.value = "";
      if (!isAudioFile(file) || !props.extension.options.uploadHandler)
        return;
      revokeLocalPreview();
      localPreview = URL.createObjectURL(file);
      props.updateAttributes({
        src: localPreview,
        status: "uploading",
        fileName: file.name,
        mimeType: file.type,
        size: file.size
      });
      try {
        const result = await uploadEditorMedia(file, {
          uploadHandler: props.extension.options.uploadHandler,
          uploadApi: props.extension.options.uploadApi,
          uploadPath: props.extension.options.uploadPath,
          mediaType: "audio"
        });
        props.updateAttributes({
          src: result.url,
          asset: result.asset,
          fileName: result.fileName || file.name,
          mimeType: result.mimeType || file.type,
          size: result.size || file.size,
          status: "success",
          uploadId: null
        });
      } catch (error) {
        props.updateAttributes({ status: "error" });
      } finally {
        revokeLocalPreview();
      }
    };
    return (_ctx, _cache) => {
      return openBlock(), createBlock(unref(NodeViewWrapper), {
        class: normalizeClass([
          "custom-audio-wrapper",
          `align-${_ctx.node.attrs.alignment}`
        ])
      }, {
        default: withCtx(() => [
          createElementVNode("figure", {
            class: normalizeClass({ "is-selected": _ctx.selected })
          }, [
            !_ctx.node.attrs.src && _ctx.node.attrs.status !== "uploading" ? (openBlock(), createElementBlock("div", _hoisted_1$g, [
              _cache[8] || (_cache[8] = createElementVNode("div", { class: "icon-box" }, [
                createElementVNode("svg", {
                  viewBox: "0 0 24 24",
                  fill: "none",
                  stroke: "currentColor",
                  "stroke-width": "2"
                }, [
                  createElementVNode("path", { d: "M9 18V5l12-2v13" }),
                  createElementVNode("circle", {
                    cx: "6",
                    cy: "18",
                    r: "3"
                  }),
                  createElementVNode("circle", {
                    cx: "18",
                    cy: "16",
                    r: "3"
                  })
                ])
              ], -1)),
              _cache[9] || (_cache[9] = createElementVNode("div", { class: "tips" }, "支持上传音频文件，上传中可直接预览", -1)),
              createElementVNode("div", _hoisted_2$d, [
                createElementVNode("label", _hoisted_3$b, [
                  _cache[7] || (_cache[7] = createTextVNode(" 上传音频 ", -1)),
                  createElementVNode("input", {
                    type: "file",
                    accept: "audio/*",
                    onChange: onFileSelect,
                    hidden: ""
                  }, null, 32)
                ])
              ])
            ])) : (openBlock(), createElementBlock("div", {
              key: 1,
              class: normalizeClass(["media-container", _ctx.node.attrs.status]),
              contenteditable: "false"
            }, [
              createElementVNode("div", {
                class: "audio-panel",
                style: normalizeStyle({ width: computedWidth.value })
              }, [
                createElementVNode("audio", {
                  class: "main-audio",
                  src: _ctx.node.attrs.src,
                  controls: "",
                  preload: "metadata"
                }, null, 8, _hoisted_4$6)
              ], 4),
              _ctx.node.attrs.status === "uploading" ? (openBlock(), createElementBlock("div", _hoisted_5$5, [..._cache[10] || (_cache[10] = [
                createElementVNode("div", { class: "loader" }, null, -1),
                createElementVNode("span", null, "正在同步至云端...", -1)
              ])])) : createCommentVNode("", true),
              _ctx.node.attrs.status === "error" ? (openBlock(), createElementBlock("div", _hoisted_6$5, [
                _cache[12] || (_cache[12] = createElementVNode("p", null, "上传失败", -1)),
                createElementVNode("div", _hoisted_7$5, [
                  createElementVNode("button", {
                    type: "button",
                    onClick: _cache[0] || (_cache[0] = (...args) => _ctx.deleteNode && _ctx.deleteNode(...args)),
                    class: "btn btn-danger"
                  }, "删除"),
                  createElementVNode("label", _hoisted_8$4, [
                    _cache[11] || (_cache[11] = createTextVNode(" 重试 ", -1)),
                    createElementVNode("input", {
                      type: "file",
                      accept: "audio/*",
                      onChange: onFileSelect,
                      hidden: ""
                    }, null, 32)
                  ])
                ])
              ])) : createCommentVNode("", true)
            ], 2)),
            _ctx.node.attrs.status === "success" && _ctx.selected ? (openBlock(), createElementBlock("div", _hoisted_9$4, [
              createElementVNode("div", _hoisted_10$4, [
                _cache[17] || (_cache[17] = createElementVNode("span", { class: "menu-label" }, "尺寸", -1)),
                createElementVNode("div", _hoisted_11$4, [
                  createElementVNode("input", {
                    type: "text",
                    class: "size-input",
                    placeholder: "宽",
                    value: displayWidth.value,
                    onChange: _cache[1] || (_cache[1] = ($event) => updateSize("width", $event.target.value)),
                    onKeydown: _cache[2] || (_cache[2] = withKeys(withModifiers(($event) => updateSize("width", $event.target.value), ["prevent"]), ["enter"]))
                  }, null, 40, _hoisted_12$4)
                ]),
                _cache[18] || (_cache[18] = createElementVNode("div", { class: "divider" }, null, -1)),
                _cache[19] || (_cache[19] = createElementVNode("span", { class: "menu-label" }, "对齐", -1)),
                createElementVNode("button", {
                  type: "button",
                  onClick: _cache[3] || (_cache[3] = ($event) => updateMeta("alignment", "left")),
                  class: normalizeClass(["menu-btn", { "is-active": _ctx.node.attrs.alignment === "left" }]),
                  title: "左对齐"
                }, [..._cache[13] || (_cache[13] = [
                  createElementVNode("svg", {
                    width: "16",
                    height: "16",
                    viewBox: "0 0 24 24",
                    fill: "none",
                    stroke: "currentColor",
                    "stroke-width": "2"
                  }, [
                    createElementVNode("line", {
                      x1: "3",
                      y1: "6",
                      x2: "15",
                      y2: "6"
                    }),
                    createElementVNode("line", {
                      x1: "3",
                      y1: "12",
                      x2: "21",
                      y2: "12"
                    }),
                    createElementVNode("line", {
                      x1: "3",
                      y1: "18",
                      x2: "15",
                      y2: "18"
                    })
                  ], -1)
                ])], 2),
                createElementVNode("button", {
                  type: "button",
                  onClick: _cache[4] || (_cache[4] = ($event) => updateMeta("alignment", "center")),
                  class: normalizeClass(["menu-btn", { "is-active": _ctx.node.attrs.alignment === "center" }]),
                  title: "居中对齐"
                }, [..._cache[14] || (_cache[14] = [
                  createElementVNode("svg", {
                    width: "16",
                    height: "16",
                    viewBox: "0 0 24 24",
                    fill: "none",
                    stroke: "currentColor",
                    "stroke-width": "2"
                  }, [
                    createElementVNode("line", {
                      x1: "6",
                      y1: "6",
                      x2: "18",
                      y2: "6"
                    }),
                    createElementVNode("line", {
                      x1: "3",
                      y1: "12",
                      x2: "21",
                      y2: "12"
                    }),
                    createElementVNode("line", {
                      x1: "6",
                      y1: "18",
                      x2: "18",
                      y2: "18"
                    })
                  ], -1)
                ])], 2),
                createElementVNode("button", {
                  type: "button",
                  onClick: _cache[5] || (_cache[5] = ($event) => updateMeta("alignment", "right")),
                  class: normalizeClass(["menu-btn", { "is-active": _ctx.node.attrs.alignment === "right" }]),
                  title: "右对齐"
                }, [..._cache[15] || (_cache[15] = [
                  createElementVNode("svg", {
                    width: "16",
                    height: "16",
                    viewBox: "0 0 24 24",
                    fill: "none",
                    stroke: "currentColor",
                    "stroke-width": "2"
                  }, [
                    createElementVNode("line", {
                      x1: "9",
                      y1: "6",
                      x2: "21",
                      y2: "6"
                    }),
                    createElementVNode("line", {
                      x1: "3",
                      y1: "12",
                      x2: "21",
                      y2: "12"
                    }),
                    createElementVNode("line", {
                      x1: "9",
                      y1: "18",
                      x2: "21",
                      y2: "18"
                    })
                  ], -1)
                ])], 2),
                _cache[20] || (_cache[20] = createElementVNode("div", { class: "divider" }, null, -1)),
                createElementVNode("button", {
                  type: "button",
                  onClick: _cache[6] || (_cache[6] = (...args) => _ctx.deleteNode && _ctx.deleteNode(...args)),
                  class: "menu-btn text-red",
                  title: "删除"
                }, [..._cache[16] || (_cache[16] = [
                  createElementVNode("svg", {
                    width: "16",
                    height: "16",
                    viewBox: "0 0 24 24",
                    fill: "none",
                    stroke: "currentColor",
                    "stroke-width": "2",
                    "stroke-linecap": "round",
                    "stroke-linejoin": "round"
                  }, [
                    createElementVNode("path", { d: "M3 6h18" }),
                    createElementVNode("path", { d: "M19 6v14c0 1-1 2-2 2H7c-1 0-2-1-2-2V6" }),
                    createElementVNode("path", { d: "M8 6V4c0-1 1-2 2-2h4c1 0 2 1 2 2v2" })
                  ], -1)
                ])])
              ])
            ])) : createCommentVNode("", true)
          ], 2)
        ]),
        _: 1
      }, 8, ["class"]);
    };
  }
};
const AudioBlockNode = /* @__PURE__ */ _export_sfc(_sfc_main$j, [["__scopeId", "data-v-aa1a0294"]]);
const audioUploadPluginKey = new PluginKey("audioUpload");
function findAudioNodeByUploadId(doc, uploadId) {
  let match = null;
  doc.descendants((node, pos) => {
    if (node.type.name === "audio" && node.attrs.uploadId === uploadId) {
      match = { node, pos };
      return false;
    }
    return true;
  });
  return match;
}
function updateAudioNodeByUploadId(editor, uploadId, attrs) {
  const match = findAudioNodeByUploadId(editor.state.doc, uploadId);
  if (!match)
    return false;
  const tr = editor.state.tr.setNodeMarkup(match.pos, void 0, {
    ...match.node.attrs,
    ...attrs
  });
  editor.view.dispatch(tr);
  return true;
}
function insertAudioFromFile(editor, file, options, position) {
  if (!options.uploadHandler)
    return false;
  const uploadId = createMediaUploadId("audio");
  const localPreview = URL.createObjectURL(file);
  const selection = editor.state.selection;
  const insertRange = typeof position === "number" ? { from: position, to: position } : position || { from: selection.from, to: selection.to };
  const inserted = editor.chain().focus().insertContentAt(
    insertRange,
    {
      type: "audio",
      attrs: {
        src: localPreview,
        status: "uploading",
        uploadId,
        fileName: file.name,
        mimeType: file.type,
        size: file.size
      }
    },
    { updateSelection: false }
  ).run();
  if (!inserted) {
    URL.revokeObjectURL(localPreview);
    return false;
  }
  void uploadEditorMedia(file, { ...options, mediaType: "audio" }).then((result) => {
    updateAudioNodeByUploadId(editor, uploadId, {
      src: result.url,
      asset: result.asset ?? null,
      fileName: result.fileName || file.name,
      mimeType: result.mimeType || file.type,
      size: result.size || file.size,
      status: "success",
      uploadId: null
    });
  }).catch(() => {
    updateAudioNodeByUploadId(editor, uploadId, { status: "error" });
  }).finally(() => {
    URL.revokeObjectURL(localPreview);
  });
  return true;
}
const AudioBlock = Node.create({
  name: "audio",
  group: "block",
  atom: true,
  draggable: true,
  addOptions() {
    return {
      uploadHandler: null,
      uploadApi: null,
      uploadPath: null
    };
  },
  addAttributes() {
    return {
      asset: { default: null },
      src: { default: null },
      status: { default: "idle" },
      uploadId: { default: null, rendered: false },
      fileName: { default: "" },
      mimeType: { default: "" },
      size: { default: null },
      alignment: {
        default: "center",
        parseHTML: (element) => element.getAttribute("data-alignment") || "center",
        renderHTML: (attributes) => ({ "data-alignment": attributes.alignment })
      },
      width: {
        default: "auto",
        parseHTML: (element) => element.getAttribute("width") || "auto",
        renderHTML: (attributes) => ({ width: attributes.width })
      }
    };
  },
  parseHTML() {
    return [{ tag: 'figure[data-type="audio"]' }];
  },
  renderHTML({ HTMLAttributes }) {
    return ["figure", mergeAttributes(HTMLAttributes, { "data-type": "audio" })];
  },
  addNodeView() {
    return VueNodeViewRenderer(AudioBlockNode);
  },
  addProseMirrorPlugins() {
    return [
      new Plugin({
        key: audioUploadPluginKey,
        props: {
          handlePaste: (view, event) => {
            var _a;
            const audioFiles = extractAudioFiles((_a = event.clipboardData) == null ? void 0 : _a.files);
            if (!audioFiles.length || !this.options.uploadHandler) {
              return false;
            }
            event.preventDefault();
            let insertPos = view.state.selection.from;
            audioFiles.forEach((file, index) => {
              const handled = insertAudioFromFile(
                this.editor,
                file,
                this.options,
                index === 0 ? { from: view.state.selection.from, to: view.state.selection.to } : insertPos
              );
              if (handled)
                insertPos += 1;
            });
            return true;
          },
          handleDrop: (view, event) => {
            var _a;
            const audioFiles = extractAudioFiles((_a = event.dataTransfer) == null ? void 0 : _a.files);
            if (!audioFiles.length || !this.options.uploadHandler) {
              return false;
            }
            const coords = view.posAtCoords({
              left: event.clientX,
              top: event.clientY
            });
            event.preventDefault();
            let insertPos = (coords == null ? void 0 : coords.pos) ?? view.state.selection.from;
            audioFiles.forEach((file) => {
              const handled = insertAudioFromFile(this.editor, file, this.options, insertPos);
              if (handled)
                insertPos += 1;
            });
            return true;
          }
        }
      })
    ];
  }
});
registerTransformer("audio", {
  toTiptap: (block) => {
    var _a, _b;
    return {
      type: "audio",
      attrs: {
        _key: block._key,
        src: block.src || block.url || null,
        asset: block.asset || null,
        status: block.src || block.url ? "success" : "idle",
        fileName: block.fileName || block.filename || "",
        mimeType: block.mimeType || block.mime || "",
        size: block.size || null,
        alignment: ((_a = block.styles) == null ? void 0 : _a.alignment) || block.alignment || "center",
        width: ((_b = block.styles) == null ? void 0 : _b.width) || block.width || "auto"
      }
    };
  },
  toPortableText: (node) => {
    var _a, _b, _c, _d, _e, _f, _g, _h, _i, _j;
    if (((_a = node.attrs) == null ? void 0 : _a.status) !== "success")
      return null;
    const styles = {};
    if ((_b = node.attrs) == null ? void 0 : _b.alignment)
      styles.alignment = node.attrs.alignment;
    if ((_c = node.attrs) == null ? void 0 : _c.width)
      styles.width = node.attrs.width;
    const audioData = {
      _type: "audio",
      src: ((_d = node.attrs) == null ? void 0 : _d.src) || null,
      asset: ((_e = node.attrs) == null ? void 0 : _e.asset) || null,
      fileName: ((_f = node.attrs) == null ? void 0 : _f.fileName) || "",
      mimeType: ((_g = node.attrs) == null ? void 0 : _g.mimeType) || "",
      size: ((_h = node.attrs) == null ? void 0 : _h.size) || null,
      alignment: ((_i = node.attrs) == null ? void 0 : _i.alignment) || "center",
      width: ((_j = node.attrs) == null ? void 0 : _j.width) || "auto"
    };
    if (Object.keys(styles).length > 0) {
      audioData.styles = styles;
    }
    return audioData;
  }
});
const VideoBlockNode_vue_vue_type_style_index_0_scoped_cb69778b_lang = "";
const _hoisted_1$f = {
  key: 0,
  class: "placeholder-box",
  contenteditable: "false"
};
const _hoisted_2$c = { class: "actions" };
const _hoisted_3$a = { class: "btn btn-primary" };
const _hoisted_4$5 = ["src", "poster"];
const _hoisted_5$4 = {
  key: 0,
  class: "status-overlay"
};
const _hoisted_6$4 = {
  key: 1,
  class: "status-overlay error"
};
const _hoisted_7$4 = { class: "error-actions" };
const _hoisted_8$3 = { class: "btn btn-primary" };
const _hoisted_9$3 = {
  key: 2,
  class: "caption-container",
  contenteditable: "false"
};
const _hoisted_10$3 = ["value"];
const _hoisted_11$3 = {
  key: 3,
  class: "WXE-format-bubble-menu floating-toolbar",
  contenteditable: "false"
};
const _hoisted_12$3 = { class: "menu-inner" };
const _hoisted_13$3 = { class: "size-inputs" };
const _hoisted_14$3 = ["value"];
const _hoisted_15$3 = ["value"];
const _sfc_main$i = {
  __name: "VideoBlockNode",
  props: nodeViewProps,
  setup(__props) {
    const props = __props;
    const videoElement = ref(null);
    const naturalWidth = ref("auto");
    const naturalHeight = ref("auto");
    let localPreview = null;
    const mediaSrc = computed(() => props.node.attrs.src || props.node.attrs.url || "");
    const computedWidth = computed(() => {
      const width = props.node.attrs.width;
      if (width && width !== "auto") {
        return typeof width === "number" ? `${width}px` : width;
      }
      return "100%";
    });
    const computedHeight = computed(() => {
      const height = props.node.attrs.height;
      if (height && height !== "auto") {
        return typeof height === "number" ? `${height}px` : height;
      }
      return "auto";
    });
    const displayWidth = computed(() => {
      if (props.node.attrs.width && props.node.attrs.width !== "auto") {
        return Math.round(Number(props.node.attrs.width) * 100) / 100;
      }
      return naturalWidth.value;
    });
    const displayHeight = computed(() => {
      if (props.node.attrs.height && props.node.attrs.height !== "auto") {
        return Math.round(Number(props.node.attrs.height) * 100) / 100;
      }
      return naturalHeight.value;
    });
    const revokeLocalPreview = () => {
      if (localPreview) {
        URL.revokeObjectURL(localPreview);
        localPreview = null;
      }
    };
    onUnmounted(revokeLocalPreview);
    const onVideoLoad = (event) => {
      const target = event.target;
      naturalWidth.value = (target == null ? void 0 : target.videoWidth) || "auto";
      naturalHeight.value = (target == null ? void 0 : target.videoHeight) || "auto";
    };
    const updateMeta = (key, value) => {
      props.updateAttributes({ [key]: value });
    };
    const updateSize = (dim, value) => {
      let parsedValue = value;
      if (value && value !== "auto" && !isNaN(Number(value))) {
        parsedValue = Number(value);
      }
      if (!value)
        parsedValue = "auto";
      props.updateAttributes({ [dim]: parsedValue });
    };
    const onFileSelect = async (event) => {
      var _a;
      const file = (_a = event.target.files) == null ? void 0 : _a[0];
      event.target.value = "";
      if (!isVideoFile(file) || !props.extension.options.uploadHandler)
        return;
      revokeLocalPreview();
      localPreview = URL.createObjectURL(file);
      props.updateAttributes({
        src: localPreview,
        url: localPreview,
        source: "upload",
        status: "uploading",
        fileName: file.name,
        mimeType: file.type,
        size: file.size
      });
      try {
        const result = await uploadEditorMedia(file, {
          uploadHandler: props.extension.options.uploadHandler,
          uploadApi: props.extension.options.uploadApi,
          uploadPath: props.extension.options.uploadPath,
          mediaType: "video"
        });
        props.updateAttributes({
          src: result.url,
          url: result.url,
          asset: result.asset,
          poster: result.poster || props.node.attrs.poster || "",
          fileName: result.fileName || file.name,
          mimeType: result.mimeType || file.type,
          size: result.size || file.size,
          status: "success",
          uploadId: null
        });
      } catch (error) {
        props.updateAttributes({ status: "error" });
      } finally {
        revokeLocalPreview();
      }
    };
    return (_ctx, _cache) => {
      return openBlock(), createBlock(unref(NodeViewWrapper), {
        class: normalizeClass([
          "custom-video-wrapper",
          `align-${_ctx.node.attrs.alignment}`
        ])
      }, {
        default: withCtx(() => [
          createElementVNode("figure", {
            class: normalizeClass({ "is-selected": _ctx.selected })
          }, [
            !_ctx.node.attrs.src && !_ctx.node.attrs.url && _ctx.node.attrs.status !== "uploading" ? (openBlock(), createElementBlock("div", _hoisted_1$f, [
              _cache[11] || (_cache[11] = createElementVNode("div", { class: "icon-box" }, [
                createElementVNode("svg", {
                  viewBox: "0 0 24 24",
                  fill: "none",
                  stroke: "currentColor",
                  "stroke-width": "2"
                }, [
                  createElementVNode("rect", {
                    x: "3",
                    y: "5",
                    width: "18",
                    height: "14",
                    rx: "2"
                  }),
                  createElementVNode("path", { d: "m10 9 5 3-5 3V9Z" })
                ])
              ], -1)),
              _cache[12] || (_cache[12] = createElementVNode("div", { class: "tips" }, "支持上传视频文件，上传中可直接预览", -1)),
              createElementVNode("div", _hoisted_2$c, [
                createElementVNode("label", _hoisted_3$a, [
                  _cache[10] || (_cache[10] = createTextVNode(" 上传视频 ", -1)),
                  createElementVNode("input", {
                    type: "file",
                    accept: "video/*",
                    onChange: onFileSelect,
                    hidden: ""
                  }, null, 32)
                ])
              ])
            ])) : (openBlock(), createElementBlock("div", {
              key: 1,
              class: normalizeClass(["media-container", _ctx.node.attrs.status]),
              contenteditable: "false"
            }, [
              createElementVNode("video", {
                ref_key: "videoElement",
                ref: videoElement,
                class: "main-video",
                src: mediaSrc.value,
                poster: _ctx.node.attrs.poster || void 0,
                style: normalizeStyle({ width: computedWidth.value, height: computedHeight.value }),
                controls: "",
                preload: "metadata",
                onLoadedmetadata: onVideoLoad
              }, null, 44, _hoisted_4$5),
              _ctx.node.attrs.status === "uploading" ? (openBlock(), createElementBlock("div", _hoisted_5$4, [..._cache[13] || (_cache[13] = [
                createElementVNode("div", { class: "loader" }, null, -1),
                createElementVNode("span", null, "正在同步至云端...", -1)
              ])])) : createCommentVNode("", true),
              _ctx.node.attrs.status === "error" ? (openBlock(), createElementBlock("div", _hoisted_6$4, [
                _cache[15] || (_cache[15] = createElementVNode("p", null, "上传失败", -1)),
                createElementVNode("div", _hoisted_7$4, [
                  createElementVNode("button", {
                    type: "button",
                    onClick: _cache[0] || (_cache[0] = (...args) => _ctx.deleteNode && _ctx.deleteNode(...args)),
                    class: "btn btn-danger"
                  }, "删除"),
                  createElementVNode("label", _hoisted_8$3, [
                    _cache[14] || (_cache[14] = createTextVNode(" 重试 ", -1)),
                    createElementVNode("input", {
                      type: "file",
                      accept: "video/*",
                      onChange: onFileSelect,
                      hidden: ""
                    }, null, 32)
                  ])
                ])
              ])) : createCommentVNode("", true)
            ], 2)),
            _ctx.node.attrs.status === "success" && (_ctx.node.attrs.caption || _ctx.selected) ? (openBlock(), createElementBlock("div", _hoisted_9$3, [
              createElementVNode("input", {
                type: "text",
                class: "caption-input",
                placeholder: "编辑描述",
                value: _ctx.node.attrs.caption,
                onInput: _cache[1] || (_cache[1] = ($event) => updateMeta("caption", $event.target.value))
              }, null, 40, _hoisted_10$3)
            ])) : createCommentVNode("", true),
            _ctx.node.attrs.status === "success" && _ctx.selected ? (openBlock(), createElementBlock("div", _hoisted_11$3, [
              createElementVNode("div", _hoisted_12$3, [
                _cache[21] || (_cache[21] = createElementVNode("span", { class: "menu-label" }, "尺寸", -1)),
                createElementVNode("div", _hoisted_13$3, [
                  createElementVNode("input", {
                    type: "text",
                    class: "size-input",
                    placeholder: "宽",
                    value: displayWidth.value,
                    onChange: _cache[2] || (_cache[2] = ($event) => updateSize("width", $event.target.value)),
                    onKeydown: _cache[3] || (_cache[3] = withKeys(withModifiers(($event) => updateSize("width", $event.target.value), ["prevent"]), ["enter"]))
                  }, null, 40, _hoisted_14$3),
                  _cache[16] || (_cache[16] = createElementVNode("span", { class: "size-separator" }, "x", -1)),
                  createElementVNode("input", {
                    type: "text",
                    class: "size-input",
                    placeholder: "高",
                    value: displayHeight.value,
                    onChange: _cache[4] || (_cache[4] = ($event) => updateSize("height", $event.target.value)),
                    onKeydown: _cache[5] || (_cache[5] = withKeys(withModifiers(($event) => updateSize("height", $event.target.value), ["prevent"]), ["enter"]))
                  }, null, 40, _hoisted_15$3)
                ]),
                _cache[22] || (_cache[22] = createElementVNode("div", { class: "divider" }, null, -1)),
                _cache[23] || (_cache[23] = createElementVNode("span", { class: "menu-label" }, "对齐", -1)),
                createElementVNode("button", {
                  type: "button",
                  onClick: _cache[6] || (_cache[6] = ($event) => updateMeta("alignment", "left")),
                  class: normalizeClass(["menu-btn", { "is-active": _ctx.node.attrs.alignment === "left" }]),
                  title: "左对齐"
                }, [..._cache[17] || (_cache[17] = [
                  createElementVNode("svg", {
                    width: "16",
                    height: "16",
                    viewBox: "0 0 24 24",
                    fill: "none",
                    stroke: "currentColor",
                    "stroke-width": "2"
                  }, [
                    createElementVNode("line", {
                      x1: "3",
                      y1: "6",
                      x2: "15",
                      y2: "6"
                    }),
                    createElementVNode("line", {
                      x1: "3",
                      y1: "12",
                      x2: "21",
                      y2: "12"
                    }),
                    createElementVNode("line", {
                      x1: "3",
                      y1: "18",
                      x2: "15",
                      y2: "18"
                    })
                  ], -1)
                ])], 2),
                createElementVNode("button", {
                  type: "button",
                  onClick: _cache[7] || (_cache[7] = ($event) => updateMeta("alignment", "center")),
                  class: normalizeClass(["menu-btn", { "is-active": _ctx.node.attrs.alignment === "center" }]),
                  title: "居中对齐"
                }, [..._cache[18] || (_cache[18] = [
                  createElementVNode("svg", {
                    width: "16",
                    height: "16",
                    viewBox: "0 0 24 24",
                    fill: "none",
                    stroke: "currentColor",
                    "stroke-width": "2"
                  }, [
                    createElementVNode("line", {
                      x1: "6",
                      y1: "6",
                      x2: "18",
                      y2: "6"
                    }),
                    createElementVNode("line", {
                      x1: "3",
                      y1: "12",
                      x2: "21",
                      y2: "12"
                    }),
                    createElementVNode("line", {
                      x1: "6",
                      y1: "18",
                      x2: "18",
                      y2: "18"
                    })
                  ], -1)
                ])], 2),
                createElementVNode("button", {
                  type: "button",
                  onClick: _cache[8] || (_cache[8] = ($event) => updateMeta("alignment", "right")),
                  class: normalizeClass(["menu-btn", { "is-active": _ctx.node.attrs.alignment === "right" }]),
                  title: "右对齐"
                }, [..._cache[19] || (_cache[19] = [
                  createElementVNode("svg", {
                    width: "16",
                    height: "16",
                    viewBox: "0 0 24 24",
                    fill: "none",
                    stroke: "currentColor",
                    "stroke-width": "2"
                  }, [
                    createElementVNode("line", {
                      x1: "9",
                      y1: "6",
                      x2: "21",
                      y2: "6"
                    }),
                    createElementVNode("line", {
                      x1: "3",
                      y1: "12",
                      x2: "21",
                      y2: "12"
                    }),
                    createElementVNode("line", {
                      x1: "9",
                      y1: "18",
                      x2: "21",
                      y2: "18"
                    })
                  ], -1)
                ])], 2),
                _cache[24] || (_cache[24] = createElementVNode("div", { class: "divider" }, null, -1)),
                createElementVNode("button", {
                  type: "button",
                  onClick: _cache[9] || (_cache[9] = (...args) => _ctx.deleteNode && _ctx.deleteNode(...args)),
                  class: "menu-btn text-red",
                  title: "删除"
                }, [..._cache[20] || (_cache[20] = [
                  createElementVNode("svg", {
                    width: "16",
                    height: "16",
                    viewBox: "0 0 24 24",
                    fill: "none",
                    stroke: "currentColor",
                    "stroke-width": "2",
                    "stroke-linecap": "round",
                    "stroke-linejoin": "round"
                  }, [
                    createElementVNode("path", { d: "M3 6h18" }),
                    createElementVNode("path", { d: "M19 6v14c0 1-1 2-2 2H7c-1 0-2-1-2-2V6" }),
                    createElementVNode("path", { d: "M8 6V4c0-1 1-2 2-2h4c1 0 2 1 2 2v2" })
                  ], -1)
                ])])
              ])
            ])) : createCommentVNode("", true)
          ], 2)
        ]),
        _: 1
      }, 8, ["class"]);
    };
  }
};
const VideoBlockNode = /* @__PURE__ */ _export_sfc(_sfc_main$i, [["__scopeId", "data-v-cb69778b"]]);
const videoUploadPluginKey = new PluginKey("videoUpload");
function findVideoNodeByUploadId(doc, uploadId) {
  let match = null;
  doc.descendants((node, pos) => {
    if (node.type.name === "video" && node.attrs.uploadId === uploadId) {
      match = { node, pos };
      return false;
    }
    return true;
  });
  return match;
}
function updateVideoNodeByUploadId(editor, uploadId, attrs) {
  const match = findVideoNodeByUploadId(editor.state.doc, uploadId);
  if (!match)
    return false;
  const tr = editor.state.tr.setNodeMarkup(match.pos, void 0, {
    ...match.node.attrs,
    ...attrs
  });
  editor.view.dispatch(tr);
  return true;
}
function insertVideoFromFile(editor, file, options, position) {
  if (!options.uploadHandler)
    return false;
  const uploadId = createMediaUploadId("video");
  const localPreview = URL.createObjectURL(file);
  const selection = editor.state.selection;
  const insertRange = typeof position === "number" ? { from: position, to: position } : position || { from: selection.from, to: selection.to };
  const inserted = editor.chain().focus().insertContentAt(
    insertRange,
    {
      type: "video",
      attrs: {
        src: localPreview,
        url: localPreview,
        source: "upload",
        status: "uploading",
        uploadId,
        fileName: file.name,
        mimeType: file.type,
        size: file.size
      }
    },
    { updateSelection: false }
  ).run();
  if (!inserted) {
    URL.revokeObjectURL(localPreview);
    return false;
  }
  void uploadEditorMedia(file, { ...options, mediaType: "video" }).then((result) => {
    updateVideoNodeByUploadId(editor, uploadId, {
      src: result.url,
      url: result.url,
      asset: result.asset ?? null,
      poster: result.poster || null,
      fileName: result.fileName || file.name,
      mimeType: result.mimeType || file.type,
      size: result.size || file.size,
      status: "success",
      uploadId: null
    });
  }).catch(() => {
    updateVideoNodeByUploadId(editor, uploadId, { status: "error" });
  }).finally(() => {
    URL.revokeObjectURL(localPreview);
  });
  return true;
}
const VideoBlock = Node.create({
  name: "video",
  group: "block",
  atom: true,
  draggable: true,
  addOptions() {
    return {
      uploadHandler: null,
      uploadApi: null,
      uploadPath: null
    };
  },
  addAttributes() {
    return {
      asset: { default: null },
      src: { default: null },
      url: { default: null },
      source: { default: "upload" },
      poster: { default: "" },
      status: { default: "idle" },
      uploadId: { default: null, rendered: false },
      caption: { default: "" },
      fileName: { default: "" },
      mimeType: { default: "" },
      size: { default: null },
      alignment: {
        default: "center",
        parseHTML: (element) => element.getAttribute("data-alignment") || "center",
        renderHTML: (attributes) => ({ "data-alignment": attributes.alignment })
      },
      width: {
        default: "auto",
        parseHTML: (element) => element.getAttribute("width") || "auto",
        renderHTML: (attributes) => ({ width: attributes.width })
      },
      height: {
        default: "auto",
        parseHTML: (element) => element.getAttribute("height") || "auto",
        renderHTML: (attributes) => ({ height: attributes.height })
      }
    };
  },
  parseHTML() {
    return [{ tag: 'figure[data-type="video"]' }];
  },
  renderHTML({ HTMLAttributes }) {
    return ["figure", mergeAttributes(HTMLAttributes, { "data-type": "video" })];
  },
  addNodeView() {
    return VueNodeViewRenderer(VideoBlockNode);
  },
  addProseMirrorPlugins() {
    return [
      new Plugin({
        key: videoUploadPluginKey,
        props: {
          handlePaste: (view, event) => {
            var _a;
            const videoFiles = extractVideoFiles((_a = event.clipboardData) == null ? void 0 : _a.files);
            if (!videoFiles.length || !this.options.uploadHandler) {
              return false;
            }
            event.preventDefault();
            let insertPos = view.state.selection.from;
            videoFiles.forEach((file, index) => {
              const handled = insertVideoFromFile(
                this.editor,
                file,
                this.options,
                index === 0 ? { from: view.state.selection.from, to: view.state.selection.to } : insertPos
              );
              if (handled)
                insertPos += 1;
            });
            return true;
          },
          handleDrop: (view, event) => {
            var _a;
            const videoFiles = extractVideoFiles((_a = event.dataTransfer) == null ? void 0 : _a.files);
            if (!videoFiles.length || !this.options.uploadHandler) {
              return false;
            }
            const coords = view.posAtCoords({
              left: event.clientX,
              top: event.clientY
            });
            event.preventDefault();
            let insertPos = (coords == null ? void 0 : coords.pos) ?? view.state.selection.from;
            videoFiles.forEach((file) => {
              const handled = insertVideoFromFile(this.editor, file, this.options, insertPos);
              if (handled)
                insertPos += 1;
            });
            return true;
          }
        }
      })
    ];
  }
});
registerTransformer("video", {
  toTiptap: (block) => {
    var _a, _b, _c;
    return {
      type: "video",
      attrs: {
        _key: block._key,
        src: block.src || block.url || null,
        url: block.url || block.src || null,
        source: block.source || "upload",
        asset: block.asset || null,
        poster: block.poster || "",
        status: block.src || block.url ? "success" : "idle",
        caption: block.caption || "",
        fileName: block.fileName || block.filename || "",
        mimeType: block.mimeType || block.mime || "",
        size: block.size || null,
        alignment: ((_a = block.styles) == null ? void 0 : _a.alignment) || block.alignment || "center",
        width: ((_b = block.styles) == null ? void 0 : _b.width) || block.width || "auto",
        height: ((_c = block.styles) == null ? void 0 : _c.height) || block.height || "auto"
      }
    };
  },
  toPortableText: (node) => {
    var _a, _b, _c, _d, _e, _f, _g, _h, _i, _j, _k, _l, _m, _n, _o, _p, _q, _r;
    if (((_a = node.attrs) == null ? void 0 : _a.status) !== "success")
      return null;
    const styles = {};
    if ((_b = node.attrs) == null ? void 0 : _b.alignment)
      styles.alignment = node.attrs.alignment;
    if ((_c = node.attrs) == null ? void 0 : _c.width)
      styles.width = node.attrs.width;
    if ((_d = node.attrs) == null ? void 0 : _d.height)
      styles.height = node.attrs.height;
    const videoData = {
      _type: "video",
      source: ((_e = node.attrs) == null ? void 0 : _e.source) || "upload",
      src: ((_f = node.attrs) == null ? void 0 : _f.src) || ((_g = node.attrs) == null ? void 0 : _g.url) || null,
      url: ((_h = node.attrs) == null ? void 0 : _h.url) || ((_i = node.attrs) == null ? void 0 : _i.src) || null,
      asset: ((_j = node.attrs) == null ? void 0 : _j.asset) || null,
      poster: ((_k = node.attrs) == null ? void 0 : _k.poster) || "",
      caption: ((_l = node.attrs) == null ? void 0 : _l.caption) || "",
      fileName: ((_m = node.attrs) == null ? void 0 : _m.fileName) || "",
      mimeType: ((_n = node.attrs) == null ? void 0 : _n.mimeType) || "",
      size: ((_o = node.attrs) == null ? void 0 : _o.size) || null,
      alignment: ((_p = node.attrs) == null ? void 0 : _p.alignment) || "center",
      width: ((_q = node.attrs) == null ? void 0 : _q.width) || "auto",
      height: ((_r = node.attrs) == null ? void 0 : _r.height) || "auto"
    };
    if (Object.keys(styles).length > 0) {
      videoData.styles = styles;
    }
    return videoData;
  }
});
const _hoisted_1$e = { class: "blank-placeholder" };
const _hoisted_2$b = {
  key: 0,
  class: "word-tooltip"
};
const _sfc_main$h = /* @__PURE__ */ defineComponent({
  __name: "WordBlankNode",
  props: nodeViewProps,
  setup(__props) {
    const props = __props;
    const isHovered = ref(false);
    const minWidth = computed(() => {
      var _a;
      const len = ((_a = props.node.attrs.original) == null ? void 0 : _a.length) || 4;
      return `${Math.max(40, len * 10)}px`;
    });
    const handleClick = () => {
      window.dispatchEvent(
        new CustomEvent("editor-word-blank-clicked", {
          // 事件会被所有编辑器实例监听；携带来源实例，避免其他实例也打开弹窗。
          detail: {
            attrs: { ...props.node.attrs },
            editor: props.editor
          }
        })
      );
    };
    return (_ctx, _cache) => {
      return openBlock(), createBlock(unref(NodeViewWrapper), {
        as: "span",
        class: "word-blank-wrapper"
      }, {
        default: withCtx(() => [
          createElementVNode("span", {
            class: normalizeClass(["word-blank-chip", { "is-selected": _ctx.selected }]),
            onClick: handleClick,
            onMouseenter: _cache[0] || (_cache[0] = ($event) => isHovered.value = true),
            onMouseleave: _cache[1] || (_cache[1] = ($event) => isHovered.value = false)
          }, [
            createElementVNode("span", {
              class: "blank-underline",
              style: normalizeStyle({ minWidth: minWidth.value })
            }, [
              createElementVNode("span", _hoisted_1$e, toDisplayString(_ctx.node.attrs.original), 1)
            ], 4),
            isHovered.value && _ctx.node.attrs.id ? (openBlock(), createElementBlock("span", _hoisted_2$b, " ID: " + toDisplayString(_ctx.node.attrs.id), 1)) : createCommentVNode("", true)
          ], 34)
        ]),
        _: 1
      });
    };
  }
});
const WordBlankNode_vue_vue_type_style_index_0_scoped_1a6ef299_lang = "";
const WordBlankNode = /* @__PURE__ */ _export_sfc(_sfc_main$h, [["__scopeId", "data-v-1a6ef299"]]);
const WordBlank = Node.create({
  name: "wordBlank",
  inline: true,
  group: "inline",
  atom: true,
  draggable: true,
  addAttributes() {
    return {
      // 节点唯一 ID（用于渲染端绑定答题数据）
      id: { default: null },
      // 教研设置的原词（冗余存储，用于查看答案/还原文本）
      original: { default: "" }
    };
  },
  parseHTML() {
    return [
      {
        tag: 'span[data-type="word-blank"]',
        getAttrs: (node) => {
          const el = node;
          return {
            id: el.getAttribute("data-id") || null,
            original: el.getAttribute("data-original") || ""
          };
        }
      }
    ];
  },
  renderHTML({ HTMLAttributes }) {
    const { id, original, ...restAttrs } = HTMLAttributes;
    return [
      "span",
      mergeAttributes(restAttrs, {
        "data-type": "word-blank",
        "data-id": id || "",
        "data-original": original || ""
      })
    ];
  },
  addNodeView() {
    return VueNodeViewRenderer(WordBlankNode);
  },
  addCommands() {
    return {
      // 插入一个新的词汇挖空节点
      insertWordBlank: (options) => ({ chain }) => {
        return chain().insertContent({ type: "wordBlank", attrs: options }).run();
      },
      // 根据 ID 更新已有节点的 original
      updateWordBlank: (options) => ({ tr, state, dispatch }) => {
        let found = false;
        state.doc.nodesBetween(0, state.doc.content.size, (node, pos) => {
          if (found)
            return;
          if (node.type.name === "wordBlank" && node.attrs.id === options.id) {
            if (dispatch) {
              tr.setNodeMarkup(pos, void 0, { ...node.attrs, original: options.original });
            }
            found = true;
          }
        });
        return found;
      }
    };
  }
});
registerTransformer("wordBlank", {
  /**
   * 数据回显：后端 → Tiptap
   *
   * 后端格式：
   * { _type: 'wordBlank', id: 'wb-xxx', original: 'environment' }
   */
  toTiptap: (child) => ({
    type: "wordBlank",
    attrs: {
      id: child.id,
      original: child.original || ""
    }
  }),
  /**
   * 数据保存：Tiptap → 后端
   */
  toPortableText: (node) => {
    var _a, _b;
    return {
      _type: "wordBlank",
      id: (_a = node.attrs) == null ? void 0 : _a.id,
      original: ((_b = node.attrs) == null ? void 0 : _b.original) || ""
    };
  }
});
const _hoisted_1$d = ["aria-label", "title"];
const _hoisted_2$a = { class: "dropdown-blank-label" };
const _hoisted_3$9 = {
  key: 0,
  class: "dropdown-blank-options",
  "aria-hidden": "true"
};
const typeName$1 = "dropdown-blank";
const _sfc_main$g = /* @__PURE__ */ defineComponent({
  __name: "DropdownBlankNode",
  props: nodeViewProps,
  setup(__props) {
    const props = __props;
    const options = computed(() => {
      var _a, _b;
      const map = ((_b = (_a = props.extension.options).getDropdownBlanks) == null ? void 0 : _b.call(_a)) || {};
      return Array.isArray(map[props.node.attrs.id]) ? map[props.node.attrs.id] : [];
    });
    const sequence = computed(() => {
      var _a;
      const position = (_a = props.getPos) == null ? void 0 : _a.call(props);
      if (typeof position !== "number")
        return 1;
      let index = 0;
      props.editor.state.doc.nodesBetween(0, position, (node) => {
        if (node.type.name === "dropdownBlank")
          index += 1;
      });
      return Math.max(1, index + 1);
    });
    const optionsTitle = computed(
      () => options.value.length ? `候选项：${options.value.map((option) => option.text).join(" / ")}` : "暂无候选项"
    );
    const ariaLabel = computed(() => `下拉空 ${sequence.value}，${optionsTitle.value}`);
    const handleClick = () => {
      var _a, _b;
      (_b = (_a = props.extension.options).onDropdownBlankClick) == null ? void 0 : _b.call(_a, {
        type: "dropdownBlank",
        id: props.node.attrs.id,
        data: options.value.length ? options.value : null
      });
    };
    return (_ctx, _cache) => {
      return openBlock(), createBlock(unref(NodeViewWrapper), {
        as: "span",
        class: "dropdown-blank-wrapper",
        "data-type": typeName$1,
        "data-id": _ctx.node.attrs.id || ""
      }, {
        default: withCtx(() => [
          createElementVNode("span", {
            class: "dropdown-blank-chip",
            role: "button",
            tabindex: "-1",
            "aria-label": ariaLabel.value,
            title: optionsTitle.value,
            onClick: handleClick
          }, [
            createElementVNode("span", _hoisted_2$a, "下拉空 " + toDisplayString(sequence.value), 1),
            _cache[0] || (_cache[0] = createElementVNode("span", {
              class: "dropdown-blank-chevron",
              "aria-hidden": "true"
            }, "▾", -1))
          ], 8, _hoisted_1$d),
          options.value.length ? (openBlock(), createElementBlock("span", _hoisted_3$9, toDisplayString(options.value.map((option) => option.text).join(" / ")), 1)) : createCommentVNode("", true)
        ]),
        _: 1
      }, 8, ["data-id"]);
    };
  }
});
const DropdownBlankNode_vue_vue_type_style_index_0_scoped_77a576c9_lang = "";
const DropdownBlankNode = /* @__PURE__ */ _export_sfc(_sfc_main$g, [["__scopeId", "data-v-77a576c9"]]);
function hasDropdownBlankNode(doc) {
  var _a;
  let found = false;
  (_a = doc == null ? void 0 : doc.descendants) == null ? void 0 : _a.call(doc, (node) => {
    var _a2;
    if (((_a2 = node == null ? void 0 : node.type) == null ? void 0 : _a2.name) === "dropdownBlank") {
      found = true;
      return false;
    }
    return void 0;
  });
  return found;
}
function editorHasDropdownBlank(editor) {
  var _a;
  return hasDropdownBlankNode((_a = editor == null ? void 0 : editor.state) == null ? void 0 : _a.doc);
}
const DropdownBlank = Node.create({
  name: "dropdownBlank",
  inline: true,
  group: "inline",
  atom: true,
  draggable: false,
  addOptions() {
    return {
      getDropdownBlanks: () => ({}),
      onDropdownBlankClick: void 0
    };
  },
  addAttributes() {
    return {
      id: { default: null }
    };
  },
  parseHTML() {
    return [
      {
        tag: 'span[data-type="dropdown-blank"]',
        getAttrs: (node) => ({
          id: node.getAttribute("data-id") || null
        })
      }
    ];
  },
  renderHTML({ HTMLAttributes }) {
    return [
      "span",
      mergeAttributes(HTMLAttributes, {
        "data-type": "dropdown-blank",
        "data-id": HTMLAttributes.id || ""
      })
    ];
  },
  addNodeView() {
    return VueNodeViewRenderer(DropdownBlankNode);
  },
  addCommands() {
    return {
      insertDropdownBlank: (id) => ({ chain }) => chain().insertContent({ type: this.name, attrs: { id } }).run()
    };
  }
});
registerTransformer("dropdownBlank", {
  toTiptap: (child) => ({
    type: "dropdownBlank",
    attrs: { id: child.id }
  }),
  toPortableText: (node) => {
    var _a;
    return {
      _type: "dropdownBlank",
      id: (_a = node.attrs) == null ? void 0 : _a.id
    };
  }
});
const ID_PREFIX = {
  HIGHLIGHT: "high",
  // 高亮模块
  SQUARE: "sq",
  // 句子方块
  WORD_BLANK: "wb",
  // 词汇填空模块
  DROPDOWN_BLANK: "dropdown",
  // 下拉选词填空模块
  NORMAL_BLANK: "nb",
  // 普通填空模块
  BLANK: "blank",
  // 字符格空白块
  PARAGRAPH: "parag",
  // 段落锚点
  CONTENT_OPTION: "copt"
  // 选项模块
};
const ID_RANDOM_LENGTH = 8;
function createRandomSuffix() {
  let suffix = "";
  while (suffix.length < ID_RANDOM_LENGTH) {
    suffix += Math.random().toString(36).slice(2);
  }
  return suffix.slice(0, ID_RANDOM_LENGTH);
}
function parseIdNumber(id, prefix) {
  const regex = new RegExp(`^${prefix}-(\\d+)$`);
  const match = id.match(regex);
  if (match) {
    const num = parseInt(match[1], 10);
    return isNaN(num) ? 0 : num;
  }
  return 0;
}
function scanMaxIdNumber(editor, prefix) {
  let maxNum = 0;
  if (!editor || !editor.state)
    return maxNum;
  const { doc } = editor.state;
  doc.descendants((node) => {
    if (node.attrs && node.attrs.id) {
      const num = parseIdNumber(node.attrs.id, prefix);
      if (num > maxNum)
        maxNum = num;
    }
    if (node.marks) {
      node.marks.forEach((mark) => {
        if (mark.attrs && mark.attrs.id) {
          const num = parseIdNumber(mark.attrs.id, prefix);
          if (num > maxNum)
            maxNum = num;
        }
      });
    }
  });
  return maxNum;
}
function generateNextId(editor, moduleType) {
  const prefix = ID_PREFIX[moduleType];
  const maxNum = scanMaxIdNumber(editor, prefix);
  const nextNum = maxNum + 1;
  const limitedNum = Math.min(nextNum, 999);
  const formattedNum = String(limitedNum).padStart(3, "0");
  return `${prefix}-${formattedNum}`;
}
function collectExistingIds(editor) {
  const ids = /* @__PURE__ */ new Set();
  if (!editor || !editor.state)
    return ids;
  editor.state.doc.descendants((node) => {
    if (node.attrs && node.attrs.id)
      ids.add(String(node.attrs.id));
    if (node.marks) {
      node.marks.forEach((mark) => {
        if (mark.attrs && mark.attrs.id)
          ids.add(String(mark.attrs.id));
      });
    }
  });
  return ids;
}
function generateRandomId(editor, moduleType) {
  const prefix = ID_PREFIX[moduleType];
  const existing = collectExistingIds(editor);
  let id = `${prefix}-${createRandomSuffix()}`;
  let attempt = 0;
  while (existing.has(id) && attempt < 20) {
    id = `${prefix}-${createRandomSuffix()}`;
    attempt += 1;
  }
  return id;
}
function generateStandaloneId(moduleType) {
  return `${ID_PREFIX[moduleType]}-${createRandomSuffix()}`;
}
function createRandomIdGenerator(moduleType) {
  return (editor) => generateRandomId(editor, moduleType);
}
function createIdGenerator(moduleType) {
  return (editor) => generateNextId(editor, moduleType);
}
const generateHighlightId = createIdGenerator("HIGHLIGHT");
const generateSquareId = createIdGenerator("SQUARE");
const generateWordBlankId = createIdGenerator("WORD_BLANK");
const generateDropdownBlankId = createIdGenerator("DROPDOWN_BLANK");
const generateNormalBlankId = createRandomIdGenerator("NORMAL_BLANK");
const generateBlankId = createIdGenerator("BLANK");
const generateParagraphId = createIdGenerator("PARAGRAPH");
const _hoisted_1$c = ["aria-label", "title"];
const typeName = "normal-blank";
const _sfc_main$f = /* @__PURE__ */ defineComponent({
  __name: "NormalBlankNode",
  props: nodeViewProps,
  setup(__props) {
    const props = __props;
    const isExample = computed(() => props.node.attrs.variant === "example");
    const exampleText = computed(() => props.node.attrs.text || "");
    const fallbackId = ref("");
    const label = computed(() => {
      if (isExample.value)
        return exampleText.value;
      const id = props.node.attrs.id;
      if (id)
        return String(id);
      if (!fallbackId.value)
        fallbackId.value = generateStandaloneId("NORMAL_BLANK");
      return fallbackId.value;
    });
    const handleClick = () => {
      var _a, _b;
      const payload = {
        type: "normalBlank",
        id: props.node.attrs.id,
        variant: props.node.attrs.variant || void 0,
        text: props.node.attrs.text || void 0
      };
      (_b = (_a = props.extension.options).onNormalBlankClick) == null ? void 0 : _b.call(_a, payload);
    };
    const restoreText = () => {
      var _a;
      const position = (_a = props.getPos) == null ? void 0 : _a.call(props);
      if (typeof position !== "number")
        return;
      props.editor.commands.restoreExampleBlank(position);
    };
    return (_ctx, _cache) => {
      return openBlock(), createBlock(unref(NodeViewWrapper), {
        as: "span",
        class: "normal-blank-wrapper",
        "data-type": typeName,
        "data-id": _ctx.node.attrs.id || "",
        "data-variant": _ctx.node.attrs.variant || void 0
      }, {
        default: withCtx(() => [
          createElementVNode("span", {
            class: normalizeClass(["normal-blank-chip", { "is-selected": _ctx.selected, "is-example": isExample.value }]),
            role: "button",
            tabindex: "-1",
            "aria-label": label.value,
            title: label.value,
            contenteditable: "false",
            onClick: handleClick
          }, [
            createTextVNode(toDisplayString(label.value) + " ", 1),
            isExample.value ? (openBlock(), createElementBlock("button", {
              key: 0,
              type: "button",
              class: "normal-blank-restore",
              title: "恢复文字",
              "aria-label": "恢复文字",
              onMousedown: _cache[0] || (_cache[0] = withModifiers(() => {
              }, ["prevent", "stop"])),
              onClick: withModifiers(restoreText, ["prevent", "stop"])
            }, " x ", 32)) : createCommentVNode("", true)
          ], 10, _hoisted_1$c)
        ]),
        _: 1
      }, 8, ["data-id", "data-variant"]);
    };
  }
});
const NormalBlankNode_vue_vue_type_style_index_0_scoped_972347e5_lang = "";
const NormalBlankNode = /* @__PURE__ */ _export_sfc(_sfc_main$f, [["__scopeId", "data-v-972347e5"]]);
const NormalBlank = Node.create({
  name: "normalBlank",
  inline: true,
  group: "inline",
  atom: true,
  draggable: false,
  addOptions() {
    return {
      onNormalBlankClick: void 0,
      getNormalBlankStartIndex: void 0,
      getNormalBlankSequenceRevision: void 0
    };
  },
  addAttributes() {
    return {
      id: { default: null },
      variant: { default: null },
      text: { default: null }
    };
  },
  parseHTML() {
    return [
      {
        tag: 'span[data-type="normal-blank"]',
        getAttrs: (node) => ({
          id: node.getAttribute("data-id") || null,
          variant: node.getAttribute("data-variant") || null,
          text: node.getAttribute("data-text") || null
        })
      }
    ];
  },
  renderHTML({ HTMLAttributes }) {
    return [
      "span",
      mergeAttributes(HTMLAttributes, {
        "data-type": "normal-blank",
        "data-id": HTMLAttributes.id || "",
        "data-variant": HTMLAttributes.variant || void 0,
        "data-text": HTMLAttributes.text || void 0
      })
    ];
  },
  addNodeView() {
    return VueNodeViewRenderer(NormalBlankNode);
  },
  addCommands() {
    return {
      insertNormalBlank: (id) => ({ chain }) => chain().insertContent({ type: this.name, attrs: { id } }).run(),
      markExampleBlank: (id, text) => ({ state, chain }) => {
        const { from, to, empty } = state.selection;
        const selectedText = (text ?? state.doc.textBetween(from, to, " ")).replace(/\u00A0/g, " ").trim();
        if (empty || !selectedText)
          return false;
        return chain().focus().insertContentAt({ from, to }, {
          type: this.name,
          attrs: { id, variant: "example", text: selectedText }
        }).run();
      },
      restoreExampleBlank: (pos) => ({ state, chain }) => {
        const node = state.doc.nodeAt(pos);
        if (!node || node.type.name !== this.name || node.attrs.variant !== "example")
          return false;
        return chain().focus().insertContentAt(
          { from: pos, to: pos + node.nodeSize },
          node.attrs.text || ""
        ).run();
      }
    };
  },
  addKeyboardShortcuts() {
    const restoreExampleBlank = (direction) => ({ editor }) => {
      const { state } = editor;
      const { selection } = state;
      if (selection instanceof NodeSelection && selection.node.type.name === this.name && selection.node.attrs.variant === "example") {
        return editor.chain().focus().insertContentAt(
          { from: selection.from, to: selection.to },
          selection.node.attrs.text || ""
        ).run();
      }
      if (!selection.empty)
        return false;
      const pos = direction === "before" ? selection.$from.pos - 1 : selection.$from.pos;
      const node = direction === "before" ? selection.$from.nodeBefore : selection.$from.nodeAfter;
      if (!node || node.type.name !== this.name || node.attrs.variant !== "example")
        return false;
      return editor.commands.restoreExampleBlank(pos);
    };
    return {
      Backspace: restoreExampleBlank("before"),
      Delete: restoreExampleBlank("after")
    };
  }
});
registerTransformer("normalBlank", {
  toTiptap: (child) => ({
    type: "normalBlank",
    attrs: {
      id: child.id,
      variant: child.variant || null,
      text: child.text || null
    }
  }),
  toPortableText: (node) => {
    var _a, _b, _c, _d;
    if (((_a = node.attrs) == null ? void 0 : _a.variant) === "example") {
      return {
        _type: "normalBlank",
        variant: "example",
        id: (_b = node.attrs) == null ? void 0 : _b.id,
        text: ((_c = node.attrs) == null ? void 0 : _c.text) || ""
      };
    }
    return {
      _type: "normalBlank",
      id: (_d = node.attrs) == null ? void 0 : _d.id
    };
  }
});
class WXETableView extends TableView {
  constructor(node, cellMinWidth) {
    super(node, cellMinWidth);
    this.dom.classList.add("WXE-table-wrapper");
    if (this.table) {
      this.table.classList.add("WXE-table");
    }
    const widgetsContainer = document.createElement("div");
    widgetsContainer.className = "WXE-table-widgets";
    widgetsContainer.style.cssText = "position:absolute;top:0;left:0;right:0;bottom:0;pointer-events:none;";
    this.dom.style.position = "relative";
    this.dom.appendChild(widgetsContainer);
  }
}
const WXETableKeyboard = Extension.create({
  name: "WXETableKeyboard",
  addKeyboardShortcuts() {
    return {
      /**
       * Tab → 跳到下一个单元格
       * 在最后一格按 Tab → 自动追加新行（prosemirror-tables 内置行为）
       */
      Tab: () => this.editor.commands.command(
        ({ state, dispatch, view }) => goToNextCell(1)(state, dispatch, view)
      ),
      /**
       * Shift-Tab → 跳到上一个单元格
       */
      "Shift-Tab": () => this.editor.commands.command(
        ({ state, dispatch, view }) => goToNextCell(-1)(state, dispatch, view)
      ),
      /**
       * Enter → 在表格单元格内换行（hardBreak），而不是创建新段落
       * 与 BlockNote / Notion 行为一致
       */
      Enter: () => {
        const { empty, $head } = this.editor.state.selection;
        if (!empty)
          return false;
        for (let d = $head.depth; d > 0; d--) {
          const name = $head.node(d).type.name;
          if (name === "tableCell" || name === "tableHeader") {
            this.editor.commands.insertContent({ type: "hardBreak" });
            return true;
          }
        }
        return false;
      },
      /**
       * Backspace → 光标在单元格段落开头时，阻止删除表格
       * 与 BlockNote 行为一致
       */
      Backspace: () => {
        const { empty, $head } = this.editor.state.selection;
        if (!empty || $head.parentOffset !== 0)
          return false;
        const parent = $head.node($head.depth - 1);
        if (parent && (parent.type.name === "tableCell" || parent.type.name === "tableHeader")) {
          return true;
        }
        return false;
      }
    };
  }
});
const WXETable = Table.configure({
  resizable: true,
  lastColumnResizable: true,
  allowTableNodeSelection: true,
  HTMLAttributes: { class: "WXE-table" }
}).extend({
  addNodeView() {
    return ({ node }) => new WXETableView(node, 35);
  }
});
const CustomTableRow = TableRow.extend({
  addAttributes() {
    var _a;
    return {
      ...(_a = this.parent) == null ? void 0 : _a.call(this),
      height: {
        default: null,
        parseHTML: (element) => element.style.height || null,
        renderHTML: (attributes) => {
          if (!attributes.height)
            return {};
          return { style: `height: ${attributes.height} !important;` };
        }
      }
    };
  }
});
const CustomTableCell = TableCell.extend({
  addAttributes() {
    var _a;
    return {
      ...(_a = this.parent) == null ? void 0 : _a.call(this),
      backgroundColor: {
        default: null,
        parseHTML: (element) => element.style.backgroundColor || null,
        renderHTML: (attributes) => {
          if (!attributes.backgroundColor)
            return {};
          return { style: `background-color: ${attributes.backgroundColor}` };
        }
      },
      verticalAlign: {
        default: null,
        parseHTML: (element) => element.style.verticalAlign || null,
        renderHTML: (attributes) => {
          if (!attributes.verticalAlign)
            return {};
          return { style: `vertical-align: ${attributes.verticalAlign}` };
        }
      }
    };
  }
});
const CustomTableHeader = TableHeader.extend({
  addAttributes() {
    var _a;
    return {
      ...(_a = this.parent) == null ? void 0 : _a.call(this),
      backgroundColor: {
        default: null,
        parseHTML: (element) => element.style.backgroundColor || null,
        renderHTML: (attributes) => {
          if (!attributes.backgroundColor)
            return {};
          return { style: `background-color: ${attributes.backgroundColor}` };
        }
      },
      verticalAlign: {
        default: null,
        parseHTML: (element) => element.style.verticalAlign || null,
        renderHTML: (attributes) => {
          if (!attributes.verticalAlign)
            return {};
          return { style: `vertical-align: ${attributes.verticalAlign}` };
        }
      }
    };
  }
});
const TableExtensions = [
  WXETable,
  // name: 'table' — 驱动器用此匹配 enabledTools
  WXETableKeyboard,
  // name: 'WXETableKeyboard' — 键盘行为扩展
  CustomTableRow,
  CustomTableHeader,
  CustomTableCell
];
const ColumnsNode_vue_vue_type_style_index_0_lang = "";
const _hoisted_1$b = ["onMousedown"];
const _sfc_main$e = {
  __name: "ColumnsNode",
  props: nodeViewProps,
  setup(__props) {
    const props = __props;
    const layout = computed(() => {
      return parseColumnsLayout(props.node.attrs.layout, props.node.childCount || 2);
    });
    const wrapperStyles = computed(() => {
      const styles = {};
      layout.value.forEach((width, index) => {
        styles[`--wxe-col-${index + 1}`] = width + "%";
      });
      return styles;
    });
    const resizerPositions = computed(() => {
      const positions = [];
      let current = 0;
      for (let i2 = 0; i2 < layout.value.length - 1; i2++) {
        current += layout.value[i2];
        positions.push(current);
      }
      return positions;
    });
    const isResizing = ref(false);
    let startX = 0;
    let startLayout = [];
    let containerWidth = 0;
    let currentResizerIndex = 0;
    const startResize = (e2, index) => {
      e2.preventDefault();
      isResizing.value = true;
      startX = e2.clientX;
      startLayout = [...layout.value];
      currentResizerIndex = index;
      const container = e2.target.closest(".wxe-columns-wrapper");
      containerWidth = container.getBoundingClientRect().width;
      document.addEventListener("mousemove", onMouseMove);
      document.addEventListener("mouseup", onMouseUp);
      document.body.style.userSelect = "none";
      document.body.style.cursor = "col-resize";
    };
    const onMouseMove = (e2) => {
      if (!isResizing.value)
        return;
      const dx = e2.clientX - startX;
      const percentChange = dx / containerWidth * 100;
      let newLeftWidth = startLayout[currentResizerIndex] + percentChange;
      let newRightWidth = startLayout[currentResizerIndex + 1] - percentChange;
      const minWidth = 5;
      if (newLeftWidth < minWidth) {
        newLeftWidth = minWidth;
        newRightWidth = startLayout[currentResizerIndex] + startLayout[currentResizerIndex + 1] - minWidth;
      } else if (newRightWidth < minWidth) {
        newRightWidth = minWidth;
        newLeftWidth = startLayout[currentResizerIndex] + startLayout[currentResizerIndex + 1] - minWidth;
      }
      const newLayout = [...startLayout];
      newLayout[currentResizerIndex] = newLeftWidth;
      newLayout[currentResizerIndex + 1] = newRightWidth;
      props.updateAttributes({
        layout: newLayout
      });
    };
    const onMouseUp = () => {
      isResizing.value = false;
      document.removeEventListener("mousemove", onMouseMove);
      document.removeEventListener("mouseup", onMouseUp);
      document.body.style.userSelect = "";
      document.body.style.cursor = "";
    };
    return (_ctx, _cache) => {
      return openBlock(), createBlock(unref(NodeViewWrapper), {
        as: "div",
        class: "wxe-columns-wrapper",
        style: normalizeStyle(wrapperStyles.value)
      }, {
        default: withCtx(() => [
          createVNode(unref(NodeViewContent), {
            as: "div",
            class: "wxe-columns-content"
          }),
          (openBlock(true), createElementBlock(Fragment$1, null, renderList(resizerPositions.value, (pos, index) => {
            return openBlock(), createElementBlock("div", {
              key: index,
              class: "wxe-columns-resizer",
              onMousedown: ($event) => startResize($event, index),
              style: normalizeStyle({ left: pos + "%" })
            }, [..._cache[0] || (_cache[0] = [
              createElementVNode("div", { class: "resizer-handle" }, null, -1)
            ])], 44, _hoisted_1$b);
          }), 128))
        ]),
        _: 1
      }, 8, ["style"]);
    };
  }
};
function getDomColumnCount(element) {
  const directColumns = Array.from(element.children).filter(
    (child) => child.getAttribute("data-type") === "column"
  );
  return directColumns.length || 2;
}
const Columns = Node.create({
  name: "columns",
  group: "block",
  content: "column+",
  isolating: true,
  addAttributes() {
    return {
      _key: {
        default: null
      },
      layout: {
        default: getDefaultColumnsLayout(2),
        parseHTML: (element) => {
          const layoutStr = element.getAttribute("data-layout");
          return parseColumnsLayout(layoutStr, getDomColumnCount(element));
        }
      }
    };
  },
  parseHTML() {
    return [
      { tag: 'div[data-type="columns"]' }
    ];
  },
  renderHTML({ HTMLAttributes }) {
    const attrs = { ...HTMLAttributes };
    if (attrs.layout && Array.isArray(attrs.layout)) {
      attrs["data-layout"] = JSON.stringify(attrs.layout);
      delete attrs.layout;
    }
    return ["div", mergeAttributes(attrs, { "data-type": "columns" }), 0];
  },
  addNodeView() {
    return VueNodeViewRenderer(_sfc_main$e);
  }
});
registerTransformer("columns", {
  toTiptap: (block, context) => {
    var _a;
    const sourceColumns = Array.isArray(block.columns) && block.columns.length ? block.columns : [{}];
    const columnCount = sourceColumns.length;
    const layout = parseColumnsLayout(((_a = block.styles) == null ? void 0 : _a.layout) || block.layout, columnCount);
    return {
      type: "columns",
      attrs: {
        _key: block._key,
        layout
      },
      content: sourceColumns.map((col) => {
        var _a2;
        const children2 = context.convertChildren((col == null ? void 0 : col.children) || [], "block");
        return {
          type: "column",
          attrs: {
            verticalAlign: ((_a2 = col == null ? void 0 : col.styles) == null ? void 0 : _a2.verticalAlign) || (col == null ? void 0 : col.verticalAlign) || "top"
          },
          // `column` 的 content 是 `block+`：空列会被 Tiptap 宽松加载成非法节点，
          // 之后任何编辑触发 key 分配（setNodeMarkup）都会抛
          // "Invalid content for node type column"，因此补一个空段落。
          content: children2.length ? children2 : [{ type: "paragraph" }]
        };
      })
    };
  },
  toPortableText: (node, context) => {
    var _a, _b;
    const columnsData = {
      _type: "columns",
      _key: (_a = node.attrs) == null ? void 0 : _a._key,
      columns: (node.content || []).map((col) => {
        var _a2, _b2;
        return {
          _type: "column",
          styles: {
            verticalAlign: ((_a2 = col.attrs) == null ? void 0 : _a2.verticalAlign) || "top"
          },
          verticalAlign: ((_b2 = col.attrs) == null ? void 0 : _b2.verticalAlign) || "top",
          children: context.convertChildren(col.content || [], "block")
        };
      })
    };
    if ((_b = node.attrs) == null ? void 0 : _b.layout) {
      columnsData.styles = {
        layout: node.attrs.layout
      };
      columnsData.layout = node.attrs.layout;
    }
    return columnsData;
  }
});
const Column = Node.create({
  name: "column",
  group: "block",
  content: "block+",
  isolating: true,
  addAttributes() {
    return {
      verticalAlign: {
        default: "top",
        parseHTML: (element) => element.getAttribute("data-valign") || "top",
        renderHTML: (attributes) => {
          if (attributes.verticalAlign === "top" || !attributes.verticalAlign) {
            return {};
          }
          return { "data-valign": attributes.verticalAlign };
        }
      }
    };
  },
  parseHTML() {
    return [
      {
        tag: 'div[data-type="column"]',
        contentElement: (element) => {
          return element.querySelector(".wxe-column-inner") || element;
        }
      }
    ];
  },
  renderHTML({ HTMLAttributes }) {
    return ["div", mergeAttributes(HTMLAttributes, { "data-type": "column" }), ["div", { class: "wxe-column-inner" }, 0]];
  }
});
const Z = (a) => `<img src="${a}" class="sym-img" />`, i = (a, h2) => ({ display: a, command: h2 !== void 0 ? h2 : a }), e = (a, h2, s) => ({ display: a, command: h2 !== void 0 ? h2 : a, type: s });
function W(a) {
  return [i("∑", a["2_01"]), i("∫", a["2_02"]), i("∏", a["2_03"]), i("∭", a["2_04"]), i("∐", a["2_05"]), i("∬", a["2_06"]), i("⋃", a["2_07"]), i("∲", a["2_08"]), i("⋂", a["2_09"]), i("∯", a["2_10"]), i("⋁", a["2_11"]), i("∰", a["2_12"]), i("⋀", a["2_13"])];
}
function Y(a) {
  return [e("d", a["4_3"], "op"), e("∂", a["4_4"], "op")];
}
const J = [[e("＋", void 0, "op"), e("/", void 0, "op"), e("×", void 0, "op"), e("±", void 0, "op"), e("−", void 0, "op"), e("÷", void 0, "op")], [e("≤", void 0, "rel"), e("∪", void 0, "set"), e("∈", void 0, "set"), e("∩", void 0, "set"), e("≰", "\\nleqslant", "rel"), e("⊂", void 0, "set")], [e("π", void 0, "const"), e("φ", void 0, "const"), e("∞", void 0, "const"), e("θ", void 0, "const"), e("α", void 0, "const"), e("β", void 0, "const")]], k = [e("+", void 0, "op"), e("-", void 0, "op"), e("±", void 0, "op"), e("∓", "\\mp", "op"), e("·", void 0, "op"), e("·", "\\centerdot", "op"), e("•", "\\bullet", "op"), e("∗", "\\ast", "op"), e("∘", void 0, "op"), e("×", void 0, "op"), e("÷", void 0, "op"), e(":", "\\colon", "op"), e("％", "\\%", "op"), e("⊙", void 0, "op"), e("⊕", void 0, "op"), e("°F", "{}^{\\circ}\\mathrm{F}", "op"), e("°C", "{}^{\\circ}\\mathrm{C}", "op")], y = [e("∩", void 0, "set"), e("∪", void 0, "set"), e("∃", void 0, "set"), e("∀", void 0, "set"), e("∅", void 0, "set"), e("∨", void 0, "set"), e("∧", void 0, "set"), e("¬", void 0, "set"), e("⊥", void 0, "set"), e("⊤", void 0, "set")], w = [e("∞", void 0, "const"), e("′", void 0, "const"), e("△", void 0, "const"), e("▽", void 0, "const")], C = [e("∠", void 0, "op"), e("∡", void 0, "op"), e("//", "//", "op"), e("⊥", void 0, "op"), e("∵", void 0, "op"), e("∴", void 0, "op"), e("⋯", void 0, "op"), e("⋮", void 0, "op"), e("⋱", "\\ddots", "op"), e("√", void 0, "op"), e("∛", "\\sqrt[3]{\\placeholder{}}", "op"), e("∜", "\\sqrt[4]{\\placeholder{}}", "op"), e("∦", "\\nparallel", "op")], O = ["‰", "‱"].map((a) => e(a, void 0, "op")), ee = [k, y, w, C, O], H = [e("══", "\\xlongequal[长等号]{长等号}", "rel"), e("=", "=", "rel"), e("≡", void 0, "rel"), e("≠", void 0, "rel"), e("∼", void 0, "rel"), e("∽", "\\backsim", "rel"), e("≃", void 0, "rel"), e("≈", void 0, "rel"), e("≅", void 0, "rel"), e("≅", void 0, "rel"), e("≍", void 0, "rel"), e("≇", void 0, "rel"), e("≉", "\\not\\approx", "rel")], S = [e(">", void 0, "rel"), e("<", void 0, "rel"), e("⊀", "\\nprec", "rel"), e("⊁", "\\nsucc", "rel"), e("≫", void 0, "rel"), e("≪", void 0, "rel"), e("≥", void 0, "rel"), e("≤", void 0, "rel"), e("≰", "\\nleqslant", "rel"), e("≱", "\\ngeqslant", "rel"), e("∝", void 0, "rel")], v = [e("∈", void 0, "set"), e("∃", void 0, "set"), e("∉", void 0, "set"), e("⊆", void 0, "set"), e("⊈", void 0, "set"), e("⊉", void 0, "set"), e("⊂", void 0, "set"), e("⊃", void 0, "set"), e("⊄", "\\not\\subset", "set"), e("⊇", void 0, "set"), e("⊅", "\\not\\supset", "set"), e("⊊", "\\subsetneq", "set"), e("⊋", "\\supsetneq", "set")], A = [e("◁", void 0, "rel"), e("▷", void 0, "rel"), e("⊴", void 0, "rel"), e("⊵", void 0, "rel"), e("∧", void 0, "rel"), e("∨", void 0, "rel"), e("≜", void 0, "rel")], ae = [H, S, v, A], q = [e("←", "\\leftarrow", "arrow"), e("→", "\\rightarrow", "arrow"), e("↔", "\\leftrightarrow", "arrow"), e("↑", "\\uparrow", "arrow"), e("↓", "\\downarrow", "arrow"), e("↕", "\\updownarrow", "arrow"), e("⤢", "\\mathrm{⤢}", "arrow"), e("⤡", "\\mathrm{⤡}", "arrow"), e("⇄", "\\rightleftarrows", "arrow"), e("↗", "\\nearrow", "arrow"), e("↘", "\\searrow", "arrow"), e("↙", "\\swarrow", "arrow"), e("↖", "\\nwarrow", "arrow"), e("⇐", "\\Leftarrow", "arrow"), e("⇒", "\\Rightarrow", "arrow"), e("⇔", "\\Leftrightarrow", "arrow"), e("⇑", "\\Uparrow", "arrow"), e("⇓", "\\Downarrow", "arrow"), e("⇕", "\\Updownarrow", "arrow"), e("⇆", "\\leftrightarrows", "arrow"), e("⇍", "\\nLeftarrow", "arrow"), e("⇏", "\\nRightarrow", "arrow"), e("⇎", "\\nLeftrightarrow", "arrow")], N = [e("⟵", "\\longleftarrow", "arrow"), e("⟶", "\\longrightarrow", "arrow"), e("⟷", "\\longleftrightarrow", "arrow"), e("⟸", "\\Longleftarrow", "arrow"), e("⟹", "\\Longrightarrow", "arrow"), e("⟺", "\\Longleftrightarrow", "arrow"), e("↞", "\\twoheadleftarrow", "arrow"), e("↠", "\\twoheadrightarrow", "arrow"), e("↢", "\\leftarrowtail", "arrow"), e("↣", "\\rightarrowtail", "arrow"), e("⇋", "\\leftrightharpoons", "arrow"), e("⇌", "\\rightleftharpoons", "arrow"), e("⇊", "\\downdownarrows", "arrow"), e("⇈", "\\upuparrows", "arrow"), e("↤", "\\mathrm{↤}", "arrow")], B = [e("↼", "\\leftharpoonup", "arrow"), e("↽", "\\leftharpoondown", "arrow"), e("⇀", "\\rightharpoonup", "arrow"), e("⇁", "\\rightharpoondown", "arrow"), e("↩", "\\hookleftarrow", "arrow"), e("↪", "\\hookrightarrow", "arrow"), e("↫", "\\looparrowleft", "arrow"), e("↬", "\\looparrowright", "arrow"), e("↭", "\\leftrightsquigarrow", "arrow"), e("⇝", "\\rightsquigarrow", "arrow"), e("⇃", "\\downharpoonleft", "arrow"), e("⇂", "\\downharpoonright", "arrow")], F = [e("⌞", "\\llcorner", "arrow"), e("⌟", "\\lrcorner", "arrow"), e("⌜", "\\ulcorner", "arrow"), e("⌝", "\\urcorner", "arrow"), e("↶", "\\curvearrowleft", "arrow"), e("↷", "\\curvearrowright", "arrow"), e("↺", "\\circlearrowleft", "arrow"), e("↻", "\\circlearrowright", "arrow"), e("↭", "\\leftrightsquigarrow", "arrow"), e("⇝", "\\rightsquigarrow", "arrow"), e("↰", "\\Lsh", "arrow"), e("↱", "\\Rsh", "arrow"), e("↲", "\\mathrm{↲}", "arrow"), e("↳", "\\mathrm{↳}", "arrow"), e("⟵", "\\longleftarrow", "arrow"), e("⟶", "\\longrightarrow", "arrow")], te = [q, N, B, F], c = (a) => `<span style="color:#4a7fb5;">${a}</span>`, j = [e(c("Α"), "A", "greek"), e(c("Κ"), "K", "greek"), e(c("Τ"), "T", "greek"), e("α", void 0, "greek"), e("κ", void 0, "greek"), e("τ", void 0, "greek"), e(c("Β"), "B", "greek"), e(c("Λ"), "\\Lambda", "greek"), e(c("Υ"), "\\Upsilon", "greek"), e("β", void 0, "greek"), e("λ", void 0, "greek"), e("υ", void 0, "greek"), e(c("Γ"), "\\Gamma", "greek"), e(c("Μ"), "M", "greek"), e(c("Φ"), "\\Phi", "greek"), e("γ", void 0, "greek"), e("μ", void 0, "greek"), e("φ", "\\varphi", "greek"), e(c("Δ"), "\\Delta", "greek"), e(c("Ν"), "N", "greek"), e(c("Χ"), "X", "greek"), e("δ", void 0, "greek"), e("ν", void 0, "greek"), e("χ", void 0, "greek"), e(c("Ε"), "E", "greek"), e(c("Ξ"), "\\Xi", "greek"), e(c("Ψ"), "\\Psi", "greek"), e("ε", "\\varepsilon", "greek"), e("ξ", void 0, "greek"), e("ψ", void 0, "greek"), e(c("Ζ"), "Z", "greek"), e(c("Ο"), "O", "greek"), e(c("Ω"), "\\Omega", "greek"), e("ζ", void 0, "greek"), e("ο", "o", "greek"), e("ω", void 0, "greek"), e(c("Η"), "H", "greek"), e(c("Π"), "\\Pi", "greek"), e("ε", void 0, "greek"), e("η", void 0, "greek"), e("π", void 0, "greek"), e("ϑ", "\\vartheta", "greek"), e(c("Θ"), "\\Theta", "greek"), e(c("Ρ"), "P", "greek"), e("ϖ", "\\varpi", "greek"), e("θ", void 0, "greek"), e("ρ", void 0, "greek"), e("ϱ", "\\varrho", "greek"), e(c("Ι"), "I", "greek"), e(c("Σ"), "\\Sigma", "greek"), e("ς", "\\varsigma", "greek"), e("ι", void 0, "greek"), e("σ", void 0, "greek"), e("ϕ", void 0, "greek")], D = "KaTeX_AMS", m = (a) => `<span style="font-family:${D};">${a}</span>`, T = [e(m("A"), "\\mathbb{A}", "greek"), e(m("J"), "\\mathbb{J}", "greek"), e(m("S"), "\\mathbb{S}", "greek"), e(m("B"), "\\mathbb{B}", "greek"), e(m("K"), "\\mathbb{K}", "greek"), e(m("T"), "\\mathbb{T}", "greek"), e(m("C"), "\\mathbb{C}", "greek"), e(m("L"), "\\mathbb{L}", "greek"), e(m("U"), "\\mathbb{U}", "greek"), e(m("D"), "\\mathbb{D}", "greek"), e(m("M"), "\\mathbb{M}", "greek"), e(m("V"), "\\mathbb{V}", "greek"), e(m("E"), "\\mathbb{E}", "greek"), e(m("N"), "\\mathbb{N}", "greek"), e(m("W"), "\\mathbb{W}", "greek"), e(m("F"), "\\mathbb{F}", "greek"), e(m("O"), "\\mathbb{O}", "greek"), e(m("X"), "\\mathbb{X}", "greek"), e(m("G"), "\\mathbb{G}", "greek"), e(m("P"), "\\mathbb{P}", "greek"), e(m("Y"), "\\mathbb{Y}", "greek"), e(m("H"), "\\mathbb{H}", "greek"), e(m("Q"), "\\mathbb{Q}", "greek"), e(m("Z"), "\\mathbb{Z}", "greek"), e(m("I"), "\\mathbb{I}", "greek"), e(m("R"), "\\mathbb{R}", "greek")], E = "KaTeX_Caligraphic", n = (a) => `<span style="font-family:${E};">${a}</span>`, P = [e(n("A"), "\\mathcal{A}", "greek"), e(n("J"), "\\mathcal{J}", "greek"), e(n("S"), "\\mathcal{S}", "greek"), e(n("B"), "\\mathcal{B}", "greek"), e(n("K"), "\\mathcal{K}", "greek"), e(n("T"), "\\mathcal{T}", "greek"), e(n("C"), "\\mathcal{C}", "greek"), e(n("L"), "\\mathcal{L}", "greek"), e(n("U"), "\\mathcal{U}", "greek"), e(n("D"), "\\mathcal{D}", "greek"), e(n("M"), "\\mathcal{M}", "greek"), e(n("V"), "\\mathcal{V}", "greek"), e(n("E"), "\\mathcal{E}", "greek"), e(n("N"), "\\mathcal{N}", "greek"), e(n("W"), "\\mathcal{W}", "greek"), e(n("F"), "\\mathcal{F}", "greek"), e(n("O"), "\\mathcal{O}", "greek"), e(n("X"), "\\mathcal{X}", "greek"), e(n("G"), "\\mathcal{G}", "greek"), e(n("P"), "\\mathcal{P}", "greek"), e(n("Y"), "\\mathcal{Y}", "greek"), e(n("H"), "\\mathcal{H}", "greek"), e(n("Q"), "\\mathcal{Q}", "greek"), e(n("Z"), "\\mathcal{Z}", "greek"), e(n("I"), "\\mathcal{I}", "greek"), e(n("R"), "\\mathcal{R}", "greek")], L = "KaTeX_Math", l = (a) => `<span style="font-family:${L};font-style:italic;">${a}</span>`, I = [e(l("a"), "a", "greek"), e(l("j"), "j", "greek"), e(l("s"), "s", "greek"), e(l("b"), "b", "greek"), e(l("k"), "k", "greek"), e(l("t"), "t", "greek"), e(l("c"), "c", "greek"), e(l("l"), "l", "greek"), e(l("u"), "u", "greek"), e(l("d"), "d", "greek"), e(l("m"), "m", "greek"), e(l("v"), "v", "greek"), e(l("e"), "e", "greek"), e(l("n"), "n", "greek"), e(l("w"), "w", "greek"), e(l("f"), "f", "greek"), e(l("o"), "o", "greek"), e(l("x"), "x", "greek"), e(l("g"), "g", "greek"), e(l("p"), "p", "greek"), e(l("y"), "y", "greek"), e(l("h"), "h", "greek"), e(l("q"), "q", "greek"), e(l("z"), "z", "greek"), e(l("i"), "i", "greek"), e(l("r"), "r", "greek")], re = [j, T, P, I], t = (a) => a.replace(/(\d+)/g, "<sub>$1</sub>").replace(/\^\{([^}]+)\}/g, "<sup>$1</sup>").replace(/\^([+-])/g, "<sup>$1</sup>").replace(/_\{([^}]+)\}/g, "<sub>$1</sub>").replace(/_([0-9]+)/g, "<sub>$1</sub>"), r = (a) => {
  let h2 = a.replace(/\^\{([^}]+)\}/g, "^{$1}").replace(/\^([+-])/g, "^{$1}");
  return h2 = h2.replace(/([A-Za-z])(\d+)/g, "$1_{$2}"), h2 = h2.replace(/\)(\d+)/g, ")_{$1}"), `\\mathrm{${h2}}`;
}, G = [e(t("H2"), r("H2"), "chem"), e(t("O2"), r("O2"), "chem"), e(t("N2"), r("N2"), "chem"), e(t("CO2"), r("CO2"), "chem"), e("CO", r("CO"), "chem"), e(t("Cl2"), r("Cl2"), "chem"), e("HCl", r("HCl"), "chem"), e(t("NH3"), r("NH3"), "chem"), e(t("CH4"), r("CH4"), "chem"), e(t("SO2"), r("SO2"), "chem"), e(t("H2S"), r("H2S"), "chem")], z = [e(t("H2O"), r("H2O"), "chem"), e(t("H2SO4"), r("H2SO4"), "chem"), e("HCl", r("HCl"), "chem"), e(t("HNO3"), r("HNO3"), "chem"), e(t("CH3COOH"), r("CH3COOH"), "chem"), e(t("C2H5OH"), r("C2H5OH"), "chem"), e(t("H2O2"), r("H2O2"), "chem"), e(t("Ca(OH)2"), r("Ca(OH)2"), "chem"), e("NaOH", r("NaOH"), "chem")], R = [e("CuO", r("CuO"), "chem"), e(t("MnO2"), r("MnO2"), "chem"), e(t("KMnO4"), r("KMnO4"), "chem"), e(t("KClO3"), r("KClO3"), "chem"), e(t("CaCO3"), r("CaCO3"), "chem"), e("CaO", r("CaO"), "chem"), e(t("CuSO4"), r("CuSO4"), "chem"), e(t("Cu(OH)2"), r("Cu(OH)2"), "chem"), e(t("Fe(OH)3"), r("Fe(OH)3"), "chem"), e(t("Ca(OH)2"), r("Ca(OH)2"), "chem"), e("NaCl", r("NaCl"), "chem"), e(t("Na2CO3"), r("Na2CO3"), "chem"), e(t("NaHCO3"), r("NaHCO3"), "chem")], me = [G, z, R], K = [e("Li<sup>+</sup>", "\\mathrm{Li}^{+}", "chem"), e("Na<sup>+</sup>", "\\mathrm{Na}^{+}", "chem"), e("K<sup>+</sup>", "\\mathrm{K}^{+}", "chem"), e(t("NH4^+"), "\\mathrm{NH_{4}}^{+}", "chem"), e("Ca<sup>2+</sup>", "\\mathrm{Ca}^{2+}", "chem"), e("Mg<sup>2+</sup>", "\\mathrm{Mg}^{2+}", "chem"), e("Fe<sup>2+</sup>", "\\mathrm{Fe}^{2+}", "chem"), e("Fe<sup>3+</sup>", "\\mathrm{Fe}^{3+}", "chem"), e("Cu<sup>2+</sup>", "\\mathrm{Cu}^{2+}", "chem"), e("Zn<sup>2+</sup>", "\\mathrm{Zn}^{2+}", "chem"), e("Ag<sup>+</sup>", "\\mathrm{Ag}^{+}", "chem"), e("Al<sup>3+</sup>", "\\mathrm{Al}^{3+}", "chem"), e("H<sup>+</sup>", "\\mathrm{H}^{+}", "chem")], X = [e("F<sup>-</sup>", "\\mathrm{F}^{-}", "chem"), e("Cl<sup>-</sup>", "\\mathrm{Cl}^{-}", "chem"), e("Br<sup>-</sup>", "\\mathrm{Br}^{-}", "chem"), e("I<sup>-</sup>", "\\mathrm{I}^{-}", "chem"), e("O<sup>2-</sup>", "\\mathrm{O}^{2-}", "chem"), e("S<sup>2-</sup>", "\\mathrm{S}^{2-}", "chem"), e("OH<sup>-</sup>", "\\mathrm{OH}^{-}", "chem"), e(t("NO3^-"), "\\mathrm{NO_{3}}^{-}", "chem"), e(t("MnO4^-"), "\\mathrm{MnO_{4}}^{-}", "chem"), e("ClO<sup>-</sup>", "\\mathrm{ClO}^{-}", "chem"), e(t("SO4^{2-}"), "\\mathrm{SO_{4}}^{2-}", "chem"), e(t("CO3^{2-}"), "\\mathrm{CO_{3}}^{2-}", "chem"), e(t("SO3^{2-}"), "\\mathrm{SO_{3}}^{2-}", "chem"), e(t("CrO4^{2-}"), "\\mathrm{CrO_{4}}^{2-}", "chem"), e(t("SiO3^{2-}"), "\\mathrm{SiO_{3}}^{2-}", "chem")], $ = [e(t("HCO3^-"), "\\mathrm{HCO_{3}}^{-}", "chem"), e(t("HSO3^-"), "\\mathrm{HSO_{3}}^{-}", "chem"), e(t("HSO4^-"), "\\mathrm{HSO_{4}}^{-}", "chem"), e(t("CH3COO^-"), "\\mathrm{CH_{3}COO}^{-}", "chem"), e("CN<sup>-</sup>", "\\mathrm{CN}^{-}", "chem"), e("SCN<sup>-</sup>", "\\mathrm{SCN}^{-}", "chem"), e(t("Ag(NH3)2^+"), "\\mathrm{Ag(NH_{3})_{2}}^{+}", "chem")], ne = [K, X, $];
function le(a, h2, s) {
  const d = {};
  Object.entries(a).forEach(([p2, f]) => {
    const o = p2.split("/").pop();
    if (o === "1_1.png" || o === "1_2.png") {
      const u = h2[o];
      d[o] = { display: s(f.default), command: u, type: "arrow" };
    }
  });
  const x = [e("←", "\\leftarrow", "arrow"), e("→", "\\rightarrow", "arrow"), e("↔", "\\leftrightarrow", "arrow"), e("⇄", "\\rightleftarrows", "arrow"), e("⇌", "\\rightleftharpoons", "arrow"), d["1_1.png"], d["1_2.png"], e("↓", "\\downarrow", "arrow"), e("↑", "\\uparrow", "arrow"), e("Δ", "\\triangle", "const"), e('<div style="display:flex;flex-direction:column;align-items:center;line-height:0.95;gap:1px;"><span style="font-size:0.7em;">H<sub style="font-size:0.8em;">2</sub>O</span><span style="font-size:0.9em;">→</span></div>', "\\xrightarrow{\\mathrm{H_{2}O}}", "arrow"), e('<div style="display:flex;flex-direction:column;align-items:center;line-height:0.9;gap:1px;"><span style="font-size:0.65em;">text</span><span style="font-size:0.85em;">→</span><span style="font-size:0.65em;">text</span></div>', "\\xrightarrow[text]{text}", "arrow"), e('<div style="display:flex;flex-direction:column;align-items:center;line-height:0.9;gap:1px;"><span style="font-style:italic;font-size:0.65em;">x</span><span style="font-size:0.85em;">→</span><span style="font-style:italic;font-size:0.6em;">x<sub style="font-size:0.8em;">i</sub></span></div>', "\\xrightarrow[x_i]{x}", "arrow")], b = [e("+", "+", "op"), e("-", "-", "op"), e("=", "=", "op"), e("±", "\\pm", "op"), e("══", "\\xlongequal[长等号]{长等号}", "op")], g = [];
  Object.entries(a).forEach(([p2, f]) => {
    const o = p2.split("/").pop();
    if (o.startsWith("0_")) {
      const u = h2[o];
      g.push({ display: s(f.default), command: u, type: "op" });
    }
  });
  const _ = [e('<span style="display:inline-flex;flex-direction:column;margin-right:2px;"><sup style="line-height:0.8;font-size:0.7em;">227</sup><sub style="line-height:0.8;font-size:0.7em;">90</sub></span>Th<sup>+</sup>', "^{227}_{90}\\mathrm{Th}^{+}", "chem"), e('<span style="display:inline-flex;flex-direction:column;margin-right:2px;"><sup style="line-height:0.8;font-size:0.7em;">0</sup><sub style="line-height:0.8;font-size:0.7em;">-1</sub></span>n<sup>-</sup>', "^{0}_{-1}\\mathrm{n}^{-}", "chem"), e("H<sup>3</sup>HO", "\\mathrm{H}^{3}\\mathrm{HO}", "chem")];
  return [x, b, g, _];
}
const M = [e("α", "\\alpha", "greek"), e("β", "\\beta", "greek"), e("γ", "\\gamma", "greek"), e("δ", "\\delta", "greek"), e("ε", "\\epsilon", "greek"), e("σ", "\\sigma", "greek"), e("π", "\\pi", "greek"), e("χ", "\\chi", "greek"), e("Δ", "\\Delta", "greek"), e("Σ", "\\Sigma", "greek")], ce = [M], U = [e("H", "\\mathrm{H}", "chem"), e("He", "\\mathrm{He}", "chem"), e("Li", "\\mathrm{Li}", "chem"), e("Be", "\\mathrm{Be}", "chem"), e("B", "\\mathrm{B}", "chem"), e("C", "\\mathrm{C}", "chem"), e("N", "\\mathrm{N}", "chem"), e("O", "\\mathrm{O}", "chem"), e("F", "\\mathrm{F}", "chem"), e("Ne", "\\mathrm{Ne}", "chem"), e("Na", "\\mathrm{Na}", "chem"), e("Mg", "\\mathrm{Mg}", "chem"), e("Al", "\\mathrm{Al}", "chem"), e("Si", "\\mathrm{Si}", "chem"), e("P", "\\mathrm{P}", "chem"), e("S", "\\mathrm{S}", "chem"), e("Cl", "\\mathrm{Cl}", "chem"), e("Ar", "\\mathrm{Ar}", "chem"), e("K", "\\mathrm{K}", "chem"), e("Ca", "\\mathrm{Ca}", "chem"), e("Sc", "\\mathrm{Sc}", "chem"), e("Ti", "\\mathrm{Ti}", "chem"), e("V", "\\mathrm{V}", "chem"), e("Cr", "\\mathrm{Cr}", "chem"), e("Mn", "\\mathrm{Mn}", "chem"), e("Fe", "\\mathrm{Fe}", "chem"), e("Co", "\\mathrm{Co}", "chem")], V = [e("Ni", "\\mathrm{Ni}", "chem"), e("Cu", "\\mathrm{Cu}", "chem"), e("Zn", "\\mathrm{Zn}", "chem"), e("Ga", "\\mathrm{Ga}", "chem"), e("Ge", "\\mathrm{Ge}", "chem"), e("As", "\\mathrm{As}", "chem"), e("Se", "\\mathrm{Se}", "chem"), e("Br", "\\mathrm{Br}", "chem"), e("Kr", "\\mathrm{Kr}", "chem"), e("Rb", "\\mathrm{Rb}", "chem"), e("Sr", "\\mathrm{Sr}", "chem"), e("Y", "\\mathrm{Y}", "chem"), e("Zr", "\\mathrm{Zr}", "chem"), e("Nb", "\\mathrm{Nb}", "chem"), e("Mo", "\\mathrm{Mo}", "chem"), e("Tc", "\\mathrm{Tc}", "chem"), e("Ru", "\\mathrm{Ru}", "chem"), e("Rh", "\\mathrm{Rh}", "chem"), e("Pd", "\\mathrm{Pd}", "chem"), e("Ag", "\\mathrm{Ag}", "chem"), e("Cd", "\\mathrm{Cd}", "chem"), e("In", "\\mathrm{In}", "chem"), e("Sn", "\\mathrm{Sn}", "chem"), e("Sb", "\\mathrm{Sb}", "chem"), e("Te", "\\mathrm{Te}", "chem"), e("I", "\\mathrm{I}", "chem"), e("Xe", "\\mathrm{Xe}", "chem")], Q = [e("Cs", "\\mathrm{Cs}", "chem"), e("Ba", "\\mathrm{Ba}", "chem"), e("La", "\\mathrm{La}", "chem"), e("Ce", "\\mathrm{Ce}", "chem"), e("Pr", "\\mathrm{Pr}", "chem"), e("Nd", "\\mathrm{Nd}", "chem"), e("Pm", "\\mathrm{Pm}", "chem"), e("Sm", "\\mathrm{Sm}", "chem"), e("Eu", "\\mathrm{Eu}", "chem"), e("Gd", "\\mathrm{Gd}", "chem"), e("Tb", "\\mathrm{Tb}", "chem"), e("Dy", "\\mathrm{Dy}", "chem"), e("Ho", "\\mathrm{Ho}", "chem"), e("Er", "\\mathrm{Er}", "chem"), e("Tm", "\\mathrm{Tm}", "chem"), e("Yb", "\\mathrm{Yb}", "chem"), e("Lu", "\\mathrm{Lu}", "chem"), e("Hf", "\\mathrm{Hf}", "chem"), e("Ta", "\\mathrm{Ta}", "chem"), e("W", "\\mathrm{W}", "chem"), e("Re", "\\mathrm{Re}", "chem"), e("Os", "\\mathrm{Os}", "chem"), e("Ir", "\\mathrm{Ir}", "chem"), e("Pt", "\\mathrm{Pt}", "chem"), e("Au", "\\mathrm{Au}", "chem"), e("Hg", "\\mathrm{Hg}", "chem")], he = [U, V, Q], ie = [{ display: "(", command: "(" }, { display: ")", command: ")" }, { display: "[", command: "[" }, { display: "]", command: "]" }, { display: "{", command: "\\{" }, { display: "}", command: "\\}" }, { display: "|", command: "|" }, { display: "|", command: "|" }, { display: "⟨", command: "\\langle" }, { display: "⟩", command: "\\rangle" }, { display: "⌈", command: "\\lceil" }, { display: "⌉", command: "\\rceil" }, { display: "⌊", command: "\\lfloor" }, { display: "⌋", command: "\\rfloor" }, { display: "‖", command: "\\|" }, { display: "‖", command: "\\|" }], oe = ["0_1.png", "0_2.png", "0_3.png", "0_4.png", "0_5.png", "0_6.png", "1_1.png", "1_2.png", "1_4.png"];
function se(a) {
  return { "0_1.png": "none", "0_2.png": "bracket", "0_3.png": "vmatrix", "0_4.png": "curly", "0_5.png": "right-curly", "0_6.png": "paren", "1_1.png": "none", "1_2.png": "bracket-identity", "1_4.png": "paren-identity" }[a] || "none";
}
const de = [{ id: "math_primary_arithmetic", category: "算术基础", subject: "math", level: "primary", items: [{ name: "加法交换律", latex: "a + b = b + a" }, { name: "加法结合律", latex: "(a + b) + c = a + (b + c)" }, { name: "乘法交换律", latex: "a \\times b = b \\times a" }, { name: "乘法结合律", latex: "(a \\times b) \\times c = a \\times (b \\times c)" }, { name: "乘法分配律", latex: "a \\times (b + c) = a \\times b + a \\times c" }, { name: "除法性质", latex: "a \\div b = \\frac{a}{b} \\quad (b \\neq 0)" }, { name: "混合运算顺序", latex: "a + b \\times c = a + (b \\times c)" }] }, { id: "math_primary_geometry", category: "平面图形 (周长与面积)", subject: "math", level: "primary", items: [{ name: "正方形周长", latex: "C = 4a" }, { name: "正方形面积", latex: "S = a^2" }, { name: "长方形周长", latex: "C = 2(a + b)" }, { name: "长方形面积", latex: "S = ab" }, { name: "三角形面积", latex: "S = \\frac{1}{2}ah" }, { name: "平行四边形面积", latex: "S = ah" }, { name: "梯形面积", latex: "S = \\frac{(a+b)h}{2}" }, { name: "圆的周长", latex: "C = \\pi d = 2\\pi r" }, { name: "圆的面积", latex: "S = \\pi r^2" }] }, { id: "math_primary_volume", category: "立体图形 (体积)", subject: "math", level: "primary", items: [{ name: "正方体体积", latex: "V = a^3" }, { name: "长方体体积", latex: "V = abc = Sh" }, { name: "圆柱体积", latex: "V = Sh = \\pi r^2 h" }, { name: "圆锥体积", latex: "V = \\frac{1}{3}Sh = \\frac{1}{3}\\pi r^2 h" }] }, { id: "math_middle_algebra", category: "代数与方程", subject: "math", level: "middle", items: [{ name: "平方差公式", latex: "a^2 - b^2 = (a+b)(a-b)" }, { name: "完全平方公式", latex: "(a \\pm b)^2 = a^2 \\pm 2ab + b^2" }, { name: "立方和公式", latex: "a^3 + b^3 = (a+b)(a^2 - ab + b^2)" }, { name: "立方差公式", latex: "a^3 - b^3 = (a-b)(a^2 + ab + b^2)" }, { name: "一元一次方程", latex: "ax + b = 0 \\Rightarrow x = -\\frac{b}{a}" }, { name: "二元一次方程组", latex: "\\begin{cases} a_1x + b_1y = c_1 \\\\ a_2x + b_2y = c_2 \\end{cases}" }, { name: "求根公式", latex: "x = \\frac{-b \\pm \\sqrt{b^2 - 4ac}}{2a}" }, { name: "韦达定理", latex: "x_1 + x_2 = -\\frac{b}{a}, \\quad x_1 x_2 = \\frac{c}{a}" }, { name: "判别式", latex: "\\Delta = b^2 - 4ac" }] }, { id: "math_middle_functions", category: "函数基础", subject: "math", level: "middle", items: [{ name: "正比例函数", latex: "y = kx \\quad (k \\neq 0)" }, { name: "反比例函数", latex: "y = \\frac{k}{x} \\quad (k \\neq 0)" }, { name: "一次函数", latex: "y = kx + b \\quad (k \\neq 0)" }, { name: "二次函数 (一般式)", latex: "y = ax^2 + bx + c \\quad (a \\neq 0)" }, { name: "二次函数 (顶点式)", latex: "y = a(x-h)^2 + k" }, { name: "二次函数顶点坐标", latex: "\\left(-\\frac{b}{2a}, \\frac{4ac-b^2}{4a}\\right)" }] }, { id: "math_middle_geometry_adv", category: "几何证明与勾股定理", subject: "math", level: "middle", items: [{ name: "勾股定理", latex: "a^2 + b^2 = c^2" }, { name: "多边形内角和", latex: "(n-2) \\times 180^\\circ" }, { name: "弧长公式", latex: "l = \\frac{n\\pi r}{180}" }, { name: "扇形面积公式", latex: "S = \\frac{n\\pi r^2}{360} = \\frac{1}{2}lr" }, { name: "圆的标准方程", latex: "(x-a)^2 + (y-b)^2 = r^2" }] }, { id: "math_high_sets_logic", category: "集合与逻辑", subject: "math", level: "high", items: [{ name: "子集 definition", latex: "A \\subseteq B \\iff \\forall x(x \\in A \\implies x \\in B)" }, { name: "交集", latex: "A \\cap B = \\{x | x \\in A \\land x \\in B\\}" }, { name: "并集", latex: "A \\cup B = \\{x | x \\in A \\lor x \\in B\\}" }, { name: "补集", latex: "\\complement_U A = \\{x | x \\in U \\land x \\notin A\\}" }, { name: "德摩根定律", latex: "\\complement_U(A \\cup B) = (\\complement_U A) \\cap (\\complement_U B)" }] }, { id: "math_high_trig", category: "三角函数", subject: "math", level: "high", items: [{ name: "同角关系", latex: "\\sin^2\\alpha + \\cos^2\\alpha = 1" }, { name: "商数关系", latex: "\\tan\\alpha = \\frac{\\sin\\alpha}{\\cos\\alpha}" }, { name: "两角和正弦", latex: "\\sin(\\alpha \\pm \\beta) = \\sin\\alpha\\cos\\beta \\pm \\cos\\alpha\\sin\\beta" }, { name: "两角和余弦", latex: "\\cos(\\alpha \\pm \\beta) = \\cos\\alpha\\cos\\beta \\mp \\sin\\alpha\\sin\\beta" }, { name: "两角和正切", latex: "\\tan(\\alpha \\pm \\beta) = \\frac{\\tan\\alpha \\pm \\tan\\beta}{1 \\mp \\tan\\alpha\\tan\\beta}" }, { name: "二倍角正弦", latex: "\\sin 2\\alpha = 2\\sin\\alpha\\cos\\alpha" }, { name: "二倍角余弦", latex: "\\cos 2\\alpha = \\cos^2\\alpha - \\sin^2\\alpha = 2\\cos^2\\alpha - 1" }, { name: "半角公式", latex: "\\sin^2\\frac{\\alpha}{2} = \\frac{1-\\cos\\alpha}{2}" }, { name: "正弦定理", latex: "\\frac{a}{\\sin A} = \\frac{b}{\\sin B} = \\frac{c}{\\sin C} = 2R" }, { name: "余弦定理", latex: "c^2 = a^2 + b^2 - 2ab\\cos C" }, { name: "三角形面积", latex: "S = \\frac{1}{2}ab\\sin C" }] }, { id: "math_high_sequence", category: "数列", subject: "math", level: "high", items: [{ name: "等差数列通项", latex: "a_n = a_1 + (n-1)d" }, { name: "等差求和", latex: "S_n = \\frac{n(a_1+a_n)}{2} = na_1 + \\frac{n(n-1)}{2}d" }, { name: "等比数列通项", latex: "a_n = a_1 q^{n-1} \\quad (q \\neq 0)" }, { name: "等比求和 (q!=1)", latex: "S_n = \\frac{a_1(1-q^n)}{1-q}" }, { name: "等比求和 (q=1)", latex: "S_n = na_1" }] }, { id: "math_high_vectors", category: "平面向量", subject: "math", level: "high", items: [{ name: "向量模长", latex: "|\\mathbf{a}| = \\sqrt{x^2 + y^2}" }, { name: "向量点积 (坐标)", latex: "\\mathbf{a} \\cdot \\mathbf{b} = x_1x_2 + y_1y_2" }, { name: "向量点积 (定义)", latex: "\\mathbf{a} \\cdot \\mathbf{b} = |\\mathbf{a}| |\\mathbf{b}| \\cos\\theta" }, { name: "向量夹角", latex: "\\cos\\theta = \\frac{\\mathbf{a} \\cdot \\mathbf{b}}{|\\mathbf{a}| |\\mathbf{b}|}" }, { name: "向量垂直", latex: "\\mathbf{a} \\perp \\mathbf{b} \\iff \\mathbf{a} \\cdot \\mathbf{b} = 0" }, { name: "向量平行", latex: "\\mathbf{a} // \\mathbf{b} \\iff x_1y_2 - x_2y_1 = 0" }] }, { id: "math_high_inequality", category: "不等式", subject: "math", level: "high", items: [{ name: "基本不等式", latex: "\\frac{a+b}{2} \\ge \\sqrt{ab} \\quad (a,b > 0)" }, { name: "绝对值不等式", latex: "||a| - |b|| \\le |a+b| \\le |a| + |b|" }, { name: "柯西不等式", latex: "(a^2+b^2)(c^2+d^2) \\ge (ac+bd)^2" }] }, { id: "math_high_conic", category: "圆锥曲线", subject: "math", level: "high", items: [{ name: "椭圆标准方程", latex: "\\frac{x^2}{a^2} + \\frac{y^2}{b^2} = 1 \\quad (a>b>0)" }, { name: "椭圆离心率", latex: "e = \\frac{c}{a} = \\sqrt{1 - \\frac{b^2}{a^2}}" }, { name: "双曲线标准方程", latex: "\\frac{x^2}{a^2} - \\frac{y^2}{b^2} = 1" }, { name: "双曲线渐近线", latex: "y = \\pm \\frac{b}{a}x" }, { name: "抛物线方程", latex: "y^2 = 2px" }] }, { id: "math_high_complex", category: "复数", subject: "math", level: "high", items: [{ name: "复数代数形式", latex: "z = a + bi" }, { name: "复数模", latex: "|z| = \\sqrt{a^2 + b^2}" }, { name: "欧拉公式", latex: "e^{ix} = \\cos x + i\\sin x" }, { name: "复数乘法", latex: "(a+bi)(c+di) = (ac-bd) + (ad+bc)i" }] }, { id: "math_high_permutation", category: "排列组合与概率", subject: "math", level: "high", items: [{ name: "排列数", latex: "A_n^m = \\frac{n!}{(n-m)!}" }, { name: "组合数", latex: "C_n^m = \\frac{n!}{m!(n-m)!}" }, { name: "组合性质", latex: "C_n^m = C_n^{n-m}" }, { name: "二项式定理", latex: "(a+b)^n = \\sum_{k=0}^n C_n^k a^{n-k}b^k" }, { name: "条件概率", latex: "P(B|A) = \\frac{P(AB)}{P(A)}" }] }, { id: "math_uni_limits", category: "极限与连续", subject: "math", level: "uni", items: [{ name: "极限定义 (epsilon-delta)", latex: "\\forall \\epsilon > 0, \\exists \\delta > 0, 0 < |x - x_0| < \\delta \\implies |f(x) - A| < \\epsilon" }, { name: "重要极限 1", latex: "\\lim_{x \\to 0} \\frac{\\sin x}{x} = 1" }, { name: "重要极限 2", latex: "\\lim_{x \\to \\infty} (1 + \\frac{1}{x})^x = e" }, { name: "洛必达法则", latex: "\\lim_{x \\to c} \\frac{f(x)}{g(x)} = \\lim_{x \\to c} \\frac{f'(x)}{g'(x)}" }, { name: "泰勒公式", latex: "f(x) = f(a) + f'(a)(x-a) + \\frac{f''(a)}{2!}(x-a)^2 + \\dots" }] }, { id: "math_uni_calculus_diff", category: "导数与微分", subject: "math", level: "uni", items: [{ name: "导数定义", latex: "f'(x) = \\lim_{\\Delta x \\to 0} \\frac{f(x+\\Delta x)-f(x)}{\\Delta x}" }, { name: "乘积法则", latex: "(uv)' = u'v + uv'" }, { name: "商法则", latex: "(\\frac{u}{v})' = \\frac{u'v - uv'}{v^2}" }, { name: "链式法则", latex: "\\frac{dy}{dx} = \\frac{dy}{du} \\cdot \\frac{du}{dx}" }] }, { id: "math_uni_calculus_int", category: "积分学", subject: "math", level: "uni", items: [{ name: "牛顿-莱布尼茨公式", latex: "\\int_a^b f(x)dx = F(b) - F(a)" }, { name: "分部积分", latex: "\\int u dv = uv - \\int v du" }, { name: "换元积分", latex: "\\int f(g(x))g'(x)dx = \\int f(u)du" }, { name: "弧长公式", latex: "L = \\int_a^b \\sqrt{1 + [f'(x)]^2} dx" }, { name: "旋转体体积", latex: "V = \\pi \\int_a^b [f(x)]^2 dx" }] }, { id: "math_uni_multivariable", category: "多元微积分", subject: "math", level: "uni", items: [{ name: "偏导数定义", latex: "\\frac{\\partial f}{\\partial x} = \\lim_{h \\to 0} \\frac{f(x+h, y) - f(x, y)}{h}" }, { name: "全微分", latex: "dz = \\frac{\\partial z}{\\partial x}dx + \\frac{\\partial z}{\\partial y}dy" }, { name: "梯度", latex: "\\nabla f = (\\frac{\\partial f}{\\partial x}, \\frac{\\partial f}{\\partial y}, \\frac{\\partial f}{\\partial z})" }, { name: "二重积分 (极坐标)", latex: "\\iint_D f(x,y)dxdy = \\iint_{D'} f(r\\cos\\theta, r\\sin\\theta)r dr d\\theta" }, { name: "格林公式", latex: "\\oint_L Pdx + Qdy = \\iint_D (\\frac{\\partial Q}{\\partial x} - \\frac{\\partial P}{\\partial y})dxdy" }, { name: "高斯散度定理", latex: "\\iiint_V \\nabla \\cdot \\mathbf{F} dV = \\oiint_{\\partial V} \\mathbf{F} \\cdot \\mathbf{n} dS" }, { name: "斯托克斯定理", latex: "\\iint_S (\\nabla \\times \\mathbf{F}) \\cdot d\\mathbf{S} = \\oint_{\\partial S} \\mathbf{F} \\cdot d\\mathbf{r}" }] }, { id: "math_uni_linear_alg", category: "线性代数", subject: "math", level: "uni", items: [{ name: "矩阵乘法", latex: "(AB)_{ij} = \\sum_{k} A_{ik}B_{kj}" }, { name: "伴随矩阵求逆", latex: "A^{-1} = \\frac{1}{|A|} A^*" }, { name: "克拉默法则", latex: "x_i = \\frac{D_i}{D}" }, { name: "特征值方程", latex: "A\\mathbf{x} = \\lambda \\mathbf{x}" }, { name: "特征多项式", latex: "|\\lambda I - A| = 0" }, { name: "施密特正交化", latex: "\\beta_k = \\alpha_k - \\sum_{i=1}^{k-1} \\frac{\\langle \\alpha_k, \\beta_i \\rangle}{\\langle \\beta_i, \\beta_i \\rangle} \\beta_i" }] }, { id: "math_uni_prob", category: "概率论与数理统计", subject: "math", level: "uni", items: [{ name: "贝叶斯公式", latex: "P(A|B) = \\frac{P(B|A)P(A)}{P(B)}" }, { name: "期望 (离散)", latex: "E(X) = \\sum x_k p_k" }, { name: "期望 (连续)", latex: "E(X) = \\int_{-\\infty}^{+\\infty} x f(x) dx" }, { name: "方差", latex: "D(X) = E(X^2) - [E(X)]^2" }, { name: "正态分布 PDF", latex: "f(x) = \\frac{1}{\\sqrt{2\\pi}\\sigma} e^{-\\frac{(x-\\mu)^2}{2\\sigma^2}}" }, { name: "协方差", latex: "Cov(X,Y) = E[(X-E(X))(Y-E(Y))]" }] }, { id: "phy_mechanics", category: "力学 (Classical Mechanics)", subject: "phy", level: "high", items: [{ name: "匀变速直线运动", latex: "x = v_0t + \\frac{1}{2}at^2" }, { name: "牛顿第二定律", latex: "F = ma" }, { name: "万有引力", latex: "F = G\\frac{Mm}{r^2}" }, { name: "胡克定律", latex: "F = -kx" }, { name: "动能定理", latex: "W = \\Delta E_k = \\frac{1}{2}mv_2^2 - \\frac{1}{2}mv_1^2" }, { name: "机械能守恒", latex: "\\frac{1}{2}mv_1^2 + mgh_1 = \\frac{1}{2}mv_2^2 + mgh_2" }, { name: "单摆周期", latex: "T = 2\\pi \\sqrt{\\frac{L}{g}}" }] }, { id: "phy_em", category: "电磁学 (Electromagnetism)", subject: "phy", level: "high", items: [{ name: "库仑定律", latex: "F = k\\frac{q_1q_2}{r^2}" }, { name: "电场强度", latex: "E = \\frac{F}{q} = k\\frac{Q}{r^2}" }, { name: "欧姆定律", latex: "I = \\frac{U}{R}" }, { name: "焦耳定律", latex: "Q = I^2Rt" }, { name: "洛伦兹力", latex: "f = qvB\\sin\\theta" }, { name: "安培力", latex: "F = BIL\\sin\\theta" }, { name: "法拉第电磁感应", latex: "E = n\\frac{\\Delta \\Phi}{\\Delta t}" }, { name: "变压器公式", latex: "\\frac{U_1}{U_2} = \\frac{n_1}{n_2}" }] }, { id: "phy_thermo", category: "热学 (Thermodynamics)", subject: "phy", level: "high", items: [{ name: "理想气体状态方程", latex: "pV = nRT" }, { name: "热力学第一定律", latex: "\\Delta U = Q + W" }, { name: "热机效率", latex: "\\eta = \\frac{W}{Q_1} = 1 - \\frac{Q_2}{Q_1}" }] }, { id: "phy_modern", category: "近代物理与相对论", subject: "phy", level: "uni", items: [{ name: "光电效应", latex: "E_k = h\\nu - W_0" }, { name: "质能方程", latex: "E = mc^2" }, { name: "洛伦兹因子", latex: "\\gamma = \\frac{1}{\\sqrt{1 - v^2/c^2}}" }, { name: "时间膨胀", latex: "\\Delta t' = \\gamma \\Delta t" }, { name: "长度收缩", latex: "L' = \\frac{L}{\\gamma}" }, { name: "薛定谔方程", latex: "i\\hbar\\frac{\\partial}{\\partial t}\\Psi = \\hat{H}\\Psi" }, { name: "不确定性原理", latex: "\\Delta x \\Delta p \\ge \\frac{\\hbar}{2}" }] }, { id: "phy_maxwell", category: "麦克斯韦方程组", subject: "phy", level: "uni", items: [{ name: "高斯定律 (电)", latex: "\\nabla \\cdot \\mathbf{E} = \\frac{\\rho}{\\epsilon_0}" }, { name: "高斯定律 (磁)", latex: "\\nabla \\cdot \\mathbf{B} = 0" }, { name: "法拉第定律", latex: "\\nabla \\times \\mathbf{E} = -\\frac{\\partial \\mathbf{B}}{\\partial t}" }, { name: "安培-麦克斯韦定律", latex: "\\nabla \\times \\mathbf{B} = \\mu_0(\\mathbf{J} + \\epsilon_0\\frac{\\partial \\mathbf{E}}{\\partial t})" }] }, { id: "chem_equations", category: "常用化学方程式", subject: "chem", level: "high", items: [{ name: "光合作用", latex: "\\ce{6CO2 + 6H2O ->[\\text{光照}][\\text{叶绿素}] C6H12O6 + 6O2}" }, { name: "碳酸钙分解", latex: "\\ce{CaCO3 ->[\\text{高温}] CaO + CO2\\uparrow}" }, { name: "铜与浓硝酸", latex: "\\ce{Cu + 4HNO3(\\text{浓}) -> Cu(NO3)2 + 2NO2\\uparrow + 2H2O}" }, { name: "氨气催化氧化", latex: "\\ce{4NH3 + 5O2 ->[\\text{催化剂}][\\Delta] 4NO + 6H2O}" }, { name: "酯化反应", latex: "\\ce{CH3COOH + C2H5OH <=>[加热][浓硫酸] CH3COOC2H5 + H2O}" }] }, { id: "chem_structure", category: "物质结构与性质", subject: "chem", level: "high", items: [{ name: "物质的量", latex: "n = \\frac{m}{M} = \\frac{N}{N_A} = \\frac{V}{V_m}" }, { name: "pH计算", latex: "\\text{pH} = -\\lg c(\\ce{H+})" }, { name: "离子积常数", latex: "K_w = c(\\ce{H+}) \\cdot c(\\ce{OH-}) = 10^{-14} \\quad (25^\\circ\\text{C})" }, { name: "电子排布 (Fe)", latex: "\\ce{[Ar]3d^6 4s^2}" }] }, { id: "chem_physical", category: "物理化学", subject: "chem", level: "uni", items: [{ name: "吉布斯自由能", latex: "\\Delta G = \\Delta H - T\\Delta S" }, { name: "阿伦尼乌斯方程", latex: "k = Ae^{-\\frac{E_a}{RT}}" }, { name: "能斯特方程", latex: "E = E^\\theta - \\frac{RT}{nF}\\ln Q" }, { name: "布拉格方程", latex: "2d\\sin\\theta = n\\lambda" }] }];
const rawFormula = /* @__PURE__ */ Object.freeze(/* @__PURE__ */ Object.defineProperty({
  __proto__: null,
  C: i,
  P: Z,
  a: oe,
  b: ie,
  c: le,
  d: he,
  e: ce,
  f: ne,
  g: se,
  h: me,
  i: W,
  j: Y,
  k: re,
  l: te,
  m: J,
  n: de,
  o: ee,
  r: ae
}, Symbol.toStringTag, { value: "Module" }));
const raw = rawFormula;
function normalizeSymbol(item) {
  if (!item)
    return null;
  const display = String(item.display ?? item.command ?? "");
  const command = String(item.command ?? item.display ?? "");
  if (!display || !command)
    return null;
  return {
    display,
    command,
    type: item.type,
    matrixCustomizable: item.matrixCustomizable,
    matrixType: item.matrixType
  };
}
function normalizeGroups(groups = []) {
  return groups.map((group) => Array.isArray(group) ? group : []).map((group) => group.map(normalizeSymbol).filter(Boolean)).filter((group) => group.length > 0);
}
function symbol(display, command = display, type = "op") {
  return { display, command, type };
}
function latexLabel(label) {
  return `<span class="latex-symbol-label">${label}</span>`;
}
function htmlIcon(className) {
  return `<span class="${className}"></span>`;
}
function template(label, command, type = "template") {
  return symbol(latexLabel(label), command, type);
}
function matrixTemplate(className, command = "ACTION_OPEN_MATRIX_PANEL", matrixType = "none") {
  return {
    display: htmlIcon(`matrix-symbol ${className}`),
    command,
    type: "matrix",
    matrixCustomizable: command === "ACTION_OPEN_MATRIX_PANEL",
    matrixType
  };
}
const p = "\\placeholder{}";
const commonTemplateGroups = [
  [
    template("\\frac{□}{□}", `\\frac{${p}}{${p}}`, "template"),
    template("\\sum_{□}^{□}", `\\sum_{${p}}^{${p}}`, "template"),
    template("\\int_{□}^{□}", `\\int_{${p}}^{${p}}`, "template")
  ],
  [
    template("\\frac{□}{□}", `\\frac{${p}}{${p}}`, "set"),
    symbol(htmlIcon("slash-fraction-symbol"), `{}^{${p}}\\!/{ }_{${p}}`, "set"),
    template("\\sqrt{□}", `\\sqrt{${p}}`, "set")
  ],
  [
    template("□^{□}", `^{${p}}`, "script"),
    template("□_{□}", `_{${p}}`, "script")
  ],
  [
    template("(□)", `\\left(${p}\\right)`, "script"),
    template("\\left[□\\right]", `\\left[${p}\\right]`, "script"),
    template("\\{□\\}", `\\left\\{${p}\\right\\}`, "script")
  ],
  [
    symbol("+", "+", "op"),
    symbol("/", "/", "op"),
    symbol("×", "\\times", "op"),
    symbol("±", "\\pm", "op"),
    symbol("−", "-", "op"),
    symbol("÷", "\\div", "op")
  ],
  [
    symbol("≤", "\\leq", "rel"),
    symbol("∪", "\\cup", "set"),
    symbol("∈", "\\in", "set"),
    symbol("∩", "\\cap", "set"),
    symbol("≰", "\\nleqslant", "rel"),
    symbol("⊂", "\\subset", "set")
  ],
  [
    symbol("π", "\\pi", "const"),
    symbol("φ", "\\varphi", "const"),
    symbol("∞", "\\infty", "const"),
    symbol("θ", "\\theta", "const"),
    symbol("α", "\\alpha", "const"),
    symbol("β", "\\beta", "const")
  ],
  [
    symbol(htmlIcon("cancel-symbol cancel-up"), `\\cancel{${p}}`, "template"),
    symbol(htmlIcon("cancel-symbol cancel-down"), `\\bcancel{${p}}`, "template")
  ]
];
const matrixSymbols = [
  [
    matrixTemplate("matrix-plain", "ACTION_OPEN_MATRIX_PANEL", "none"),
    matrixTemplate("matrix-bracket", "ACTION_OPEN_MATRIX_PANEL", "bracket"),
    matrixTemplate("matrix-paren", "ACTION_OPEN_MATRIX_PANEL", "paren")
  ],
  [
    matrixTemplate("matrix-brace", "ACTION_OPEN_MATRIX_PANEL", "curly"),
    matrixTemplate("matrix-vmatrix", "ACTION_OPEN_MATRIX_PANEL", "vmatrix"),
    matrixTemplate("matrix-identity", "ACTION_OPEN_MATRIX_PANEL", "bracket-identity")
  ],
  [
    matrixTemplate("matrix-grid-4", `\\begin{matrix}${p}&${p}\\\\${p}&${p}\\end{matrix}`),
    matrixTemplate("matrix-grid-bracket", `\\begin{bmatrix}${p}&${p}\\\\${p}&${p}\\end{bmatrix}`),
    matrixTemplate("matrix-grid-paren", `\\begin{pmatrix}${p}&${p}\\\\${p}&${p}\\end{pmatrix}`)
  ],
  [
    matrixTemplate("matrix-column", `\\begin{matrix}${p}\\\\${p}\\end{matrix}`),
    matrixTemplate("matrix-column-bracket", `\\begin{bmatrix}${p}\\\\${p}\\end{bmatrix}`),
    matrixTemplate("matrix-column-paren", `\\begin{pmatrix}${p}\\\\${p}\\end{pmatrix}`)
  ],
  [
    symbol("•••", "\\cdots", "matrix"),
    symbol("⋱", "\\ddots", "matrix"),
    symbol("⋮", "\\vdots", "matrix")
  ]
];
const enhancedTemplateGroups = [
  {
    id: "math_primary_unit_conversion",
    category: "常用单位换算",
    subject: "math",
    level: "primary",
    items: [
      { name: "面积单位换算", latex: "1\\,\\mathrm{km}^{2} = 1\\,000\\,000\\,\\mathrm{m}^{2}" },
      { name: "人民币单位换算", latex: "1\\,\\text{元} = 10\\,\\text{角} = 100\\,\\text{分}" },
      { name: "时间单位换算", latex: "1\\,\\text{小时} = 60\\,\\text{分钟}" },
      { name: "体积单位换算", latex: "1\\,\\mathrm{m}^{3} = 1000\\,\\mathrm{L}" },
      { name: "长度单位换算", latex: "1\\,\\mathrm{km} = 1000\\,\\mathrm{m}" },
      { name: "重量单位换算", latex: "1\\,\\mathrm{kg} = 1000\\,\\mathrm{g}" },
      { name: "容积单位换算", latex: "1\\,\\mathrm{L} = 1000\\,\\mathrm{mL}" },
      { name: "分数与小数", latex: "\\frac{1}{2}=0.5,\\quad \\frac{1}{4}=0.25" },
      { name: "百分数换算", latex: "50\\% = \\frac{50}{100} = 0.5" },
      { name: "速度单位换算", latex: "1\\,\\mathrm{m/s} = 3.6\\,\\mathrm{km/h}" }
    ]
  },
  {
    id: "math_primary_application",
    category: "小学应用题",
    subject: "math",
    level: "primary",
    items: [
      { name: "单价数量总价", latex: "\\text{总价}=\\text{单价}\\times\\text{数量}" },
      { name: "速度时间路程", latex: "s = vt" },
      { name: "工作效率公式", latex: "\\text{工作总量}=\\text{工作效率}\\times\\text{工作时间}" },
      { name: "平均数", latex: "\\bar{x}=\\frac{x_1+x_2+\\cdots+x_n}{n}" },
      { name: "比例尺", latex: "\\text{比例尺}=\\frac{\\text{图上距离}}{\\text{实际距离}}" },
      { name: "折扣", latex: "\\text{现价}=\\text{原价}\\times\\text{折扣}" }
    ]
  },
  {
    id: "math_middle_geometry_more",
    category: "初中几何常用",
    subject: "math",
    level: "middle",
    items: [
      { name: "相似三角形", latex: "\\triangle ABC \\sim \\triangle A'B'C' \\Rightarrow \\frac{AB}{A'B'}=\\frac{BC}{B'C'}=\\frac{CA}{C'A'}" },
      { name: "三角形内角和", latex: "\\angle A + \\angle B + \\angle C = 180^{\\circ}" },
      { name: "圆周角定理", latex: "\\angle ACB = \\frac{1}{2}\\angle AOB" },
      { name: "切线长定理", latex: "PA = PB" },
      { name: "坐标距离公式", latex: "d=\\sqrt{(x_2-x_1)^2+(y_2-y_1)^2}" },
      { name: "中点坐标", latex: "M\\left(\\frac{x_1+x_2}{2},\\frac{y_1+y_2}{2}\\right)" }
    ]
  },
  {
    id: "math_high_derivative_common",
    category: "高中导数与函数",
    subject: "math",
    level: "high",
    items: [
      { name: "幂函数导数", latex: "(x^n)' = nx^{n-1}" },
      { name: "指数函数导数", latex: "(e^x)' = e^x" },
      { name: "对数函数导数", latex: "(\\ln x)' = \\frac{1}{x}" },
      { name: "正弦导数", latex: "(\\sin x)' = \\cos x" },
      { name: "余弦导数", latex: "(\\cos x)' = -\\sin x" },
      { name: "切线方程", latex: "y-y_0=f'(x_0)(x-x_0)" }
    ]
  },
  {
    id: "phy_motion_common",
    category: "运动学常用公式",
    subject: "phy",
    level: "high",
    items: [
      { name: "平均速度", latex: "\\bar{v}=\\frac{s}{t}" },
      { name: "加速度", latex: "a=\\frac{\\Delta v}{\\Delta t}" },
      { name: "速度时间关系", latex: "v=v_0+at" },
      { name: "位移时间关系", latex: "x=x_0+v_0t+\\frac{1}{2}at^2" },
      { name: "速度位移关系", latex: "v^2-v_0^2=2ax" },
      { name: "向心力", latex: "F_n=m\\frac{v^2}{r}=m\\omega^2r" },
      { name: "动量", latex: "p=mv" },
      { name: "冲量定理", latex: "I=Ft=\\Delta p" }
    ]
  },
  {
    id: "phy_electricity_common",
    category: "电学常用公式",
    subject: "phy",
    level: "high",
    items: [
      { name: "电功", latex: "W=UIt" },
      { name: "电功率", latex: "P=UI=I^2R=\\frac{U^2}{R}" },
      { name: "串联电阻", latex: "R=R_1+R_2+\\cdots+R_n" },
      { name: "并联电阻", latex: "\\frac{1}{R}=\\frac{1}{R_1}+\\frac{1}{R_2}+\\cdots+\\frac{1}{R_n}" },
      { name: "电容定义", latex: "C=\\frac{Q}{U}" },
      { name: "磁通量", latex: "\\Phi=BS\\cos\\theta" },
      { name: "感应电动势", latex: "\\mathcal{E}=-\\frac{\\Delta\\Phi}{\\Delta t}" }
    ]
  },
  {
    id: "phy_optics_waves",
    category: "光学与波动",
    subject: "phy",
    level: "high",
    items: [
      { name: "波速公式", latex: "v=f\\lambda" },
      { name: "折射定律", latex: "n_1\\sin i=n_2\\sin r" },
      { name: "薄透镜公式", latex: "\\frac{1}{f}=\\frac{1}{u}+\\frac{1}{v}" },
      { name: "放大率", latex: "m=\\frac{v}{u}" },
      { name: "光子能量", latex: "E=h\\nu=\\frac{hc}{\\lambda}" }
    ]
  },
  {
    id: "chem_equations_more",
    category: "常见化学反应",
    subject: "chem",
    level: "high",
    items: [
      { name: "铁与硫酸铜溶液反应", latex: "\\ce{Fe + CuSO4 -> FeSO4 + Cu}" },
      { name: "铝与氧气反应", latex: "\\ce{4Al + 3O2 -> 2Al2O3}" },
      { name: "锌和稀硫酸反应", latex: "\\ce{Zn + H2SO4 -> ZnSO4 + H2 ^}" },
      { name: "氯化铵与氢氧化钙反应", latex: "\\ce{2NH4Cl + Ca(OH)2 -> CaCl2 + 2NH3 ^ + 2H2O}" },
      { name: "水在通电条件下分解", latex: "\\ce{2H2O ->[\\text{电解}] 2H2 ^ + O2 ^}" },
      { name: "二氧化碳与水反应", latex: "\\ce{CO2 + H2O -> H2CO3}" },
      { name: "二氧化碳与澄清石灰水", latex: "\\ce{CO2 + Ca(OH)2 -> CaCO3 v + H2O}" },
      { name: "高锰酸钾制氧气", latex: "\\ce{2KMnO4 ->[\\Delta] K2MnO4 + MnO2 + O2 ^}" }
    ]
  },
  {
    id: "chem_experiment_reagents",
    category: "化学实验试剂",
    subject: "chem",
    level: "high",
    items: [
      { name: "亚铁离子与硫氰酸钾", latex: "50\\,\\mathrm{cm}^{3}\\text{ 的 }0.1\\,\\mathrm{M}\\,\\mathrm{FeCl}_{2}(\\mathrm{aq})+50\\,\\mathrm{cm}^{3}\\text{ 的 }1\\,\\mathrm{M}\\,\\mathrm{KCNS}(\\mathrm{aq})" },
      { name: "铁离子与硫氰酸钾", latex: "50\\,\\mathrm{cm}^{3}\\text{ 的 }0.1\\,\\mathrm{M}\\,\\mathrm{FeCl}_{3}(\\mathrm{aq})+50\\,\\mathrm{cm}^{3}\\text{ 的 }1\\,\\mathrm{M}\\,\\mathrm{KCNS}(\\mathrm{aq})" },
      { name: "氯化铜与氨水", latex: "50\\,\\mathrm{cm}^{3}\\text{ 的 }0.1\\,\\mathrm{M}\\,\\mathrm{CuCl}_{2}(\\mathrm{aq})+50\\,\\mathrm{cm}^{3}\\text{ 的 }1\\,\\mathrm{M}\\,\\mathrm{NH}_{3}(\\mathrm{aq})" },
      { name: "氯化锌与氨水", latex: "50\\,\\mathrm{cm}^{3}\\text{ 的 }0.1\\,\\mathrm{M}\\,\\mathrm{ZnCl}_{2}(\\mathrm{aq})+50\\,\\mathrm{cm}^{3}\\text{ 的 }1\\,\\mathrm{M}\\,\\mathrm{NH}_{3}(\\mathrm{aq})" },
      { name: "铁离子检验", latex: "\\ce{Fe^{3+} + SCN- <=> [FeSCN]^{2+}}" },
      { name: "铜氨络合离子", latex: "\\ce{Cu^{2+} + 4NH3 <=> [Cu(NH3)4]^{2+}}" },
      { name: "锌氨络合离子", latex: "\\ce{Zn^{2+} + 4NH3 <=> [Zn(NH3)4]^{2+}}" }
    ]
  },
  {
    id: "chem_ionic_equations",
    category: "离子方程式",
    subject: "chem",
    level: "high",
    items: [
      { name: "酸碱中和", latex: "\\ce{H+ + OH- -> H2O}" },
      { name: "碳酸钙与盐酸", latex: "\\ce{CaCO3 + 2H+ -> Ca^{2+} + CO2 ^ + H2O}" },
      { name: "硫酸根检验", latex: "\\ce{Ba^{2+} + SO4^{2-} -> BaSO4 v}" },
      { name: "氯离子检验", latex: "\\ce{Ag+ + Cl- -> AgCl v}" },
      { name: "铁置换铜", latex: "\\ce{Fe + Cu^{2+} -> Fe^{2+} + Cu}" },
      { name: "铝离子与氢氧根", latex: "\\ce{Al^{3+} + 3OH- -> Al(OH)3 v}" }
    ]
  }
];
function mergeTemplateGroups(groups) {
  const seen = /* @__PURE__ */ new Set();
  return groups.filter((group) => {
    const key = group.id;
    if (seen.has(key))
      return false;
    seen.add(key);
    return true;
  });
}
const FORMULA_TEMPLATE_GROUPS = mergeTemplateGroups([
  ...enhancedTemplateGroups,
  ...raw.n || []
]);
const superscriptAndSubscriptGroups = [
  [
    template("□^{□}", `^{${p}}`, "script"),
    template("□_{□}", `_{${p}}`, "script"),
    template("□^{□}_{□}", `^{${p}}_{${p}}`, "script"),
    template("\\overline{□}", `\\overline{${p}}`, "script"),
    template("\\underline{□}", `\\underline{${p}}`, "script"),
    template("\\vec{□}", `\\vec{${p}}`, "script"),
    template("\\hat{□}", `\\hat{${p}}`, "script"),
    template("\\bar{□}", `\\bar{${p}}`, "script"),
    template("\\dot{□}", `\\dot{${p}}`, "script")
  ],
  [
    template("\\ddot{□}", `\\ddot{${p}}`, "script"),
    template("\\tilde{□}", `\\tilde{${p}}`, "script"),
    template("\\overbrace{□}", `\\overbrace{${p}}`, "script"),
    template("\\underbrace{□}", `\\underbrace{${p}}`, "script"),
    template("\\overrightarrow{□}", `\\overrightarrow{${p}}`, "script"),
    template("\\overleftarrow{□}", `\\overleftarrow{${p}}`, "script"),
    template("\\overleftrightarrow{□}", `\\overleftrightarrow{${p}}`, "script"),
    template("\\underrightarrow{□}", `\\underrightarrow{${p}}`, "script"),
    template("\\underleftarrow{□}", `\\underleftarrow{${p}}`, "script")
  ],
  [
    template("\\overset{□}{→}", `\\overset{${p}}{\\to}`, "script"),
    template("\\underset{□}{←}", `\\underset{${p}}{\\leftarrow}`, "script"),
    template("\\xleftarrow{□}", `\\xleftarrow{${p}}`, "script"),
    template("\\xrightarrow{□}", `\\xrightarrow{${p}}`, "script"),
    template("\\xleftrightarrow{□}", `\\xleftrightarrow{${p}}`, "script"),
    template("\\stackrel{□}{=}", `\\stackrel{${p}}{=}`, "script"),
    template("\\underset{□}{=}", `\\underset{${p}}{=}`, "script"),
    template("□^{\\prime}", "^{\\prime}", "script"),
    template("□^{\\prime\\prime}", "^{\\prime\\prime}", "script")
  ]
];
const largeOperatorGroups = [
  [
    template("\\sum_{□}^{□}", `\\sum_{${p}}^{${p}}`, "large"),
    template("\\prod_{□}^{□}", `\\prod_{${p}}^{${p}}`, "large"),
    template("\\coprod_{□}^{□}", `\\coprod_{${p}}^{${p}}`, "large"),
    template("\\bigcup_{□}^{□}", `\\bigcup_{${p}}^{${p}}`, "large"),
    template("\\bigcap_{□}^{□}", `\\bigcap_{${p}}^{${p}}`, "large"),
    template("\\bigvee_{□}^{□}", `\\bigvee_{${p}}^{${p}}`, "large"),
    template("\\bigwedge_{□}^{□}", `\\bigwedge_{${p}}^{${p}}`, "large")
  ],
  [
    template("\\int_{□}^{□}", `\\int_{${p}}^{${p}}`, "large"),
    template("\\iint_{□}^{□}", `\\iint_{${p}}^{${p}}`, "large"),
    template("\\iiint_{□}^{□}", `\\iiint_{${p}}^{${p}}`, "large"),
    template("\\oint_{□}^{□}", `\\oint_{${p}}^{${p}}`, "large"),
    template("\\oiint_{□}^{□}", `\\oiint_{${p}}^{${p}}`, "large"),
    template("\\oiiint_{□}^{□}", `\\oiiint_{${p}}^{${p}}`, "large")
  ],
  [
    template("\\sum", "\\sum", "op"),
    template("\\iiint", "\\iiint", "op"),
    template("\\bigcup", "\\bigcup", "op"),
    template("\\oint", "\\oint", "op"),
    template("\\bigwedge", "\\bigwedge", "op"),
    template("\\int", "\\int", "op"),
    template("\\prod", "\\prod", "op"),
    template("\\emptyset", "\\emptyset", "op"),
    template("\\bigvee", "\\bigvee", "op")
  ],
  [
    template("\\lim_{□\\to□}", `\\lim_{${p} \\to ${p}}`, "large"),
    template("\\frac{d□}{d□}", `\\frac{d${p}}{d${p}}`, "large"),
    template("\\partial", "\\partial", "large"),
    template("\\lim_{□}", `\\lim_{${p}}`, "large"),
    template("\\frac{\\partial□}{\\partial□}", `\\frac{\\partial ${p}}{\\partial ${p}}`, "large"),
    template("d", "d", "op")
  ],
  [
    template("\\nabla\\times□", `\\nabla\\times ${p}`, "large"),
    template("\\Delta□", `\\Delta ${p}`, "large"),
    template("\\nabla\\cdot□", `\\nabla\\cdot ${p}`, "large"),
    template("\\nabla□", `\\nabla ${p}`, "large")
  ]
];
const functionGroups = [
  [
    symbol("ln(□)", "\\ln(\\placeholder{})", "func"),
    symbol("log(□)", "\\log(\\placeholder{})", "func"),
    symbol("logₐ(□)", "\\log_{\\placeholder{}}(\\placeholder{})", "func"),
    symbol("log(10,□)", "\\log(10,\\placeholder{})", "func")
  ],
  [
    symbol("exp(□)", "\\exp(\\placeholder{})", "func"),
    symbol("sin(□)", "\\sin(\\placeholder{})", "func"),
    symbol("tan(□)", "\\tan(\\placeholder{})", "func"),
    symbol("sec(□)", "\\sec(\\placeholder{})", "func")
  ],
  [
    symbol("cos(□)", "\\cos(\\placeholder{})", "func"),
    symbol("cot(□)", "\\cot(\\placeholder{})", "func"),
    symbol("csc(□)", "\\csc(\\placeholder{})", "func")
  ],
  [
    symbol("sin⁻¹(□)", "\\sin^{-1}(\\placeholder{})", "func"),
    symbol("tan⁻¹(□)", "\\tan^{-1}(\\placeholder{})", "func"),
    symbol("sec⁻¹(□)", "\\sec^{-1}(\\placeholder{})", "func")
  ],
  [
    symbol("cos⁻¹(□)", "\\cos^{-1}(\\placeholder{})", "func"),
    symbol("cot⁻¹(□)", "\\cot^{-1}(\\placeholder{})", "func"),
    symbol("csc⁻¹(□)", "\\csc^{-1}(\\placeholder{})", "func")
  ],
  [
    symbol("arcsin(□)", "\\arcsin(\\placeholder{})", "func"),
    symbol("arctan(□)", "\\arctan(\\placeholder{})", "func"),
    symbol("arcsec(□)", "\\arcsec(\\placeholder{})", "func")
  ],
  [
    symbol("arccos(□)", "\\arccos(\\placeholder{})", "func"),
    symbol("arccot(□)", "\\arccot(\\placeholder{})", "func"),
    symbol("arccsc(□)", "\\arccsc(\\placeholder{})", "func")
  ],
  [
    symbol("min □", "\\min_{\\placeholder{}}", "func"),
    symbol("max □", "\\max_{\\placeholder{}}", "func")
  ]
];
const hyperbolicFunctionGroups = [
  [
    symbol("sinh(□)", "\\sinh(\\placeholder{})", "func"),
    symbol("tanh(□)", "\\tanh(\\placeholder{})", "func"),
    symbol("sech(□)", "\\operatorname{sech}(\\placeholder{})", "func")
  ],
  [
    symbol("csch(□)", "\\operatorname{csch}(\\placeholder{})", "func"),
    symbol("coth(□)", "\\coth(\\placeholder{})", "func"),
    symbol("cosh(□)", "\\cosh(\\placeholder{})", "func")
  ],
  [
    symbol("sinh⁻¹(□)", "\\sinh^{-1}(\\placeholder{})", "func"),
    symbol("tanh⁻¹(□)", "\\tanh^{-1}(\\placeholder{})", "func"),
    symbol("sech⁻¹(□)", "\\operatorname{sech}^{-1}(\\placeholder{})", "func")
  ],
  [
    symbol("cosh⁻¹(□)", "\\cosh^{-1}(\\placeholder{})", "func"),
    symbol("coth⁻¹(□)", "\\coth^{-1}(\\placeholder{})", "func"),
    symbol("csch⁻¹(□)", "\\operatorname{csch}^{-1}(\\placeholder{})", "func")
  ],
  [
    symbol("arcsinh(□)", "\\operatorname{arcsinh}(\\placeholder{})", "func"),
    symbol("arctanh(□)", "\\operatorname{arctanh}(\\placeholder{})", "func"),
    symbol("arcsech(□)", "\\operatorname{arcsech}(\\placeholder{})", "func")
  ],
  [
    symbol("arccosh(□)", "\\operatorname{arccosh}(\\placeholder{})", "func"),
    symbol("arccoth(□)", "\\operatorname{arccoth}(\\placeholder{})", "func"),
    symbol("arccsch(□)", "\\operatorname{arccsch}(\\placeholder{})", "func")
  ]
];
const chemicalCommonGroups = [
  [
    symbol("←", "\\leftarrow", "arrow"),
    symbol("→", "\\rightarrow", "arrow"),
    symbol("↔", "\\leftrightarrow", "arrow"),
    symbol("⇄", "\\rightleftarrows", "arrow"),
    symbol("⇌", "\\rightleftharpoons", "arrow"),
    symbol("↓", "\\downarrow", "arrow"),
    symbol("↑", "\\uparrow", "arrow"),
    symbol("Δ", "\\Delta", "arrow")
  ],
  [
    symbol("+", "+", "op"),
    symbol("-", "-", "op"),
    symbol("=", "=", "op"),
    symbol("±", "\\pm", "op"),
    symbol("≡", "\\equiv", "op"),
    symbol("—", "-", "op"),
    symbol("⋯", "\\cdots", "op")
  ],
  [
    symbol("≡", "\\equiv", "bond"),
    symbol("══", "=", "bond"),
    symbol("⇢", "\\rightarrow", "bond"),
    symbol("⋯⋯", "\\cdots", "bond"),
    symbol("⋮", "\\vdots", "bond")
  ],
  [
    symbol(latexLabel("^{227}_{90}\\mathrm{Th}^{+}"), "^{227}_{90}\\mathrm{Th}^{+}", "nuclear"),
    symbol(latexLabel("^{0}_{-1}\\mathrm{n}^{-}"), "^{0}_{-1}\\mathrm{n}^{-}", "nuclear"),
    symbol(latexLabel("\\mathrm{H}^{3}\\mathrm{PO}"), "\\mathrm{H}^{3}\\mathrm{PO}", "nuclear")
  ]
];
const FORMULA_MATH_SYMBOL_TABS = [
  {
    id: "common",
    label: "常用",
    icon: "⊞",
    groups: commonTemplateGroups
  },
  {
    id: "operators",
    label: "运算",
    icon: "⊞",
    groups: normalizeGroups(raw.o || [])
  },
  {
    id: "relations",
    label: "关系",
    icon: "↔",
    groups: normalizeGroups(raw.r || [])
  },
  {
    id: "arrows",
    label: "箭头",
    icon: "↔",
    groups: normalizeGroups(raw.l || [])
  },
  {
    id: "greek",
    label: "希腊",
    icon: "α",
    groups: normalizeGroups(raw.k || [])
  },
  {
    id: "matrix",
    label: "矩阵",
    icon: "▦",
    groups: matrixSymbols
  },
  {
    id: "scripts",
    label: "上下标",
    icon: "x",
    groups: superscriptAndSubscriptGroups
  },
  {
    id: "large",
    label: "大型运算",
    icon: "∑",
    groups: largeOperatorGroups
  },
  {
    id: "functions",
    label: "函数",
    icon: "ƒ",
    groups: functionGroups
  },
  {
    id: "trig",
    label: "sin双曲三角函数",
    icon: "ψ",
    groups: hyperbolicFunctionGroups
  }
];
const FORMULA_CHEM_SYMBOL_TABS = [
  {
    id: "chem-substance",
    label: "化学物质",
    icon: "⊞",
    groups: normalizeGroups(raw.h || [])
  },
  {
    id: "chem-ion",
    label: "化学离子",
    icon: "⊞",
    groups: normalizeGroups(raw.f || [])
  },
  {
    id: "chem-common",
    label: "常用符号",
    icon: "↔",
    groups: chemicalCommonGroups
  },
  {
    id: "chem-greek",
    label: "希腊字母",
    icon: "α",
    groups: normalizeGroups(raw.e || [])
  },
  {
    id: "chem-elements",
    label: "化学元素",
    icon: "↔",
    groups: normalizeGroups(raw.d || [])
  }
];
const FORMULA_SUBJECTS = [
  { id: "math", label: "数学" },
  { id: "physics", label: "物理" },
  { id: "chem", label: "化学" }
];
const FORMULA_LEVELS = [
  { id: "primary", label: "小学数学" },
  { id: "middle", label: "初中数学" },
  { id: "high", label: "高中数学" },
  { id: "uni", label: "高等数学" }
];
const mathliveStatic = "";
const mathliveFonts = "";
let mathLivePromise = null;
function ensureMathLive() {
  if (typeof window === "undefined" || typeof customElements === "undefined") {
    return Promise.resolve();
  }
  if (customElements.get("math-field")) {
    return Promise.resolve();
  }
  if (!mathLivePromise) {
    mathLivePromise = import("./mathlive.min-3a50a241.js").then(
      () => customElements.whenDefined("math-field").then(() => void 0)
    );
  }
  return mathLivePromise;
}
const _hoisted_1$a = {
  class: "WXE-latex-dialog",
  role: "dialog",
  "aria-modal": "true"
};
const _hoisted_2$9 = { class: "WXE-latex-header" };
const _hoisted_3$8 = { class: "brand" };
const _hoisted_4$4 = { class: "brand-title" };
const _hoisted_5$3 = { class: "brand-subtitle" };
const _hoisted_6$3 = { class: "WXE-latex-main" };
const _hoisted_7$3 = { class: "editor-toolbar" };
const _hoisted_8$2 = {
  key: 0,
  class: "template-popover"
};
const _hoisted_9$2 = { class: "search-box" };
const _hoisted_10$2 = { class: "subject-tabs" };
const _hoisted_11$2 = ["onClick"];
const _hoisted_12$2 = {
  key: 0,
  class: "level-grid"
};
const _hoisted_13$2 = ["onClick"];
const _hoisted_14$2 = { class: "template-list" };
const _hoisted_15$2 = { class: "template-item-head" };
const _hoisted_16$2 = { class: "template-title" };
const _hoisted_17$2 = ["onClick"];
const _hoisted_18$2 = ["innerHTML"];
const _hoisted_19$2 = {
  key: 0,
  class: "empty-tip"
};
const _hoisted_20$2 = { class: "top-tools" };
const _hoisted_21$2 = { class: "preview-head" };
const _hoisted_22$1 = { class: "preview-actions" };
const _hoisted_23$1 = { class: "display-switch" };
const _hoisted_24$1 = { class: "mode-switch" };
const _hoisted_25$1 = { class: "latex-render-pane" };
const _hoisted_26$1 = {
  key: 0,
  class: "symbol-tabs"
};
const _hoisted_27$1 = { class: "symbol-tab-scroll" };
const _hoisted_28$1 = ["onClick"];
const _hoisted_29$1 = {
  key: 0,
  class: "subject-mode-menu"
};
const _hoisted_30$1 = ["onClick"];
const _hoisted_31$1 = {
  key: 0,
  class: "mode-check",
  "aria-hidden": "true"
};
const _hoisted_32 = {
  key: 1,
  class: "symbol-palette"
};
const _hoisted_33 = ["onClick"];
const _hoisted_34 = ["innerHTML"];
const _hoisted_35 = {
  key: 2,
  class: "virtual-keyboard-panel"
};
const _hoisted_36 = { class: "keyboard-inner" };
const _hoisted_37 = { class: "keyboard-top" };
const _hoisted_38 = { class: "keyboard-tabs" };
const _hoisted_39 = ["onClick"];
const _hoisted_40 = ["disabled", "onPointerdown", "onPointerup", "onPointerleave", "onClick"];
const _hoisted_41 = ["innerHTML"];
const _hoisted_42 = {
  key: 0,
  class: "key-hint"
};
const _hoisted_43 = {
  key: 1,
  class: "key-caption"
};
const _hoisted_44 = { class: "matrix-grid" };
const _hoisted_45 = ["onMouseenter", "onClick"];
const _hoisted_46 = { class: "matrix-size-form" };
const _hoisted_47 = { class: "matrix-actions" };
const ALIGNED_START = "\\begin{aligned}";
const ALIGNED_END = "\\end{aligned}";
const LINE_BREAK_COMMAND = " \\\\\n";
const _sfc_main$d = /* @__PURE__ */ defineComponent({
  __name: "LatexFormulaDialog",
  props: {
    visible: { type: Boolean, default: true },
    modelValue: { default: void 0 },
    initialValue: { default: () => ({}) },
    latex: { default: void 0 },
    displayMode: { default: void 0 },
    subject: { default: void 0 },
    dialogTitle: { default: "LaTeX" },
    dialogSubtitle: { default: "多学科公式编辑 | 威学一百" },
    teleportTo: { type: [String, Boolean, null], default: "body" },
    closeOnClickOverlay: { type: Boolean, default: false },
    allowEmpty: { type: Boolean, default: false }
  },
  emits: ["confirm", "save", "cancel", "update:visible", "update:modelValue", "update:latex"],
  setup(__props, { emit: __emit }) {
    var _a;
    const props = __props;
    const emit = __emit;
    const subjects = FORMULA_SUBJECTS;
    const levels = FORMULA_LEVELS;
    const latexInput = ref(null);
    const latexCodePane = ref(null);
    const mathFieldEl = ref(null);
    const previewEl = ref(null);
    const toLatexString = (value) => typeof value === "string" ? value : value == null ? "" : String(value);
    const resolveInputAttrs = () => {
      let resolvedLatex = "";
      let resolvedDisplayMode = props.displayMode || "inline";
      let resolvedSubject = props.subject || "math";
      let resolvedTitle = "";
      let resolvedSource = "manual";
      let resolvedStyles = {};
      let resolvedKey = void 0;
      if (typeof props.modelValue === "string") {
        resolvedLatex = props.modelValue;
      } else if (props.modelValue && typeof props.modelValue === "object") {
        const mv = props.modelValue;
        if (mv.latex != null)
          resolvedLatex = toLatexString(mv.latex);
        if (mv.displayMode)
          resolvedDisplayMode = mv.displayMode;
        if (mv.subject)
          resolvedSubject = mv.subject;
        if (mv.title)
          resolvedTitle = mv.title;
        if (mv.source)
          resolvedSource = mv.source;
        if (mv.styles)
          resolvedStyles = { ...mv.styles };
        if (mv._key)
          resolvedKey = mv._key;
      } else if (typeof props.initialValue === "string") {
        resolvedLatex = props.initialValue;
      } else if (props.initialValue && typeof props.initialValue === "object") {
        const iv = props.initialValue;
        if (iv.latex != null)
          resolvedLatex = toLatexString(iv.latex);
        if (iv.displayMode)
          resolvedDisplayMode = iv.displayMode;
        if (iv.subject)
          resolvedSubject = iv.subject;
        if (iv.title)
          resolvedTitle = iv.title;
        if (iv.source)
          resolvedSource = iv.source;
        if (iv.styles)
          resolvedStyles = { ...iv.styles };
        if (iv._key)
          resolvedKey = iv._key;
      }
      if (props.latex !== void 0) {
        resolvedLatex = toLatexString(props.latex);
      }
      if (props.displayMode) {
        resolvedDisplayMode = props.displayMode;
      }
      if (props.subject) {
        resolvedSubject = props.subject;
      }
      return {
        latex: resolvedLatex,
        displayMode: resolvedDisplayMode,
        subject: resolvedSubject,
        title: resolvedTitle,
        source: resolvedSource,
        styles: resolvedStyles,
        _key: resolvedKey
      };
    };
    const initialAttrs = resolveInputAttrs();
    const latex = ref(initialAttrs.latex);
    const title = ref(initialAttrs.title);
    const subject = ref(initialAttrs.subject);
    const level = ref("primary");
    const displayMode = ref(initialAttrs.displayMode);
    const currentKey = ref(initialAttrs._key);
    const currentSource = ref(initialAttrs.source);
    const currentStyles = ref(initialAttrs.styles);
    const mode = ref("preview");
    const keyword = ref("");
    const symbolTab = ref(((_a = FORMULA_MATH_SYMBOL_TABS[0]) == null ? void 0 : _a.id) || "common");
    const snapshots = ref([latex.value]);
    const snapshotIndex = ref(0);
    const matrixPanelVisible = ref(false);
    const matrixPopoverStyle = ref({});
    const matrixRows = ref(3);
    const matrixCols = ref(3);
    const matrixType = ref("none");
    const syncingFromMathField = ref(false);
    const keyboardVisible = ref(false);
    const symbolPanelVisible = ref(true);
    const templateMenuOpen = ref(false);
    const subjectMenuOpen = ref(false);
    const formulaMenuOpen = ref(false);
    const activeFormulaSubmenu = ref(null);
    const activeFormulaSubmenuIndex = ref(0);
    const latexSourceWidth = ref(50);
    const keyboardTab = ref("numbers");
    const keyboardShiftLocked = ref(false);
    const shiftPointerHandled = ref(false);
    const hardwareShiftPressed = ref(false);
    const keyboardShift = computed(() => keyboardShiftLocked.value || hardwareShiftPressed.value);
    const subjectMap = {
      math: "math",
      physics: "phy",
      chem: "chem"
    };
    const subjectModeOptions = [
      { id: "math", label: "数学模式", icon: "math" },
      { id: "physics", label: "物理模式", icon: "physics" },
      { id: "chem", label: "化学模式", icon: "chem" }
    ];
    const activeSubjectMode = computed(() => subjectModeOptions.find((item) => item.id === subject.value) || subjectModeOptions[0]);
    const latexCodePaneStyle = computed(() => ({
      "--latex-source-width": `${latexSourceWidth.value}%`
    }));
    const MULTILINE_ENV_PATTERN = /\\begin\{(?:align\*?|aligned|alignat\*?|array|bmatrix|Bmatrix|cases|equation\*?|gather\*?|gathered|matrix|multline\*?|pmatrix|split|vmatrix)\}/;
    const getAlignedBody = (source) => {
      const trimmed = source.trim();
      if (!trimmed.startsWith(ALIGNED_START) || !trimmed.endsWith(ALIGNED_END))
        return null;
      return trimmed.slice(ALIGNED_START.length, -ALIGNED_END.length).trim();
    };
    const wrapAligned = (body) => `${ALIGNED_START}
${body.trim()}
${ALIGNED_END}`;
    const hasLineBreakCommand = (source) => /\\\\/.test(source);
    const hasRawLineBreak = (source) => /\r?\n/.test(source);
    const isMultilineLatex = (source) => {
      const trimmed = source.trim();
      return getAlignedBody(trimmed) != null || hasRawLineBreak(trimmed) || hasLineBreakCommand(trimmed);
    };
    const normalizeFormulaLatex = (source) => {
      const trimmed = source.trim();
      if (!trimmed)
        return "";
      const alignedBody = getAlignedBody(trimmed);
      if (alignedBody != null) {
        return wrapAligned(alignedBody);
      }
      if (MULTILINE_ENV_PATTERN.test(trimmed)) {
        return trimmed;
      }
      const rawLines = trimmed.split(/\r?\n/).map((line) => line.trim()).filter(Boolean);
      if (rawLines.length > 1) {
        return wrapAligned(rawLines.join(" \\\\\n"));
      }
      if (hasLineBreakCommand(trimmed)) {
        return wrapAligned(trimmed);
      }
      return trimmed;
    };
    const formulaMenuItems = [
      { id: "add-row-before", label: "Add Row Before", command: "addRowBefore", shortcut: "⇧⌥↩" },
      { id: "add-row-after", label: "Add Row After", command: "addRowAfter", shortcut: "⌥↩" },
      { id: "add-column-before", label: "Add Column Before", command: "addColumnBefore", shortcut: "⇧⌥→" },
      { id: "add-column-after", label: "Add Column After", command: "addColumnAfter", shortcut: "⌥→" },
      { id: "remove-row", label: "Delete Row", command: "removeRow" },
      { id: "remove-column", label: "Delete Column", command: "removeColumn" },
      {
        id: "borders",
        label: "Borders",
        children: [
          { id: "border-paren", label: "Parentheses", insert: `\\left(\\placeholder{}\\right)` },
          { id: "border-bracket", label: "Brackets", insert: `\\left[\\placeholder{}\\right]` },
          { id: "border-brace", label: "Braces", insert: `\\left\\{\\placeholder{}\\right\\}` },
          { id: "border-absolute", label: "Vertical Bars", insert: `\\left|\\placeholder{}\\right|` },
          { id: "border-double", label: "Double Bars", insert: `\\left\\|\\placeholder{}\\right\\|` }
        ]
      },
      {
        id: "insert-matrix",
        label: "Insert Matrix",
        children: [
          { id: "matrix-custom", label: "Matrix...", action: "open-matrix" },
          { id: "matrix-2x2", label: "2 x 2 Matrix", action: "insert-matrix-2x2" },
          { id: "matrix-3x3", label: "3 x 3 Matrix", action: "insert-matrix-3x3" },
          { id: "matrix-bracket", label: "Bracket Matrix...", action: "open-bracket-matrix" },
          { id: "matrix-paren", label: "Parentheses Matrix...", action: "open-paren-matrix" }
        ]
      },
      {
        id: "insert",
        label: "Insert",
        children: [
          { id: "insert-fraction", label: "Fraction", insert: `\\frac{\\placeholder{}}{\\placeholder{}}` },
          { id: "insert-sqrt", label: "Square Root", insert: `\\sqrt{\\placeholder{}}` },
          { id: "insert-power", label: "Superscript", insert: `^{\\placeholder{}}` },
          { id: "insert-subscript", label: "Subscript", insert: `_{\\placeholder{}}` },
          { id: "insert-sum", label: "Summation", insert: `\\sum_{\\placeholder{}}^{\\placeholder{}}` },
          { id: "insert-integral", label: "Integral", insert: `\\int_{\\placeholder{}}^{\\placeholder{}}\\placeholder{}\\,dx` },
          { id: "insert-limit", label: "Limit", insert: `\\lim_{\\placeholder{}\\to\\placeholder{}}` },
          { id: "insert-cases", label: "Cases", insert: `\\begin{cases}\\placeholder{}&\\placeholder{}\\\\\\placeholder{}&\\placeholder{}\\end{cases}` }
        ]
      },
      {
        id: "mode",
        label: "Mode",
        children: [
          { id: "mode-latex", label: "LaTeX", action: "mode-latex" },
          { id: "mode-preview", label: "Preview Mode", action: "mode-preview" },
          { id: "mode-inline", label: "Inline", action: "display-inline" },
          { id: "mode-block", label: "Display", action: "display-block" }
        ]
      },
      {
        id: "font-style",
        label: "Font Style",
        children: [
          { id: "font-bold", label: "Bold", insert: `\\mathbf{\\placeholder{}}` },
          { id: "font-italic", label: "Italic", insert: `\\mathit{\\placeholder{}}` },
          { id: "font-roman", label: "Roman", insert: `\\mathrm{\\placeholder{}}` },
          { id: "font-sans", label: "Sans Serif", insert: `\\mathsf{\\placeholder{}}` },
          { id: "font-mono", label: "Monospace", insert: `\\mathtt{\\placeholder{}}` }
        ]
      },
      {
        id: "color",
        label: "Color",
        children: [
          { id: "color-black", label: "Black", insert: `\\textcolor{black}{\\placeholder{}}` },
          { id: "color-red", label: "Red", insert: `\\textcolor{red}{\\placeholder{}}` },
          { id: "color-blue", label: "Blue", insert: `\\textcolor{blue}{\\placeholder{}}` },
          { id: "color-green", label: "Green", insert: `\\textcolor{green}{\\placeholder{}}` },
          { id: "color-orange", label: "Orange", insert: `\\textcolor{orange}{\\placeholder{}}` },
          { id: "color-purple", label: "Purple", insert: `\\textcolor{purple}{\\placeholder{}}` }
        ]
      },
      {
        id: "background",
        label: "Background",
        children: [
          { id: "bg-yellow", label: "Yellow", insert: `\\colorbox{yellow}{\\placeholder{}}` },
          { id: "bg-blue", label: "Blue", insert: `\\colorbox{#dbeafe}{\\placeholder{}}` },
          { id: "bg-green", label: "Green", insert: `\\colorbox{#dcfce7}{\\placeholder{}}` },
          { id: "bg-red", label: "Red", insert: `\\colorbox{#fee2e2}{\\placeholder{}}` }
        ]
      },
      { id: "cut", label: "Cut", action: "cut", shortcut: "⌘X" },
      {
        id: "copy",
        label: "Copy",
        children: [
          { id: "copy-latex", label: "Copy LaTeX", action: "copy-latex" },
          { id: "copy-selection", label: "Copy Selection", action: "copy", shortcut: "⌘C" }
        ]
      },
      { id: "paste", label: "Paste", action: "paste", shortcut: "⌘V" },
      { id: "select-all", label: "Select All", command: "selectAll", shortcut: "⌘A" }
    ];
    computed(() => {
      var _a2;
      return ((_a2 = formulaMenuItems.find((item) => item.id === activeFormulaSubmenu.value)) == null ? void 0 : _a2.children) || [];
    });
    computed(() => ({
      top: `${8 + activeFormulaSubmenuIndex.value * 36}px`
    }));
    const filteredGroups = computed(() => {
      const search = keyword.value.toLowerCase();
      return FORMULA_TEMPLATE_GROUPS.filter((group) => group.subject === subjectMap[subject.value]).filter((group) => subject.value === "math" ? group.level === level.value : true).map((group) => ({
        ...group,
        items: search ? group.items.filter((item) => `${item.name} ${item.latex}`.toLowerCase().includes(search)) : group.items
      })).filter((group) => group.items.length > 0);
    });
    const activeSymbolGroups = computed(() => {
      var _a2;
      return ((_a2 = activeSubjectSymbolTabs.value.find((tab) => tab.id === symbolTab.value)) == null ? void 0 : _a2.groups) || [];
    });
    const activeSubjectSymbolTabs = computed(() => {
      return subject.value === "chem" ? FORMULA_CHEM_SYMBOL_TABS : FORMULA_MATH_SYMBOL_TABS;
    });
    const renderTemplateLatex = (source) => {
      return renderLatexHtml(source, "inline");
    };
    const renderSymbolDisplay = (symbol2) => {
      const display = String(symbol2.display || "");
      if (!display.includes("latex-symbol-label"))
        return display;
      const source = display.replace(/<[^>]*>/g, "").replace(/□/g, "\\Box");
      return renderLatexHtml(source, "inline");
    };
    const symbolButtonClass = (symbol2, groupIndex) => {
      const typeClass = symbol2.type ? `symbol-${symbol2.type}` : "symbol-default";
      return [typeClass, `symbol-tone-${groupIndex % 4}`];
    };
    const symbolTabIconClass = (tabId) => {
      if (["common", "operators", "chem-substance", "chem-ion"].includes(tabId))
        return "tab-icon-grid";
      if (["relations", "chem-common"].includes(tabId))
        return "tab-icon-link";
      if (["arrows", "chem-elements"].includes(tabId))
        return "tab-icon-arrow";
      if (["greek", "chem-greek"].includes(tabId))
        return "tab-icon-alpha";
      if (tabId === "matrix")
        return "tab-icon-matrix";
      if (tabId === "scripts")
        return "tab-icon-script";
      if (tabId === "large")
        return "tab-icon-sigma";
      if (tabId === "functions")
        return "tab-icon-function";
      if (tabId === "trig")
        return "tab-icon-psi";
      return "tab-icon-grid";
    };
    const keyboardTabs = [
      { id: "numbers", label: "123" },
      { id: "symbols", label: "∞≠∈" },
      { id: "letters", label: "abc" },
      { id: "greek", label: "αβγ" }
    ];
    const numberKeys = [
      { label: "x", command: "x", shiftedCommand: "y", hint: "y" },
      { label: "n", command: "n", shiftedCommand: "a", hint: "a" },
      { label: "", kind: "spacer" },
      { label: "7", command: "7" },
      { label: "8", command: "8" },
      { label: "9", command: "9" },
      { label: "÷", command: "\\div" },
      { label: "", kind: "spacer" },
      { label: "e", command: "e", shiftedCommand: "\\ln(\\placeholder{})", hint: "ln" },
      { label: "i", command: "i" },
      { label: "π", command: "\\pi", shiftedCommand: "\\sin(\\placeholder{})", hint: "sin" },
      { label: "&lt;", command: "<" },
      { label: "&gt;", command: ">" },
      { label: "", kind: "spacer" },
      { label: "4", command: "4" },
      { label: "5", command: "5" },
      { label: "6", command: "6" },
      { label: "×", command: "\\times" },
      { label: "", kind: "spacer" },
      { label: "□<sup>2</sup>", command: "^{2}", shiftedCommand: "^{\\placeholder{}}" },
      { label: "□<sup>□</sup>", command: "^{\\placeholder{}}" },
      { label: "√□", command: "\\sqrt{\\placeholder{}}" },
      { label: "(", command: "(" },
      { label: ")", command: ")" },
      { label: "", kind: "spacer" },
      { label: "1", command: "1" },
      { label: "2", command: "2" },
      { label: "3", command: "3" },
      { label: "−", command: "-" },
      { label: "", kind: "spacer" },
      { label: "∫□dx", command: "\\int_{0}^{\\infty}\\placeholder{}\\,dx" },
      { label: "∀", command: "\\forall" },
      { label: "⌫", kind: "backspace" },
      { label: "⇧", kind: "shift", wide: true },
      { label: "", kind: "spacer" },
      { label: "0", command: "0" },
      { label: ".", command: "." },
      { label: "=", command: "=" },
      { label: "+", command: "+" },
      { label: "", kind: "spacer" },
      { label: "‹", kind: "nav" },
      { label: "›", kind: "nav" },
      { label: "↵", kind: "enter" }
    ];
    const numberShiftKeys = [
      { label: "y", command: "y" },
      { label: "a", command: "a" },
      { label: "", kind: "spacer" },
      { label: '<span class="blue-placeholder"></span><sup>7</sup>', command: "^{7}" },
      { label: '<span class="blue-placeholder"></span><sup>8</sup>', command: "^{8}" },
      { label: '<span class="blue-placeholder"></span><sup>9</sup>', command: "^{9}" },
      { label: '<span class="stack-label"><span>1</span><span></span></span>', command: "\\frac{1}{\\placeholder{}}" },
      { label: "", kind: "spacer" },
      { label: "ln", command: "\\ln(\\placeholder{})" },
      { label: "i", command: "i" },
      { label: "sin", command: "\\sin(\\placeholder{})" },
      { label: "≤", command: "\\leq" },
      { label: "≥", command: "\\geq" },
      { label: "", kind: "spacer" },
      { label: '<span class="blue-placeholder"></span><sup>4</sup>', command: "^{4}" },
      { label: '<span class="blue-placeholder"></span><sup>5</sup>', command: "^{5}" },
      { label: '<span class="blue-placeholder"></span><sup>6</sup>', command: "^{6}" },
      { label: "×", command: "\\times" },
      { label: "", kind: "spacer" },
      { label: '<span class="blue-placeholder"></span>′', command: "^{\\prime}" },
      { label: '<span class="blue-placeholder"></span><span class="empty-box"></span>', command: "^{\\placeholder{}}" },
      { label: "<sup>□</sup>√□", command: "\\sqrt[\\placeholder{}]{\\placeholder{}}" },
      { label: "[", command: "[" },
      { label: "]", command: "]" },
      { label: "", kind: "spacer" },
      { label: '<span class="blue-placeholder"></span><sup>−1</sup>', command: "^{-1}" },
      { label: '<span class="blue-placeholder"></span><sup>2</sup>', command: "^{2}" },
      { label: '<span class="blue-placeholder"></span><sup>3</sup>', command: "^{3}" },
      { label: "±", command: "\\pm" },
      { label: "", kind: "spacer" },
      { label: "∫", command: "\\int" },
      { label: "∃", command: "\\exists" },
      { label: "⌫", kind: "backspace", tone: "danger" },
      { label: "⇧", kind: "shift", wide: true },
      { label: "", kind: "spacer" },
      { label: "∞", command: "\\infty" },
      { label: ",", command: "," },
      { label: "≠", command: "\\ne" },
      { label: "∑", command: "\\sum" },
      { label: "", kind: "spacer" },
      { label: "≪", kind: "nav" },
      { label: "≫", kind: "nav" },
      { label: "⊕", command: "\\oplus" }
    ];
    const symbolKeys = [
      { label: "sin", command: "\\sin(\\placeholder{})", shiftedCommand: "\\sin^{-1}(\\placeholder{})", hint: "sin⁻¹" },
      { label: "ln", command: "\\ln(\\placeholder{})" },
      { label: "abs", command: "\\left|\\placeholder{}\\right|" },
      { label: "→", command: "\\rightarrow", shiftedCommand: "\\Rightarrow", hint: "⇒" },
      { label: "∃", command: "\\exists" },
      { label: "∈", command: "\\in", shiftedCommand: "\\notin", hint: "∉" },
      { label: "∪", command: "\\cup" },
      { label: "□→□", command: "\\overset{\\placeholder{}}{\\rightarrow}", hint: "←" },
      { label: "lim□", command: "\\lim_{\\placeholder{} \\to \\placeholder{}}" },
      { label: "e", command: "e" },
      { label: "cos", command: "\\cos(\\placeholder{})", shiftedCommand: "\\cos^{-1}(\\placeholder{})", hint: "cos⁻¹" },
      { label: "log", command: "\\log(\\placeholder{})", shiftedCommand: "\\log_{10}(\\placeholder{})", hint: "log₁₀" },
      { label: "|□|", command: "\\left|\\placeholder{}\\right|" },
      { label: "←", command: "\\leftarrow", shiftedCommand: "\\Leftarrow", hint: "⇐" },
      { label: "∀", command: "\\forall" },
      { label: "∋", command: "\\ni", shiftedCommand: "\\not\\ni", hint: "∌" },
      { label: "∩", command: "\\cap" },
      { label: "□", command: "\\Box" },
      { label: "∫", command: "\\int" },
      { label: "π", command: "\\pi" },
      { label: "tan", command: "\\tan(\\placeholder{})", shiftedCommand: "\\tan^{-1}(\\placeholder{})", hint: "tan⁻¹" },
      { label: "exp", command: "\\exp(\\placeholder{})" },
      { label: "‖□‖", command: "\\left\\|\\placeholder{}\\right\\|" },
      { label: "↔", command: "\\leftrightarrow", shiftedCommand: "\\Leftrightarrow", hint: "↔" },
      { label: "|", command: "|" },
      { label: "□<sup>c</sup>", command: "^{c}", hint: "c" },
      { label: "⊂", command: "\\subset" },
      { label: "□′", command: "^{\\prime}", hint: "″" },
      { label: "d", command: "d", hint: "∂" },
      { label: "∞", command: "\\infty" },
      { label: "⇧", kind: "shift", wide: true },
      { label: ",", command: "," },
      { label: ":", command: ":" },
      { label: "·", command: "\\cdot", caption: "centered dot" },
      { label: "", kind: "spacer" },
      { label: "‹", kind: "nav" },
      { label: "›", kind: "nav" },
      { label: "⌫", kind: "backspace" },
      { label: "↵", kind: "enter" }
    ];
    const symbolShiftKeys = [
      { label: "sin<sup>−1</sup>", command: "\\sin^{-1}(\\placeholder{})" },
      { label: "ln", command: "\\ln(\\placeholder{})" },
      { label: "abs", command: "\\operatorname{abs}(\\placeholder{})" },
      { label: "⇒", command: "\\Rightarrow" },
      { label: "∄", command: "\\nexists" },
      { label: "∈/", command: "\\notin" },
      { label: "∪", command: "\\cup" },
      { label: '←<span class="blue-placeholder"></span>', command: "\\xleftarrow{\\placeholder{}}" },
      { label: '<span class="small-limit">lim<br><small>x→∞</small></span>', command: "\\lim_{x\\to\\infty}" },
      { label: "e", command: "e" },
      { label: "cos<sup>−1</sup>", command: "\\cos^{-1}(\\placeholder{})" },
      { label: "log<sub>10</sub>", command: "\\log_{10}(\\placeholder{})" },
      { label: "|□|", command: "\\left|\\placeholder{}\\right|" },
      { label: "⇐", command: "\\Leftarrow" },
      { label: "¬", command: "\\neg" },
      { label: "∌", command: "\\not\\ni" },
      { label: "∩", command: "\\cap" },
      { label: '<span class="blue-placeholder"></span>', command: "\\Box" },
      { label: "∬", command: "\\iint" },
      { label: "τ", command: "\\tau" },
      { label: "tan<sup>−1</sup>", command: "\\tan^{-1}(\\placeholder{})" },
      { label: "exp", command: "\\exp(\\placeholder{})" },
      { label: "‖□‖", command: "\\left\\|\\placeholder{}\\right\\|" },
      { label: "↔", command: "\\leftrightarrow" },
      { label: "!", command: "!" },
      { label: '<span class="blue-placeholder"></span><sup>c</sup><small>complement</small>', command: "^{c}" },
      { label: "⊆", command: "\\subseteq" },
      { label: '<span class="blue-placeholder"></span>″', command: "^{\\prime\\prime}" },
      { label: "∂", command: "\\partial" },
      { label: "∞", command: "\\infty" },
      { label: "⇧", kind: "shift", wide: true },
      { label: ";", command: ";" },
      { label: "∴", command: "\\therefore" },
      { label: "*", command: "\\ast", caption: "centered dot" },
      { label: "", kind: "spacer" },
      { label: "≪", kind: "nav" },
      { label: "≫", kind: "nav" },
      { label: "⌫", kind: "backspace", tone: "danger" },
      { label: "⊕", command: "\\oplus" }
    ];
    const letterRows = [
      "1234567890",
      "qwertyuiop",
      "asdfghjkl",
      "zxcvbnm"
    ];
    const letterKeys = computed(() => {
      const keys = [];
      letterRows.forEach((row, rowIndex) => {
        if (rowIndex === 2)
          keys.push({ label: "", kind: "spacer" });
        if (rowIndex === 3)
          keys.push({ label: "⇧", kind: "shift", wide: true });
        row.split("").forEach((char) => {
          keys.push({ label: char, command: char });
        });
        if (rowIndex <= 2)
          keys.push({ label: "", kind: "spacer" });
        if (rowIndex === 3)
          keys.push({ label: "⌫", kind: "backspace", wide: true });
      });
      keys.push(
        { label: "−", command: "-" },
        { label: "+", command: "+" },
        { label: "=", command: "=" },
        { label: " ", command: " ", wide: true },
        { label: ",", command: "," },
        { label: ".", command: "." },
        { label: "‹", kind: "nav" },
        { label: "›", kind: "nav" },
        { label: "↵", kind: "enter", wide: true }
      );
      return keys;
    });
    const letterShiftKeys = computed(() => {
      const keys = [];
      ["1234567890", "QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM"].forEach((row, rowIndex) => {
        if (rowIndex === 2)
          keys.push({ label: "", kind: "spacer" });
        if (rowIndex === 3)
          keys.push({ label: "⇧", kind: "shift", wide: true });
        row.split("").forEach((char, index) => {
          let label = char;
          let command = char;
          if (rowIndex === 0 && char === "5")
            label = '<span class="blue-placeholder"></span><span class="empty-box block"></span>';
          if (rowIndex === 0 && char === "6")
            label = '<span class="blue-placeholder"></span><sup>□</sup>';
          if (rowIndex === 0 && char === "8") {
            label = "×";
            command = "\\times";
          }
          if (rowIndex === 0 && char === "9")
            label = "(";
          if (rowIndex === 0 && char === "0")
            label = ")";
          keys.push({ label, command });
        });
        if (rowIndex <= 2)
          keys.push({ label: "", kind: "spacer" });
        if (rowIndex === 3)
          keys.push({ label: "⌫", kind: "backspace", wide: true, tone: "danger" });
      });
      keys.push(
        { label: "±", command: "\\pm" },
        { label: "∑", command: "\\sum" },
        { label: "≠", command: "\\ne" },
        { label: " ", command: " ", wide: true },
        { label: ";", command: ";" },
        { label: ",", command: "," },
        { label: "≪", kind: "nav" },
        { label: "≫", kind: "nav" },
        { label: "⊕", command: "\\oplus", wide: true }
      );
      return keys;
    });
    const greekKeys = [
      { label: "φ", command: "\\varphi", caption: "phi var." },
      { label: "ς", command: "\\varsigma", caption: "sigma var." },
      { label: "ε", command: "\\epsilon", caption: "epsilon" },
      { label: "ρ", command: "\\rho", caption: "rho" },
      { label: "τ", command: "\\tau", caption: "tau" },
      { label: "υ", command: "\\upsilon", caption: "upsilon" },
      { label: "θ", command: "\\theta", caption: "theta" },
      { label: "ι", command: "\\iota", caption: "iota" },
      { label: "ο", command: "o", caption: "omicron" },
      { label: "π", command: "\\pi", caption: "pi" },
      { label: "", kind: "spacer" },
      { label: "", kind: "spacer" },
      { label: "α", command: "\\alpha", caption: "alpha" },
      { label: "σ", command: "\\sigma", caption: "sigma" },
      { label: "δ", command: "\\delta", caption: "delta" },
      { label: "ϕ", command: "\\phi", caption: "phi" },
      { label: "γ", command: "\\gamma", caption: "gamma" },
      { label: "η", command: "\\eta", caption: "eta" },
      { label: "ξ", command: "\\xi", caption: "xi" },
      { label: "κ", command: "\\kappa", caption: "kappa" },
      { label: "λ", command: "\\lambda", caption: "lambda" },
      { label: "", kind: "spacer" },
      { label: "⇧", kind: "shift", wide: true },
      { label: "ζ", command: "\\zeta", caption: "zeta" },
      { label: "χ", command: "\\chi", caption: "chi" },
      { label: "ψ", command: "\\psi", caption: "psi" },
      { label: "ω", command: "\\omega", caption: "omega" },
      { label: "β", command: "\\beta", caption: "beta" },
      { label: "ν", command: "\\nu", caption: "nu" },
      { label: "μ", command: "\\mu", caption: "mu" },
      { label: "⌫", kind: "backspace", wide: true },
      { label: "", kind: "spacer" },
      { label: "", kind: "spacer" },
      { label: "ɛ", command: "\\varepsilon", caption: "epsilon var." },
      { label: "ϑ", command: "\\vartheta", caption: "theta var." },
      { label: "ϰ", command: "\\varkappa", caption: "kappa var." },
      { label: "ϖ", command: "\\varpi", caption: "pi var." },
      { label: "ϱ", command: "\\varrho", caption: "rho var." },
      { label: "‹", kind: "nav" },
      { label: "›", kind: "nav" },
      { label: "↵", kind: "enter" }
    ];
    const greekShiftKeys = [
      { label: "Φ", command: "\\Phi" },
      { label: "Σ", command: "\\Sigma" },
      { label: "Ε", command: "E" },
      { label: "Ρ", command: "P" },
      { label: "Τ", command: "T" },
      { label: "Υ", command: "\\Upsilon" },
      { label: "Θ", command: "\\Theta" },
      { label: "Ι", command: "I" },
      { label: "Ο", command: "O" },
      { label: "Π", command: "\\Pi" },
      { label: "", kind: "spacer" },
      { label: "", kind: "spacer" },
      { label: "Α", command: "A" },
      { label: "Σ", command: "\\Sigma" },
      { label: "Δ", command: "\\Delta" },
      { label: "Φ", command: "\\Phi" },
      { label: "Γ", command: "\\Gamma" },
      { label: "Η", command: "H" },
      { label: "Ξ", command: "\\Xi" },
      { label: "Κ", command: "K" },
      { label: "Λ", command: "\\Lambda" },
      { label: "", kind: "spacer" },
      { label: "⇧", kind: "shift", wide: true },
      { label: "Ζ", command: "Z" },
      { label: "Χ", command: "X" },
      { label: "Ψ", command: "\\Psi" },
      { label: "Ω", command: "\\Omega" },
      { label: "Β", command: "B" },
      { label: "Ν", command: "N" },
      { label: "Μ", command: "M" },
      { label: "⌫", kind: "backspace", wide: true, tone: "danger" },
      { label: "", kind: "spacer" },
      { label: "", kind: "spacer" },
      { label: "ε", command: "\\varepsilon", caption: "epsilon var." },
      { label: "ϑ", command: "\\vartheta", caption: "theta var." },
      { label: "ϰ", command: "\\varkappa", caption: "kappa var." },
      { label: "ϖ", command: "\\varpi", caption: "pi var." },
      { label: "ϱ", command: "\\varrho", caption: "rho var." },
      { label: "≪", kind: "nav" },
      { label: "≫", kind: "nav" },
      { label: "⊕", command: "\\oplus" }
    ];
    const activeKeyboardKeys = computed(() => {
      if (keyboardTab.value === "symbols")
        return keyboardShift.value ? symbolShiftKeys : symbolKeys;
      if (keyboardTab.value === "letters")
        return keyboardShift.value ? letterShiftKeys.value : letterKeys.value;
      if (keyboardTab.value === "greek")
        return keyboardShift.value ? greekShiftKeys : greekKeys;
      return keyboardShift.value ? numberShiftKeys : numberKeys;
    });
    const matrixCells = computed(() => {
      const cells = [];
      for (let row = 1; row <= 6; row += 1) {
        for (let col = 1; col <= 6; col += 1) {
          cells.push({ key: `${row}-${col}`, row, col });
        }
      }
      return cells;
    });
    const renderPreview = async () => {
      await nextTick();
      const normalizedLatex = normalizeFormulaLatex(latex.value);
      renderLatexElement(previewEl.value, normalizedLatex, displayMode.value);
    };
    const setSubject = (nextSubject) => {
      subject.value = nextSubject;
      if (nextSubject !== "math")
        level.value = "high";
    };
    const syncMathFieldValue = () => {
      if (syncingFromMathField.value)
        return;
      const field = mathFieldEl.value;
      if (!field || field.value === latex.value)
        return;
      field.value = latex.value;
    };
    const prepareMathField = async () => {
      await ensureMathLive();
      await nextTick();
      const field = mathFieldEl.value;
      if (!field)
        return null;
      field.virtualKeyboardMode = "manual";
      field.smartMode = true;
      const normalizedLatex = normalizeFormulaLatex(latex.value);
      if (normalizedLatex !== latex.value) {
        latex.value = normalizedLatex;
        recordSnapshot();
      }
      syncMathFieldValue();
      return field;
    };
    const focusLatexInput = async () => {
      var _a2;
      mode.value = "latex";
      await nextTick();
      (_a2 = latexInput.value) == null ? void 0 : _a2.focus();
    };
    const focusMathField = async () => {
      mode.value = "preview";
      const field = await prepareMathField();
      field == null ? void 0 : field.focus();
      return field;
    };
    const focusActiveEditor = async () => {
      if (mode.value === "preview") {
        await focusMathField();
        return;
      }
      await focusLatexInput();
    };
    const handleWorkspacePointerDown = (event) => {
      const target = event.target;
      if (!target)
        return;
      if (target.closest("button, input, textarea, select, .latex-split-resizer")) {
        return;
      }
      if (target.closest(".mathlive-field")) {
        void focusMathField();
        return;
      }
      event.preventDefault();
      void focusActiveEditor();
    };
    const recordSnapshot = () => {
      const current = snapshots.value[snapshotIndex.value];
      if (current === latex.value)
        return;
      snapshots.value = snapshots.value.slice(0, snapshotIndex.value + 1);
      snapshots.value.push(latex.value);
      snapshotIndex.value = snapshots.value.length - 1;
    };
    const handleMathFieldInput = (event) => {
      const field = event.target;
      syncingFromMathField.value = true;
      latex.value = toLatexString(field.value);
      recordSnapshot();
      nextTick(() => {
        syncingFromMathField.value = false;
      });
    };
    const historyBack = () => {
      if (snapshotIndex.value <= 0)
        return;
      snapshotIndex.value -= 1;
      latex.value = snapshots.value[snapshotIndex.value];
    };
    const historyForward = () => {
      if (snapshotIndex.value >= snapshots.value.length - 1)
        return;
      snapshotIndex.value += 1;
      latex.value = snapshots.value[snapshotIndex.value];
    };
    const toggleKeyboard = async () => {
      keyboardVisible.value = !keyboardVisible.value;
      if (keyboardVisible.value) {
        mode.value = "preview";
        await prepareMathField();
      } else {
        keyboardShiftLocked.value = false;
        shiftPointerHandled.value = false;
      }
    };
    const toggleTemplateMenu = () => {
      templateMenuOpen.value = !templateMenuOpen.value;
      subjectMenuOpen.value = false;
      formulaMenuOpen.value = false;
      activeFormulaSubmenu.value = null;
    };
    const handleLatexResizeMove = (event) => {
      const pane = latexCodePane.value;
      if (!pane)
        return;
      const rect = pane.getBoundingClientRect();
      if (!rect.width)
        return;
      const nextWidth = (event.clientX - rect.left) / rect.width * 100;
      latexSourceWidth.value = Math.min(75, Math.max(25, nextWidth));
    };
    const stopLatexResize = () => {
      document.removeEventListener("pointermove", handleLatexResizeMove);
      document.removeEventListener("pointerup", stopLatexResize);
    };
    const startLatexResize = (event) => {
      event.preventDefault();
      document.addEventListener("pointermove", handleLatexResizeMove);
      document.addEventListener("pointerup", stopLatexResize);
    };
    const executeMathCommand = async (command) => {
      const field = await focusMathField();
      if (!(field == null ? void 0 : field.executeCommand))
        return;
      try {
        field.executeCommand(command);
      } catch {
        return;
      }
      latex.value = toLatexString(field.value);
      recordSnapshot();
    };
    const copyFormula = async () => {
      await executeMathCommand("copyToClipboard");
    };
    const cutFormula = async () => {
      const field = await focusMathField();
      if (!(field == null ? void 0 : field.executeCommand))
        return;
      field.executeCommand("copyToClipboard");
      field.executeCommand("deleteAll");
      latex.value = toLatexString(field.value);
      recordSnapshot();
    };
    const pasteFormula = async () => {
      var _a2, _b;
      const text = await ((_b = (_a2 = navigator.clipboard) == null ? void 0 : _a2.readText) == null ? void 0 : _b.call(_a2).catch(() => ""));
      if (text)
        await insertLatex(text);
    };
    const insertPresetMatrix = async (rows, cols, type = "none") => {
      matrixRows.value = rows;
      matrixCols.value = cols;
      matrixType.value = type;
      await insertMatrix();
    };
    const closeFloatingMenus = () => {
      templateMenuOpen.value = false;
      subjectMenuOpen.value = false;
      formulaMenuOpen.value = false;
      activeFormulaSubmenu.value = null;
    };
    const handleGlobalKeyDown = (event) => {
      if (event.key === "Escape") {
        closeFloatingMenus();
      }
      if (event.key === "Shift")
        hardwareShiftPressed.value = true;
    };
    const handleGlobalKeyUp = (event) => {
      if (event.key === "Shift")
        hardwareShiftPressed.value = false;
    };
    const setSubjectMode = (nextSubject) => {
      setSubject(nextSubject);
      subjectMenuOpen.value = false;
    };
    const deleteBackward = async () => {
      if (mode.value === "preview") {
        const field = await focusMathField();
        if (field == null ? void 0 : field.executeCommand) {
          field.executeCommand("deleteBackward");
          latex.value = toLatexString(field.value);
          recordSnapshot();
          return;
        }
      }
      await focusLatexInput();
      const input = latexInput.value;
      if (!input)
        return;
      const start = input.selectionStart ?? latex.value.length;
      const end = input.selectionEnd ?? start;
      if (start === end && start > 0) {
        latex.value = `${latex.value.slice(0, start - 1)}${latex.value.slice(end)}`;
        await nextTick();
        input.setSelectionRange(start - 1, start - 1);
      } else {
        latex.value = `${latex.value.slice(0, start)}${latex.value.slice(end)}`;
        await nextTick();
        input.setSelectionRange(start, start);
      }
      recordSnapshot();
    };
    const moveKeyboardCursor = async (direction) => {
      var _a2;
      if (mode.value === "preview") {
        const field = await focusMathField();
        (_a2 = field == null ? void 0 : field.executeCommand) == null ? void 0 : _a2.call(field, direction === "left" ? "moveToPreviousChar" : "moveToNextChar");
        return;
      }
      await focusLatexInput();
      const input = latexInput.value;
      if (!input)
        return;
      const current = input.selectionStart ?? latex.value.length;
      const nextPos = direction === "left" ? Math.max(0, current - 1) : Math.min(latex.value.length, current + 1);
      input.setSelectionRange(nextPos, nextPos);
    };
    const handleKeyboardKey = async (key) => {
      if (key.kind === "spacer")
        return;
      if (key.kind === "shift") {
        if (shiftPointerHandled.value) {
          shiftPointerHandled.value = false;
          return;
        }
        keyboardShiftLocked.value = !keyboardShiftLocked.value;
        return;
      }
      if (key.kind === "backspace") {
        await deleteBackward();
        return;
      }
      if (key.kind === "enter") {
        await insertFormulaLineBreak();
        return;
      }
      if (key.kind === "nav") {
        await moveKeyboardCursor(key.label === "‹" ? "left" : "right");
        return;
      }
      await insertLatex(keyboardShift.value && key.shiftedCommand || key.command || key.label);
    };
    const handleKeyboardPointerDown = (key, event) => {
      if (key.kind !== "shift")
        return;
      event.preventDefault();
      shiftPointerHandled.value = true;
      keyboardShiftLocked.value = !keyboardShiftLocked.value;
    };
    const handleKeyboardPointerUp = (key, event) => {
      if (key.kind !== "shift")
        return;
      event.preventDefault();
    };
    const insertLatex = async (command) => {
      if (mode.value === "preview") {
        const field = await focusMathField();
        if (field == null ? void 0 : field.insert) {
          field.insert(command);
          latex.value = toLatexString(field.value);
          recordSnapshot();
          return;
        }
      }
      await focusLatexInput();
      const input = latexInput.value;
      if (!input) {
        latex.value += command;
        recordSnapshot();
        return;
      }
      const start = input.selectionStart ?? latex.value.length;
      const end = input.selectionEnd ?? start;
      latex.value = `${latex.value.slice(0, start)}${command}${latex.value.slice(end)}`;
      await nextTick();
      const nextPos = start + command.length;
      input.setSelectionRange(nextPos, nextPos);
      recordSnapshot();
    };
    const getAlignedRange = (source) => {
      const start = source.indexOf(ALIGNED_START);
      const end = source.lastIndexOf(ALIGNED_END);
      if (start < 0 || end < start)
        return null;
      let bodyStart = start + ALIGNED_START.length;
      if (source.slice(bodyStart, bodyStart + 2) === "\r\n") {
        bodyStart += 2;
      } else if (source[bodyStart] === "\n") {
        bodyStart += 1;
      }
      return {
        start,
        bodyStart,
        bodyEnd: end,
        end: end + ALIGNED_END.length
      };
    };
    const moveLatexCursor = async (position) => {
      await nextTick();
      const input = latexInput.value;
      if (!input)
        return;
      input.focus();
      input.setSelectionRange(position, position);
    };
    const createLineBreakEdit = (source, selectionStart, selectionEnd = selectionStart) => {
      const original = toLatexString(source);
      const range = getAlignedRange(original);
      if (range) {
        const start2 = Math.min(Math.max(selectionStart, range.bodyStart), range.bodyEnd);
        const end2 = Math.min(Math.max(selectionEnd, start2), range.bodyEnd);
        return {
          value: `${original.slice(0, start2)}${LINE_BREAK_COMMAND}${original.slice(end2)}`,
          cursor: start2 + LINE_BREAK_COMMAND.length
        };
      }
      if (MULTILINE_ENV_PATTERN.test(original)) {
        const start2 = Math.max(0, Math.min(selectionStart, original.length));
        const end2 = Math.max(start2, Math.min(selectionEnd, original.length));
        return {
          value: `${original.slice(0, start2)}${LINE_BREAK_COMMAND}${original.slice(end2)}`,
          cursor: start2 + LINE_BREAK_COMMAND.length
        };
      }
      const start = Math.max(0, Math.min(selectionStart, original.length));
      const end = Math.max(start, Math.min(selectionEnd, original.length));
      const before = original.slice(0, start).trim();
      const after = original.slice(end).trim();
      const body = `${before}${LINE_BREAK_COMMAND}${after}`;
      const value = `${ALIGNED_START}
${body}
${ALIGNED_END}`;
      return {
        value,
        cursor: ALIGNED_START.length + 1 + before.length + LINE_BREAK_COMMAND.length
      };
    };
    const insertFormulaLineBreak = async () => {
      displayMode.value = "block";
      if (mode.value === "preview") {
        const current = !isMultilineLatex(latex.value) && mathFieldEl.value ? toLatexString(mathFieldEl.value.value || latex.value) : latex.value;
        const normalized = normalizeFormulaLatex(current);
        const edit2 = createLineBreakEdit(normalized, normalized.length, normalized.length);
        latex.value = edit2.value;
        mode.value = "latex";
        await moveLatexCursor(edit2.cursor);
        recordSnapshot();
        return;
      }
      await focusLatexInput();
      const input = latexInput.value;
      if (!input) {
        const edit2 = createLineBreakEdit(latex.value, latex.value.length, latex.value.length);
        latex.value = edit2.value;
        recordSnapshot();
        return;
      }
      const start = input.selectionStart ?? latex.value.length;
      const end = input.selectionEnd ?? start;
      const edit = createLineBreakEdit(latex.value, start, end);
      latex.value = edit.value;
      await moveLatexCursor(edit.cursor);
      recordSnapshot();
    };
    const handleFormulaKeydown = async (event) => {
      if (event.key !== "Enter")
        return;
      event.preventDefault();
      if (!event.ctrlKey && !event.metaKey)
        return;
      await insertFormulaLineBreak();
    };
    const useTemplate = async (nextLatex, nextTitle) => {
      templateMenuOpen.value = false;
      const shouldReplace = !latex.value.trim();
      if (shouldReplace) {
        title.value = nextTitle;
        latex.value = nextLatex;
        if (mode.value === "preview" && mathFieldEl.value) {
          mathFieldEl.value.value = nextLatex;
        }
        recordSnapshot();
        return;
      }
      title.value = "";
      await insertLatex(nextLatex);
    };
    const openMatrixPanel = (event) => {
      const target = event == null ? void 0 : event.currentTarget;
      if (target) {
        const rect = target.getBoundingClientRect();
        const width = 320;
        const left = Math.min(Math.max(rect.left - width / 2 + rect.width / 2, 12), window.innerWidth - width - 12);
        const top = Math.max(82, rect.top - 448);
        matrixPopoverStyle.value = {
          left: `${left}px`,
          top: `${top}px`
        };
      } else {
        matrixPopoverStyle.value = {
          left: "50%",
          top: "calc(100% - 620px)",
          transform: "translateX(-50%)"
        };
      }
      matrixPanelVisible.value = true;
    };
    const handleSymbol = (symbol2, event) => {
      if (symbol2.matrixCustomizable || symbol2.command === "ACTION_OPEN_MATRIX_PANEL") {
        matrixType.value = symbol2.matrixType || "none";
        openMatrixPanel(event);
        return;
      }
      insertLatex(symbol2.command);
    };
    const setMatrixSize = (rows, cols) => {
      matrixRows.value = rows;
      matrixCols.value = cols;
    };
    const normalizeMatrixSize = () => {
      matrixRows.value = Math.min(6, Math.max(1, Number(matrixRows.value) || 1));
      matrixCols.value = Math.min(6, Math.max(1, Number(matrixCols.value) || 1));
    };
    const insertMatrix = async () => {
      normalizeMatrixSize();
      const rows = [];
      for (let row = 0; row < matrixRows.value; row += 1) {
        const cols = [];
        for (let col = 0; col < matrixCols.value; col += 1) {
          cols.push("\\placeholder{}");
        }
        rows.push(cols.join("&"));
      }
      const body = rows.join("\\\\");
      const type = matrixType.value;
      const command = type === "bracket" || type === "bracket-identity" ? `\\begin{bmatrix}${body}\\end{bmatrix}` : type === "paren" || type === "paren-identity" ? `\\begin{pmatrix}${body}\\end{pmatrix}` : type === "vmatrix" ? `\\begin{vmatrix}${body}\\end{vmatrix}` : type === "curly" ? `\\begin{Bmatrix}${body}\\end{Bmatrix}` : `\\begin{matrix}${body}\\end{matrix}`;
      matrixPanelVisible.value = false;
      await insertLatex(command);
    };
    const handleCancel = () => {
      emit("update:visible", false);
      emit("cancel");
    };
    const handleOverlayClick = () => {
      if (props.closeOnClickOverlay) {
        handleCancel();
      }
    };
    const confirm = () => {
      if (mode.value === "preview" && mathFieldEl.value) {
        latex.value = toLatexString(mathFieldEl.value.value || latex.value);
      }
      const value = normalizeFormulaLatex(latex.value);
      if (!value && !props.allowEmpty)
        return;
      const result = {
        _key: currentKey.value,
        latex: value,
        displayMode: displayMode.value,
        subject: subject.value,
        title: title.value,
        source: title.value ? "template" : currentSource.value || "manual",
        styles: currentStyles.value || {}
      };
      emit("update:visible", false);
      if (typeof props.modelValue === "string") {
        emit("update:modelValue", value);
      } else {
        emit("update:modelValue", result);
      }
      emit("update:latex", value);
      emit("confirm", result);
      emit("save", result);
    };
    const syncFromProps = async () => {
      const next = resolveInputAttrs();
      latex.value = next.latex;
      displayMode.value = next.displayMode;
      subject.value = next.subject;
      title.value = next.title;
      currentKey.value = next._key;
      currentSource.value = next.source;
      currentStyles.value = next.styles;
      snapshots.value = [latex.value];
      snapshotIndex.value = 0;
      await renderPreview();
      if (mode.value === "preview") {
        await prepareMathField();
      }
      await focusActiveEditor();
    };
    onMounted(async () => {
      document.addEventListener("click", closeFloatingMenus);
      document.addEventListener("keydown", handleGlobalKeyDown);
      document.addEventListener("keyup", handleGlobalKeyUp);
      if (props.visible) {
        await renderPreview();
        if (mode.value === "preview") {
          await prepareMathField();
        }
        await focusActiveEditor();
      }
    });
    onBeforeUnmount(() => {
      document.removeEventListener("click", closeFloatingMenus);
      document.removeEventListener("keydown", handleGlobalKeyDown);
      document.removeEventListener("keyup", handleGlobalKeyUp);
      stopLatexResize();
    });
    watch([latex, displayMode], async () => {
      await renderPreview();
      if (mode.value === "preview") {
        await prepareMathField();
      }
    }, { flush: "post" });
    watch(mode, async (nextMode) => {
      if (nextMode === "preview") {
        await prepareMathField();
        return;
      }
      await renderPreview();
    }, { flush: "post" });
    watch(subject, () => {
      var _a2;
      if (!activeSubjectSymbolTabs.value.some((tab) => tab.id === symbolTab.value)) {
        symbolTab.value = ((_a2 = activeSubjectSymbolTabs.value[0]) == null ? void 0 : _a2.id) || "common";
      }
    });
    watch(
      () => props.visible,
      async (isVisible) => {
        if (isVisible) {
          await syncFromProps();
        } else {
          closeFloatingMenus();
          stopLatexResize();
        }
      }
    );
    watch(
      () => [props.modelValue, props.initialValue, props.latex],
      async () => {
        if (!props.visible)
          return;
        const next = resolveInputAttrs();
        if (next.latex !== latex.value) {
          latex.value = next.latex;
          snapshots.value = [latex.value];
          snapshotIndex.value = 0;
          await renderPreview();
          if (mode.value === "preview") {
            await prepareMathField();
          }
        }
      }
    );
    return (_ctx, _cache) => {
      return openBlock(), createBlock(Teleport, {
        to: __props.teleportTo || "body",
        disabled: !__props.teleportTo
      }, [
        __props.visible ? (openBlock(), createElementBlock("div", {
          key: 0,
          class: "WXE-latex-dialog-overlay",
          onMousedown: withModifiers(handleOverlayClick, ["self"])
        }, [
          createElementVNode("div", _hoisted_1$a, [
            createElementVNode("header", _hoisted_2$9, [
              createElementVNode("div", _hoisted_3$8, [
                _cache[19] || (_cache[19] = createElementVNode("div", { class: "brand-mark" }, "Σ", -1)),
                createElementVNode("div", null, [
                  createElementVNode("div", _hoisted_4$4, toDisplayString(__props.dialogTitle), 1),
                  createElementVNode("div", _hoisted_5$3, toDisplayString(__props.dialogSubtitle), 1)
                ])
              ]),
              createElementVNode("div", { class: "header-actions" }, [
                createElementVNode("button", {
                  type: "button",
                  class: "ghost-btn",
                  onClick: handleCancel
                }, "取消"),
                createElementVNode("button", {
                  type: "button",
                  class: "primary-btn",
                  onClick: confirm
                }, "确定")
              ])
            ]),
            createElementVNode("main", _hoisted_6$3, [
              createElementVNode("section", {
                class: normalizeClass(["editor-panel", { "symbols-collapsed": !symbolPanelVisible.value }])
              }, [
                createElementVNode("div", _hoisted_7$3, [
                  _cache[23] || (_cache[23] = createElementVNode("div", { class: "editor-toolbar-title" }, "插入", -1)),
                  createElementVNode("div", {
                    class: "template-menu-anchor",
                    onClick: _cache[1] || (_cache[1] = withModifiers(() => {
                    }, ["stop"]))
                  }, [
                    createElementVNode("button", {
                      type: "button",
                      class: normalizeClass(["template-trigger", { active: templateMenuOpen.value }]),
                      onClick: toggleTemplateMenu
                    }, " 模板 ", 2),
                    templateMenuOpen.value ? (openBlock(), createElementBlock("div", _hoisted_8$2, [
                      createElementVNode("div", _hoisted_9$2, [
                        _cache[20] || (_cache[20] = createElementVNode("span", null, "⌕", -1)),
                        withDirectives(createElementVNode("input", {
                          "onUpdate:modelValue": _cache[0] || (_cache[0] = ($event) => keyword.value = $event),
                          type: "text",
                          placeholder: "搜索模板"
                        }, null, 512), [
                          [
                            vModelText,
                            keyword.value,
                            void 0,
                            { trim: true }
                          ]
                        ])
                      ]),
                      createElementVNode("div", _hoisted_10$2, [
                        (openBlock(true), createElementBlock(Fragment$1, null, renderList(unref(subjects), (item) => {
                          return openBlock(), createElementBlock("button", {
                            key: item.id,
                            type: "button",
                            class: normalizeClass({ active: subject.value === item.id }),
                            onClick: ($event) => setSubject(item.id)
                          }, toDisplayString(item.label), 11, _hoisted_11$2);
                        }), 128))
                      ]),
                      subject.value === "math" ? (openBlock(), createElementBlock("div", _hoisted_12$2, [
                        (openBlock(true), createElementBlock(Fragment$1, null, renderList(unref(levels), (item) => {
                          return openBlock(), createElementBlock("button", {
                            key: item.id,
                            type: "button",
                            class: normalizeClass({ active: level.value === item.id }),
                            onClick: ($event) => level.value = item.id
                          }, toDisplayString(item.label), 11, _hoisted_13$2);
                        }), 128))
                      ])) : createCommentVNode("", true),
                      createElementVNode("div", _hoisted_14$2, [
                        (openBlock(true), createElementBlock(Fragment$1, null, renderList(filteredGroups.value, (group) => {
                          return openBlock(), createElementBlock("section", {
                            key: group.id,
                            class: "template-group"
                          }, [
                            (openBlock(true), createElementBlock(Fragment$1, null, renderList(group.items, (item) => {
                              return openBlock(), createElementBlock("article", {
                                key: `${group.id}-${item.name}`,
                                class: "template-item"
                              }, [
                                createElementVNode("div", _hoisted_15$2, [
                                  createElementVNode("span", _hoisted_16$2, toDisplayString(item.name), 1)
                                ]),
                                createElementVNode("button", {
                                  type: "button",
                                  class: "template-card",
                                  onClick: ($event) => useTemplate(item.latex, item.name)
                                }, [
                                  createElementVNode("span", {
                                    class: "template-formula",
                                    innerHTML: renderTemplateLatex(item.latex)
                                  }, null, 8, _hoisted_18$2)
                                ], 8, _hoisted_17$2)
                              ]);
                            }), 128))
                          ]);
                        }), 128)),
                        !filteredGroups.value.length ? (openBlock(), createElementBlock("div", _hoisted_19$2, "暂无匹配公式")) : createCommentVNode("", true)
                      ])
                    ])) : createCommentVNode("", true)
                  ]),
                  createElementVNode("div", _hoisted_20$2, [
                    createElementVNode("button", {
                      type: "button",
                      class: "icon-tool",
                      title: "撤销",
                      onClick: historyBack
                    }, "↶"),
                    createElementVNode("button", {
                      type: "button",
                      class: "icon-tool",
                      title: "重做",
                      onClick: historyForward
                    }, "↷"),
                    _cache[21] || (_cache[21] = createElementVNode("span", { class: "tool-divider" }, null, -1)),
                    createElementVNode("button", {
                      type: "button",
                      class: "formula-tool",
                      title: "分式",
                      onClick: _cache[2] || (_cache[2] = ($event) => insertLatex("\\frac{\\placeholder{}}{\\placeholder{}}"))
                    }, "a/b"),
                    createElementVNode("button", {
                      type: "button",
                      class: "formula-tool",
                      title: "根号",
                      onClick: _cache[3] || (_cache[3] = ($event) => insertLatex("\\sqrt{\\placeholder{}}"))
                    }, "√"),
                    createElementVNode("button", {
                      type: "button",
                      class: "formula-tool",
                      title: "上标",
                      onClick: _cache[4] || (_cache[4] = ($event) => insertLatex("^{\\placeholder{}}"))
                    }, "x²"),
                    createElementVNode("button", {
                      type: "button",
                      class: "formula-tool",
                      title: "下标",
                      onClick: _cache[5] || (_cache[5] = ($event) => insertLatex("_{\\placeholder{}}"))
                    }, "xₙ"),
                    createElementVNode("button", {
                      type: "button",
                      class: "formula-tool",
                      title: "求和",
                      onClick: _cache[6] || (_cache[6] = ($event) => insertLatex("\\sum_{\\placeholder{}}^{\\placeholder{}}"))
                    }, "Σ"),
                    createElementVNode("button", {
                      type: "button",
                      class: "formula-tool",
                      title: "换行",
                      onClick: insertFormulaLineBreak
                    }, "换行"),
                    createElementVNode("button", {
                      type: "button",
                      class: "formula-tool",
                      title: "矩阵",
                      onClick: _cache[7] || (_cache[7] = ($event) => insertPresetMatrix(2, 2))
                    }, "矩阵"),
                    _cache[22] || (_cache[22] = createElementVNode("span", { class: "tool-divider" }, null, -1)),
                    createElementVNode("button", {
                      type: "button",
                      class: normalizeClass(["formula-tool", { active: keyboardVisible.value }]),
                      title: "键盘",
                      onClick: toggleKeyboard
                    }, " 键盘 ", 2)
                  ])
                ]),
                createElementVNode("div", _hoisted_21$2, [
                  _cache[24] || (_cache[24] = createElementVNode("div", { class: "editor-title" }, "公式编辑", -1)),
                  createElementVNode("div", _hoisted_22$1, [
                    createElementVNode("div", _hoisted_23$1, [
                      createElementVNode("button", {
                        type: "button",
                        class: normalizeClass({ active: displayMode.value === "inline" }),
                        onClick: _cache[8] || (_cache[8] = ($event) => displayMode.value = "inline")
                      }, "行内", 2),
                      createElementVNode("button", {
                        type: "button",
                        class: normalizeClass({ active: displayMode.value === "block" }),
                        onClick: _cache[9] || (_cache[9] = ($event) => displayMode.value = "block")
                      }, "独立", 2)
                    ]),
                    createElementVNode("div", _hoisted_24$1, [
                      createElementVNode("button", {
                        type: "button",
                        class: normalizeClass({ active: mode.value === "latex" }),
                        onClick: _cache[10] || (_cache[10] = ($event) => mode.value = "latex")
                      }, "LaTeX", 2),
                      createElementVNode("button", {
                        type: "button",
                        class: normalizeClass({ active: mode.value === "preview" }),
                        onClick: _cache[11] || (_cache[11] = ($event) => mode.value = "preview")
                      }, "预览模式", 2)
                    ])
                  ])
                ]),
                createElementVNode("div", {
                  class: normalizeClass(["formula-workspace", { "is-code": mode.value === "latex" }]),
                  onPointerdown: handleWorkspacePointerDown
                }, [
                  withDirectives(createElementVNode("div", {
                    ref_key: "latexCodePane",
                    ref: latexCodePane,
                    class: "latex-code-pane",
                    style: normalizeStyle(latexCodePaneStyle.value)
                  }, [
                    withDirectives(createElementVNode("textarea", {
                      ref_key: "latexInput",
                      ref: latexInput,
                      "onUpdate:modelValue": _cache[12] || (_cache[12] = ($event) => latex.value = $event),
                      class: "latex-code-input",
                      spellcheck: "false",
                      placeholder: "输入 LaTeX，例如：\\\\frac{a}{b} 或 \\\\ce{H2O}",
                      onInput: recordSnapshot,
                      onKeydown: handleFormulaKeydown
                    }, null, 544), [
                      [vModelText, latex.value]
                    ]),
                    createElementVNode("div", {
                      class: "latex-split-resizer",
                      onPointerdown: startLatexResize
                    }, null, 32),
                    createElementVNode("div", _hoisted_25$1, [
                      _cache[25] || (_cache[25] = createElementVNode("div", { class: "render-caption" }, "实时预览", -1)),
                      createElementVNode("div", {
                        ref_key: "previewEl",
                        ref: previewEl,
                        class: "latex-preview"
                      }, null, 512)
                    ])
                  ], 4), [
                    [vShow, mode.value === "latex"]
                  ]),
                  withDirectives((openBlock(), createBlock(resolveDynamicComponent("math-field"), {
                    ref_key: "mathFieldEl",
                    ref: mathFieldEl,
                    class: "mathlive-field",
                    "virtual-keyboard-mode": "manual",
                    "smart-mode": "",
                    onInput: handleMathFieldInput,
                    onKeydown: handleFormulaKeydown
                  }, null, 544)), [
                    [vShow, mode.value === "preview"]
                  ])
                ], 34),
                symbolPanelVisible.value ? (openBlock(), createElementBlock("div", _hoisted_26$1, [
                  createElementVNode("div", _hoisted_27$1, [
                    (openBlock(true), createElementBlock(Fragment$1, null, renderList(activeSubjectSymbolTabs.value, (tab) => {
                      return openBlock(), createElementBlock("button", {
                        key: tab.id,
                        type: "button",
                        class: normalizeClass(["symbol-tab-btn", { active: symbolTab.value === tab.id }]),
                        onClick: ($event) => symbolTab.value = tab.id
                      }, [
                        createElementVNode("span", {
                          class: normalizeClass(["tab-icon", symbolTabIconClass(tab.id)]),
                          "aria-hidden": "true"
                        }, null, 2),
                        createTextVNode(" " + toDisplayString(tab.label), 1)
                      ], 10, _hoisted_28$1);
                    }), 128))
                  ]),
                  createElementVNode("div", {
                    class: "subject-mode-select",
                    onClick: _cache[14] || (_cache[14] = withModifiers(() => {
                    }, ["stop"]))
                  }, [
                    createElementVNode("button", {
                      type: "button",
                      class: "subject-mode-trigger",
                      onClick: _cache[13] || (_cache[13] = ($event) => subjectMenuOpen.value = !subjectMenuOpen.value)
                    }, [
                      createElementVNode("span", {
                        class: normalizeClass(["subject-mode-icon", `mode-${activeSubjectMode.value.icon}`]),
                        "aria-hidden": "true"
                      }, null, 2),
                      createElementVNode("span", null, toDisplayString(activeSubjectMode.value.label), 1),
                      createElementVNode("span", {
                        class: normalizeClass(["mode-caret", { open: subjectMenuOpen.value }]),
                        "aria-hidden": "true"
                      }, null, 2)
                    ]),
                    subjectMenuOpen.value ? (openBlock(), createElementBlock("div", _hoisted_29$1, [
                      (openBlock(), createElementBlock(Fragment$1, null, renderList(subjectModeOptions, (item) => {
                        return createElementVNode("button", {
                          key: item.id,
                          type: "button",
                          class: normalizeClass(["subject-mode-option", { active: subject.value === item.id }]),
                          onClick: ($event) => setSubjectMode(item.id)
                        }, [
                          createElementVNode("span", {
                            class: normalizeClass(["subject-mode-icon", `mode-${item.icon}`]),
                            "aria-hidden": "true"
                          }, null, 2),
                          createElementVNode("span", null, toDisplayString(item.label), 1),
                          subject.value === item.id ? (openBlock(), createElementBlock("span", _hoisted_31$1, "✓")) : createCommentVNode("", true)
                        ], 10, _hoisted_30$1);
                      }), 64))
                    ])) : createCommentVNode("", true)
                  ])
                ])) : createCommentVNode("", true),
                symbolPanelVisible.value ? (openBlock(), createElementBlock("div", _hoisted_32, [
                  (openBlock(true), createElementBlock(Fragment$1, null, renderList(activeSymbolGroups.value, (group, groupIndex) => {
                    return openBlock(), createElementBlock("div", {
                      key: groupIndex,
                      class: "symbol-group"
                    }, [
                      (openBlock(true), createElementBlock(Fragment$1, null, renderList(group, (symbol2, symbolIndex) => {
                        return openBlock(), createElementBlock("button", {
                          key: `${groupIndex}-${symbolIndex}-${symbol2.command}-${symbol2.display}`,
                          type: "button",
                          class: normalizeClass(["symbol-btn", [symbolButtonClass(symbol2, groupIndex), { matrix: symbol2.matrixCustomizable }]]),
                          onClick: ($event) => handleSymbol(symbol2, $event)
                        }, [
                          createElementVNode("span", {
                            innerHTML: renderSymbolDisplay(symbol2)
                          }, null, 8, _hoisted_34)
                        ], 10, _hoisted_33);
                      }), 128))
                    ]);
                  }), 128))
                ])) : createCommentVNode("", true),
                keyboardVisible.value ? (openBlock(), createElementBlock("div", _hoisted_35, [
                  createElementVNode("div", _hoisted_36, [
                    createElementVNode("div", _hoisted_37, [
                      createElementVNode("div", _hoisted_38, [
                        (openBlock(), createElementBlock(Fragment$1, null, renderList(keyboardTabs, (tab) => {
                          return createElementVNode("button", {
                            key: tab.id,
                            type: "button",
                            class: normalizeClass({ active: keyboardTab.value === tab.id }),
                            onClick: ($event) => keyboardTab.value = tab.id
                          }, toDisplayString(tab.label), 11, _hoisted_39);
                        }), 64))
                      ]),
                      createElementVNode("div", { class: "keyboard-actions" }, [
                        createElementVNode("button", {
                          type: "button",
                          title: "剪切",
                          onClick: cutFormula
                        }, "✂"),
                        createElementVNode("button", {
                          type: "button",
                          title: "复制",
                          onClick: copyFormula
                        }, "⧉"),
                        createElementVNode("button", {
                          type: "button",
                          title: "粘贴",
                          onClick: pasteFormula
                        }, "▣")
                      ])
                    ]),
                    createElementVNode("div", {
                      class: normalizeClass(["keyboard-grid", `keyboard-grid-${keyboardTab.value}`])
                    }, [
                      (openBlock(true), createElementBlock(Fragment$1, null, renderList(activeKeyboardKeys.value, (key, index) => {
                        return openBlock(), createElementBlock("button", {
                          key: `${keyboardTab.value}-${index}-${key.label}`,
                          type: "button",
                          class: normalizeClass(["keyboard-key", [
                            key.kind ? `key-${key.kind}` : "",
                            key.tone ? `key-tone-${key.tone}` : "",
                            {
                              wide: key.wide,
                              spacer: key.kind === "spacer",
                              active: key.kind === "shift" && keyboardShift.value,
                              shifted: keyboardShift.value && Boolean(key.shiftedCommand)
                            }
                          ]]),
                          disabled: key.kind === "spacer",
                          onPointerdown: ($event) => handleKeyboardPointerDown(key, $event),
                          onPointerup: ($event) => handleKeyboardPointerUp(key, $event),
                          onPointerleave: ($event) => handleKeyboardPointerUp(key, $event),
                          onClick: ($event) => handleKeyboardKey(key)
                        }, [
                          createElementVNode("span", {
                            class: "key-label",
                            innerHTML: key.label
                          }, null, 8, _hoisted_41),
                          key.hint ? (openBlock(), createElementBlock("span", _hoisted_42, toDisplayString(key.hint), 1)) : createCommentVNode("", true),
                          key.caption ? (openBlock(), createElementBlock("span", _hoisted_43, toDisplayString(key.caption), 1)) : createCommentVNode("", true)
                        ], 42, _hoisted_40);
                      }), 128))
                    ], 2)
                  ])
                ])) : createCommentVNode("", true)
              ], 2)
            ]),
            matrixPanelVisible.value ? (openBlock(), createElementBlock("div", {
              key: 0,
              class: "matrix-popover",
              style: normalizeStyle(matrixPopoverStyle.value),
              onClick: _cache[18] || (_cache[18] = withModifiers(() => {
              }, ["stop"]))
            }, [
              _cache[28] || (_cache[28] = createElementVNode("div", { class: "matrix-title" }, "矩阵", -1)),
              createElementVNode("div", _hoisted_44, [
                (openBlock(true), createElementBlock(Fragment$1, null, renderList(matrixCells.value, (cell) => {
                  return openBlock(), createElementBlock("button", {
                    key: cell.key,
                    type: "button",
                    class: normalizeClass({ active: cell.row <= matrixRows.value && cell.col <= matrixCols.value }),
                    onMouseenter: ($event) => setMatrixSize(cell.row, cell.col),
                    onClick: ($event) => setMatrixSize(cell.row, cell.col)
                  }, null, 42, _hoisted_45);
                }), 128))
              ]),
              createElementVNode("div", _hoisted_46, [
                createElementVNode("label", null, [
                  _cache[26] || (_cache[26] = createElementVNode("span", null, "行数:", -1)),
                  withDirectives(createElementVNode("input", {
                    "onUpdate:modelValue": _cache[15] || (_cache[15] = ($event) => matrixRows.value = $event),
                    type: "number",
                    min: "1",
                    max: "6",
                    onChange: normalizeMatrixSize
                  }, null, 544), [
                    [
                      vModelText,
                      matrixRows.value,
                      void 0,
                      { number: true }
                    ]
                  ])
                ]),
                createElementVNode("label", null, [
                  _cache[27] || (_cache[27] = createElementVNode("span", null, "列数:", -1)),
                  withDirectives(createElementVNode("input", {
                    "onUpdate:modelValue": _cache[16] || (_cache[16] = ($event) => matrixCols.value = $event),
                    type: "number",
                    min: "1",
                    max: "6",
                    onChange: normalizeMatrixSize
                  }, null, 544), [
                    [
                      vModelText,
                      matrixCols.value,
                      void 0,
                      { number: true }
                    ]
                  ])
                ])
              ]),
              createElementVNode("div", _hoisted_47, [
                createElementVNode("button", {
                  type: "button",
                  class: "matrix-confirm",
                  onClick: insertMatrix
                }, "确定"),
                createElementVNode("button", {
                  type: "button",
                  class: "matrix-cancel",
                  onClick: _cache[17] || (_cache[17] = ($event) => matrixPanelVisible.value = false)
                }, "取消")
              ])
            ], 4)) : createCommentVNode("", true)
          ])
        ], 32)) : createCommentVNode("", true)
      ], 8, ["to", "disabled"]);
    };
  }
});
const LatexFormulaDialog_vue_vue_type_style_index_0_scoped_ab414bab_lang = "";
const LatexFormulaDialog = /* @__PURE__ */ _export_sfc(_sfc_main$d, [["__scopeId", "data-v-ab414bab"]]);
const _sfc_main$c = /* @__PURE__ */ defineComponent({
  __name: "LatexFormulaNode",
  props: {
    node: {},
    updateAttributes: { type: Function }
  },
  setup(__props) {
    const props = __props;
    const formulaEl = ref(null);
    const dialogVisible = ref(false);
    const attrs = computed(() => {
      var _a, _b, _c, _d, _e, _f, _g;
      return {
        _key: (_a = props.node.attrs) == null ? void 0 : _a._key,
        latex: ((_b = props.node.attrs) == null ? void 0 : _b.latex) || "",
        displayMode: ((_c = props.node.attrs) == null ? void 0 : _c.displayMode) || "inline",
        subject: ((_d = props.node.attrs) == null ? void 0 : _d.subject) || "math",
        title: ((_e = props.node.attrs) == null ? void 0 : _e.title) || "",
        source: ((_f = props.node.attrs) == null ? void 0 : _f.source) || "manual",
        styles: ((_g = props.node.attrs) == null ? void 0 : _g.styles) || {}
      };
    });
    const contentOptionGroups = computed(() => {
      const map = /* @__PURE__ */ new Map();
      (props.node.marks || []).forEach((mark) => {
        var _a;
        if (((_a = mark.type) == null ? void 0 : _a.name) !== "contentOptionBlock")
          return;
        getContentOptionGroups$1(mark.attrs).forEach((group) => map.set(group._key, group));
      });
      return Array.from(map.values());
    });
    const contentOptionLines = computed(() => {
      const sourceText = attrs.value.latex || attrs.value.title || "";
      return contentOptionGroups.value.map((group, index) => {
        const rightRanges = findContentOptionRightRanges(group, sourceText);
        return {
          group,
          lane: index,
          isRight: isContentOptionRightRange(rightRanges, 0, sourceText.length)
        };
      });
    });
    const contentOptionPrimary = computed(() => contentOptionGroups.value[0] || null);
    const contentOptionHasRight = computed(() => contentOptionLines.value.some((line) => line.isRight));
    const contentOptionKeys = computed(() => {
      return contentOptionGroups.value.length ? contentOptionGroups.value.map((group) => group._key).join(" ") : void 0;
    });
    const contentOptionLinesMeta = computed(() => {
      return contentOptionLines.value.length ? JSON.stringify(
        contentOptionLines.value.map((line) => ({
          key: line.group._key,
          lane: line.lane,
          isRight: Boolean(line.isRight),
          lineSize: line.isRight ? 4 : 2
        }))
      ) : void 0;
    });
    const contentOptionPrimaryPayload = computed(() => {
      return contentOptionPrimary.value ? JSON.stringify(contentOptionPrimary.value) : void 0;
    });
    const contentOptionGroupsPayload = computed(() => {
      return contentOptionGroups.value.length ? JSON.stringify(contentOptionGroups.value) : void 0;
    });
    const contentOptionStyle = computed(() => {
      return contentOptionLines.value.length ? contentOptionLinesStyle(contentOptionLines.value) : void 0;
    });
    const render3 = async () => {
      await nextTick();
      renderLatexElement(formulaEl.value, attrs.value.latex, attrs.value.displayMode);
    };
    const openDialog = () => {
      dialogVisible.value = true;
    };
    const confirmEdit = (nextAttrs) => {
      props.updateAttributes(nextAttrs);
      dialogVisible.value = false;
    };
    onMounted(render3);
    watch(() => [attrs.value.latex, attrs.value.displayMode], render3);
    return (_ctx, _cache) => {
      var _a, _b, _c;
      return openBlock(), createBlock(unref(NodeViewWrapper), {
        as: "span",
        class: normalizeClass(["WXE-latex-node", [
          `WXE-latex-node-${attrs.value.displayMode || "inline"}`,
          {
            "WXE-content-option-line": Boolean(contentOptionPrimary.value),
            "is-right": contentOptionHasRight.value
          }
        ]]),
        "data-latex": attrs.value.latex,
        "data-type": contentOptionPrimary.value ? "content-option-block" : void 0,
        "data-content-option-key": (_a = contentOptionPrimary.value) == null ? void 0 : _a._key,
        "data-content-option-keys": contentOptionKeys.value,
        "data-content-option-lines": contentOptionLinesMeta.value,
        "data-content-option-name": (_b = contentOptionPrimary.value) == null ? void 0 : _b.name,
        "data-content-option": contentOptionPrimaryPayload.value,
        "data-content-options": contentOptionGroupsPayload.value,
        "data-content-option-lane": contentOptionPrimary.value ? "0" : void 0,
        "data-content-option-count": contentOptionGroups.value.length || void 0,
        "data-mode": (_c = contentOptionPrimary.value) == null ? void 0 : _c.mode,
        style: normalizeStyle(contentOptionStyle.value),
        title: "双击编辑公式",
        onDblclick: withModifiers(openDialog, ["stop"])
      }, {
        default: withCtx(() => [
          createElementVNode("span", {
            ref_key: "formulaEl",
            ref: formulaEl,
            class: "WXE-latex-node-render"
          }, null, 512),
          dialogVisible.value ? (openBlock(), createBlock(LatexFormulaDialog, {
            key: 0,
            visible: dialogVisible.value,
            "initial-value": attrs.value,
            onConfirm: confirmEdit,
            onCancel: _cache[0] || (_cache[0] = ($event) => dialogVisible.value = false)
          }, null, 8, ["visible", "initial-value"])) : createCommentVNode("", true)
        ]),
        _: 1
      }, 8, ["class", "data-latex", "data-type", "data-content-option-key", "data-content-option-keys", "data-content-option-lines", "data-content-option-name", "data-content-option", "data-content-options", "data-content-option-lane", "data-content-option-count", "data-mode", "style"]);
    };
  }
});
const LatexFormulaNode_vue_vue_type_style_index_0_scoped_464ad229_lang = "";
const LatexFormulaNode = /* @__PURE__ */ _export_sfc(_sfc_main$c, [["__scopeId", "data-v-464ad229"]]);
const LatexFormula = Node.create({
  name: "latexFormula",
  inline: true,
  group: "inline",
  atom: true,
  selectable: true,
  draggable: true,
  addAttributes() {
    return {
      _key: { default: null },
      latex: { default: "" },
      displayMode: { default: "inline" },
      subject: { default: "math" },
      title: { default: "" },
      source: { default: "manual" },
      styles: { default: {} }
    };
  },
  parseHTML() {
    return [
      {
        tag: 'span[data-type="latexFormula"]',
        getAttrs: (node) => {
          const el = node;
          const stylesAttr = el.getAttribute("data-styles");
          let styles = {};
          if (stylesAttr) {
            try {
              styles = JSON.parse(stylesAttr);
            } catch (error) {
              styles = {};
            }
          }
          return {
            _key: el.getAttribute("data-key"),
            latex: el.getAttribute("data-latex") || "",
            displayMode: el.getAttribute("data-display-mode") || "inline",
            subject: el.getAttribute("data-subject") || "math",
            title: el.getAttribute("data-title") || "",
            source: el.getAttribute("data-source") || "manual",
            styles
          };
        }
      }
    ];
  },
  renderHTML({ HTMLAttributes }) {
    const { _key, latex, displayMode, subject, title, source, styles, ...restAttrs } = HTMLAttributes;
    return [
      "span",
      mergeAttributes(restAttrs, {
        "data-type": "latexFormula",
        "data-key": _key || "",
        "data-latex": latex || "",
        "data-display-mode": displayMode || "inline",
        "data-subject": subject || "math",
        "data-title": title || "",
        "data-source": source || "manual",
        "data-styles": JSON.stringify(styles || {})
      })
    ];
  },
  addNodeView() {
    return VueNodeViewRenderer(LatexFormulaNode);
  },
  addCommands() {
    return {
      insertLatexFormula: (attrs) => ({ chain }) => {
        return chain().insertContent({ type: this.name, attrs }).run();
      }
    };
  }
});
registerTransformer("latexFormula", {
  toTiptap: (child) => ({
    type: "latexFormula",
    attrs: {
      _key: child._key,
      latex: child.latex || "",
      displayMode: child.displayMode || "inline",
      subject: child.subject || "math",
      title: child.title || "",
      source: child.source || "manual",
      styles: child.styles || {}
    }
  }),
  toPortableText: (node) => {
    var _a, _b, _c, _d, _e, _f;
    return {
      _type: "latexFormula",
      latex: ((_a = node.attrs) == null ? void 0 : _a.latex) || "",
      displayMode: ((_b = node.attrs) == null ? void 0 : _b.displayMode) || "inline",
      subject: ((_c = node.attrs) == null ? void 0 : _c.subject) || "math",
      title: ((_d = node.attrs) == null ? void 0 : _d.title) || "",
      source: ((_e = node.attrs) == null ? void 0 : _e.source) || "manual",
      styles: ((_f = node.attrs) == null ? void 0 : _f.styles) || {}
    };
  }
});
const _hoisted_1$9 = {
  class: "WXE-flow-chart-node-toolbar",
  contenteditable: "false"
};
const _sfc_main$b = /* @__PURE__ */ defineComponent({
  __name: "FlowChartNode",
  props: nodeViewProps,
  setup(__props) {
    const props = __props;
    const flowChartDialogOpener = inject("flowChartDialogOpener", null);
    const chart = computed(() => {
      var _a;
      return normalizeFlowChart({
        ...props.node.attrs.chart || {},
        _key: props.node.attrs._key || ((_a = props.node.attrs.chart) == null ? void 0 : _a._key)
      });
    });
    const normalBlankStartIndex = computed(() => {
      var _a, _b, _c, _d, _e;
      (_b = (_a = props.extension.options).getNormalBlankSequenceRevision) == null ? void 0 : _b.call(_a);
      const baseIndex = normalizeNormalBlankStartIndex(
        (_d = (_c = props.extension.options).getNormalBlankStartIndex) == null ? void 0 : _d.call(_c)
      );
      const position = (_e = props.getPos) == null ? void 0 : _e.call(props);
      if (typeof position !== "number")
        return baseIndex;
      return baseIndex + countNumberedNormalBlanksBeforePosition(props.editor.state.doc, position);
    });
    const openEditor = () => {
      var _a, _b;
      const position = (_a = props.getPos) == null ? void 0 : _a.call(props);
      if (typeof position !== "number")
        return;
      (_b = flowChartDialogOpener == null ? void 0 : flowChartDialogOpener.value) == null ? void 0 : _b.call(flowChartDialogOpener, {
        position,
        chart: chart.value
      });
    };
    return (_ctx, _cache) => {
      return openBlock(), createBlock(unref(NodeViewWrapper), {
        as: "div",
        class: normalizeClass(["WXE-flow-chart-node-view", { "is-selected": _ctx.selected }]),
        "data-type": "flowChart",
        onDblclick: withModifiers(openEditor, ["stop"])
      }, {
        default: withCtx(() => [
          createElementVNode("div", _hoisted_1$9, [
            createElementVNode("span", null, toDisplayString(chart.value.nodes.length) + " 个节点 · " + toDisplayString(chart.value.edges.length) + " 条连线", 1),
            createElementVNode("button", {
              type: "button",
              onMousedown: _cache[0] || (_cache[0] = withModifiers(() => {
              }, ["prevent"])),
              onClick: withModifiers(openEditor, ["stop"])
            }, "编辑流程图", 32)
          ]),
          createVNode(FlowChartCanvas, {
            chart: chart.value,
            mode: "display",
            "normal-blank-start-index": normalBlankStartIndex.value,
            contenteditable: "false"
          }, null, 8, ["chart", "normal-blank-start-index"])
        ]),
        _: 1
      }, 8, ["class"]);
    };
  }
});
const FlowChartNode_vue_vue_type_style_index_0_scoped_becd30d3_lang = "";
const FlowChartNode = /* @__PURE__ */ _export_sfc(_sfc_main$b, [["__scopeId", "data-v-becd30d3"]]);
const _sfc_main$a = /* @__PURE__ */ defineComponent({
  __name: "FlowChartStepNode",
  setup(__props) {
    return (_ctx, _cache) => {
      return openBlock(), createBlock(unref(NodeViewWrapper), {
        as: "div",
        class: "WXE-flow-chart-step"
      }, {
        default: withCtx(() => [
          createVNode(unref(NodeViewContent), {
            as: "div",
            class: "WXE-flow-chart-step-content"
          })
        ]),
        _: 1
      });
    };
  }
});
const FlowChartStepNode_vue_vue_type_style_index_0_lang = "";
function decodeChartAttribute(element) {
  const value = element.getAttribute("data-flow-chart");
  if (!value)
    return null;
  try {
    return normalizeFlowChart(JSON.parse(decodeURIComponent(value)));
  } catch {
    return null;
  }
}
const FlowChartStep = Node.create({
  name: "flowChartStep",
  content: "inline*",
  defining: true,
  addAttributes() {
    return { _key: { default: null } };
  },
  parseHTML() {
    return [{ tag: 'div[data-type="flowChartStep"]' }];
  },
  renderHTML({ HTMLAttributes }) {
    return ["div", mergeAttributes(HTMLAttributes, { "data-type": "flowChartStep" }), 0];
  },
  addNodeView() {
    return VueNodeViewRenderer(_sfc_main$a);
  }
});
const FlowChart = Node.create({
  name: "flowChart",
  group: "block",
  atom: true,
  selectable: true,
  draggable: true,
  isolating: true,
  defining: true,
  addOptions() {
    return {
      getNormalBlankStartIndex: void 0,
      getNormalBlankSequenceRevision: void 0
    };
  },
  addAttributes() {
    return {
      _key: { default: null },
      chart: {
        default: null,
        parseHTML: (element) => decodeChartAttribute(element),
        renderHTML: () => ({})
      }
    };
  },
  parseHTML() {
    return [{ tag: 'div[data-type="flowChart"]' }];
  },
  renderHTML({ node, HTMLAttributes }) {
    var _a;
    const chart = normalizeFlowChart({
      ...node.attrs.chart || {},
      _key: node.attrs._key || ((_a = node.attrs.chart) == null ? void 0 : _a._key)
    });
    const { chart: _chart, ...safeAttributes } = HTMLAttributes;
    return [
      "div",
      mergeAttributes(safeAttributes, {
        "data-type": "flowChart",
        "data-flow-chart": encodeURIComponent(JSON.stringify(chart))
      })
    ];
  },
  addNodeView() {
    return VueNodeViewRenderer(FlowChartNode);
  },
  addCommands() {
    return {
      insertFlowChart: (input) => ({ chain }) => {
        let chart;
        if (Array.isArray(input)) {
          chart = normalizeFlowChart({
            _type: "flowChart",
            _key: generateFlowChartKey("flow-chart"),
            steps: input.map((text) => ({
              _type: "flowChartStep",
              _key: generateFlowChartKey("step"),
              children: text ? [{ _type: "span", _key: generateFlowChartKey("span"), text, marks: [] }] : [],
              markDefs: []
            }))
          });
        } else if (typeof input === "string") {
          chart = createFlowChartTemplate(input);
        } else {
          chart = normalizeFlowChart(input || createFlowChartTemplate("linear"));
        }
        return chain().insertContent({
          type: this.name,
          attrs: { _key: chart._key, chart }
        }).run();
      },
      updateFlowChartAt: (position, input) => ({ state, dispatch }) => {
        const node = state.doc.nodeAt(position);
        if (!node || node.type.name !== this.name)
          return false;
        const chart = normalizeFlowChart({
          ...input,
          _key: node.attrs._key || (input == null ? void 0 : input._key)
        });
        if (dispatch) {
          dispatch(state.tr.setNodeMarkup(position, void 0, {
            ...node.attrs,
            _key: chart._key,
            chart
          }));
        }
        return true;
      }
    };
  }
});
registerTransformer("flowChart", {
  toTiptap: (block) => {
    const chart = normalizeFlowChart(block);
    return {
      type: "flowChart",
      attrs: { _key: chart._key, chart }
    };
  },
  toPortableText: (node, context) => {
    var _a, _b, _c, _d;
    if ((_a = node.attrs) == null ? void 0 : _a.chart) {
      return normalizeFlowChart({
        ...node.attrs.chart,
        _key: ((_b = node.attrs) == null ? void 0 : _b._key) || ((_c = node.attrs.chart) == null ? void 0 : _c._key)
      });
    }
    return normalizeFlowChart({
      _type: "flowChart",
      _key: (_d = node.attrs) == null ? void 0 : _d._key,
      steps: (node.content || []).map((step) => {
        var _a2, _b2;
        const block = context.convert({
          type: "paragraph",
          attrs: { _key: (_a2 = step.attrs) == null ? void 0 : _a2._key },
          content: step.content || []
        }, "block");
        return {
          _type: "flowChartStep",
          _key: ((_b2 = step.attrs) == null ? void 0 : _b2._key) || generateFlowChartKey("step"),
          children: (block == null ? void 0 : block.children) || [],
          markDefs: (block == null ? void 0 : block.markDefs) || []
        };
      })
    });
  }
});
const _hoisted_1$8 = { class: "WXE-question-sequence-box" };
const _hoisted_2$8 = { class: "WXE-question-sequence-box" };
const _hoisted_3$7 = {
  key: 1,
  class: "WXE-question-sequence-box"
};
const _sfc_main$9 = /* @__PURE__ */ defineComponent({
  __name: "QuestionSequenceNode",
  props: nodeViewProps,
  setup(__props) {
    const props = __props;
    const questionSequenceSource = inject("questionSequenceSource", { value: {} });
    const variant = computed(
      () => {
        var _a, _b;
        return normalizeQuestionSequenceVariant((_b = (_a = props.node) == null ? void 0 : _a.attrs) == null ? void 0 : _b.variant);
      }
    );
    const values = computed(
      () => normalizeQuestionSequenceSource(questionSequenceSource == null ? void 0 : questionSequenceSource.value)
    );
    const singleValue = computed(
      () => variant.value === "paragraphSingle" ? values.value.paragraph : values.value.start
    );
    const ariaLabel = computed(
      () => `题序 ${getQuestionSequenceLabel(variant.value, questionSequenceSource == null ? void 0 : questionSequenceSource.value)}`
    );
    return (_ctx, _cache) => {
      return openBlock(), createBlock(unref(NodeViewWrapper), {
        as: "span",
        class: "WXE-question-sequence-wrapper",
        contenteditable: "false",
        "aria-label": ariaLabel.value
      }, {
        default: withCtx(() => [
          createElementVNode("span", {
            class: normalizeClass(["WXE-question-sequence", [
              `is-${variant.value}`,
              { "is-selected": _ctx.selected }
            ]])
          }, [
            variant.value === "range" ? (openBlock(), createElementBlock(Fragment$1, { key: 0 }, [
              createElementVNode("span", _hoisted_1$8, toDisplayString(values.value.start), 1),
              _cache[0] || (_cache[0] = createElementVNode("span", { class: "WXE-question-sequence-separator" }, "-", -1)),
              createElementVNode("span", _hoisted_2$8, toDisplayString(values.value.end), 1)
            ], 64)) : (openBlock(), createElementBlock("span", _hoisted_3$7, toDisplayString(singleValue.value), 1))
          ], 2)
        ]),
        _: 1
      }, 8, ["aria-label"]);
    };
  }
});
const QuestionSequenceNode_vue_vue_type_style_index_0_scoped_b4499f95_lang = "";
const QuestionSequenceNode = /* @__PURE__ */ _export_sfc(_sfc_main$9, [["__scopeId", "data-v-b4499f95"]]);
const QuestionSequence = Node.create({
  name: "questionSequence",
  inline: true,
  group: "inline",
  atom: true,
  selectable: true,
  draggable: false,
  addOptions() {
    return {
      questionSequenceLimit: { ...DEFAULT_QUESTION_SEQUENCE_LIMITS }
    };
  },
  addAttributes() {
    return {
      _key: { default: null },
      variant: {
        default: "single",
        parseHTML: (element) => normalizeQuestionSequenceVariant(element.getAttribute("data-variant")),
        renderHTML: (attributes) => ({
          "data-variant": normalizeQuestionSequenceVariant(attributes.variant)
        })
      }
    };
  },
  parseHTML() {
    return [{ tag: 'span[data-type="questionSequence"]' }];
  },
  renderHTML({ HTMLAttributes }) {
    return [
      "span",
      mergeAttributes(HTMLAttributes, {
        "data-type": "questionSequence"
      })
    ];
  },
  addNodeView() {
    return VueNodeViewRenderer(QuestionSequenceNode);
  },
  addCommands() {
    return {
      insertQuestionSequence: (variant) => ({ chain }) => {
        var _a, _b, _c, _d;
        const normalizedVariant = normalizeQuestionSequenceVariant(variant);
        const counts = ((_b = (_a = this.options).getQuestionSequenceCounts) == null ? void 0 : _b.call(_a)) || createQuestionSequenceCounts();
        if (!this.options.getQuestionSequenceCounts) {
          this.editor.state.doc.descendants((node) => {
            var _a2;
            if (node.type.name !== this.name)
              return;
            counts[normalizeQuestionSequenceVariant((_a2 = node.attrs) == null ? void 0 : _a2.variant)] += 1;
          });
        }
        if (!canInsertQuestionSequenceVariant(
          normalizedVariant,
          this.options.questionSequenceLimit,
          counts,
          (_d = (_c = this.options).getQuestionSequenceCount) == null ? void 0 : _d.call(_c)
        )) {
          return false;
        }
        return chain().insertContent({
          type: this.name,
          attrs: {
            variant: normalizedVariant
          }
        }).run();
      }
    };
  }
});
registerTransformer("questionSequence", {
  toTiptap: (child) => ({
    type: "questionSequence",
    attrs: {
      _key: child._key || null,
      variant: normalizeQuestionSequenceVariant(child.variant)
    }
  }),
  toPortableText: (node) => {
    var _a;
    return {
      _type: "questionSequence",
      variant: normalizeQuestionSequenceVariant((_a = node.attrs) == null ? void 0 : _a.variant)
    };
  }
});
const FREE_LAYOUT_PREVIEW = "free-layout-preview";
const freeLayoutKey = new PluginKey("freeLayout");
function measureTokens(view, node, pos, meter, lines) {
  const tokens = [];
  node.forEach((child, offset) => {
    const from = pos + 1 + offset;
    if (child.isText) {
      const dom = view.domAtPos(from + Math.min(1, child.nodeSize)).node;
      const parent = dom.nodeType === 1 ? dom : dom.parentElement;
      for (const part of segmentTextForLayout(child.text || "")) {
        tokens.push({
          from: from + part.index,
          to: from + part.index + part.segment.length,
          width: meter.width(part.segment, parent),
          metrics: lines.text(parent),
          hardBreak: part.segment === "\n",
          stretchAfter: canStretchAfter(part.segment)
        });
      }
    } else if (child.type.name === "hardBreak") {
      tokens.push({ from, to: from + child.nodeSize, width: 0, hardBreak: true, metrics: lines.base });
    } else {
      const dom = view.nodeDOM(from);
      const style = dom ? getComputedStyle(dom) : null;
      tokens.push({
        from,
        to: from + child.nodeSize,
        metrics: dom ? lines.atom(dom) : lines.base,
        width: ((dom == null ? void 0 : dom.getBoundingClientRect().width) || 0) + (parseFloat((style == null ? void 0 : style.marginLeft) || "") || 0) + (parseFloat((style == null ? void 0 : style.marginRight) || "") || 0)
      });
    }
  });
  return tokens;
}
function measureLayout(view, cache) {
  const started = performance.now();
  const decorations = [];
  const paragraphs = [];
  const images = [];
  const meter = createTextMeter();
  try {
    view.state.doc.descendants((container, containerPos) => {
      if (container.type.name !== "freeLayoutContainer")
        return true;
      const dom = view.nodeDOM(containerPos);
      const width = dom.clientWidth;
      if (!width)
        return false;
      const candidates = [];
      container.forEach((node, offset) => {
        if (node.type.name === "freeLayoutImage")
          candidates.push({ node, pos: containerPos + 1 + offset });
      });
      const anchorCounts = /* @__PURE__ */ new Map();
      container.forEach((node) => {
        if (["paragraph", "heading"].includes(node.type.name))
          anchorCounts.set(node.attrs._key, (anchorCounts.get(node.attrs._key) || 0) + 1);
      });
      if (candidates.some((item) => anchorCounts.get(item.node.attrs.anchorKey) !== 1)) {
        decorations.push(Decoration.node(containerPos, containerPos + container.nodeSize, { "data-layout-error": "图片关联的段落不存在或存在重复身份，请重新关联" }));
        return false;
      }
      const obstacles = [];
      const frames = [];
      let overlap = false;
      let top = 0;
      container.forEach((node, offset) => {
        var _a, _b, _c;
        if (node.type.name === "freeLayoutImage")
          return;
        const pos = containerPos + offset + 1;
        if (!["paragraph", "heading"].includes(node.type.name)) {
          const block = view.nodeDOM(pos);
          const styles = getComputedStyle(block);
          const clearTop = Math.max(top, ...obstacles.map((rect) => rect.bottom));
          const gap = clearTop - top;
          decorations.push(Decoration.node(pos, pos + node.nodeSize, { style: `margin-top:${gap}px;` }));
          top = clearTop + block.getBoundingClientRect().height + (parseFloat(styles.marginBottom) || 0);
          return;
        }
        const paragraph = view.nodeDOM(pos);
        const computed2 = getComputedStyle(paragraph);
        const lineHeight = parseFloat(computed2.lineHeight) || 30;
        let anchoredImageBottom;
        for (const candidate of candidates.filter((item) => {
          var _a2;
          const preview3 = (_a2 = freeLayoutKey.getState(view.state)) == null ? void 0 : _a2.preview;
          return ((preview3 == null ? void 0 : preview3.key) === item.node.attrs._key ? preview3.attrs.anchorKey : item.node.attrs.anchorKey) === node.attrs._key;
        })) {
          const preview3 = (_a = freeLayoutKey.getState(view.state)) == null ? void 0 : _a.preview;
          const attrs = (preview3 == null ? void 0 : preview3.key) === candidate.node.attrs._key ? { ...candidate.node.attrs, ...preview3.attrs } : candidate.node.attrs;
          const { size, wrap } = attrs;
          const frame = imageFrame({ ...attrs, caption: (_b = candidate.node.firstChild) == null ? void 0 : _b.attrs.caption }, width, top);
          if (!isOverlay(wrap)) {
            overlap || (overlap = frames.some((previous) => framesOverlap(previous, frame)));
            frames.push(frame);
          }
          const { left, width: imageWidth, top: imageTop, height: imageHeight } = frame;
          anchoredImageBottom = Math.max(anchoredImageBottom ?? 0, imageTop + imageHeight);
          const rect = imageObstacle(attrs, frame, width, (_c = candidate.node.firstChild) == null ? void 0 : _c.attrs.src);
          if (!isOverlay(wrap))
            obstacles.push(rect);
          images.push({ key: candidate.node.attrs._key, ...rect });
          decorations.push(Decoration.node(candidate.pos, candidate.pos + candidate.node.nodeSize, {
            style: `position:absolute;left:${left}px;top:${imageTop}px;width:${imageWidth}px;--wxe-layout-aspect:${size.aspectRatio};`
          }));
        }
        const font = [computed2.font, computed2.letterSpacing, computed2.wordSpacing, computed2.fontFeatureSettings, computed2.fontVariationSettings].join("|");
        let measured = cache.get(node);
        if (!measured || measured.font !== font) {
          const lines = createLineMeter(paragraph);
          try {
            measured = { font, base: lines.base, tokens: measureTokens(view, node, pos, meter, lines).map((token) => ({ ...token, from: token.from - pos, to: token.to - pos })) };
            cache.set(node, measured);
          } finally {
            lines.destroy();
          }
        }
        const paragraphSettings = paragraphLayoutSettings(node.attrs.layoutParagraph);
        top += paragraphSettings.spaceBefore;
        const textAlign = ["left", "center", "right", "justify"].includes(node.attrs.textAlign) ? node.attrs.textAlign : "left";
        const layout = layoutAlignedParagraph(measured.tokens.map((token) => ({ ...token, from: token.from + pos, to: token.to + pos })), width, top, lineHeight, obstacles, 3 * parseFloat(computed2.fontSize), measured.base, width * paragraphSettings.leftIndent, textAlign, paragraphSettings.verticalAlign, anchoredImageBottom);
        paragraphs.push({ key: node.attrs._key, pos, ...layout, anchorTop: top - paragraphSettings.spaceBefore });
        for (const widget of layout.widgets) {
          decorations.push(Decoration.widget(widget.at, () => createLayoutWidget(widget.breaks, widget.gap), {
            side: -1,
            key: `${widget.at}:${widget.breaks}:${widget.gap}`,
            ignoreSelection: true
          }));
        }
        top = layout.bottom + (parseFloat(computed2.marginBottom) || 0);
      });
      decorations.push(Decoration.node(containerPos, containerPos + container.nodeSize, {
        "data-layout-active": "",
        ...overlap ? { "data-layout-warning": "图片发生重叠，请调整位置。" } : {},
        style: `min-height:${Math.max(top, ...images.filter((image) => candidates.some((item) => item.node.attrs._key === image.key)).map((rect) => rect.bottom))}px;`
      }));
      return false;
    });
    return { decorations: DecorationSet.create(view.state.doc, decorations), paragraphs, images, duration: performance.now() - started };
  } finally {
    meter.destroy();
  }
}
const FreeLayoutExtension = Extension.create({
  addGlobalAttributes: () => [{ types: ["paragraph", "heading"], attributes: { layoutParagraph: {
    default: null,
    parseHTML: (element) => {
      try {
        return JSON.parse(element.getAttribute("data-layout-paragraph") || "null");
      } catch {
        return null;
      }
    },
    renderHTML: (attrs) => attrs.layoutParagraph ? { "data-layout-paragraph": JSON.stringify(attrs.layoutParagraph), style: Object.entries(paragraphLayoutStyle(attrs.layoutParagraph)).map(([k2, v2]) => `${k2}:${v2}`).join(";") } : {}
  } } }],
  name: "freeLayoutGeometry",
  addProseMirrorPlugins() {
    return [new Plugin({
      key: freeLayoutKey,
      state: {
        init: () => ({ decorations: DecorationSet.empty, paragraphs: [], images: [], duration: 0, revision: 0 }),
        apply: (tr, previous) => {
          const preview3 = tr.getMeta(FREE_LAYOUT_PREVIEW);
          if (preview3 !== void 0)
            return { ...previous, preview: preview3, decorations: previous.decorations.map(tr.mapping, tr.doc) };
          return tr.getMeta(freeLayoutKey) || { ...previous, decorations: previous.decorations.map(tr.mapping, tr.doc) };
        }
      },
      props: { decorations: (state) => {
        var _a;
        return (_a = freeLayoutKey.getState(state)) == null ? void 0 : _a.decorations;
      } },
      view(view) {
        let frame = 0;
        let destroyed = false;
        let cache = /* @__PURE__ */ new WeakMap();
        const observed = /* @__PURE__ */ new Set();
        const dimensions = /* @__PURE__ */ new WeakMap();
        const schedule = () => {
          if (destroyed || frame)
            return;
          frame = requestAnimationFrame(() => {
            frame = 0;
            if (destroyed || view.composing)
              return;
            const previous = freeLayoutKey.getState(view.state);
            let next;
            try {
              next = { ...measureLayout(view, cache), preview: previous.preview, revision: previous.revision + 1 };
            } catch (cause) {
              const fallback = [];
              view.state.doc.descendants((node, pos) => {
                if (node.type.name === "freeLayoutContainer")
                  fallback.push(Decoration.node(pos, pos + node.nodeSize, { "data-layout-error": "当前内容无法完成绕排，已保留原文。" }));
              });
              next = { decorations: DecorationSet.create(view.state.doc, fallback), paragraphs: [], images: [], duration: 0, error: String(cause), revision: previous.revision + 1 };
            }
            view.dispatch(view.state.tr.setMeta(freeLayoutKey, next).setMeta("addToHistory", false));
          });
        };
        const invalidate = () => {
          cache = /* @__PURE__ */ new WeakMap();
          schedule();
        };
        const observer = new ResizeObserver((entries) => {
          var _a;
          let changed = false, remeasure = false;
          for (const entry of entries) {
            const box = (_a = entry.borderBoxSize) == null ? void 0 : _a[0];
            const width = (box == null ? void 0 : box.inlineSize) ?? entry.contentRect.width;
            const height = (box == null ? void 0 : box.blockSize) ?? entry.contentRect.height;
            const container = entry.target === view.dom || entry.target.matches("[data-free-layout-container]");
            const signature = container ? String(width) : `${width}:${height}`;
            if (dimensions.get(entry.target) !== signature) {
              dimensions.set(entry.target, signature);
              changed = true;
              if (!entry.target.matches(".main-img"))
                remeasure = true;
            }
          }
          if (changed) {
            if (remeasure)
              cache = /* @__PURE__ */ new WeakMap();
            schedule();
          }
        });
        const observe = () => {
          const next = /* @__PURE__ */ new Set([view.dom, ...view.dom.querySelectorAll("[data-free-layout-container], .normal-blank-wrapper, .WXE-latex-node, .main-img")]);
          for (const element of observed)
            if (!next.has(element)) {
              observer.unobserve(element);
              observed.delete(element);
            }
          for (const element of next)
            if (!observed.has(element)) {
              observed.add(element);
              observer.observe(element);
            }
        };
        observe();
        view.dom.addEventListener("load", invalidate, true);
        view.dom.addEventListener("compositionend", invalidate);
        document.fonts.addEventListener("loadingdone", invalidate);
        document.fonts.ready.then(() => {
          if (!destroyed)
            invalidate();
        });
        schedule();
        return {
          update: (nextView, previous) => {
            var _a, _b;
            observe();
            if (!nextView.state.doc.eq(previous.doc) || ((_a = freeLayoutKey.getState(nextView.state)) == null ? void 0 : _a.preview) !== ((_b = freeLayoutKey.getState(previous)) == null ? void 0 : _b.preview))
              schedule();
          },
          destroy: () => {
            destroyed = true;
            cancelAnimationFrame(frame);
            observer.disconnect();
            observed.clear();
            cache = /* @__PURE__ */ new WeakMap();
            view.dom.removeEventListener("load", invalidate, true);
            view.dom.removeEventListener("compositionend", invalidate);
            document.fonts.removeEventListener("loadingdone", invalidate);
          }
        };
      }
    })];
  }
});
function createWrappingControls({ dom, controls, actions, current, editable, commit, preview: preview3 }) {
  const button = (label, parent, action) => {
    const b = document.createElement("button");
    b.type = "button";
    b.textContent = label;
    b.setAttribute("aria-label", label);
    parent.append(b);
    b.addEventListener("click", () => {
      if (editable())
        action();
    });
    return b;
  };
  const panel = document.createElement("div");
  panel.className = "wxe-wrap-panel";
  panel.hidden = true;
  controls.append(panel);
  const toggle = button("布局选项", actions, () => {
    panel.hidden = !panel.hidden;
    sync();
  });
  toggle.className = "wxe-wrap-toggle";
  toggle.title = "布局选项";
  toggle.innerHTML = '<svg aria-hidden="true" viewBox="0 0 20 20"><path d="M2 4h16M2 8h3m10 0h3M2 12h3m10 0h3M2 16h16"/><rect x="7" y="7" width="6" height="6" rx="1"/></svg>';
  const modes = document.createElement("div");
  modes.className = "wxe-wrap-modes";
  panel.append(modes);
  const modeButtons = /* @__PURE__ */ new Map();
  let request = 0, destroyed = false, editing = false, points = [], dragCancel;
  const message = document.createElement("div");
  message.className = "wxe-wrap-message";
  message.setAttribute("role", "status");
  const src = () => {
    var _a, _b;
    return ((_b = (_a = current()) == null ? void 0 : _a.firstChild) == null ? void 0 : _b.attrs.src) || "";
  };
  const savePoints = (next) => {
    var _a;
    if (!validContour(next)) {
      message.textContent = "轮廓不能交叉或重叠，请调整顶点";
      return false;
    }
    const wrap = (_a = current()) == null ? void 0 : _a.attrs.wrap;
    if (!wrap)
      return false;
    commit({ wrap: { ...wrap, mode: "tight", contour: { points: next, source: imageFingerprint(src()) } } });
    message.textContent = "";
    return true;
  };
  const auto = async (pendingWrap) => {
    var _a, _b, _c;
    const id = ++request, source = src(), before = (_a = current()) == null ? void 0 : _a.attrs.wrap;
    if (!source) {
      if (pendingWrap) {
        commit({ wrap: pendingWrap });
        sync();
      }
      message.textContent = "请先插入图片，或手动编辑环绕顶点";
      return;
    }
    message.textContent = "正在识别透明轮廓…";
    try {
      const next = await detectContour(source);
      if (destroyed || id !== request || source !== src() || !editable() || ((_b = current()) == null ? void 0 : _b.attrs.wrap) !== before)
        return;
      savePoints(next);
      sync();
    } catch (error) {
      if (!destroyed && id === request) {
        if (pendingWrap && source === src() && ((_c = current()) == null ? void 0 : _c.attrs.wrap) === before && editable()) {
          commit({ wrap: pendingWrap });
          sync();
        }
        message.textContent = error instanceof Error ? error.message : "识别失败，可手动编辑环绕顶点";
      }
    }
  };
  for (const [mode, label, path] of [
    ["rectangular-both", "四周型", "M2 4h20M2 8h3m14 0h3M2 12h3m14 0h3M2 16h3m14 0h3M2 20h20"],
    ["tight", "紧密型", "M2 4h20M2 8h5m10 0h5M2 12h3m14 0h3M2 16h5m10 0h5M2 20h20"],
    ["top-bottom", "上下型", "M2 4h20M2 20h20"],
    ["in-front", "置于文字上方", "M2 4h20M2 8h5m10 0h5M2 12h3m14 0h3M2 16h5m10 0h5M2 20h20"],
    ["behind", "置于文字下方", "M2 4h20M2 8h20M2 12h20M2 16h20M2 20h20"]
  ]) {
    const b = button(label, modes, () => {
      var _a;
      request++;
      dragCancel == null ? void 0 : dragCancel();
      editing = false;
      const wrap = (_a = current()) == null ? void 0 : _a.attrs.wrap;
      if (!wrap)
        return;
      if (mode === "tight" && !wrap.contour)
        void auto({ ...wrap, mode });
      else {
        commit({ wrap: { ...wrap, mode } });
        sync();
      }
    });
    b.dataset.wrapMode = mode;
    b.innerHTML = `<svg aria-hidden="true" viewBox="0 0 24 24"><path d="${path}"/><path d="M10 7h4l3 9H7Z"/></svg><span>${label}</span>`;
    modeButtons.set(mode, b);
  }
  const row = document.createElement("label");
  row.textContent = "文字环绕侧";
  panel.append(row);
  const side = document.createElement("select");
  side.setAttribute("aria-label", "文字环绕侧");
  row.append(side);
  for (const [value, label] of [["both", "两侧"], ["left", "仅左侧"], ["right", "仅右侧"]]) {
    const o = document.createElement("option");
    o.value = value;
    o.textContent = label;
    side.append(o);
  }
  side.addEventListener("change", () => {
    if (editable()) {
      request++;
      commit({ wrap: { ...current().attrs.wrap, side: side.value } });
      sync();
    }
  });
  const tools = document.createElement("div");
  tools.className = "wxe-wrap-tools";
  panel.append(tools);
  const edit = button("编辑环绕顶点", tools, () => {
    request++;
    dragCancel == null ? void 0 : dragCancel();
    editing = !editing;
    if (editing) {
      commit({ wrap: { ...current().attrs.wrap, mode: "tight" } });
      points = activeContour(current().attrs.wrap, src()).map((p2) => ({ ...p2 }));
    }
    message.textContent = "";
    sync();
  });
  edit.dataset.wrapEdit = "";
  button("识别透明轮廓", tools, () => void auto());
  button("重置为矩形", tools, () => {
    request++;
    dragCancel == null ? void 0 : dragCancel();
    savePoints(rectangleContour());
    sync();
  });
  const help = document.createElement("p");
  help.textContent = "拖动顶点调整范围；点击边上的 + 加点，选中顶点按 Delete 删点，Esc 取消拖动。";
  help.className = "wxe-wrap-help";
  panel.append(help);
  panel.append(message);
  const follow = document.createElement("p");
  follow.className = "wxe-wrap-follow";
  follow.textContent = "随所在段落移动";
  panel.append(follow);
  const ns = "http://www.w3.org/2000/svg";
  const hit = document.createElementNS(ns, "svg");
  hit.classList.add("wxe-wrap-hit");
  hit.setAttribute("viewBox", "0 0 1 1");
  hit.setAttribute("preserveAspectRatio", "none");
  const polygon = document.createElementNS(ns, "polygon");
  hit.append(polygon);
  dom.insertBefore(hit, controls);
  polygon.addEventListener("pointerdown", () => {
    if (editable())
      dom.focus();
  });
  const overlay = document.createElement("div");
  overlay.className = "wxe-contour-editor";
  overlay.hidden = true;
  controls.append(overlay);
  const outline = document.createElementNS(ns, "svg");
  outline.setAttribute("viewBox", "0 0 1 1");
  outline.setAttribute("preserveAspectRatio", "none");
  const line = document.createElementNS(ns, "polygon");
  outline.append(line);
  overlay.append(outline);
  let vertices = [], edges = [];
  const draw = () => {
    line.setAttribute("points", points.map((p2) => `${p2.x},${p2.y}`).join(" "));
    if (vertices.length !== points.length) {
      vertices.forEach((v2) => v2.remove());
      edges.forEach((v2) => v2.remove());
      vertices = [];
      edges = [];
      points.forEach((_, index) => {
        const vertex = button(`环绕顶点 ${index + 1}`, overlay, () => {
        });
        vertex.textContent = "";
        vertex.className = "wxe-contour-vertex";
        vertex.dataset.contourVertex = String(index);
        vertices.push(vertex);
        vertex.addEventListener("keydown", (event) => {
          if (!editable())
            return;
          if (event.key === "Delete" || event.key === "Backspace") {
            event.preventDefault();
            event.stopPropagation();
            request++;
            if (points.length > 3 && savePoints(points.filter((_2, i2) => i2 !== index)))
              sync();
          } else if (["ArrowLeft", "ArrowRight", "ArrowUp", "ArrowDown"].includes(event.key)) {
            event.preventDefault();
            event.stopPropagation();
            request++;
            const next = points.map((p2) => ({ ...p2 })), amount = event.shiftKey ? 0.02 : 5e-3;
            next[index].x = Math.max(0, Math.min(1, next[index].x + (event.key === "ArrowLeft" ? -amount : event.key === "ArrowRight" ? amount : 0)));
            next[index].y = Math.max(0, Math.min(1, next[index].y + (event.key === "ArrowUp" ? -amount : event.key === "ArrowDown" ? amount : 0)));
            if (savePoints(next))
              sync();
          }
        });
        vertex.addEventListener("pointerdown", (event) => {
          if (event.button !== 0 || !editable())
            return;
          event.preventDefault();
          event.stopPropagation();
          request++;
          dragCancel == null ? void 0 : dragCancel();
          vertex.focus();
          const original = points.map((p2) => ({ ...p2 })), rect = overlay.getBoundingClientRect();
          let active = true;
          vertex.setPointerCapture(event.pointerId);
          const finish = (apply) => {
            if (!active)
              return;
            active = false;
            vertex.removeEventListener("pointermove", move2);
            vertex.removeEventListener("pointerup", up);
            vertex.removeEventListener("pointercancel", abort);
            vertex.removeEventListener("lostpointercapture", abort);
            document.removeEventListener("keydown", key);
            if (vertex.hasPointerCapture(event.pointerId))
              vertex.releasePointerCapture(event.pointerId);
            const result = points;
            points = original;
            dragCancel = void 0;
            preview3(null);
            if (apply)
              savePoints(result);
            sync();
          };
          const move2 = (event2) => {
            points = points.map((p2, i2) => i2 === index ? { x: Math.max(0, Math.min(1, (event2.clientX - rect.left) / rect.width)), y: Math.max(0, Math.min(1, (event2.clientY - rect.top) / rect.height)) } : p2);
            const valid = validContour(points);
            overlay.dataset.invalid = String(!valid);
            draw();
            if (valid)
              preview3({ wrap: { ...current().attrs.wrap, mode: "tight", contour: { points, source: imageFingerprint(src()) } } });
          };
          const up = () => finish(true), abort = () => finish(false), key = (event2) => {
            if (event2.key === "Escape") {
              event2.preventDefault();
              event2.stopPropagation();
              finish(false);
            }
          };
          dragCancel = abort;
          vertex.addEventListener("pointermove", move2);
          vertex.addEventListener("pointerup", up);
          vertex.addEventListener("pointercancel", abort);
          vertex.addEventListener("lostpointercapture", abort);
          document.addEventListener("keydown", key);
        });
        const edge = button(`添加环绕顶点 ${index + 1}`, overlay, () => {
          if (points.length >= 256)
            return;
          request++;
          const a = points[index], b = points[(index + 1) % points.length], next = [...points];
          next.splice(index + 1, 0, { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 });
          if (savePoints(next))
            sync();
        });
        edge.textContent = "+";
        edge.className = "wxe-contour-add";
        edges.push(edge);
      });
    }
    points.forEach((p2, i2) => {
      const b = points[(i2 + 1) % points.length];
      vertices[i2].style.left = `${p2.x * 100}%`;
      vertices[i2].style.top = `${p2.y * 100}%`;
      edges[i2].style.left = `${(p2.x + b.x) * 50}%`;
      edges[i2].style.top = `${(p2.y + b.y) * 50}%`;
    });
  };
  function sync() {
    const node = current();
    if (!node)
      return;
    const wrap = node.attrs.wrap, tight = wrap.mode === "tight";
    dom.dataset.wrapMode = wrap.mode;
    toggle.setAttribute("aria-expanded", String(!panel.hidden));
    modeButtons.forEach((button2, mode) => button2.setAttribute("aria-pressed", String(mode === wrap.mode)));
    side.value = wrap.side || "both";
    side.disabled = wrap.mode === "top-bottom" || isOverlay(wrap);
    tools.querySelectorAll("button").forEach((button2) => button2.disabled = isOverlay(wrap));
    hit.style.aspectRatio = String(node.attrs.size.aspectRatio);
    overlay.style.aspectRatio = String(node.attrs.size.aspectRatio);
    hit.style.height = "auto";
    overlay.style.height = "auto";
    polygon.setAttribute("points", activeContour(wrap, src()).map((p2) => `${p2.x},${p2.y}`).join(" "));
    hit.style.display = tight ? "block" : "none";
    editing = editing && tight;
    overlay.hidden = !editing;
    help.hidden = !editing;
    edit.textContent = editing ? "完成顶点编辑" : "编辑环绕顶点";
    edit.setAttribute("aria-pressed", String(editing));
    if (editing && !dragCancel) {
      points = activeContour(wrap, src()).map((p2) => ({ ...p2 }));
      delete overlay.dataset.invalid;
      draw();
    }
  }
  const resize2 = new ResizeObserver(() => sync());
  resize2.observe(dom);
  const escape = (event) => {
    if (event.key === "Escape" && !dragCancel) {
      editing = false;
      panel.hidden = true;
      sync();
    }
  };
  dom.addEventListener("keydown", escape);
  return { sync, isDragging: () => !!dragCancel, cancel: () => dragCancel == null ? void 0 : dragCancel(), destroy: () => {
    destroyed = true;
    request++;
    dragCancel == null ? void 0 : dragCancel();
    resize2.disconnect();
    dom.removeEventListener("keydown", escape);
  } };
}
const SNAP_DISTANCE = 8;
function proposeImageLayout(editor, pos, left, top, widthRatio, snap = true) {
  var _a, _b;
  const node = editor.state.doc.nodeAt(pos);
  const $pos = editor.state.doc.resolve(pos);
  if ((node == null ? void 0 : node.type.name) !== "freeLayoutImage" || $pos.parent.type.name !== "freeLayoutContainer")
    return null;
  const containerPos = $pos.before($pos.depth);
  const root = editor.view.nodeDOM(containerPos);
  const width = root.clientWidth;
  const layout = freeLayoutKey.getState(editor.state);
  const anchors = (layout == null ? void 0 : layout.paragraphs.filter((p2) => p2.pos > containerPos && p2.pos < containerPos + $pos.parent.nodeSize)) || [];
  if (!anchors.length || !width)
    return null;
  const size = { ...node.attrs.size, widthRatio: Math.max(0.05, Math.min(1, widthRatio ?? node.attrs.size.widthRatio)) };
  const height = width * size.widthRatio / size.aspectRatio + (((_a = node.firstChild) == null ? void 0 : _a.attrs.caption) ? 38 : 0);
  top = Math.max(0, Math.min(top, Math.max(0, root.clientHeight - height)));
  left = Math.max(0, Math.min(left, width - width * size.widthRatio));
  let snapX;
  let snapY;
  if (snap) {
    const imageWidth = width * size.widthRatio;
    const horizontal = [
      { name: "left", left: 0, at: 0 },
      { name: "center", left: (width - imageWidth) / 2, at: width / 2 },
      { name: "right", left: width - imageWidth, at: width }
    ];
    const nearest = horizontal.sort((a, b) => Math.abs(a.left - left) - Math.abs(b.left - left))[0];
    if (Math.abs(nearest.left - left) <= SNAP_DISTANCE) {
      left = nearest.left;
      snapX = { name: nearest.name, at: nearest.at };
    }
    const nearestTop = [0, ...anchors.map((anchor2) => anchor2.anchorTop ?? anchor2.top)].sort((a, b) => Math.abs(a - top) - Math.abs(b - top))[0];
    if (Math.abs(nearestTop - top) <= SNAP_DISTANCE) {
      top = nearestTop;
      snapY = nearestTop;
    }
  }
  const anchor = [...anchors].reverse().find((p2) => (p2.anchorTop ?? p2.top) <= top) || anchors[0];
  const anchorTop = anchor.anchorTop ?? anchor.top;
  const attrs = { anchorKey: anchor.key, size, placement: { xRatio: left / width, offsetY: Math.max(0, top - anchorTop) } };
  const frame = imageFrame({ ...node.attrs, ...attrs, caption: (_b = node.firstChild) == null ? void 0 : _b.attrs.caption }, width, anchorTop);
  let collision = false;
  $pos.parent.forEach((other) => {
    var _a2;
    if (other.type.name !== "freeLayoutImage" || other.attrs._key === node.attrs._key || isOverlay(node.attrs.wrap) || isOverlay(other.attrs.wrap))
      return;
    const otherAnchor = anchors.find((p2) => p2.key === other.attrs.anchorKey);
    if (otherAnchor && framesOverlap(frame, imageFrame({ ...other.attrs, caption: (_a2 = other.firstChild) == null ? void 0 : _a2.attrs.caption }, width, otherAnchor.anchorTop ?? otherAnchor.top)))
      collision = true;
  });
  return { preview: { key: node.attrs._key, attrs }, valid: !collision, anchorKey: anchor.key, snapX, snapY };
}
function createLayoutImageView({ editor, node, getPos }) {
  const dom = document.createElement("div");
  dom.className = "wxe-free-layout-image";
  dom.dataset.freeLayoutImage = node.attrs._key;
  dom.tabIndex = 0;
  dom.setAttribute("aria-label", "布局图片");
  const contentDOM = document.createElement("div");
  contentDOM.className = "wxe-layout-image-content";
  dom.append(contentDOM);
  const caption = document.createElement("div");
  caption.className = "wxe-layout-caption";
  caption.contentEditable = "false";
  dom.append(caption);
  const controls = document.createElement("div");
  controls.className = "wxe-layout-image-controls";
  controls.contentEditable = "false";
  dom.append(controls);
  const actions = document.createElement("div");
  actions.className = "wxe-layout-image-actions";
  actions.setAttribute("role", "toolbar");
  actions.setAttribute("aria-label", "图片排版");
  controls.append(actions);
  const status = document.createElement("span");
  status.className = "wxe-layout-image-status";
  status.setAttribute("role", "status");
  controls.append(status);
  const panel = document.createElement("div");
  panel.className = "wxe-layout-image-panel";
  panel.hidden = true;
  controls.append(panel);
  const configureIconButton = (button, label, svg) => {
    button.innerHTML = svg;
    button.title = label;
    button.setAttribute("aria-label", label);
  };
  let cancel;
  let destroying = false;
  const selected = (value) => {
    if (value && editor.isEditable)
      dom.dataset.layoutSelected = "";
    else {
      delete dom.dataset.layoutSelected;
      delete dom.dataset.layoutImageTools;
      panel.hidden = true;
    }
  };
  const syncSelection = () => {
    const pos = getPos();
    if (typeof pos !== "number")
      return;
    const { from, to } = editor.state.selection;
    selected(from >= pos && to <= pos + node.nodeSize);
  };
  const selectFromPointer = (event) => {
    if (dom.contains(event.target))
      selected(true);
    else
      selected(false);
  };
  document.addEventListener("pointerdown", selectFromPointer, true);
  dom.addEventListener("focus", () => selected(true));
  dom.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && !cancel && !wrapping.isDragging()) {
      panel.hidden = true;
      selected(false);
    }
  });
  controls.addEventListener("mousedown", (event) => {
    if (event.target.closest("button"))
      event.preventDefault();
  });
  editor.on("selectionUpdate", syncSelection);
  const setPreview = (preview3) => {
    if (!editor.isDestroyed)
      editor.view.dispatch(editor.state.tr.setMeta(FREE_LAYOUT_PREVIEW, preview3).setMeta("addToHistory", false));
  };
  const commit = (attrs) => {
    const pos = getPos();
    if (typeof pos !== "number" || !editor.isEditable)
      return;
    const current = editor.state.doc.nodeAt(pos);
    if ((current == null ? void 0 : current.attrs._key) !== node.attrs._key)
      return;
    const next = { ...current.attrs, ...attrs };
    if (JSON.stringify(next) !== JSON.stringify(current.attrs))
      editor.view.dispatch(closeHistory(editor.state.tr).setNodeMarkup(pos, void 0, next));
  };
  const wrapping = createWrappingControls({
    dom,
    controls,
    actions,
    current: () => {
      const pos = getPos();
      return typeof pos === "number" ? editor.state.doc.nodeAt(pos) : node;
    },
    editable: () => !destroying && editor.isEditable,
    commit,
    preview: (attrs) => {
      if (destroying) {
        queueMicrotask(() => {
          var _a, _b;
          if (!editor.isDestroyed && ((_b = (_a = freeLayoutKey.getState(editor.state)) == null ? void 0 : _a.preview) == null ? void 0 : _b.key) === node.attrs._key)
            setPreview(null);
        });
        return;
      }
      setPreview(attrs ? { key: node.attrs._key, attrs } : null);
    }
  });
  const handles = [{ mode: "move", edge: "", corner: "nw" }, ...["se", "ne", "sw"].map((corner) => ({ mode: "resize", edge: "", corner }))];
  for (const { mode, edge, corner } of handles) {
    const handle = document.createElement("button");
    handle.type = "button";
    handle.dataset.layoutHandle = mode;
    if (edge)
      handle.dataset.edge = edge;
    if (corner)
      handle.dataset.corner = corner;
    handle.setAttribute("aria-label", mode === "move" ? "移动图片" : "缩放图片");
    if (mode === "move")
      handle.innerHTML = '<svg aria-hidden="true" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 3v18M3 12h18M8 7l4-4 4 4M8 17l4 4 4-4M7 8l-4 4 4 4M17 8l4 4-4 4"/></svg>';
    handle.tabIndex = -1;
    controls.append(handle);
    handle.addEventListener("pointerdown", (event) => {
      if (event.button !== 0 || !editor.isEditable)
        return;
      event.preventDefault();
      event.stopPropagation();
      cancel == null ? void 0 : cancel();
      wrapping.cancel();
      selected(true);
      panel.hidden = true;
      const pos = getPos();
      if (typeof pos !== "number")
        return;
      const current = editor.state.doc.nodeAt(pos);
      if (!current)
        return;
      const root = dom.closest("[data-free-layout-container]");
      const guideX = document.createElement("span");
      guideX.className = "wxe-layout-snap-guide wxe-layout-snap-guide-x";
      guideX.contentEditable = "false";
      guideX.hidden = true;
      const guideY = document.createElement("span");
      guideY.className = "wxe-layout-snap-guide wxe-layout-snap-guide-y";
      guideY.contentEditable = "false";
      guideY.hidden = true;
      root.append(guideX, guideY);
      const rect = dom.getBoundingClientRect(), origin = root.getBoundingClientRect();
      const start = { x: event.clientX, y: event.clientY, left: rect.left - origin.left, top: rect.top - origin.top, width: rect.width };
      const original = { anchorKey: current.attrs.anchorKey, size: current.attrs.size, placement: current.attrs.placement };
      let candidate = null;
      let active = true;
      handle.setPointerCapture(event.pointerId);
      const finish = (shouldCommit) => {
        if (!active)
          return;
        active = false;
        handle.removeEventListener("pointermove", move2);
        handle.removeEventListener("pointerup", up);
        handle.removeEventListener("pointercancel", abort);
        handle.removeEventListener("lostpointercapture", abort);
        document.removeEventListener("keydown", keyboard);
        if (handle.hasPointerCapture(event.pointerId))
          handle.releasePointerCapture(event.pointerId);
        guideX.remove();
        guideY.remove();
        const invalid2 = shouldCommit && candidate && !candidate.valid;
        delete dom.dataset.layoutInvalid;
        delete dom.dataset.layoutAnchor;
        if (destroying)
          queueMicrotask(() => {
            var _a, _b;
            if (!editor.isDestroyed && ((_b = (_a = freeLayoutKey.getState(editor.state)) == null ? void 0 : _a.preview) == null ? void 0 : _b.key) === current.attrs._key)
              setPreview(null);
          });
        else
          setPreview(null);
        cancel = void 0;
        status.textContent = invalid2 ? "此处与另一张图片重叠，已恢复原位置" : "";
        if (!shouldCommit || !(candidate == null ? void 0 : candidate.valid) || editor.isDestroyed || JSON.stringify(original) === JSON.stringify(candidate.preview.attrs))
          return;
        commit(candidate.preview.attrs);
      };
      const move2 = (event2) => {
        var _a, _b;
        const pos2 = getPos();
        if (typeof pos2 !== "number") {
          finish(false);
          return;
        }
        const dx = event2.clientX - start.x, dy = event2.clientY - start.y;
        let left = start.left + dx, top = start.top + dy, ratio;
        if (mode === "resize") {
          const west = corner.includes("w"), north = corner.includes("n"), aspect = current.attrs.size.aspectRatio;
          const horizontal = dx * (west ? -1 : 1), vertical = dy * (north ? -1 : 1) * aspect;
          const delta = Math.abs(horizontal) >= Math.abs(vertical) ? horizontal : vertical;
          const width = Math.max(root.clientWidth * 0.05, Math.min(root.clientWidth, start.width + delta));
          ratio = width / root.clientWidth;
          left = start.left - (west ? width - start.width : 0);
          top = start.top - (north ? (width - start.width) / aspect : 0);
        }
        candidate = proposeImageLayout(editor, pos2, left, top, ratio, mode === "move");
        if (candidate) {
          dom.dataset.layoutInvalid = String(!candidate.valid);
          dom.dataset.layoutAnchor = candidate.anchorKey;
          guideX.hidden = !candidate.snapX;
          guideY.hidden = candidate.snapY === void 0;
          if (candidate.snapX)
            guideX.style.left = `${candidate.snapX.at}px`;
          if (candidate.snapY !== void 0)
            guideY.style.top = `${candidate.snapY}px`;
          const paragraph = (_a = freeLayoutKey.getState(editor.state)) == null ? void 0 : _a.paragraphs.find((p2) => p2.key === (candidate == null ? void 0 : candidate.anchorKey));
          const text = paragraph ? (_b = editor.state.doc.nodeAt(paragraph.pos)) == null ? void 0 : _b.textContent.slice(0, 16) : "";
          const snapped = candidate.snapX ? ` · ${candidate.snapX.name === "left" ? "靠左" : candidate.snapX.name === "center" ? "居中" : "靠右"}` : candidate.snapY !== void 0 ? " · 对齐段落" : "";
          status.textContent = candidate.valid ? `随段落：${text || "空段落"}${snapped}` : "此处与另一张图片重叠";
          setPreview(candidate.preview);
        }
      };
      const up = () => finish(true), abort = () => finish(false), keyboard = (event2) => {
        if (event2.key === "Escape") {
          event2.preventDefault();
          finish(false);
        }
      };
      cancel = abort;
      handle.addEventListener("pointermove", move2);
      handle.addEventListener("pointerup", up);
      handle.addEventListener("pointercancel", abort);
      handle.addEventListener("lostpointercapture", abort);
      document.addEventListener("keydown", keyboard);
    });
  }
  const alignIcons = {
    left: '<svg aria-hidden="true" viewBox="0 0 20 20"><path d="M4 3v14M7 6h9M7 10h6M7 14h9"/></svg>',
    center: '<svg aria-hidden="true" viewBox="0 0 20 20"><path d="M10 3v14M5 6h10M7 10h6M5 14h10"/></svg>',
    right: '<svg aria-hidden="true" viewBox="0 0 20 20"><path d="M16 3v14M4 6h9M7 10h6M4 14h9"/></svg>'
  };
  for (const [alignment, label] of [["left", "靠左"], ["center", "居中"], ["right", "靠右"]]) {
    const button = document.createElement("button");
    button.type = "button";
    button.dataset.layoutAlign = alignment;
    configureIconButton(button, label, alignIcons[alignment]);
    actions.append(button);
    button.addEventListener("click", () => {
      const pos = getPos();
      if (typeof pos !== "number" || !editor.isEditable)
        return;
      const root = dom.closest("[data-free-layout-container]");
      const rect = dom.getBoundingClientRect(), origin = root.getBoundingClientRect();
      const left = alignment === "left" ? 0 : alignment === "right" ? root.clientWidth - rect.width : (root.clientWidth - rect.width) / 2;
      const candidate = proposeImageLayout(editor, pos, left, rect.top - origin.top);
      if (candidate == null ? void 0 : candidate.valid) {
        commit(candidate.preview.attrs);
        status.textContent = "";
      } else
        status.textContent = "此处与另一张图片重叠，请先调整图片位置";
    });
  }
  const settings = document.createElement("button");
  settings.type = "button";
  settings.className = "wxe-layout-settings";
  configureIconButton(settings, "图文间距", '<svg aria-hidden="true" viewBox="0 0 20 20"><rect x="7" y="6" width="6" height="8" rx="1"/><path d="M2 10h3m-1.5-1.5L5 10l-1.5 1.5M18 10h-3m1.5-1.5L15 10l1.5 1.5"/></svg>');
  actions.append(settings);
  const repair = document.createElement("button");
  repair.type = "button";
  repair.textContent = "重新关联段落";
  repair.className = "wxe-layout-repair";
  actions.append(repair);
  const imageTools = document.createElement("button");
  imageTools.type = "button";
  imageTools.dataset.layoutImageToolsToggle = "";
  configureIconButton(imageTools, "图片工具", '<svg aria-hidden="true" viewBox="0 0 20 20"><rect x="3" y="4" width="14" height="12" rx="2"/><circle cx="7" cy="8" r="1"/><path d="m4 14 4-4 3 3 2-2 3 3"/></svg>');
  imageTools.setAttribute("aria-expanded", "false");
  actions.append(imageTools);
  imageTools.addEventListener("click", () => {
    const pos = getPos();
    if (typeof pos !== "number")
      return;
    const open = !dom.hasAttribute("data-layout-image-tools");
    editor.commands.setNodeSelection(pos + 1);
    selected(true);
    if (open)
      dom.dataset.layoutImageTools = "";
    else
      delete dom.dataset.layoutImageTools;
    imageTools.setAttribute("aria-expanded", String(open));
    panel.hidden = true;
  });
  const presets = document.createElement("div");
  presets.className = "wxe-layout-spacing-presets";
  panel.append(presets);
  const spacingPresets = {
    tight: { label: "紧凑", margin: { top: 6, right: 8, bottom: 6, left: 8 } },
    standard: { label: "标准", margin: { top: 12, right: 16, bottom: 12, left: 16 } },
    loose: { label: "宽松", margin: { top: 20, right: 24, bottom: 20, left: 24 } }
  };
  for (const [name, preset] of Object.entries(spacingPresets)) {
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = preset.label;
    button.dataset.layoutSpacingPreset = name;
    presets.append(button);
    button.addEventListener("click", () => {
      const pos = getPos();
      if (typeof pos !== "number")
        return;
      const current = editor.state.doc.nodeAt(pos);
      if (!current)
        return;
      commit({ wrap: { ...current.attrs.wrap, margin: { ...preset.margin } } });
      panel.hidden = true;
      settings.focus();
    });
  }
  const custom = document.createElement("button");
  custom.type = "button";
  custom.textContent = "自定义";
  custom.className = "wxe-layout-spacing-custom";
  presets.append(custom);
  const anchor = document.createElement("select");
  anchor.setAttribute("aria-label", "重新关联段落");
  panel.append(anchor);
  const inputs = /* @__PURE__ */ new Map();
  const rows = [];
  for (const [side, label] of [["top", "上"], ["right", "右"], ["bottom", "下"], ["left", "左"]]) {
    const row = document.createElement("label");
    row.textContent = `${label}侧间距`;
    const input = document.createElement("input");
    input.type = "number";
    input.min = "0";
    input.step = "1";
    input.setAttribute("aria-label", `${label}侧间距`);
    row.append(input);
    panel.append(row);
    inputs.set(side, input);
    rows.push(row);
  }
  const apply = document.createElement("button");
  apply.type = "button";
  apply.textContent = "应用";
  panel.append(apply);
  let repairing = false;
  let customizing = false;
  const validAnchor = () => {
    const pos = getPos();
    if (typeof pos !== "number")
      return true;
    let matches = 0;
    editor.state.doc.resolve(pos).parent.forEach((p2) => {
      if (["paragraph", "heading"].includes(p2.type.name) && p2.attrs._key === node.attrs.anchorKey)
        matches++;
    });
    return matches === 1;
  };
  const sync = () => {
    var _a, _b, _c;
    wrapping.sync();
    settings.disabled = isOverlay(node.attrs.wrap);
    caption.textContent = ((_a = node.firstChild) == null ? void 0 : _a.attrs.caption) || "";
    caption.hidden = !caption.textContent;
    const valid = validAnchor();
    repair.hidden = valid;
    imageTools.hidden = !((_b = node.firstChild) == null ? void 0 : _b.attrs.src) || ((_c = node.firstChild) == null ? void 0 : _c.attrs.status) !== "success";
    dom.dataset.layoutToolbarEdge = node.attrs.placement.xRatio > 0.5 ? "right" : "left";
    status.textContent = valid ? "" : "关联段落已失效，请重新关联";
  };
  const openPanel = (repairMode) => {
    var _a;
    const pos = getPos();
    if (typeof pos !== "number")
      return;
    const current = editor.state.doc.nodeAt(pos);
    if (!current)
      return;
    selected(true);
    delete dom.dataset.layoutImageTools;
    imageTools.setAttribute("aria-expanded", "false");
    const wasOpen = !panel.hidden && repairing === repairMode;
    repairing = repairMode;
    customizing = false;
    anchor.replaceChildren();
    const placeholder = document.createElement("option");
    placeholder.value = "";
    placeholder.textContent = "请选择图片所在段落";
    anchor.append(placeholder);
    editor.state.doc.resolve(pos).parent.forEach((paragraph) => {
      if (!["paragraph", "heading"].includes(paragraph.type.name))
        return;
      const option = document.createElement("option");
      option.value = paragraph.attrs._key;
      option.textContent = paragraph.textContent.slice(0, 24) || "空段落";
      anchor.append(option);
    });
    anchor.value = validAnchor() ? current.attrs.anchorKey : "";
    anchor.hidden = !repairMode;
    presets.hidden = repairMode;
    rows.forEach((row) => row.hidden = true);
    apply.hidden = !repairMode;
    inputs.forEach((input, side) => {
      input.value = String(current.attrs.wrap.margin[side]);
    });
    panel.hidden = wasOpen;
    if (!panel.hidden)
      (_a = repairMode ? anchor : presets.querySelector("button")) == null ? void 0 : _a.focus();
  };
  custom.addEventListener("click", () => {
    var _a;
    customizing = true;
    rows.forEach((row) => row.hidden = false);
    apply.hidden = false;
    (_a = inputs.get("top")) == null ? void 0 : _a.focus();
  });
  settings.addEventListener("click", () => openPanel(false));
  repair.addEventListener("click", () => openPanel(true));
  apply.addEventListener("click", () => {
    const pos = getPos();
    if (typeof pos !== "number" || !editor.isEditable)
      return;
    const current = editor.state.doc.nodeAt(pos);
    if (!current)
      return;
    if (repairing) {
      let matches = 0;
      editor.state.doc.resolve(pos).parent.forEach((p2) => {
        if (["paragraph", "heading"].includes(p2.type.name) && p2.attrs._key === anchor.value)
          matches++;
      });
      if (matches !== 1) {
        status.textContent = "请选择一个有效段落";
        return;
      }
      commit({ anchorKey: anchor.value, placement: { ...current.attrs.placement, offsetY: 0 } });
    } else if (customizing) {
      const margin = Object.fromEntries(Array.from(inputs, ([side, input]) => [side, Number(input.value)]));
      if ([...inputs.values()].some((input) => input.value === "") || Object.values(margin).some((value) => !Number.isFinite(value) || value < 0)) {
        status.textContent = "间距请输入大于等于 0 的数值";
        return;
      }
      commit({ wrap: { ...current.attrs.wrap, margin } });
    }
    panel.hidden = true;
    settings.focus();
  });
  panel.addEventListener("keydown", (event) => {
    if (event.key === "Escape") {
      event.preventDefault();
      event.stopPropagation();
      panel.hidden = true;
      settings.focus();
    }
  });
  editor.on("update", sync);
  queueMicrotask(() => {
    if (!destroying) {
      sync();
      syncSelection();
    }
  });
  return {
    dom,
    contentDOM,
    selectNode: () => selected(true),
    deselectNode: () => selected(false),
    update(next) {
      if (next.type !== node.type)
        return false;
      const changed = next !== node;
      node = next;
      dom.dataset.freeLayoutImage = next.attrs._key;
      if (changed)
        queueMicrotask(() => {
          if (!destroying)
            sync();
        });
      return true;
    },
    stopEvent: (event) => controls.contains(event.target),
    ignoreMutation: (mutation) => mutation.type !== "selection" && !contentDOM.contains(mutation.target),
    destroy: () => {
      destroying = true;
      cancel == null ? void 0 : cancel();
      wrapping.destroy();
      document.removeEventListener("pointerdown", selectFromPointer, true);
      editor.off("selectionUpdate", syncSelection);
      editor.off("update", sync);
    }
  };
}
function isSelectionInFreeLayout(editor) {
  const { $from } = editor.state.selection;
  for (let depth = $from.depth; depth > 0; depth--)
    if ($from.node(depth).type.name === "freeLayoutContainer")
      return true;
  return false;
}
function selectedLayoutParagraphs(editor) {
  const { $from, from, to, empty } = editor.state.selection;
  let depth = $from.depth;
  while (depth > 0 && $from.node(depth).type.name !== "freeLayoutContainer")
    depth--;
  if (!depth)
    return null;
  const container = $from.node(depth);
  const containerPos = $from.before(depth);
  if (to > containerPos + container.nodeSize - 1)
    return null;
  const images = /* @__PURE__ */ new Set();
  const paragraphs = [];
  container.forEach((node, offset) => {
    if (node.type.name === "freeLayoutImage")
      images.add(node.attrs.anchorKey);
    if (!["paragraph", "heading"].includes(node.type.name))
      return;
    const pos = containerPos + 1 + offset;
    if (empty ? from >= pos && from <= pos + node.nodeSize : to > pos && from < pos + node.nodeSize) {
      paragraphs.push({ pos, node });
    }
  });
  return { paragraphs, images };
}
function setFreeLayoutVerticalAlign(editor, align) {
  const selected = selectedLayoutParagraphs(editor);
  if (!(selected == null ? void 0 : selected.paragraphs.length))
    return "invalid-selection";
  if (selected.paragraphs.some(({ node }) => !selected.images.has(node.attrs._key)))
    return "no-image";
  const tr = editor.state.tr;
  for (const { pos, node } of selected.paragraphs) {
    tr.setNodeMarkup(pos, void 0, {
      ...node.attrs,
      layoutParagraph: { ...node.attrs.layoutParagraph || {}, verticalAlign: align }
    });
  }
  editor.view.dispatch(tr.scrollIntoView());
  editor.view.focus();
  return "applied";
}
function isFreeLayoutVerticalAlign(editor, align) {
  const selected = selectedLayoutParagraphs(editor);
  return !!(selected == null ? void 0 : selected.paragraphs.length) && selected.paragraphs.every(({ node }) => {
    var _a;
    return selected.images.has(node.attrs._key) && (((_a = node.attrs.layoutParagraph) == null ? void 0 : _a.verticalAlign) || "top") === align;
  });
}
function insertEmptyContainer(toolbar, selection) {
  if (!toolbar.ready || !toolbar.restoreSelection(selection) || !toolbar.editor) {
    toolbar.releaseSelection(selection);
    return false;
  }
  if (isSelectionInFreeLayout(toolbar.editor)) {
    toolbar.releaseSelection(selection);
    return false;
  }
  const editor = toolbar.editor;
  toolbar.releaseSelection(selection);
  if (!editor.state.selection.$from.sameParent(editor.state.selection.$to))
    return false;
  const type = editor.schema.nodes.freeLayoutContainer;
  if (!type)
    return false;
  const key = createLayoutKey();
  const container = type.create({ _key: key, _version: 1 }, editor.schema.nodes.paragraph.create({ _key: createLayoutKey() }));
  const tr = closeHistory(editor.state.tr).replaceSelectionWith(container);
  let position;
  tr.doc.descendants((node, pos) => {
    if (node.type === type && node.attrs._key === key)
      position = pos;
  });
  if (position === void 0)
    return false;
  tr.setSelection(TextSelection.near(tr.doc.resolve(position + 2)));
  editor.view.dispatch(tr.scrollIntoView());
  editor.view.focus();
  return true;
}
function wrapSelectedParagraphs(toolbar, selection) {
  if (!toolbar.ready || !toolbar.restoreSelection(selection) || !toolbar.editor) {
    toolbar.releaseSelection(selection);
    return false;
  }
  toolbar.releaseSelection(selection);
  const editor = toolbar.editor;
  const { $from, $to, empty } = editor.state.selection;
  if (empty || isSelectionInFreeLayout(editor) || $from.depth !== $to.depth || $from.depth < 1 || $from.node($from.depth - 1) !== $to.node($to.depth - 1))
    return false;
  const from = $from.before();
  const endAtNextBlockStart = $to.parentOffset === 0 && $to.pos > $from.pos;
  const to = endAtNextBlockStart ? $to.before() : $to.after();
  if (to <= from)
    return false;
  const content = editor.state.doc.slice(from, to).content;
  let valid = true;
  content.forEach((node2) => {
    if (!["paragraph", "heading"].includes(node2.type.name))
      valid = false;
  });
  if (!valid)
    return false;
  const node = editor.schema.nodes.freeLayoutContainer.create({ _key: createLayoutKey(), _version: 1 }, content);
  const tr = closeHistory(editor.state.tr).replaceWith(from, to, node);
  tr.setSelection(TextSelection.near(tr.doc.resolve(from + 2)));
  editor.view.dispatch(tr);
  editor.view.focus();
  return true;
}
function appendImageAtParagraph(editor, tr, pos, select = false) {
  if (!editor.isEditable || !editor.schema.nodes.image)
    return false;
  const paragraph = tr.doc.nodeAt(pos), $pos = tr.doc.resolve(pos);
  if (!paragraph || !["paragraph", "heading"].includes(paragraph.type.name) || $pos.parent.type.name !== "freeLayoutContainer")
    return false;
  const anchorKey = paragraph.attrs._key;
  const layout = freeLayoutKey.getState(editor.state);
  const anchor = layout == null ? void 0 : layout.paragraphs.find((p2) => p2.pos === pos);
  const anchorTop = (anchor == null ? void 0 : anchor.anchorTop) ?? (anchor == null ? void 0 : anchor.top) ?? 0;
  const keys = /* @__PURE__ */ new Set();
  $pos.parent.forEach((child) => {
    if (child.type.name === "freeLayoutImage")
      keys.add(child.attrs._key);
  });
  const bottom = Math.max(0, ...(layout == null ? void 0 : layout.images.filter((image2) => keys.has(image2.key)).map((image2) => image2.bottom)) || []);
  const image = editor.schema.nodes.image.create({ _key: createLayoutKey(), src: "", status: "success", width: "100%", height: "auto", display: "block" });
  const wrapper = editor.schema.nodes.freeLayoutImage.create({ _key: createLayoutKey(), _version: 1, anchorKey, placement: { xRatio: 0.7, offsetY: Math.max(0, bottom - anchorTop) }, size: { widthRatio: 0.3, aspectRatio: 1.5 } }, image);
  const at = pos + paragraph.nodeSize;
  closeHistory(tr).insert(at, wrapper);
  if (select)
    tr.setSelection(NodeSelection.create(tr.doc, at + 1));
  return true;
}
function unwrapLayoutContainer(editor, pos, expectedKey) {
  if (editor.isDestroyed || !editor.isEditable)
    return false;
  const container = editor.state.doc.nodeAt(pos);
  if ((container == null ? void 0 : container.type.name) !== "freeLayoutContainer" || container.attrs._key !== expectedKey)
    return false;
  const paragraph = editor.schema.nodes.paragraph;
  const content = [];
  container.forEach((child) => {
    if (child.type.name === "freeLayoutImage") {
      if (child.content.size)
        content.push(paragraph.create({ _key: createLayoutKey() }, child.content));
    } else
      content.push(child);
  });
  if (!content.length)
    content.push(paragraph.create({ _key: createLayoutKey() }));
  const tr = closeHistory(editor.state.tr).replaceWith(pos, pos + container.nodeSize, content);
  tr.setSelection(TextSelection.near(tr.doc.resolve(Math.min(pos + 1, tr.doc.content.size))));
  editor.view.dispatch(tr.scrollIntoView());
  editor.view.focus();
  return true;
}
function createParagraphControls(editor, root, getPos) {
  const holder = document.createElement("span");
  holder.className = "wxe-paragraph-controls";
  const button = document.createElement("button");
  button.type = "button";
  button.textContent = "段落排版";
  button.className = "wxe-layout-unwrap-region";
  holder.append(button);
  const panel = document.createElement("div");
  panel.className = "wxe-paragraph-panel";
  panel.hidden = true;
  holder.append(panel);
  const choose = document.createElement("select");
  choose.setAttribute("aria-label", "排版段落");
  panel.append(choose);
  const inputs = /* @__PURE__ */ new Map();
  for (const [key, label, max] of [["spaceBefore", "段前间距（px）", "1000"], ["leftIndent", "左缩进（%）", "90"]]) {
    const row = document.createElement("label");
    row.textContent = label;
    const input = document.createElement("input");
    input.type = "number";
    input.min = "0";
    input.max = max;
    input.step = "1";
    input.setAttribute("aria-label", label);
    row.append(input);
    panel.append(row);
    inputs.set(key, input);
  }
  const apply = document.createElement("button");
  apply.type = "button";
  apply.textContent = "应用段落排版";
  panel.append(apply);
  const error = document.createElement("span");
  error.setAttribute("role", "status");
  panel.append(error);
  const target = () => {
    const pos = getPos();
    if (typeof pos !== "number")
      return;
    const container = editor.state.doc.nodeAt(pos);
    let found;
    container == null ? void 0 : container.forEach((node, offset) => {
      if (["paragraph", "heading"].includes(node.type.name) && node.attrs._key === choose.value)
        found = { pos: pos + 1 + offset, attrs: node.attrs };
    });
    return found;
  };
  const fill = () => {
    var _a;
    const settings = paragraphLayoutSettings((_a = target()) == null ? void 0 : _a.attrs.layoutParagraph);
    inputs.get("spaceBefore").value = String(settings.spaceBefore);
    inputs.get("leftIndent").value = String(Math.round(settings.leftIndent * 1e4) / 100);
  };
  holder.addEventListener("mousedown", (event) => {
    if (event.target.closest("button"))
      event.preventDefault();
  });
  button.addEventListener("click", () => {
    if (!editor.isEditable)
      return;
    panel.hidden = !panel.hidden;
    button.setAttribute("aria-expanded", String(!panel.hidden));
    if (panel.hidden)
      return;
    const pos = getPos();
    if (typeof pos !== "number")
      return;
    const container = editor.state.doc.nodeAt(pos), selection = editor.state.selection;
    choose.replaceChildren();
    let selected = "";
    container == null ? void 0 : container.forEach((node, offset) => {
      if (!["paragraph", "heading"].includes(node.type.name))
        return;
      const option = document.createElement("option");
      option.value = node.attrs._key;
      option.textContent = node.textContent.slice(0, 28) || "空段落";
      choose.append(option);
      if (selection.from >= pos + 1 + offset && selection.from < pos + 1 + offset + node.nodeSize)
        selected = node.attrs._key;
    });
    if (selected)
      choose.value = selected;
    fill();
    error.textContent = "";
  });
  choose.addEventListener("change", fill);
  apply.addEventListener("click", () => {
    if (!editor.isEditable)
      return;
    const selected = target();
    if (!selected)
      return;
    if ([...inputs.values()].some((input) => input.value === "" || !input.checkValidity())) {
      error.textContent = "请输入范围内的有效数值";
      return;
    }
    const layoutParagraph = { ...selected.attrs.layoutParagraph || {}, spaceBefore: Number(inputs.get("spaceBefore").value), leftIndent: Number(inputs.get("leftIndent").value) / 100 };
    editor.view.dispatch(closeHistory(editor.state.tr).setNodeMarkup(selected.pos, void 0, { ...selected.attrs, layoutParagraph }));
    panel.hidden = true;
    button.setAttribute("aria-expanded", "false");
    editor.view.focus();
  });
  panel.addEventListener("keydown", (event) => {
    if (event.key === "Escape") {
      event.preventDefault();
      panel.hidden = true;
      button.focus();
    }
  });
  return holder;
}
function createLayoutContainerView({ editor, node, getPos }) {
  const dom = document.createElement("section");
  dom.className = "wxe-free-layout-container wxe-layout-editor-region";
  dom.dataset.freeLayoutContainer = node.attrs._key;
  const contentDOM = document.createElement("div");
  contentDOM.className = "wxe-layout-body";
  const chrome = document.createElement("div");
  chrome.className = "wxe-layout-region-bar";
  chrome.contentEditable = "false";
  const label = document.createElement("span");
  label.textContent = "图文区域";
  const actions = document.createElement("span");
  actions.className = "wxe-layout-region-actions";
  const unwrap = document.createElement("button");
  unwrap.type = "button";
  unwrap.className = "wxe-layout-unwrap-region";
  unwrap.dataset.layoutUnwrapRegion = "";
  unwrap.textContent = "解除布局";
  unwrap.title = "保留正文和图片，转换为普通内容";
  unwrap.setAttribute("aria-label", "解除自由布局并保留内容");
  unwrap.addEventListener("mousedown", (event) => event.preventDefault());
  unwrap.addEventListener("click", () => {
    const pos = getPos();
    if (typeof pos === "number")
      unwrapLayoutContainer(editor, pos, node.attrs._key);
  });
  const remove = document.createElement("button");
  remove.type = "button";
  remove.className = "wxe-layout-delete-region";
  remove.dataset.layoutDeleteRegion = "";
  remove.textContent = "删除区域";
  remove.title = "删除图文区域及其中的内容";
  remove.setAttribute("aria-label", "删除图文区域");
  remove.addEventListener("mousedown", (event) => event.preventDefault());
  remove.addEventListener("click", () => {
    if (editor.isDestroyed || !editor.isEditable)
      return;
    const pos = getPos();
    if (typeof pos !== "number")
      return;
    const current = editor.state.doc.nodeAt(pos);
    if ((current == null ? void 0 : current.type) !== node.type || current.attrs._key !== node.attrs._key)
      return;
    const tr = closeHistory(editor.state.tr).delete(pos, pos + current.nodeSize);
    tr.setSelection(Selection.near(tr.doc.resolve(Math.min(pos, tr.doc.content.size))));
    editor.view.dispatch(tr.scrollIntoView());
    editor.view.focus();
  });
  const picker = document.createElement("select");
  picker.className = "wxe-layout-image-picker";
  picker.setAttribute("aria-label", "选择图片");
  picker.addEventListener("change", () => {
    var _a;
    const pos = getPos();
    if (typeof pos !== "number" || !editor.isEditable)
      return;
    const current = editor.state.doc.nodeAt(pos);
    let target;
    current == null ? void 0 : current.forEach((image, offset) => {
      if (image.type.name === "freeLayoutImage" && image.attrs._key === picker.value)
        target = pos + 1 + offset;
    });
    if (target !== void 0) {
      editor.commands.setNodeSelection(target);
      (_a = editor.view.nodeDOM(target)) == null ? void 0 : _a.focus();
    }
    picker.value = "";
  });
  actions.append(picker, createParagraphControls(editor, dom, () => {
    const pos = getPos();
    return typeof pos === "number" ? pos : void 0;
  }), unwrap, remove);
  chrome.append(label, actions);
  const hint = document.createElement("span");
  hint.className = "wxe-layout-empty-hint";
  hint.contentEditable = "false";
  hint.textContent = "输入或粘贴正文，使用工具栏插入图片";
  dom.append(chrome, contentDOM, hint);
  const sync = () => {
    var _a;
    picker.replaceChildren();
    const placeholder = document.createElement("option");
    placeholder.value = "";
    placeholder.textContent = "选择图片";
    picker.append(placeholder);
    let count = 0;
    const labels = { "in-front": "文字上方", behind: "文字下方", tight: "紧密型", "top-bottom": "上下型", "rectangular-both": "四周型" };
    node.forEach((image) => {
      var _a2;
      if (image.type.name !== "freeLayoutImage")
        return;
      const option = document.createElement("option");
      option.value = image.attrs._key;
      option.textContent = `图片 ${++count} · ${labels[(_a2 = image.attrs.wrap) == null ? void 0 : _a2.mode] || "四周型"}`;
      picker.append(option);
    });
    picker.hidden = count === 0;
    picker.disabled = !editor.isEditable;
    hint.hidden = node.childCount !== 1 || ((_a = node.firstChild) == null ? void 0 : _a.type.name) !== "paragraph" || !!node.firstChild.content.size;
    chrome.hidden = !editor.isEditable;
    unwrap.disabled = !editor.isEditable;
    remove.disabled = !editor.isEditable;
  };
  sync();
  return {
    dom,
    contentDOM,
    update(next) {
      if (next.type !== node.type)
        return false;
      node = next;
      dom.dataset.freeLayoutContainer = node.attrs._key;
      sync();
      return true;
    },
    stopEvent: (event) => chrome.contains(event.target),
    ignoreMutation: (mutation) => mutation.type !== "selection" && !contentDOM.contains(mutation.target)
  };
}
const invalid = (value) => inspectFreeLayout(value).find((issue) => issue.severity === "error");
const preserve = (value, _code, _message) => ({ type: "unsupportedBlock", attrs: { portableType: value._type, rawValue: value } });
const transformers = [
  {
    portableType: "freeLayoutContainer",
    tiptapType: "freeLayoutContainer",
    kind: "node",
    keyed: true,
    toTiptap: (value, context) => {
      const issue = invalid(value);
      if (issue)
        return preserve(value, issue.code, issue.message);
      const content = context.convertChildren(value.content, "block");
      if (!content.some((node) => ["paragraph", "heading"].includes(node.type || "")))
        content.push({ type: "paragraph", attrs: { _key: context.createKey() } });
      return { type: "freeLayoutContainer", attrs: { _key: value._key, _version: 1, source: { ...value, content: void 0 } }, content };
    },
    toPortableText: (node, context) => {
      var _a, _b, _c;
      return { ...(_a = node.attrs) == null ? void 0 : _a.source, _type: "freeLayoutContainer", _key: (_b = node.attrs) == null ? void 0 : _b._key, _version: (_c = node.attrs) == null ? void 0 : _c._version, content: context.convertChildren(node.content || [], "block") };
    }
  },
  {
    portableType: "freeLayoutImage",
    tiptapType: "freeLayoutImage",
    kind: "node",
    keyed: true,
    toTiptap: (value, context) => {
      var _a;
      const issue = invalid(value);
      if (issue)
        return preserve(value, issue.code, issue.message);
      if (((_a = context.hasNodeType) == null ? void 0 : _a.call(context, "image")) === false)
        return preserve(value);
      return { type: "freeLayoutImage", attrs: {
        source: { ...value },
        _key: value._key,
        _version: value._version,
        anchorKey: value.anchorKey,
        placement: value.placement,
        size: value.size,
        wrap: value.wrap
      }, content: context.convertChildren(value.content, "inline") };
    },
    toPortableText: (node, context) => {
      var _a, _b, _c, _d;
      const { source, ...attrs } = node.attrs || {};
      const isImage = (value) => !!value && typeof value === "object" && value._type === "image";
      let content = context.convertChildren(node.content || [], "inline");
      if (!content.some(isImage) && ((_b = (_a = node.content) == null ? void 0 : _a[0]) == null ? void 0 : _b.type) === "image") {
        const image = node.content[0];
        const original = (_c = source == null ? void 0 : source.content) == null ? void 0 : _c[0];
        const src = (original == null ? void 0 : original.src) && !String(original.src).startsWith("blob:") ? original.src : null;
        const stable = { ...image, attrs: { ...image.attrs, src, asset: (original == null ? void 0 : original.asset) ?? null, status: "success" } };
        content = context.convertChildren([stable], "inline");
      }
      if (isImage(content[0]) && ((_d = source == null ? void 0 : source.content) == null ? void 0 : _d[0]))
        content[0] = { ...source.content[0], ...content[0] };
      return { ...source, ...attrs, _type: "freeLayoutImage", content };
    }
  }
];
for (const transformer of transformers)
  registerTransformer(transformer.portableType, transformer);
const isAnchor = (node) => ["paragraph", "heading"].includes(node.type.name);
function children(container, pos) {
  const values = [];
  container.forEach((node, offset) => values.push({ node, pos: pos + 1 + offset }));
  return values;
}
const FreeLayoutStructure = Extension.create({
  name: "freeLayoutStructure",
  addProseMirrorPlugins() {
    return [new Plugin({
      key: new PluginKey("freeLayoutStructure"),
      filterTransaction(tr) {
        if (!tr.docChanged)
          return true;
        let valid = true;
        tr.doc.descendants((node) => {
          var _a;
          if (node.type.name === "freeLayoutImage" && (node.childCount > 1 || node.childCount === 1 && ((_a = node.firstChild) == null ? void 0 : _a.type.name) !== "image"))
            valid = false;
        });
        return valid;
      },
      appendTransaction(transactions, oldState, newState) {
        if (!transactions.some((tr2) => tr2.docChanged))
          return;
        const tr = newState.tr;
        const map = new Mapping();
        transactions.forEach((transaction) => map.appendMapping(transaction.mapping));
        const previous = /* @__PURE__ */ new Map();
        oldState.doc.descendants((node, pos) => {
          if (node.type.name === "freeLayoutContainer")
            previous.set(node.attrs._key, { node, pos });
        });
        const oldLayout = freeLayoutKey.getState(oldState);
        const containers = [];
        newState.doc.descendants((node, pos) => {
          if (node.type.name === "freeLayoutContainer")
            containers.push({ node, pos });
        });
        for (const container of containers.reverse()) {
          const entries = children(container.node, container.pos);
          const anchors = entries.filter((entry) => isAnchor(entry.node));
          if (!anchors.length) {
            const paragraph = newState.schema.nodes.paragraph.create({ _key: createLayoutKey() });
            const pos = container.pos + container.node.nodeSize - 1;
            tr.insert(pos, paragraph);
            anchors.push({ node: paragraph, pos });
          }
          const before = previous.get(container.node.attrs._key);
          const oldEntries = before ? children(before.node, before.pos) : [];
          for (const image of entries.filter((entry) => entry.node.type.name === "freeLayoutImage").reverse()) {
            if (!image.node.childCount) {
              tr.delete(image.pos, image.pos + image.node.nodeSize);
              continue;
            }
            if (anchors.some((anchor) => anchor.node.attrs._key === image.node.attrs.anchorKey))
              continue;
            const oldImage = oldEntries.find((entry) => entry.node.attrs._key === image.node.attrs._key && entry.node.type.name === "freeLayoutImage");
            const oldAnchor = oldEntries.find((entry) => entry.node.attrs._key === (oldImage == null ? void 0 : oldImage.node.attrs.anchorKey) && isAnchor(entry.node));
            if (!oldImage || !oldAnchor)
              continue;
            if (anchors.some((anchor) => anchor.node.attrs._key === oldAnchor.node.attrs._key))
              continue;
            const mappedResult = map.mapResult(oldAnchor.pos + 1, 1);
            const mapped = mappedResult.pos;
            const merged = !mappedResult.deletedAcross && anchors.find((anchor) => mapped > anchor.pos && mapped < anchor.pos + anchor.node.nodeSize);
            const target = merged || anchors.find((anchor) => anchor.pos >= mapped) || anchors.at(-1);
            let offsetY = image.node.attrs.placement.offsetY;
            if (merged) {
              const oldTarget = oldEntries.find((entry) => entry.node.attrs._key === target.node.attrs._key);
              const anchorLayout = oldLayout == null ? void 0 : oldLayout.paragraphs.find((p2) => p2.pos === oldAnchor.pos);
              const targetLayout = oldLayout == null ? void 0 : oldLayout.paragraphs.find((p2) => p2.pos === (oldTarget == null ? void 0 : oldTarget.pos));
              if (anchorLayout && targetLayout)
                offsetY = Math.max(0, offsetY + anchorLayout.top - targetLayout.top);
            }
            tr.setNodeMarkup(image.pos, void 0, { ...image.node.attrs, anchorKey: target.node.attrs._key, placement: { ...image.node.attrs.placement, offsetY } });
          }
        }
        return tr.docChanged ? tr : void 0;
      }
    })];
  }
});
const FreeLayoutImageInsertion = Extension.create({
  name: "freeLayoutImageInsertion",
  addOptions: () => ({ isEnabled: () => false }),
  addCommands() {
    return {
      insertImagePlaceholder: () => ({ editor, tr, dispatch }) => {
        if (!this.options.isEnabled())
          return false;
        const { $from, $to } = tr.selection;
        if (!$from.sameParent($to))
          return false;
        let paragraphPos;
        if ($from.depth >= 2 && $from.node($from.depth - 1).type.name === "freeLayoutContainer") {
          if (["paragraph", "heading"].includes($from.parent.type.name))
            paragraphPos = $from.before();
          else if ($from.parent.type.name === "freeLayoutImage") {
            const containerPos = $from.before($from.depth - 1);
            $from.node($from.depth - 1).forEach((node, offset) => {
              if (["paragraph", "heading"].includes(node.type.name) && node.attrs._key === $from.parent.attrs.anchorKey)
                paragraphPos = containerPos + 1 + offset;
            });
          }
        }
        if (paragraphPos === void 0 || !editor.isEditable || !editor.schema.nodes.image)
          return false;
        if (dispatch) {
          if (!appendImageAtParagraph(editor, tr, paragraphPos, true))
            return false;
          tr.scrollIntoView();
          editor.view.focus();
        }
        return true;
      }
    };
  }
});
const FreeLayoutContainerNode = Node.create({
  addNodeView: () => createLayoutContainerView,
  name: "freeLayoutContainer",
  group: "block",
  content: "block+",
  isolating: true,
  addAttributes: () => ({ _key: { default: null }, _version: { default: 1 }, source: { default: null, rendered: false } }),
  parseHTML: () => [{ tag: "section[data-free-layout-container]", getAttrs: (element) => ({ _key: element.getAttribute("data-free-layout-container"), _version: 1 }) }],
  renderHTML: ({ node }) => ["section", { "data-free-layout-container": node.attrs._key, class: "wxe-free-layout-container" }, 0]
});
const FreeLayoutImageNode = Node.create({
  addNodeView: () => createLayoutImageView,
  name: "freeLayoutImage",
  group: "block",
  content: "inline*",
  isolating: true,
  addAttributes: () => ({
    source: { default: null, rendered: false },
    _key: { default: null },
    _version: { default: 1 },
    anchorKey: { default: null },
    placement: { default: { xRatio: 0.35, offsetY: 36 } },
    size: { default: { widthRatio: 0.3, aspectRatio: 1.5 } },
    wrap: { default: { mode: "rectangular-both", margin: { top: 12, right: 16, bottom: 12, left: 16 } } }
  }),
  parseHTML: () => [{ tag: "div[data-free-layout-image]", getAttrs: (element) => {
    try {
      const attrs = JSON.parse(element.getAttribute("data-layout-attrs") || "null");
      if (!attrs || inspectFreeLayout({ ...attrs, _type: "freeLayoutImage", content: [{ _type: "image" }] }).some((issue) => issue.severity === "error"))
        return false;
      return attrs;
    } catch {
      return false;
    }
  } }],
  renderHTML: ({ node }) => {
    const { source, ...attrs } = node.attrs;
    return ["div", { "data-free-layout-image": node.attrs._key, "data-layout-attrs": JSON.stringify(attrs), class: "wxe-free-layout-image" }, 0];
  }
});
const BusinessExtensions = /* @__PURE__ */ Object.freeze(/* @__PURE__ */ Object.defineProperty({
  __proto__: null,
  AudioBlock,
  Blank,
  Column,
  Columns,
  ContentOptionBlock,
  DropdownBlank,
  FlowChart,
  FlowChartStep,
  FreeLayoutContainerNode,
  FreeLayoutExtension,
  FreeLayoutImageInsertion,
  FreeLayoutImageNode,
  FreeLayoutStructure,
  ImageBlock,
  InsertSquare,
  LatexFormula,
  NormalBlank,
  ParagraphMarker,
  ParagraphNumber,
  QuestionSequence,
  TableExtensions,
  VideoBlock,
  WordBlank,
  assignContentOptionLanes,
  contentOptionLineStyle,
  contentOptionLinesStyle,
  contentOptionMarkStyle,
  contentOptionTagStyle,
  createDefaultContentOptionStyles,
  editorHasDropdownBlank,
  findContentOptionRightRanges,
  getContentOptionGroups: getContentOptionGroups$1,
  getContentOptionInlineText,
  getContentOptionPalette,
  hasDropdownBlankNode,
  isContentOptionRightRange,
  normalizeContentOptionBlock
}, Symbol.toStringTag, { value: "Module" }));
function generateId() {
  return Math.random().toString(36).substring(2, 10);
}
const KEYED_NODE_TYPES = ["paragraph", "heading", "blockquote", "listItem", "image", "audio", "video", "columns", "column", "latexFormula", "flowChart", "flowChartStep", "freeLayoutContainer", "freeLayoutImage", "table", "tableRow", "tableCell", "tableHeader"];
function getChangedRanges(transactions, docSize) {
  const ranges = [];
  transactions.forEach((transaction) => {
    if (!transaction.docChanged)
      return;
    transaction.mapping.maps.forEach((map) => {
      map.forEach((_oldStart, _oldEnd, newStart, newEnd) => {
        const from = Math.max(0, Math.min(newStart, newEnd) - 1);
        const to = Math.min(docSize, Math.max(newStart, newEnd) + 1);
        if (to >= from)
          ranges.push({ from, to });
      });
    });
  });
  if (ranges.length <= 1)
    return ranges;
  return ranges.sort((a, b) => a.from - b.from || a.to - b.to).reduce((merged, range) => {
    const previous = merged[merged.length - 1];
    if (previous && range.from <= previous.to + 1) {
      previous.to = Math.max(previous.to, range.to);
    } else {
      merged.push({ ...range });
    }
    return merged;
  }, []);
}
const PortableTextKeyExtension = Extension.create({
  name: "portableTextKey",
  addOptions() {
    return { types: KEYED_NODE_TYPES, getAdditionalTypes: void 0, getPluginHost: void 0 };
  },
  addGlobalAttributes() {
    var _a, _b;
    const keyedTypes = [.../* @__PURE__ */ new Set([
      ...this.options.types,
      ...((_b = (_a = this.options).getAdditionalTypes) == null ? void 0 : _b.call(_a)) || []
    ])];
    return [
      {
        // 声明哪些节点类型需要自动带上 _key 属性
        types: keyedTypes,
        attributes: {
          _key: { default: null, keepOnSplit: false }
        }
      }
    ];
  },
  addProseMirrorPlugins() {
    const rejected = /* @__PURE__ */ new WeakSet();
    let activeView = null;
    return [
      new Plugin({
        key: new PluginKey("portableTextKeyAssigner"),
        view: (view) => {
          activeView = view;
          return {
            destroy: () => {
              if (activeView === view)
                activeView = null;
            }
          };
        },
        props: {
          // 粘贴得到的是新内容，不能继续复用来源节点的定位 key 或业务 id。
          transformPasted: (slice2, view) => {
            rejected.delete(view);
            return regeneratePastedSliceIdentities(slice2, view.state.doc, (content, mappings) => {
              var _a, _b;
              const builtIn = repairFreeLayoutPaste(content, { mappings, editor: this.editor });
              const result = builtIn && repairPluginPastedReferences((_b = (_a = this.options).getPluginHost) == null ? void 0 : _b.call(_a), builtIn, mappings, this.editor);
              if (result === null)
                rejected.add(view);
              return result;
            });
          },
          handlePaste: (view, event) => {
            if (!rejected.delete(view))
              return false;
            event.preventDefault();
            return true;
          },
          handleDrop: (view, event) => {
            if (!rejected.delete(view))
              return false;
            event.preventDefault();
            return true;
          }
        },
        // appendTransaction 会在文档变更后立即触发
        appendTransaction: (transactions, oldState, newState) => {
          var _a, _b;
          if (!transactions.some((tr2) => tr2.docChanged))
            return;
          if (activeView == null ? void 0 : activeView.composing)
            return;
          const changedRanges = getChangedRanges(transactions, newState.doc.content.size);
          if (!changedRanges.length)
            return;
          let tr = newState.tr;
          let modified = false;
          const keyedTypes = /* @__PURE__ */ new Set([
            ...this.options.types,
            ...((_b = (_a = this.options).getAdditionalTypes) == null ? void 0 : _b.call(_a)) || []
          ]);
          const seenKeys = /* @__PURE__ */ new Set();
          newState.doc.descendants((node, pos) => {
            var _a2;
            if (!keyedTypes.has(node.type.name))
              return true;
            if (!node.type.validContent(node.content))
              return true;
            let key = typeof ((_a2 = node.attrs) == null ? void 0 : _a2._key) === "string" ? node.attrs._key : "";
            if (!key || seenKeys.has(key)) {
              do
                key = generateId();
              while (seenKeys.has(key));
              tr.setNodeMarkup(pos, void 0, { ...node.attrs, _key: key });
              modified = true;
            }
            seenKeys.add(key);
            return true;
          });
          if (modified)
            return tr;
        }
      })
    ];
  }
});
function getDefaultExtensions(options) {
  const extensions = [
    PortableTextKeyExtension.configure({
      types: [.../* @__PURE__ */ new Set([...KEYED_NODE_TYPES, ...options.keyedTypes || []])],
      getAdditionalTypes: options.getKeyedTypes,
      getPluginHost: options.getPluginHost
    }),
    // 必选：自动 Key 插件
    // StarterKit 是 Tiptap 的全家桶，包含段落、列表、加粗、斜体等
    StarterKit.configure({
      // 这些基础 schema 需要始终存在，避免旧数据回显时因为缺节点/mark 被 Tiptap 清空。
      codeBlock: {},
      bold: {},
      italic: {},
      strike: {},
      orderedList: {},
      bulletList: {}
    }),
    Underline,
    // 下划线（StarterKit 不自带，需单独引入）
    TextStyle,
    Color,
    Highlight.configure({ multicolor: true }),
    Link.configure({
      openOnClick: false,
      HTMLAttributes: { class: "text-blue-600 underline cursor-pointer" }
    }),
    Placeholder.configure({
      placeholder: (options == null ? void 0 : options.placeholder) || "开始输入...",
      emptyEditorClass: "is-editor-empty"
    }),
    // 对齐插件：支持居中、居右等排版
    TextAlign.configure({ types: ["paragraph", "heading", "blockquote"] }),
    // 垂直对齐插件
    VerticalAlign,
    // 编辑器内部结构化复制粘贴：优先用 Portable Text 保留表格结构
    PortableTextClipboard.configure({
      enabledTools: options.enabledTools,
      getPluginHost: options.getPluginHost
    }),
    // Markdown/纯文本粘贴兼容：公式、图片、列表等在粘贴时转换为协议结构
    MarkdownPaste.configure({
      enabledTools: options.enabledTools,
      uploadHandler: options.uploadHandler ?? null,
      uploadApi: options.uploadApi ?? null,
      uploadPath: options.uploadPath ?? null,
      getPluginHost: options.getPluginHost
    }),
    // 🚀 将高亮改为基础插件，不参与过滤，防止 Schema 报错
    QuestionHighlight,
    ...UnsupportedContentExtensions,
    // 分栏插件（作为基础结构插件）
    Columns,
    Column,
    // 任务插件
    TaskItem.configure({ nested: true })
  ];
  const rawExts = Object.values(BusinessExtensions);
  const businessExts = [];
  for (const ext of rawExts) {
    if (Array.isArray(ext)) {
      businessExts.push(...ext);
      continue;
    }
    const extName = ext.name;
    if (extName === "columns" || extName === "column" || extName === "questionHighlight")
      continue;
    if (extName === "dropdownBlank") {
      businessExts.push(ext.configure({
        getDropdownBlanks: options.getDropdownBlanks,
        onDropdownBlankClick: options.onDropdownBlankClick
      }));
      continue;
    }
    if (extName === "normalBlank") {
      businessExts.push(ext.configure({
        onNormalBlankClick: options.onNormalBlankClick,
        getNormalBlankStartIndex: options.getNormalBlankStartIndex,
        getNormalBlankSequenceRevision: options.getNormalBlankSequenceRevision
      }));
      continue;
    }
    if (extName === "freeLayoutImageInsertion") {
      businessExts.push(ext.configure({ isEnabled: () => {
        var _a;
        return (((_a = options.getEnabledTools) == null ? void 0 : _a.call(options)) || options.enabledTools).includes("freeLayout");
      } }));
      continue;
    }
    if (extName === "flowChart") {
      businessExts.push(ext.configure({
        getNormalBlankStartIndex: options.getNormalBlankStartIndex,
        getNormalBlankSequenceRevision: options.getNormalBlankSequenceRevision
      }));
      continue;
    }
    if (extName === "questionSequence") {
      businessExts.push(ext.configure({
        questionSequenceLimit: options.questionSequenceLimit,
        getQuestionSequenceCount: options.getQuestionSequenceCount,
        getQuestionSequenceCounts: options.getQuestionSequenceCounts
      }));
      continue;
    }
    if (extName === "image" || extName === "audio" || extName === "video") {
      const uploadPath = extName === "audio" ? options.audioUploadPath ?? options.uploadPath ?? null : extName === "video" ? options.videoUploadPath ?? options.uploadPath ?? null : options.uploadPath ?? null;
      businessExts.push(ext.configure({
        uploadHandler: options.uploadHandler ?? null,
        uploadApi: options.uploadApi ?? null,
        uploadPath
      }));
      continue;
    }
    businessExts.push(ext);
  }
  return [...extensions, ...businessExts];
}
function resolveMarkerHost(options = {}) {
  return options.host || createPluginHostSync([createCorePlugin(), ...options.plugins || []]);
}
function applyPluginMarkerExtractors(result, value, source, options = {}, editor) {
  const host = resolveMarkerHost(options);
  const pluginMarkers = [];
  host.markerExtractors.forEach(({ pluginId, extractor }) => {
    try {
      const extracted = extractor(value, {
        source,
        editor,
        getPluginApi: (id) => host.getPluginApi(id)
      });
      const values = Array.isArray(extracted) ? extracted : extracted == null ? [] : [extracted];
      values.forEach((entry) => {
        if (entry && typeof entry === "object" && !Array.isArray(entry)) {
          const categoryEntries = Object.entries(entry).filter(
            ([key, categoryValue]) => Array.isArray(categoryValue) && Array.isArray(result[key])
          );
          if (categoryEntries.length) {
            categoryEntries.forEach(([key, categoryValue]) => result[key].push(...categoryValue));
            return;
          }
        }
        pluginMarkers.push(
          entry && typeof entry === "object" ? { pluginId, ...entry } : { pluginId, value: entry }
        );
      });
    } catch (cause) {
      host.report({
        pluginId,
        phase: "runtime",
        code: "PLUGIN_MARKER_EXTRACT_FAILED",
        fatal: false,
        message: `插件 ${pluginId} marker 提取失败`,
        cause
      });
    }
  });
  if (pluginMarkers.length)
    result.pluginMarkers = pluginMarkers;
  return result;
}
const MARKER_NODE_TYPES = /* @__PURE__ */ new Set([
  "blank",
  "insertSquare",
  "paragraphMarker",
  "wordBlank",
  "dropdownBlank",
  "normalBlank",
  "contentOptionBlock"
]);
const MARKER_MARK_TYPES = /* @__PURE__ */ new Set([
  "questionHighlight",
  "contentOptionBlock"
]);
const extractAllMarkers = (editor, options = {}) => {
  if (!editor)
    return {
      highlights: [],
      markers: [],
      squares: [],
      blanks: [],
      wordBlanks: [],
      dropdownBlanks: [],
      normalBlanks: [],
      imageBlanks: [],
      contentOptions: []
    };
  const result = {
    highlights: [],
    // 对应 questionHighlight (Mark)
    markers: [],
    // 对应 paragraphMarker (Node)
    squares: [],
    // 对应 insertSquare (Node)
    blanks: [],
    // 对应 blank (Node)
    wordBlanks: [],
    // 对应 wordBlank (Node)
    dropdownBlanks: [],
    // 对应 dropdownBlank (Node)
    normalBlanks: [],
    // 对应 normalBlank (Node)
    imageBlanks: [],
    // 对应 image 节点上的图片挖空区域
    contentOptions: []
    // 对应 contentOptionBlock (Mark)
  };
  const highlightMap = /* @__PURE__ */ new Map();
  const contentOptionMap = /* @__PURE__ */ new Map();
  const host = resolveMarkerHost(options);
  editor.state.doc.descendants((node) => {
    var _a, _b, _c;
    if (node.type.name === "flowChart" && ((_a = node.attrs) == null ? void 0 : _a.chart)) {
      getFlowChartBlanks(node.attrs.chart).forEach((blank) => {
        result.normalBlanks.push({ ...blank, source: "flowChart" });
      });
    }
    if (node.type.name === "image" && Array.isArray((_b = node.attrs) == null ? void 0 : _b.blanks)) {
      normalizeImageBlankRegions(node.attrs.blanks).forEach((blank) => {
        var _a2, _b2, _c2;
        result.imageBlanks.push({
          ...blank,
          source: "image",
          imageKey: ((_a2 = node.attrs) == null ? void 0 : _a2._key) || "",
          imageSrc: ((_b2 = node.attrs) == null ? void 0 : _b2.src) || "",
          imageCaption: ((_c2 = node.attrs) == null ? void 0 : _c2.caption) || ""
        });
      });
    }
    if (MARKER_NODE_TYPES.has(node.type.name)) {
      const nodeJson = ((_c = node.toJSON) == null ? void 0 : _c.call(node)) ?? node;
      const data = tiptapNodeToPortableTextValue(nodeJson, "inline", { host });
      if (!data)
        return;
      if (data._type === "blank")
        result.blanks.push(data);
      else if (data._type === "insertSquare")
        result.squares.push(data);
      else if (data._type === "paragraphMarker")
        result.markers.push(data);
      else if (data._type === "wordBlank")
        result.wordBlanks.push(data);
      else if (data._type === "dropdownBlank")
        result.dropdownBlanks.push(data);
      else if (data._type === "normalBlank" && data.variant !== "example")
        result.normalBlanks.push(data);
      else if (data._type === "contentOptionBlock") {
        const group = normalizeContentOptionBlock(data);
        contentOptionMap.set(group._key, {
          ...group,
          id: group._key,
          content: group.name || group.range_content,
          __rangeText: ""
        });
      }
    }
    if (node.marks) {
      node.marks.forEach((mark) => {
        if (!MARKER_MARK_TYPES.has(mark.type.name))
          return;
        if (mark.type.name === "questionHighlight") {
          const id = mark.attrs.id;
          if (!highlightMap.has(id)) {
            highlightMap.set(id, {
              id,
              type: "highlight",
              text: node.text || ""
            });
          } else {
            highlightMap.get(id).text += node.text || "";
          }
        }
        if (mark.type.name === "contentOptionBlock") {
          const rangeText = getContentOptionInlineText(node);
          getContentOptionGroups$1(mark.attrs).forEach((group) => {
            if (!contentOptionMap.has(group._key)) {
              contentOptionMap.set(group._key, {
                ...group,
                id: group._key,
                content: group.name || group.range_content,
                __rangeText: ""
              });
            }
            const cached = contentOptionMap.get(group._key);
            cached.__rangeText += rangeText;
          });
        }
      });
    }
  });
  result.highlights = Array.from(highlightMap.values());
  result.contentOptions = Array.from(contentOptionMap.values()).map((group) => {
    const { __rangeText, ...rest } = group;
    return {
      ...rest,
      range_content: rest.range_content || (__rangeText || "").replace(/\s+/g, " ").trim()
    };
  });
  return applyPluginMarkerExtractors(result, editor.getJSON(), "tiptap", { host }, editor);
};
const DEFAULT_EDITOR_TOOLS = [
  "bold",
  "italic",
  "image",
  "fullscreen"
];
const ENABLED_EDITOR_TOOLS = [
  "underline",
  "bulletList",
  "orderedList",
  "blank",
  "wordBlank",
  "dropdownBlank",
  "normalBlank",
  "insertSquare",
  "paragraphMarker",
  "paragraphNumber",
  "questionHighlight",
  "audio",
  "video",
  "table",
  "columns",
  "freeLayout",
  "contentOptionBlock",
  "latexFormula",
  "flowChart",
  "questionSequence"
];
const EDITOR_TOOLS = [
  ...DEFAULT_EDITOR_TOOLS,
  ...ENABLED_EDITOR_TOOLS
];
const EDITOR_TOOL_LABELS = {
  bold: "加粗",
  italic: "斜体",
  audio: "音频",
  video: "视频",
  fullscreen: "全屏",
  underline: "下划线",
  bulletList: "无序列表",
  orderedList: "有序列表",
  blank: "字符填空",
  wordBlank: "整词填空",
  dropdownBlank: "下拉选词填空",
  normalBlank: "普通填空",
  insertSquare: "插入方块",
  paragraphMarker: "段落标记",
  paragraphNumber: "段落序号",
  questionHighlight: "题目高亮",
  image: "图片",
  table: "表格",
  columns: "分栏",
  freeLayout: "自由布局",
  contentOptionBlock: "内容选项标注",
  latexFormula: "LaTeX 公式",
  flowChart: "流程图",
  questionSequence: "题序"
};
function resolveEditorTools(defaultTools, enabledTools) {
  const merged = [...defaultTools ?? DEFAULT_EDITOR_TOOLS, ...enabledTools ?? []];
  return merged.filter((tool, index) => !!tool && merged.indexOf(tool) === index);
}
const _hoisted_1$7 = ["title"];
const _hoisted_2$7 = ["innerHTML"];
const _hoisted_3$6 = {
  key: 0,
  class: "WXE-label"
};
const _sfc_main$8 = /* @__PURE__ */ defineComponent({
  __name: "GenericAction",
  props: {
    name: {},
    command: {},
    icon: {},
    title: {}
  },
  setup(__props) {
    const props = __props;
    const editor = inject("editor");
    const injectedShowLabel = inject("showLabel", { value: true });
    const showLabel = computed(() => injectedShowLabel.value);
    const isActive = computed(() => {
      var _a;
      return (_a = editor.value) == null ? void 0 : _a.isActive(props.name);
    });
    const ICON_MAP = {
      bold: `<svg viewBox="0 0 24 24" width="16" height="16" stroke="currentColor" stroke-width="2.5" fill="none"><path d="M6 4h8a4 4 0 0 1 4 4 4 4 0 0 1-4 4H6z"/><path d="M6 12h9a4 4 0 0 1 4 4 4 4 0 0 1-4 4H6z"/></svg>`,
      italic: `<svg viewBox="0 0 24 24" width="16" height="16" stroke="currentColor" stroke-width="2.5" fill="none"><line x1="19" y1="4" x2="10" y2="4"/><line x1="14" y1="20" x2="5" y2="20"/><line x1="15" y1="4" x2="9" y2="20"/></svg>`,
      underline: `<svg viewBox="0 0 24 24" width="16" height="16" stroke="currentColor" stroke-width="2.5" fill="none"><path d="M6 3v7a6 6 0 0 0 6 6 6 6 0 0 0 6-6V3"/><line x1="4" y1="21" x2="20" y2="21"/></svg>`,
      bulletList: `<svg viewBox="0 0 24 24" width="16" height="16" stroke="currentColor" stroke-width="2.5" fill="none"><line x1="8" y1="6" x2="21" y2="6"/><line x1="8" y1="12" x2="21" y2="12"/><line x1="8" y1="18" x2="21" y2="18"/><line x1="3" y1="6" x2="3.01" y2="6"/><line x1="3" y1="12" x2="3.01" y2="12"/><line x1="3" y1="18" x2="3.01" y2="18"/></svg>`,
      orderedList: `<svg viewBox="0 0 24 24" width="16" height="16" stroke="currentColor" stroke-width="2.5" fill="none"><line x1="10" y1="6" x2="21" y2="6"/><line x1="10" y1="12" x2="21" y2="12"/><line x1="10" y1="18" x2="21" y2="18"/><polyline points="3 6 4 5 4 11"/><path d="M4 18h1.1a1.9 1.9 0 0 0 1.9-1.9v-.2a1.9 1.9 0 0 0-3.8 0"/></svg>`
    };
    const currentIcon = computed(() => ICON_MAP[props.icon] || props.icon);
    const execute = () => {
      var _a;
      (_a = editor.value) == null ? void 0 : _a.chain().focus()[props.command]().run();
    };
    return (_ctx, _cache) => {
      return openBlock(), createElementBlock("div", {
        class: normalizeClass(["WXE-toolbar-item", { "is-active": isActive.value }]),
        onClick: execute,
        title: __props.title
      }, [
        createElementVNode("span", {
          class: "WXE-icon-wrapper",
          innerHTML: currentIcon.value
        }, null, 8, _hoisted_2$7),
        showLabel.value ? (openBlock(), createElementBlock("span", _hoisted_3$6, toDisplayString(__props.title), 1)) : createCommentVNode("", true)
      ], 10, _hoisted_1$7);
    };
  }
});
const GenericAction_vue_vue_type_style_index_0_scoped_3ba4e8dc_lang = "";
const GenericAction_vue_vue_type_style_index_1_scoped_3ba4e8dc_lang = "";
const GenericAction = /* @__PURE__ */ _export_sfc(_sfc_main$8, [["__scopeId", "data-v-3ba4e8dc"]]);
const _hoisted_1$6 = { class: "WXE-top-toolbar" };
const _hoisted_2$6 = { class: "WXE-format-toolbar" };
const _hoisted_3$5 = {
  key: 0,
  class: "WXE-divider"
};
const _sfc_main$7 = /* @__PURE__ */ defineComponent({
  __name: "ToolbarContainer",
  props: {
    enabledTools: {}
  },
  setup(__props) {
    const props = __props;
    const baseTools = {
      bold: { name: "bold", command: "toggleBold", icon: "bold", title: "加粗" },
      italic: { name: "italic", command: "toggleItalic", icon: "italic", title: "斜体" },
      underline: { name: "underline", command: "toggleUnderline", icon: "underline", title: "下划线" },
      bulletList: { name: "bulletList", command: "toggleBulletList", icon: "bulletList", title: "无序列表" },
      orderedList: { name: "orderedList", command: "toggleOrderedList", icon: "orderedList", title: "有序列表" }
    };
    const businessComponents = {
      blank: defineAsyncComponent(() => import("./BlankAction-bbf5c580.js")),
      insertSquare: defineAsyncComponent(() => import("./InsertSquareAction-0eca9f00.js")),
      paragraphMarker: defineAsyncComponent(() => import("./MarkerAction-858df762.js")),
      paragraphNumber: defineAsyncComponent(() => import("./ParagraphNumberAction-acb48291.js")),
      questionHighlight: defineAsyncComponent(() => import("./HighlightAction-61211489.js")),
      image: defineAsyncComponent(() => import("./ImageAction-358ff9c1.js")),
      audio: defineAsyncComponent(() => import("./AudioAction-434b6d5d.js")),
      video: defineAsyncComponent(() => import("./VideoAction-9d4e5c84.js")),
      wordBlank: defineAsyncComponent(() => import("./WordBlankAction-9308c2d9.js")),
      dropdownBlank: defineAsyncComponent(() => import("./DropdownBlankAction-224d842b.js")),
      normalBlank: defineAsyncComponent(() => import("./NormalBlankAction-01e6be5a.js")),
      table: defineAsyncComponent(() => import("./TableAction-eae3fbdc.js")),
      freeLayout: defineAsyncComponent(() => import("./FreeLayoutAction-15571b00.js")),
      columns: defineAsyncComponent(() => import("./ColumnsAction-34ba6056.js")),
      contentOptionBlock: defineAsyncComponent(() => import("./ContentOptionAction-34f7b8b3.js")),
      latexFormula: defineAsyncComponent(() => import("./LatexFormulaAction-f0ad23e8.js")),
      flowChart: defineAsyncComponent(() => import("./FlowChartAction-73ebf9bd.js")),
      questionSequence: defineAsyncComponent(() => import("./QuestionSequenceAction-11bb9e40.js")),
      fullscreen: defineAsyncComponent(() => import("./FullscreenAction-3e5094b2.js"))
    };
    const toolbarTools = computed(() => {
      const tools = props.enabledTools.filter(
        (toolName) => toolName !== "fullscreen" && (baseTools[toolName] || businessComponents[toolName])
      );
      return props.enabledTools.includes("fullscreen") ? [...tools, "fullscreen"] : tools;
    });
    return (_ctx, _cache) => {
      return openBlock(), createElementBlock("div", _hoisted_1$6, [
        createElementVNode("div", _hoisted_2$6, [
          _ctx.$slots.toolbar ? renderSlot(_ctx.$slots, "toolbar", {}, void 0, void 0, 0) : (openBlock(), createElementBlock(Fragment$1, { key: 1 }, [
            renderSlot(_ctx.$slots, "prepend"),
            (openBlock(true), createElementBlock(Fragment$1, null, renderList(toolbarTools.value, (toolName, index) => {
              return openBlock(), createElementBlock("div", {
                key: toolName,
                class: "WXE-toolbar-entry"
              }, [
                index !== 0 ? (openBlock(), createElementBlock("div", _hoisted_3$5)) : createCommentVNode("", true),
                baseTools[toolName] ? (openBlock(), createBlock(GenericAction, mergeProps({
                  key: 1,
                  ref_for: true
                }, baseTools[toolName]), null, 16)) : businessComponents[toolName] ? (openBlock(), createBlock(resolveDynamicComponent(businessComponents[toolName]), { key: 2 })) : createCommentVNode("", true)
              ]);
            }), 128)),
            renderSlot(_ctx.$slots, "append")
          ], 64))
        ])
      ]);
    };
  }
});
const ToolbarContainer_vue_vue_type_style_index_0_lang = "";
const _hoisted_1$5 = ["title"];
const _hoisted_2$5 = ["checked", "aria-checked"];
const _hoisted_3$4 = { class: "WXE-plain-paste-switch-text" };
const _sfc_main$6 = /* @__PURE__ */ defineComponent({
  __name: "PlainTextPasteSwitch",
  props: {
    modelValue: { type: Boolean },
    label: { default: "无格式粘贴" },
    title: { default: "" }
  },
  emits: ["update:modelValue"],
  setup(__props, { emit: __emit }) {
    const emit = __emit;
    const handleChange = (event) => {
      emit("update:modelValue", event.target.checked);
    };
    return (_ctx, _cache) => {
      return openBlock(), createElementBlock("label", {
        class: normalizeClass(["WXE-plain-paste-switch", { "is-active": __props.modelValue }]),
        title: __props.title || `开启后粘贴内容将去除所有格式`
      }, [
        createElementVNode("input", {
          class: "WXE-plain-paste-switch-input",
          type: "checkbox",
          role: "switch",
          checked: __props.modelValue,
          "aria-checked": __props.modelValue,
          onChange: handleChange
        }, null, 40, _hoisted_2$5),
        _cache[0] || (_cache[0] = createElementVNode("span", {
          class: "WXE-plain-paste-switch-track",
          "aria-hidden": "true"
        }, [
          createElementVNode("span", { class: "WXE-plain-paste-switch-thumb" })
        ], -1)),
        createElementVNode("span", _hoisted_3$4, toDisplayString(__props.label), 1)
      ], 10, _hoisted_1$5);
    };
  }
});
const PlainTextPasteSwitch_vue_vue_type_style_index_0_scoped_ebcd60f3_lang = "";
const PlainTextPasteSwitch = /* @__PURE__ */ _export_sfc(_sfc_main$6, [["__scopeId", "data-v-ebcd60f3"]]);
const DEFAULT_STORAGE_KEY = "weixue-editor:plain-text-paste";
const STORAGE_KEY_PREFIX = "weixue-editor:plain-text-paste";
function getPlainTextPasteStorageKey(editorId) {
  const normalized = (editorId || "").trim();
  return normalized ? `${STORAGE_KEY_PREFIX}:${normalized}` : DEFAULT_STORAGE_KEY;
}
function getStorage() {
  try {
    if (typeof window === "undefined" || !window.localStorage)
      return null;
    return window.localStorage;
  } catch {
    return null;
  }
}
function readStoredValue(storageKey) {
  const storage = getStorage();
  if (!storage)
    return false;
  try {
    return storage.getItem(storageKey) === "true";
  } catch {
    return false;
  }
}
function persist(storageKey, value) {
  const storage = getStorage();
  if (!storage)
    return;
  try {
    storage.setItem(storageKey, String(value));
  } catch {
  }
}
const storeMap = /* @__PURE__ */ new Map();
function getStore(storageKey) {
  const existing = storeMap.get(storageKey);
  if (existing)
    return existing;
  const enabled = ref(readStoredValue(storageKey));
  watch(enabled, (value) => persist(storageKey, value));
  const store = {
    enabled,
    setEnabled(value) {
      const next = Boolean(value);
      enabled.value = next;
      persist(storageKey, next);
    }
  };
  storeMap.set(storageKey, store);
  return store;
}
function usePlainTextPasteEnabled(editorId) {
  return computed({
    get: () => getStore(getPlainTextPasteStorageKey(toValue(editorId))).enabled.value,
    set: (value) => getStore(getPlainTextPasteStorageKey(toValue(editorId))).setEnabled(value)
  });
}
getStore(DEFAULT_STORAGE_KEY).enabled;
function canInsertParagraphBlocks(state) {
  const paragraphType = state.schema.nodes.paragraph;
  if (!paragraphType)
    return false;
  const $from = state.selection.$from;
  if (!$from.parent.isTextblock || $from.parent.type !== paragraphType)
    return false;
  const container = $from.depth > 0 ? $from.node($from.depth - 1) : null;
  if (!container)
    return false;
  return Boolean(container.type.contentMatch.matchType(paragraphType));
}
function createPlainTextPasteContent(text, options = {}) {
  const normalized = (text || "").replace(/\r\n?/g, "\n").replace(/^\n+/, "").replace(/\n+$/, "");
  if (!normalized)
    return [];
  if (!options.allowBlocks) {
    return [{ type: "text", text: normalized }];
  }
  const lines = normalized.replace(/\n{3,}/g, "\n\n").split("\n");
  if (lines.length === 1) {
    return [{ type: "text", text: lines[0] }];
  }
  return lines.map((line) => ({
    type: "paragraph",
    content: line ? [{ type: "text", text: line }] : []
  }));
}
const _hoisted_1$4 = { class: "menu-section" };
const _hoisted_2$4 = { class: "icon-grid" };
const _hoisted_3$3 = { class: "menu-section" };
const _hoisted_4$3 = { class: "list-menu" };
const _hoisted_5$2 = { class: "submenu-header" };
const _hoisted_6$2 = ["onMouseenter"];
const _hoisted_7$2 = ["onMouseenter", "onClick"];
const VIEWPORT_PADDING = 8;
const PANEL_GAP = 8;
const _sfc_main$5 = /* @__PURE__ */ defineComponent({
  __name: "BlockMenuContent",
  props: {
    editor: {},
    visible: { type: Boolean, default: true }
  },
  emits: ["close", "hover-enter", "hover-leave"],
  setup(__props, { emit: __emit }) {
    const props = __props;
    const emit = __emit;
    const editor = computed(() => props.editor);
    const activeSubmenu = ref(null);
    const popupRef = ref(null);
    const tableTriggerRef = ref(null);
    const tableSubmenuRef = ref(null);
    const columnsTriggerRef = ref(null);
    const columnsSubmenuRef = ref(null);
    const popupPlacement = ref("left");
    const popupOffsetX = ref(0);
    const popupOffsetY = ref(0);
    const submenuPlacements = reactive({
      table: "left",
      columns: "left"
    });
    const submenuOffsetsY = reactive({
      table: 0,
      columns: 0
    });
    const submenuOffsetsX = reactive({
      table: 0,
      columns: 0
    });
    let submenuTimer = null;
    let placementFrame = 0;
    const hoveredTableRows = ref(3);
    const hoveredTableCols = ref(3);
    const hoveredColumns = ref(2);
    const clamp = (value, min, max) => {
      return Math.min(Math.max(value, min), max);
    };
    const getAnchorElement = (element) => {
      const offsetParent = element.offsetParent;
      if (offsetParent instanceof HTMLElement)
        return offsetParent;
      return element.parentElement;
    };
    const computePlacement = (anchorEl, popupEl) => {
      const anchorRect = anchorEl.getBoundingClientRect();
      const popupRect = popupEl.getBoundingClientRect();
      const popupWidth = popupRect.width || popupEl.offsetWidth;
      const popupHeight = popupRect.height || popupEl.offsetHeight;
      const spaceLeft = anchorRect.left - VIEWPORT_PADDING - PANEL_GAP;
      const spaceRight = window.innerWidth - anchorRect.right - VIEWPORT_PADDING - PANEL_GAP;
      const placement = spaceLeft >= popupWidth || spaceLeft >= spaceRight ? "left" : "right";
      const defaultLeft = placement === "left" ? anchorRect.left - PANEL_GAP - popupWidth : anchorRect.right + PANEL_GAP;
      const maxLeft = Math.max(
        VIEWPORT_PADDING,
        window.innerWidth - VIEWPORT_PADDING - popupWidth
      );
      const clampedLeft = clamp(defaultLeft, VIEWPORT_PADDING, maxLeft);
      const maxTop = Math.max(
        VIEWPORT_PADDING,
        window.innerHeight - VIEWPORT_PADDING - popupHeight
      );
      const clampedTop = clamp(anchorRect.top, VIEWPORT_PADDING, maxTop);
      return {
        placement,
        offsetX: clampedLeft - defaultLeft,
        offsetY: clampedTop - anchorRect.top
      };
    };
    const updatePopupPlacement = () => {
      if (!props.visible || !popupRef.value || typeof window === "undefined")
        return;
      const anchorEl = getAnchorElement(popupRef.value);
      if (!anchorEl)
        return;
      const { placement, offsetX, offsetY } = computePlacement(anchorEl, popupRef.value);
      popupPlacement.value = placement;
      popupOffsetX.value = offsetX;
      popupOffsetY.value = offsetY;
    };
    const getSubmenuElements = (menu) => {
      if (menu === "table") {
        return {
          triggerEl: tableTriggerRef.value,
          popupEl: tableSubmenuRef.value
        };
      }
      return {
        triggerEl: columnsTriggerRef.value,
        popupEl: columnsSubmenuRef.value
      };
    };
    const updateSubmenuPlacement = (menu) => {
      if (activeSubmenu.value !== menu || typeof window === "undefined")
        return;
      const { triggerEl, popupEl } = getSubmenuElements(menu);
      if (!triggerEl || !popupEl)
        return;
      const { placement, offsetX, offsetY } = computePlacement(triggerEl, popupEl);
      submenuPlacements[menu] = placement;
      submenuOffsetsX[menu] = offsetX;
      submenuOffsetsY[menu] = offsetY;
    };
    const schedulePlacementUpdate = (menu) => {
      if (typeof window === "undefined")
        return;
      cancelAnimationFrame(placementFrame);
      placementFrame = window.requestAnimationFrame(() => {
        updatePopupPlacement();
        const targetMenu = menu ?? activeSubmenu.value;
        if (!targetMenu)
          return;
        window.requestAnimationFrame(() => {
          updateSubmenuPlacement(targetMenu);
        });
      });
    };
    const popupStyle = computed(() => ({
      "--popup-offset-x": `${popupOffsetX.value}px`,
      "--popup-offset-y": `${popupOffsetY.value}px`
    }));
    const getSubmenuStyle = (menu) => ({
      "--submenu-offset-x": `${submenuOffsetsX[menu]}px`,
      "--submenu-offset-y": `${submenuOffsetsY[menu]}px`
    });
    const openSubmenu = (menu) => {
      cancelCloseSubmenu();
      activeSubmenu.value = menu;
      nextTick(() => schedulePlacementUpdate(menu));
    };
    const scheduleCloseSubmenu = () => {
      submenuTimer = setTimeout(() => {
        activeSubmenu.value = null;
      }, 150);
    };
    const cancelCloseSubmenu = () => {
      if (submenuTimer) {
        clearTimeout(submenuTimer);
        submenuTimer = null;
      }
    };
    const hoverTable = (row, col) => {
      hoveredTableRows.value = row;
      hoveredTableCols.value = col;
    };
    const resetTableHover = () => {
      hoveredTableRows.value = 3;
      hoveredTableCols.value = 3;
    };
    const hoverColumns = (col) => {
      hoveredColumns.value = col;
    };
    const resetColumnsHover = () => {
      hoveredColumns.value = 2;
    };
    const insertTable = (rows, cols) => {
      if (!editor.value)
        return;
      editor.value.chain().focus().insertTable({ rows, cols, withHeaderRow: true }).run();
      closeMenu();
    };
    const insertColumns = (cols) => {
      if (!editor.value)
        return;
      const layout = getDefaultColumnsLayout(cols);
      const content = Array.from({ length: cols }, () => ({ type: "column", content: [{ type: "paragraph" }] }));
      editor.value.chain().focus().insertContent({
        type: "columns",
        attrs: { layout },
        content
      }).run();
      closeMenu();
    };
    const closeMenu = () => {
      cancelCloseSubmenu();
      activeSubmenu.value = null;
      emit("close");
    };
    const runCommand = (cmd) => {
      if (!editor.value)
        return;
      const ed = editor.value.chain().focus();
      switch (cmd) {
        case "h1":
          ed.toggleHeading({ level: 1 }).run();
          break;
        case "h2":
          ed.toggleHeading({ level: 2 }).run();
          break;
        case "h3":
          ed.toggleHeading({ level: 3 }).run();
          break;
        case "bulletList":
          ed.toggleBulletList().run();
          break;
        case "orderedList":
          ed.toggleOrderedList().run();
          break;
        case "taskList":
          if (editor.value.commands.toggleTaskList)
            ed.toggleTaskList().run();
          break;
        case "codeBlock":
          ed.toggleCodeBlock().run();
          break;
        case "blockquote":
          ed.toggleBlockquote().run();
          break;
        case "horizontalRule":
          ed.setHorizontalRule().run();
          break;
        case "table":
          ed.insertTable({ rows: 3, cols: 3, withHeaderRow: true }).run();
          break;
        case "columns":
          ed.insertContent({
            type: "columns",
            attrs: { layout: getDefaultColumnsLayout(2) },
            content: [
              { type: "column", content: [{ type: "paragraph" }] },
              { type: "column", content: [{ type: "paragraph" }] }
            ]
          }).run();
          break;
        case "image":
          ed.insertContent({
            type: "image",
            attrs: {
              status: "idle",
              src: null,
              asset: null,
              display: "block",
              alignment: "center"
            }
          }).run();
          break;
        case "audio":
          ed.insertContent({
            type: "audio",
            attrs: {
              status: "idle",
              src: null,
              asset: null,
              alignment: "center",
              width: "auto"
            }
          }).run();
          break;
        case "video":
          ed.insertContent({
            type: "video",
            attrs: {
              status: "idle",
              source: "upload",
              src: null,
              url: null,
              asset: null,
              alignment: "center",
              width: "auto",
              height: "auto",
              caption: ""
            }
          }).run();
          break;
      }
      closeMenu();
    };
    const hasTool = (toolName) => {
      if (!editor.value)
        return false;
      return !!editor.value.extensionManager.extensions.find((ext) => ext.name === toolName);
    };
    const handleViewportChange = () => {
      if (!props.visible)
        return;
      schedulePlacementUpdate();
    };
    watch(
      () => props.visible,
      (visible) => {
        if (!visible) {
          activeSubmenu.value = null;
          return;
        }
        nextTick(() => schedulePlacementUpdate());
      },
      { immediate: true }
    );
    watch(activeSubmenu, (menu) => {
      if (!menu || !props.visible)
        return;
      nextTick(() => schedulePlacementUpdate(menu));
    });
    onMounted(() => {
      if (typeof window === "undefined")
        return;
      window.addEventListener("resize", handleViewportChange);
      window.addEventListener("scroll", handleViewportChange, true);
    });
    onBeforeUnmount(() => {
      cancelCloseSubmenu();
      if (typeof window === "undefined")
        return;
      cancelAnimationFrame(placementFrame);
      window.removeEventListener("resize", handleViewportChange);
      window.removeEventListener("scroll", handleViewportChange, true);
    });
    return (_ctx, _cache) => {
      return openBlock(), createElementBlock("div", {
        ref_key: "popupRef",
        ref: popupRef,
        class: normalizeClass(["block-menu-popup", `is-${popupPlacement.value}`]),
        style: normalizeStyle(popupStyle.value),
        onMouseenter: _cache[13] || (_cache[13] = ($event) => emit("hover-enter")),
        onMouseleave: _cache[14] || (_cache[14] = ($event) => emit("hover-leave"))
      }, [
        createElementVNode("div", _hoisted_1$4, [
          _cache[22] || (_cache[22] = createElementVNode("div", { class: "section-title" }, "基础", -1)),
          createElementVNode("div", _hoisted_2$4, [
            createElementVNode("button", {
              type: "button",
              class: "grid-btn",
              onClick: _cache[0] || (_cache[0] = ($event) => runCommand("h1")),
              title: "H1"
            }, [..._cache[15] || (_cache[15] = [
              createStaticVNode('<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" data-v-1396857d><path d="M4 12h8" data-v-1396857d></path><path d="M4 18V6" data-v-1396857d></path><path d="M12 18V6" data-v-1396857d></path><path d="m17 12 3-2v8" data-v-1396857d></path></svg>', 1)
            ])]),
            createElementVNode("button", {
              type: "button",
              class: "grid-btn",
              onClick: _cache[1] || (_cache[1] = ($event) => runCommand("h2")),
              title: "H2"
            }, [..._cache[16] || (_cache[16] = [
              createStaticVNode('<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" data-v-1396857d><path d="M4 12h8" data-v-1396857d></path><path d="M4 18V6" data-v-1396857d></path><path d="M12 18V6" data-v-1396857d></path><path d="M21 18h-4c0-4 4-3 4-6 0-1.5-2-2.5-4-1" data-v-1396857d></path></svg>', 1)
            ])]),
            createElementVNode("button", {
              type: "button",
              class: "grid-btn",
              onClick: _cache[2] || (_cache[2] = ($event) => runCommand("h3")),
              title: "H3"
            }, [..._cache[17] || (_cache[17] = [
              createStaticVNode('<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" data-v-1396857d><path d="M4 12h8" data-v-1396857d></path><path d="M4 18V6" data-v-1396857d></path><path d="M12 18V6" data-v-1396857d></path><path d="M17.5 10.5c1.7-1 3.5 0 3.5 1.5a2 2 0 0 1-2 2" data-v-1396857d></path><path d="M17 17.5c2 1.5 4 .3 4-1.5a2 2 0 0 0-2-2" data-v-1396857d></path></svg>', 1)
            ])]),
            createElementVNode("button", {
              type: "button",
              class: "grid-btn",
              onClick: _cache[3] || (_cache[3] = ($event) => runCommand("bulletList")),
              title: "无序列表"
            }, [..._cache[18] || (_cache[18] = [
              createStaticVNode('<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" data-v-1396857d><line x1="8" y1="6" x2="21" y2="6" data-v-1396857d></line><line x1="8" y1="12" x2="21" y2="12" data-v-1396857d></line><line x1="8" y1="18" x2="21" y2="18" data-v-1396857d></line><line x1="3" y1="6" x2="3.01" y2="6" data-v-1396857d></line><line x1="3" y1="12" x2="3.01" y2="12" data-v-1396857d></line><line x1="3" y1="18" x2="3.01" y2="18" data-v-1396857d></line></svg>', 1)
            ])]),
            createElementVNode("button", {
              type: "button",
              class: "grid-btn",
              onClick: _cache[4] || (_cache[4] = ($event) => runCommand("orderedList")),
              title: "有序列表"
            }, [..._cache[19] || (_cache[19] = [
              createStaticVNode('<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" data-v-1396857d><line x1="10" y1="6" x2="21" y2="6" data-v-1396857d></line><line x1="10" y1="12" x2="21" y2="12" data-v-1396857d></line><line x1="10" y1="18" x2="21" y2="18" data-v-1396857d></line><path d="M4 6h1v4" data-v-1396857d></path><path d="M4 10h2" data-v-1396857d></path><path d="M4 14h2v4H4" data-v-1396857d></path></svg>', 1)
            ])]),
            createElementVNode("button", {
              type: "button",
              class: "grid-btn",
              onClick: _cache[5] || (_cache[5] = ($event) => runCommand("horizontalRule")),
              title: "分割线"
            }, [..._cache[20] || (_cache[20] = [
              createElementVNode("svg", {
                width: "20",
                height: "20",
                viewBox: "0 0 24 24",
                fill: "none",
                stroke: "currentColor",
                "stroke-width": "2"
              }, [
                createElementVNode("line", {
                  x1: "4",
                  y1: "12",
                  x2: "20",
                  y2: "12"
                }),
                createElementVNode("line", {
                  x1: "4",
                  y1: "6",
                  x2: "20",
                  y2: "6",
                  "stroke-dasharray": "2 4"
                }),
                createElementVNode("line", {
                  x1: "4",
                  y1: "18",
                  x2: "20",
                  y2: "18",
                  "stroke-dasharray": "2 4"
                })
              ], -1)
            ])]),
            createElementVNode("button", {
              type: "button",
              class: "grid-btn",
              onClick: _cache[6] || (_cache[6] = ($event) => runCommand("columns")),
              title: "分栏/排版"
            }, [..._cache[21] || (_cache[21] = [
              createElementVNode("svg", {
                width: "20",
                height: "20",
                viewBox: "0 0 24 24",
                fill: "none",
                stroke: "currentColor",
                "stroke-width": "2"
              }, [
                createElementVNode("rect", {
                  x: "3",
                  y: "3",
                  width: "18",
                  height: "18",
                  rx: "2",
                  ry: "2"
                }),
                createElementVNode("line", {
                  x1: "12",
                  y1: "3",
                  x2: "12",
                  y2: "21"
                })
              ], -1)
            ])])
          ])
        ]),
        createElementVNode("div", _hoisted_3$3, [
          _cache[30] || (_cache[30] = createElementVNode("div", { class: "section-title" }, "常用", -1)),
          createElementVNode("div", _hoisted_4$3, [
            createElementVNode("div", {
              class: "list-item",
              onClick: _cache[7] || (_cache[7] = ($event) => runCommand("image"))
            }, [..._cache[23] || (_cache[23] = [
              createStaticVNode('<div class="icon-box" style="color:#fbbc05;" data-v-1396857d><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" data-v-1396857d><rect x="3" y="3" width="18" height="18" rx="2" ry="2" data-v-1396857d></rect><circle cx="8.5" cy="8.5" r="1.5" data-v-1396857d></circle><polyline points="21 15 16 10 5 21" data-v-1396857d></polyline></svg></div><span data-v-1396857d>图片</span>', 2)
            ])]),
            hasTool("audio") ? (openBlock(), createElementBlock("div", {
              key: 0,
              class: "list-item",
              onClick: _cache[8] || (_cache[8] = ($event) => runCommand("audio"))
            }, [..._cache[24] || (_cache[24] = [
              createStaticVNode('<div class="icon-box" style="color:#2563eb;" data-v-1396857d><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" data-v-1396857d><path d="M9 18V5l12-2v13" data-v-1396857d></path><circle cx="6" cy="18" r="3" data-v-1396857d></circle><circle cx="18" cy="16" r="3" data-v-1396857d></circle></svg></div><span data-v-1396857d>音频</span>', 2)
            ])])) : createCommentVNode("", true),
            hasTool("video") ? (openBlock(), createElementBlock("div", {
              key: 1,
              class: "list-item",
              onClick: _cache[9] || (_cache[9] = ($event) => runCommand("video"))
            }, [..._cache[25] || (_cache[25] = [
              createElementVNode("div", {
                class: "icon-box",
                style: { "color": "#7c3aed" }
              }, [
                createElementVNode("svg", {
                  width: "16",
                  height: "16",
                  viewBox: "0 0 24 24",
                  fill: "none",
                  stroke: "currentColor",
                  "stroke-width": "2"
                }, [
                  createElementVNode("rect", {
                    x: "3",
                    y: "5",
                    width: "18",
                    height: "14",
                    rx: "2",
                    ry: "2"
                  }),
                  createElementVNode("path", { d: "m10 9 5 3-5 3V9Z" })
                ])
              ], -1),
              createElementVNode("span", null, "视频", -1)
            ])])) : createCommentVNode("", true),
            hasTool("table") ? (openBlock(), createElementBlock("div", {
              key: 2,
              ref_key: "tableTriggerRef",
              ref: tableTriggerRef,
              class: "list-item has-submenu",
              onMouseenter: _cache[11] || (_cache[11] = ($event) => openSubmenu("table")),
              onMouseleave: scheduleCloseSubmenu
            }, [
              _cache[27] || (_cache[27] = createStaticVNode('<div class="icon-box" style="color:#0f9d58;" data-v-1396857d><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" data-v-1396857d><rect x="3" y="3" width="18" height="18" rx="2" ry="2" data-v-1396857d></rect><line x1="3" y1="9" x2="21" y2="9" data-v-1396857d></line><line x1="3" y1="15" x2="21" y2="15" data-v-1396857d></line><line x1="9" y1="3" x2="9" y2="21" data-v-1396857d></line><line x1="15" y1="3" x2="15" y2="21" data-v-1396857d></line></svg></div><span style="flex:1;" data-v-1396857d>表格</span><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#ccc" stroke-width="2" data-v-1396857d><polyline points="15 18 9 12 15 6" data-v-1396857d></polyline></svg>', 3)),
              withDirectives(createElementVNode("div", {
                ref_key: "tableSubmenuRef",
                ref: tableSubmenuRef,
                class: normalizeClass(["submenu-popup", `is-${submenuPlacements.table}`]),
                style: normalizeStyle(getSubmenuStyle("table")),
                onMouseenter: cancelCloseSubmenu,
                onMouseleave: scheduleCloseSubmenu
              }, [
                createElementVNode("div", _hoisted_5$2, [
                  _cache[26] || (_cache[26] = createElementVNode("span", null, "插入支持富文本的表格", -1)),
                  createElementVNode("span", null, toDisplayString(hoveredTableRows.value) + " x " + toDisplayString(hoveredTableCols.value), 1)
                ]),
                createElementVNode("div", {
                  class: "table-grid-picker",
                  onMouseleave: resetTableHover
                }, [
                  (openBlock(), createElementBlock(Fragment$1, null, renderList(10, (row) => {
                    return createElementVNode("div", {
                      key: "r" + row,
                      class: "grid-row"
                    }, [
                      (openBlock(), createElementBlock(Fragment$1, null, renderList(10, (col) => {
                        return createElementVNode("div", {
                          key: "c" + col,
                          class: normalizeClass(["grid-cell", { active: row <= hoveredTableRows.value && col <= hoveredTableCols.value }]),
                          onMouseenter: ($event) => hoverTable(row, col),
                          onClick: _cache[10] || (_cache[10] = withModifiers(($event) => insertTable(hoveredTableRows.value, hoveredTableCols.value), ["stop"]))
                        }, null, 42, _hoisted_6$2);
                      }), 64))
                    ]);
                  }), 64))
                ], 32)
              ], 38), [
                [vShow, activeSubmenu.value === "table"]
              ])
            ], 544)) : createCommentVNode("", true),
            createElementVNode("div", {
              ref_key: "columnsTriggerRef",
              ref: columnsTriggerRef,
              class: "list-item has-submenu",
              onMouseenter: _cache[12] || (_cache[12] = ($event) => openSubmenu("columns")),
              onMouseleave: scheduleCloseSubmenu
            }, [
              _cache[29] || (_cache[29] = createStaticVNode('<div class="icon-box" style="color:#4285f4;" data-v-1396857d><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" data-v-1396857d><rect x="3" y="3" width="18" height="18" rx="2" ry="2" data-v-1396857d></rect><line x1="12" y1="3" x2="12" y2="21" data-v-1396857d></line></svg></div><span style="flex:1;" data-v-1396857d>分栏</span><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#ccc" stroke-width="2" data-v-1396857d><polyline points="15 18 9 12 15 6" data-v-1396857d></polyline></svg>', 3)),
              withDirectives(createElementVNode("div", {
                ref_key: "columnsSubmenuRef",
                ref: columnsSubmenuRef,
                class: normalizeClass(["submenu-popup", "columns-submenu", `is-${submenuPlacements.columns}`]),
                style: normalizeStyle(getSubmenuStyle("columns")),
                onMouseenter: cancelCloseSubmenu,
                onMouseleave: scheduleCloseSubmenu
              }, [
                _cache[28] || (_cache[28] = createElementVNode("div", { class: "submenu-header" }, [
                  createElementVNode("span", null, "选择栏数")
                ], -1)),
                createElementVNode("div", {
                  class: "columns-picker",
                  onMouseleave: resetColumnsHover
                }, [
                  (openBlock(), createElementBlock(Fragment$1, null, renderList(5, (col) => {
                    return createElementVNode("div", {
                      key: "col" + col,
                      class: normalizeClass(["column-cell", { active: col <= hoveredColumns.value, disabled: col === 1 }]),
                      onMouseenter: ($event) => col > 1 ? hoverColumns(col) : null,
                      onClick: withModifiers(($event) => col > 1 ? insertColumns(hoveredColumns.value) : null, ["stop"])
                    }, null, 42, _hoisted_7$2);
                  }), 64))
                ], 32)
              ], 38), [
                [vShow, activeSubmenu.value === "columns"]
              ])
            ], 544)
          ])
        ])
      ], 38);
    };
  }
});
const BlockMenuContent_vue_vue_type_style_index_0_scoped_1396857d_lang = "";
const BlockMenuContent = /* @__PURE__ */ _export_sfc(_sfc_main$5, [["__scopeId", "data-v-1396857d"]]);
const _hoisted_1$3 = { class: "submenu block-menu-override" };
const _hoisted_2$3 = {
  key: 0,
  class: "WXE-tg-col-headers"
};
const _hoisted_3$2 = ["onMouseenter", "onClick"];
const _hoisted_4$2 = {
  key: 0,
  class: "feishu-tooltip feishu-tooltip-top"
};
const _hoisted_5$1 = {
  key: 0,
  class: "WXE-tg-row-headers"
};
const _hoisted_6$1 = ["onMouseenter", "onClick"];
const _hoisted_7$1 = {
  key: 0,
  class: "feishu-tooltip feishu-tooltip-left"
};
const _hoisted_8$1 = {
  key: 0,
  class: "WXE-tg-col-dots"
};
const _hoisted_9$1 = ["onMouseenter", "onClick"];
const _hoisted_10$1 = { class: "insert-point-dot" };
const _hoisted_11$1 = { class: "insert-plus-btn" };
const _hoisted_12$1 = {
  key: 0,
  class: "WXE-tg-row-dots"
};
const _hoisted_13$1 = ["onMouseenter", "onClick"];
const _hoisted_14$1 = { class: "insert-point-dot" };
const _hoisted_15$1 = { class: "insert-plus-btn" };
const _hoisted_16$1 = {
  key: 0,
  class: "WXE-tg-row-resizers"
};
const _hoisted_17$1 = ["onMousedown"];
const _hoisted_18$1 = { class: "context-submenu-section" };
const _hoisted_19$1 = { class: "feishu-color-grid" };
const _hoisted_20$1 = ["title", "onClick"];
const _hoisted_21$1 = { class: "submenu align-submenu" };
const _sfc_main$4 = /* @__PURE__ */ defineComponent({
  __name: "TableOverlay",
  setup(__props) {
    const editorRef = inject("editor");
    const tableBubbleVisible = inject("tableBubbleVisible", ref(false));
    const tableRect = inject("tableRect", ref(null));
    const hoveredTable = ref(null);
    const isHoveringTable = ref(false);
    const isOverControl = ref(false);
    const showTableMenu = ref(false);
    const showAddBelow = ref(false);
    const showContextMenu = ref(false);
    const showAlignSub = ref(false);
    const contextMenuPos = ref({ x: 0, y: 0 });
    const originalCols = ref([]);
    const originalRows = ref([]);
    const columns = ref([]);
    const rows = ref([]);
    const hoveredColIndex = ref(null);
    const hoveredRowIndex = ref(null);
    const hoveredHeaderCol = ref(null);
    const hoveredHeaderRow = ref(null);
    const activeColIndices = ref([]);
    const activeRowIndices = ref([]);
    const feishuCellBgColors = [
      { color: "#ffffff", label: "默认白色" },
      { color: "#fee2e2", label: "浅红" },
      { color: "#ffedd5", label: "浅橙" },
      { color: "#fef3c7", label: "浅黄" },
      { color: "#dcfce7", label: "浅绿" },
      { color: "#ccfbf1", label: "浅青" },
      { color: "#e0f2fe", label: "浅蓝" },
      { color: "#ede9fe", label: "浅紫" },
      { color: "#f1f5f9", label: "浅灰" }
    ];
    const isResizingRow = ref(false);
    const resizingRowIndex = ref(null);
    let startY = 0;
    let startHeight = 0;
    let lastMouseX = 0, lastMouseY = 0;
    let hideTimer = null;
    const isHeaderRowActive = computed(() => {
      var _a;
      return !!((_a = editorRef == null ? void 0 : editorRef.value) == null ? void 0 : _a.isActive("tableHeader"));
    });
    const isHeaderColActive = computed(() => {
      const editor = editorRef == null ? void 0 : editorRef.value;
      if (!editor)
        return false;
      return false;
    });
    const canMergeCells = computed(() => {
      var _a;
      return !!((_a = editorRef == null ? void 0 : editorRef.value) == null ? void 0 : _a.can().mergeCells());
    });
    const canSplitCell = computed(() => {
      var _a;
      return !!((_a = editorRef == null ? void 0 : editorRef.value) == null ? void 0 : _a.can().splitCell());
    });
    const tableHandleStyle = computed(() => {
      if (!tableRect.value)
        return null;
      const { top, left } = tableRect.value;
      return {
        position: "fixed",
        top: `${top - 26}px`,
        left: `${left - 42}px`,
        width: `42px`,
        height: `24px`
      };
    });
    const getBRect = (el) => {
      const r2 = el.getBoundingClientRect();
      return { top: r2.top, left: r2.left, right: r2.right, bottom: r2.bottom, width: r2.width, height: r2.height };
    };
    const updatePositions = (table) => {
      const tbl = getBRect(table);
      tableRect.value = tbl;
      const firstRow = table.querySelector("tr");
      if (firstRow) {
        const cols = Array.prototype.slice.call(firstRow.children);
        const newColumns = [];
        const origCols = [];
        cols.forEach((col, i2) => {
          const r2 = getBRect(col);
          origCols.push({ left: r2.left, width: r2.width, index: i2 });
          newColumns.push({ left: r2.left, index: i2, type: "before" });
          if (i2 === cols.length - 1) {
            newColumns.push({ left: r2.right, index: i2, type: "after" });
          }
        });
        columns.value = newColumns;
        originalCols.value = origCols;
      }
      const allRows = Array.prototype.slice.call(table.querySelectorAll("tr"));
      const newRows = [];
      const origRows = [];
      allRows.forEach((r2, i2) => {
        const rect = getBRect(r2);
        origRows.push({ top: rect.top, height: rect.height, index: i2 });
        newRows.push({ top: rect.top, index: i2, type: "before" });
        if (i2 === allRows.length - 1) {
          newRows.push({ top: rect.bottom, index: i2, type: "after" });
        }
      });
      rows.value = newRows;
      originalRows.value = origRows;
      updateSelectionState();
    };
    const updateSelectionState = () => {
      const editor = editorRef == null ? void 0 : editorRef.value;
      if (!editor)
        return;
      const sel = editor.state.selection;
      if (sel instanceof CellSelection) {
        if (sel.isColSelection && sel.isColSelection())
          ;
        else if (sel.isRowSelection && sel.isRowSelection())
          ;
      }
    };
    const isColSelected = (colIdx) => {
      return activeColIndices.value.includes(colIdx);
    };
    const isRowSelected = (rowIdx) => {
      return activeRowIndices.value.includes(rowIdx);
    };
    const startRowResize = (e2, index) => {
      isResizingRow.value = true;
      resizingRowIndex.value = index;
      startY = e2.clientY;
      startHeight = originalRows.value[index].height;
      document.addEventListener("mousemove", onRowResizeMove);
      document.addEventListener("mouseup", onRowResizeEnd);
      document.body.style.cursor = "row-resize";
      document.body.style.userSelect = "none";
    };
    const onRowResizeMove = (e2) => {
      var _a, _b, _c;
      if (!isResizingRow.value || resizingRowIndex.value === null)
        return;
      const delta = e2.clientY - startY;
      const newHeight = Math.max(30, startHeight + delta);
      const table = hoveredTable.value || ((_c = (_b = (_a = editorRef == null ? void 0 : editorRef.value) == null ? void 0 : _a.view) == null ? void 0 : _b.dom) == null ? void 0 : _c.querySelector("table"));
      if (table) {
        const row = table.querySelectorAll("tr")[resizingRowIndex.value];
        if (row) {
          row.style.setProperty("height", `${newHeight}px`, "important");
          const cells = row.querySelectorAll("td, th");
          cells.forEach((cell) => {
            cell.style.setProperty("height", `${newHeight}px`, "important");
            const pTags = cell.querySelectorAll("p");
            pTags.forEach((p2) => p2.style.setProperty("margin", "0", "important"));
          });
          updatePositions(table);
        }
      }
    };
    const onRowResizeEnd = (e2) => {
      var _a, _b;
      document.removeEventListener("mousemove", onRowResizeMove);
      document.removeEventListener("mouseup", onRowResizeEnd);
      document.body.style.cursor = "";
      document.body.style.userSelect = "";
      if (!isResizingRow.value || resizingRowIndex.value === null) {
        isResizingRow.value = false;
        resizingRowIndex.value = null;
        return;
      }
      const editor = editorRef == null ? void 0 : editorRef.value;
      const table = hoveredTable.value || ((_b = (_a = editor == null ? void 0 : editor.view) == null ? void 0 : _a.dom) == null ? void 0 : _b.querySelector("table"));
      if (editor && table) {
        const rowIndex = resizingRowIndex.value;
        const row = table.querySelectorAll("tr")[rowIndex];
        if (row) {
          const currentHeight = `${Math.max(30, startHeight + (e2.clientY - startY))}px`;
          row.style.removeProperty("height");
          const cells = row.querySelectorAll("td, th");
          cells.forEach((cell2) => {
            cell2.style.removeProperty("height");
            const pTags = cell2.querySelectorAll("p");
            pTags.forEach((p2) => p2.style.removeProperty("margin"));
          });
          const cell = row.children[0];
          if (cell) {
            try {
              const pos = editor.view.posAtDOM(cell, 0);
              const $pos = editor.view.state.doc.resolve(pos);
              let rowPos = -1;
              for (let d = $pos.depth; d > 0; d--) {
                if ($pos.node(d).type.name === "tableRow") {
                  rowPos = $pos.before(d);
                  break;
                }
              }
              if (rowPos !== -1) {
                const tr = editor.view.state.tr;
                const node = editor.view.state.doc.nodeAt(rowPos);
                if (node) {
                  tr.setNodeMarkup(rowPos, null, { ...node.attrs, height: currentHeight });
                  editor.view.dispatch(tr);
                }
              }
            } catch (err) {
              console.warn("Error setting row height", err);
            }
          }
        }
      }
      isResizingRow.value = false;
      resizingRowIndex.value = null;
      if (table)
        updatePositions(table);
    };
    const handleMouseMove = (e2) => {
      if (!(editorRef == null ? void 0 : editorRef.value))
        return;
      lastMouseX = e2.clientX;
      lastMouseY = e2.clientY;
      cancelHide();
      isOverControl.value = false;
      const target = e2.target;
      const table = target.closest("table");
      if (!table) {
        scheduleHide();
        return;
      }
      hoveredTable.value = table;
      isHoveringTable.value = true;
      updatePositions(table);
    };
    const handleScroll = () => {
      if (isHoveringTable.value && hoveredTable.value) {
        updatePositions(hoveredTable.value);
        showTableMenu.value = false;
        showContextMenu.value = false;
      }
    };
    const handleMouseLeave = () => scheduleHide();
    const keepVisible = () => {
      cancelHide();
      isOverControl.value = true;
    };
    const cancelHide = () => {
      if (hideTimer) {
        clearTimeout(hideTimer);
        hideTimer = null;
      }
    };
    const onControlLeave = () => {
      isOverControl.value = false;
      scheduleHide();
    };
    const scheduleHide = () => {
      if (hideTimer)
        clearTimeout(hideTimer);
      hideTimer = setTimeout(() => {
        if (isOverControl.value || isResizingRow.value || showTableMenu.value || showContextMenu.value)
          return;
        const el = document.elementFromPoint(lastMouseX, lastMouseY);
        const stillOnAny = el && (!!el.closest("table") || !!el.closest(".WXE-tg-table-handle-container") || !!el.closest(".WXE-tg-col-headers") || !!el.closest(".WXE-tg-row-headers") || !!el.closest(".WXE-tg-col-dots") || !!el.closest(".WXE-tg-row-dots") || !!el.closest(".WXE-tg-row-resizers") || !!el.closest(".WXE-table-context-menu"));
        if (stillOnAny)
          return;
        tableRect.value = null;
        isHoveringTable.value = false;
        showTableMenu.value = false;
        showContextMenu.value = false;
        tableBubbleVisible.value = false;
        activeColIndices.value = [];
        activeRowIndices.value = [];
      }, 200);
    };
    const onEditorPointerDown = (e2) => {
      showContextMenu.value = false;
      if (!e2.target || !e2.target.closest(".WXE-table-options-menu")) {
        showTableMenu.value = false;
      }
    };
    const handleContextMenu = (e2) => {
      const target = e2.target;
      const table = target.closest("table");
      if (!table)
        return;
      const cell = target.closest("td, th");
      if (!cell)
        return;
      e2.preventDefault();
      contextMenuPos.value = { x: e2.clientX, y: e2.clientY };
      showContextMenu.value = true;
      keepVisible();
      focusCell(cell);
    };
    const toggleTableMenu = () => {
      var _a, _b;
      showTableMenu.value = !showTableMenu.value;
      if (showTableMenu.value) {
        tableBubbleVisible.value = true;
        const editor = editorRef == null ? void 0 : editorRef.value;
        if (!editor)
          return;
        const table = hoveredTable.value || ((_b = (_a = editor.view) == null ? void 0 : _a.dom) == null ? void 0 : _b.querySelector("table"));
        if (table) {
          const firstCell = table.querySelector("td, th");
          if (firstCell)
            focusCell(firstCell);
        }
      } else {
        tableBubbleVisible.value = false;
      }
    };
    const deleteTable = () => {
      var _a;
      (_a = editorRef.value) == null ? void 0 : _a.chain().focus().deleteTable().run();
      showTableMenu.value = false;
      showContextMenu.value = false;
      tableRect.value = null;
    };
    const toggleHeaderRow = () => {
      var _a;
      (_a = editorRef.value) == null ? void 0 : _a.chain().focus().toggleHeaderRow().run();
    };
    const toggleHeaderColumn = () => {
      var _a;
      (_a = editorRef.value) == null ? void 0 : _a.chain().focus().toggleHeaderColumn().run();
    };
    const distributeColumns = () => {
      const ed = editorRef.value;
      if (!ed)
        return;
      ed.chain().focus().command(({ tr, state }) => {
        let pos = -1;
        const { $from } = state.selection;
        for (let i2 = $from.depth; i2 > 0; i2--) {
          if ($from.node(i2).type.name === "table") {
            pos = $from.before(i2);
            break;
          }
        }
        if (pos !== -1) {
          const table = tr.doc.nodeAt(pos);
          if (table) {
            table.descendants((node, p2) => {
              if (node.type.name === "tableCell" || node.type.name === "tableHeader") {
                if (node.attrs.colwidth) {
                  tr.setNodeMarkup(pos + 1 + p2, null, { ...node.attrs, colwidth: null });
                }
              }
            });
          }
        }
        return true;
      }).run();
      showTableMenu.value = false;
      nextTick(refreshTableRect);
    };
    const clearTableContent = () => {
      const ed = editorRef.value;
      if (!ed)
        return;
      ed.chain().focus().command(({ tr, state }) => {
        const { $from } = state.selection;
        for (let i2 = $from.depth; i2 > 0; i2--) {
          if ($from.node(i2).type.name === "table") {
            const pos = $from.before(i2);
            const table = tr.doc.nodeAt(pos);
            if (table) {
              table.descendants((node, p2) => {
                if (node.type.name === "tableCell" || node.type.name === "tableHeader") {
                  const cellPos = pos + 1 + p2;
                  const cellNode = tr.doc.nodeAt(cellPos);
                  if (cellNode && cellNode.content.size > 0) {
                    tr.replaceWith(cellPos + 1, cellPos + cellNode.nodeSize - 1, state.schema.nodes.paragraph.create());
                  }
                }
              });
            }
            break;
          }
        }
        return true;
      }).run();
      showTableMenu.value = false;
      showContextMenu.value = false;
    };
    const focusCell = (cell) => {
      const editor = editorRef == null ? void 0 : editorRef.value;
      if (!editor)
        return;
      try {
        const pos = editor.view.posAtDOM(cell, 0);
        const { state } = editor.view;
        const sel = state.selection.constructor.near(state.doc.resolve(pos));
        editor.view.dispatch(state.tr.setSelection(sel));
      } catch {
        cell.click();
      }
    };
    const selectColumn = (index) => {
      var _a, _b;
      const editor = editorRef == null ? void 0 : editorRef.value;
      if (!editor)
        return;
      const table = hoveredTable.value || ((_b = (_a = editor.view) == null ? void 0 : _a.dom) == null ? void 0 : _b.querySelector("table"));
      if (!table)
        return;
      const firstRow = table.querySelector("tr");
      const cell = firstRow == null ? void 0 : firstRow.children[index];
      if (!cell)
        return;
      try {
        let pos = editor.view.posAtDOM(cell, 0);
        let $pos = editor.view.state.doc.resolve(pos);
        for (let d = $pos.depth; d > 0; d--) {
          if ($pos.node(d).type.name === "tableCell" || $pos.node(d).type.name === "tableHeader") {
            pos = $pos.before(d);
            break;
          }
        }
        const $cellPos = editor.view.state.doc.resolve(pos);
        const sel = CellSelection.colSelection($cellPos);
        editor.view.dispatch(editor.view.state.tr.setSelection(sel));
        editor.chain().focus().run();
        tableBubbleVisible.value = true;
        activeColIndices.value = [index];
        activeRowIndices.value = [];
      } catch (e2) {
        console.warn("Failed to select column", e2);
      }
    };
    const selectRow = (index) => {
      var _a, _b;
      const editor = editorRef == null ? void 0 : editorRef.value;
      if (!editor)
        return;
      const table = hoveredTable.value || ((_b = (_a = editor.view) == null ? void 0 : _a.dom) == null ? void 0 : _b.querySelector("table"));
      const row = table == null ? void 0 : table.querySelectorAll("tr")[index];
      const cell = row == null ? void 0 : row.children[0];
      if (!cell)
        return;
      try {
        let pos = editor.view.posAtDOM(cell, 0);
        let $pos = editor.view.state.doc.resolve(pos);
        for (let d = $pos.depth; d > 0; d--) {
          if ($pos.node(d).type.name === "tableCell" || $pos.node(d).type.name === "tableHeader") {
            pos = $pos.before(d);
            break;
          }
        }
        const $cellPos = editor.view.state.doc.resolve(pos);
        const sel = CellSelection.rowSelection($cellPos);
        editor.view.dispatch(editor.view.state.tr.setSelection(sel));
        editor.chain().focus().run();
        tableBubbleVisible.value = true;
        activeRowIndices.value = [index];
        activeColIndices.value = [];
      } catch (e2) {
        console.warn("Failed to select row", e2);
      }
    };
    const insertColumnAt = (col) => {
      var _a, _b;
      const editor = editorRef == null ? void 0 : editorRef.value;
      if (!editor)
        return;
      const table = hoveredTable.value || ((_b = (_a = editor.view) == null ? void 0 : _a.dom) == null ? void 0 : _b.querySelector("table"));
      if (!table)
        return;
      const firstRow = table.querySelector("tr");
      if (!firstRow)
        return;
      const cell = firstRow.children[col.index];
      if (cell) {
        focusCell(cell);
        if (col.type === "before") {
          editor.chain().focus().addColumnBefore().run();
        } else {
          editor.chain().focus().addColumnAfter().run();
        }
        nextTick(refreshTableRect);
      }
    };
    const insertRowAt = (rowItem) => {
      var _a, _b;
      const editor = editorRef == null ? void 0 : editorRef.value;
      if (!editor)
        return;
      const table = hoveredTable.value || ((_b = (_a = editor.view) == null ? void 0 : _a.dom) == null ? void 0 : _b.querySelector("table"));
      if (!table)
        return;
      const rowsNodes = Array.prototype.slice.call(table.querySelectorAll("tr"));
      const row = rowsNodes[rowItem.index];
      if (!row)
        return;
      const cell = row.children[0];
      if (cell) {
        focusCell(cell);
        if (rowItem.type === "before") {
          editor.chain().focus().addRowBefore().run();
        } else {
          editor.chain().focus().addRowAfter().run();
        }
        nextTick(refreshTableRect);
      }
    };
    const insertRowAbove = () => {
      var _a;
      (_a = editorRef.value) == null ? void 0 : _a.chain().focus().addRowBefore().run();
      showTableMenu.value = false;
      showContextMenu.value = false;
      nextTick(refreshTableRect);
    };
    const insertRowBelow = () => {
      var _a;
      (_a = editorRef.value) == null ? void 0 : _a.chain().focus().addRowAfter().run();
      showTableMenu.value = false;
      showContextMenu.value = false;
      nextTick(refreshTableRect);
    };
    const insertColLeft = () => {
      var _a;
      (_a = editorRef.value) == null ? void 0 : _a.chain().focus().addColumnBefore().run();
      showTableMenu.value = false;
      showContextMenu.value = false;
      nextTick(refreshTableRect);
    };
    const insertColRight = () => {
      var _a;
      (_a = editorRef.value) == null ? void 0 : _a.chain().focus().addColumnAfter().run();
      showTableMenu.value = false;
      showContextMenu.value = false;
      nextTick(refreshTableRect);
    };
    const deleteRow = () => {
      var _a;
      (_a = editorRef.value) == null ? void 0 : _a.chain().focus().deleteRow().run();
      showContextMenu.value = false;
      nextTick(refreshTableRect);
    };
    const deleteColumn = () => {
      var _a;
      (_a = editorRef.value) == null ? void 0 : _a.chain().focus().deleteColumn().run();
      showContextMenu.value = false;
      nextTick(refreshTableRect);
    };
    const mergeCells = () => {
      var _a;
      (_a = editorRef.value) == null ? void 0 : _a.chain().focus().mergeCells().run();
      showContextMenu.value = false;
      nextTick(refreshTableRect);
    };
    const splitCell = () => {
      var _a;
      (_a = editorRef.value) == null ? void 0 : _a.chain().focus().splitCell().run();
      showContextMenu.value = false;
      nextTick(refreshTableRect);
    };
    const setCellBg = (color) => {
      const ed = editorRef.value;
      if (!ed)
        return;
      ed.chain().focus().setCellAttribute("backgroundColor", color).run();
      showContextMenu.value = false;
    };
    const setTextAlign = (align) => {
      var _a;
      (_a = editorRef.value) == null ? void 0 : _a.chain().focus().setTextAlign(align).run();
      showContextMenu.value = false;
    };
    const setVerticalAlign = (align) => {
      var _a;
      (_a = editorRef.value) == null ? void 0 : _a.chain().focus().setCellAttribute("verticalAlign", align).run();
      showContextMenu.value = false;
    };
    const refreshTableRect = () => {
      var _a, _b, _c;
      const table = hoveredTable.value || ((_c = (_b = (_a = editorRef == null ? void 0 : editorRef.value) == null ? void 0 : _a.view) == null ? void 0 : _b.dom) == null ? void 0 : _c.querySelector("table"));
      if (table && isHoveringTable.value) {
        updatePositions(table);
      }
    };
    let editorDomRef = null;
    let scrollContainer = null;
    const attachListeners = () => {
      var _a, _b;
      const dom = ((_b = (_a = editorRef == null ? void 0 : editorRef.value) == null ? void 0 : _a.view) == null ? void 0 : _b.dom) ?? null;
      if (dom) {
        editorDomRef = dom;
        dom.addEventListener("mousemove", handleMouseMove);
        dom.addEventListener("mouseleave", handleMouseLeave);
        dom.addEventListener("pointerdown", onEditorPointerDown);
        dom.addEventListener("contextmenu", handleContextMenu);
        scrollContainer = window;
        if (scrollContainer) {
          scrollContainer.addEventListener("scroll", handleScroll, { capture: true, passive: true });
        }
      } else {
        setTimeout(attachListeners, 300);
      }
    };
    onMounted(() => attachListeners());
    onBeforeUnmount(() => {
      editorDomRef == null ? void 0 : editorDomRef.removeEventListener("mousemove", handleMouseMove);
      editorDomRef == null ? void 0 : editorDomRef.removeEventListener("mouseleave", handleMouseLeave);
      editorDomRef == null ? void 0 : editorDomRef.removeEventListener("pointerdown", onEditorPointerDown);
      editorDomRef == null ? void 0 : editorDomRef.removeEventListener("contextmenu", handleContextMenu);
      if (scrollContainer) {
        scrollContainer.removeEventListener("scroll", handleScroll, { capture: true });
      }
      if (hideTimer)
        clearTimeout(hideTimer);
    });
    return (_ctx, _cache) => {
      return openBlock(), createBlock(Teleport, { to: "body" }, [
        createVNode(Transition, { name: "wt-fade" }, {
          default: withCtx(() => [
            tableHandleStyle.value ? (openBlock(), createElementBlock("div", {
              key: 0,
              class: "WXE-tg-table-handle-container",
              style: normalizeStyle(tableHandleStyle.value),
              onMouseenter: keepVisible,
              onMouseleave: onControlLeave
            }, [
              createElementVNode("div", {
                class: normalizeClass(["WXE-tg-table-handle", { "is-active": showTableMenu.value }]),
                onPointerdown: _cache[0] || (_cache[0] = withModifiers(() => {
                }, ["stop"])),
                onClick: withModifiers(toggleTableMenu, ["stop"]),
                title: "表格选项"
              }, [..._cache[48] || (_cache[48] = [
                createElementVNode("svg", {
                  class: "table-icon",
                  width: "14",
                  height: "14",
                  viewBox: "0 0 24 24",
                  fill: "none",
                  xmlns: "http://www.w3.org/2000/svg"
                }, [
                  createElementVNode("path", {
                    d: "M19.5 4.25v15.5H4V4.25h15.5ZM4 2.25a2 2 0 0 0-2 2v15.5a2 2 0 0 0 2 2h15.5a2 2 0 0 0 2-2V4.25a2 2 0 0 0-2-2H4Z",
                    fill: "currentColor"
                  }),
                  createElementVNode("path", {
                    d: "M9.997 4.25v3.835H19.5v2H9.997v3.83H19.5v2H9.997v3.835h-2v-3.835H4v-2h3.997v-3.83H4v-2h3.997V4.25h2Z",
                    fill: "currentColor"
                  })
                ], -1),
                createElementVNode("svg", {
                  class: "drag-icon",
                  width: "14",
                  height: "14",
                  viewBox: "0 0 24 24",
                  fill: "none",
                  xmlns: "http://www.w3.org/2000/svg"
                }, [
                  createElementVNode("path", {
                    d: "M8.25 6.5a1.75 1.75 0 1 0 0-3.5 1.75 1.75 0 0 0 0 3.5Zm0 7.25a1.75 1.75 0 1 0 0-3.5 1.75 1.75 0 0 0 0 3.5Zm1.75 5.5a1.75 1.75 0 1 1-3.5 0 1.75 1.75 0 0 1 3.5 0ZM14.753 6.5a1.75 1.75 0 1 0 0-3.5 1.75 1.75 0 0 0 0 3.5ZM16.5 12a1.75 1.75 0 1 1-3.5 0 1.75 1.75 0 0 1 3.5 0Zm-1.747 9a1.75 1.75 0 1 0 0-3.5 1.75 1.75 0 0 0 0 3.5Z",
                    fill: "currentColor"
                  })
                ], -1)
              ])], 34),
              withDirectives(createElementVNode("div", {
                class: "WXE-table-options-menu",
                onPointerdown: _cache[13] || (_cache[13] = withModifiers(() => {
                }, ["stop"])),
                onClick: _cache[14] || (_cache[14] = withModifiers(() => {
                }, ["stop"]))
              }, [
                createElementVNode("div", {
                  class: "dropdown-item toggle-item",
                  onMousedown: _cache[1] || (_cache[1] = withModifiers(() => {
                  }, ["prevent"])),
                  onClick: toggleHeaderRow
                }, [
                  _cache[49] || (_cache[49] = createElementVNode("span", null, "标题行", -1)),
                  createElementVNode("div", {
                    class: normalizeClass(["toggle-switch", { "is-active": isHeaderRowActive.value }])
                  }, null, 2)
                ], 32),
                createElementVNode("div", {
                  class: "dropdown-item toggle-item",
                  onMousedown: _cache[2] || (_cache[2] = withModifiers(() => {
                  }, ["prevent"])),
                  onClick: toggleHeaderColumn
                }, [
                  _cache[50] || (_cache[50] = createElementVNode("span", null, "标题列", -1)),
                  createElementVNode("div", {
                    class: normalizeClass(["toggle-switch", { "is-active": isHeaderColActive.value }])
                  }, null, 2)
                ], 32),
                createElementVNode("div", {
                  class: "dropdown-item",
                  onMousedown: _cache[3] || (_cache[3] = withModifiers(() => {
                  }, ["prevent"])),
                  onClick: distributeColumns
                }, [..._cache[51] || (_cache[51] = [
                  createElementVNode("span", null, "均分列宽", -1)
                ])], 32),
                _cache[60] || (_cache[60] = createElementVNode("div", { class: "divider-horizontal" }, null, -1)),
                createElementVNode("div", {
                  class: "dropdown-item",
                  onMousedown: _cache[4] || (_cache[4] = withModifiers(() => {
                  }, ["prevent"])),
                  onClick: insertRowAbove
                }, [..._cache[52] || (_cache[52] = [
                  createElementVNode("span", null, "在上方插入行", -1)
                ])], 32),
                createElementVNode("div", {
                  class: "dropdown-item",
                  onMousedown: _cache[5] || (_cache[5] = withModifiers(() => {
                  }, ["prevent"])),
                  onClick: insertRowBelow
                }, [..._cache[53] || (_cache[53] = [
                  createElementVNode("span", null, "在下方插入行", -1)
                ])], 32),
                createElementVNode("div", {
                  class: "dropdown-item",
                  onMousedown: _cache[6] || (_cache[6] = withModifiers(() => {
                  }, ["prevent"])),
                  onClick: insertColLeft
                }, [..._cache[54] || (_cache[54] = [
                  createElementVNode("span", null, "在左侧插入列", -1)
                ])], 32),
                createElementVNode("div", {
                  class: "dropdown-item",
                  onMousedown: _cache[7] || (_cache[7] = withModifiers(() => {
                  }, ["prevent"])),
                  onClick: insertColRight
                }, [..._cache[55] || (_cache[55] = [
                  createElementVNode("span", null, "在右侧插入列", -1)
                ])], 32),
                _cache[61] || (_cache[61] = createElementVNode("div", { class: "divider-horizontal" }, null, -1)),
                createElementVNode("div", {
                  class: "dropdown-item has-submenu",
                  onMouseenter: _cache[9] || (_cache[9] = ($event) => showAddBelow.value = true),
                  onMouseleave: _cache[10] || (_cache[10] = ($event) => showAddBelow.value = false)
                }, [
                  _cache[56] || (_cache[56] = createElementVNode("span", null, "在下方添加", -1)),
                  _cache[57] || (_cache[57] = createElementVNode("svg", {
                    width: "12",
                    height: "12",
                    viewBox: "0 0 24 24",
                    fill: "none",
                    stroke: "currentColor",
                    "stroke-width": "2"
                  }, [
                    createElementVNode("polyline", { points: "9 18 15 12 9 6" })
                  ], -1)),
                  withDirectives(createElementVNode("div", _hoisted_1$3, [
                    createVNode(BlockMenuContent, {
                      editor: unref(editorRef),
                      visible: showAddBelow.value,
                      onClose: _cache[8] || (_cache[8] = ($event) => {
                        showTableMenu.value = false;
                        showAddBelow.value = false;
                      })
                    }, null, 8, ["editor", "visible"])
                  ], 512), [
                    [vShow, showAddBelow.value]
                  ])
                ], 32),
                createElementVNode("div", {
                  class: "dropdown-item",
                  onMousedown: _cache[11] || (_cache[11] = withModifiers(() => {
                  }, ["prevent"])),
                  onClick: clearTableContent
                }, [..._cache[58] || (_cache[58] = [
                  createElementVNode("span", null, "清空表格内容", -1)
                ])], 32),
                _cache[62] || (_cache[62] = createElementVNode("div", { class: "divider-horizontal" }, null, -1)),
                createElementVNode("div", {
                  class: "dropdown-item danger",
                  onMousedown: _cache[12] || (_cache[12] = withModifiers(() => {
                  }, ["prevent"])),
                  onClick: deleteTable
                }, [..._cache[59] || (_cache[59] = [
                  createElementVNode("span", null, "删除表格", -1)
                ])], 32)
              ], 544), [
                [vShow, showTableMenu.value]
              ])
            ], 36)) : createCommentVNode("", true)
          ]),
          _: 1
        }),
        createVNode(Transition, { name: "wt-fade" }, {
          default: withCtx(() => [
            unref(tableRect) && isHoveringTable.value ? (openBlock(), createElementBlock("div", _hoisted_2$3, [
              (openBlock(true), createElementBlock(Fragment$1, null, renderList(originalCols.value, (col, i2) => {
                return openBlock(), createElementBlock("div", {
                  key: "col-header-" + i2,
                  class: normalizeClass(["col-header-tab-wrapper", { "is-hover": hoveredHeaderCol.value === i2 }]),
                  style: normalizeStyle({ position: "fixed", left: `${col.left}px`, top: `${unref(tableRect).top - 14}px`, width: `${col.width}px`, height: "14px" }),
                  onMouseenter: ($event) => {
                    hoveredHeaderCol.value = i2;
                    keepVisible();
                  },
                  onMouseleave: _cache[15] || (_cache[15] = ($event) => {
                    hoveredHeaderCol.value = null;
                    onControlLeave();
                  }),
                  onClick: withModifiers(($event) => selectColumn(i2), ["stop"])
                }, [
                  createElementVNode("div", {
                    class: normalizeClass(["col-header-tab", {
                      "is-selected": isColSelected(i2),
                      "is-hover": hoveredHeaderCol.value === i2,
                      "first-col": i2 === 0,
                      "last-col": i2 === originalCols.value.length - 1
                    }])
                  }, null, 2),
                  hoveredHeaderCol.value === i2 ? (openBlock(), createElementBlock("div", _hoisted_4$2, [..._cache[63] || (_cache[63] = [
                    createElementVNode("span", null, "点击选中该列", -1),
                    createElementVNode("div", { class: "tooltip-arrow-down" }, null, -1)
                  ])])) : createCommentVNode("", true)
                ], 46, _hoisted_3$2);
              }), 128))
            ])) : createCommentVNode("", true)
          ]),
          _: 1
        }),
        createVNode(Transition, { name: "wt-fade" }, {
          default: withCtx(() => [
            unref(tableRect) && isHoveringTable.value ? (openBlock(), createElementBlock("div", _hoisted_5$1, [
              (openBlock(true), createElementBlock(Fragment$1, null, renderList(originalRows.value, (row, i2) => {
                return openBlock(), createElementBlock("div", {
                  key: "row-header-" + i2,
                  class: normalizeClass(["row-header-tab-wrapper", { "is-hover": hoveredHeaderRow.value === i2 }]),
                  style: normalizeStyle({ position: "fixed", left: `${unref(tableRect).left - 14}px`, top: `${row.top}px`, width: "14px", height: `${row.height}px` }),
                  onMouseenter: ($event) => {
                    hoveredHeaderRow.value = i2;
                    keepVisible();
                  },
                  onMouseleave: _cache[16] || (_cache[16] = ($event) => {
                    hoveredHeaderRow.value = null;
                    onControlLeave();
                  }),
                  onClick: withModifiers(($event) => selectRow(i2), ["stop"])
                }, [
                  createElementVNode("div", {
                    class: normalizeClass(["row-header-tab", {
                      "is-selected": isRowSelected(i2),
                      "is-hover": hoveredHeaderRow.value === i2,
                      "first-row": i2 === 0,
                      "last-row": i2 === originalRows.value.length - 1
                    }])
                  }, null, 2),
                  hoveredHeaderRow.value === i2 ? (openBlock(), createElementBlock("div", _hoisted_7$1, [..._cache[64] || (_cache[64] = [
                    createElementVNode("span", null, "点击选中该行", -1),
                    createElementVNode("div", { class: "tooltip-arrow-right" }, null, -1)
                  ])])) : createCommentVNode("", true)
                ], 46, _hoisted_6$1);
              }), 128))
            ])) : createCommentVNode("", true)
          ]),
          _: 1
        }),
        createVNode(Transition, { name: "wt-fade" }, {
          default: withCtx(() => [
            unref(tableRect) && isHoveringTable.value ? (openBlock(), createElementBlock("div", _hoisted_8$1, [
              (openBlock(true), createElementBlock(Fragment$1, null, renderList(columns.value, (col, i2) => {
                return openBlock(), createElementBlock("div", {
                  key: "col-insert-" + i2,
                  class: "col-insert-hotzone",
                  style: normalizeStyle({ position: "fixed", left: `${col.left - 8}px`, top: `${unref(tableRect).top - 20}px`, width: "16px", height: "16px" }),
                  onMouseenter: ($event) => {
                    hoveredColIndex.value = i2;
                    keepVisible();
                  },
                  onMouseleave: _cache[17] || (_cache[17] = ($event) => {
                    hoveredColIndex.value = null;
                    onControlLeave();
                  }),
                  onClick: withModifiers(($event) => insertColumnAt(col), ["stop"])
                }, [
                  withDirectives(createElementVNode("div", _hoisted_10$1, null, 512), [
                    [vShow, hoveredColIndex.value !== i2]
                  ]),
                  withDirectives(createElementVNode("div", _hoisted_11$1, [..._cache[65] || (_cache[65] = [
                    createElementVNode("svg", {
                      width: "10",
                      height: "10",
                      viewBox: "0 0 24 24",
                      fill: "none",
                      stroke: "currentColor",
                      "stroke-width": "2.5",
                      "stroke-linecap": "round"
                    }, [
                      createElementVNode("line", {
                        x1: "12",
                        y1: "5",
                        x2: "12",
                        y2: "19"
                      }),
                      createElementVNode("line", {
                        x1: "5",
                        y1: "12",
                        x2: "19",
                        y2: "12"
                      })
                    ], -1),
                    createElementVNode("div", { class: "feishu-tooltip feishu-tooltip-top" }, [
                      createElementVNode("span", null, "插入列"),
                      createElementVNode("div", { class: "tooltip-arrow-down" })
                    ], -1)
                  ])], 512), [
                    [vShow, hoveredColIndex.value === i2]
                  ])
                ], 44, _hoisted_9$1);
              }), 128)),
              hoveredColIndex.value !== null && columns.value[hoveredColIndex.value] ? (openBlock(), createElementBlock("div", {
                key: 0,
                class: "insert-guideline-vertical",
                style: normalizeStyle({
                  position: "fixed",
                  left: `${columns.value[hoveredColIndex.value].left - 1}px`,
                  top: `${unref(tableRect).top}px`,
                  width: "2px",
                  height: `${unref(tableRect).height}px`
                })
              }, null, 4)) : createCommentVNode("", true)
            ])) : createCommentVNode("", true)
          ]),
          _: 1
        }),
        createVNode(Transition, { name: "wt-fade" }, {
          default: withCtx(() => [
            unref(tableRect) && isHoveringTable.value ? (openBlock(), createElementBlock("div", _hoisted_12$1, [
              (openBlock(true), createElementBlock(Fragment$1, null, renderList(rows.value, (row, i2) => {
                return openBlock(), createElementBlock("div", {
                  key: "row-insert-" + i2,
                  class: "row-insert-hotzone",
                  style: normalizeStyle({ position: "fixed", left: `${unref(tableRect).left - 20}px`, top: `${row.top - 8}px`, width: "16px", height: "16px" }),
                  onMouseenter: ($event) => {
                    hoveredRowIndex.value = i2;
                    keepVisible();
                  },
                  onMouseleave: _cache[18] || (_cache[18] = ($event) => {
                    hoveredRowIndex.value = null;
                    onControlLeave();
                  }),
                  onClick: withModifiers(($event) => insertRowAt(row), ["stop"])
                }, [
                  withDirectives(createElementVNode("div", _hoisted_14$1, null, 512), [
                    [vShow, hoveredRowIndex.value !== i2]
                  ]),
                  withDirectives(createElementVNode("div", _hoisted_15$1, [..._cache[66] || (_cache[66] = [
                    createElementVNode("svg", {
                      width: "10",
                      height: "10",
                      viewBox: "0 0 24 24",
                      fill: "none",
                      stroke: "currentColor",
                      "stroke-width": "2.5",
                      "stroke-linecap": "round"
                    }, [
                      createElementVNode("line", {
                        x1: "12",
                        y1: "5",
                        x2: "12",
                        y2: "19"
                      }),
                      createElementVNode("line", {
                        x1: "5",
                        y1: "12",
                        x2: "19",
                        y2: "12"
                      })
                    ], -1),
                    createElementVNode("div", { class: "feishu-tooltip feishu-tooltip-right" }, [
                      createElementVNode("span", null, "插入行"),
                      createElementVNode("div", { class: "tooltip-arrow-left" })
                    ], -1)
                  ])], 512), [
                    [vShow, hoveredRowIndex.value === i2]
                  ])
                ], 44, _hoisted_13$1);
              }), 128)),
              hoveredRowIndex.value !== null && rows.value[hoveredRowIndex.value] ? (openBlock(), createElementBlock("div", {
                key: 0,
                class: "insert-guideline-horizontal",
                style: normalizeStyle({
                  position: "fixed",
                  left: `${unref(tableRect).left}px`,
                  top: `${rows.value[hoveredRowIndex.value].top - 1}px`,
                  height: "2px",
                  width: `${unref(tableRect).width}px`
                })
              }, null, 4)) : createCommentVNode("", true)
            ])) : createCommentVNode("", true)
          ]),
          _: 1
        }),
        createVNode(Transition, { name: "wt-fade" }, {
          default: withCtx(() => [
            unref(tableRect) && isHoveringTable.value ? (openBlock(), createElementBlock("div", _hoisted_16$1, [
              (openBlock(true), createElementBlock(Fragment$1, null, renderList(originalRows.value, (row, i2) => {
                return openBlock(), createElementBlock("div", {
                  key: "row-resizer-" + i2,
                  class: normalizeClass(["inner-row-resize-handle", { "is-resizing": isResizingRow.value && resizingRowIndex.value === i2 }]),
                  style: normalizeStyle({ position: "fixed", left: `${unref(tableRect).left}px`, top: `${row.top + row.height - 3}px`, width: `${unref(tableRect).width}px`, height: "6px" }),
                  onMouseenter: keepVisible,
                  onMouseleave: onControlLeave,
                  onMousedown: withModifiers(($event) => startRowResize($event, i2), ["stop", "prevent"])
                }, [..._cache[67] || (_cache[67] = [
                  createElementVNode("div", { class: "row-resizer-line" }, null, -1)
                ])], 46, _hoisted_17$1);
              }), 128))
            ])) : createCommentVNode("", true)
          ]),
          _: 1
        }),
        createVNode(Transition, { name: "wt-fade" }, {
          default: withCtx(() => [
            showContextMenu.value ? (openBlock(), createElementBlock("div", {
              key: 0,
              class: "WXE-table-context-menu",
              style: normalizeStyle({ position: "fixed", left: `${contextMenuPos.value.x}px`, top: `${contextMenuPos.value.y}px` }),
              onPointerdown: _cache[46] || (_cache[46] = withModifiers(() => {
              }, ["stop"])),
              onClick: _cache[47] || (_cache[47] = withModifiers(() => {
              }, ["stop"]))
            }, [
              createElementVNode("div", {
                class: "dropdown-item",
                onMousedown: _cache[19] || (_cache[19] = withModifiers(() => {
                }, ["prevent"])),
                onClick: insertRowAbove
              }, [..._cache[68] || (_cache[68] = [
                createElementVNode("span", null, "在上方插入 1 行", -1)
              ])], 32),
              createElementVNode("div", {
                class: "dropdown-item",
                onMousedown: _cache[20] || (_cache[20] = withModifiers(() => {
                }, ["prevent"])),
                onClick: insertRowBelow
              }, [..._cache[69] || (_cache[69] = [
                createElementVNode("span", null, "在下方插入 1 行", -1)
              ])], 32),
              createElementVNode("div", {
                class: "dropdown-item",
                onMousedown: _cache[21] || (_cache[21] = withModifiers(() => {
                }, ["prevent"])),
                onClick: insertColLeft
              }, [..._cache[70] || (_cache[70] = [
                createElementVNode("span", null, "在左侧插入 1 列", -1)
              ])], 32),
              createElementVNode("div", {
                class: "dropdown-item",
                onMousedown: _cache[22] || (_cache[22] = withModifiers(() => {
                }, ["prevent"])),
                onClick: insertColRight
              }, [..._cache[71] || (_cache[71] = [
                createElementVNode("span", null, "在右侧插入 1 列", -1)
              ])], 32),
              _cache[83] || (_cache[83] = createElementVNode("div", { class: "divider-horizontal" }, null, -1)),
              createElementVNode("div", {
                class: normalizeClass(["dropdown-item", { "is-disabled": !canMergeCells.value }]),
                onMousedown: _cache[23] || (_cache[23] = withModifiers(($event) => canMergeCells.value && mergeCells(), ["prevent"]))
              }, [..._cache[72] || (_cache[72] = [
                createElementVNode("span", null, "合并单元格", -1)
              ])], 34),
              createElementVNode("div", {
                class: normalizeClass(["dropdown-item", { "is-disabled": !canSplitCell.value }]),
                onMousedown: _cache[24] || (_cache[24] = withModifiers(($event) => canSplitCell.value && splitCell(), ["prevent"]))
              }, [..._cache[73] || (_cache[73] = [
                createElementVNode("span", null, "拆分单元格", -1)
              ])], 34),
              _cache[84] || (_cache[84] = createElementVNode("div", { class: "divider-horizontal" }, null, -1)),
              createElementVNode("div", _hoisted_18$1, [
                _cache[75] || (_cache[75] = createElementVNode("div", { class: "context-section-label" }, "单元格背景色", -1)),
                createElementVNode("div", _hoisted_19$1, [
                  (openBlock(), createElementBlock(Fragment$1, null, renderList(feishuCellBgColors, (c2) => {
                    return createElementVNode("div", {
                      key: "feishu-bg-" + c2.color,
                      class: "feishu-color-circle",
                      style: normalizeStyle({ backgroundColor: c2.color }),
                      title: c2.label,
                      onMousedown: _cache[25] || (_cache[25] = withModifiers(() => {
                      }, ["prevent"])),
                      onClick: ($event) => setCellBg(c2.color)
                    }, null, 44, _hoisted_20$1);
                  }), 64)),
                  createElementVNode("div", {
                    class: "feishu-color-circle reset-circle",
                    title: "清除背景",
                    onMousedown: _cache[26] || (_cache[26] = withModifiers(() => {
                    }, ["prevent"])),
                    onClick: _cache[27] || (_cache[27] = ($event) => setCellBg(null))
                  }, [..._cache[74] || (_cache[74] = [
                    createElementVNode("svg", {
                      width: "10",
                      height: "10",
                      viewBox: "0 0 24 24",
                      fill: "none",
                      stroke: "currentColor",
                      "stroke-width": "2.5"
                    }, [
                      createElementVNode("line", {
                        x1: "18",
                        y1: "6",
                        x2: "6",
                        y2: "18"
                      }),
                      createElementVNode("line", {
                        x1: "6",
                        y1: "6",
                        x2: "18",
                        y2: "18"
                      })
                    ], -1)
                  ])], 32)
                ])
              ]),
              _cache[85] || (_cache[85] = createElementVNode("div", { class: "divider-horizontal" }, null, -1)),
              createElementVNode("div", {
                class: "dropdown-item has-submenu",
                onMouseenter: _cache[40] || (_cache[40] = ($event) => showAlignSub.value = true),
                onMouseleave: _cache[41] || (_cache[41] = ($event) => showAlignSub.value = false)
              }, [
                _cache[77] || (_cache[77] = createElementVNode("span", null, "对齐方式", -1)),
                _cache[78] || (_cache[78] = createElementVNode("svg", {
                  width: "12",
                  height: "12",
                  viewBox: "0 0 24 24",
                  fill: "none",
                  stroke: "currentColor",
                  "stroke-width": "2"
                }, [
                  createElementVNode("polyline", { points: "9 18 15 12 9 6" })
                ], -1)),
                withDirectives(createElementVNode("div", _hoisted_21$1, [
                  createElementVNode("div", {
                    class: "dropdown-item",
                    onMousedown: _cache[28] || (_cache[28] = withModifiers(() => {
                    }, ["prevent"])),
                    onClick: _cache[29] || (_cache[29] = ($event) => setTextAlign("left"))
                  }, "左对齐", 32),
                  createElementVNode("div", {
                    class: "dropdown-item",
                    onMousedown: _cache[30] || (_cache[30] = withModifiers(() => {
                    }, ["prevent"])),
                    onClick: _cache[31] || (_cache[31] = ($event) => setTextAlign("center"))
                  }, "居中对齐", 32),
                  createElementVNode("div", {
                    class: "dropdown-item",
                    onMousedown: _cache[32] || (_cache[32] = withModifiers(() => {
                    }, ["prevent"])),
                    onClick: _cache[33] || (_cache[33] = ($event) => setTextAlign("right"))
                  }, "右对齐", 32),
                  _cache[76] || (_cache[76] = createElementVNode("div", { class: "divider-horizontal" }, null, -1)),
                  createElementVNode("div", {
                    class: "dropdown-item",
                    onMousedown: _cache[34] || (_cache[34] = withModifiers(() => {
                    }, ["prevent"])),
                    onClick: _cache[35] || (_cache[35] = ($event) => setVerticalAlign("top"))
                  }, "顶部对齐", 32),
                  createElementVNode("div", {
                    class: "dropdown-item",
                    onMousedown: _cache[36] || (_cache[36] = withModifiers(() => {
                    }, ["prevent"])),
                    onClick: _cache[37] || (_cache[37] = ($event) => setVerticalAlign("middle"))
                  }, "垂直居中", 32),
                  createElementVNode("div", {
                    class: "dropdown-item",
                    onMousedown: _cache[38] || (_cache[38] = withModifiers(() => {
                    }, ["prevent"])),
                    onClick: _cache[39] || (_cache[39] = ($event) => setVerticalAlign("bottom"))
                  }, "底部对齐", 32)
                ], 512), [
                  [vShow, showAlignSub.value]
                ])
              ], 32),
              _cache[86] || (_cache[86] = createElementVNode("div", { class: "divider-horizontal" }, null, -1)),
              createElementVNode("div", {
                class: "dropdown-item",
                onMousedown: _cache[42] || (_cache[42] = withModifiers(() => {
                }, ["prevent"])),
                onClick: deleteRow
              }, [..._cache[79] || (_cache[79] = [
                createElementVNode("span", null, "删除当前行", -1)
              ])], 32),
              createElementVNode("div", {
                class: "dropdown-item",
                onMousedown: _cache[43] || (_cache[43] = withModifiers(() => {
                }, ["prevent"])),
                onClick: deleteColumn
              }, [..._cache[80] || (_cache[80] = [
                createElementVNode("span", null, "删除当前列", -1)
              ])], 32),
              createElementVNode("div", {
                class: "dropdown-item",
                onMousedown: _cache[44] || (_cache[44] = withModifiers(() => {
                }, ["prevent"])),
                onClick: clearTableContent
              }, [..._cache[81] || (_cache[81] = [
                createElementVNode("span", null, "清空表格内容", -1)
              ])], 32),
              _cache[87] || (_cache[87] = createElementVNode("div", { class: "divider-horizontal" }, null, -1)),
              createElementVNode("div", {
                class: "dropdown-item danger",
                onMousedown: _cache[45] || (_cache[45] = withModifiers(() => {
                }, ["prevent"])),
                onClick: deleteTable
              }, [..._cache[82] || (_cache[82] = [
                createElementVNode("span", null, "删除表格", -1)
              ])], 32)
            ], 36)) : createCommentVNode("", true)
          ]),
          _: 1
        })
      ]);
    };
  }
});
const TableOverlay_vue_vue_type_style_index_0_scoped_e04c9466_lang = "";
const TableOverlay = /* @__PURE__ */ _export_sfc(_sfc_main$4, [["__scopeId", "data-v-e04c9466"]]);
const _sfc_main$3 = /* @__PURE__ */ defineComponent({
  __name: "BlockMenu",
  setup(__props) {
    const editorRef = inject("editor");
    const editor = editorRef;
    const isOpen = ref(false);
    let closeTimer = null;
    const tippyOptions = {
      duration: 100,
      placement: "left",
      offset: [0, 8],
      // 挂到 body，避免外层编辑区或宿主项目容器裁切弹层。
      appendTo: () => document.body,
      // 用 fixed 避免浮层超出视口时把 body 的滚动高度撑大。
      popperOptions: {
        strategy: "fixed"
      }
    };
    const clearCloseTimer = () => {
      if (closeTimer) {
        clearTimeout(closeTimer);
        closeTimer = null;
      }
    };
    const openMenu = () => {
      var _a;
      if (!((_a = editor.value) == null ? void 0 : _a.isFocused))
        return;
      clearCloseTimer();
      isOpen.value = true;
    };
    const scheduleCloseMenu = () => {
      clearCloseTimer();
      closeTimer = setTimeout(() => {
        isOpen.value = false;
        closeTimer = null;
      }, 180);
    };
    const closeMenu = () => {
      clearCloseTimer();
      isOpen.value = false;
    };
    const tableBubbleVisible = inject("tableBubbleVisible", ref(false));
    const shouldShow = ({ view, state }) => {
      var _a, _b;
      if (tableBubbleVisible.value) {
        isOpen.value = false;
        return false;
      }
      if (!((_a = view == null ? void 0 : view.hasFocus) == null ? void 0 : _a.call(view)) || !((_b = editor.value) == null ? void 0 : _b.isEditable)) {
        isOpen.value = false;
        return false;
      }
      const { selection } = state;
      const { $anchor, empty } = selection;
      if (!empty) {
        isOpen.value = false;
        return false;
      }
      const isTextBlock = $anchor.parent.isTextblock;
      const isCode = $anchor.parent.type.spec.code;
      const isEmptyContent = $anchor.parent.content.size === 0;
      if (isTextBlock && !isCode && isEmptyContent) {
        return true;
      }
      isOpen.value = false;
      return false;
    };
    onBeforeUnmount(() => {
      clearCloseTimer();
    });
    return (_ctx, _cache) => {
      return unref(editor) ? (openBlock(), createBlock(unref(FloatingMenu), {
        key: 0,
        editor: unref(editor),
        "tippy-options": tippyOptions,
        class: "WXE-block-menu-wrapper",
        "should-show": shouldShow
      }, {
        default: withCtx(() => [
          createElementVNode("div", {
            class: "menu-hover-container",
            onMouseenter: openMenu,
            onMouseleave: scheduleCloseMenu
          }, [
            _cache[0] || (_cache[0] = createElementVNode("div", { class: "plus-button-container" }, [
              createElementVNode("button", {
                type: "button",
                class: "plus-button"
              }, [
                createElementVNode("svg", {
                  width: "14",
                  height: "14",
                  viewBox: "0 0 24 24",
                  fill: "none",
                  stroke: "currentColor",
                  "stroke-width": "2",
                  "stroke-linecap": "round",
                  "stroke-linejoin": "round"
                }, [
                  createElementVNode("line", {
                    x1: "12",
                    y1: "5",
                    x2: "12",
                    y2: "19"
                  }),
                  createElementVNode("line", {
                    x1: "5",
                    y1: "12",
                    x2: "19",
                    y2: "12"
                  })
                ])
              ])
            ], -1)),
            withDirectives(createVNode(BlockMenuContent, {
              editor: unref(editor),
              visible: isOpen.value,
              onClose: closeMenu,
              onHoverEnter: openMenu,
              onHoverLeave: scheduleCloseMenu
            }, null, 8, ["editor", "visible"]), [
              [vShow, isOpen.value]
            ])
          ], 32)
        ]),
        _: 1
      }, 8, ["editor"])) : createCommentVNode("", true);
    };
  }
});
const BlockMenu_vue_vue_type_style_index_0_scoped_b26b8fc1_lang = "";
const BlockMenu = /* @__PURE__ */ _export_sfc(_sfc_main$3, [["__scopeId", "data-v-b26b8fc1"]]);
const _hoisted_1$2 = { class: "menu-inner" };
const _hoisted_2$2 = { class: "dropdown-menu" };
const _hoisted_3$1 = { class: "dropdown-menu align-menu" };
const _hoisted_4$1 = {
  key: 0,
  class: "check-icon",
  width: "16",
  height: "16",
  viewBox: "0 0 24 24",
  fill: "none",
  stroke: "currentColor",
  "stroke-width": "2"
};
const _hoisted_5 = {
  key: 0,
  class: "check-icon",
  width: "16",
  height: "16",
  viewBox: "0 0 24 24",
  fill: "none",
  stroke: "currentColor",
  "stroke-width": "2"
};
const _hoisted_6 = {
  key: 0,
  class: "check-icon",
  width: "16",
  height: "16",
  viewBox: "0 0 24 24",
  fill: "none",
  stroke: "currentColor",
  "stroke-width": "2"
};
const _hoisted_7 = {
  key: 0,
  class: "check-icon",
  width: "16",
  height: "16",
  viewBox: "0 0 24 24",
  fill: "none",
  stroke: "currentColor",
  "stroke-width": "2"
};
const _hoisted_8 = {
  key: 0,
  class: "check-icon",
  width: "16",
  height: "16",
  viewBox: "0 0 24 24",
  fill: "none",
  stroke: "currentColor",
  "stroke-width": "2"
};
const _hoisted_9 = {
  key: 0,
  class: "check-icon",
  width: "16",
  height: "16",
  viewBox: "0 0 24 24",
  fill: "none",
  stroke: "currentColor",
  "stroke-width": "2"
};
const _hoisted_10 = {
  key: 0,
  class: "check-icon",
  width: "16",
  height: "16",
  viewBox: "0 0 24 24",
  fill: "none",
  stroke: "currentColor",
  "stroke-width": "2"
};
const _hoisted_11 = {
  key: 0,
  class: "align-message",
  role: "status"
};
const _hoisted_12 = {
  key: 1,
  class: "WXE-bubble-tag-group"
};
const _hoisted_13 = ["onClick"];
const _hoisted_14 = { class: "dropdown-menu color-menu" };
const _hoisted_15 = { class: "color-section" };
const _hoisted_16 = { class: "color-grid" };
const _hoisted_17 = ["onClick"];
const _hoisted_18 = { class: "color-section" };
const _hoisted_19 = { class: "color-grid" };
const _hoisted_20 = ["onClick"];
const _hoisted_21 = { class: "dropdown-menu color-menu" };
const _hoisted_22 = { class: "color-section" };
const _hoisted_23 = { class: "color-grid" };
const _hoisted_24 = ["title", "onClick"];
const _hoisted_25 = ["disabled"];
const _hoisted_26 = {
  width: "16",
  height: "16",
  viewBox: "0 0 24 24",
  fill: "none",
  stroke: "currentColor",
  "stroke-width": "2",
  "stroke-linecap": "round",
  "stroke-linejoin": "round"
};
const _hoisted_27 = {
  key: 0,
  d: "M9 3v18M15 3v18",
  "stroke-dasharray": "2 2"
};
const _hoisted_28 = {
  key: 1,
  d: "M15 12H9M11 10l-2 2 2 2M13 10l2 2-2 2"
};
const _hoisted_29 = {
  key: 2,
  d: "M15 12H9"
};
const _hoisted_30 = ["disabled"];
const _hoisted_31 = { class: "dropdown-menu table-ops-menu" };
const BUBBLE_MENU_RESERVED_HEIGHT = 56;
const _sfc_main$2 = /* @__PURE__ */ defineComponent({
  __name: "FormatBubbleMenu",
  setup(__props) {
    const editorRef = inject("editor");
    const editor = editorRef;
    const showTextType = ref(false);
    const showAlign = ref(false);
    const verticalAlignMessage = ref("");
    const showColor = ref(false);
    const showCellBg = ref(false);
    const showTableOps = ref(false);
    const feishuCellBgList = [
      { color: "#ffffff", label: "默认白色" },
      { color: "#fee2e2", label: "浅红" },
      { color: "#ffedd5", label: "浅橙" },
      { color: "#fef3c7", label: "浅黄" },
      { color: "#dcfce7", label: "浅绿" },
      { color: "#ccfbf1", label: "浅青" },
      { color: "#e0f2fe", label: "浅蓝" },
      { color: "#ede9fe", label: "浅紫" },
      { color: "#f1f5f9", label: "浅灰" }
    ];
    const hasHighlightTool = computed(() => {
      if (!editor.value)
        return false;
      return editor.value.extensionManager.extensions.some((e2) => e2.name === "questionHighlight");
    });
    const colors = ["#e03131", "#ea580c", "#d97706", "#65a30d", "#16a34a", "#0d9488", "#0891b2", "#0284c7", "#2563eb", "#4f46e5", "#7c3aed", "#9333ea", "#c026d3", "#db2777"];
    const bgColors = ["#fee2e2", "#ffedd5", "#fef3c7", "#fefce8", "#ecfccb", "#dcfce7", "#d1fae5", "#ccfbf1", "#cffafe", "#e0f2fe", "#e0e7ff", "#e2e8f0", "#ede9fe", "#f3e8ff", "#fae8ff", "#fce7f3"];
    const activeHighlightIds = computed(() => {
      if (!editor.value)
        return [];
      const { state } = editor.value;
      const { from, to } = state.selection;
      const ids = /* @__PURE__ */ new Set();
      state.doc.nodesBetween(from, to, (node) => {
        if (node.marks) {
          node.marks.forEach((mark) => {
            if (mark.type.name === "questionHighlight" && mark.attrs.id) {
              ids.add(mark.attrs.id);
            }
          });
        }
      });
      return Array.from(ids);
    });
    const addHighlight = () => {
      if (!editor.value)
        return;
      const { state } = editor.value;
      const { from, to } = state.selection;
      let isAlreadyHighlighted = false;
      state.doc.nodesBetween(from, to, (node) => {
        if (node.marks && node.marks.some((m2) => m2.type.name === "questionHighlight")) {
          isAlreadyHighlighted = true;
        }
      });
      if (isAlreadyHighlighted) {
        alert(
          "该区域已存在标记高亮！\n\n- 如果多道题考同一句话，请直接在右侧题库中关联现有的锚点。\n- 如果需要扩大高亮范围，请先点击【×】删除原锚点后再重新标记。"
        );
        return;
      }
      const id = generateHighlightId(editor.value);
      editor.value.chain().focus().addQuestionHighlight(id).run();
    };
    const removeHighlight = (id) => {
      editor.value.chain().focus().removeQuestionHighlight(id).run();
    };
    const isCellSelection = (selection) => {
      return selection && (selection.isCellSelection || selection.constructor.name === "CellSelection" || !!selection.$anchorCell);
    };
    const setBackgroundColor = (color) => {
      if (!editor.value)
        return;
      const { state } = editor.value;
      if (isCellSelection(state.selection) || editor.value.isActive("table") && state.selection.empty) {
        editor.value.chain().focus().setCellAttribute("backgroundColor", color).run();
      } else {
        editor.value.chain().focus().toggleHighlight({ color }).run();
      }
    };
    const unsetBackgroundColor = () => {
      if (!editor.value)
        return;
      const { state } = editor.value;
      if (isCellSelection(state.selection) || editor.value.isActive("table") && state.selection.empty) {
        editor.value.chain().focus().setCellAttribute("backgroundColor", null).run();
      } else {
        editor.value.chain().focus().unsetHighlight().run();
      }
    };
    const setVerticalAlign = (align) => {
      if (!editor.value)
        return;
      verticalAlignMessage.value = "";
      if (isSelectionInFreeLayout(editor.value)) {
        const result = setFreeLayoutVerticalAlign(editor.value, align);
        if (result === "no-image")
          verticalAlignMessage.value = "所选段落没有关联图片，无法进行纵向对齐。";
        else if (result === "invalid-selection")
          verticalAlignMessage.value = "请选择同一自由布局区域内的段落。";
        return;
      }
      const { state } = editor.value;
      if (isCellSelection(state.selection) || editor.value.isActive("table") && state.selection.empty) {
        editor.value.chain().focus().setCellAttribute("verticalAlign", align).run();
      } else if (editor.value.isActive("column")) {
        editor.value.chain().focus().updateAttributes("column", { verticalAlign: align }).run();
      } else {
        editor.value.chain().focus().setVerticalAlign(align).run();
      }
    };
    const isVerticalAlign = (align) => {
      if (!editor.value)
        return false;
      if (isSelectionInFreeLayout(editor.value)) {
        return isFreeLayoutVerticalAlign(editor.value, align);
      }
      if (editor.value.isActive("tableCell") || editor.value.isActive("tableHeader")) {
        return editor.value.isActive("tableCell", { verticalAlign: align }) || editor.value.isActive("tableHeader", { verticalAlign: align });
      }
      if (editor.value.isActive("column")) {
        return editor.value.isActive("column", { verticalAlign: align });
      }
      return editor.value.isActive("textStyle", { verticalAlign: align }) || editor.value.isActive("image", { verticalAlign: align });
    };
    const resolveBubblePlacement = () => {
      var _a, _b;
      if (!editor.value)
        return "top";
      const { state, view } = editor.value;
      const { from, to, empty } = state.selection;
      if (empty)
        return "top";
      let selectionRect;
      try {
        selectionRect = posToDOMRect(view, from, to);
      } catch (error) {
        return "top";
      }
      const editorElement = (_a = editor.value.options) == null ? void 0 : _a.element;
      const editorRect = (_b = editorElement == null ? void 0 : editorElement.getBoundingClientRect) == null ? void 0 : _b.call(editorElement);
      if (!editorRect)
        return "top";
      return selectionRect.top - editorRect.top < BUBBLE_MENU_RESERVED_HEIGHT ? "bottom" : "top";
    };
    const syncBubblePlacement = (instance) => {
      var _a;
      if (!instance)
        return;
      const nextPlacement = resolveBubblePlacement();
      if (((_a = instance.props) == null ? void 0 : _a.placement) === nextPlacement)
        return;
      instance.setProps({ placement: nextPlacement });
    };
    const tippyOptions = {
      duration: 150,
      placement: "top",
      offset: [0, 8],
      // 首次显示时确定方位
      onShow: (instance) => {
        syncBubblePlacement(instance);
      },
      // 菜单已显示时选区发生变化，重新同步方位
      onAfterUpdate: (instance) => {
        syncBubblePlacement(instance);
      }
    };
    const selectionContainsLatexFormula = (state, from = state.selection.from, to = state.selection.to) => {
      var _a, _b, _c;
      if (((_c = (_b = (_a = state.selection) == null ? void 0 : _a.node) == null ? void 0 : _b.type) == null ? void 0 : _c.name) === "latexFormula")
        return true;
      let found = false;
      state.doc.nodesBetween(from, to, (node) => {
        var _a2;
        if (((_a2 = node.type) == null ? void 0 : _a2.name) === "latexFormula") {
          found = true;
          return false;
        }
        return !found;
      });
      return found;
    };
    const isFormulaSelection = computed(() => {
      if (!editor.value)
        return false;
      const { state } = editor.value;
      return selectionContainsLatexFormula(state);
    });
    const shouldShow = ({ editor: ed, view, state, from, to }) => {
      if (isCellSelection(state.selection))
        return true;
      const { empty } = state.selection;
      if (empty)
        return false;
      if (ed.isActive("image") || ed.isActive("video"))
        return false;
      return true;
    };
    return (_ctx, _cache) => {
      return unref(editor) ? (openBlock(), createBlock(unref(BubbleMenu), {
        key: 0,
        editor: unref(editor),
        "tippy-options": tippyOptions,
        class: "WXE-format-bubble-menu",
        "should-show": shouldShow
      }, {
        default: withCtx(() => [
          createElementVNode("div", _hoisted_1$2, [
            createElementVNode("div", {
              class: "dropdown-container",
              onMouseenter: _cache[9] || (_cache[9] = ($event) => showTextType.value = true),
              onMouseleave: _cache[10] || (_cache[10] = ($event) => showTextType.value = false)
            }, [
              createElementVNode("button", {
                type: "button",
                class: "menu-btn with-arrow",
                title: "文字大小",
                onMousedown: _cache[0] || (_cache[0] = withModifiers(() => {
                }, ["prevent"]))
              }, [..._cache[72] || (_cache[72] = [
                createTextVNode(" T ", -1),
                createElementVNode("svg", {
                  width: "12",
                  height: "12",
                  viewBox: "0 0 24 24",
                  fill: "none",
                  stroke: "currentColor",
                  "stroke-width": "2"
                }, [
                  createElementVNode("polyline", { points: "6 9 12 15 18 9" })
                ], -1)
              ])], 32),
              withDirectives(createElementVNode("div", _hoisted_2$2, [
                createElementVNode("div", {
                  class: normalizeClass(["dropdown-item", { "is-active": unref(editor).isActive("paragraph") }]),
                  onMousedown: _cache[1] || (_cache[1] = withModifiers(() => {
                  }, ["prevent"])),
                  onClick: _cache[2] || (_cache[2] = ($event) => unref(editor).chain().focus().setParagraph().run())
                }, "正文", 34),
                createElementVNode("div", {
                  class: normalizeClass(["dropdown-item", { "is-active": unref(editor).isActive("heading", { level: 1 }) }]),
                  onMousedown: _cache[3] || (_cache[3] = withModifiers(() => {
                  }, ["prevent"])),
                  onClick: _cache[4] || (_cache[4] = ($event) => unref(editor).chain().focus().toggleHeading({ level: 1 }).run())
                }, "标题 1", 34),
                createElementVNode("div", {
                  class: normalizeClass(["dropdown-item", { "is-active": unref(editor).isActive("heading", { level: 2 }) }]),
                  onMousedown: _cache[5] || (_cache[5] = withModifiers(() => {
                  }, ["prevent"])),
                  onClick: _cache[6] || (_cache[6] = ($event) => unref(editor).chain().focus().toggleHeading({ level: 2 }).run())
                }, "标题 2", 34),
                createElementVNode("div", {
                  class: normalizeClass(["dropdown-item", { "is-active": unref(editor).isActive("heading", { level: 3 }) }]),
                  onMousedown: _cache[7] || (_cache[7] = withModifiers(() => {
                  }, ["prevent"])),
                  onClick: _cache[8] || (_cache[8] = ($event) => unref(editor).chain().focus().toggleHeading({ level: 3 }).run())
                }, "标题 3", 34)
              ], 512), [
                [vShow, showTextType.value]
              ])
            ], 32),
            _cache[110] || (_cache[110] = createElementVNode("div", { class: "divider" }, null, -1)),
            createElementVNode("div", {
              class: "dropdown-container",
              onMouseenter: _cache[26] || (_cache[26] = ($event) => {
                showAlign.value = true;
                verticalAlignMessage.value = "";
              }),
              onMouseleave: _cache[27] || (_cache[27] = ($event) => showAlign.value = false)
            }, [
              createElementVNode("button", {
                type: "button",
                class: "menu-btn with-arrow",
                title: "对齐效果",
                onMousedown: _cache[11] || (_cache[11] = withModifiers(() => {
                }, ["prevent"]))
              }, [..._cache[73] || (_cache[73] = [
                createElementVNode("svg", {
                  width: "16",
                  height: "16",
                  viewBox: "0 0 24 24",
                  fill: "none",
                  stroke: "currentColor",
                  "stroke-width": "2"
                }, [
                  createElementVNode("line", {
                    x1: "3",
                    y1: "6",
                    x2: "21",
                    y2: "6"
                  }),
                  createElementVNode("line", {
                    x1: "3",
                    y1: "12",
                    x2: "15",
                    y2: "12"
                  }),
                  createElementVNode("line", {
                    x1: "3",
                    y1: "18",
                    x2: "21",
                    y2: "18"
                  })
                ], -1),
                createElementVNode("svg", {
                  width: "12",
                  height: "12",
                  viewBox: "0 0 24 24",
                  fill: "none",
                  stroke: "currentColor",
                  "stroke-width": "2"
                }, [
                  createElementVNode("polyline", { points: "6 9 12 15 18 9" })
                ], -1)
              ])], 32),
              withDirectives(createElementVNode("div", _hoisted_3$1, [
                createElementVNode("div", {
                  class: normalizeClass(["dropdown-item", { "is-active": unref(editor).isActive({ textAlign: "left" }) }]),
                  onMousedown: _cache[12] || (_cache[12] = withModifiers(() => {
                  }, ["prevent"])),
                  onClick: _cache[13] || (_cache[13] = ($event) => unref(editor).chain().focus().setTextAlign("left").run())
                }, [
                  _cache[75] || (_cache[75] = createElementVNode("svg", {
                    class: "align-icon",
                    width: "16",
                    height: "16",
                    viewBox: "0 0 24 24",
                    fill: "none",
                    stroke: "currentColor",
                    "stroke-width": "2"
                  }, [
                    createElementVNode("line", {
                      x1: "3",
                      y1: "6",
                      x2: "15",
                      y2: "6"
                    }),
                    createElementVNode("line", {
                      x1: "3",
                      y1: "12",
                      x2: "21",
                      y2: "12"
                    }),
                    createElementVNode("line", {
                      x1: "3",
                      y1: "18",
                      x2: "15",
                      y2: "18"
                    })
                  ], -1)),
                  _cache[76] || (_cache[76] = createElementVNode("span", { class: "align-text" }, "左对齐", -1)),
                  unref(editor).isActive({ textAlign: "left" }) ? (openBlock(), createElementBlock("svg", _hoisted_4$1, [..._cache[74] || (_cache[74] = [
                    createElementVNode("polyline", { points: "20 6 9 17 4 12" }, null, -1)
                  ])])) : createCommentVNode("", true)
                ], 34),
                createElementVNode("div", {
                  class: normalizeClass(["dropdown-item", { "is-active": unref(editor).isActive({ textAlign: "center" }) }]),
                  onMousedown: _cache[14] || (_cache[14] = withModifiers(() => {
                  }, ["prevent"])),
                  onClick: _cache[15] || (_cache[15] = ($event) => unref(editor).chain().focus().setTextAlign("center").run())
                }, [
                  _cache[78] || (_cache[78] = createElementVNode("svg", {
                    class: "align-icon",
                    width: "16",
                    height: "16",
                    viewBox: "0 0 24 24",
                    fill: "none",
                    stroke: "currentColor",
                    "stroke-width": "2"
                  }, [
                    createElementVNode("line", {
                      x1: "6",
                      y1: "6",
                      x2: "18",
                      y2: "6"
                    }),
                    createElementVNode("line", {
                      x1: "3",
                      y1: "12",
                      x2: "21",
                      y2: "12"
                    }),
                    createElementVNode("line", {
                      x1: "6",
                      y1: "18",
                      x2: "18",
                      y2: "18"
                    })
                  ], -1)),
                  _cache[79] || (_cache[79] = createElementVNode("span", { class: "align-text" }, "居中对齐", -1)),
                  unref(editor).isActive({ textAlign: "center" }) ? (openBlock(), createElementBlock("svg", _hoisted_5, [..._cache[77] || (_cache[77] = [
                    createElementVNode("polyline", { points: "20 6 9 17 4 12" }, null, -1)
                  ])])) : createCommentVNode("", true)
                ], 34),
                createElementVNode("div", {
                  class: normalizeClass(["dropdown-item", { "is-active": unref(editor).isActive({ textAlign: "right" }) }]),
                  onMousedown: _cache[16] || (_cache[16] = withModifiers(() => {
                  }, ["prevent"])),
                  onClick: _cache[17] || (_cache[17] = ($event) => unref(editor).chain().focus().setTextAlign("right").run())
                }, [
                  _cache[81] || (_cache[81] = createElementVNode("svg", {
                    class: "align-icon",
                    width: "16",
                    height: "16",
                    viewBox: "0 0 24 24",
                    fill: "none",
                    stroke: "currentColor",
                    "stroke-width": "2"
                  }, [
                    createElementVNode("line", {
                      x1: "9",
                      y1: "6",
                      x2: "21",
                      y2: "6"
                    }),
                    createElementVNode("line", {
                      x1: "3",
                      y1: "12",
                      x2: "21",
                      y2: "12"
                    }),
                    createElementVNode("line", {
                      x1: "9",
                      y1: "18",
                      x2: "21",
                      y2: "18"
                    })
                  ], -1)),
                  _cache[82] || (_cache[82] = createElementVNode("span", { class: "align-text" }, "右对齐", -1)),
                  unref(editor).isActive({ textAlign: "right" }) ? (openBlock(), createElementBlock("svg", _hoisted_6, [..._cache[80] || (_cache[80] = [
                    createElementVNode("polyline", { points: "20 6 9 17 4 12" }, null, -1)
                  ])])) : createCommentVNode("", true)
                ], 34),
                createElementVNode("div", {
                  class: normalizeClass(["dropdown-item", { "is-active": unref(editor).isActive({ textAlign: "justify" }) }]),
                  onMousedown: _cache[18] || (_cache[18] = withModifiers(() => {
                  }, ["prevent"])),
                  onClick: _cache[19] || (_cache[19] = ($event) => unref(editor).chain().focus().setTextAlign("justify").run())
                }, [
                  _cache[84] || (_cache[84] = createElementVNode("svg", {
                    class: "align-icon",
                    width: "16",
                    height: "16",
                    viewBox: "0 0 24 24",
                    fill: "none",
                    stroke: "currentColor",
                    "stroke-width": "2"
                  }, [
                    createElementVNode("line", {
                      x1: "3",
                      y1: "6",
                      x2: "21",
                      y2: "6"
                    }),
                    createElementVNode("line", {
                      x1: "3",
                      y1: "12",
                      x2: "21",
                      y2: "12"
                    }),
                    createElementVNode("line", {
                      x1: "3",
                      y1: "18",
                      x2: "21",
                      y2: "18"
                    })
                  ], -1)),
                  _cache[85] || (_cache[85] = createElementVNode("span", { class: "align-text" }, "两端对齐", -1)),
                  unref(editor).isActive({ textAlign: "justify" }) ? (openBlock(), createElementBlock("svg", _hoisted_7, [..._cache[83] || (_cache[83] = [
                    createElementVNode("polyline", { points: "20 6 9 17 4 12" }, null, -1)
                  ])])) : createCommentVNode("", true)
                ], 34),
                _cache[95] || (_cache[95] = createElementVNode("div", { class: "divider-horizontal" }, null, -1)),
                createElementVNode("div", {
                  class: normalizeClass(["dropdown-item", { "is-active": isVerticalAlign("top") }]),
                  onMousedown: _cache[20] || (_cache[20] = withModifiers(() => {
                  }, ["prevent"])),
                  onClick: _cache[21] || (_cache[21] = ($event) => setVerticalAlign("top"))
                }, [
                  _cache[87] || (_cache[87] = createElementVNode("svg", {
                    class: "align-icon",
                    width: "16",
                    height: "16",
                    viewBox: "0 0 24 24",
                    fill: "none",
                    stroke: "currentColor",
                    "stroke-width": "2"
                  }, [
                    createElementVNode("line", {
                      x1: "4",
                      y1: "4",
                      x2: "20",
                      y2: "4"
                    }),
                    createElementVNode("line", {
                      x1: "12",
                      y1: "8",
                      x2: "12",
                      y2: "20"
                    }),
                    createElementVNode("polyline", { points: "8 12 12 8 16 12" })
                  ], -1)),
                  _cache[88] || (_cache[88] = createElementVNode("span", { class: "align-text" }, "顶部对齐", -1)),
                  isVerticalAlign("top") ? (openBlock(), createElementBlock("svg", _hoisted_8, [..._cache[86] || (_cache[86] = [
                    createElementVNode("polyline", { points: "20 6 9 17 4 12" }, null, -1)
                  ])])) : createCommentVNode("", true)
                ], 34),
                createElementVNode("div", {
                  class: normalizeClass(["dropdown-item", { "is-active": isVerticalAlign("middle") }]),
                  onMousedown: _cache[22] || (_cache[22] = withModifiers(() => {
                  }, ["prevent"])),
                  onClick: _cache[23] || (_cache[23] = ($event) => setVerticalAlign("middle"))
                }, [
                  _cache[90] || (_cache[90] = createElementVNode("svg", {
                    class: "align-icon",
                    width: "16",
                    height: "16",
                    viewBox: "0 0 24 24",
                    fill: "none",
                    stroke: "currentColor",
                    "stroke-width": "2"
                  }, [
                    createElementVNode("line", {
                      x1: "4",
                      y1: "12",
                      x2: "20",
                      y2: "12"
                    }),
                    createElementVNode("line", {
                      x1: "12",
                      y1: "4",
                      x2: "12",
                      y2: "8"
                    }),
                    createElementVNode("polyline", { points: "8 8 12 12 16 8" }),
                    createElementVNode("line", {
                      x1: "12",
                      y1: "20",
                      x2: "12",
                      y2: "16"
                    }),
                    createElementVNode("polyline", { points: "8 16 12 12 16 16" })
                  ], -1)),
                  _cache[91] || (_cache[91] = createElementVNode("span", { class: "align-text" }, "垂直居中", -1)),
                  isVerticalAlign("middle") ? (openBlock(), createElementBlock("svg", _hoisted_9, [..._cache[89] || (_cache[89] = [
                    createElementVNode("polyline", { points: "20 6 9 17 4 12" }, null, -1)
                  ])])) : createCommentVNode("", true)
                ], 34),
                createElementVNode("div", {
                  class: normalizeClass(["dropdown-item", { "is-active": isVerticalAlign("bottom") }]),
                  onMousedown: _cache[24] || (_cache[24] = withModifiers(() => {
                  }, ["prevent"])),
                  onClick: _cache[25] || (_cache[25] = ($event) => setVerticalAlign("bottom"))
                }, [
                  _cache[93] || (_cache[93] = createElementVNode("svg", {
                    class: "align-icon",
                    width: "16",
                    height: "16",
                    viewBox: "0 0 24 24",
                    fill: "none",
                    stroke: "currentColor",
                    "stroke-width": "2"
                  }, [
                    createElementVNode("line", {
                      x1: "4",
                      y1: "20",
                      x2: "20",
                      y2: "20"
                    }),
                    createElementVNode("line", {
                      x1: "12",
                      y1: "4",
                      x2: "12",
                      y2: "16"
                    }),
                    createElementVNode("polyline", { points: "8 12 12 16 16 12" })
                  ], -1)),
                  _cache[94] || (_cache[94] = createElementVNode("span", { class: "align-text" }, "底部对齐", -1)),
                  isVerticalAlign("bottom") ? (openBlock(), createElementBlock("svg", _hoisted_10, [..._cache[92] || (_cache[92] = [
                    createElementVNode("polyline", { points: "20 6 9 17 4 12" }, null, -1)
                  ])])) : createCommentVNode("", true)
                ], 34),
                verticalAlignMessage.value ? (openBlock(), createElementBlock("div", _hoisted_11, toDisplayString(verticalAlignMessage.value), 1)) : createCommentVNode("", true)
              ], 512), [
                [vShow, showAlign.value]
              ])
            ], 32),
            !isFormulaSelection.value ? (openBlock(), createElementBlock(Fragment$1, { key: 0 }, [
              _cache[96] || (_cache[96] = createElementVNode("div", { class: "divider" }, null, -1)),
              createElementVNode("button", {
                type: "button",
                class: normalizeClass(["menu-btn font-bold", { "is-active": unref(editor).isActive("bold") }]),
                onMousedown: _cache[28] || (_cache[28] = withModifiers(() => {
                }, ["prevent"])),
                onClick: _cache[29] || (_cache[29] = ($event) => unref(editor).chain().focus().toggleBold().run()),
                title: "加粗"
              }, " B ", 34),
              createElementVNode("button", {
                type: "button",
                class: normalizeClass(["menu-btn font-italic", { "is-active": unref(editor).isActive("italic") }]),
                onMousedown: _cache[30] || (_cache[30] = withModifiers(() => {
                }, ["prevent"])),
                onClick: _cache[31] || (_cache[31] = ($event) => unref(editor).chain().focus().toggleItalic().run()),
                title: "斜体"
              }, " I ", 34),
              createElementVNode("button", {
                type: "button",
                class: normalizeClass(["menu-btn font-underline", { "is-active": unref(editor).isActive("underline") }]),
                onMousedown: _cache[32] || (_cache[32] = withModifiers(() => {
                }, ["prevent"])),
                onClick: _cache[33] || (_cache[33] = ($event) => unref(editor).chain().focus().toggleUnderline().run()),
                title: "下划线"
              }, " U ", 34),
              _cache[97] || (_cache[97] = createElementVNode("div", { class: "divider" }, null, -1))
            ], 64)) : createCommentVNode("", true),
            !isFormulaSelection.value && hasHighlightTool.value && activeHighlightIds.value.length > 0 ? (openBlock(), createElementBlock("div", _hoisted_12, [
              (openBlock(true), createElementBlock(Fragment$1, null, renderList(activeHighlightIds.value, (id) => {
                return openBlock(), createElementBlock("span", {
                  key: id,
                  class: "WXE-bubble-tag"
                }, [
                  _cache[98] || (_cache[98] = createTextVNode(" 已标记 ", -1)),
                  createElementVNode("i", {
                    class: "close-icon",
                    onMousedown: _cache[34] || (_cache[34] = withModifiers(() => {
                    }, ["prevent"])),
                    onClick: withModifiers(($event) => removeHighlight(id), ["stop"])
                  }, "×", 40, _hoisted_13)
                ]);
              }), 128))
            ])) : createCommentVNode("", true),
            !isFormulaSelection.value && hasHighlightTool.value ? (openBlock(), createElementBlock("button", {
              key: 2,
              type: "button",
              class: "menu-btn highlight-btn",
              onMousedown: _cache[35] || (_cache[35] = withModifiers(() => {
              }, ["prevent"])),
              onClick: addHighlight,
              title: "标记高亮"
            }, [..._cache[99] || (_cache[99] = [
              createElementVNode("span", { class: "icon" }, "🖍️", -1)
            ])], 32)) : createCommentVNode("", true),
            createElementVNode("div", {
              class: "dropdown-container",
              onMouseenter: _cache[43] || (_cache[43] = ($event) => showColor.value = true),
              onMouseleave: _cache[44] || (_cache[44] = ($event) => showColor.value = false)
            }, [
              createElementVNode("button", {
                type: "button",
                class: "menu-btn with-arrow",
                title: "颜色/背景色",
                onMousedown: _cache[36] || (_cache[36] = withModifiers(() => {
                }, ["prevent"]))
              }, [..._cache[100] || (_cache[100] = [
                createTextVNode(" A ", -1),
                createElementVNode("svg", {
                  width: "12",
                  height: "12",
                  viewBox: "0 0 24 24",
                  fill: "none",
                  stroke: "currentColor",
                  "stroke-width": "2"
                }, [
                  createElementVNode("polyline", { points: "6 9 12 15 18 9" })
                ], -1)
              ])], 32),
              withDirectives(createElementVNode("div", _hoisted_14, [
                createElementVNode("div", _hoisted_15, [
                  _cache[101] || (_cache[101] = createElementVNode("div", { class: "color-title" }, "文字颜色", -1)),
                  createElementVNode("div", _hoisted_16, [
                    (openBlock(), createElementBlock(Fragment$1, null, renderList(colors, (c2) => {
                      return createElementVNode("div", {
                        key: "text" + c2,
                        class: "color-btn",
                        style: normalizeStyle({ backgroundColor: c2 }),
                        onMousedown: _cache[37] || (_cache[37] = withModifiers(() => {
                        }, ["prevent"])),
                        onClick: ($event) => unref(editor).chain().focus().setColor(c2).run()
                      }, null, 44, _hoisted_17);
                    }), 64)),
                    createElementVNode("div", {
                      class: "color-btn reset-btn",
                      onMousedown: _cache[38] || (_cache[38] = withModifiers(() => {
                      }, ["prevent"])),
                      onClick: _cache[39] || (_cache[39] = ($event) => unref(editor).chain().focus().unsetColor().run()),
                      title: "默认颜色"
                    }, "✕", 32)
                  ])
                ]),
                createElementVNode("div", _hoisted_18, [
                  _cache[102] || (_cache[102] = createElementVNode("div", { class: "color-title" }, "背景色", -1)),
                  createElementVNode("div", _hoisted_19, [
                    (openBlock(), createElementBlock(Fragment$1, null, renderList(bgColors, (c2) => {
                      return createElementVNode("div", {
                        key: "bg" + c2,
                        class: "color-btn",
                        style: normalizeStyle({ backgroundColor: c2 }),
                        onMousedown: _cache[40] || (_cache[40] = withModifiers(() => {
                        }, ["prevent"])),
                        onClick: ($event) => setBackgroundColor(c2)
                      }, null, 44, _hoisted_20);
                    }), 64)),
                    createElementVNode("div", {
                      class: "color-btn reset-btn",
                      onMousedown: _cache[41] || (_cache[41] = withModifiers(() => {
                      }, ["prevent"])),
                      onClick: _cache[42] || (_cache[42] = ($event) => unsetBackgroundColor()),
                      title: "默认背景"
                    }, "✕", 32)
                  ])
                ])
              ], 512), [
                [vShow, showColor.value]
              ])
            ], 32),
            unref(editor).isActive("table") ? (openBlock(), createElementBlock(Fragment$1, { key: 3 }, [
              _cache[109] || (_cache[109] = createElementVNode("div", { class: "divider" }, null, -1)),
              createElementVNode("div", {
                class: "dropdown-container",
                onMouseenter: _cache[49] || (_cache[49] = ($event) => showCellBg.value = true),
                onMouseleave: _cache[50] || (_cache[50] = ($event) => showCellBg.value = false)
              }, [
                createElementVNode("button", {
                  type: "button",
                  class: "menu-btn with-arrow",
                  title: "单元格底色",
                  onMousedown: _cache[45] || (_cache[45] = withModifiers(() => {
                  }, ["prevent"]))
                }, [..._cache[103] || (_cache[103] = [
                  createElementVNode("svg", {
                    width: "15",
                    height: "15",
                    viewBox: "0 0 24 24",
                    fill: "none",
                    stroke: "currentColor",
                    "stroke-width": "2",
                    "stroke-linecap": "round",
                    "stroke-linejoin": "round"
                  }, [
                    createElementVNode("path", { d: "M19 11l-8-8-8.5 8.5a2.12 2.12 0 0 0 0 3l5.5 5.5" }),
                    createElementVNode("path", { d: "M22 20H2" }),
                    createElementVNode("path", { d: "M14 6l6 6" }),
                    createElementVNode("path", { d: "M17 13l-4 4" })
                  ], -1),
                  createElementVNode("svg", {
                    width: "10",
                    height: "10",
                    viewBox: "0 0 24 24",
                    fill: "none",
                    stroke: "currentColor",
                    "stroke-width": "2"
                  }, [
                    createElementVNode("polyline", { points: "6 9 12 15 18 9" })
                  ], -1)
                ])], 32),
                withDirectives(createElementVNode("div", _hoisted_21, [
                  createElementVNode("div", _hoisted_22, [
                    _cache[104] || (_cache[104] = createElementVNode("div", { class: "color-title" }, "单元格底色", -1)),
                    createElementVNode("div", _hoisted_23, [
                      (openBlock(), createElementBlock(Fragment$1, null, renderList(feishuCellBgList, (c2) => {
                        return createElementVNode("div", {
                          key: "cell-bg-" + c2.color,
                          class: "color-btn",
                          style: normalizeStyle({ backgroundColor: c2.color }),
                          title: c2.label,
                          onMousedown: _cache[46] || (_cache[46] = withModifiers(() => {
                          }, ["prevent"])),
                          onClick: ($event) => setBackgroundColor(c2.color)
                        }, null, 44, _hoisted_24);
                      }), 64)),
                      createElementVNode("div", {
                        class: "color-btn reset-btn",
                        onMousedown: _cache[47] || (_cache[47] = withModifiers(() => {
                        }, ["prevent"])),
                        onClick: _cache[48] || (_cache[48] = ($event) => unsetBackgroundColor()),
                        title: "清除底色"
                      }, "✕", 32)
                    ])
                  ])
                ], 512), [
                  [vShow, showCellBg.value]
                ])
              ], 32),
              createElementVNode("button", {
                type: "button",
                class: "menu-btn",
                disabled: !unref(editor).can().mergeCells(),
                style: normalizeStyle({ opacity: unref(editor).can().mergeCells() ? 1 : 0.4, cursor: unref(editor).can().mergeCells() ? "pointer" : "not-allowed" }),
                onMousedown: _cache[51] || (_cache[51] = withModifiers(() => {
                }, ["prevent"])),
                onClick: _cache[52] || (_cache[52] = ($event) => unref(editor).chain().focus().mergeCells().run()),
                title: "合并单元格"
              }, [
                (openBlock(), createElementBlock("svg", _hoisted_26, [
                  _cache[105] || (_cache[105] = createElementVNode("rect", {
                    width: "18",
                    height: "18",
                    x: "3",
                    y: "3",
                    rx: "2",
                    ry: "2"
                  }, null, -1)),
                  !unref(editor).can().mergeCells() ? (openBlock(), createElementBlock("path", _hoisted_27)) : createCommentVNode("", true),
                  unref(editor).can().mergeCells() ? (openBlock(), createElementBlock("path", _hoisted_28)) : (openBlock(), createElementBlock("path", _hoisted_29))
                ]))
              ], 44, _hoisted_25),
              createElementVNode("button", {
                type: "button",
                class: "menu-btn",
                disabled: !unref(editor).can().splitCell(),
                style: normalizeStyle({ opacity: unref(editor).can().splitCell() ? 1 : 0.4, cursor: unref(editor).can().splitCell() ? "pointer" : "not-allowed" }),
                onMousedown: _cache[53] || (_cache[53] = withModifiers(() => {
                }, ["prevent"])),
                onClick: _cache[54] || (_cache[54] = ($event) => unref(editor).chain().focus().splitCell().run()),
                title: "拆分单元格"
              }, [..._cache[106] || (_cache[106] = [
                createElementVNode("svg", {
                  width: "16",
                  height: "16",
                  viewBox: "0 0 24 24",
                  fill: "none",
                  stroke: "currentColor",
                  "stroke-width": "2",
                  "stroke-linecap": "round",
                  "stroke-linejoin": "round"
                }, [
                  createElementVNode("rect", {
                    width: "18",
                    height: "18",
                    x: "3",
                    y: "3",
                    rx: "2",
                    ry: "2"
                  }),
                  createElementVNode("line", {
                    x1: "12",
                    y1: "3",
                    x2: "12",
                    y2: "21"
                  }),
                  createElementVNode("path", { d: "M9 12h6M11 10l-2 2 2 2M13 10l2 2-2 2" })
                ], -1)
              ])], 44, _hoisted_30),
              createElementVNode("div", {
                class: "dropdown-container",
                onMouseenter: _cache[70] || (_cache[70] = ($event) => showTableOps.value = true),
                onMouseleave: _cache[71] || (_cache[71] = ($event) => showTableOps.value = false)
              }, [
                createElementVNode("button", {
                  type: "button",
                  class: "menu-btn with-arrow",
                  title: "表格行列操作",
                  onMousedown: _cache[55] || (_cache[55] = withModifiers(() => {
                  }, ["prevent"]))
                }, [..._cache[107] || (_cache[107] = [
                  createElementVNode("svg", {
                    width: "15",
                    height: "15",
                    viewBox: "0 0 24 24",
                    fill: "none",
                    stroke: "currentColor",
                    "stroke-width": "2"
                  }, [
                    createElementVNode("rect", {
                      x: "3",
                      y: "3",
                      width: "18",
                      height: "18",
                      rx: "2"
                    }),
                    createElementVNode("line", {
                      x1: "3",
                      y1: "12",
                      x2: "21",
                      y2: "12"
                    }),
                    createElementVNode("line", {
                      x1: "12",
                      y1: "3",
                      x2: "12",
                      y2: "21"
                    })
                  ], -1),
                  createElementVNode("svg", {
                    width: "10",
                    height: "10",
                    viewBox: "0 0 24 24",
                    fill: "none",
                    stroke: "currentColor",
                    "stroke-width": "2"
                  }, [
                    createElementVNode("polyline", { points: "6 9 12 15 18 9" })
                  ], -1)
                ])], 32),
                withDirectives(createElementVNode("div", _hoisted_31, [
                  createElementVNode("div", {
                    class: "dropdown-item",
                    onMousedown: _cache[56] || (_cache[56] = withModifiers(() => {
                    }, ["prevent"])),
                    onClick: _cache[57] || (_cache[57] = ($event) => unref(editor).chain().focus().addRowBefore().run())
                  }, "在上方插入行", 32),
                  createElementVNode("div", {
                    class: "dropdown-item",
                    onMousedown: _cache[58] || (_cache[58] = withModifiers(() => {
                    }, ["prevent"])),
                    onClick: _cache[59] || (_cache[59] = ($event) => unref(editor).chain().focus().addRowAfter().run())
                  }, "在下方插入行", 32),
                  createElementVNode("div", {
                    class: "dropdown-item",
                    onMousedown: _cache[60] || (_cache[60] = withModifiers(() => {
                    }, ["prevent"])),
                    onClick: _cache[61] || (_cache[61] = ($event) => unref(editor).chain().focus().addColumnBefore().run())
                  }, "在左侧插入列", 32),
                  createElementVNode("div", {
                    class: "dropdown-item",
                    onMousedown: _cache[62] || (_cache[62] = withModifiers(() => {
                    }, ["prevent"])),
                    onClick: _cache[63] || (_cache[63] = ($event) => unref(editor).chain().focus().addColumnAfter().run())
                  }, "在右侧插入列", 32),
                  _cache[108] || (_cache[108] = createElementVNode("div", { class: "divider-horizontal" }, null, -1)),
                  createElementVNode("div", {
                    class: "dropdown-item",
                    onMousedown: _cache[64] || (_cache[64] = withModifiers(() => {
                    }, ["prevent"])),
                    onClick: _cache[65] || (_cache[65] = ($event) => unref(editor).chain().focus().deleteRow().run())
                  }, "删除当前行", 32),
                  createElementVNode("div", {
                    class: "dropdown-item",
                    onMousedown: _cache[66] || (_cache[66] = withModifiers(() => {
                    }, ["prevent"])),
                    onClick: _cache[67] || (_cache[67] = ($event) => unref(editor).chain().focus().deleteColumn().run())
                  }, "删除当前列", 32),
                  createElementVNode("div", {
                    class: "dropdown-item danger",
                    onMousedown: _cache[68] || (_cache[68] = withModifiers(() => {
                    }, ["prevent"])),
                    onClick: _cache[69] || (_cache[69] = ($event) => unref(editor).chain().focus().deleteTable().run())
                  }, "删除表格", 32)
                ], 512), [
                  [vShow, showTableOps.value]
                ])
              ], 32)
            ], 64)) : createCommentVNode("", true)
          ])
        ]),
        _: 1
      }, 8, ["editor"])) : createCommentVNode("", true);
    };
  }
});
const FormatBubbleMenu_vue_vue_type_style_index_0_scoped_51cc2334_lang = "";
const FormatBubbleMenu = /* @__PURE__ */ _export_sfc(_sfc_main$2, [["__scopeId", "data-v-51cc2334"]]);
const GLOBAL_CONFIG_KEY = "weixue-editor-global-config";
const provideGlobalConfig = (config) => {
  window[GLOBAL_CONFIG_KEY] = config;
};
const getGlobalConfig = () => {
  return window[GLOBAL_CONFIG_KEY] || {};
};
function createId() {
  return `selection-${Math.random().toString(36).slice(2, 10)}`;
}
class SelectionAnchorManager {
  constructor(editorId = `editor-${Math.random().toString(36).slice(2, 10)}`) {
    this.editorId = editorId;
    this.pluginKey = new PluginKey(`weixueSelectionAnchor:${editorId}`);
    const pluginKey = this.pluginKey;
    this.extension = Extension.create({
      name: `weixueSelectionAnchor_${editorId.replace(/[^a-z0-9_]/gi, "_")}`,
      addProseMirrorPlugins() {
        return [new Plugin({
          key: pluginKey,
          state: {
            init: () => /* @__PURE__ */ new Map(),
            apply(transaction, previous) {
              const next = /* @__PURE__ */ new Map();
              previous.forEach((stored, id) => {
                if (!stored.valid) {
                  next.set(id, stored);
                  return;
                }
                const isRange = stored.to > stored.from;
                const fromResult = transaction.mapping.mapResult(stored.from, 1);
                const toResult = transaction.mapping.mapResult(stored.to, isRange ? -1 : 1);
                const deleted = isRange && fromResult.deleted && toResult.deleted;
                next.set(id, {
                  ...stored,
                  from: fromResult.pos,
                  to: Math.max(fromResult.pos, toResult.pos),
                  valid: !deleted
                });
              });
              const meta = transaction.getMeta(pluginKey);
              if ((meta == null ? void 0 : meta.type) === "capture")
                next.set(meta.id, meta.selection);
              if ((meta == null ? void 0 : meta.type) === "release")
                next.delete(meta.id);
              if ((meta == null ? void 0 : meta.type) === "clear")
                next.clear();
              return next;
            }
          }
        })];
      }
    });
  }
  capture(editor) {
    if (!editor || editor.isDestroyed)
      return null;
    const id = createId();
    const selection = editor.state.selection;
    editor.view.dispatch(editor.state.tr.setMeta(this.pluginKey, {
      type: "capture",
      id,
      selection: {
        from: selection.from,
        to: selection.to,
        kind: selection instanceof NodeSelection ? "node" : "text",
        valid: true
      }
    }));
    return Object.freeze({ id, editorId: this.editorId });
  }
  resolve(editor, handle) {
    var _a;
    if (!editor || editor.isDestroyed || handle.editorId !== this.editorId)
      return null;
    const stored = (_a = this.pluginKey.getState(editor.state)) == null ? void 0 : _a.get(handle.id);
    if (!(stored == null ? void 0 : stored.valid))
      return null;
    const max = editor.state.doc.content.size;
    if (stored.from < 0 || stored.to < stored.from || stored.to > max)
      return null;
    return stored;
  }
  restore(editor, handle) {
    const stored = this.resolve(editor, handle);
    if (!editor || !stored)
      return false;
    try {
      const selection = stored.kind === "node" && stored.from < editor.state.doc.content.size ? NodeSelection.create(editor.state.doc, stored.from) : TextSelection.create(editor.state.doc, stored.from, stored.to);
      editor.view.dispatch(editor.state.tr.setSelection(selection).scrollIntoView());
      return true;
    } catch {
      return false;
    }
  }
  release(editor, handle) {
    if (!editor || editor.isDestroyed || handle.editorId !== this.editorId)
      return;
    editor.view.dispatch(editor.state.tr.setMeta(this.pluginKey, { type: "release", id: handle.id }));
  }
  clear(editor) {
    if (!editor || editor.isDestroyed)
      return;
    editor.view.dispatch(editor.state.tr.setMeta(this.pluginKey, { type: "clear" }));
  }
  insertContent(editor, content, options = {}) {
    if (!editor || editor.isDestroyed)
      return false;
    const stored = options.selection ? this.resolve(editor, options.selection) : null;
    if (options.selection && !stored)
      return false;
    const chain = editor.chain();
    if (options.focus !== false)
      chain.focus();
    if (stored)
      chain.insertContentAt({ from: stored.from, to: stored.to }, content);
    else
      chain.insertContent(content);
    const applied = chain.run();
    if (applied && options.selection)
      this.release(editor, options.selection);
    return applied;
  }
}
const _hoisted_1$1 = ["aria-label"];
const _hoisted_2$1 = {
  key: 4,
  class: "WXE-plain-paste-switch-bar"
};
const _sfc_main$1 = /* @__PURE__ */ defineComponent({
  __name: "NewEditor",
  props: {
    modelValue: { default: () => [] },
    defaultTools: { default: () => [...DEFAULT_EDITOR_TOOLS] },
    enabledTools: { default: () => [] },
    placeholder: { default: "请输入内容..." },
    showLabel: { type: Boolean, default: false },
    uploadHandler: {},
    uploadApi: {},
    uploadPath: {},
    audioUploadPath: {},
    videoUploadPath: {},
    modelUpdateDelay: { default: 120 },
    markersUpdateDelay: { default: 250 },
    showCharacterCount: { type: Boolean, default: true },
    editorId: {},
    showPlainTextPasteSwitch: { type: Boolean, default: true },
    maxCharacterCount: { default: null },
    enforceMaxCharacterCount: { type: Boolean, default: true },
    dropdownBlanks: { default: () => ({}) },
    questionSequence: { default: () => ({}) },
    questionSequenceLimit: { default: () => ({ ...DEFAULT_QUESTION_SEQUENCE_LIMITS }) },
    questionSequenceCount: {},
    questionSequenceCounts: {},
    plugins: { default: () => [] },
    normalBlankStartIndex: { default: 0 }
  },
  emits: [
    "update:modelValue",
    "update:markers",
    "click-node",
    "plugins-ready",
    "plugin-event",
    "plugin-error"
  ],
  setup(__props, { expose: __expose, emit: __emit }) {
    const props = __props;
    const slots = useSlots();
    const resolvedEditorTools = computed(
      () => resolveEditorTools(props.defaultTools, props.enabledTools)
    );
    const globalConfig = getGlobalConfig();
    const mergedUploadHandler = computed(
      () => props.uploadHandler || globalConfig.uploadHandler
    );
    const mergedUploadApi = computed(
      () => props.uploadApi || globalConfig.uploadApi
    );
    const mergedUploadPath = computed(
      () => props.uploadPath || globalConfig.uploadPath
    );
    const mergedAudioUploadPath = computed(
      () => props.audioUploadPath || globalConfig.audioUploadPath || mergedUploadPath.value
    );
    const mergedVideoUploadPath = computed(
      () => props.videoUploadPath || globalConfig.videoUploadPath || mergedUploadPath.value
    );
    const emit = __emit;
    const editor = shallowRef(null);
    const pluginHost = shallowRef(null);
    const isPluginReady = ref(false);
    const runtimeVersion = ref(0);
    let selectionAnchors = new SelectionAnchorManager();
    let editorGeneration = 0;
    let componentDisposed = false;
    const editorWrapperRef = ref(null);
    const isFullscreen = ref(false);
    const flowChartDialogOpener = shallowRef(null);
    const normalBlankSequenceRevision = ref(0);
    const characterCount = ref(0);
    const normalizedMaxCharacterCount = computed(() => {
      if (props.maxCharacterCount === null)
        return null;
      const value = Number(props.maxCharacterCount);
      return Number.isFinite(value) && value >= 0 ? Math.floor(value) : null;
    });
    const shouldShowCharacterCount = computed(
      () => props.showCharacterCount && normalizedMaxCharacterCount.value !== null
    );
    const plainTextPasteEnabled = usePlainTextPasteEnabled(() => props.editorId);
    const handlePlainTextPaste = (view, event, targetEditor) => {
      if (!plainTextPasteEnabled.value || !targetEditor || targetEditor.isDestroyed) {
        return false;
      }
      const data = event.clipboardData;
      if (!data)
        return false;
      const hasImageFiles = Array.from(data.files || []).some(
        (file) => file.type.startsWith("image/")
      );
      if (hasImageFiles)
        return false;
      const text = data.getData("text/plain");
      if (!text)
        return false;
      const content = createPlainTextPasteContent(text, {
        allowBlocks: canInsertParagraphBlocks(targetEditor.state)
      });
      if (!content.length)
        return false;
      event.preventDefault();
      return targetEditor.chain().focus().insertContentAt(
        { from: view.state.selection.from, to: view.state.selection.to },
        content,
        { updateSelection: true }
      ).run();
    };
    const isCharacterCountOverLimit = computed(() => {
      const max = normalizedMaxCharacterCount.value;
      return max !== null && characterCount.value > max;
    });
    const characterCountAriaLabel = computed(() => {
      const max = normalizedMaxCharacterCount.value;
      return max === null ? `当前字数 ${characterCount.value}` : `当前字数 ${characterCount.value}，上限 ${max}`;
    });
    const emptyPluginRegistry = Object.freeze({
      get: () => void 0,
      has: () => false,
      ids: () => Object.freeze([])
    });
    const toolbarContext = computed(() => {
      runtimeVersion.value;
      const targetEditor = editor.value;
      const targetHost = pluginHost.value;
      const targetAnchors = selectionAnchors;
      const isCurrent = () => isPluginReady.value && editor.value === targetEditor && pluginHost.value === targetHost && selectionAnchors === targetAnchors && !!targetEditor && !targetEditor.isDestroyed;
      return Object.freeze({
        editor: targetEditor,
        ready: isPluginReady.value && !!targetEditor,
        showLabel: props.showLabel,
        plugins: (targetHost == null ? void 0 : targetHost.publicApis) || emptyPluginRegistry,
        captureSelection: () => isCurrent() ? targetAnchors.capture(targetEditor) : null,
        restoreSelection: (handle) => isCurrent() && targetAnchors.restore(targetEditor, handle),
        releaseSelection: (handle) => targetAnchors.release(targetEditor, handle),
        insertContent: (content, options) => isCurrent() ? targetAnchors.insertContent(targetEditor, content, options) : false
      });
    });
    provide("toolbarContext", toolbarContext);
    const pluginReadinessGuard = Extension.create({
      name: "pluginReadinessGuard",
      addProseMirrorPlugins() {
        return [new Plugin({
          key: new PluginKey("pluginReadinessGuard"),
          filterTransaction: (transaction) => !transaction.docChanged || isPluginReady.value
        })];
      }
    });
    let bypassCharacterLimit = false;
    const characterLimitExtension = Extension.create({
      name: "characterCountLimit",
      addProseMirrorPlugins() {
        return [
          new Plugin({
            key: new PluginKey("characterCountLimit"),
            filterTransaction: (transaction, state) => {
              if (!transaction.docChanged || bypassCharacterLimit)
                return true;
              const max = normalizedMaxCharacterCount.value;
              if (max === null || !props.enforceMaxCharacterCount)
                return true;
              const nextCount = getEditorOriginContentCharacterCount(
                transaction.doc.toJSON(),
                { questionSequence: props.questionSequence, host: pluginHost.value || void 0 }
              );
              if (nextCount <= max)
                return true;
              const currentCount = getEditorOriginContentCharacterCount(
                state.doc.toJSON(),
                { questionSequence: props.questionSequence, host: pluginHost.value || void 0 }
              );
              return nextCount <= currentCount;
            }
          })
        ];
      }
    });
    const updateCharacterCount = (targetEditor = editor.value, targetHost = pluginHost.value) => {
      if (!targetEditor || targetEditor.isDestroyed) {
        characterCount.value = 0;
        return;
      }
      characterCount.value = getEditorOriginContentCharacterCount(
        targetEditor.getJSON(),
        { questionSequence: props.questionSequence, host: targetHost || void 0 }
      );
    };
    const hasDropdownBlank = () => editor.value ? editorHasDropdownBlank(editor.value) : false;
    const canInsertDropdownBlank = () => !hasDropdownBlank();
    const getLocalQuestionSequenceCounts = () => {
      const counts = createQuestionSequenceCounts();
      if (!editor.value)
        return counts;
      editor.value.state.doc.descendants((node) => {
        var _a;
        if (node.type.name !== "questionSequence")
          return;
        const variant = (_a = node.attrs) == null ? void 0 : _a.variant;
        if (QUESTION_SEQUENCE_VARIANTS.includes(variant))
          counts[variant] += 1;
      });
      return counts;
    };
    const getQuestionSequenceCounts = () => {
      var _a;
      return ((_a = props.questionSequenceCounts) == null ? void 0 : _a.call(props)) || getLocalQuestionSequenceCounts();
    };
    const getQuestionSequenceCount = () => {
      var _a;
      return ((_a = props.questionSequenceCount) == null ? void 0 : _a.call(props)) ?? getQuestionSequenceTotalCount(getQuestionSequenceCounts());
    };
    const hasQuestionSequence = () => getQuestionSequenceCount() > 0;
    const canInsertQuestionSequence = (variant) => {
      var _a;
      const counts = getQuestionSequenceCounts();
      const totalCount = ((_a = props.questionSequenceCount) == null ? void 0 : _a.call(props)) ?? getQuestionSequenceTotalCount(counts);
      const canInsert = (targetVariant) => canInsertQuestionSequenceVariant(
        targetVariant,
        props.questionSequenceLimit,
        counts,
        totalCount
      );
      return variant ? canInsert(variant) : QUESTION_SEQUENCE_VARIANTS.some(canInsert);
    };
    const updateFullscreenState = () => {
      isFullscreen.value = document.fullscreenElement === editorWrapperRef.value;
    };
    const toggleFullscreen = async () => {
      const wrapper = editorWrapperRef.value;
      if (!wrapper || !document.fullscreenEnabled)
        return;
      try {
        if (document.fullscreenElement === wrapper) {
          await document.exitFullscreen();
        } else {
          await wrapper.requestFullscreen();
        }
      } catch {
        updateFullscreenState();
      }
    };
    provide("editor", editor);
    provide("pluginHost", pluginHost);
    provide("flowChartDialogOpener", flowChartDialogOpener);
    provide(
      "normalBlankStartIndex",
      computed(() => Math.max(0, Math.floor(Number(props.normalBlankStartIndex) || 0)))
    );
    provide("uploadHandler", mergedUploadHandler);
    provide("uploadApi", mergedUploadApi);
    provide("uploadPath", mergedUploadPath);
    provide("audioUploadPath", mergedAudioUploadPath);
    provide("videoUploadPath", mergedVideoUploadPath);
    provide("fullscreenState", isFullscreen);
    provide("toggleFullscreen", toggleFullscreen);
    provide("canInsertQuestionSequence", canInsertQuestionSequence);
    provide(
      "questionSequenceSource",
      computed(() => {
        var _a, _b, _c;
        return {
          question_start: (_a = props.questionSequence) == null ? void 0 : _a.question_start,
          question_end: (_b = props.questionSequence) == null ? void 0 : _b.question_end,
          paragraph_question: (_c = props.questionSequence) == null ? void 0 : _c.paragraph_question
        };
      })
    );
    provide(
      "showLabel",
      computed(() => props.showLabel)
    );
    const tableBubbleVisible = ref(false);
    const tableRect = ref(null);
    provide("tableBubbleVisible", tableBubbleVisible);
    provide("tableRect", tableRect);
    onMounted(() => {
      document.addEventListener("fullscreenchange", updateFullscreenState);
      updateFullscreenState();
    });
    const lastEmittedValue = ref("");
    const lastEmittedMarkersValue = ref("");
    let modelUpdateTimer = null;
    let markersUpdateTimer = null;
    let pendingModelEditor = null;
    let pendingMarkersEditor = null;
    const normalizeDelay = (value, fallback) => {
      return Number.isFinite(value) ? Math.max(0, Number(value)) : fallback;
    };
    const clearModelUpdateTimer = () => {
      if (modelUpdateTimer) {
        clearTimeout(modelUpdateTimer);
        modelUpdateTimer = null;
      }
    };
    const clearMarkersUpdateTimer = () => {
      if (markersUpdateTimer) {
        clearTimeout(markersUpdateTimer);
        markersUpdateTimer = null;
      }
    };
    const emitModelSnapshot = (targetEditor = editor.value, targetHost = pluginHost.value) => {
      if (!targetEditor || targetEditor.isDestroyed)
        return;
      let ptJson;
      try {
        ptJson = tiptapToPortableText(targetEditor.getJSON(), {
          host: targetHost || void 0
        });
      } catch {
        return;
      }
      const nextJson = JSON.stringify(ptJson);
      if (nextJson === lastEmittedValue.value)
        return;
      lastEmittedValue.value = nextJson;
      emit("update:modelValue", ptJson);
    };
    const emitMarkersSnapshot = (targetEditor = editor.value, targetHost = pluginHost.value) => {
      if (!targetEditor || targetEditor.isDestroyed)
        return;
      const markers = extractAllMarkers(targetEditor, { host: targetHost || void 0 });
      const nextJson = JSON.stringify(markers);
      if (nextJson === lastEmittedMarkersValue.value)
        return;
      lastEmittedMarkersValue.value = nextJson;
      emit("update:markers", markers);
    };
    const scheduleModelSnapshot = (targetEditor) => {
      pendingModelEditor = targetEditor;
      clearModelUpdateTimer();
      const delay = normalizeDelay(props.modelUpdateDelay, 120);
      if (delay === 0) {
        emitModelSnapshot(pendingModelEditor);
        pendingModelEditor = null;
        return;
      }
      modelUpdateTimer = setTimeout(() => {
        modelUpdateTimer = null;
        emitModelSnapshot(pendingModelEditor);
        pendingModelEditor = null;
      }, delay);
    };
    const scheduleMarkersSnapshot = (targetEditor) => {
      pendingMarkersEditor = targetEditor;
      clearMarkersUpdateTimer();
      const delay = normalizeDelay(props.markersUpdateDelay, 250);
      if (delay === 0) {
        emitMarkersSnapshot(pendingMarkersEditor);
        pendingMarkersEditor = null;
        return;
      }
      markersUpdateTimer = setTimeout(() => {
        markersUpdateTimer = null;
        emitMarkersSnapshot(pendingMarkersEditor);
        pendingMarkersEditor = null;
      }, delay);
    };
    const flushPendingEditorOutput = () => {
      const modelTarget = pendingModelEditor || editor.value;
      const markersTarget = pendingMarkersEditor || editor.value;
      clearModelUpdateTimer();
      clearMarkersUpdateTimer();
      if (modelTarget)
        emitModelSnapshot(modelTarget);
      if (markersTarget)
        emitMarkersSnapshot(markersTarget);
      pendingModelEditor = null;
      pendingMarkersEditor = null;
    };
    const emitNormalizedModelIfNeeded = (rawValue, targetEditor = editor.value) => {
      if (!isPortableTextStringInput(rawValue))
        return;
      emitModelSnapshot(targetEditor);
    };
    const reportPluginError = (error) => emit("plugin-error", error);
    const initEditor = async (sourceValue = props.modelValue, restoreSelection) => {
      const generation = ++editorGeneration;
      isPluginReady.value = false;
      runtimeVersion.value += 1;
      let nextHost = null;
      let nextEditor = null;
      try {
        const coreExtensions = getDefaultExtensions({
          placeholder: props.placeholder,
          enabledTools: resolvedEditorTools.value,
          getEnabledTools: () => resolvedEditorTools.value,
          uploadHandler: mergedUploadHandler.value,
          uploadApi: mergedUploadApi.value,
          uploadPath: mergedUploadPath.value,
          audioUploadPath: mergedAudioUploadPath.value,
          videoUploadPath: mergedVideoUploadPath.value,
          getDropdownBlanks: () => props.dropdownBlanks || {},
          onDropdownBlankClick: (payload) => emit("click-node", payload),
          onNormalBlankClick: (payload) => emit("click-node", payload),
          getNormalBlankStartIndex: () => props.normalBlankStartIndex,
          getNormalBlankSequenceRevision: () => normalBlankSequenceRevision.value,
          questionSequenceLimit: props.questionSequenceLimit,
          getQuestionSequenceCount,
          getQuestionSequenceCounts,
          getKeyedTypes: () => [...(nextHost == null ? void 0 : nextHost.keyedTypes) || []],
          getPluginHost: () => nextHost || void 0
        });
        nextHost = await createPluginHost(
          [createCorePlugin(coreExtensions), ...props.plugins || []],
          {
            onEvent: (event) => emit("plugin-event", event),
            onError: reportPluginError
          }
        );
        if (componentDisposed || generation !== editorGeneration) {
          await nextHost.destroy();
          return;
        }
        nextHost.setAvailableNodeTypes(Object.keys(getSchema(nextHost.extensions.filter((extension) => ["extension", "node", "mark"].includes(extension.type))).nodes));
        const nextAnchors = new SelectionAnchorManager();
        const initialModelValue = sourceValue;
        const initialContent = normalizePortableTextContent(sourceValue);
        nextEditor = new Editor({
          extensions: [
            ...nextHost.extensions,
            nextAnchors.extension,
            pluginReadinessGuard,
            characterLimitExtension
          ],
          content: portableTextToTiptap(initialContent, { host: nextHost }),
          // editorProps 属于 view 级 props，优先于所有插件的 handlePaste
          editorProps: {
            handlePaste: (view, event) => handlePlainTextPaste(view, event, nextEditor)
          },
          onUpdate: ({ editor: editor2 }) => {
            normalBlankSequenceRevision.value += 1;
            updateCharacterCount(editor2);
            scheduleModelSnapshot(editor2);
            scheduleMarkersSnapshot(editor2);
          },
          onCreate: ({ editor: editor2 }) => {
            updateCharacterCount(editor2, nextHost);
            if (isPortableTextStringInput(initialModelValue)) {
              emitModelSnapshot(editor2, nextHost);
            }
            emitMarkersSnapshot(editor2, nextHost);
          },
          onBlur: () => {
            flushPendingEditorOutput();
          }
        });
        if (componentDisposed || generation !== editorGeneration) {
          nextEditor.destroy();
          await nextHost.destroy();
          return;
        }
        const previousEditor = editor.value;
        const previousHost = pluginHost.value;
        if (previousEditor) {
          selectionAnchors.clear(previousEditor);
          previousEditor.destroy();
        }
        if (previousHost)
          void previousHost.destroy();
        selectionAnchors = nextAnchors;
        pluginHost.value = nextHost;
        editor.value = nextEditor;
        isPluginReady.value = true;
        runtimeVersion.value += 1;
        if (restoreSelection) {
          const max = nextEditor.state.doc.content.size;
          const from = Math.max(0, Math.min(restoreSelection.from, max));
          const to = Math.max(from, Math.min(restoreSelection.to, max));
          try {
            nextEditor.commands.setTextSelection({ from, to });
          } catch {
          }
        }
        emit("plugins-ready", {
          pluginIds: nextHost.pluginIds.filter((id) => id !== "weixue.core")
        });
      } catch (cause) {
        if (nextEditor && !nextEditor.isDestroyed)
          nextEditor.destroy();
        if (nextHost)
          await nextHost.destroy();
        if (!(cause == null ? void 0 : cause.pluginError)) {
          reportPluginError({
            pluginId: "weixue.core",
            phase: "runtime",
            code: "EDITOR_INITIALIZATION_FAILED",
            fatal: true,
            message: (cause == null ? void 0 : cause.message) || "编辑器插件运行时初始化失败",
            cause
          });
        }
        if (editor.value && !editor.value.isDestroyed)
          isPluginReady.value = true;
        runtimeVersion.value += 1;
      }
    };
    const rebuildEditorForPlugins = async () => {
      const currentEditor = editor.value;
      const currentHost = pluginHost.value;
      if (!currentEditor || !currentHost) {
        await initEditor(props.modelValue);
        return;
      }
      flushPendingEditorOutput();
      const content = tiptapToPortableText(currentEditor.getJSON(), { host: currentHost });
      const selection = {
        from: currentEditor.state.selection.from,
        to: currentEditor.state.selection.to
      };
      await initEditor(content, selection);
    };
    void initEditor();
    watch(
      () => props.modelValue,
      (nextValue) => {
        if (!editor.value)
          return;
        if (editor.value.isFocused)
          return;
        const safeNextValue = normalizePortableTextContent(nextValue);
        const nextJson = JSON.stringify(safeNextValue);
        if (nextJson === lastEmittedValue.value)
          return;
        bypassCharacterLimit = true;
        try {
          editor.value.commands.setContent(
            portableTextToTiptap(safeNextValue, {
              host: pluginHost.value || void 0
            }),
            false
          );
        } finally {
          bypassCharacterLimit = false;
        }
        normalBlankSequenceRevision.value += 1;
        updateCharacterCount(editor.value);
        emitNormalizedModelIfNeeded(nextValue, editor.value);
      },
      { deep: true }
    );
    watch(
      () => getPluginsSignature(props.plugins || []),
      () => void rebuildEditorForPlugins()
    );
    watch(
      () => {
        var _a, _b, _c;
        return [
          (_a = props.questionSequence) == null ? void 0 : _a.question_start,
          (_b = props.questionSequence) == null ? void 0 : _b.question_end,
          (_c = props.questionSequence) == null ? void 0 : _c.paragraph_question
        ];
      },
      () => updateCharacterCount()
    );
    onBeforeUnmount(() => {
      componentDisposed = true;
      editorGeneration += 1;
      document.removeEventListener("fullscreenchange", updateFullscreenState);
      if (document.fullscreenElement === editorWrapperRef.value) {
        void document.exitFullscreen().catch(() => void 0);
      }
      if (editor.value) {
        flushPendingEditorOutput();
        selectionAnchors.clear(editor.value);
        editor.value.destroy();
      }
      if (pluginHost.value)
        void pluginHost.value.destroy();
    });
    __expose({
      getEditor: () => editor.value,
      flush: flushPendingEditorOutput,
      refreshMarkers: () => editor.value ? extractAllMarkers(editor.value, { host: pluginHost.value || void 0 }) : null,
      isReady: () => isPluginReady.value,
      getPluginApi: (pluginId) => {
        var _a;
        return (_a = pluginHost.value) == null ? void 0 : _a.getPluginApi(pluginId);
      },
      captureSelection: () => selectionAnchors.capture(editor.value),
      restoreSelection: (handle) => selectionAnchors.restore(editor.value, handle),
      releaseSelection: (handle) => selectionAnchors.release(editor.value, handle),
      releaseSelections: () => selectionAnchors.clear(editor.value),
      insertContent: (content, options) => isPluginReady.value ? selectionAnchors.insertContent(editor.value, content, options) : false,
      hasDropdownBlank,
      canInsertDropdownBlank,
      hasQuestionSequence,
      canInsertQuestionSequence
    });
    return (_ctx, _cache) => {
      return openBlock(), createElementBlock("div", {
        ref_key: "editorWrapperRef",
        ref: editorWrapperRef,
        class: "WXE-editor-wrapper"
      }, [
        editor.value || slots.toolbar ? (openBlock(), createBlock(_sfc_main$7, {
          key: 0,
          "enabled-tools": resolvedEditorTools.value
        }, createSlots({ _: 2 }, [
          slots.toolbar ? {
            name: "toolbar",
            fn: withCtx(() => [
              renderSlot(_ctx.$slots, "toolbar", normalizeProps(guardReactiveProps(toolbarContext.value)))
            ]),
            key: "0"
          } : void 0,
          slots["toolbar-prepend"] ? {
            name: "prepend",
            fn: withCtx(() => [
              renderSlot(_ctx.$slots, "toolbar-prepend", normalizeProps(guardReactiveProps(toolbarContext.value)))
            ]),
            key: "1"
          } : void 0,
          slots["toolbar-append"] ? {
            name: "append",
            fn: withCtx(() => [
              renderSlot(_ctx.$slots, "toolbar-append", normalizeProps(guardReactiveProps(toolbarContext.value)))
            ]),
            key: "2"
          } : void 0
        ]), 1032, ["enabled-tools"])) : createCommentVNode("", true),
        editor.value ? (openBlock(), createBlock(TableOverlay, { key: 1 })) : createCommentVNode("", true),
        editor.value ? (openBlock(), createBlock(FormatBubbleMenu, { key: 2 })) : createCommentVNode("", true),
        editor.value ? (openBlock(), createBlock(BlockMenu, {
          key: 3,
          editor: editor.value
        }, null, 8, ["editor"])) : createCommentVNode("", true),
        createElementVNode("div", {
          class: normalizeClass(["WXE-editor-content-wrapper", {
            "has-character-count": shouldShowCharacterCount.value
          }])
        }, [
          createVNode(unref(EditorContent), {
            class: "WXE-editor-container",
            editor: editor.value || void 0
          }, null, 8, ["editor"]),
          shouldShowCharacterCount.value ? (openBlock(), createElementBlock("div", {
            key: 0,
            class: normalizeClass(["WXE-character-count", { "is-over-limit": isCharacterCountOverLimit.value }]),
            role: "status",
            "aria-live": "polite",
            "aria-label": characterCountAriaLabel.value
          }, [
            createTextVNode(toDisplayString(characterCount.value), 1),
            normalizedMaxCharacterCount.value !== null ? (openBlock(), createElementBlock(Fragment$1, { key: 0 }, [
              createTextVNode("/" + toDisplayString(normalizedMaxCharacterCount.value), 1)
            ], 64)) : createCommentVNode("", true)
          ], 10, _hoisted_1$1)) : createCommentVNode("", true)
        ], 2),
        __props.showPlainTextPasteSwitch ? (openBlock(), createElementBlock("div", _hoisted_2$1, [
          createVNode(PlainTextPasteSwitch, {
            modelValue: unref(plainTextPasteEnabled),
            "onUpdate:modelValue": _cache[0] || (_cache[0] = ($event) => isRef(plainTextPasteEnabled) ? plainTextPasteEnabled.value = $event : null)
          }, null, 8, ["modelValue"])
        ])) : createCommentVNode("", true)
      ], 512);
    };
  }
});
const NewEditor_vue_vue_type_style_index_0_lang = "";
const _hoisted_1 = ["data-chunk-index"];
const _hoisted_2 = ["onClick"];
const _hoisted_3 = {
  key: 0,
  class: "WXE-plain-paste-switch-bar"
};
const _hoisted_4 = ["aria-label"];
const _sfc_main = /* @__PURE__ */ defineComponent({
  __name: "VirtualWeixueEditor",
  props: {
    modelValue: { default: () => [] },
    defaultTools: { default: () => [...DEFAULT_EDITOR_TOOLS] },
    enabledTools: { default: () => [] },
    placeholder: { default: "请输入内容..." },
    showLabel: { type: Boolean, default: false },
    uploadHandler: {},
    uploadApi: {},
    uploadPath: {},
    audioUploadPath: {},
    videoUploadPath: {},
    modelUpdateDelay: { default: 120 },
    markersUpdateDelay: { default: 250 },
    chunkSize: { default: 80 },
    overscan: { default: 2 },
    virtualHeight: { default: 720 },
    estimatedChunkHeight: { default: 2400 },
    showCharacterCount: { type: Boolean, default: true },
    editorId: {},
    showPlainTextPasteSwitch: { type: Boolean, default: true },
    maxCharacterCount: { default: null },
    enforceMaxCharacterCount: { type: Boolean, default: true },
    dropdownBlanks: { default: () => ({}) },
    questionSequence: { default: () => ({}) },
    questionSequenceLimit: { default: () => ({ ...DEFAULT_QUESTION_SEQUENCE_LIMITS }) },
    plugins: { default: () => [] }
  },
  emits: [
    "update:modelValue",
    "update:markers",
    "click-node",
    "plugins-ready",
    "plugin-event",
    "plugin-error"
  ],
  setup(__props, { expose: __expose, emit: __emit }) {
    const props = __props;
    const slots = useSlots();
    const emit = __emit;
    const scrollContainer = ref(null);
    const activeEditorRef = ref(null);
    const chunkBlocks = ref([]);
    const chunkKeys = ref([]);
    const chunkHeights = ref([]);
    const activeChunkIndex = ref(0);
    const scrollTop = ref(0);
    const viewportHeight = ref(0);
    const visibleChunkElements = /* @__PURE__ */ new Map();
    let resizeObserver = null;
    let measureFrame = 0;
    let lastEmittedValue = "";
    let lastEmittedMarkers = "";
    const normalizedChunkSize = computed(() => Math.max(1, Number(props.chunkSize) || 80));
    const normalizedOverscan = computed(() => Math.max(0, Number(props.overscan) || 0));
    const formattedVirtualHeight = computed(
      () => typeof props.virtualHeight === "number" ? `${props.virtualHeight}px` : props.virtualHeight
    );
    const pluginSignature = computed(() => getPluginsSignature(props.plugins || []));
    const pluginHost = computed(() => {
      pluginSignature.value;
      return createPluginHostSync(props.plugins || [], {
        onError: (error) => emit("plugin-error", error)
      });
    });
    const safeModelValue = (value) => normalizePortableTextContent(value);
    const getBlockKey = (block, fallback) => {
      return (block == null ? void 0 : block._key) || (block == null ? void 0 : block.id) || `${fallback}`;
    };
    const buildChunkState = (content) => {
      const safeContent = safeModelValue(content);
      const size = normalizedChunkSize.value;
      const nextBlocks = [];
      const nextKeys = [];
      if (!safeContent.length) {
        nextBlocks.push([]);
        nextKeys.push("empty");
        return { blocks: nextBlocks, keys: nextKeys };
      }
      for (let start = 0; start < safeContent.length; start += size) {
        const blocks = safeContent.slice(start, start + size);
        const firstKey = getBlockKey(blocks[0], start);
        nextBlocks.push(blocks);
        nextKeys.push(`${start}-${firstKey}`);
      }
      return { blocks: nextBlocks, keys: nextKeys };
    };
    const rebuildChunks = (content) => {
      const next = buildChunkState(content);
      chunkBlocks.value = next.blocks;
      chunkKeys.value = next.keys;
      chunkHeights.value = [];
      activeChunkIndex.value = Math.min(activeChunkIndex.value, Math.max(0, next.blocks.length - 1));
      scheduleMeasure();
    };
    const flattenChunks = () => {
      return chunkBlocks.value.flat().filter(Boolean);
    };
    const getChunkNormalBlankStartIndex = (chunkIndex) => countPortableTextNumberedNormalBlanks(
      chunkBlocks.value.slice(0, Math.max(0, chunkIndex)).flat()
    );
    const characterCount = computed(
      () => getEditorOriginContentCharacterCount(flattenChunks(), {
        questionSequence: props.questionSequence,
        host: pluginHost.value
      })
    );
    const normalizedMaxCharacterCount = computed(() => {
      if (props.maxCharacterCount === null)
        return null;
      const value = Number(props.maxCharacterCount);
      return Number.isFinite(value) && value >= 0 ? Math.floor(value) : null;
    });
    const shouldShowCharacterCount = computed(
      () => props.showCharacterCount && normalizedMaxCharacterCount.value !== null
    );
    const plainTextPasteEnabled = usePlainTextPasteEnabled(() => props.editorId);
    const activeChunkCharacterLimit = computed(() => {
      const max = normalizedMaxCharacterCount.value;
      if (max === null)
        return null;
      const otherBlocks = chunkBlocks.value.flatMap(
        (blocks, index) => index === activeChunkIndex.value ? [] : blocks
      );
      const otherCharacterCount = getEditorOriginContentCharacterCount(otherBlocks, {
        questionSequence: props.questionSequence,
        host: pluginHost.value
      });
      return Math.max(0, max - otherCharacterCount);
    });
    const isCharacterCountOverLimit = computed(() => {
      const max = normalizedMaxCharacterCount.value;
      return max !== null && characterCount.value > max;
    });
    const characterCountAriaLabel = computed(() => {
      const max = normalizedMaxCharacterCount.value;
      return max === null ? `当前字数 ${characterCount.value}` : `当前字数 ${characterCount.value}，上限 ${max}`;
    });
    const getChunkHeight = (index) => {
      var _a;
      if (chunkHeights.value[index])
        return chunkHeights.value[index];
      if (!((_a = chunkBlocks.value[index]) == null ? void 0 : _a.length))
        return Math.min(props.estimatedChunkHeight, 360);
      return props.estimatedChunkHeight;
    };
    const chunks = computed(
      () => chunkBlocks.value.map((blocks, index) => ({
        blocks,
        index,
        key: chunkKeys.value[index] || `${index}`
      }))
    );
    const updateViewportHeight = () => {
      var _a;
      viewportHeight.value = ((_a = scrollContainer.value) == null ? void 0 : _a.clientHeight) || 0;
    };
    const virtualWindow = computed(() => {
      const allChunks = chunks.value;
      const count = allChunks.length;
      const height = viewportHeight.value || (typeof props.virtualHeight === "number" ? props.virtualHeight : 720);
      const startEdge = Math.max(0, scrollTop.value);
      const endEdge = startEdge + height;
      let offset = 0;
      let start = 0;
      let end = count;
      let offsetTop = 0;
      let foundStart = false;
      let foundEnd = false;
      for (let index = 0; index < count; index += 1) {
        const chunkHeight = getChunkHeight(index);
        const nextOffset = offset + chunkHeight;
        if (!foundStart && nextOffset >= startEdge) {
          start = Math.max(0, index - normalizedOverscan.value);
          offsetTop = offset;
          for (let cursor = index - 1; cursor >= start; cursor -= 1) {
            offsetTop -= getChunkHeight(cursor);
          }
          foundStart = true;
        }
        if (foundStart && !foundEnd && offset > endEdge) {
          end = Math.min(count, index + normalizedOverscan.value);
          foundEnd = true;
        }
        offset = nextOffset;
      }
      if (!foundStart) {
        start = Math.max(0, count - normalizedOverscan.value);
        offsetTop = 0;
        for (let index = 0; index < start; index += 1) {
          offsetTop += getChunkHeight(index);
        }
      }
      return {
        start,
        end,
        offsetTop,
        totalHeight: offset,
        items: allChunks.slice(start, end)
      };
    });
    const scheduleMeasure = () => {
      if (typeof requestAnimationFrame !== "function")
        return;
      if (measureFrame)
        cancelAnimationFrame(measureFrame);
      measureFrame = requestAnimationFrame(() => {
        measureFrame = 0;
        const nextHeights = chunkHeights.value.slice();
        let changed = false;
        visibleChunkElements.forEach((element, index) => {
          const height = Math.ceil(element.offsetHeight);
          if (height > 0 && Math.abs((nextHeights[index] || 0) - height) > 1) {
            nextHeights[index] = height;
            changed = true;
          }
        });
        if (changed)
          chunkHeights.value = nextHeights;
      });
    };
    const setChunkElement = (index, element) => {
      const previous = visibleChunkElements.get(index);
      if (previous && previous !== element)
        resizeObserver == null ? void 0 : resizeObserver.unobserve(previous);
      if (element) {
        visibleChunkElements.set(index, element);
        resizeObserver == null ? void 0 : resizeObserver.observe(element);
        scheduleMeasure();
      } else {
        visibleChunkElements.delete(index);
      }
    };
    const setActiveEditorRef = (instance) => {
      activeEditorRef.value = instance || null;
    };
    const handleScroll = (event) => {
      scrollTop.value = event.target.scrollTop || 0;
    };
    const emitMarkersFromContent = (content) => {
      const markers = extractPortableTextMarkers(content);
      const nextJson = JSON.stringify(markers);
      if (nextJson === lastEmittedMarkers)
        return;
      lastEmittedMarkers = nextJson;
      emit("update:markers", markers);
    };
    const emitFullValue = () => {
      const nextValue = flattenChunks();
      const nextJson = JSON.stringify(nextValue);
      if (nextJson !== lastEmittedValue) {
        lastEmittedValue = nextJson;
        emit("update:modelValue", nextValue);
      }
      emitMarkersFromContent(nextValue);
    };
    const handleChunkModelUpdate = (chunkIndex, chunkKey, value) => {
      if (!chunkBlocks.value[chunkIndex] || chunkKeys.value[chunkIndex] !== chunkKey)
        return;
      const nextBlocks = chunkBlocks.value.slice();
      nextBlocks[chunkIndex] = safeModelValue(value);
      chunkBlocks.value = nextBlocks;
      emitFullValue();
      nextTick(scheduleMeasure);
    };
    const activateChunk = (chunkIndex) => {
      var _a, _b, _c, _d;
      if (chunkIndex === activeChunkIndex.value)
        return;
      (_b = (_a = activeEditorRef.value) == null ? void 0 : _a.flush) == null ? void 0 : _b.call(_a);
      (_d = (_c = activeEditorRef.value) == null ? void 0 : _c.releaseSelections) == null ? void 0 : _d.call(_c);
      activeChunkIndex.value = chunkIndex;
      nextTick(scheduleMeasure);
    };
    const flush = () => {
      var _a, _b;
      (_b = (_a = activeEditorRef.value) == null ? void 0 : _a.flush) == null ? void 0 : _b.call(_a);
      emitFullValue();
    };
    const releaseSelections = () => {
      var _a, _b;
      return (_b = (_a = activeEditorRef.value) == null ? void 0 : _a.releaseSelections) == null ? void 0 : _b.call(_a);
    };
    const hasDropdownBlank = () => {
      var _a, _b;
      (_b = (_a = activeEditorRef.value) == null ? void 0 : _a.flush) == null ? void 0 : _b.call(_a);
      return extractPortableTextMarkers(flattenChunks()).dropdownBlanks.length > 0;
    };
    const canInsertDropdownBlank = () => !hasDropdownBlank();
    const collectPortableTextQuestionSequences = (value, counts, visited) => {
      if (!value || typeof value !== "object" || visited.has(value))
        return;
      visited.add(value);
      if (value._type === "questionSequence") {
        counts[normalizeQuestionSequenceVariant(value.variant)] += 1;
      }
      Object.values(value).forEach((nestedValue) => {
        collectPortableTextQuestionSequences(nestedValue, counts, visited);
      });
    };
    const getQuestionSequenceCounts = () => {
      var _a, _b;
      (_b = (_a = activeEditorRef.value) == null ? void 0 : _a.flush) == null ? void 0 : _b.call(_a);
      const counts = createQuestionSequenceCounts();
      const visited = /* @__PURE__ */ new Set();
      flattenChunks().forEach((block) => {
        collectPortableTextQuestionSequences(block, counts, visited);
      });
      return counts;
    };
    const getQuestionSequenceCount = () => getQuestionSequenceTotalCount(getQuestionSequenceCounts());
    const hasQuestionSequence = () => getQuestionSequenceCount() > 0;
    const canInsertQuestionSequence = (variant) => {
      const counts = getQuestionSequenceCounts();
      const totalCount = getQuestionSequenceTotalCount(counts);
      const canInsert = (targetVariant) => canInsertQuestionSequenceVariant(
        targetVariant,
        props.questionSequenceLimit,
        counts,
        totalCount
      );
      return variant ? canInsert(variant) : QUESTION_SEQUENCE_VARIANTS.some(canInsert);
    };
    function walkPortableTextChildren(children2, visitor, markDefs = []) {
      (children2 || []).forEach((child) => {
        visitor(child, markDefs);
        if (Array.isArray(child.children))
          walkPortableTextChildren(child.children, visitor, markDefs);
        if (Array.isArray(child.content))
          walkPortableTextBlocks(child.content, visitor);
      });
    }
    function walkPortableTextBlocks(blocks, visitor) {
      (blocks || []).forEach((block) => {
        const markDefs = Array.isArray(block == null ? void 0 : block.markDefs) ? block.markDefs : [];
        if ((block == null ? void 0 : block._type) === "image" || (block == null ? void 0 : block._type) === "inlineImage" || (block == null ? void 0 : block._type) === "mainImage") {
          visitor(block, markDefs);
        }
        if (Array.isArray(block == null ? void 0 : block.children)) {
          walkPortableTextChildren(block.children, visitor, markDefs);
        }
        if (Array.isArray(block == null ? void 0 : block.content)) {
          walkPortableTextBlocks(block.content, visitor);
        }
        if (Array.isArray(block == null ? void 0 : block.columns)) {
          block.columns.forEach((column) => walkPortableTextBlocks(column == null ? void 0 : column.children, visitor));
        }
        if (Array.isArray(block == null ? void 0 : block.steps)) {
          block.steps.forEach((step) => {
            walkPortableTextChildren(step == null ? void 0 : step.children, visitor, (step == null ? void 0 : step.markDefs) || []);
          });
        }
        if (Array.isArray(block == null ? void 0 : block.nodes)) {
          block.nodes.forEach((node) => {
            walkPortableTextChildren(node == null ? void 0 : node.children, visitor, (node == null ? void 0 : node.markDefs) || []);
          });
        }
        if (Array.isArray(block == null ? void 0 : block.edges)) {
          block.edges.forEach((edge) => {
            if (edge == null ? void 0 : edge.label) {
              walkPortableTextChildren(edge.label.children, visitor, edge.label.markDefs || []);
            }
          });
        }
        if (Array.isArray(block == null ? void 0 : block.rows)) {
          block.rows.forEach((row) => {
            (row.cells || []).forEach((cell) => walkPortableTextBlocks(cell.content, visitor));
          });
        }
      });
    }
    function extractPortableTextMarkers(content) {
      const result = {
        highlights: [],
        markers: [],
        squares: [],
        blanks: [],
        wordBlanks: [],
        dropdownBlanks: [],
        normalBlanks: [],
        imageBlanks: [],
        contentOptions: []
      };
      const highlightMap = /* @__PURE__ */ new Map();
      const contentOptionMap = /* @__PURE__ */ new Map();
      walkPortableTextBlocks(content, (child, markDefs) => {
        if (!child)
          return;
        if (child._type === "blank")
          result.blanks.push(child);
        if (child._type === "insertSquare")
          result.squares.push(child);
        if (child._type === "paragraphMarker")
          result.markers.push(child);
        if (child._type === "wordBlank")
          result.wordBlanks.push(child);
        if (child._type === "dropdownBlank")
          result.dropdownBlanks.push(child);
        if (child._type === "normalBlank" && child.variant !== "example")
          result.normalBlanks.push(child);
        if ((child._type === "image" || child._type === "mainImage") && Array.isArray(child.blanks)) {
          normalizeImageBlankRegions(child.blanks).forEach((blank) => {
            result.imageBlanks.push({
              ...blank,
              source: "image",
              imageKey: child._key || "",
              imageSrc: child.src || "",
              imageCaption: child.caption || ""
            });
          });
        }
        if (child._type === "contentOptionBlock") {
          const group = normalizeContentOptionBlock(child);
          contentOptionMap.set(group._key, {
            ...group,
            id: group._key,
            content: group.name || group.range_content,
            __rangeText: group.range_content || child.content || ""
          });
        }
        const childText = child._type === "span" ? child.text || "" : child._type === "latexFormula" ? child.latex || child.title || "" : "";
        if (!childText)
          return;
        const markDefMap = new Map((markDefs || []).map((markDef) => [markDef._key, markDef]));
        (child.marks || []).forEach((markKey) => {
          const markDef = markDefMap.get(markKey);
          if ((markDef == null ? void 0 : markDef._type) === "questionHighlight") {
            if (!highlightMap.has(markDef._key)) {
              highlightMap.set(markDef._key, {
                id: markDef._key,
                type: "highlight",
                text: childText
              });
            } else {
              highlightMap.get(markDef._key).text += childText;
            }
          }
          if ((markDef == null ? void 0 : markDef._type) === "contentOptionBlock") {
            getContentOptionGroups$1(markDef).forEach((group) => {
              if (!contentOptionMap.has(group._key)) {
                contentOptionMap.set(group._key, {
                  ...group,
                  id: group._key,
                  content: group.name || group.range_content,
                  __rangeText: ""
                });
              }
              contentOptionMap.get(group._key).__rangeText += childText;
            });
          }
        });
      });
      result.highlights = Array.from(highlightMap.values());
      result.contentOptions = Array.from(contentOptionMap.values()).map((group) => {
        const { __rangeText, ...rest } = group;
        return {
          ...rest,
          range_content: rest.range_content || (__rangeText || "").replace(/\s+/g, " ").trim()
        };
      });
      return applyPluginMarkerExtractors(
        result,
        content,
        "portableText",
        { host: pluginHost.value }
      );
    }
    watch(
      () => props.modelValue,
      (nextValue) => {
        const nextJson = JSON.stringify(safeModelValue(nextValue));
        if (nextJson === lastEmittedValue)
          return;
        const safeNextValue = safeModelValue(nextValue);
        rebuildChunks(safeNextValue);
        lastEmittedValue = nextJson;
        emitMarkersFromContent(safeNextValue);
        if (isPortableTextStringInput(nextValue)) {
          emit("update:modelValue", safeNextValue);
        }
      },
      { deep: true, immediate: true }
    );
    watch(
      () => props.chunkSize,
      () => {
        rebuildChunks(flattenChunks());
      }
    );
    onMounted(() => {
      updateViewportHeight();
      if (typeof ResizeObserver === "function" && scrollContainer.value) {
        resizeObserver = new ResizeObserver(() => {
          updateViewportHeight();
          scheduleMeasure();
        });
        resizeObserver.observe(scrollContainer.value);
        visibleChunkElements.forEach((element) => resizeObserver == null ? void 0 : resizeObserver.observe(element));
      }
      nextTick(scheduleMeasure);
    });
    onBeforeUnmount(() => {
      flush();
      if (resizeObserver) {
        resizeObserver.disconnect();
        resizeObserver = null;
      }
      if (measureFrame) {
        cancelAnimationFrame(measureFrame);
        measureFrame = 0;
      }
    });
    __expose({
      flush,
      activateChunk,
      getActiveChunkIndex: () => activeChunkIndex.value,
      getActiveEditor: () => {
        var _a, _b;
        return ((_b = (_a = activeEditorRef.value) == null ? void 0 : _a.getEditor) == null ? void 0 : _b.call(_a)) || null;
      },
      isReady: () => {
        var _a, _b;
        return ((_b = (_a = activeEditorRef.value) == null ? void 0 : _a.isReady) == null ? void 0 : _b.call(_a)) || false;
      },
      getPluginApi: (pluginId) => {
        var _a, _b;
        return (_b = (_a = activeEditorRef.value) == null ? void 0 : _a.getPluginApi) == null ? void 0 : _b.call(_a, pluginId);
      },
      captureSelection: () => {
        var _a, _b;
        return ((_b = (_a = activeEditorRef.value) == null ? void 0 : _a.captureSelection) == null ? void 0 : _b.call(_a)) || null;
      },
      restoreSelection: (handle) => {
        var _a, _b;
        return ((_b = (_a = activeEditorRef.value) == null ? void 0 : _a.restoreSelection) == null ? void 0 : _b.call(_a, handle)) || false;
      },
      releaseSelection: (handle) => {
        var _a, _b;
        return (_b = (_a = activeEditorRef.value) == null ? void 0 : _a.releaseSelection) == null ? void 0 : _b.call(_a, handle);
      },
      releaseSelections,
      insertContent: (content, options) => {
        var _a, _b;
        return ((_b = (_a = activeEditorRef.value) == null ? void 0 : _a.insertContent) == null ? void 0 : _b.call(_a, content, options)) || false;
      },
      hasDropdownBlank,
      canInsertDropdownBlank,
      hasQuestionSequence,
      canInsertQuestionSequence
    });
    return (_ctx, _cache) => {
      return openBlock(), createElementBlock("div", {
        class: normalizeClass(["WXE-virtual-editor-wrapper", {
          "has-character-count": shouldShowCharacterCount.value,
          "has-plain-paste-switch": __props.showPlainTextPasteSwitch
        }]),
        style: normalizeStyle({ "--wxe-paragraph-number-virtual-gutter": unref(paragraphNumberGutterWidth)(flattenChunks()) })
      }, [
        createElementVNode("div", {
          ref_key: "scrollContainer",
          ref: scrollContainer,
          class: "WXE-virtual-editor-scroll",
          style: normalizeStyle({ height: formattedVirtualHeight.value }),
          onScroll: handleScroll
        }, [
          createElementVNode("div", {
            class: "WXE-virtual-editor-spacer",
            style: normalizeStyle({ height: `${virtualWindow.value.totalHeight}px` })
          }, [
            createElementVNode("div", {
              class: "WXE-virtual-editor-items",
              style: normalizeStyle({ transform: `translateY(${virtualWindow.value.offsetTop}px)` })
            }, [
              (openBlock(true), createElementBlock(Fragment$1, null, renderList(virtualWindow.value.items, (chunk) => {
                return openBlock(), createElementBlock("section", {
                  key: chunk.key,
                  ref_for: true,
                  ref: (element) => setChunkElement(chunk.index, element),
                  class: normalizeClass(["WXE-virtual-editor-chunk", { "is-active": chunk.index === activeChunkIndex.value }]),
                  "data-chunk-index": chunk.index
                }, [
                  chunk.index === activeChunkIndex.value ? (openBlock(), createBlock(_sfc_main$1, {
                    key: 0,
                    ref_for: true,
                    ref: setActiveEditorRef,
                    "model-value": chunk.blocks,
                    "default-tools": __props.defaultTools,
                    "enabled-tools": __props.enabledTools,
                    placeholder: __props.placeholder,
                    "show-label": __props.showLabel,
                    "upload-handler": __props.uploadHandler,
                    "upload-api": __props.uploadApi,
                    "upload-path": __props.uploadPath,
                    "audio-upload-path": __props.audioUploadPath,
                    "video-upload-path": __props.videoUploadPath,
                    "dropdown-blanks": __props.dropdownBlanks,
                    "question-sequence": __props.questionSequence,
                    "question-sequence-limit": __props.questionSequenceLimit,
                    "question-sequence-count": getQuestionSequenceCount,
                    "question-sequence-counts": getQuestionSequenceCounts,
                    "model-update-delay": __props.modelUpdateDelay,
                    "markers-update-delay": __props.markersUpdateDelay,
                    "editor-id": __props.editorId,
                    "normal-blank-start-index": getChunkNormalBlankStartIndex(chunk.index),
                    "show-character-count": false,
                    "show-plain-text-paste-switch": false,
                    "max-character-count": activeChunkCharacterLimit.value,
                    "enforce-max-character-count": __props.enforceMaxCharacterCount,
                    plugins: __props.plugins,
                    "onUpdate:modelValue": (value) => handleChunkModelUpdate(chunk.index, chunk.key, value),
                    "onUpdate:markers": _cache[0] || (_cache[0] = () => emitMarkersFromContent(flattenChunks())),
                    onClickNode: _cache[1] || (_cache[1] = (event) => emit("click-node", event)),
                    onPluginsReady: _cache[2] || (_cache[2] = (event) => emit("plugins-ready", event)),
                    onPluginEvent: _cache[3] || (_cache[3] = (event) => emit("plugin-event", event)),
                    onPluginError: _cache[4] || (_cache[4] = (event) => emit("plugin-error", event))
                  }, createSlots({ _: 2 }, [
                    slots.toolbar ? {
                      name: "toolbar",
                      fn: withCtx((context) => [
                        renderSlot(_ctx.$slots, "toolbar", mergeProps({ ref_for: true }, context), void 0, true)
                      ]),
                      key: "0"
                    } : void 0,
                    slots["toolbar-prepend"] ? {
                      name: "toolbar-prepend",
                      fn: withCtx((context) => [
                        renderSlot(_ctx.$slots, "toolbar-prepend", mergeProps({ ref_for: true }, context), void 0, true)
                      ]),
                      key: "1"
                    } : void 0,
                    slots["toolbar-append"] ? {
                      name: "toolbar-append",
                      fn: withCtx((context) => [
                        renderSlot(_ctx.$slots, "toolbar-append", mergeProps({ ref_for: true }, context), void 0, true)
                      ]),
                      key: "2"
                    } : void 0
                  ]), 1032, ["model-value", "default-tools", "enabled-tools", "placeholder", "show-label", "upload-handler", "upload-api", "upload-path", "audio-upload-path", "video-upload-path", "dropdown-blanks", "question-sequence", "question-sequence-limit", "model-update-delay", "markers-update-delay", "editor-id", "normal-blank-start-index", "max-character-count", "enforce-max-character-count", "plugins", "onUpdate:modelValue"])) : (openBlock(), createElementBlock("div", {
                    key: 1,
                    class: "WXE-virtual-editor-render-chunk",
                    onClick: ($event) => activateChunk(chunk.index)
                  }, [
                    createVNode(unref(WeixueRenderVue), {
                      "model-value": chunk.blocks,
                      "dropdown-blanks": __props.dropdownBlanks,
                      "question-sequence": __props.questionSequence,
                      plugins: __props.plugins,
                      "normal-blank-start-index": getChunkNormalBlankStartIndex(chunk.index)
                    }, null, 8, ["model-value", "dropdown-blanks", "question-sequence", "plugins", "normal-blank-start-index"])
                  ], 8, _hoisted_2))
                ], 10, _hoisted_1);
              }), 128))
            ], 4)
          ], 4)
        ], 36),
        __props.showPlainTextPasteSwitch ? (openBlock(), createElementBlock("div", _hoisted_3, [
          createVNode(PlainTextPasteSwitch, {
            modelValue: unref(plainTextPasteEnabled),
            "onUpdate:modelValue": _cache[5] || (_cache[5] = ($event) => isRef(plainTextPasteEnabled) ? plainTextPasteEnabled.value = $event : null)
          }, null, 8, ["modelValue"])
        ])) : createCommentVNode("", true),
        shouldShowCharacterCount.value ? (openBlock(), createElementBlock("div", {
          key: 1,
          class: normalizeClass(["WXE-character-count", { "is-over-limit": isCharacterCountOverLimit.value }]),
          role: "status",
          "aria-live": "polite",
          "aria-label": characterCountAriaLabel.value
        }, [
          createTextVNode(toDisplayString(characterCount.value), 1),
          normalizedMaxCharacterCount.value !== null ? (openBlock(), createElementBlock(Fragment$1, { key: 0 }, [
            createTextVNode("/" + toDisplayString(normalizedMaxCharacterCount.value), 1)
          ], 64)) : createCommentVNode("", true)
        ], 10, _hoisted_4)) : createCommentVNode("", true)
      ], 6);
    };
  }
});
const VirtualWeixueEditor_vue_vue_type_style_index_0_scoped_36343d09_lang = "";
const VirtualWeixueEditor = /* @__PURE__ */ _export_sfc(_sfc_main, [["__scopeId", "data-v-36343d09"]]);
function openLatexFormulaDialog(options = {}) {
  return new Promise((resolve) => {
    if (typeof document === "undefined") {
      resolve(null);
      return;
    }
    const container = document.createElement("div");
    container.className = "wxe-latex-dialog-mount-node";
    document.body.appendChild(container);
    const visible = ref(true);
    const cleanup = () => {
      visible.value = false;
      setTimeout(() => {
        try {
          app.unmount();
          container.remove();
        } catch {
        }
      }, 100);
    };
    const handleConfirm = (value) => {
      cleanup();
      resolve(value);
    };
    const handleCancel = () => {
      cleanup();
      resolve(null);
    };
    const app = createApp({
      setup() {
        return () => h(LatexFormulaDialog, {
          visible: visible.value,
          "onUpdate:visible": (val) => {
            visible.value = val;
            if (!val) {
              cleanup();
              resolve(null);
            }
          },
          modelValue: options.initialValue ?? options.latex,
          displayMode: options.displayMode,
          subject: options.subject,
          dialogTitle: options.dialogTitle,
          dialogSubtitle: options.dialogSubtitle,
          allowEmpty: options.allowEmpty,
          onConfirm: handleConfirm,
          onCancel: handleCancel
        });
      }
    });
    app.mount(container);
  });
}
_sfc_main$1.install = (app, options) => {
  if (options) {
    provideGlobalConfig(options);
  }
  app.component("WeixueEditor", _sfc_main$1);
  app.component("VirtualWeixueEditor", VirtualWeixueEditor);
  app.component("LatexFormulaDialog", LatexFormulaDialog);
};
const install = (app, options) => {
  if (options) {
    provideGlobalConfig(options);
  }
  app.component("WeixueEditor", _sfc_main$1);
  app.component("VirtualWeixueEditor", VirtualWeixueEditor);
  app.component("LatexFormulaDialog", LatexFormulaDialog);
};
export {
  DEFAULT_EDITOR_TOOLS as D,
  EDITOR_TOOLS as E,
  LatexFormulaDialog as L,
  VirtualWeixueEditor as V,
  _sfc_main$1 as _,
  generateSquareId as a,
  generateParagraphId as b,
  getParagraphNumberTarget as c,
  generateHighlightId as d,
  generateWordBlankId as e,
  generateDropdownBlankId as f,
  generateBlankId as g,
  generateNormalBlankId as h,
  isSelectionInFreeLayout as i,
  insertEmptyContainer as j,
  install as k,
  parseMarkdownLikeTextToTiptap as l,
  parseFeishuMarkdownToPortableText as m,
  parseFeishuMarkdownToTiptap as n,
  openLatexFormulaDialog as o,
  parseMarkdownLikeTextToPortableText as p,
  shouldParseAsFeishuMarkdown as q,
  EDITOR_TOOL_LABELS as r,
  shouldParseAsMarkdownLikeText as s,
  ENABLED_EDITOR_TOOLS as t,
  resolveEditorTools as u,
  wrapSelectedParagraphs as w
};
