# 文本与排版样式 (Text & Block Styles)

本文档说明编辑器内基础文本 mark、复杂 mark、块级样式和列表等标准能力。它们主要由 Tiptap `StarterKit`、`Underline`、`TextStyle`、`Color`、`Highlight`、`Link`、`TextAlign` 和自定义 `VerticalAlign` 扩展提供。

## 启用方式

工具栏工具拆成 `defaultTools`（默认保留）和 `enabledTools`（其余可选）两份，完整枚举和合并规则见 [`README.md`](./README.md) 的「工具枚举：defaultTools 与 enabledTools」。

| 工具键 | 功能 | 归类 |
| --- | --- | --- |
| `bold` | 加粗 | `defaultTools`，默认保留 |
| `italic` | 斜体 | `defaultTools`，默认保留 |
| `underline` | 下划线 | `enabledTools`，按需开启 |
| `bulletList` | 无序列表按钮 | `enabledTools`，按需开启 |
| `orderedList` | 有序列表按钮 | `enabledTools`，按需开启 |
| `questionHighlight` | 题目高亮按钮 | `enabledTools`，按需开启 |
| `strike` | 删除线 | 无工具栏入口，底层 mark 始终可用 |
| `code` | 行内代码和代码块能力 | 无工具栏入口，底层能力始终可用 |

`bulletList`、`orderedList`、`strike`、`code` 等即使没有开启工具栏入口，底层节点和 mark 也始终随 schema 加载，转换和回显不受影响。

气泡菜单始终提供标题、对齐、颜色、背景色、加粗、斜体、下划线等编辑入口；部分入口的底层命令是否可用取决于扩展是否加载。

## 标准 span

```json
{
  "_type": "span",
  "_key": "span-key",
  "text": "文本内容",
  "marks": ["strong", "color:#ef4444"],
  "styles": {
    "color": "#ef4444"
  }
}
```

## 简单装饰 mark

简单装饰符直接写入 `span.marks`。

| Tiptap mark | Portable Text mark | HTML 渲染 |
| --- | --- | --- |
| `bold` | `strong` | `<strong>` |
| `italic` | `em` | `<em>` |
| `underline` | `underline` | `<u>` |
| `strike` | `strike` | `<s>` |
| `code` | `code` | `<code>` |

## 颜色、背景色和垂直对齐

这些样式会同时写入 `span.styles` 和 `span.marks`，便于旧渲染器兼容。

| 样式 | `span.styles` | `span.marks` 前缀 | Tiptap 来源 |
| --- | --- | --- | --- |
| 文字颜色 | `color` | `color:` | `textStyle.color` |
| 背景色 | `backgroundColor` | `bg:` | `highlight.color` |
| 垂直对齐 | `verticalAlign` | `valign:` | `textStyle.verticalAlign` |

示例：

```json
{
  "_type": "span",
  "_key": "span-key",
  "text": "红字黄底",
  "marks": ["strong", "color:#ef4444", "bg:#fef3c7"],
  "styles": {
    "color": "#ef4444",
    "backgroundColor": "#fef3c7"
  }
}
```

## 链接 mark

链接属于复杂 mark，保存在 `markDefs`，span 的 `marks` 保存引用 key。

```json
{
  "_type": "block",
  "_key": "block-key",
  "style": "normal",
  "children": [
    {
      "_type": "span",
      "_key": "span-key",
      "text": "官网",
      "marks": ["link-001"]
    }
  ],
  "markDefs": [
    {
      "_key": "link-001",
      "_type": "link",
      "href": "https://example.com",
      "title": "",
      "blank": true
    }
  ]
}
```

`blank: false` 时渲染器不会输出 `target="_blank"`。

## 内容选项和题目高亮 mark

以下复杂 mark 也通过 `markDefs` 引用：

| `markDefs._type` | 文档 |
| --- | --- |
| `questionHighlight` | `highlight.md` |
| `contentOptionBlock` | `contentOption.md` |

## 块级样式

标准文字块使用 `_type: "block"`，通过 `style` 区分段落、标题和引用。

| Portable Text `style` | Tiptap node | HTML 渲染 |
| --- | --- | --- |
| `normal` | `paragraph` | `div.WXE-block-normal` |
| `h1` 到 `h6` | `heading` | `div.WXE-block-h1` 到 `div.WXE-block-h6` |
| `blockquote` | `blockquote` | `div.WXE-block-blockquote` |

示例：

```json
{
  "_type": "block",
  "_key": "block-key",
  "style": "h2",
  "styles": {
    "textAlign": "center"
  },
  "children": [
    { "_type": "span", "_key": "span-key", "text": "标题", "marks": [] }
  ],
  "markDefs": []
}
```

## 水平对齐

`TextAlign` 支持 `paragraph`、`heading`、`blockquote`。

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `styles.textAlign` | `left \| center \| right \| justify` | 块级水平对齐。 |

## 列表和分割线

转换器当前支持以下顶级块：

```json
{
  "_type": "bulletList",
  "_key": "list-key",
  "children": [
    {
      "_type": "listItem",
      "_key": "item-key",
      "children": [
        {
          "_type": "block",
          "_key": "block-key",
          "style": "normal",
          "children": [
            { "_type": "span", "_key": "span-key", "text": "列表项", "marks": [] }
          ],
          "markDefs": []
        }
      ]
    }
  ]
}
```

| `_type` | 说明 |
| --- | --- |
| `bulletList` | 无序列表。 |
| `orderedList` | 有序列表。 |
| `listItem` | 列表项。 |
| `horizontalRule` | 水平分割线。 |

## 空内容规则

- 保存空文档时输出 `[]`。
- 加载 `[]` 或非数组时转换为 Tiptap 标准空段落。
- 空 block 会补一个空 span，以保持块结构和编辑器高度。

## 使用注意

- 不要把 Tiptap 内部 JSON 当作最终持久化数据；对外只使用 Portable Text 风格数组。
- 复杂 mark 应进入 `markDefs`，不要直接把复杂对象塞到 `span.marks`。
- 修改基础转换器时要保留未知节点兜底，避免粘贴内容或旧数据静默丢失。
