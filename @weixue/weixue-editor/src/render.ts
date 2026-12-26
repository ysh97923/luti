// Render模块入口文件 - 用于构建render.js
import WeixueRenderVue from './WeixueEditor/render/WeixueRenderVue.vue';
import { WeixueRenderHtml } from './WeixueEditor/render/WeixueRenderHtml';
export type { WeixueRenderHtmlOptions } from './WeixueEditor/render/WeixueRenderHtml';
export { escapeAttr, escapeHtml, sanitizeUrl } from './WeixueEditor/plugin/safeHtml';
export { renderLatexHtml } from './WeixueEditor/formula/katex';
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
} from './WeixueEditor/plugin/types';
export type {
  DropdownBlankOption,
  DropdownBlanks,
} from './WeixueEditor/extensions/types/dropdownBlank';
export type {
  FlowChartAnswerBankItem,
  FlowChartBlank,
  FlowChartData,
  FlowChartEdgeData,
  FlowChartNodeData,
} from './WeixueEditor/extensions/types/flowChart';
export type { ImageBlankRegion } from './WeixueEditor/utils/types';
export type {
  QuestionSequenceCounts,
  QuestionSequenceLimit,
  QuestionSequenceLimitConfig,
  QuestionSequenceLimitValue,
  QuestionSequenceSource,
  QuestionSequenceVariant,
} from './WeixueEditor/utils/questionSequence';
import {
  getEditorOriginContent,
  getEditorOriginContentCharacterCount,
  getEditorOriginContentStats,
} from './WeixueEditor/render/getEditorOriginContent';
export type {
  EditorOriginContentCharacterCountOptions,
  EditorOriginContentInput,
  EditorOriginContentOptions,
  EditorOriginContentStats,
} from './WeixueEditor/render/getEditorOriginContent';

export {
  WeixueRenderVue,
  WeixueRenderHtml,
  getEditorOriginContent,
  getEditorOriginContentCharacterCount,
  getEditorOriginContentStats,
};

export default {
  WeixueRenderVue,
  WeixueRenderHtml,
  getEditorOriginContent,
  getEditorOriginContentCharacterCount,
  getEditorOriginContentStats,
};

export { createEmptyLayout, createLayoutImage, inspectFreeLayout, FREE_LAYOUT_VERSION } from './WeixueEditor/freeLayout/protocol';
export type { FreeLayoutContainer, FreeLayoutImage, LayoutDiagnostic } from './WeixueEditor/freeLayout/protocol';
export { mountFreeLayout } from './WeixueEditor/freeLayout/html';
export type { FreeLayoutMount } from './WeixueEditor/freeLayout/html';
