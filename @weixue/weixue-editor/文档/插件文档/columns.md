# 分栏组件 (Columns & Column)

`columns` 用于在正文中插入多栏布局，`column` 是其直接子节点。每个栏内部可以继续包含标准文本块、图片、表格等块级内容。

## 基本信息

| 项目 | `columns` | `column` |
| --- | --- | --- |
| Tiptap 名称 | `columns` | `column` |
| Portable Text `_type` | `columns` | `column` |
| 节点类型 | block node | block node |
| 内容模型 | `column+` | `block+` |
| 是否隔离 | 是，`isolating: true` | 是，`isolating: true` |
| HTML 识别 | `div[data-type="columns"]` | `div[data-type="column"]` |
| 启用键（`enabledTools`） | `columns`，可选，默认关闭 | 跟随 `columns` 结构加载 |
| 工具栏组件 | `ColumnsAction.vue` | 无独立按钮 |
| NodeView | `ColumnsNode.vue` | 无 |

注意：源码中 `Columns` 和 `Column` 作为基础结构扩展加载，避免 schema 缺失；工具栏按钮是否出现取决于合并后的工具列表（`defaultTools` + `enabledTools`）是否包含 `columns`。

## 字段

### columns

| 字段 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `_key` | `string \| null` | `null` | 分栏容器唯一 key，由 `PortableTextKeyExtension` 自动补充。 |
| `layout` | `number[]` | `[50, 50]` | 各栏宽度比例，例如 `[33, 33, 34]`。 |

### column

| 字段 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `verticalAlign` | `top \| middle \| bottom` | `top` | 单栏内容垂直对齐。HTML 中非 `top` 时写入 `data-valign`。 |

## Portable Text 协议

```json
{
  "_type": "columns",
  "_key": "columns-key",
  "styles": {
    "layout": [50, 50]
  },
  "layout": [50, 50],
  "columns": [
    {
      "_type": "column",
      "styles": {
        "verticalAlign": "top"
      },
      "verticalAlign": "top",
      "children": [
        {
          "_type": "block",
          "_key": "block-key",
          "style": "normal",
          "children": [
            { "_type": "span", "_key": "span-key", "text": "左栏内容", "marks": [] }
          ],
          "markDefs": []
        }
      ]
    }
  ]
}
```

说明：

- `styles.layout` 是推荐读取位置。
- 根节点 `layout` 和 `column.verticalAlign` 是向后兼容字段。
- `column.children` 是 Portable Text 数组，转换器通过 `portableTextToTiptap` 和 `tiptapToPortableText` 递归处理。

## 交互

- 工具栏按钮由 `ColumnsAction.vue` 提供。
- 垂直对齐通过气泡菜单的“顶部对齐/垂直居中/底部对齐”控制；当选区处于 `column` 内时会更新 `column.verticalAlign`。
- 栏宽保存在 `layout` 中，NodeView 负责编辑器内展示。

## 渲染支持

`WeixueRenderVue` 和 `WeixueRenderHtml` 都会把 `columns` 渲染为 flex 布局：

- `layout[index]` 控制每栏 `flex-basis`。
- `column.verticalAlign` 或 `column.styles.verticalAlign` 控制 `align-items`。
- 栏内容递归调用块级渲染逻辑。

## 使用注意

- 不要把 `column` 单独作为顶级块传输；它应始终作为 `columns.columns[]` 的子项。
- 改动 `columns` 转换时要同时验证编辑器回显和渲染器，因为它包含递归内容。
