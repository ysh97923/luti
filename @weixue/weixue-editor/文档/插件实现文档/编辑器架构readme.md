这是一份基于我们近期架构大重构，为你整理的**最新版技术实现文档 (V2.0 组件化升级版)**。这份文档记录了系统从“原生 DOM 拼接”向“全 Vue 组件化”与“精细化数据切片”演进的完整技术规范，非常适合作为团队交接和后续拓展的权威指南。

---

# 📑 托福/多邻国题库编辑器：延迟绑定型富文本标记系统 (V2.0)

## 一、 核心架构演进 (Architecture Upgrade)

在 V2.0 版本中，编辑器底层完成了深度重构，实现了**视图层与逻辑层的彻底解耦**，并引入了“按需配置”与“全局事件流”。

1. **Vue 组件化渲染 (NodeViewRenderer)**：
摒弃了 Tiptap 原生 `renderHTML` 中繁琐的 DOM 字符串拼接。所有的原子节点（如填空、黑方块、段落锚点）均由独立的 Vue 组件（`src/editor/nodes/*.vue`）接管渲染，实现了极高的 UI 定制自由度（如悬浮提示、点击切换等）。
2. **全局事件总线 (Event Dispatching)**：
主组件 `PtEditor.vue` 不再依赖 DOM 树遍历 (`closest`) 来拦截点击。各 Vue 节点内部通过 `window.dispatchEvent` 派发标准化事件（如 `editor-blank-clicked`），主组件只需纯粹地监听和转发。
3. **超高复用性 (Configuration via Props)**：
主编辑器引入了 `enabledTools` 权限数组配置。在阅读、听力、多邻国等不同题型的录入界面，可以通过传入特定的数组（如 `['highlight', 'marker']` 或 `['blank']`）动态隐蔽无关工具，做到“一个组件，千人千面”，同时底层 Schema 依然全量挂载，保障数据无损。

---

## 二、 核心数据结构重构：切片化数组 (Data Structure)

为彻底解决多邻国（Duolingo）题型和复杂完形填空中“部分挖空”带来的索引错位问题，系统废弃了原有的字符串 `indexOf` 计算，引入了全新的**字母级切片数据结构 (`mark` 数组)**。

### 填空坑位 (`blank`) 的数据基准：

```json
{
  "_key": "u4z48lj4",
  "_type": "blank",
  "id": "blank-ccvajd4h",
  "mode": "duolingo", // "duolingo" (独立格子) 或 "normal" (长横线)
  "mark": [
    { "value": "c", "is_input": false }, // 黑色实心字：作为提示字母保留
    { "value": "o", "is_input": false },
    { "value": "m", "is_input": false },
    { "value": "p", "is_input": true },  // 红色隐藏字：被挖空，作为学生输入框
    { "value": "l", "is_input": true },
    { "value": "e", "is_input": true },
    { "value": "x", "is_input": true }
  ],
  "original": "complex" // 原词冗余，用于快速无损还原 (Restore)
}

```

---

## 三、 自定义标记类型详情 (Marker Types)

系统当前支持以下四类专业教育标记：

### 1. 智能填空坑位 (`blank`) - *Inline Node*

* **视图组件**：`BlankNode.vue`。根据 `mark` 数组的 `is_input` 状态，动态渲染红色下划线空位或灰色下划线提示字母。
* **交互突破**：引入**点击式防呆交互**。教研老师选中单词点击“插入”后，弹窗会将单词拆分为独立小方块，老师只需“点击字母”即可切换其挖空/保留状态，真正实现“所见即所得”。

### 2. 插入题黑方块 (`insertSquare`) - *Inline Node*

* **视图组件**：`InsertSquareNode.vue`。
* **展现形式**：`■`。具有极强的原子性，用于句子插入题的精准定位。

### 3. 段落锚点 (`paragraphMarker`) - *Inline Node*

* **视图组件**：`MarkerNode.vue`。
* **展现形式**：`📍`。用于标记多段落阅读题中的特定段落考点。

### 4. 考点划词高亮 (`questionHighlight`) - *Mark*

* **逻辑扩展**：基于原生 Tiptap Mark 开发。
* **展现形式**：半透明黄色背景 + 金色下划线。
* **特性**：包含严格的“重复拦截机制”，防止同一区域被重复绑定造成数据冗余。若高亮跨越了加粗/斜体节点，数据提取引擎会自动拼接文本碎片。

---

## 四、 核心工作流与数据通信 (Workflow & IO)

### 1. 全量提取引擎 (Marker Extractor)

`PtEditor.vue` 内部集成了实时遍历引擎。每次内容变更 (`onUpdate`) 时，会自动扫描整个 Tiptap 状态树，提取所有标记并打包为结构化 JSON 抛出：

```javascript
emit('update:markers', {
  highlights: [{ id: '...', text: '拼接好的完整长句...' }],
  markers: [{ id: '...' }],
  squares: [{ id: '...' }],
  blanks: [{ id: '...', mode: '...', mark: [...], original: '...' }]
})

```

### 2. 业务表单联动 (Parent Component Integration)

父组件（如 `QuestionEditor.vue`）接收到 `update:markers` 后，无需任何计算即可直接渲染绑定 UI：

* **高亮句绑定**：下拉列表直接展示提取出的 `text` 摘要供老师选择。
* **填空预览**：基于 `mark` 数组，在右侧表单实时渲染类似 `c o m p l e x (需填 4 格)` 的高亮结构图，彻底消除盲猜风险。

### 3. 数据持久化双向转换 (Transformer Layer)

在 `src/editor/utils/transformer.ts` 中，严格声明了 `Portable Text` (后端存储层) 与 `Tiptap JSON` (前端渲染层) 的双向映射。

* **清洗策略**：抛弃临时 UI 状态，确保保存到后端的数组极为干净。
* **生命周期保证**：利用 ProseMirror 底层 `Plugin` 拦截事务，确保所有新产生的节点都能被自动赋予一个稳定的全局 `_key`。

---

## 五、 目录规范 (Directory Structure)

建议的 V2.0 模块化目录结构：

```text
src/editor/
├── extensions/            # 逻辑层：Tiptap Schema, Attributes & Commands
│   ├── blank.ts
│   ├── square.ts
│   ├── marker.ts
│   └── highlight.ts
├── nodes/                 # 视图层：Vue NodeViewRenderer (处理 UI 与点击交互)
│   ├── BlankNode.vue
│   ├── InsertSquareNode.vue
│   └── MarkerNode.vue
├── utils/                 # 工具层：数据洗牌与类型
│   ├── transformer.ts     # PortableText 与 Tiptap JSON 双向转换
│   └── types.ts           
├── index.ts               # 聚合导出所有 Extension
└── PtEditor.vue           # 核心容器：顶层调度、工具栏、弹窗、事件总线与数据提取

```