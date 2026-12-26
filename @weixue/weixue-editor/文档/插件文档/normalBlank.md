# 普通填空（Normal Blank）

本文件同时说明普通填空的 Portable Text 协议和业务调用方接入方式。普通填空用于在正文光标处插入独立占位符，与下拉空 dropdownBlank、字符格填空 blank 是三种不同能力。

## 1. 数据边界与协议

普通填空现在有两种节点形态：

- 标准填空：插入独立的答题占位符，会出现在 `markers.normalBlanks` 中。
- 示例空：将已选中的正文替换为带边框的示例文字，用于标注示例，不作为答题空，也不会出现在 `markers.normalBlanks` 中。

标准填空有两部分数据：

| 数据 | 保存位置 | 说明 |
| --- | --- | --- |
| 正文 | Portable Text children | 只保存 _type 为 normalBlank 的节点和稳定 id |
| 题目配置 | 宿主业务数据 | 按普通填空 id 保存答案、解析和关联关系 |

标准填空节点协议：

    { "_type": "normalBlank", "id": "nb-3f9k2m1x" }

示例空节点协议：

    {
      "_type": "normalBlank",
      "id": "nb-8k1c7p2q",
      "variant": "example",
      "text": "原始示例文字"
    }

| 项目 | 值 |
| --- | --- |
| Tiptap 名称 | normalBlank |
| 节点类型 | inline atom |
| 工具栏键 | normalBlank |
| 标准填空显示文本 | 填空 id，如 `nb-3f9k2m1x` |
| 示例空显示文本 | text 字段中的原始文字 |

标准填空在编辑器、渲染和 HTML 输出中都直接显示自身 id，不再显示“填空 1 / 填空 2”这类文档顺序编号，因此移动或删除节点都不会影响其它填空的显示与关联。id 由 `normal-blank-` 前缀加 8 位随机码生成（插入时会跳过文档中已存在的 id），业务侧必须用 id 关联数据。

`variant: "example"` 时，`text` 必须保存被替换的原始文字。不要把示例空作为题目答题空配置，也不要依赖它参与标准填空的顺序编号。

## 2. 启用编辑器与事件

从 `WeixueEditor/index.js` 导入 `WeixueEditor`。如需 TypeScript 类型，可额外导入 `NormalBlankClickPayload`。在 `enabledTools` 中加入 `normalBlank` 后，工具栏显示“插入填空”。

`defaultTools` 与 `enabledTools` 会由组件合并去重（`resolveEditorTools`），默认保留的 bold、italic 等工具不需要在 `enabledTools` 中重复传入；只有显式传 `defaultTools: []` 才会去掉它们。完整枚举见 [`README.md`](./README.md) 的「工具枚举：defaultTools 与 enabledTools」。

宿主应监听：

- `update:markers`：读取 `markers.normalBlanks`，获取当前正文中的全部标准填空；示例空会被自动过滤。
- `click-node`：点击普通填空或示例空时，收到 `type` 为 `normalBlank` 且带有 `id` 的 payload。示例空还会携带 `variant: "example"` 和 `text`。

点击工具栏的“填空”可执行两种操作：

- “插入填空”：在当前光标处插入标准填空节点。
- “标记示例空”：仅在选中非空文本时可用，替换选中文本为示例空节点。

两种操作都会通过 `v-model` 输出新的 Portable Text。

示例接入：

```vue
<WeixueEditor
  ref="editorRef"
  v-model="article"
  :enabled-tools="['bold', 'italic', 'normalBlank']"
  @update:markers="handleMarkers"
  @click-node="handleNodeClick"
/>
```

```ts
function handleMarkers(markers: { normalBlanks?: Array<{ id: string }> }) {
  const ids = new Set((markers.normalBlanks || []).map((item) => item.id));
  // 仅为仍存在的标准填空保留外部配置
  normalBlankConfigs.value = Object.fromEntries(
    Object.entries(normalBlankConfigs.value).filter(([id]) => ids.has(id)),
  );
}

function handleNodeClick(payload: NormalBlankClickPayload) {
  if (payload.type !== 'normalBlank') return;
  if (payload.variant === 'example') return; // 示例空不打开答题配置
  selectNormalBlank(payload.id);
}
```

## 3. 外部配置和右侧表单联动

建议以普通填空 id 为键，在宿主页面维护 normalBlankConfigs 映射。单项配置可包含：

| 字段 | 含义 |
| --- | --- |
| linkedBlankId | 关联左侧填空 ID；没有关联时为空字符串 |
| answers | 可接受答案数组，保存时应去掉空字符串 |
| explanation | 可选解析说明 |

不要把 answers 或 explanation 写入正文 normalBlank 节点；它们属于题目配置。

收到标准填空的 `click-node` payload 后，以 `payload.id` 设置当前激活 ID，并从 `normalBlankConfigs` 读取该 ID 的配置草稿。示例空的点击事件应按宿主界面需求处理，通常不打开答题配置。没有配置时可创建默认草稿：

    linkedBlankId: 当前普通填空 ID
    answers: 包含一个空字符串的数组
    explanation: 空字符串

保存右侧表单时，只替换 normalBlankConfigs 中当前 ID 的映射项。点击正文中的某个填空（显示为它的 id）时，右侧由此切换到该 id 的配置表单，不影响其他填空。

## 4. 删除同步

键盘删除标准填空会更新 `v-model` 和 `markers`，但编辑器不会知道宿主的题目配置。宿主应在 `markers` 更新时清理已不在 `normalBlanks` 中的配置键。示例空不在 `markers.normalBlanks` 中，因此不应为它建立配置键。

删除示例空时，编辑器会将其恢复为 `text` 中的原始文字：可点击示例空右上角的“恢复文字”按钮，也可在其前后按 Backspace 或 Delete。删除标准填空则是正常移除该节点。

建议通过右侧“删除填空”按钮统一删除，执行顺序为：

1. 通过组件 ref 的 getEditor() 获取 Tiptap 编辑器实例。
2. 在 editor.state.doc 中按节点类型 normalBlank 和节点 id 找到位置。
3. 以 editor.chain().focus().deleteRange 删除该节点。
4. 从 normalBlankConfigs 删除同 ID 的外部配置，清空当前编辑状态。

QuestionEditor.vue 提供了普通填空和下拉空的完整宿主模拟实现。

## 5. 保存与回显

提交前调用 editorRef.value.flush()，确保正文的防抖更新已输出。接口数据至少包含：

    article：Portable Text 正文
    normalBlankConfigs：宿主维护的普通填空配置映射

加载题目时同时恢复这两份数据。编辑器只接收 article；normalBlankConfigs 由宿主右侧表单和答题端使用。

## 6. 与其他填空的区别

| 能力 | 正文存储 | 外部配置 |
| --- | --- | --- |
| normalBlank（标准填空） | 仅 ID | 答案、解析、关联关系由宿主维护 |
| normalBlank（示例空） | ID、variant: example、text | 不需要；仅用于正文展示 |
| dropdownBlank | 仅 ID | dropdownBlanks 通过组件 prop 传入 |
| blank | 原词和字符切片 | 通常不需要独立映射 |
