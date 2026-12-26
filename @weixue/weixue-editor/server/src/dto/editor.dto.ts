export type EditorJsonTarget = "portableText" | "tiptap" | "both";

export interface PlainTextConvertBody {
  text?: unknown;
  target?: EditorJsonTarget;
}

export interface RichTextConvertBody {
  text?: unknown;
  target?: EditorJsonTarget;
}

export interface FeishuDocConvertBody {
  url?: unknown;
  target?: "portableText";
  uploadAssets?: unknown;
}

export type PortableTextBlockStyle = "normal" | "h1" | "h2" | "h3" | "h4" | "h5" | "h6" | "blockquote";

export interface PortableTextSpan {
  _key: string;
  _type: "span";
  text: string;
  marks: string[];
}

export interface PortableTextLatexFormula {
  _key: string;
  _type: "latexFormula";
  latex: string;
  marks?: string[];
  displayMode?: "inline" | "block";
  subject?: "math" | "physics" | "chem";
  title?: string;
  source?: "manual" | "template" | "ocr" | "ai" | "markdown";
  styles?: Record<string, unknown>;
}

export type PortableTextChild = PortableTextSpan | PortableTextLatexFormula;

export interface PortableTextMarkDef {
  _key: string;
  _type: string;
  [key: string]: unknown;
}

export interface PortableTextTextBlock {
  _key: string;
  _type: "block";
  style: PortableTextBlockStyle;
  listItem?: "bullet" | "number";
  level?: number;
  children: PortableTextChild[];
  markDefs: PortableTextMarkDef[];
  styles?: Record<string, unknown>;
}

export interface PortableTextCustomBlock {
  _key: string;
  _type: string;
  [key: string]: unknown;
}

export type PortableTextBlock = PortableTextTextBlock | PortableTextCustomBlock;
export type PortableTextContent = PortableTextBlock[];

export interface TiptapMark {
  type: string;
  attrs?: Record<string, unknown>;
}

export interface TiptapNode {
  type: string;
  attrs?: Record<string, unknown>;
  content?: TiptapNode[];
  marks?: TiptapMark[];
  text?: string;
}

export interface TiptapTextNode extends TiptapNode {
  type: "text";
  text: string;
}

export interface TiptapParagraphNode extends TiptapNode {
  type: "paragraph";
  attrs?: {
    _key: string;
    [key: string]: unknown;
  };
  content?: TiptapTextNode[];
}

export interface TiptapDocument {
  type: "doc";
  content: TiptapNode[];
}

export interface EditorConvertOptions {
  target?: EditorJsonTarget;
}

export type PlainTextConvertOptions = EditorConvertOptions;
export type RichTextConvertOptions = EditorConvertOptions;

export type EditorConvertResult =
  | {
      target: "portableText";
      content: PortableTextContent;
    }
  | {
      target: "tiptap";
      content: TiptapDocument;
    }
  | {
      target: "both";
      portableText: PortableTextContent;
      tiptap: TiptapDocument;
    };

export type PlainTextConvertResult = EditorConvertResult;
export type RichTextConvertResult = EditorConvertResult;

export interface FeishuDocAssetResult {
  feishuToken: string;
  type: "image" | "file" | "inlineFile";
  fileName: string;
  contentType?: string;
  ossKey: string;
  url: string;
}

export interface FeishuDocConvertResult {
  target: "portableText";
  document: {
    title?: string;
    objType: "docx";
    objToken: string;
    sourceType: "wiki" | "docx";
    sourceToken: string;
    revisionId?: number;
    spaceId?: string;
    nodeToken?: string;
  };
  content: unknown[];
  assets: FeishuDocAssetResult[];
  warnings: string[];
}
