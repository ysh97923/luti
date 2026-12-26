import type { AnyExtension, Editor, JSONContent } from "@tiptap/core";
import type { Component, VNodeChild } from "vue";

export const PLUGIN_API_VERSION = 1 as const;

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

export interface ToTiptapContext extends PluginLookupContext {
  /** 编辑器提供实际 schema 时可查询依赖；纯数据转换返回 undefined。 */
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

export type PortableContentLocation = "block" | "inline" | "mark" | "unknown";

export interface PortableTextTransformer {
  portableType: string;
  tiptapType?: string;
  kind?: "node" | "mark";
  keyed?: boolean;
  pluginId?: string;
  toTiptap(
    value: any,
    context: ToTiptapContext,
  ): JSONContent | JSONContent[] | null;
  toPortableText(
    node: JSONContent,
    context: ToPortableTextContext,
  ): unknown;
}

export interface PluginVueRenderContext extends PluginLookupContext {
  readonly options: Readonly<Record<string, unknown>>;
  render(value: unknown): VNodeChild;
  renderChildren(values: unknown[]): VNodeChild[];
}

export type PluginVueTypeRenderer = (
  value: any,
  context: PluginVueRenderContext,
) => VNodeChild;

export type PluginVueMarkRenderer = (
  children: VNodeChild,
  mark: any,
  context: PluginVueRenderContext,
) => VNodeChild;

export interface PluginVueRenderers {
  types?: Record<string, PluginVueTypeRenderer | Component>;
  marks?: Record<string, PluginVueMarkRenderer | Component>;
}

export interface PluginHtmlRenderContext extends PluginLookupContext {
  readonly options: Readonly<Record<string, unknown>>;
  render(value: unknown): string;
  renderChildren(values: unknown[]): string;
  escapeHtml(value: unknown): string;
  escapeAttr(value: unknown): string;
  sanitizeUrl(value: unknown): string;
}

export type PluginHtmlTypeRenderer = (
  value: any,
  context: PluginHtmlRenderContext,
) => string;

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

export type PluginOriginExtractor = (
  value: any,
  context: PluginOriginContext,
) => string;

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
  parse(
    text: string,
    context: PluginMarkdownContext,
  ): unknown | null | Promise<unknown | null>;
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
  /** 未指定时作用于该插件声明的全部 Portable Text 类型。 */
  portableType?: string;
  /** 默认读取并写回 `_version`。 */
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
  create(
    context: PluginCreateContext,
    options: TOptions,
  ): PluginContributions<TApi>;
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

export interface PluginHostEvents {
  onEvent?: (event: WeixuePluginEvent) => void;
  onError?: (error: WeixuePluginError) => void;
}

export interface PluginHostCreateOptions extends PluginHostEvents {
  dryRun?: boolean;
}
