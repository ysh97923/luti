import type { App, DefineComponent, VNodeChild } from "vue";
import type { AnyExtension, Editor, JSONContent } from "@tiptap/core";

declare module "@tiptap/core" {
  interface Commands<ReturnType> {
    paragraphNumber: {
      setParagraphNumber: (value: string, appearance?: ParagraphNumberAppearance | null) => ReturnType;
      unsetParagraphNumber: () => ReturnType;
    };
  }
}

export const PLUGIN_API_VERSION: 1;

export type PluginErrorPhase =
  | "validate"
  | "resolve"
  | "create"
  | "setup"
  | "transform"
  | "render"
  | "migrate"
  | "destroy"
  | "runtime";

export interface WeixuePluginError {
  pluginId: string;
  phase: PluginErrorPhase;
  code: string;
  fatal: boolean;
  message: string;
  cause?: unknown;
}

export interface WeixuePluginEvent<T = unknown> {
  pluginId: string;
  name: string;
  payload: T;
}

export interface PluginDiagnostic {
  level: "error" | "warning" | "info";
  pluginId: string;
  code: string;
  message: string;
}

export interface PluginPublicRegistry {
  get<T = unknown>(pluginId: string): T | undefined;
  has(pluginId: string): boolean;
  ids(): readonly string[];
}

export interface PluginLookupContext {
  getPluginApi<T = unknown>(pluginId: string): T | undefined;
}

export type PortableContentLocation = "block" | "inline" | "mark" | "unknown";

export interface ToTiptapContext extends PluginLookupContext {
  /** 纯数据转换未提供 schema 时返回 undefined。 */
  hasNodeType?(name: string): boolean | undefined;
  convert(value: unknown, location?: PortableContentLocation): JSONContent | JSONContent[] | null;
  convertChildren(values: unknown[], location?: PortableContentLocation): JSONContent[];
  createKey(): string;
  fail(pluginId: string, code: string, message: string, cause?: unknown): never;
}

export interface ToPortableTextContext extends PluginLookupContext {
  convert(node: JSONContent, location?: PortableContentLocation): unknown;
  convertChildren(nodes: JSONContent[], location?: PortableContentLocation): unknown[];
  createKey(): string;
  fail(pluginId: string, code: string, message: string, cause?: unknown): never;
}

export interface PortableTextTransformer {
  portableType: string;
  tiptapType?: string;
  kind?: "node" | "mark";
  keyed?: boolean;
  pluginId?: string;
  toTiptap(value: any, context: ToTiptapContext): JSONContent | JSONContent[] | null;
  toPortableText(node: JSONContent, context: ToPortableTextContext): unknown;
}

export interface PluginVueRenderContext extends PluginLookupContext {
  readonly options: Readonly<Record<string, unknown>>;
  render(value: unknown): VNodeChild;
  renderChildren(values: unknown[]): VNodeChild[];
}

export type PluginVueTypeRenderer = (value: any, context: PluginVueRenderContext) => VNodeChild;
export type PluginVueMarkRenderer = (
  children: VNodeChild,
  mark: any,
  context: PluginVueRenderContext,
) => VNodeChild;

export interface PluginVueRenderers {
  types?: Record<string, PluginVueTypeRenderer | DefineComponent<any>>;
  marks?: Record<string, PluginVueMarkRenderer | DefineComponent<any>>;
}

export interface PluginHtmlRenderContext extends PluginLookupContext {
  readonly options: Readonly<Record<string, unknown>>;
  render(value: unknown): string;
  renderChildren(values: unknown[]): string;
  escapeHtml(value: unknown): string;
  escapeAttr(value: unknown): string;
  sanitizeUrl(value: unknown): string;
}

export type PluginHtmlTypeRenderer = (value: any, context: PluginHtmlRenderContext) => string;
export type PluginHtmlMarkRenderer = (
  children: string,
  mark: any,
  context: PluginHtmlRenderContext,
) => string;

export interface PluginHtmlRenderers {
  types?: Record<string, PluginHtmlTypeRenderer>;
  marks?: Record<string, PluginHtmlMarkRenderer>;
}

export interface PluginOriginContext extends PluginLookupContext {
  readonly options: Readonly<Record<string, unknown>>;
  render(value: unknown): string;
  renderChildren(values: unknown[]): string;
}

export type PluginOriginExtractor = (value: any, context: PluginOriginContext) => string;

export interface PluginRenderContributions {
  vue?: PluginVueRenderers;
  html?: PluginHtmlRenderers;
  origin?: Record<string, PluginOriginExtractor>;
}

export interface PluginMarkerContext extends PluginLookupContext {
  source: "tiptap" | "portableText";
  editor?: Editor;
}

export type PluginMarkerExtractor = (
  value: unknown,
  context: PluginMarkerContext,
) => unknown | unknown[] | null | undefined;

export interface PluginMarkdownContext extends PluginLookupContext {
  source: "markdown" | "feishu-markdown" | "paste";
}

export interface PluginMarkdownHandler {
  name: string;
  test(text: string, context: PluginMarkdownContext): boolean;
  parse(text: string, context: PluginMarkdownContext): unknown | null | Promise<unknown | null>;
}

export interface PastedIdentityMapping {
  readonly path: readonly number[];
  readonly type: string;
  readonly sourceKey?: string;
  readonly targetKey?: string;
  readonly sourceId?: string;
  readonly targetId?: string;
}
export interface PluginPasteReferenceContext extends PluginLookupContext {
  readonly mappings: readonly PastedIdentityMapping[];
  readonly editor: Editor;
}
export interface PluginPasteReferenceHandler {
  name: string;
  /** 所有身份生成后执行；返回 null 拒绝整次粘贴。 */
  repair(content: JSONContent[], context: PluginPasteReferenceContext): JSONContent[] | null;
}

export interface PluginClipboardContext extends PluginLookupContext {
  direction: "serialize" | "parse";
}

export interface PluginClipboardHandler {
  name: string;
  serialize?(value: unknown, context: PluginClipboardContext): unknown;
  parse?(value: unknown, context: PluginClipboardContext): unknown;
}

export interface PluginMigrationContext extends PluginLookupContext {
  pluginId: string;
}

export interface PluginMigration {
  portableType?: string;
  versionField?: string;
  fromVersion: number;
  toVersion: number;
  migrate(value: unknown, context: PluginMigrationContext): unknown;
}

export interface PluginCreateContext extends PluginLookupContext {
  pluginId: string;
  emit<T = unknown>(name: string, payload: T): void;
  report(error: Omit<WeixuePluginError, "pluginId">): void;
}

export interface PluginContributions<TApi = unknown> {
  extensions?: AnyExtension[];
  transformers?: PortableTextTransformer[];
  renderers?: PluginRenderContributions;
  markers?: PluginMarkerExtractor[];
  markdown?: PluginMarkdownHandler[];
  clipboard?: PluginClipboardHandler[];
  pasteReferences?: PluginPasteReferenceHandler[];
  migrations?: PluginMigration[];
  keyedTypes?: string[];
  api?: TApi;
  setup?: () => void | Promise<void>;
  destroy?: () => void | Promise<void>;
}

export interface WeixueEditorPlugin<TOptions = undefined, TApi = unknown> {
  id: string;
  version: string;
  apiVersion: typeof PLUGIN_API_VERSION;
  dependencies?: Record<string, string>;
  create(context: PluginCreateContext, options: TOptions): PluginContributions<TApi>;
}

export interface ConfiguredWeixueEditorPlugin<TOptions = unknown, TApi = unknown> {
  plugin: WeixueEditorPlugin<TOptions, TApi>;
  options: TOptions;
  configSignature?: string;
}

export type WeixueEditorPluginInput =
  | WeixueEditorPlugin<any, any>
  | ConfiguredWeixueEditorPlugin<any, any>;

export interface PluginValidationResult {
  valid: boolean;
  orderedPluginIds: string[];
  diagnostics: PluginDiagnostic[];
  extensions: string[];
  portableTypes: string[];
}

export interface PluginHostEvents {
  onEvent?: (event: WeixuePluginEvent) => void;
  onError?: (error: WeixuePluginError) => void;
}

export interface PluginHostCreateOptions extends PluginHostEvents {
  dryRun?: boolean;
}

export interface EditorSelectionHandle {
  readonly id: string;
  readonly editorId: string;
}

export interface ToolbarInsertOptions {
  selection?: EditorSelectionHandle;
  focus?: boolean;
}

export interface WeixueToolbarContext {
  editor: Editor | null;
  ready: boolean;
  showLabel: boolean;
  plugins: PluginPublicRegistry;
  captureSelection(): EditorSelectionHandle | null;
  restoreSelection(handle: EditorSelectionHandle): boolean;
  releaseSelection(handle: EditorSelectionHandle): void;
  insertContent(content: JSONContent | JSONContent[], options?: ToolbarInsertOptions): boolean;
}

export function defineWeixueEditorPlugin<TOptions = undefined, TApi = unknown>(
  plugin: WeixueEditorPlugin<TOptions, TApi>,
): WeixueEditorPlugin<TOptions, TApi>;
export function configureWeixueEditorPlugin<TOptions, TApi>(
  plugin: WeixueEditorPlugin<TOptions, TApi>,
  options: TOptions,
  configSignature?: string,
): ConfiguredWeixueEditorPlugin<TOptions, TApi>;
export function getPluginsSignature(plugins?: readonly WeixueEditorPluginInput[]): string;
export function validateWeixueEditorPlugins(
  plugins?: readonly WeixueEditorPluginInput[],
): Promise<PluginValidationResult>;
export function escapeHtml(value: unknown): string;
export function escapeAttr(value: unknown): string;
export function sanitizeUrl(value: unknown): string;

export interface PortableTextBlockBase {
  _key: string;
  _type: string;
  [key: string]: unknown;
}
export type PortableTextBlockStyle =
  | "normal"
  | "h1"
  | "h2"
  | "h3"
  | "h4"
  | "h5"
  | "h6"
  | "blockquote";
export type PortableTextListType = "bullet" | "number";
export interface PortableTextMarkDef {
  _key: string;
  _type: string;
  [key: string]: unknown;
}
export interface PortableTextSpan {
  _key: string;
  _type: "span";
  text: string;
  marks: string[];
}
export interface PortableTextInlineObject {
  _key: string;
  _type: string;
  [key: string]: unknown;
}
export type PortableTextChild = PortableTextSpan | PortableTextInlineObject;
export interface ParagraphNumberAppearance {
  /** 字号（px），有效范围 8–72；不设置时跟随正文。 */
  fontSize?: number;
  /** 六位十六进制颜色，如 #2563eb；不设置时跟随正文。 */
  color?: string;
  bold?: boolean;
  italic?: boolean;
  underline?: boolean;
}

export interface PortableTextTextBlock extends PortableTextBlockBase {
  /** 手工输入的段落序号，保留原格式，不自动重排。 */
  paragraphNumber?: string;
  /** 仅作用于编号的外观。 */
  paragraphNumberStyle?: ParagraphNumberAppearance;
  /** 自由布局内的段前间距（px）和左缩进（容器宽度比例）。 */
  layoutParagraph?: {spaceBefore:number;leftIndent:number;verticalAlign?:'top'|'middle'|'bottom'};
  _type: "block";
  style: PortableTextBlockStyle;
  children: PortableTextChild[];
  markDefs: PortableTextMarkDef[];
}
export interface ImageBlankRegion {
  _type?: "imageBlank";
  _key: string;
  id: string;
  order: number;
  x: number;
  y: number;
  width: number;
  height: number;
  answer?: string;
  acceptedAnswers?: string[];
}
export interface ImageBlock extends PortableTextBlockBase {
  _type: "image";
  src?: string;
  alt?: string;
  caption?: string;
  blanks?: ImageBlankRegion[];
}
export interface AudioBlock extends PortableTextBlockBase {
  _type: "audio";
  src?: string;
  fileName?: string;
  mimeType?: string;
}
export interface VideoBlock extends PortableTextBlockBase {
  _type: "video";
  src?: string;
  poster?: string;
  caption?: string;
}
export type PortableTextBlock = PortableTextTextBlock | ImageBlock | AudioBlock | VideoBlock | FreeLayoutContainer | FreeLayoutImage | PortableTextBlockBase;
export type PortableTextContent = PortableTextBlock[];
export type PortableTextContentInput = PortableTextContent | string | null | undefined;

export interface PortableTextTransformOptions {
  plugins?: readonly WeixueEditorPluginInput[];
  onPluginError?: (error: WeixuePluginError) => void;
}
export function portableTextToTiptap(
  content: PortableTextContentInput,
  options?: PortableTextTransformOptions,
): JSONContent;
export function tiptapToPortableText(
  doc: JSONContent,
  options?: PortableTextTransformOptions,
): PortableTextContent;

export interface MarkdownLikeParseOptions extends PortableTextTransformOptions {
  enableLatexFormula?: boolean;
  enableImages?: boolean;
  enableTables?: boolean;
}
export function shouldParseAsMarkdownLikeText(text: string, options?: MarkdownLikeParseOptions): boolean;
export function parseMarkdownLikeTextToPortableText(text: string, options?: MarkdownLikeParseOptions): PortableTextContent;
export function parseMarkdownLikeTextToTiptap(text: string, options?: MarkdownLikeParseOptions): JSONContent;
export function shouldParseAsFeishuMarkdown(text: string): boolean;
export function parseFeishuMarkdownToPortableText(text: string, options?: MarkdownLikeParseOptions): PortableTextContent;
export function parseFeishuMarkdownToTiptap(text: string, options?: MarkdownLikeParseOptions): JSONContent;

export type DropdownBlankOption = Record<string, unknown> & { id: string; text?: string };
export type DropdownBlanks = Record<string, DropdownBlankOption[]>;
export type DropdownBlankClickPayload = Record<string, unknown>;
export type NormalBlankClickPayload = Record<string, unknown>;
export type QuestionSequenceVariant = "range" | "single" | "paragraphSingle";
export type QuestionSequenceLimitValue = number | null;
export interface QuestionSequenceLimitConfig {
  range?: QuestionSequenceLimitValue;
  single?: QuestionSequenceLimitValue;
  paragraphSingle?: QuestionSequenceLimitValue;
}
export type QuestionSequenceLimit = QuestionSequenceLimitValue | QuestionSequenceLimitConfig;
export type QuestionSequenceCounts = Record<QuestionSequenceVariant, number>;
export interface QuestionSequenceSource {
  question_start?: string | number | null;
  question_end?: string | number | null;
  paragraph_question?: string | number | null;
}
export type FlowChartAnchor = Record<string, unknown>;
export type FlowChartAnswerBankItem = Record<string, unknown>;
export type FlowChartArrow = Record<string, unknown>;
export type FlowChartBlank = Record<string, unknown>;
export type FlowChartData = Record<string, unknown>;
export type FlowChartEdgeData = Record<string, unknown>;
export type FlowChartEdgeLabel = Record<string, unknown>;
export type FlowChartNodeData = Record<string, unknown>;
export type FlowChartPoint = Record<string, unknown>;
export type FlowChartRoute = Record<string, unknown>;
export type FlowChartShape = Record<string, unknown>;
export type FlowChartTemplate = Record<string, unknown>;

export type EditorMediaType = "image" | "audio" | "video";
export interface EditorMediaUploadOptions {
  uploadApi?: string | null;
  uploadPath?: string | null;
  mediaType?: EditorMediaType;
}
export interface EditorMediaUploadResult {
  url: string;
  [key: string]: unknown;
}
export type EditorMediaUploadHandler = (
  file: File,
  options: EditorMediaUploadOptions,
) => Promise<EditorMediaUploadResult>;
export type EditorImageUploadHandler = EditorMediaUploadHandler;

export interface EditorOriginContentOptions {
  blockSeparator?: string;
  columnSeparator?: string;
  tableCellSeparator?: string;
  tableRowSeparator?: string;
  dropdownBlanks?: DropdownBlanks;
  questionSequence?: QuestionSequenceSource;
  plugins?: readonly WeixueEditorPluginInput[];
  onPluginError?: (error: WeixuePluginError) => void;
}
export interface EditorOriginContentCharacterCountOptions extends EditorOriginContentOptions {
  excludeWhitespace?: boolean;
}
export interface EditorOriginContentStats {
  content: string;
  characterCount: number;
  nonWhitespaceCharacterCount: number;
}
export type EditorOriginContentInput = PortableTextContentInput | Record<string, any>;
export function getEditorOriginContent(content: EditorOriginContentInput, options?: EditorOriginContentOptions): string;
export function getEditorOriginContentCharacterCount(
  content: EditorOriginContentInput,
  options?: EditorOriginContentCharacterCountOptions,
): number;
export function getEditorOriginContentStats(
  content: EditorOriginContentInput,
  options?: EditorOriginContentCharacterCountOptions,
): EditorOriginContentStats;

/**
 * 默认保留工具（`defaultTools` 可接受的值），中文名见 `EDITOR_TOOL_LABELS`。
 *
 * `bold` 加粗 / `italic` 斜体 / `image` 图片 / `fullscreen` 全屏。
 */
export type DefaultEditorTool =
  /** 加粗 */
  | "bold"
  /** 斜体 */
  | "italic"
  /** 图片 */
  | "image"
  /** 全屏 */
  | "fullscreen";
/**
 * 其余可选工具（`enabledTools` 可接受的值），默认不开启，中文名见 `EDITOR_TOOL_LABELS`。
 *
 * - 基础排版：`underline` 下划线 / `bulletList` 无序列表 / `orderedList` 有序列表
 * - 填空：`blank` 字符填空 / `wordBlank` 整词填空 / `dropdownBlank` 下拉选词填空 / `normalBlank` 普通填空
 * - 标注：`insertSquare` 插入方块 / `paragraphMarker` 段落标记 / `paragraphNumber` 段落序号 / `questionHighlight` 题目高亮
 * - 媒体与结构：`audio` 音频 / `video` 视频 / `table` 表格 / `columns` 分栏 / `contentOptionBlock` 内容选项标注
 * - 其他：`latexFormula` LaTeX 公式 / `flowChart` 流程图 / `questionSequence` 题序
 */
export type EnabledEditorTool =
  /** 下划线 */
  | "underline"
  /** 无序列表 */
  | "bulletList"
  /** 有序列表 */
  | "orderedList"
  /** 字符填空 */
  | "blank"
  /** 整词填空 */
  | "wordBlank"
  /** 下拉选词填空 */
  | "dropdownBlank"
  /** 普通填空 */
  | "normalBlank"
  /** 插入方块 */
  | "insertSquare"
  /** 段落标记 */
  | "paragraphMarker"
  /** 手工输入并显示在段落左侧的序号 */
  | "paragraphNumber"
  /** 题目高亮 */
  | "questionHighlight"
  /** 音频 */
  | "audio"
  /** 视频 */
  | "video"
  /** 表格 */
  | "table"
  /** 分栏 */
  | "columns"
  /** 自由布局：图片任意移动和文字自动避让 */
  | "freeLayout"
  /** 内容选项标注 */
  | "contentOptionBlock"
  /** LaTeX 公式 */
  | "latexFormula"
  /** 流程图 */
  | "flowChart"
  /** 题序 */
  | "questionSequence";
/** 全部可接受的工具 = 默认保留工具 + 可选工具 */
export type EditorTool = DefaultEditorTool | EnabledEditorTool;

export const DEFAULT_EDITOR_TOOLS: readonly DefaultEditorTool[];
export const ENABLED_EDITOR_TOOLS: readonly EnabledEditorTool[];
export const EDITOR_TOOLS: readonly EditorTool[];
/** 工具键到中文名的映射，便于宿主侧回显 */
export const EDITOR_TOOL_LABELS: Record<EditorTool, string>;
export function resolveEditorTools(
  defaultTools?: readonly string[] | null,
  enabledTools?: readonly string[] | null,
): string[];

export interface WeixueEditorOptions {
  uploadApi?: string;
  uploadPath?: string;
  audioUploadPath?: string;
  videoUploadPath?: string;
  uploadHandler?: EditorMediaUploadHandler;
}

export interface WeixueEditorProps extends WeixueEditorOptions {
  modelValue?: PortableTextContentInput;
  // 默认保留的工具，不传时等于 DEFAULT_EDITOR_TOOLS；传空数组表示不保留
  defaultTools?: readonly DefaultEditorTool[];
  // 其余可选工具（默认保留之外的全部），默认不开启
  enabledTools?: readonly EnabledEditorTool[];
  placeholder?: string;
  showLabel?: boolean;
  modelUpdateDelay?: number;
  markersUpdateDelay?: number;
  showCharacterCount?: boolean;
  /**
   * 编辑器唯一标识。
   * 传入后“无格式粘贴”开关状态按该 id 独立缓存（缓存 key = 特殊标识 + editorId，
   * 即 `weixue-editor:plain-text-paste:<editorId>`），不同编辑器实例的开关互不影响；
   * 不传时回退到共享的兜底缓存 key（`weixue-editor:plain-text-paste`）。
   */
  editorId?: string;
  // 左下角“无格式粘贴”开关，状态写入本地缓存（传 editorId 时按实例独立缓存，否则多实例共享）
  showPlainTextPasteSwitch?: boolean;
  maxCharacterCount?: number | null;
  enforceMaxCharacterCount?: boolean;
  dropdownBlanks?: DropdownBlanks;
  questionSequence?: QuestionSequenceSource;
  questionSequenceLimit?: QuestionSequenceLimit;
  questionSequenceCount?: () => number;
  questionSequenceCounts?: () => QuestionSequenceCounts;
  plugins?: readonly WeixueEditorPluginInput[];
}

export interface VirtualWeixueEditorProps extends WeixueEditorProps {
  chunkSize?: number;
  overscan?: number;
  virtualHeight?: number | string;
  estimatedChunkHeight?: number;
}

export interface WeixueEditorSlots {
  toolbar?(context: WeixueToolbarContext): VNodeChild;
  "toolbar-prepend"?(context: WeixueToolbarContext): VNodeChild;
  "toolbar-append"?(context: WeixueToolbarContext): VNodeChild;
}

export interface WeixueEditorInstance {
  $props: WeixueEditorProps;
  $slots: WeixueEditorSlots;
  getEditor(): Editor | null;
  flush(): void;
  refreshMarkers(): unknown;
  isReady(): boolean;
  getPluginApi<T = unknown>(pluginId: string): T | undefined;
  captureSelection(): EditorSelectionHandle | null;
  restoreSelection(handle: EditorSelectionHandle): boolean;
  releaseSelection(handle: EditorSelectionHandle): void;
  releaseSelections(): void;
  insertContent(content: JSONContent | JSONContent[], options?: ToolbarInsertOptions): boolean;
}

export interface VirtualWeixueEditorInstance extends Omit<WeixueEditorInstance, "$props"> {
  $props: VirtualWeixueEditorProps;
  activateChunk(index: number): void;
  getActiveChunkIndex(): number;
  getActiveEditor(): Editor | null;
}

export const WeixueEditor: DefineComponent<WeixueEditorProps> & {
  new (): WeixueEditorInstance;
  install(app: App, options?: WeixueEditorOptions): void;
};
export const VirtualWeixueEditor: DefineComponent<VirtualWeixueEditorProps> & {
  new (): VirtualWeixueEditorInstance;
};
export function install(app: App, options?: WeixueEditorOptions): void;

export type FormulaSubject = "math" | "physics" | "chem";
export type FormulaDisplayMode = "inline" | "block";

export interface LatexFormulaAttrs {
  _key?: string;
  latex: string;
  displayMode?: FormulaDisplayMode;
  subject?: FormulaSubject;
  title?: string;
  source?: "manual" | "template" | "ocr" | "ai";
  styles?: {
    fontSize?: number;
    color?: string;
    textAlign?: "left" | "center" | "right";
  };
}

export interface LatexFormulaDialogProps {
  visible?: boolean;
  modelValue?: string | Partial<LatexFormulaAttrs>;
  initialValue?: Partial<LatexFormulaAttrs> | string;
  latex?: string;
  displayMode?: FormulaDisplayMode;
  subject?: FormulaSubject;
  dialogTitle?: string;
  dialogSubtitle?: string;
  teleportTo?: string | false | null;
  closeOnClickOverlay?: boolean;
  allowEmpty?: boolean;
}

export interface LatexFormulaDialogEmits {
  (event: "confirm", value: LatexFormulaAttrs): void;
  (event: "save", value: LatexFormulaAttrs): void;
  (event: "cancel"): void;
  (event: "update:visible", visible: boolean): void;
  (event: "update:modelValue", value: string | LatexFormulaAttrs): void;
  (event: "update:latex", latex: string): void;
}

export interface OpenLatexFormulaDialogOptions {
  initialValue?: Partial<LatexFormulaAttrs> | string;
  latex?: string;
  displayMode?: FormulaDisplayMode;
  subject?: FormulaSubject;
  dialogTitle?: string;
  dialogSubtitle?: string;
  allowEmpty?: boolean;
}

export const LatexFormulaDialog: DefineComponent<LatexFormulaDialogProps, {}, {}, {}, {}, {}, {}, LatexFormulaDialogEmits>;
export type LatexFormulaDialogInstance = InstanceType<typeof LatexFormulaDialog>;
export function openLatexFormulaDialog(options?: OpenLatexFormulaDialogOptions): Promise<LatexFormulaAttrs | null>;

declare module "vue" {
  export interface GlobalComponents {
    WeixueEditor: typeof WeixueEditor;
    VirtualWeixueEditor: typeof VirtualWeixueEditor;
    LatexFormulaDialog: typeof LatexFormulaDialog;
  }
}

export default WeixueEditor;

/** 自由布局持久化协议；通过 enabledTools: ['freeLayout'] 开启编辑入口。 */
export interface FreeLayoutValue { _type: string; _key?: string; [field: string]: unknown }
export interface FreeLayoutImage extends FreeLayoutValue {
  _type: 'freeLayoutImage'; _key: string; _version: 1; anchorKey: string;
  placement: { xRatio: number; offsetY: number };
  size: { widthRatio: number; aspectRatio: number };
  wrap: { mode: 'rectangular-both' | 'tight' | 'top-bottom' | 'in-front' | 'behind'; side?: 'both' | 'left' | 'right'; contour?: { points: Array<{x:number;y:number}>; source?: string }; margin: { top: number; right: number; bottom: number; left: number } };
  content: [FreeLayoutValue & { _type: 'image' }];
}
export interface FreeLayoutContainer extends FreeLayoutValue {
  _type: 'freeLayoutContainer'; _key: string; _version: 1; content: FreeLayoutValue[];
}
export interface LayoutDiagnostic { code: string; key?: string; path: string; message: string; severity: 'error' | 'warning' }
export const FREE_LAYOUT_VERSION: 1;
export function createEmptyLayout(): FreeLayoutContainer;
export function createLayoutImage(anchorKey: string, image: FreeLayoutValue, input?: Partial<Pick<FreeLayoutImage,'placement'|'size'|'wrap'>>): FreeLayoutImage;
export function inspectFreeLayout(value: unknown): LayoutDiagnostic[];
export interface FreeLayoutMount { refresh(): void; destroy(): void }
export function mountFreeLayout(root: HTMLElement): FreeLayoutMount;
