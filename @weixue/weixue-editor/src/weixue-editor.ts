// WeixueEditor Library Entry File
// 主入口文件 - 导出编辑器组件

import type { App } from 'vue'
import WeixueEditor from './WeixueEditor/NewEditor.vue'
import VirtualWeixueEditor from './WeixueEditor/VirtualWeixueEditor.vue'
import LatexFormulaDialog from './WeixueEditor/toolbar/formula/LatexFormulaDialog.vue'
import { openLatexFormulaDialog } from './WeixueEditor/toolbar/formula/openLatexFormulaDialog'
import { provideGlobalConfig } from './WeixueEditor/globalConfig'
import type { EditorMediaUploadHandler } from './WeixueEditor/utils/imageUpload'

// 全局配置选项接口
export interface WeixueEditorOptions {
  uploadApi?: string;
  uploadPath?: string;
  audioUploadPath?: string;
  videoUploadPath?: string;
  uploadHandler?: EditorMediaUploadHandler;
}

// 导出主组件
export { WeixueEditor, VirtualWeixueEditor }
export {
  portableTextToTiptap,
  tiptapToPortableText,
} from './WeixueEditor/utils/transformer'
export type { PortableTextTransformOptions } from './WeixueEditor/utils/transformer'
export {
  PLUGIN_API_VERSION,
  configureWeixueEditorPlugin,
  defineWeixueEditorPlugin,
  escapeAttr,
  escapeHtml,
  getPluginsSignature,
  sanitizeUrl,
  validateWeixueEditorPlugins,
} from './WeixueEditor/plugin'
export type * from './WeixueEditor/plugin/types'
export {
  parseMarkdownLikeTextToPortableText,
  parseMarkdownLikeTextToTiptap,
  shouldParseAsMarkdownLikeText,
} from './WeixueEditor/utils/markdownParser'
export type { MarkdownLikeParseOptions } from './WeixueEditor/utils/markdownParser'
export {
  parseFeishuMarkdownToPortableText,
  parseFeishuMarkdownToTiptap,
  shouldParseAsFeishuMarkdown,
} from './WeixueEditor/utils/feishuMarkdownParser'
export {
  getEditorOriginContent,
  getEditorOriginContentCharacterCount,
  getEditorOriginContentStats,
} from './WeixueEditor/render/getEditorOriginContent'
export type {
  EditorOriginContentCharacterCountOptions,
  EditorOriginContentInput,
  EditorOriginContentOptions,
  EditorOriginContentStats,
} from './WeixueEditor/render/getEditorOriginContent'
export type {
  EditorMediaType,
  EditorMediaUploadHandler,
  EditorMediaUploadOptions,
  EditorMediaUploadResult,
  EditorImageUploadHandler,
} from './WeixueEditor/utils/imageUpload'
export type {
  DropdownBlankClickPayload,
  DropdownBlankOption,
  DropdownBlanks,
} from './WeixueEditor/extensions/types/dropdownBlank'
export type { NormalBlankClickPayload } from './WeixueEditor/extensions/types/normalBlank'
export type {
  QuestionSequenceCounts,
  QuestionSequenceLimit,
  QuestionSequenceLimitConfig,
  QuestionSequenceLimitValue,
  QuestionSequenceSource,
  QuestionSequenceVariant,
} from './WeixueEditor/utils/questionSequence'
export type { ImageBlankRegion } from './WeixueEditor/utils/types'
export {
  DEFAULT_EDITOR_TOOLS,
  EDITOR_TOOLS,
  EDITOR_TOOL_LABELS,
  ENABLED_EDITOR_TOOLS,
  resolveEditorTools,
} from './WeixueEditor/utils/editorTools'
export type {
  DefaultEditorTool,
  EditorTool,
  EnabledEditorTool,
} from './WeixueEditor/utils/editorTools'
export type {
  FlowChartAnchor,
  FlowChartAnswerBankItem,
  FlowChartArrow,
  FlowChartBlank,
  FlowChartData,
  FlowChartEdgeData,
  FlowChartEdgeLabel,
  FlowChartNodeData,
  FlowChartPoint,
  FlowChartRoute,
  FlowChartShape,
  FlowChartTemplate,
} from './WeixueEditor/extensions/types/flowChart'

// 导出公式编辑组件与调用方法
export { LatexFormulaDialog, openLatexFormulaDialog }
export type { OpenLatexFormulaDialogOptions } from './WeixueEditor/toolbar/formula/openLatexFormulaDialog'
export type {
  LatexFormulaAttrs,
  FormulaDisplayMode,
  FormulaSubject,
} from './WeixueEditor/formula/types'
export type LatexFormulaDialogInstance = InstanceType<typeof LatexFormulaDialog>

// 默认导出 - 方便全局注册
export default WeixueEditor

// Vue 插件安装方式 - 支持全局配置
WeixueEditor.install = (app: App, options?: WeixueEditorOptions): void => {
  // 提供全局配置
  if (options) {
    provideGlobalConfig(options)
  }
  app.component('WeixueEditor', WeixueEditor)
  app.component('VirtualWeixueEditor', VirtualWeixueEditor)
  app.component('LatexFormulaDialog', LatexFormulaDialog)
}

// 便捷的全局注册方法 - 支持全局配置
export const install = (app: App, options?: WeixueEditorOptions): void => {
  if (options) {
    provideGlobalConfig(options)
  }
  app.component('WeixueEditor', WeixueEditor)
  app.component('VirtualWeixueEditor', VirtualWeixueEditor)
  app.component('LatexFormulaDialog', LatexFormulaDialog)
}

// 组件类型声明
export type WeixueEditorInstance = InstanceType<typeof WeixueEditor>
export type VirtualWeixueEditorInstance = InstanceType<typeof VirtualWeixueEditor>

export { createEmptyLayout, createLayoutImage, inspectFreeLayout, FREE_LAYOUT_VERSION } from './WeixueEditor/freeLayout/protocol';
export type { FreeLayoutContainer, FreeLayoutImage, LayoutDiagnostic } from './WeixueEditor/freeLayout/protocol';
export { mountFreeLayout } from './WeixueEditor/freeLayout/html';
export type { FreeLayoutMount } from './WeixueEditor/freeLayout/html';

export type { ParagraphNumberAppearance } from './WeixueEditor/utils/paragraphNumber';
