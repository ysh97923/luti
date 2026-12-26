# 句子插入方块 (Insert Square)

`insertSquare` 用于托福阅读等“句子插入题”的插入位置标记。它是内联原子节点，通常渲染为黑色方块并显示位置编号。

## 基本信息

| 项目 | 值 |
| --- | --- |
| Tiptap 名称 | `insertSquare` |
| Portable Text `_type` | `insertSquare` |
| 节点类型 | inline node |
| 节点组 | `inline` |
| 是否原子节点 | 是，`atom: true` |
| HTML 识别 | `span[data-type="insertSquare"]` |
| 启用键（`enabledTools`） | `insertSquare` |
| 工具栏组件 | `InsertSquareAction.vue` |
| NodeView | `InsertSquareNode.vue` |

## 字段

| 字段 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `id` | `string \| null` | `null` | 插入点唯一标识或展示编号。 |
| `status` | `string` | 无显式属性 | 回显时转换器会补 `success`，主要用于内部状态兼容。 |

## Portable Text 协议

```json
{
  "_key": "child-key",
  "_type": "insertSquare",
  "id": "A"
}
```

## 命令

| 命令 | 参数 | 行为 |
| --- | --- | --- |
| `insertSquare(id)` | `string` | 在当前光标处插入方块。 |

示例：

```ts
editor.commands.insertSquare("A")
```

## 渲染支持

默认渲染为 `[■ A]` 形式：

- `WeixueRenderVue` 输出 `toefl-square-wrapper` 和 `square-icon`。
- `WeixueRenderHtml` 输出同名 class，便于答题端挂点击逻辑。

## 使用注意

- `id` 应由业务层保证唯一，通常和题目选项或插入位置绑定。
- 该节点只表达“位置”，不保存被插入句子的内容。
