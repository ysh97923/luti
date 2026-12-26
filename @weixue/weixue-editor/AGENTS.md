# AGENTS.md

本文件是后续代码代理在本仓库工作的项目指南。作用范围为仓库根目录及所有子目录。

## 项目定位

这是一个基于 Vue 3、Vite、Tiptap/ProseMirror 的富文本编辑器库，包名为 `@weixue/weixue-editor`。核心边界是：编辑器运行时使用 Tiptap JSON，组件对外 `v-model`、持久化和传输使用类 Portable Text 的强类型 JSON 数组。

不要把 Tiptap 内部 JSON 当作最终业务数据存储；它只属于编辑器内部状态或临时转换结果。

## 公开入口

库构建由 `vite.config.library.js` 维护，输出到 `dist/WeixueEditor`，格式为 ES module，`vue` 是 external，其余依赖随库打包。

- `src/weixue-editor.ts`：编辑器入口，导出 `WeixueEditor`、`VirtualWeixueEditor`、`install(app, options)`、Markdown/飞书 Markdown 解析工具，以及 `getEditorOriginContent`。
- `src/render.ts`：渲染入口，导出 `WeixueRenderVue`、`WeixueRenderHtml`、`getEditorOriginContent`。

前端预期导入方式：

```js
import { WeixueEditor, VirtualWeixueEditor } from "WeixueEditor/index.js"
import { WeixueRenderVue, WeixueRenderHtml, getEditorOriginContent } from "WeixueEditor/render.js"
```

不要随意移动、重命名或合并这两个入口，不要破坏 `vite.config.library.js` 的多入口输出结构和 `dist/WeixueEditor/index.js`、`dist/WeixueEditor/render.js` 的兼容性。

## 常用命令

- 根项目开发调试：`npm run dev`，默认访问 `http://localhost:5173`。
- 根项目预览构建产物：`npm run preview`。
- 根项目构建库：`npm run build:libs`。
- Docker 调试：`docker compose up -d`，停止时使用 `docker compose down`。当前 compose 将宿主机 `5175` 映射到容器 `5173`。
- 辅助服务端开发：进入 `server/` 后使用 `pnpm run dev`，默认端口 `7003`；类型检查使用 `pnpm run typecheck`。

根项目存在 `pnpm-lock.yaml`，但 `package.json` 脚本以 npm 为主。除非用户明确要求，不要主动切换包管理器、重写锁文件或混用根项目与 `server/` 的依赖安装。

## 当前架构

### 根示例应用

- `src/main.js`、`src/App.vue`、`src/router/index.js` 组成本地示例应用。
- 示例路由包括 `/`、`/editor`、`/render`，页面位于 `src/views/`。
- `vite.config.js` 用于开发调试，包含 Vue JSX 插件、`0.0.0.0:5173` dev server 和 `/tiku` 代理。

### 编辑器运行时

- `src/WeixueEditor/NewEditor.vue` 是主编辑器组件，负责初始化 Tiptap、把 `modelValue` 规范化为 Portable Text 数组、执行双向转换、节流输出 `update:modelValue` 和 `update:markers`、派发 `click-node`，并组合工具栏、气泡菜单、块菜单、表格覆盖层和编辑区。工具栏由 `defaultTools` + `enabledTools` 合并驱动，枚举见 `src/WeixueEditor/utils/editorTools.ts`。
- `src/WeixueEditor/VirtualWeixueEditor.vue` 是长文档虚拟编辑器。它按顶层 Portable Text block 分块，当前激活块用 `NewEditor` 编辑，非激活块用 `WeixueRenderVue` 展示，再把分块结果 flatten 后对外输出。
- `src/WeixueEditor/index.ts` 是扩展聚合层，包含 `PortableTextKeyExtension` 和 `getDefaultExtensions(options)`。这里会导入 `extensions/types/index.ts`，触发各业务扩展的 `registerTransformer` 注册副作用。
- `src/WeixueEditor/globalConfig.ts` 管理全局上传配置，`install(app, options)` 会写入全局配置，组件 props 的上传配置优先级高于全局配置。

### 扩展与工具栏

- 业务扩展主线位于 `src/WeixueEditor/extensions/types/`，每个业务能力通常同时定义 Tiptap Node/Mark 和 Portable Text 转换策略。
- `src/WeixueEditor/extensions/` 下还有基础扩展、兼容扩展和历史同名实现；新增业务能力优先按 `extensions/types/` 的注册式架构实现，不要复制旧模式。
- 自定义 Vue NodeView 位于 `src/WeixueEditor/nodes/`。
- 顶部工具栏、悬浮菜单、表格覆盖层和 action 组件位于 `src/WeixueEditor/toolbar/`。
- `ToolbarContainer.vue` 根据 `enabledTools` 渲染基础工具和业务 action；`FormatBubbleMenu.vue` 处理选区格式、颜色、背景色、对齐、垂直对齐、高亮和表格快捷操作；`BlockMenu.vue` 处理空块旁的插入菜单。

### 数据转换

- `src/WeixueEditor/utils/transformer.ts` 是 Portable Text 与 Tiptap JSON 的双向转换核心。
- `src/WeixueEditor/utils/transformerRegistry.ts` 提供 `registerTransformer(type, transformer)` 和 `getTransformer(type)`。
- `src/WeixueEditor/utils/portableTextContent.ts` 统一兼容 `PortableTextContent | string | null | undefined`。旧字符串输入会转换为 Portable Text 文本块，空值会转换为 `[]`。
- `src/WeixueEditor/utils/markdownParser.ts` 和 `src/WeixueEditor/utils/feishuMarkdownParser.ts` 支持 Markdown/飞书 Markdown 到 Portable Text 或 Tiptap 的转换。
- `src/WeixueEditor/extensions/markdownPaste.ts` 在粘贴时按 `enabledTools` 决定是否解析公式、图片和表格。

### 渲染模块

`src/WeixueEditor/render/` 是独立渲染模块，不依赖编辑器实例。

- `WeixueRenderVue.vue` 接收 `modelValue`，支持 `components.types` 和 `components.mark` 自定义渲染，并支持 `virtual`、`virtualHeight`、`virtualEstimatedBlockHeight`、`virtualOverscan`。
- `WeixueRenderHtml.ts` 是纯函数 HTML 渲染器，通过 `options.types` 和 `options.mark` 支持自定义输出。
- `getEditorOriginContent.ts` 从 Portable Text 或 Tiptap 结构中提取原始文本/图片 HTML 字符串，支持分栏、表格、列表等结构的分隔配置。

新增 `_type`、mark、`markDefs` 或嵌套结构时，编辑器转换、Vue 渲染、HTML 渲染和原文提取要一起评估，不要只改其中一侧。

### 辅助服务端

`server/` 是独立的 Koa 辅助服务，不属于库构建入口。

- 默认监听 `0.0.0.0:7003`。
- `/api/editor/health` 提供健康检查。
- `/api/editor/convert/plain-text` 将纯文本转换为 Portable Text、Tiptap 或两者。
- `/doc` 暴露 OpenAPI/Knife4j 文档。

修改 `server/` 时使用它自己的 `package.json`、`pnpm-lock.yaml` 和 `tsconfig.json`，不要把服务端依赖加到根项目，除非该依赖也确实属于前端库。

## 数据协议规则

- 对外数据保持 Portable Text 风格数组；空文档保存时输出 `[]`，加载空数组时转换为 Tiptap 标准空段落。
- 标准文本块使用 `_type: "block"`、`style`、`children`、`markDefs`。
- 文本子节点使用 `_type: "span"`、`text`、`marks`。
- 复杂 mark 应进入同级 `markDefs`，span 的 `marks` 只保存引用 key 或简单装饰符。
- 简单样式映射遵循现有转换器：`bold` 对应 `strong`，`italic` 对应 `em`，并支持 `underline`、`strike`、`code`。
- link 使用 `markDefs` 中的 `_type: "link"`，span 的 `marks` 保存对应 `_key`。
- 颜色、背景色、垂直对齐当前通过 `color:`、`bg:`、`valign:` 前缀保存在 `marks` 中，同时可写入 `styles`。
- 每个需要定位的块级节点应有 `_key`。`PortableTextKeyExtension` 会给编辑器中新建的 `paragraph`、`heading`、`blockquote`、`listItem`、`image`、`video`、`columns`、`column`、`latexFormula` 补 key，不要删除这层逻辑。
- 转换器已有内容保全兜底逻辑。修改转换器时要避免未知节点、禁用插件后的内容或第三方粘贴内容被静默丢弃。
- HTML 字符串渲染必须转义用户内容、URL 和属性值，不要把用户输入直接拼进不安全属性。

## 扩展开发 SOP

新增或调整业务能力时，按现有注册式架构处理：

1. 在 `src/WeixueEditor/extensions/types/` 中实现或修改 Tiptap 扩展及转换策略。
2. 使用 `registerTransformer(type, transformer)` 注册 `toTiptap` 和 `toPortableText`。
3. 在 `src/WeixueEditor/extensions/types/index.ts` 中导出扩展，确保 `src/WeixueEditor/index.ts` 聚合导入时能触发注册。
4. 如需 Vue NodeView，在 `src/WeixueEditor/nodes/` 中实现组件。
5. 如需顶部工具栏按钮，在 `src/WeixueEditor/toolbar/actions/` 中补 action，并接入 `ToolbarContainer.vue`。
6. 如需空块插入菜单、选区菜单或表格操作，分别检查 `BlockMenu.vue`、`BlockMenuContent.vue`、`FormatBubbleMenu.vue`、`TableOverlay.vue`。
7. 在 `getDefaultExtensions(options)` 中确认 `enabledTools` 的按需启用逻辑。工具枚举统一维护在 `src/WeixueEditor/utils/editorTools.ts`：`DEFAULT_EDITOR_TOOLS`（`defaultTools`，默认保留）与 `ENABLED_EDITOR_TOOLS`（`enabledTools`，其余可选），`NewEditor.vue` 与 `VirtualWeixueEditor.vue` 只负责接收这两个 props 并合并。
8. 同步更新 `WeixueRenderVue.vue`、`WeixueRenderHtml.ts`，必要时更新 `getEditorOriginContent.ts`。
9. 如果粘贴或 Markdown 输入应支持该能力，同步检查 `markdownParser.ts`、`feishuMarkdownParser.ts`、`markdownPaste.ts`。
10. 必要时更新 `文档/插件文档/` 或 `文档/插件实现文档/` 中对应说明。

当前业务能力包括填空、单词填空、插入方块、段落标记、图片、表格、分栏、内容选项标注、高亮、LaTeX 公式、基础文本样式、链接、列表、引用、代码、水平线、对齐和垂直对齐等。开发时优先复用现有模式和数据结构。

## 编辑器组件约束

- `NewEditor.vue` 通过 `provide` 下发 `editor`、上传配置、`showLabel`、`tableBubbleVisible` 和 `tableRect`，子组件应优先使用现有注入。
- 工具栏工具由 `defaultTools`（默认保留）与 `enabledTools`（其余可选）经 `resolveEditorTools` 合并去重后驱动，枚举维护在 `src/WeixueEditor/utils/editorTools.ts`；`getDefaultExtensions` 收到的 `enabledTools` 是合并结果，不要再按旧语义当成"完整工具列表"或依赖它的默认值。
- 外部 `modelValue` 更新时，当前逻辑会在编辑器聚焦时跳过重置，以避免光标跳动。不要轻易移除此保护。
- 输出 `update:modelValue` 和 `update:markers` 有节流，受 `modelUpdateDelay`、`markersUpdateDelay` 控制；失焦和卸载时会 flush。
- `defineExpose` 暴露 `getEditor()`、`flush()`、`refreshMarkers()`，不要随意改名。
- 图片上传配置支持组件 props 和全局 `install(app, options)` 两种来源，props 优先级高于全局配置。
- `click-node`、`update:modelValue`、`update:markers` 属于组件对外行为，调整时要考虑兼容性。
- 修改 `VirtualWeixueEditor.vue` 时，要同时考虑分块状态、激活块 flush、markers 提取和旧字符串输入规范化。

## 渲染模块约束

- 渲染模块不能依赖 Tiptap Editor 实例，也不能依赖编辑器组件的 provide/inject 状态。
- `WeixueRenderVue.vue` 和 `WeixueRenderHtml.ts` 的默认渲染能力应保持一致。
- `contentOptionBlock` 有特殊的区间、连线和 lane 计算逻辑，改动前先读 `extensions/types/contentOption.ts`、Vue 渲染和 HTML 渲染中的现有实现。
- 公式渲染涉及 `src/WeixueEditor/formula/`，Vue 默认使用 KaTeX 渲染，HTML 侧有 fallback。改公式数据结构时要检查两个路径。
- 表格、分栏、图片、公式、内容选项这类嵌套结构变更时，同时验证编辑器回显、HTML 输出和原文提取。

## 代码风格

- 以现有 Vue 3 Composition API、TypeScript、JSX 渲染组件和 Tiptap 扩展写法为准。
- 保持模块边界清晰：编辑器运行时、转换器、渲染器、工具栏 UI、服务端 API 不要互相硬耦合。
- 不要为了单个功能引入新的全局状态方案。
- 不要把 `server/` 的代码或依赖混入前端库构建入口。
- 保持公开 API 兼容，特别是 `WeixueEditor/index.js` 与 `WeixueEditor/render.js` 的导入方式。
- 修改已有文件时，避免顺手重排无关代码、改写历史文档或格式化全仓。
- `.trae/documents/`、`文档/` 包含结构优化、渲染计划、插件说明、交互原型和历史实现。遇到架构疑问时优先读当前代码，再结合这些文档判断意图。

## 验证建议

- 只修改文档时，可不运行构建，但应检查 Markdown 结构和链接路径。
- 修改转换器、扩展聚合、公开入口或构建配置后，至少运行 `npm run build:libs`。
- 修改交互或 UI 后，运行 `npm run dev`，检查 `/`、`/editor` 和 `/render` 示例页。
- 修改渲染逻辑后，用同一份 mock 数据同时验证编辑器回显、`WeixueRenderVue`、`WeixueRenderHtml` 和 `getEditorOriginContent`。
- 修改图片上传相关逻辑后，同时检查 props 配置和全局 `install(app, options)` 配置路径。
- 修改 Markdown/飞书 Markdown 粘贴逻辑后，验证普通 Markdown、飞书表格/图片/公式和纯文本粘贴。
- 修改 `VirtualWeixueEditor.vue` 后，验证长文档分块切换、失焦 flush、markers 输出和外部 `modelValue` 更新。
- 修改 `server/` 后，在 `server/` 目录运行 `pnpm run typecheck`，必要时运行 `pnpm run dev` 验证 `/api/editor/health`、`/api/editor/convert/plain-text` 和 `/doc`。
