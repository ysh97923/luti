# 题目高亮标记 (Question Highlight)

`questionHighlight` 用于给一段正文建立题目锚点。它是 Tiptap mark，不是 node。当前源码中该扩展作为基础插件始终加载，气泡菜单的“标记高亮”入口以扩展是否加载为准；`enabledTools` 中的 `questionHighlight` 控制顶部工具栏是否显示“标记高亮”按钮。

## 基本信息

| 项目 | 值 |
| --- | --- |
| Tiptap 名称 | `questionHighlight` |
| Portable Text `markDefs._type` | `questionHighlight` |
| 类型 | mark |
| 是否包含边缘输入 | 否，`inclusive: false` |
| 是否允许和其他 mark 共存 | 是，`excludes: ""` |
| HTML 识别 | `mark[data-highlight-id]` |
| 启用键（`enabledTools`） | `questionHighlight` |
| 入口 | `FormatBubbleMenu.vue`、`HighlightAction.vue` |

## 字段

| 字段 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `id` | `string \| null` | `null` | 高亮锚点唯一标识。 |

## Portable Text 协议

`questionHighlight` 作为复杂 mark 保存到当前文本块的 `markDefs`，span 的 `marks` 只保存引用 key。

```json
{
  "_type": "block",
  "_key": "block-key",
  "style": "normal",
  "children": [
    {
      "_type": "span",
      "_key": "span-key",
      "text": "需要关联题目的句子",
      "marks": ["qh-001"]
    }
  ],
  "markDefs": [
    {
      "_key": "qh-001",
      "_type": "questionHighlight"
    }
  ]
}
```

转换关系：

- 回显时：`markDefs._key` 映射为 Tiptap mark 的 `attrs.id`。
- 保存时：Tiptap mark 的 `attrs.id` 输出为 `markDefs._key`。

## 命令与交互

| 命令 | 参数 | 行为 |
| --- | --- | --- |
| `addQuestionHighlight(id)` | `string` | 给当前选区添加高亮。 |
| `removeQuestionHighlight(id)` | `string` | 移除指定高亮。 |

气泡菜单行为：

- 选中文本时显示高亮按钮。
- 如果选区已经有高亮，会阻止重复创建并提示先删除原锚点。
- 已命中的高亮会以“已标记”标签展示，可点击 `×` 删除。

## 渲染支持

默认渲染为：

- Vue 渲染器：`mark.toefl-highlight`，带 `data-highlight-id`。
- HTML 渲染器：同样输出 `mark.toefl-highlight` 和 `data-highlight-id`。

## 使用注意

- 同一选区目前不允许重复创建多个高亮锚点。
- 高亮可覆盖文本，也可以覆盖部分内联原子节点的范围；移除逻辑会遍历选区内节点 mark。
