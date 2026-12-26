// Render模块入口文件 - 导出渲染相关组件和工具
import WeixueRenderVue from "./WeixueRenderVue.vue";
import { WeixueRenderHtml } from "./WeixueRenderHtml";
export type { WeixueRenderHtmlOptions } from "./WeixueRenderHtml";
export type {
  DropdownBlankOption,
  DropdownBlanks,
} from "../extensions/types/dropdownBlank";
export type {
  FlowChartAnswerBankItem,
  FlowChartBlank,
  FlowChartData,
  FlowChartEdgeData,
  FlowChartNodeData,
} from "../extensions/types/flowChart";
export type { ImageBlankRegion } from "../utils/types";
export type {
  QuestionSequenceCounts,
  QuestionSequenceLimit,
  QuestionSequenceLimitConfig,
  QuestionSequenceLimitValue,
  QuestionSequenceSource,
  QuestionSequenceVariant,
} from "../utils/questionSequence";
import {
  getEditorOriginContent,
  getEditorOriginContentCharacterCount,
  getEditorOriginContentStats,
} from "./getEditorOriginContent";
export type {
  EditorOriginContentCharacterCountOptions,
  EditorOriginContentInput,
  EditorOriginContentOptions,
  EditorOriginContentStats,
} from "./getEditorOriginContent";

export {
  WeixueRenderVue,
  WeixueRenderHtml,
  getEditorOriginContent,
  getEditorOriginContentCharacterCount,
  getEditorOriginContentStats,
};

// 注册install
export function install(Vue) {
  Vue.component("WeixueRenderVue", WeixueRenderVue);
}

export default {
  WeixueRenderVue,
  WeixueRenderHtml,
  getEditorOriginContent,
  getEditorOriginContentCharacterCount,
  getEditorOriginContentStats,
};
