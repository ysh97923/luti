import type {
  EditorJsonTarget,
  PortableTextBlock,
  PortableTextBlockStyle,
  PortableTextChild,
  PortableTextContent,
  PortableTextLatexFormula,
  PortableTextMarkDef,
  PortableTextSpan,
  PortableTextTextBlock,
  RichTextConvertOptions,
  RichTextConvertResult,
  TiptapDocument,
  TiptapMark,
  TiptapNode,
} from "../dto/editor.dto.js";

type HtmlNode = HtmlElementNode | HtmlTextNode;

interface HtmlRootNode {
  type: "root";
  children: HtmlNode[];
}

interface HtmlElementNode {
  type: "element";
  tagName: string;
  attributes: Record<string, string>;
  children: HtmlNode[];
}

interface HtmlTextNode {
  type: "text";
  text: string;
}

interface InlineContext {
  marks: string[];
  markDefs: PortableTextMarkDef[];
  linkMarkMap: Map<string, string>;
  preserveWhitespace?: boolean;
}

const VOID_ELEMENTS = new Set([
  "area",
  "base",
  "br",
  "col",
  "embed",
  "hr",
  "img",
  "input",
  "link",
  "meta",
  "param",
  "source",
  "track",
  "wbr",
]);

const SKIP_CONTENT_TAGS = ["script", "style", "noscript", "template", "iframe", "object", "embed"];
const TEXT_BLOCK_TAGS = new Set(["p", "h1", "h2", "h3", "h4", "h5", "h6", "pre"]);
const CONTAINER_TAGS = new Set([
  "article",
  "aside",
  "body",
  "center",
  "div",
  "footer",
  "header",
  "main",
  "section",
]);
const STRUCTURAL_BLOCK_TAGS = new Set([
  ...TEXT_BLOCK_TAGS,
  ...CONTAINER_TAGS,
  "blockquote",
  "figure",
  "hr",
  "img",
  "li",
  "ol",
  "table",
  "ul",
]);

const MARK_TO_TIPTAP: Record<string, string> = {
  strong: "bold",
  em: "italic",
  underline: "underline",
  strike: "strike",
  code: "code",
};

const MATH_OPERATOR_TO_LATEX: Record<string, string> = {
  "−": "-",
  "–": "-",
  "—": "-",
  "±": "\\pm ",
  "∓": "\\mp ",
  "×": "\\times ",
  "÷": "\\div ",
  "·": "\\cdot ",
  "⋅": "\\cdot ",
  "∴": "\\therefore ",
  "∵": "\\because ",
  "≤": "\\le ",
  "≥": "\\ge ",
  "≠": "\\neq ",
  "≈": "\\approx ",
  "∞": "\\infty ",
  "⊥": "\\perp ",
  "∥": "\\parallel ",
  "∈": "\\in ",
  "∉": "\\notin ",
  "∪": "\\cup ",
  "∩": "\\cap ",
  "∑": "\\sum ",
  "∏": "\\prod ",
  "→": "\\to ",
  "←": "\\leftarrow ",
  "↔": "\\leftrightarrow ",
  "⇒": "\\Rightarrow ",
  "⇔": "\\Leftrightarrow ",
};

const STYLE_TO_NODE_TYPE: Record<PortableTextBlockStyle, string> = {
  normal: "paragraph",
  h1: "heading",
  h2: "heading",
  h3: "heading",
  h4: "heading",
  h5: "heading",
  h6: "heading",
  blockquote: "blockquote",
};

export class RichTextConverterService {
  convertRichTextToEditorJson(input: string, options: RichTextConvertOptions = {}): RichTextConvertResult {
    const target = this.normalizeTarget(options.target);
    const portableText = this.richTextToPortableText(input);

    if (target === "tiptap") {
      return {
        target,
        content: this.portableTextToTiptap(portableText),
      };
    }

    if (target === "both") {
      return {
        target,
        portableText,
        tiptap: this.portableTextToTiptap(portableText),
      };
    }

    return {
      target,
      content: portableText,
    };
  }

  richTextToPortableText(input: string): PortableTextContent {
    const root = this.parseHtml(this.normalizeText(input));
    return this.removeEmptyTrailingBlocks(this.convertContainerChildren(root.children));
  }

  portableTextToTiptap(content: PortableTextContent): TiptapDocument {
    if (!content.length) {
      return {
        type: "doc",
        content: [{ type: "paragraph" }],
      };
    }

    const nodes = content.map((block) => this.convertPortableBlockToTiptap(block)).filter(Boolean) as TiptapNode[];
    return {
      type: "doc",
      content: nodes.length ? nodes : [{ type: "paragraph" }],
    };
  }

  private parseHtml(input: string): HtmlRootNode {
    const html = this.stripSkippedContent(input);
    const root: HtmlRootNode = { type: "root", children: [] };
    const stack: Array<HtmlRootNode | HtmlElementNode> = [root];
    const tokens = html.match(/<!--[\s\S]*?-->|<!doctype[^>]*>|<\/?[a-zA-Z][^>]*>|[^<]+|</gi) || [];

    for (const token of tokens) {
      if (token.startsWith("<!--") || /^<!doctype/i.test(token)) continue;

      if (token === "<") {
        this.appendText(stack[stack.length - 1], token);
        continue;
      }

      const closingTag = token.match(/^<\s*\/\s*([a-zA-Z][^\s>]*)[^>]*>$/);
      if (closingTag) {
        this.closeElement(stack, closingTag[1].toLowerCase());
        continue;
      }

      if (token.startsWith("<")) {
        const element = this.parseStartTag(token);
        if (!element) {
          this.appendText(stack[stack.length - 1], token);
          continue;
        }

        this.appendElement(stack[stack.length - 1], element.node);
        if (!element.selfClosing) {
          stack.push(element.node);
        }
        continue;
      }

      this.appendText(stack[stack.length - 1], token);
    }

    return root;
  }

  private parseStartTag(token: string): { node: HtmlElementNode; selfClosing: boolean } | null {
    const match = token.match(/^<\s*([a-zA-Z][^\s/>]*)\s*([^>]*)>$/);
    if (!match) return null;

    const tagName = match[1].toLowerCase();
    const rawAttributes = match[2] || "";
    return {
      node: {
        type: "element",
        tagName,
        attributes: this.parseAttributes(rawAttributes),
        children: [],
      },
      selfClosing: VOID_ELEMENTS.has(tagName) || /\/\s*>$/.test(token),
    };
  }

  private parseAttributes(input: string): Record<string, string> {
    const attrs: Record<string, string> = {};
    const attrPattern = /([^\s"'=<>`/]+)(?:\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s"'=<>`]+)))?/g;
    let match: RegExpExecArray | null;

    while ((match = attrPattern.exec(input.replace(/\/\s*$/, "")))) {
      const name = match[1].toLowerCase();
      const value = match[2] ?? match[3] ?? match[4] ?? "";
      attrs[name] = this.decodeEntities(value);
    }

    return attrs;
  }

  private convertContainerChildren(nodes: HtmlNode[]): PortableTextContent {
    const blocks: PortableTextContent = [];
    let inlineBuffer: HtmlNode[] = [];

    const flushInlineBuffer = () => {
      const block = this.createTextBlock(inlineBuffer, "normal");
      if (block) blocks.push(block);
      inlineBuffer = [];
    };

    nodes.forEach((node) => {
      if (node.type === "text") {
        if (this.hasVisibleText(node.text) || inlineBuffer.length) {
          inlineBuffer.push(node);
        }
        return;
      }

      if (this.isStructuralBlock(node)) {
        flushInlineBuffer();
        blocks.push(...this.convertElementToBlocks(node));
        return;
      }

      inlineBuffer.push(node);
    });

    flushInlineBuffer();
    return blocks;
  }

  private convertElementToBlocks(element: HtmlElementNode): PortableTextContent {
    const { tagName } = element;

    if (this.isLatexFormulaElement(element) && this.getLatexFormulaDisplayMode(element) === "block") {
      return [this.createLatexFormulaBlock(element)];
    }

    if (TEXT_BLOCK_TAGS.has(tagName)) {
      return this.convertTextElementToBlocks(element, this.getBlockStyle(tagName));
    }

    if (tagName === "blockquote") {
      return this.convertBlockquoteElement(element);
    }

    if (tagName === "ul" || tagName === "ol") {
      const list = this.convertListElement(element);
      return list ? [list] : [];
    }

    if (tagName === "li") {
      const item = this.convertListItemElement(element);
      return item ? [item] : [];
    }

    if (tagName === "img") {
      const image = this.createImageBlock(element);
      return image ? [image] : [];
    }

    if (tagName === "hr") {
      return [
        {
          _key: this.createKey("hr"),
          _type: "horizontalRule",
        },
      ];
    }

    if (tagName === "table") {
      const table = this.convertTableElement(element);
      return table ? [table] : [];
    }

    if (tagName === "figure") {
      return this.convertFigureElement(element);
    }

    if (CONTAINER_TAGS.has(tagName)) {
      if (this.hasStructuralChildren(element)) {
        return this.convertContainerChildren(element.children);
      }
      return this.convertTextElementToBlocks(element, "normal");
    }

    return this.hasStructuralChildren(element)
      ? this.convertContainerChildren(element.children)
      : this.convertTextElementToBlocks(element, "normal");
  }

  private convertTextElementToBlocks(element: HtmlElementNode, style: PortableTextBlockStyle): PortableTextContent {
    if (style === "normal" && this.hasStructuralChildren(element)) {
      return this.convertContainerChildren(element.children);
    }

    const blocks: PortableTextContent = [];
    let inlineBuffer: HtmlNode[] = [];
    const blockStyles = this.getBlockStyles(element);

    const flushInlineBuffer = () => {
      const block = this.createTextBlock(inlineBuffer, style, blockStyles, element.tagName === "pre");
      if (block) blocks.push(block);
      inlineBuffer = [];
    };

    element.children.forEach((child) => {
      if (child.type === "element" && this.isStructuralBlock(child)) {
        flushInlineBuffer();
        blocks.push(...this.convertElementToBlocks(child));
        return;
      }

      inlineBuffer.push(child);
    });

    flushInlineBuffer();
    return blocks;
  }

  private convertBlockquoteElement(element: HtmlElementNode): PortableTextContent {
    const blocks = this.hasStructuralChildren(element)
      ? this.convertContainerChildren(element.children)
      : this.convertTextElementToBlocks(element, "blockquote");

    return blocks.map((block) => {
      if (block._type !== "block") return block;
      return {
        ...block,
        style: "blockquote",
      };
    });
  }

  private convertFigureElement(element: HtmlElementNode): PortableTextContent {
    const image = this.findFirstElement(element.children, "img");
    if (!image) return this.convertContainerChildren(element.children);

    const imageBlock = this.createImageBlock(image) as (PortableTextBlock & { caption?: string }) | null;
    if (!imageBlock) return this.convertContainerChildren(element.children);

    const caption = this.findFirstElement(element.children, "figcaption");
    if (caption) {
      imageBlock.caption = this.getPlainText(caption.children).trim();
    }
    return [imageBlock];
  }

  private convertListElement(element: HtmlElementNode): PortableTextBlock | null {
    const children = element.children
      .filter((child): child is HtmlElementNode => child.type === "element" && child.tagName === "li")
      .map((child) => this.convertListItemElement(child))
      .filter(Boolean) as PortableTextBlock[];

    if (!children.length) return null;

    return {
      _key: this.createKey(element.tagName === "ol" ? "ol" : "ul"),
      _type: element.tagName === "ol" ? "orderedList" : "bulletList",
      children,
    };
  }

  private convertListItemElement(element: HtmlElementNode): PortableTextBlock | null {
    const blocks: PortableTextContent = [];
    let inlineBuffer: HtmlNode[] = [];

    const flushInlineBuffer = () => {
      const block = this.createTextBlock(inlineBuffer, "normal");
      if (block) blocks.push(block);
      inlineBuffer = [];
    };

    element.children.forEach((child) => {
      if (child.type === "element" && (child.tagName === "ul" || child.tagName === "ol")) {
        flushInlineBuffer();
        const nestedList = this.convertListElement(child);
        if (nestedList) blocks.push(nestedList);
        return;
      }

      if (child.type === "element" && this.isStructuralBlock(child)) {
        flushInlineBuffer();
        blocks.push(...this.convertElementToBlocks(child));
        return;
      }

      inlineBuffer.push(child);
    });

    flushInlineBuffer();
    if (!blocks.length) return null;

    return {
      _key: this.createKey("li"),
      _type: "listItem",
      children: blocks,
    };
  }

  private convertTableElement(element: HtmlElementNode): PortableTextBlock | null {
    const rowElements = this.collectTableRows(element);
    const rows = rowElements.map((rowElement) => {
      const cells = rowElement.children
        .filter((child): child is HtmlElementNode => child.type === "element" && (child.tagName === "td" || child.tagName === "th"))
        .map((cellElement) => {
          const content = this.convertContainerChildren(cellElement.children);
          const styles = this.getCellStyles(cellElement);
          return {
            _key: this.createKey("cell"),
            _type: "tableCell",
            type: cellElement.tagName === "th" ? "header" : "cell",
            colspan: this.parsePositiveInteger(cellElement.attributes.colspan, 1),
            rowspan: this.parsePositiveInteger(cellElement.attributes.rowspan, 1),
            content: content.length ? content : [this.createEmptyTextBlock()],
            ...(Object.keys(styles).length ? { styles } : {}),
          };
        });

      return {
        _key: this.createKey("row"),
        _type: "tableRow",
        cells,
      };
    }).filter((row) => row.cells.length);

    if (!rows.length) return null;

    return {
      _key: this.createKey("table"),
      _type: "table",
      rows,
    };
  }

  private collectTableRows(element: HtmlElementNode): HtmlElementNode[] {
    if (element.tagName === "tr") return [element];
    if (element.tagName === "td" || element.tagName === "th") return [];

    return element.children.flatMap((child) => {
      if (child.type !== "element") return [];
      return this.collectTableRows(child);
    });
  }

  private createTextBlock(
    nodes: HtmlNode[],
    style: PortableTextBlockStyle,
    styles: Record<string, unknown> = {},
    preserveWhitespace = false,
  ): PortableTextTextBlock | null {
    if (!nodes.length) return null;

    const markDefs: PortableTextMarkDef[] = [];
    const children = this.normalizeInlineChildren(
      this.convertInlineNodes(nodes, {
        marks: [],
        markDefs,
      linkMarkMap: new Map(),
      preserveWhitespace,
    }),
      preserveWhitespace,
    );

    if (!children.length) return null;

    return {
      _key: this.createKey("b"),
      _type: "block",
      style,
      children,
      markDefs,
      ...(Object.keys(styles).length ? { styles } : {}),
    };
  }

  private createEmptyTextBlock(): PortableTextTextBlock {
    return {
      _key: this.createKey("b"),
      _type: "block",
      style: "normal",
      children: [
        {
          _key: this.createKey("s"),
          _type: "span",
          text: "",
          marks: [],
        },
      ],
      markDefs: [],
    };
  }

  private createLatexFormulaBlock(element: HtmlElementNode): PortableTextTextBlock {
    return {
      _key: this.createKey("b"),
      _type: "block",
      style: "normal",
      children: [this.createLatexFormulaChild(element)],
      markDefs: [],
      ...(Object.keys(this.getBlockStyles(element)).length ? { styles: this.getBlockStyles(element) } : {}),
    };
  }

  private convertInlineNodes(nodes: HtmlNode[], context: InlineContext): PortableTextChild[] {
    const children: PortableTextChild[] = [];

    nodes.forEach((node) => {
      if (node.type === "text") {
        const text = context.preserveWhitespace ? node.text : node.text.replace(/\s+/g, " ");
        if (text) children.push(this.createSpan(text, context.marks));
        return;
      }

      if (node.tagName === "br") {
        children.push(this.createSpan("\n", context.marks));
        return;
      }

      if (this.isLatexFormulaElement(node)) {
        children.push(this.createLatexFormulaChild(node, context.marks));
        return;
      }

      if (this.isStructuralBlock(node)) {
        const text = this.getPlainText([node]).replace(/\s+/g, " ");
        if (text) children.push(this.createSpan(text, context.marks));
        return;
      }

      children.push(...this.convertInlineNodes(node.children, this.extendInlineContext(node, context)));
    });

    return children;
  }

  private extendInlineContext(element: HtmlElementNode, context: InlineContext): InlineContext {
    const marks = [...context.marks];
    const addMark = (mark: string) => {
      if (!marks.includes(mark)) marks.push(mark);
    };

    switch (element.tagName) {
      case "b":
      case "strong":
        addMark("strong");
        break;
      case "em":
      case "i":
        addMark("em");
        break;
      case "u":
        addMark("underline");
        break;
      case "s":
      case "strike":
      case "del":
        addMark("strike");
        break;
      case "code":
      case "kbd":
      case "samp":
        addMark("code");
        break;
      case "sub":
        addMark("valign:sub");
        break;
      case "sup":
        addMark("valign:super");
        break;
      case "a": {
        const href = this.sanitizeLinkUrl(element.attributes.href);
        if (href) {
          const title = element.attributes.title || "";
          const blank = element.attributes.target !== "_self";
          const mapKey = ["link", href, title, String(blank)].join(":");
          let markKey = context.linkMarkMap.get(mapKey);
          if (!markKey) {
            markKey = this.createKey("link");
            context.linkMarkMap.set(mapKey, markKey);
            context.markDefs.push({
              _key: markKey,
              _type: "link",
              href,
              title,
              blank,
            });
          }
          addMark(markKey);
        }
        break;
      }
      default:
        break;
    }

    this.getInlineStyleMarks(element).forEach(addMark);

    return {
      ...context,
      marks,
    };
  }

  private normalizeInlineChildren(children: PortableTextChild[], preserveWhitespace: boolean): PortableTextChild[] {
    const normalized = children
      .map((child) => {
        if (child._type !== "span") return child;
        return {
          ...child,
          text: preserveWhitespace ? child.text.replace(/\r\n?/g, "\n") : child.text,
        };
      })
      .filter((child) => child._type !== "span" || child.text.length > 0);

    if (!preserveWhitespace) {
      this.trimEdgeWhitespace(normalized);
    }

    return this.mergeAdjacentSpans(normalized);
  }

  private trimEdgeWhitespace(children: PortableTextChild[]): void {
    while (children.length) {
      const first = children[0];
      if (first._type !== "span") break;
      first.text = first.text.replace(/^\s+/, "");
      if (first.text) break;
      children.shift();
    }

    while (children.length) {
      const last = children[children.length - 1];
      if (last._type !== "span") break;
      last.text = last.text.replace(/\s+$/, "");
      if (last.text) break;
      children.pop();
    }
  }

  private mergeAdjacentSpans(children: PortableTextChild[]): PortableTextChild[] {
    const merged: PortableTextChild[] = [];

    children.forEach((child) => {
      if (child._type !== "span") {
        merged.push(child);
        return;
      }

      const previous = merged[merged.length - 1];
      if (previous?._type === "span" && this.sameMarks(previous.marks, child.marks)) {
        previous.text += child.text;
        return;
      }
      merged.push(child);
    });

    return merged;
  }

  private sameMarks(left: string[], right: string[]): boolean {
    return left.length === right.length && left.every((mark, index) => mark === right[index]);
  }

  private createImageBlock(element: HtmlElementNode): PortableTextBlock | null {
    const src = this.sanitizeImageUrl(element.attributes.src);
    if (!src) return null;

    const styles: Record<string, unknown> = {
      display: "block",
      alignment: this.getAlignment(element) || "center",
    };
    const width = this.getDimension(element.attributes.width) || this.getDimension(this.getStyleValue(element, "width") || undefined) || "auto";
    const height = this.getDimension(element.attributes.height) || this.getDimension(this.getStyleValue(element, "height") || undefined) || "auto";
    styles.width = width;
    styles.height = height;

    return {
      _key: this.createKey("img"),
      _type: "image",
      src,
      asset: null,
      caption: element.attributes.alt || element.attributes.title || "",
      display: "block",
      alignment: styles.alignment,
      width,
      height,
      styles,
    };
  }

  private convertPortableBlockToTiptap(block: PortableTextBlock): TiptapNode | null {
    if (block._type === "block") {
      return this.convertTextBlockToTiptap(block as PortableTextTextBlock);
    }

    if (block._type === "bulletList" || block._type === "orderedList" || block._type === "listItem") {
      const blockWithChildren = block as PortableTextBlock & { children?: PortableTextBlock[] };
      return {
        type: block._type,
        attrs: { _key: block._key },
        content: (blockWithChildren.children || [])
          .map((child) => this.convertPortableBlockToTiptap(child))
          .filter(Boolean) as TiptapNode[],
      };
    }

    if (block._type === "horizontalRule") {
      return {
        type: "horizontalRule",
        attrs: { _key: block._key },
      };
    }

    if (block._type === "image") {
      const image = block as PortableTextBlock & Record<string, unknown>;
      const styles = (image.styles || {}) as Record<string, unknown>;
      return {
        type: "image",
        attrs: {
          _key: image._key,
          src: image.src || null,
          asset: image.asset || null,
          status: image.src ? "success" : "idle",
          display: styles.display || image.display || "block",
          alignment: styles.alignment || image.alignment || "center",
          verticalAlign: styles.verticalAlign || image.verticalAlign || null,
          width: styles.width || image.width || "auto",
          height: styles.height || image.height || "auto",
          caption: image.caption || "",
        },
      };
    }

    if (block._type === "table") {
      const table = block as PortableTextBlock & { rows?: Array<Record<string, any>> };
      return {
        type: "table",
        attrs: { _key: block._key },
        content: (table.rows || []).map((row) => ({
          type: "tableRow",
          attrs: {
            _key: row._key,
            height: row.styles?.height || row.height || null,
          },
          content: (row.cells || []).map((cell: Record<string, any>) => ({
            type: cell.type === "header" ? "tableHeader" : "tableCell",
            attrs: {
              _key: cell._key,
              backgroundColor: cell.styles?.backgroundColor || cell.backgroundColor || null,
              verticalAlign: cell.styles?.verticalAlign || cell.verticalAlign || null,
              colspan: cell.colspan || 1,
              rowspan: cell.rowspan || 1,
              colwidth: cell.styles?.colwidth || cell.colwidth || null,
              height: row.styles?.height || row.height || null,
            },
            content: cell.content?.length
              ? cell.content.map((cellBlock: PortableTextBlock) => this.convertPortableBlockToTiptap(cellBlock)).filter(Boolean)
              : [{ type: "paragraph" }],
          })),
        })),
      };
    }

    return null;
  }

  private convertTextBlockToTiptap(block: PortableTextTextBlock): TiptapNode {
    const nodeType = STYLE_TO_NODE_TYPE[block.style] || "paragraph";
    const attrs: Record<string, unknown> = { _key: block._key };
    if (nodeType === "heading") attrs.level = Number(block.style.replace("h", "")) || 1;
    if (block.styles?.textAlign) attrs.textAlign = block.styles.textAlign;

    const content = this.convertPortableChildrenToTiptap(block.children || [], block.markDefs || []);
    return {
      type: nodeType,
      attrs,
      ...(content.length ? { content } : {}),
    };
  }

  private convertPortableChildrenToTiptap(children: PortableTextChild[], markDefs: PortableTextMarkDef[]): TiptapNode[] {
    const markDefMap = new Map(markDefs.map((markDef) => [markDef._key, markDef]));

    return children
      .map((child) => {
        if (child._type === "span") {
          if (!child.text) return null;
          const marks = this.convertPortableMarksToTiptap(child.marks || [], markDefMap);
          return {
            type: "text",
            text: child.text,
            ...(marks.length ? { marks } : {}),
          };
        }

        if (child._type === "latexFormula") {
          return {
            type: "latexFormula",
            attrs: {
              _key: child._key,
              latex: child.latex || "",
              displayMode: child.displayMode || "inline",
              subject: child.subject || "math",
              title: child.title || "",
              source: child.source || "manual",
              styles: child.styles || {},
            },
          };
        }

        return null;
      })
      .filter(Boolean) as TiptapNode[];
  }

  private convertPortableMarksToTiptap(
    marks: string[],
    markDefMap: Map<string, PortableTextMarkDef>,
  ): TiptapMark[] {
    return marks
      .map((mark) => {
        if (MARK_TO_TIPTAP[mark]) return { type: MARK_TO_TIPTAP[mark] };
        if (mark.startsWith("color:")) {
          return { type: "textStyle", attrs: { color: mark.replace("color:", "") } };
        }
        if (mark.startsWith("bg:")) {
          return { type: "highlight", attrs: { color: mark.replace("bg:", "") } };
        }
        if (mark.startsWith("valign:")) {
          return { type: "textStyle", attrs: { verticalAlign: mark.replace("valign:", "") } };
        }

        const markDef = markDefMap.get(mark);
        if (markDef?._type === "link" && typeof markDef.href === "string") {
          return {
            type: "link",
            attrs: {
              href: markDef.href,
              title: typeof markDef.title === "string" ? markDef.title : null,
              target: markDef.blank === false ? null : "_blank",
            },
          };
        }

        return null;
      })
      .filter(Boolean) as TiptapMark[];
  }

  private getBlockStyle(tagName: string): PortableTextBlockStyle {
    if (tagName === "h1" || tagName === "h2" || tagName === "h3" || tagName === "h4" || tagName === "h5" || tagName === "h6") {
      return tagName;
    }
    return "normal";
  }

  private getBlockStyles(element: HtmlElementNode): Record<string, unknown> {
    const textAlign = this.getAlignment(element);
    return textAlign ? { textAlign } : {};
  }

  private getCellStyles(element: HtmlElementNode): Record<string, unknown> {
    const styles: Record<string, unknown> = {};
    const parsedStyle = this.parseStyle(element.attributes.style || "");
    const backgroundColor = this.normalizeCssColor(parsedStyle["background-color"]);
    const verticalAlign = this.normalizeVerticalAlign(parsedStyle["vertical-align"] || element.attributes.valign);
    const textAlign = this.getAlignment(element);

    if (backgroundColor) styles.backgroundColor = backgroundColor;
    if (verticalAlign) styles.verticalAlign = verticalAlign;
    if (textAlign) styles.textAlign = textAlign;

    return styles;
  }

  private getInlineStyleMarks(element: HtmlElementNode): string[] {
    const parsedStyle = this.parseStyle(element.attributes.style || "");
    const marks: string[] = [];
    const color = this.normalizeCssColor(parsedStyle.color);
    const backgroundColor = this.normalizeCssColor(parsedStyle["background-color"]);
    const verticalAlign = this.normalizeVerticalAlign(parsedStyle["vertical-align"]);

    if (color) marks.push(`color:${color}`);
    if (backgroundColor) marks.push(`bg:${backgroundColor}`);
    if (verticalAlign) marks.push(`valign:${verticalAlign}`);

    return marks;
  }

  private getStyleValue(element: HtmlElementNode, property: string): string | null {
    return this.parseStyle(element.attributes.style || "")[property] || null;
  }

  private parseStyle(input: string): Record<string, string> {
    const styles: Record<string, string> = {};
    input.split(";").forEach((declaration) => {
      const separatorIndex = declaration.indexOf(":");
      if (separatorIndex === -1) return;
      const property = declaration.slice(0, separatorIndex).trim().toLowerCase();
      const value = declaration.slice(separatorIndex + 1).trim().replace(/\s*!important$/i, "");
      if (property) styles[property] = value;
    });
    return styles;
  }

  private getAlignment(element: HtmlElementNode): "left" | "center" | "right" | "justify" | null {
    const styleAlign = this.parseStyle(element.attributes.style || "")["text-align"];
    const align = (styleAlign || element.attributes.align || "").trim().toLowerCase();
    if (align === "left" || align === "center" || align === "right" || align === "justify") return align;
    return null;
  }

  private normalizeCssColor(value?: string): string | null {
    if (!value) return null;
    const color = value.trim().replace(/\s*!important$/i, "");

    if (/^#[0-9a-f]{3,8}$/i.test(color)) return color;
    if (/^(rgb|rgba|hsl|hsla)\(\s*[\d.\s,%]+\)$/i.test(color)) return color;
    if (/^[a-z]+$/i.test(color)) return color;
    return null;
  }

  private normalizeVerticalAlign(value?: string): string | null {
    if (!value) return null;
    const normalized = value.trim().toLowerCase();
    if (["baseline", "sub", "super", "text-top", "text-bottom", "middle", "top", "bottom"].includes(normalized)) {
      return normalized;
    }
    return null;
  }

  private sanitizeLinkUrl(value?: string): string | null {
    if (!value) return null;
    const url = value.trim();
    if (!url || /[\u0000-\u001F\u007F\s]/.test(url)) return null;
    if (/^(https?:|mailto:|tel:|#|\/|\.\/|\.\.\/|\/\/)/i.test(url)) return url;
    return null;
  }

  private sanitizeImageUrl(value?: string): string | null {
    if (!value) return null;
    const url = value.trim();
    if (!url || /[\u0000-\u001F\u007F\s]/.test(url)) return null;
    if (/^(https?:|\/|\.\/|\.\.\/|\/\/)/i.test(url)) return url;
    if (/^data:image\/(png|jpe?g|gif|webp);base64,[a-z0-9+/=]+$/i.test(url)) return url;
    return null;
  }

  private getDimension(value?: string): string | null {
    if (!value) return null;
    const normalized = value.trim();
    if (/^\d+(\.\d+)?(px|em|rem|%)?$/.test(normalized)) return /^\d/.test(normalized) && !/[a-z%]$/i.test(normalized) ? `${normalized}px` : normalized;
    return null;
  }

  private parsePositiveInteger(value: string | undefined, fallback: number): number {
    const parsed = Number.parseInt(value || "", 10);
    return Number.isFinite(parsed) && parsed > 0 ? parsed : fallback;
  }

  private getPlainText(nodes: HtmlNode[]): string {
    return nodes
      .map((node) => {
        if (node.type === "text") return node.text;
        if (node.tagName === "br") return "\n";
        return this.getPlainText(node.children);
      })
      .join("");
  }

  private hasVisibleText(text: string): boolean {
    return text.replace(/\s+/g, "").length > 0;
  }

  private hasStructuralChildren(element: HtmlElementNode): boolean {
    return element.children.some((child) => child.type === "element" && this.isStructuralBlock(child));
  }

  private isLatexFormulaElement(element: HtmlElementNode): boolean {
    const className = element.attributes.class || "";
    const normalizedClassName = className.toLowerCase();
    const dataType = (element.attributes["data-type"] || "").toLowerCase();
    const scriptType = (element.attributes.type || "").toLowerCase();
    return Boolean(
      element.tagName === "math"
      || element.tagName === "mjx-container"
      || (element.tagName === "script" && scriptType.startsWith("math/tex"))
      || element.attributes["data-latex"]
      || element.attributes["data-tex"]
      || element.attributes["data-math"]
      || dataType === "latexformula"
      || normalizedClassName.includes("cherry-inlinemath")
      || normalizedClassName.includes("cherry-math"),
    );
  }

  private getLatexFormulaDisplayMode(element: HtmlElementNode): "inline" | "block" {
    const displayMode = (element.attributes["data-display-mode"] || "").toLowerCase();
    if (displayMode === "inline" || displayMode === "block") return displayMode;

    const scriptType = (element.attributes.type || "").toLowerCase();
    if (element.tagName === "script" && /mode\s*=\s*display/.test(scriptType)) {
      return "block";
    }

    const className = (element.attributes.class || "").toLowerCase();
    if (className.includes("cherry-math")) return "block";
    if (className.includes("cherry-inlinemath")) return "inline";
    return element.tagName === "div" ? "block" : "inline";
  }

  private createLatexFormulaChild(element: HtmlElementNode, marks: string[] = []): PortableTextLatexFormula {
    const latex = this.readFormulaLatex(element);
    const formula: PortableTextLatexFormula = {
      _key: this.createKey("formula"),
      _type: "latexFormula",
      latex,
      displayMode: this.getLatexFormulaDisplayMode(element),
      subject: "math",
      title: element.attributes["data-title"] || "",
      source: "manual",
      styles: {},
    };

    if (marks.length) {
      formula.marks = [...marks];
    }

    return formula;
  }

  private readFormulaLatex(element: HtmlElementNode): string {
    return (
      this.findFormulaAnnotationSource(element)
      || this.findFormulaDataSource(element)
      || this.findFormulaMathMlSource(element)
      || (element.attributes["data-math"] || "").trim()
    );
  }

  private findFormulaAnnotationSource(element: HtmlElementNode): string {
    const annotation = this.findFirstMatchingElement([element], (candidate) => {
      if (candidate.tagName !== "annotation") return false;
      return /application\/x-(?:tex|latex)/i.test(candidate.attributes.encoding || "");
    });
    if (annotation) {
      const latex = this.getPlainText(annotation.children).trim();
      if (latex) return latex;
    }

    const script = this.findFirstMatchingElement([element], (candidate) => {
      return candidate.tagName === "script" && /^math\/tex/i.test(candidate.attributes.type || "");
    });
    if (script) {
      const latex = this.getPlainText(script.children).trim();
      if (latex) return latex;
    }

    return "";
  }

  private findFormulaDataSource(element: HtmlElementNode): string {
    const dataElement = this.findFirstMatchingElement([element], (candidate) => {
      return Boolean(candidate.attributes["data-latex"] || candidate.attributes["data-tex"]);
    });
    if (!dataElement) return "";
    return (dataElement.attributes["data-latex"] || dataElement.attributes["data-tex"] || "").trim();
  }

  private findFormulaMathMlSource(element: HtmlElementNode): string {
    const mathElement = element.tagName === "math"
      ? element
      : this.findFirstMatchingElement(element.children, (candidate) => candidate.tagName === "math");
    if (!mathElement) return "";

    const latex = this.mathMlNodeToLatex(mathElement).trim();
    return latex ? this.normalizeExtractedLatex(latex) : "";
  }

  private mathMlNodeToLatex(node: HtmlNode): string {
    if (node.type === "text") {
      return this.normalizeMathText(node.text);
    }

    switch (node.tagName) {
      case "math":
      case "mrow":
      case "semantics":
      case "mstyle":
      case "mphantom":
      case "menclose":
        return this.joinMathChildren(node.children);
      case "mi":
      case "mn":
        return this.normalizeMathText(this.getPlainText(node.children));
      case "mtext":
        return this.normalizeMathText(this.getPlainText(node.children));
      case "mo":
        return this.mathOperatorToLatex(this.normalizeMathText(this.getPlainText(node.children)));
      case "msub": {
        const children = this.getMeaningfulMathChildren(node.children);
        return `${this.mathChildToLatex(children[0])}_{${this.mathChildToLatex(children[1])}}`;
      }
      case "msup": {
        const children = this.getMeaningfulMathChildren(node.children);
        return `${this.mathChildToLatex(children[0])}^{${this.mathChildToLatex(children[1])}}`;
      }
      case "msubsup": {
        const children = this.getMeaningfulMathChildren(node.children);
        return `${this.mathChildToLatex(children[0])}_{${this.mathChildToLatex(children[1])}}^{${this.mathChildToLatex(children[2])}}`;
      }
      case "mfrac": {
        const children = this.getMeaningfulMathChildren(node.children);
        return `\\frac{${this.mathChildToLatex(children[0])}}{${this.mathChildToLatex(children[1])}}`;
      }
      case "msqrt":
        return `\\sqrt{${this.joinMathChildren(node.children)}}`;
      case "mroot": {
        const children = this.getMeaningfulMathChildren(node.children);
        return `\\sqrt[${this.mathChildToLatex(children[1])}]{${this.mathChildToLatex(children[0])}}`;
      }
      case "mover": {
        const children = this.getMeaningfulMathChildren(node.children);
        return `\\overset{${this.mathChildToLatex(children[1])}}{${this.mathChildToLatex(children[0])}}`;
      }
      case "munder": {
        const children = this.getMeaningfulMathChildren(node.children);
        return `\\underset{${this.mathChildToLatex(children[1])}}{${this.mathChildToLatex(children[0])}}`;
      }
      case "munderover": {
        const children = this.getMeaningfulMathChildren(node.children);
        return `\\overset{${this.mathChildToLatex(children[2])}}{\\underset{${this.mathChildToLatex(children[1])}}{${this.mathChildToLatex(children[0])}}}`;
      }
      case "mfenced": {
        const open = node.attributes.open || "(";
        const close = node.attributes.close || ")";
        return `${open}${this.joinMathChildren(node.children)}${close}`;
      }
      case "mspace":
        return this.mathSpaceToLatex(node.attributes.width || "");
      case "mtable":
        return this.mathTableToLatex(node);
      case "mtr":
      case "mlabeledtr":
        return this.mathTableRowToLatex(node).row;
      case "mtd":
        return this.joinMathChildren(node.children);
      default:
        return this.joinMathChildren(node.children);
    }
  }

  private mathChildToLatex(node?: HtmlNode): string {
    if (!node) return "";
    return this.mathMlNodeToLatex(node);
  }

  private joinMathChildren(children: HtmlNode[]): string {
    return children.map((child) => this.mathMlNodeToLatex(child)).join("");
  }

  private getMeaningfulMathChildren(children: HtmlNode[]): HtmlNode[] {
    return children.filter((child) => child.type === "element" || Boolean(this.normalizeMathText(child.text)));
  }

  private mathOperatorToLatex(value: string): string {
    if (!value) return "";
    if (MATH_OPERATOR_TO_LATEX[value]) return MATH_OPERATOR_TO_LATEX[value];
    return value;
  }

  private mathSpaceToLatex(width: string): string {
    const normalized = width.trim().toLowerCase();
    if (!normalized) return " ";
    if (normalized === "1em") return "\\quad ";
    if (normalized === "2em") return "\\qquad ";
    return " ";
  }

  private mathTableToLatex(table: HtmlElementNode): string {
    const rows = table.children
      .filter((child): child is HtmlElementNode => child.type === "element" && (child.tagName === "mtr" || child.tagName === "mlabeledtr"))
      .map((row) => this.mathTableRowToLatex(row))
      .filter((row) => row.row);
    if (!rows.length) return "";

    const hasTag = rows.some((row) => row.tag);
    const env = hasTag ? "align*" : "aligned";
    const body = rows.map((row) => row.tag ? `${row.row} \\tag{${row.tag}}` : row.row).join(" \\\\\n");
    return `\\begin{${env}}\n${body}\n\\end{${env}}`;
  }

  private mathTableRowToLatex(row: HtmlElementNode): { row: string; tag: string } {
    const cells = row.children.filter((child): child is HtmlElementNode => child.type === "element" && child.tagName === "mtd");
    if (!cells.length) return { row: "", tag: "" };

    let tag = "";
    let contentCells = cells;
    if (row.tagName === "mlabeledtr") {
      tag = this.normalizeTagLabel(this.normalizeExtractedLatex(this.joinMathChildren(cells[0].children)));
      contentCells = cells.slice(1);
    }

    const rowLatex = contentCells
      .map((cell) => this.normalizeExtractedLatex(this.joinMathChildren(cell.children)))
      .filter(Boolean)
      .join(" & ");

    return { row: rowLatex, tag };
  }

  private normalizeMathText(value: string): string {
    return value.replace(/\s+/g, " ").trim();
  }

  private normalizeExtractedLatex(value: string): string {
    return value
      .replace(/\u00a0/g, " ")
      .replace(/[ \t]+\n/g, "\n")
      .replace(/\n[ \t]+/g, "\n")
      .replace(/[ \t]{2,}/g, " ")
      .trim();
  }

  private normalizeTagLabel(value: string): string {
    const trimmed = value.trim();
    const match = trimmed.match(/^\((.+)\)$/);
    return match ? match[1].trim() : trimmed;
  }

  private isStructuralBlock(element: HtmlElementNode): boolean {
    return STRUCTURAL_BLOCK_TAGS.has(element.tagName);
  }

  private findFirstMatchingElement(
    nodes: HtmlNode[],
    predicate: (element: HtmlElementNode) => boolean,
  ): HtmlElementNode | null {
    for (const node of nodes) {
      if (node.type !== "element") continue;
      if (predicate(node)) return node;
      const nested = this.findFirstMatchingElement(node.children, predicate);
      if (nested) return nested;
    }
    return null;
  }

  private findFirstElement(nodes: HtmlNode[], tagName: string): HtmlElementNode | null {
    for (const node of nodes) {
      if (node.type !== "element") continue;
      if (node.tagName === tagName) return node;
      const nested = this.findFirstElement(node.children, tagName);
      if (nested) return nested;
    }
    return null;
  }

  private appendElement(parent: HtmlRootNode | HtmlElementNode, child: HtmlElementNode): void {
    parent.children.push(child);
  }

  private appendText(parent: HtmlRootNode | HtmlElementNode, text: string): void {
    parent.children.push({
      type: "text",
      text: this.decodeEntities(text),
    });
  }

  private closeElement(stack: Array<HtmlRootNode | HtmlElementNode>, tagName: string): void {
    for (let index = stack.length - 1; index > 0; index -= 1) {
      const node = stack[index];
      if (node.type === "element" && node.tagName === tagName) {
        stack.length = index;
        return;
      }
    }
  }

  private stripSkippedContent(input: string): string {
    const sanitizedInput = input.replace(/<script\b([^>]*)>[\s\S]*?<\/script>/gi, (match, rawAttributes = "") => {
      if (/type\s*=\s*(?:"|')math\/tex(?:;[^"']*)?(?:"|')/i.test(rawAttributes)) {
        return match;
      }
      if (/type\s*=\s*math\/tex(?:;[^\s>]*)?/i.test(rawAttributes)) {
        return match;
      }
      return "";
    });

    return SKIP_CONTENT_TAGS.filter((tagName) => tagName !== "script").reduce(
      (current, tagName) => current.replace(new RegExp(`<${tagName}\\b[\\s\\S]*?<\\/${tagName}>`, "gi"), ""),
      sanitizedInput,
    );
  }

  private decodeEntities(input: string): string {
    const namedEntities: Record<string, string> = {
      amp: "&",
      apos: "'",
      gt: ">",
      lt: "<",
      middot: "·",
      nbsp: " ",
      quot: '"',
    };

    return input.replace(/&(#x[0-9a-f]+|#\d+|[a-z][a-z0-9]+);/gi, (entity, body: string) => {
      if (body.startsWith("#x")) {
        const codePoint = Number.parseInt(body.slice(2), 16);
        return Number.isFinite(codePoint) ? String.fromCodePoint(codePoint) : entity;
      }
      if (body.startsWith("#")) {
        const codePoint = Number.parseInt(body.slice(1), 10);
        return Number.isFinite(codePoint) ? String.fromCodePoint(codePoint) : entity;
      }
      return namedEntities[body.toLowerCase()] || entity;
    });
  }

  private normalizeText(input: string): string {
    return input.replace(/^\uFEFF/, "").replace(/\r\n?/g, "\n");
  }

  private normalizeTarget(target: unknown): EditorJsonTarget {
    if (target === "tiptap" || target === "both") return target;
    return "portableText";
  }

  private createSpan(text: string, marks: string[] = []): PortableTextSpan {
    return {
      _key: this.createKey("s"),
      _type: "span",
      text,
      marks: [...marks],
    };
  }

  private removeEmptyTrailingBlocks(content: PortableTextContent): PortableTextContent {
    let end = content.length;
    while (end > 0) {
      const block = content[end - 1];
      const isEmptyTextBlock =
        block?._type === "block" &&
        ((block as PortableTextTextBlock).children || []).every((child) => child._type === "span" && !child.text);
      if (!isEmptyTextBlock) break;
      end -= 1;
    }

    return content.slice(0, end);
  }

  private createKey(prefix: string): string {
    return `${prefix}_${Math.random().toString(36).slice(2, 10)}`;
  }
}
