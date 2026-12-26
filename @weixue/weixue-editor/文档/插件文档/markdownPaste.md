# Markdown 粘贴兼容 (Markdown Paste)

`MarkdownPaste` 是编辑器的粘贴兼容扩展。它会在用户粘贴纯文本时判断内容是否像 Markdown，如果命中则把文本转换为项目的 Portable Text 协议，再插入为 Tiptap JSON。

## 基本信息

| 项目 | 值 |
| --- | --- |
| Tiptap 名称 | `markdownPaste` |
| 类型 | Extension |
| 是否默认加载 | 是 |
| 配置来源 | 合并后的工具列表（`defaultTools` + `enabledTools`） |
| 解析工具 | `utils/markdownParser.ts`、`utils/feishuMarkdownParser.ts` |
| 公开导出 | `parseMarkdownLikeTextToPortableText`、`parseMarkdownLikeTextToTiptap`、`shouldParseAsMarkdownLikeText`、`parseFeishuMarkdownToPortableText`、`parseFeishuMarkdownToTiptap`、`shouldParseAsFeishuMarkdown` |

## 工作流程

1. 监听 ProseMirror `handlePaste`。
2. 如果剪贴板包含图片文件，交给图片上传插件处理。
3. 读取 `text/plain`，同时保留 `text/html` 作为飞书 HTML 粘贴兜底。
4. 优先调用 `shouldParseAsFeishuMarkdown(text)` 判断是否为飞书 Markdown 导出格式。
5. 飞书内容调用 `parseFeishuMarkdownToTiptap(text, options)`；普通 Markdown 调用 `parseMarkdownLikeTextToTiptap(text, options)`。
6. 用 `insertContentAt` 替换当前选区。

## 工具枚举对解析的影响

只要合并后的工具列表（`defaultTools` + `enabledTools`）包含对应工具键，粘贴解析就会启用：

| 工具键 | 影响 |
| --- | --- |
| `latexFormula` | 允许把 `$...$`、`$$...$$`、`\\(...\\)`、`\\[...\\]` 解析为 `latexFormula`。未启用时保留原始文本。 |
| `image` | 允许把 `![alt](url)` 解析为 `image`。`image` 属于 `defaultTools`，默认启用；被显式移除后保留原始文本。 |
| `table` | 允许解析 Markdown 管道表格、飞书 `|-|-|` 表格和 HTML `<table>`。未启用时按普通段落处理。 |

## 支持语法

| 语法 | 输出 |
| --- | --- |
| `#` 到 `######` | `block.style = h1` 到 `h6` |
| `>` | `block.style = blockquote` |
| `-`、`+`、`*` | `bulletList` |
| `1.`、`1)` | `orderedList` |
| `---`、`***`、`___` | `horizontalRule` |
| 管道表格 | `table` |
| `![caption](url)` | `image` |
| `[text](url "title")` | `link` markDef |
| `**text**`、`__text__` | `strong` |
| `*text*`、`_text_` | `em` |
| `~~text~~` | `strike` |
| `` `code` `` | `code` |
| 代码围栏 | 多个普通 block，span 带 `code` mark |
| `$...$`、`\\(...\\)` | 行内 `latexFormula` |
| `$$...$$`、`\\[...\\]` | 独立 `latexFormula` |

## 飞书 Markdown 兼容

飞书 Markdown 导出中可能混入类 HTML 标签，解析器会映射到已有协议结构，不新增持久化 `_type`：

| 飞书格式 | 输出 |
| --- | --- |
| `<title>标题</title>` | `block.style = h1` |
| `<grid><column width-ratio="...">...</column></grid>` | `columns` / `column` |
| `<table>...</table>` | `table`，保留 `rowspan`、`colspan` |
| `|-|-|` 表格分隔行 | `table` |
| `<br/>` | 单元格或段落换行 |
| `<sheet sheet-id="..." token="..."></sheet>` | 普通文本占位块，保留 `sheet-id` 和 `token` |

## 公开工具函数

```ts
import {
  parseMarkdownLikeTextToPortableText,
  parseMarkdownLikeTextToTiptap,
  shouldParseAsMarkdownLikeText,
  parseFeishuMarkdownToPortableText,
  parseFeishuMarkdownToTiptap,
  shouldParseAsFeishuMarkdown
} from "WeixueEditor/index.js"
```

```ts
const text = "# 标题\n\n这是一段 **加粗** 文本。"

if (shouldParseAsMarkdownLikeText(text)) {
  const portableText = parseMarkdownLikeTextToPortableText(text, {
    enableLatexFormula: true,
    enableImages: true,
    enableTables: true
  })
}
```

## 使用注意

- 该扩展主要处理 `text/plain`；仅当 `text/html` 命中飞书兼容格式时接管解析。
- 飞书粘贴会优先处理 `text/plain`，当 `text/plain` 不命中且 `text/html` 命中飞书特征时，会使用 HTML 兜底解析。
- 代码围栏目前不会生成独立 `codeBlock`，而是生成普通文本块并给 span 加 `code` mark。
- Markdown 表格只支持扁平表格，不支持单元格合并。
- 图片 Markdown 只保存远程 URL，不触发上传。
