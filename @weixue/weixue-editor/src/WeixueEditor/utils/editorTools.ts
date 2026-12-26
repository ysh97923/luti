/**
 * 工具栏工具枚举（单一数据源）
 *
 * 使用端通过两个 props 控制工具栏，枚举也据此拆成两份：
 *
 * - `defaultTools`：默认保留的基础工具，取值来自 `DefaultEditorTool`。
 *   不传时等于 `DEFAULT_EDITOR_TOOLS`（bold / italic / image / fullscreen）。
 * - `enabledTools`：其余可选工具，取值来自 `EnabledEditorTool`（即“剩下的全部”）。
 *   默认不开启，需要业务显式传入才会出现在工具栏。
 *
 * 组件内部会把两者合并去重后交给 `ToolbarContainer`、`getDefaultExtensions` 消费，
 * 因此 `hasTool('table')`、`MarkdownPaste` 的 `latexFormula/image/table` 判断依然成立。
 */

/** 默认保留工具：不传 `defaultTools` 时始终存在 */
export const DEFAULT_EDITOR_TOOLS = [
  "bold",
  "italic",
  "image",
  "fullscreen",
] as const;

/** 可选工具：默认不出现，需要通过 `enabledTools` 显式开启 */
export const ENABLED_EDITOR_TOOLS = [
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
  "questionSequence",
] as const;

/** 全部可接受的工具，顺序为「默认保留」在前、「可选」在后 */
export const EDITOR_TOOLS = [
  ...DEFAULT_EDITOR_TOOLS,
  ...ENABLED_EDITOR_TOOLS,
] as const;

export type DefaultEditorTool = (typeof DEFAULT_EDITOR_TOOLS)[number];
export type EnabledEditorTool = (typeof ENABLED_EDITOR_TOOLS)[number];
export type EditorTool = (typeof EDITOR_TOOLS)[number];

/** 工具中文名，便于宿主侧回显可接受的参数 */
export const EDITOR_TOOL_LABELS: Record<EditorTool, string> = {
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
  questionSequence: "题序",
};

export function isEditorTool(value: unknown): value is EditorTool {
  return typeof value === "string" && (EDITOR_TOOLS as readonly string[]).includes(value);
}

/**
 * 合并 `defaultTools` 与 `enabledTools`：
 * - `defaultTools` 为 null/undefined 时回落到 `DEFAULT_EDITOR_TOOLS`；传空数组则表示不保留默认工具。
 * - `enabledTools` 为 null/undefined 时视为空。
 * - 结果按「默认保留 → 可选」顺序去重，未知值原样保留（工具栏会自行过滤）。
 */
export function resolveEditorTools(
  defaultTools?: readonly string[] | null,
  enabledTools?: readonly string[] | null,
): string[] {
  const merged = [...(defaultTools ?? DEFAULT_EDITOR_TOOLS), ...(enabledTools ?? [])];
  return merged.filter((tool, index) => !!tool && merged.indexOf(tool) === index);
}
