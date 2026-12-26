import type { DefineComponent, VNodeChild } from "vue";
import type {
  DropdownBlanks,
  EditorOriginContentCharacterCountOptions,
  EditorOriginContentInput,
  EditorOriginContentOptions,
  EditorOriginContentStats,
  PortableTextContentInput,
  QuestionSequenceSource,
  WeixueEditorPluginInput,
  WeixuePluginError,
} from "./index";

export type {
  ConfiguredWeixueEditorPlugin,
  PluginHtmlMarkRenderer,
  PluginHtmlRenderContext,
  PluginHtmlRenderers,
  PluginHtmlTypeRenderer,
  PluginOriginContext,
  PluginOriginExtractor,
  PluginRenderContributions,
  PluginVueMarkRenderer,
  PluginVueRenderContext,
  PluginVueRenderers,
  PluginVueTypeRenderer,
  WeixueEditorPlugin,
  WeixueEditorPluginInput,
} from "./index";

export interface WeixueRenderHtmlOptions {
  types?: Record<string, (value: any) => string>;
  mark?: Record<string, (value: string, mark: any) => string>;
  dropdownBlanks?: DropdownBlanks;
  questionSequence?: QuestionSequenceSource;
  flowChartMode?: "display" | "answer" | "review";
  flowChartResponses?: Record<string, string>;
  imageBlankMode?: "display" | "answer" | "review";
  imageBlankResponses?: Record<string, string>;
  plugins?: readonly WeixueEditorPluginInput[];
  onPluginError?: (error: WeixuePluginError) => void;
}

export interface WeixueRenderVueProps extends WeixueRenderHtmlOptions {
  modelValue?: PortableTextContentInput;
  components?: {
    types?: Record<string, DefineComponent<any> | ((props: any) => VNodeChild)>;
    mark?: Record<string, DefineComponent<any> | ((props: any) => VNodeChild)>;
  };
  virtual?: boolean;
  virtualHeight?: number | string;
  virtualEstimatedBlockHeight?: number;
  virtualOverscan?: number;
}

export const WeixueRenderVue: DefineComponent<WeixueRenderVueProps>;
export function WeixueRenderHtml(
  content: PortableTextContentInput,
  options?: WeixueRenderHtmlOptions,
): string;
export function escapeHtml(value: unknown): string;
export function escapeAttr(value: unknown): string;
export function sanitizeUrl(value: unknown): string;
export function renderLatexHtml(latex: string, displayMode?: "inline" | "block"): string;
export function getEditorOriginContent(
  content: EditorOriginContentInput,
  options?: EditorOriginContentOptions,
): string;
export function getEditorOriginContentCharacterCount(
  content: EditorOriginContentInput,
  options?: EditorOriginContentCharacterCountOptions,
): number;
export function getEditorOriginContentStats(
  content: EditorOriginContentInput,
  options?: EditorOriginContentCharacterCountOptions,
): EditorOriginContentStats;

declare const renderApi: {
  WeixueRenderVue: typeof WeixueRenderVue;
  WeixueRenderHtml: typeof WeixueRenderHtml;
  getEditorOriginContent: typeof getEditorOriginContent;
  getEditorOriginContentCharacterCount: typeof getEditorOriginContentCharacterCount;
  getEditorOriginContentStats: typeof getEditorOriginContentStats;
};

export default renderApi;

export { createEmptyLayout, createLayoutImage, inspectFreeLayout, FREE_LAYOUT_VERSION, mountFreeLayout } from './index';
export type { FreeLayoutContainer, FreeLayoutImage, LayoutDiagnostic, FreeLayoutMount } from './index';
