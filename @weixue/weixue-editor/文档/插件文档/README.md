# 插件文档索引

本目录记录 `@weixue/weixue-editor` 当前已实现的编辑器插件、基础排版能力、数据协议和渲染要求。项目对外持久化数据使用 Portable Text 风格数组，编辑器内部使用 Tiptap JSON。

## 快速索引

| 文档 | 能力 | 类型 |
| --- | --- | --- |
| [`editorPluginPlatform.md`](./editorPluginPlatform.md) | 业务方定义全新内容类型、自由工具栏与端到端扩展 | 通用实例级插件 SDK |
| normalBlank.md | 普通填空占位符 | inline node |
| `text.md` | 文本、链接、颜色、对齐、列表、分割线 | 基础 mark / block |
| `blank.md` | 字符级填空 | inline node |
| `wordBlank.md` | 整词填空 | inline node |
| [`dropdownBlank.md`](./dropdownBlank.md) | 下拉选词填空插件协议 | inline node |
| [`questionSequence.md`](./questionSequence.md) | 插入题序与外部题序源 | inline node |
| `insertSquare.md` | 句子插入方块 | inline node |
| `paragraphMarker.md` | 段落锚点 | inline node |
| `highlight.md` | 题目高亮锚点 | mark |
| `contentOption.md` | 内容选项标注 | mark |
| `image.md` | 图片上传与渲染 | inline node |
| `latexFormula.md` | LaTeX 公式 | inline node |
| `table.md` | 表格 | block node 组 |
| `columns.md` | 分栏 | block node 组 |
| `flowChart.md` | 从上到下流程图 | block node 组 |
| `markdownPaste.md` | Markdown / 飞书 Markdown 粘贴兼容 | extension |

## 业务插件 Skill

仓库提供 `.codex/skills/weixue-editor-plugin/`。在支持仓库 skills 的开发环境中，可直接调用：

```text
$weixue-editor-plugin 在现有工具栏末尾增加一个业务工具，点击后插入自定义占位符，并在右侧面板用下拉列表管理 markers
```

也可以直接描述需求；skill 默认支持自动匹配。常见任务包括：

- 接入已有业务插件并组合工具栏。
- 定义编辑器从未支持的新 Node、Mark 或嵌套结构。
- 补齐 Portable Text、Vue/HTML 渲染、原文、markers、剪贴板和迁移链路。
- 审查插件是否破坏内置工具、共享运行时或未知内容保全。

完整人工阅读手册见 [`editorPluginPlatform.md`](./editorPluginPlatform.md)。

## 工具枚举：defaultTools 与 enabledTools

工具栏工具枚举维护在 `src/WeixueEditor/utils/editorTools.ts`，并拆成互不相交的两份：

| props | 含义 | 默认值 | 可接受值（括号内为中文名） |
| --- | --- | --- | --- |
| `defaultTools` | 默认保留的基础工具 | `DEFAULT_EDITOR_TOOLS` | `bold`(加粗) `italic`(斜体) `image`(图片) `fullscreen`(全屏) |
| `enabledTools` | 其余可选工具（剩下的全部） | `[]` | `underline`(下划线) `bulletList`(无序列表) `orderedList`(有序列表) `blank`(字符填空) `wordBlank`(整词填空) `dropdownBlank`(下拉选词填空) `normalBlank`(普通填空) `insertSquare`(插入方块) `paragraphMarker`(段落标记) `questionHighlight`(题目高亮) `audio`(音频) `video`(视频) `table`(表格) `columns`(分栏) `contentOptionBlock`(内容选项标注) `latexFormula`(LaTeX 公式) `flowChart`(流程图) `questionSequence`(题序) |

工具键与中文名完整对照表（`src/weixue-editor.d.ts` 中每个取值也带同名中文注释，运行时可用 `EDITOR_TOOL_LABELS` 读取）：

| 工具键 | 中文名 | 归类 |
| --- | --- | --- |
| `bold` | 加粗 | `defaultTools` |
| `italic` | 斜体 | `defaultTools` |
| `image` | 图片 | `defaultTools` |
| `fullscreen` | 全屏 | `defaultTools` |
| `underline` | 下划线 | `enabledTools` |
| `bulletList` | 无序列表 | `enabledTools` |
| `orderedList` | 有序列表 | `enabledTools` |
| `blank` | 字符填空 | `enabledTools` |
| `wordBlank` | 整词填空 | `enabledTools` |
| `dropdownBlank` | 下拉选词填空 | `enabledTools` |
| `normalBlank` | 普通填空 | `enabledTools` |
| `insertSquare` | 插入方块 | `enabledTools` |
| `paragraphMarker` | 段落标记 | `enabledTools` |
| `questionHighlight` | 题目高亮 | `enabledTools` |
| `audio` | 音频 | `enabledTools` |
| `video` | 视频 | `enabledTools` |
| `table` | 表格 | `enabledTools` |
| `columns` | 分栏 | `enabledTools` |
| `contentOptionBlock` | 内容选项标注 | `enabledTools` |
| `latexFormula` | LaTeX 公式 | `enabledTools` |
| `flowChart` | 流程图 | `enabledTools` |
| `questionSequence` | 题序 | `enabledTools` |

```ts
import {
  DEFAULT_EDITOR_TOOLS, // readonly ["bold", "italic", "image", "fullscreen"]
  ENABLED_EDITOR_TOOLS, // 其余可选工具
  EDITOR_TOOLS,         // 全部可接受的工具
  EDITOR_TOOL_LABELS,   // 工具键到中文名的映射，便于宿主侧回显
  resolveEditorTools,   // 合并 defaultTools 与 enabledTools
} from "WeixueEditor/index.js";
```

使用方式：

```vue
<WeixueEditor
  v-model="docData"
  :default-tools="['bold', 'italic', 'image', 'fullscreen']"
  :enabled-tools="['blank', 'table']"
/>
```

规则：

- `defaultTools` 不传时等于 `DEFAULT_EDITOR_TOOLS`；显式传 `[]` 表示不保留任何默认工具。
- `enabledTools` 不传时为 `[]`，即所有可选工具默认关闭，需要业务显式开启。
- 组件内部用 `resolveEditorTools(defaultTools, enabledTools)` 合并去重后再交给 `ToolbarContainer` 与 `getDefaultExtensions`，
  因此 `hasTool('table')`、`MarkdownPaste` 的 `latexFormula` / `image` / `table` 判断都基于合并结果。
- `WeixueEditor` 和 `VirtualWeixueEditor` 都接受这两个 props，`VirtualWeixueEditor` 会把它们透传给当前激活块使用的 `NewEditor`。
- `questionSequence` 需要业务显式传入，并同时提供 `questionSequence` 外部题序源。

## 自定义插件配置

业务插件不需要修改编辑器源码，统一通过 `plugins` prop 传入，流程是「定义 → 配置 → 传入组件 → 渲染入口复用同一份」：

1. 定义：用 `defineWeixueEditorPlugin` 声明 `id`、`version`、`apiVersion: PLUGIN_API_VERSION`，在 `create(context, options)` 中返回 `extensions`（Tiptap Node / Mark / Extension）和 `transformers`（Portable Text 双向转换）等 contributions。
2. 配置：用 `configureWeixueEditorPlugin(plugin, options, configSignature)` 绑定实例级配置；`configSignature` 描述会影响 schema 的配置，变化时会 flush 后重建编辑器。
3. 传入组件：`<WeixueEditor :plugins="plugins" />`，`VirtualWeixueEditor` 用法相同。
4. 渲染与原文入口复用同一份 `plugins`：`WeixueRenderVue`、`WeixueRenderHtml(content, { plugins })`、`getEditorOriginContent(content, { plugins })`。

```ts
import { configureWeixueEditorPlugin } from "WeixueEditor/index.js"
import { businessBlankBarPlugin } from "./businessBlankBarPlugin"

const plugins = [
  configureWeixueEditorPlugin(
    businessBlankBarPlugin,
    { defaultWidth: "medium" },
    "business-blank-bar:v1:medium",
  ),
]
```

```vue
<WeixueEditor v-model="content" :plugins="plugins" />
```

工具栏按钮由业务方自己的 slot（`toolbar` / `toolbar-prepend` / `toolbar-append`）提供，不加入 `enabledTools`。完整 SDK、递归转换、异步插入位置、markers、剪贴板、迁移和安全边界见 [`editorPluginPlatform.md`](./editorPluginPlatform.md)；可运行示例见 `src/examples/businessBlankBarPlugin.ts`、`src/examples/questionPlaceholderPlugin.ts`。

## 公共入口

编辑器入口：

```ts
import { WeixueEditor, install } from "WeixueEditor/index.js"
```

渲染入口：

```ts
import { WeixueRenderVue, WeixueRenderHtml } from "WeixueEditor/render.js"
```

Markdown 工具函数也从编辑器入口导出：

```ts
import {
  parseMarkdownLikeTextToPortableText,
  parseMarkdownLikeTextToTiptap,
  shouldParseAsMarkdownLikeText,
  parseFeishuMarkdownToPortableText,
  parseFeishuMarkdownToTiptap,
  shouldParseAsFeishuMarkdown
} from "WeixueEditor/index.js"
```

## 编辑器组件关键 props 和事件

| 名称 | 类型 | 说明 |
| --- | --- | --- |
| `modelValue` | `any[]` | Portable Text 风格数组。空内容为 `[]`。 |
| `defaultTools` | `DefaultEditorTool[]` | 默认保留的基础工具，默认 `["bold","italic","image","fullscreen"]`。 |
| `enabledTools` | `EnabledEditorTool[]` | 其余可选工具，默认 `[]`，控制工具栏和部分扩展加载。 |
| `placeholder` | `string` | 空编辑器占位文案。 |
| `showLabel` | `boolean` | 工具栏按钮是否显示文字标签。 |
| `uploadHandler` | function | 图片上传处理函数，优先级高于全局配置。 |
| `uploadApi` | `string` | 图片上传接口。 |
| `uploadPath` | `string` | 图片上传路径。 |
| `modelUpdateDelay` | `number` | `update:modelValue` 防抖延迟，默认 120ms。 |
| `markersUpdateDelay` | `number` | `update:markers` 防抖延迟，默认 250ms。 |
| `dropdownBlanks` | `Record<string, DropdownBlankOption[]>` | 按下拉空 ID 提供外部候选项。 |
| `questionSequence` | `QuestionSequenceSource` | 提供 `question_start`、`question_end` 和 `paragraph_question`，驱动题序节点显示。 |
| `questionSequenceLimit` | `number \| null \| QuestionSequenceLimitConfig` | 可分别配置三种题序数量；默认区间/单题二选一且各限 `1`，段落单题独立限 `1`。数字写法继续表示三种题序共用总额度。 |
| `plugins` | `WeixueEditorPluginInput[]` | 当前编辑器实例使用的外部业务插件。 |

| 事件 | 说明 |
| --- | --- |
| `update:modelValue` | 输出 Portable Text 数据。 |
| `update:markers` | 输出编辑器内锚点信息。 |
| `click-node` | 节点点击事件；点击下拉空时输出 `{ type, id, data }`。 |
| `plugins-ready` | 当前插件集合完成初始化。 |
| `plugin-event` | 插件发出的 `{ pluginId, name, payload }` 业务事件。 |
| `plugin-error` | 插件解析、初始化、转换或渲染产生的结构化错误。 |

组件暴露：

| 方法 | 说明 |
| --- | --- |
| `getEditor()` | 获取 Tiptap editor 实例。 |
| `flush()` | 立即输出待防抖的 model 和 markers 快照。 |
| `refreshMarkers()` | 手动提取 markers。 |
| `isReady()` | 当前插件 host 与 editor 是否可执行命令。 |
| `getPluginApi(pluginId)` | 获取当前实例的插件公开 API。 |
| `captureSelection()` / `restoreSelection()` / `releaseSelection()` | 管理可跨异步流程映射的选区句柄。 |
| `insertContent(content, options)` | 在当前选区或指定句柄处执行单 transaction 插入。 |
| `hasDropdownBlank()` | 判断当前正文中是否已有下拉空。 |
| `canInsertDropdownBlank()` | 用于特定场景插入前置判断；返回 false 时宿主侧可自行提示并阻止插入。 |
| `hasQuestionSequence()` | 判断当前正文中是否已有题序节点。 |
| `canInsertQuestionSequence(variant?)` | 判断按 `questionSequenceLimit` 是否还能插入指定题序；不传 variant 时判断是否有任一类型可插入。 |

## 数据协议约束

- 顶层内容始终是数组。
- 标准文本块使用 `_type: "block"`、`style`、`children`、`markDefs`。
- 文本子节点使用 `_type: "span"`、`text`、`marks`。
- 复杂 mark 保存到同级 `markDefs`，span 的 `marks` 只保存引用 key。
- 简单文本装饰符直接写到 `span.marks`，如 `strong`、`em`、`underline`、`strike`、`code`。
- 颜色、背景色、垂直对齐使用 `color:`、`bg:`、`valign:` 前缀，同时可写入 `styles`。
- 每个需要定位的块级节点应有 `_key`，由 `PortableTextKeyExtension` 自动补齐。
- 空文档保存为 `[]`，加载 `[]` 时回显为空段落。

## 新增或调整内置插件检查清单

以下流程用于仓库内置能力。业务应用定义新内容类型时优先使用[通用插件平台](./editorPluginPlatform.md)，不再修改本仓库的聚合文件和固定工具栏。

1. 在 `src/WeixueEditor/extensions/types/` 实现 Tiptap 扩展。
2. 用 `registerTransformer(type, transformer)` 注册双向转换。
3. 在 `extensions/types/index.ts` 导出，确保聚合导入时触发注册。
4. 需要 NodeView 时放到 `src/WeixueEditor/nodes/`。
5. 需要按钮时接入 `toolbar/actions/` 和 `ToolbarContainer.vue`。
6. 检查 `getDefaultExtensions(options)` 的按需加载逻辑，传入的 `enabledTools` 已是 `defaultTools` + `enabledTools` 的合并结果。
7. 同步更新 `WeixueRenderVue.vue` 和 `WeixueRenderHtml.ts`。
8. 更新本目录文档。

## 验证建议

- 修改转换器、入口或构建配置后运行 `npm run build:libs`。
- 修改 UI 或交互后运行 `npm run dev`，检查 `/`、`/editor` 和 `/render`。
- 修改渲染逻辑后，用同一份 mock 数据同时验证编辑器回显、Vue 渲染和 HTML 字符串渲染。
