**富文本编辑器技术实现文档 (基于 Vue 3 + Tiptap + Portable Text)**

---

### 1. 项目背景与设计目标

本项目旨在构建一个现代化的、强类型的富文本编辑器。为了解决传统富文本编辑器中“HTML 标签嵌套混乱”以及“跨平台解析困难”的问题，本项目在架构上采用了**“UI 与 数据协议分离”**的设计思想：

- **前端交互层**：使用基于 ProseMirror 的无头编辑器 Tiptap，负责处理复杂的 DOM 事件、光标选区（Selection）以及气泡菜单交互。
- **底层数据协议**：采用 Sanity 开源的 **Portable Text** 规范。该规范通过强类型的 JSON 树和扁平化的行内样式（`markDefs`）管理数据，极大地提升了数据在移动端、Web 端及后端之间流转的稳定性。

### 2. 技术栈选型

- **核心框架**：Vue 3 (Composition API) + Vite
- **编辑器引擎**：`@tiptap/vue-3`, `@tiptap/starter-kit`, `@tiptap/extension-link`
- **交互 UI组件**：Tiptap 官方 `BubbleMenu` (基于 Tippy.js)
- **开发运行环境**：Docker + Node.js 20 Alpine (纯净容器化开发)

---

### 3. 核心架构设计：数据流向 (Data Flow)

整个编辑器的核心是一个**双向数据转换器 (Transformer)**。Tiptap 的内部状态与最终存入数据库的 Portable Text 协议互不干扰，通过在 Vue 组件生命周期中进行拦截转换来实现同步。

1. **加载阶段 (Load)**：从后端获取 `Portable Text JSON` -> 经过 `toTiptap()` 转换 -> 注入 Tiptap 引擎进行渲染。
2. **编辑阶段 (Edit)**：用户在 Tiptap 中操作，触发内部状态的 Operation 更新。
3. **保存阶段 (Save)**：监听 Tiptap 的 `onUpdate` 事件 -> 提取 `Tiptap JSON` -> 经过 `toPortableText()` 转换 -> 输出符合规范的数据提交后端。

---

### 4. 关键数据结构对比

为了深入理解转换逻辑，以下是两种数据结构的差异对比（以一段带有“超链接”的文本为例）：

**A. Tiptap 内部嵌套结构：**
样式和属性直接嵌套在对应的文本节点上。

```json
{
  "type": "paragraph",
  "content": [
    {
      "type": "text",
      "marks": [{ "type": "link", "attrs": { "href": "https://vuejs.org" } }],
      "text": "Vue 3"
    }
  ]
}
```

**B. Portable Text 规范结构：**
样式被提取到顶层的 `markDefs` 中，`span` 节点只保留轻量级的字符串引用（强类型分离）。

```json
{
  "_type": "block",
  "_key": "random_block_key",
  "style": "normal",
  "markDefs": [
    { "_key": "link_id_123", "_type": "link", "href": "https://vuejs.org" }
  ],
  "children": [
    {
      "_type": "span",
      "_key": "random_span_key",
      "text": "Vue 3",
      "marks": ["link_id_123"]
    }
  ]
}
```

---

### 5. 核心模块代码解析

#### 5.1 数据转换器模块 (`src/utils/portableTextTransformer.js`)

此模块负责上述两种数据结构的映射。

- **基础样式处理**：对于加粗 (`strong` -> `bold`)、斜体 (`em` -> `italic`) 等简单标记，直接进行字符串映射。
- **复杂标记处理 (如 Link)**：
- 在 `toPortableText` 中：遇到 Tiptap 的 `link`，生成一个全局唯一的 `_key`，将 URL 数据推入 `markDefs` 数组，并在当前 `span` 的 `marks` 中压入该 `_key`。
- 在 `toTiptap` 中：遍历 `span.marks`，如果遇到非基础样式，则去同级的 `markDefs` 数组中查表，还原出具体的 `href` 属性并重构为 Tiptap 对象。

#### 5.2 编辑器 Vue 组件 (`src/components/WeixueEditor.vue`)

负责视图层的呈现与事件绑定：

- **实例管理**：在 `onMounted` 钩子中初始化 `new Editor()`，并在 `onBeforeUnmount` 中调用 `destroy()` 防止内存泄漏。
- **气泡菜单 (BubbleMenu)**：绑定至 Tiptap 实例，利用 `editor.isActive('xxx')` 方法动态判断当前光标所在文本的样式，以实现菜单按钮的高亮状态同步。
- **状态同步**：通过 `onUpdate` 回调实时触发 `emit('update:modelValue', ptJson)`，实现类似 `v-model` 的双向绑定体验。

---

### 6. 环境构建与运行 (Docker 化部署)

为了保证团队开发环境的绝对一致性，本项目采用容器化运行模式，宿主机无需安装 Node.js 环境。

**启动步骤**：

1. 确保根目录包含 `docker-compose.yml` 及 `vite.config.js`（需配置 `host: '0.0.0.0'` 与 `usePolling: true`）。
2. 在项目根目录执行：

```bash
docker compose up -d

```

3. 访问 `http://localhost:5173` 进行调试。
4. 停止服务：`docker compose down`。

---

### 7. 功能扩展规范 (SOP)

未来如需为编辑器添加新功能（例如：高亮文本、下划线、提及 @ 等），请严格遵循以下三步开发规范：

1. **引入 Tiptap 扩展**：在 `WeixueEditor.vue` 中引入官方或自定义的 Tiptap Extension，并在 `extensions` 数组中注册。
2. **更新转换字典**：在 `portableTextTransformer.js` 中的 `toTiptap` 和 `toPortableText` 映射表里，添加新 `type` 的转换规则。若带有复杂属性，务必利用 `markDefs` 进行解耦存储。
3. **完善 UI 交互**：在 `<bubble-menu>` 或全局工具栏中添加对应按钮，绑定 `editor.chain().focus().xxx().run()` 命令。

---

### 8.安装

```bash
npm install weixue-editor --save -registry=https://packages.aliyun.com/6142f79698e38a1bd482f88a/npm/weixue_editor/
```

_文档更新日期：2026-03-01_
