# 段落锚点标记 (Paragraph Marker)

`paragraphMarker` 用于在正文中标记段落或位置，例如 `[A]`、`[B]`、`[C]`。它是内联原子节点，可拖拽，适合长篇文章和题库锚点绑定。

## 基本信息

| 项目 | 值 |
| --- | --- |
| Tiptap 名称 | `paragraphMarker` |
| Portable Text `_type` | `paragraphMarker` |
| 节点类型 | inline node |
| 节点组 | `inline` |
| 是否原子节点 | 是，`atom: true` |
| 是否可拖拽 | 是 |
| HTML 识别 | `span[data-type="paragraphMarker"]` |
| 启用键（`enabledTools`） | `paragraphMarker` |
| 工具栏组件 | `MarkerAction.vue` |
| NodeView | `MarkerNode.vue` |

## 字段

| 字段 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `id` | `string \| null` | `null` | 段落锚点编号或唯一标识。 |
| `status` | `string` | 无显式属性 | 回显时转换器会补 `success`，主要用于内部状态兼容。 |

## Portable Text 协议

```json
{
  "_key": "child-key",
  "_type": "paragraphMarker",
  "id": "A"
}
```

## 命令

| 命令 | 参数 | 行为 |
| --- | --- | --- |
| `insertParagraphMarker(id)` | `string` | 在当前光标处插入段落锚点。 |

示例：

```ts
editor.commands.insertParagraphMarker("A")
```

## 渲染支持

`WeixueRenderVue` 和 `WeixueRenderHtml` 默认渲染 `WXE-marker`，显示定位图标和 `id`。

## 使用注意

- `paragraphMarker` 是正文内的定位对象，不代表段落块本身。
- 如果要收集全部锚点，可监听编辑器组件的 `update:markers` 事件，当前编辑器会通过 `extractAllMarkers(editor)` 输出 markers。
