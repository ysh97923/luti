# 词汇整词填空组件 (Word Blank)

`wordBlank` 用于整词挖空。它和 `blank` 的区别是：`blank` 支持字母级局部挖空，`wordBlank` 会把整个词作为一个不可拆分的输入位置。

## 基本信息

| 项目 | 值 |
| --- | --- |
| Tiptap 名称 | `wordBlank` |
| Portable Text `_type` | `wordBlank` |
| 节点类型 | inline node |
| 节点组 | `inline` |
| 是否原子节点 | 是，`atom: true` |
| 是否可拖拽 | 是 |
| HTML 识别 | `span[data-type="word-blank"]` |
| 启用键（`enabledTools`） | `wordBlank` |
| 工具栏组件 | `WordBlankAction.vue` |
| NodeView | `WordBlankNode.vue` |

## 字段

| 字段 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `id` | `string \| null` | `null` | 词汇填空节点唯一标识，用于答题端绑定。 |
| `original` | `string` | `""` | 教研设置的原词，用于查看答案或还原文本。 |

HTML 序列化时会写入 `data-id` 和 `data-original`。

## Portable Text 协议

`wordBlank` 保存在标准文本块 `children` 内。

```json
{
  "_key": "child-key",
  "_type": "wordBlank",
  "id": "wb-001",
  "original": "environment"
}
```

## 命令

| 命令 | 参数 | 行为 |
| --- | --- | --- |
| `insertWordBlank(options)` | `{ id, original }` | 在当前光标处插入整词填空。 |
| `updateWordBlank(options)` | `{ id, original }` | 按 `id` 查找并更新已有整词填空。 |

示例：

```ts
editor.commands.insertWordBlank({
  id: "wb-001",
  original: "environment"
})
```

## 渲染支持

`WeixueRenderVue` 和 `WeixueRenderHtml` 默认把 `wordBlank` 渲染为带方括号和下划线的内联占位。展示文本优先使用 `original`，没有原词时回退到 `id`。

## 使用注意

- 适合“整词填空”“造句题关键词挖空”等场景。
- 如果需要局部隐藏字符，应使用 `blank`。
- 作为原子节点，它可以被 `contentOptionBlock` 这类范围 mark 覆盖，但节点内部不能再拆成多个文本片段。
