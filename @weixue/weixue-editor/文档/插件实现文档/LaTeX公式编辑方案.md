# LaTeX 公式编辑接入方案

## 目标

在 `@weixue/weixue-editor` 中新增 LaTeX 公式编辑能力：

1. 工具栏新增 LaTeX/公式按钮。
2. 点击按钮后弹出全屏公式编辑对话框，布局参考截图和 `https://latex.mathtype.top/mathtype`。
3. 对话框内支持数学、物理、化学公式模板和符号面板。
4. 点击确定后，公式作为编辑器内容插入并在编辑器中直接渲染。
5. 保存时仍输出 Portable Text 风格 JSON，渲染入口 `WeixueRenderVue` 和 `WeixueRenderHtml` 同步支持。

## 调研依据

- 截图中的目标 UI：左侧公式模板、顶部编辑工具栏、中间公式预览、底部符号面板、右侧 LaTeX/预览模式切换。
- 目标站点：`https://latex.mathtype.top/mathtype`。
- 目标站点入口 HTML：确认使用 MathLive、MathJax，并声明支持数学、物理、化学、AI 生成、OCR、手写转换、LaTeX 编辑、Word/PPT/PNG 导出。
- 目标站点静态包：确认 `/mathtype` 主组件包含公式模板侧栏、收藏/最近使用、OCR 上传、MathLive 编辑、LaTeX/预览双模式、符号面板、矩阵自定义、粘贴兼容提示等能力。
- 本仓库根目录 `formula.js`：已包含可复用的符号、模板和多学科公式数据。

> 说明：本次 Chrome 自动化连接失败，错误为本地浏览器桥接未被信任。因此功能盘点来自目标页 HTML/静态资源、截图和 `formula.js`，不是完整人工逐按钮点击验收。后续实现前如需完全复刻目标站交互，可在可控浏览器会话恢复后再做一次点击走查。

## 目标站功能梳理

### `/mathtype` 在线公式编辑器

- 左侧模板侧栏：
  - 搜索公式模板。
  - 学科切换：数学、物理、化学。
  - 数学阶段：小学数学、初中数学、高中数学、高等数学。
  - 物理分组：常用公式集合。
  - 化学分组：方程式/结构式。
  - 模板点击后插入当前公式编辑区。
  - 最近使用、我的收藏。
- 中间编辑区：
  - MathLive 可视化公式输入。
  - LaTeX 代码编辑。
  - LaTeX/预览模式切换。
  - Tab 在占位符之间跳转，Enter 插入换行。
  - 支持 `align`、`gather`、`equation` 等环境的输入规范化。
  - 粘贴时识别 LaTeX；遇到 Word/网页公式、MathML、图片等不可直接识别内容时提示改用 LaTeX、手写识别或 AI 生成。
- 底部符号面板：
  - 常用、运算、关系、箭头、希腊、矩阵、上下标、大型运算、函数、sin 双曲三角函数等标签。
  - 学科模式切换：数学模式、物理模式、化学模式。
  - 括号、积分、求和、连乘等弹出子面板。
  - 矩阵支持 1-6 行、1-6 列选择，并可生成普通矩阵、方括号矩阵、圆括号矩阵、行列式、左右花括号、单位矩阵等。
- OCR 上传：
  - 支持上传、拖拽、粘贴图片。
  - 图片格式：jpg、jpeg、png、webp。
  - 识别成功后回填 LaTeX。
- 账号/VIP相关能力：
  - 收藏、历史、复制转换、OCR、AI、手写识别等存在登录或会员判断。
  - 这些能力属于目标 SaaS 平台，不建议直接内置到本编辑器库；可作为后续可选 adapter。

### `/latex-formula` 公式大全

- 按学科筛选：全部、数学、物理、化学。
- 按阶段筛选：全部、小学、初中、高中、大学。
- 搜索公式，例如“勾股定理”“麦克斯韦”。
- 公式卡片支持复制 LaTeX 和跳转在线编辑器插入。

### `/latex-symbols` 符号大全

- 提供数学符号和 LaTeX 代码。
- 覆盖基础运算、代数、几何、三角函数、微积分、线性代数、概率统计、希腊字母等。
- 支持搜索、复制、插入。

### `/enhanced-editor` 文档编辑器

- TinyMCE 文档编辑场景。
- 工具栏有“插入公式”按钮。
- 公式以 SVG 图片插入，保留 `data-latex`，双击可再次编辑。
- 支持 Word、Markdown 导入导出、打印、文档历史。

这些文档编辑能力不适合原样移植到当前 Tiptap 富文本库。当前需求应优先实现 Tiptap 原生公式节点，而不是把公式渲染成不可语义化的图片。

## 现有公式数据覆盖

`formula.js` 当前已包含 28 个公式分组、159 条公式模板：

| 学科 | 分组数 | 公式数 | 覆盖范围 |
| --- | ---: | ---: | --- |
| 数学 | 20 | 117 | 小学、初中、高中、大学 |
| 物理 | 5 | 29 | 高中、大学 |
| 化学 | 3 | 13 | 高中、大学 |

### 数学公式分组

- 小学：算术基础、平面图形（周长与面积）、立体图形（体积）。
- 初中：代数与方程、函数基础、几何证明与勾股定理。
- 高中：集合与逻辑、三角函数、数列、平面向量、不等式、圆锥曲线、复数、排列组合与概率。
- 大学：极限与连续、导数与微分、积分学、多元微积分、线性代数、概率论与数理统计。

### 物理公式分组

- 力学。
- 电磁学。
- 热学。
- 近代物理与相对论。
- 麦克斯韦方程组。

### 化学公式分组

- 常用化学方程式。
- 物质结构与性质。
- 物理化学。

### 符号和模板数据

- 常用符号：运算、集合、常量、几何符号、千分号等。
- 关系符号：等号、不等号、近似、大小关系、集合关系、逻辑关系。
- 箭头：普通箭头、长箭头、双箭头、鱼叉箭头、曲线箭头。
- 希腊字母和字体：希腊大小写、黑板粗体、花体、数学斜体。
- 化学：常见气体/酸碱盐/氧化物、阳离子、阴离子、元素符号。
- 括号：圆括号、方括号、花括号、绝对值、尖括号、取整括号、双竖线。
- 矩阵：普通矩阵、方括号矩阵、圆括号矩阵、行列式、花括号矩阵、单位矩阵。

实施时应完整迁移 `formula.js` 的数学、物理、化学模板，不做删减。建议先将当前压缩后的 `formula.js` 整理成可维护的 TypeScript 数据文件，再接 UI。

## 推荐技术方案

### 不建议 iframe 直接嵌目标站

不建议在对话框中直接 iframe 加载 `https://latex.mathtype.top/mathtype`：

- 外部站点有登录、VIP、API、PWA 和验证码逻辑，不稳定且不可控。
- 无法保证离线构建、私有部署、样式隔离和数据协议兼容。
- 难以把确定按钮的数据稳定回填到 Tiptap。
- 不符合本项目“编辑器 UI 与数据协议分离”的目标。

推荐在项目内实现一个轻量公式编辑器，对目标站 UI 和数据能力做本地化复刻。

### 渲染与编辑库选择

- 公式编辑：使用 `mathlive` 的 `<math-field>`，提供可视化编辑、占位符、键盘输入和 LaTeX 互转。
- 静态渲染：使用 `katex` 同步渲染，适合 `WeixueRenderHtml` 这种纯函数输出。
- 化学支持：引入 `katex/contrib/mhchem`，支持 `\ce{...}` 化学方程式。
- 降级策略：渲染失败时展示原始 LaTeX 文本，不丢数据。

建议新增依赖：

```bash
npm install mathlive katex
```

## 数据协议设计

新增公式节点 `_type: "latexFormula"`。优先按内联原子节点处理，满足题干、段落、表格单元格中的公式插入。后续如需要独占一行展示，可通过 `displayMode: "block"` 控制样式；如果严格需要块级 schema，再增加 `latexFormulaBlock`。

```ts
interface PortableLatexFormula {
  _key: string;
  _type: "latexFormula";
  latex: string;
  displayMode?: "inline" | "block";
  subject?: "math" | "physics" | "chem";
  title?: string;
  source?: "manual" | "template" | "ocr" | "ai";
  styles?: {
    fontSize?: number;
    color?: string;
    textAlign?: "left" | "center" | "right";
  };
}
```

段落内示例：

```json
{
  "_key": "p1",
  "_type": "block",
  "style": "normal",
  "children": [
    { "_key": "s1", "_type": "span", "text": "质能方程 ", "marks": [] },
    {
      "_key": "f1",
      "_type": "latexFormula",
      "latex": "E = mc^2",
      "displayMode": "inline",
      "subject": "physics",
      "source": "manual"
    }
  ],
  "markDefs": []
}
```

## 文件改动方案

### 数据与渲染工具

- 新增 `src/WeixueEditor/formula/formulaData.ts`
  - 从 `formula.js` 整理出可维护的公式模板、符号、矩阵、化学数据。
  - 保留数学、物理、化学全部模板。
- 新增 `src/WeixueEditor/formula/renderLatex.ts`
  - 封装 KaTeX `renderToString`。
  - 统一处理 `displayMode`、错误降级、`\placeholder{}`、`\ce{}`。
- 新增 `src/WeixueEditor/formula/types.ts`
  - 定义 `LatexFormulaAttrs`、模板数据类型和对话框返回类型。

### Tiptap 扩展

- 新增 `src/WeixueEditor/extensions/types/latexFormula.ts`
  - `Node.create({ name: "latexFormula", inline: true, group: "inline", atom: true })`。
  - attrs：`latex`、`displayMode`、`subject`、`title`、`source`、`styles`。
  - `parseHTML`：解析 `span[data-type="latexFormula"]`。
  - `renderHTML`：输出带 `data-latex` 的安全占位结构。
  - `addNodeView`：使用 `LatexFormulaNode.vue`。
  - commands：
    - `insertLatexFormula(attrs)`
    - `updateLatexFormula(attrs)`
- 修改 `src/WeixueEditor/extensions/types/index.ts`
  - 导出 `LatexFormula`，触发注册。
- 修改 `src/WeixueEditor/index.ts`
  - `PortableTextKeyExtension` 的 key 节点列表如需要可加入 `latexFormula`。
  - `getDefaultExtensions` 通过 `enabledTools.includes("latexFormula")` 按需启用。

### NodeView

- 新增 `src/WeixueEditor/nodes/LatexFormulaNode.vue`
  - 使用 `renderLatex` 渲染公式。
  - 公式节点显示为 inline-block，支持选中态。
  - 双击或点击编辑按钮可再次打开公式对话框。
  - 渲染失败时显示原始 LaTeX 和错误样式。

### 工具栏与对话框

- 新增 `src/WeixueEditor/toolbar/actions/LatexFormulaAction.vue`
  - 注入 `editor` 和 `showLabel`。
  - 点击按钮打开全屏对话框。
  - 如果当前选中公式节点，带入原公式进行编辑；否则新建。
  - 确定后插入或更新公式节点。
- 修改 `src/WeixueEditor/toolbar/ToolbarContainer.vue`
  - `businessComponents` 增加 `latexFormula`。
- 修改 `src/WeixueEditor/NewEditor.vue`
  - 默认 `enabledTools` 增加 `latexFormula`，或先不默认启用，由业务显式传入。
- 新增对话框组件：
  - `src/WeixueEditor/toolbar/formula/LatexFormulaDialog.vue`
  - `src/WeixueEditor/toolbar/formula/FormulaTemplateSidebar.vue`
  - `src/WeixueEditor/toolbar/formula/FormulaSymbolPalette.vue`
  - `src/WeixueEditor/toolbar/formula/FormulaMathField.vue`

### 渲染入口

- 修改 `src/WeixueEditor/render/WeixueRenderVue.vue`
  - `renderChildren` 和 `renderNonSpanChild` 增加 `latexFormula`。
  - 支持 `components.types.latexFormula` 自定义覆盖。
- 修改 `src/WeixueEditor/render/WeixueRenderHtml.ts`
  - `renderChildren` 和 `renderNonSpanChildHtml` 增加 `latexFormula`。
  - 用 `renderLatex` 生成安全 HTML。
  - 注意不要把用户 LaTeX 直接拼进属性；属性值使用 `escapeAttr`。
- 修改 `src/WeixueEditor/utils/types.ts`
  - 增加公式节点类型定义。

## 全屏对话框设计

对话框使用 `Teleport to="body"`，全屏覆盖，避免受编辑器容器 overflow 影响。

### 布局

- 顶部栏：
  - 左侧 LaTeX/公式标识。
  - 中间可放撤销、重做、字号、字体、加粗、斜体、颜色、环境等操作。
  - 右侧取消、确定。
- 左侧模板区：
  - 搜索框。
  - 一级 tab：数学、物理、化学。
  - 数学二级 tab：小学、初中、高中、高等。
  - 物理：常用公式集合。
  - 化学：方程式/结构式、常用化学式、离子、元素。
  - 最近使用、我的收藏可先用 localStorage 实现；如业务不需要，可作为二期。
- 中间编辑区：
  - `math-field` 作为可视化编辑器。
  - LaTeX 模式显示代码编辑区 + 预览。
  - 预览模式只显示公式渲染。
- 底部符号区：
  - 常用、运算、关系、箭头、希腊、矩阵、上下标、大型运算、函数、三角函数。
  - 右侧学科模式切换：数学模式、物理模式、化学模式。
  - 点击符号向 `math-field` 当前光标插入 command。

### 确定流程

1. 用户编辑或选择模板。
2. 对话框内部保存当前 `latex`、`subject`、`displayMode`。
3. 点击确定：
   - 校验 `latex.trim()` 非空。
   - 关闭对话框。
   - 新公式：`editor.chain().focus().insertLatexFormula(attrs).run()`。
   - 编辑公式：`editor.commands.updateAttributes("latexFormula", attrs)`。
4. Tiptap `onUpdate` 自动输出 Portable Text。

## 转换器方案

在 `latexFormula.ts` 中注册：

```ts
registerTransformer("latexFormula", {
  toTiptap: (child) => ({
    type: "latexFormula",
    attrs: {
      latex: child.latex || "",
      displayMode: child.displayMode || "inline",
      subject: child.subject || "math",
      title: child.title || "",
      source: child.source || "manual",
      styles: child.styles || {},
    },
  }),
  toPortableText: (node) => ({
    _type: "latexFormula",
    latex: node.attrs?.latex || "",
    displayMode: node.attrs?.displayMode || "inline",
    subject: node.attrs?.subject || "math",
    title: node.attrs?.title || "",
    source: node.attrs?.source || "manual",
    styles: node.attrs?.styles || {},
  }),
});
```

注意点：

- 空公式不应插入。
- 渲染失败也要保存原始 `latex`。
- 不要把公式转换成普通 span，否则编辑时无法再次打开。
- 不要把 Tiptap 内部 JSON 作为最终数据保存。

## 分期建议

### 一期：满足当前需求

- 工具栏公式按钮。
- 全屏公式对话框。
- MathLive 可视化编辑 + LaTeX 代码编辑。
- 数学、物理、化学模板完整迁移。
- 底部符号面板完整迁移。
- 确定后插入 Tiptap 公式节点。
- 编辑器、Vue 渲染器、HTML 渲染器都能渲染。
- 双击公式再次编辑。

### 二期：增强能力

- 最近使用、我的收藏，先 localStorage，再考虑业务后端。
- 图片 OCR 识别，通过 props 注入 `formulaOcrHandler`，避免编辑器库硬编码接口。
- AI 生成，通过 props 注入 `formulaAiHandler`。
- 手写识别，通过 props 注入 `formulaHandwritingHandler` 或接入 MathLive handwriting 能力。
- Word/PPT/PNG 导出不放入富文本库核心；如业务需要，应作为应用层功能或独立插件。

## 验收标准

- 点击工具栏 LaTeX 图标后出现全屏对话框，结构与截图一致：左模板、中编辑、底符号、右模式切换。
- 数学、物理、化学模板都能搜索并插入。
- 底部符号和矩阵选择能向当前公式插入 LaTeX command。
- 点击确定后，公式在编辑器内容中渲染，而不是显示原始代码。
- 双击已插入公式可以重新打开对话框编辑。
- `v-model` 输出中出现 `_type: "latexFormula"`，且保留 `latex`。
- 加载已有 `_type: "latexFormula"` 数据时能正确回显。
- `WeixueRenderVue` 和 `WeixueRenderHtml` 都能渲染同一份数据。
- 化学 `\ce{...}` 能渲染。
- 渲染失败时不丢失 LaTeX 原文。
- `npm run build:libs` 通过。
- 示例页 `/editor`、`/render` 可验证插入和渲染。

## 风险和处理

- MathLive 与 KaTeX 支持的命令不完全一致：以原始 LaTeX 保存为准，渲染失败时降级显示。
- `\ce{...}` 化学公式需要 `katex/contrib/mhchem`：实现时必须引入并测试。
- 公式编辑器依赖体积较大：对话框和 MathLive 动态加载，避免影响普通编辑首屏。
- `formula.js` 当前是压缩变量名：需要整理成语义化数据文件，否则后续维护成本高。
- HTML 渲染安全：KaTeX 使用 `trust: false`，属性输出统一转义。
- 外部站点的 AI/OCR/会员/导出能力不应硬编码进库：通过 handler props 做可选扩展。

## 建议实施顺序

1. 整理 `formula.js` 为 `formulaData.ts`，保留全部模板和符号。
2. 增加 `mathlive`、`katex` 依赖和 `renderLatex` 工具。
3. 实现 `latexFormula` Tiptap 节点、NodeView、转换器。
4. 接入工具栏 `LatexFormulaAction.vue`。
5. 实现全屏 `LatexFormulaDialog.vue` 和模板/符号子组件。
6. 更新 Vue/HTML 渲染器。
7. 在示例页加一组含数学、物理、化学公式的 mock 数据。
8. 运行 `npm run build:libs`，再跑 `npm run dev` 检查 `/editor` 和 `/render`。

## 当前实施进度

已按一期目标完成基础接入：

- 已用 `pnpm` 安装 `mathlive`、`katex`，并同步更新 `package.json` 和 `pnpm-lock.yaml`。
- 已新增公式数据适配、类型、MathLive 加载、KaTeX/mhchem 渲染工具。
- 已新增 `latexFormula` Tiptap inline atom 节点，并通过注册表接入 Portable Text 双向转换。
- 已新增 `LatexFormulaNode.vue`，编辑区内公式使用 KaTeX 渲染，双击可重新打开全屏公式弹窗。
- 已新增工具栏公式按钮，默认 `enabledTools` 已包含 `latexFormula`。
- 已新增全屏 `LatexFormulaDialog.vue`：
  - 左侧数学/物理/化学模板、搜索和数学阶段筛选。
  - 中间 LaTeX 源码模式和 MathLive 可视编辑模式。
  - 底部符号面板、学科模式、矩阵尺寸弹窗。
  - 确定后插入或更新公式节点。
- 已同步 `WeixueRenderVue` 和 `WeixueRenderHtml` 的 `latexFormula` 渲染。
- 已把 `latexFormula` 纳入统一 `_key` 自动补全范围，并在工具栏插入时主动生成 `_key`。

已验证：

- `pnpm run build:libs` 通过。
- 本地 `http://127.0.0.1:5173/`、`/editor`、`/render` 均返回 HTTP 200。

待进一步一比一细化：

- 当前已完成核心布局和交互，但视觉细节还不是目标站逐像素级还原。
- OCR、AI、手写识别、收藏、最近使用、Word/PPT/PNG 导出属于二期或应用层 adapter，暂未内置。
- 当前可用浏览器自动化工具未暴露截图能力，因此本轮未完成实际点击截图验收。
