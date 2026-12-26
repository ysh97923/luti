# 字符填空组件 (Blank)

`blank` 用于把单词拆成字母级切片，支持“部分挖空”的题型，例如 `en___ronm___`。它是内联原子节点，编辑器内不可拆分，适合随正文排版。

## 基本信息

| 项目 | 值 |
| --- | --- |
| Tiptap 名称 | `blank` |
| Portable Text `_type` | `blank` |
| 节点类型 | inline node |
| 节点组 | `inline` |
| 是否原子节点 | 是，`atom: true` |
| 是否可拖拽 | 是 |
| HTML 识别 | `span[data-type="blank"]` |
| 启用键（`enabledTools`） | `blank` |
| 工具栏组件 | `BlankAction.vue` |
| NodeView | `BlankNode.vue` |

## 字段

| 字段 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `id` | `string \| null` | `null` | 填空节点唯一标识，用于答题端绑定。 |
| `mark` | `any[]` | `[]` | 字母级切片数据。每个切片通常包含字符值和是否挖空状态。 |
| `original` | `string` | `""` | 原词冗余字段，用于查看答案和还原文本。 |
| `status` | `idle \| uploading \| success \| error` | `idle` | 编辑器内部 UI 状态，保存为 Portable Text 时不会输出。 |

HTML 序列化时会写入：

| HTML 属性 | 来源 |
| --- | --- |
| `data-id` | `id` |
| `data-mark` | `JSON.stringify(mark)` |
| `data-original` | `original` |

## Portable Text 协议

字符填空作为标准文本块 `children` 内的内联对象保存。

```json
{
  "_key": "child-key",
  "_type": "blank",
  "id": "blank-001",
  "mark": [
    { "value": "e", "is_input": false },
    { "value": "n", "is_input": true }
  ],
  "original": "environment"
}
```

回显到 Tiptap 时会补充：

```json
{
  "type": "blank",
  "attrs": {
    "id": "blank-001",
    "mark": [],
    "original": "environment",
    "status": "success"
  }
}
```

## 命令

| 命令 | 参数 | 行为 |
| --- | --- | --- |
| `insertBlank(options)` | `{ id, mark, original }` | 在当前光标处插入字符填空。 |
| `updateBlank(options)` | `{ id, mark, original }` | 按 `id` 查找并更新已有填空。 |

示例：

```ts
editor.commands.insertBlank({
  id: "blank-001",
  original: "environment",
  mark: [
    { value: "e", is_input: false },
    { value: "n", is_input: true }
  ]
})
```

## 渲染支持

`WeixueRenderVue` 和 `WeixueRenderHtml` 都支持默认渲染：

- `mark` 为空时，显示 `original` 并带下划线。
- `mark` 有值时，按字符切片渲染；`is_input: true` 的切片显示为空位，其他切片显示提示字符。

如果业务端需要自定义展示，可通过渲染器的 `components.types.blank` 或 `options.types.blank` 覆盖。

## 使用注意

- `blank` 是原子节点，不适合在节点内部继续套 mark。需要对整段范围做标注时，应把 `contentOptionBlock` 等 mark 加到这个内联节点外层。
- 保存时不会输出 `status`，上传或编辑中的临时状态不进入协议。
- `mark` 字段目前没有强类型约束，业务侧生成时应保持统一结构，至少包含字符值和是否需要输入的信息。
