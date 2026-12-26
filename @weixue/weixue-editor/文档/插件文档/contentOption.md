# 内容选项标注 (Content Option Block)

`contentOptionBlock` 用于把一段正文切成可选择的内容组选项，并标记正确答案。它在 Tiptap 中是 mark，不是 block node。保存时会进入文本块的 `markDefs`，被标注的文本或内联原子节点通过 `marks` 引用该 markDef。

## 基本信息

| 项目 | 值 |
| --- | --- |
| Tiptap 名称 | `contentOptionBlock` |
| Portable Text `markDefs._type` | `contentOptionBlock` |
| 类型 | mark |
| 是否包含边缘输入 | 否，`inclusive: false` |
| 是否允许重叠 | 是，`excludes: ""` |
| 启用键（`enabledTools`） | `contentOptionBlock` |
| 工具栏组件 | `ContentOptionAction.vue` |
| 渲染辅助 | `extensions/types/contentOption.ts` |

## 业务含义

一个内容选项组包含：

- 被标注的文本范围。
- 一组候选项。
- 单选或多选模式。
- 按句子或按单词切片。
- 正确答案标记。
- 标注线、标签和选项态样式。

它适合“从文章内容中选择正确信息”“多句/多词选项标注”等题型。

## 字段

| 字段 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `_type` | `"contentOptionBlock"` | 固定值 | 协议类型。 |
| `_key` | `string` | 自动生成 | 内容组唯一 key，也是 span.marks 的引用 key。 |
| `name` | `string` | `"内容组"` | 内容组名称。 |
| `mode` | `single \| multiple` | `single` | 作答模式。 |
| `granularity` | `sentence \| word` | `sentence` | 自动切片粒度。 |
| `range_content` | `string` | `""` | 创建内容组时选区的标准化文本。 |
| `options` | `ContentOptionItem[]` | `[]` | 候选项。 |
| `styles` | `ContentOptionStyles` | 默认色板 | 标注线、标签、选项状态样式。 |
| `groups` | `ContentOptionBlockData[]` | 编辑器内部字段 | Tiptap mark 用于合并多个重叠内容组，保存时会拆回多个 markDef。 |

### ContentOptionItem

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `id` | `string` | 选项 ID，默认形如 `copt-001`。 |
| `text` | `string` | 选项文本。 |
| `is_right` | `boolean` | 是否为正确答案。 |
| `start` | `number` 可选 | 正确答案在 `range_content` 中的起始偏移。 |
| `end` | `number` 可选 | 正确答案在 `range_content` 中的结束偏移。 |

### ContentOptionStyles

```ts
interface ContentOptionStyles {
  variant?: string
  mark?: {
    backgroundColor?: string
    underlineColor?: string
    color?: string
    fontWeight?: number | string
  }
  tag?: {
    backgroundColor?: string
    borderColor?: string
    color?: string
  }
  option?: {
    normal?: {
      backgroundColor?: string
      borderColor?: string
      color?: string
    }
    right?: {
      backgroundColor?: string
      borderColor?: string
      color?: string
    }
  }
}
```

默认色板按创建顺序在 `blue`、`green`、`amber`、`rose` 中轮换。

## Portable Text 协议

```json
{
  "_type": "block",
  "_key": "block-key",
  "style": "normal",
  "children": [
    {
      "_type": "span",
      "_key": "span-key",
      "text": "The correct sentence is here.",
      "marks": ["copt-group-001"]
    }
  ],
  "markDefs": [
    {
      "_type": "contentOptionBlock",
      "_key": "copt-group-001",
      "name": "The correct sentence",
      "mode": "single",
      "granularity": "sentence",
      "range_content": "The correct sentence is here.",
      "options": [
        {
          "id": "copt-001",
          "text": "The correct sentence is here.",
          "is_right": true
        }
      ],
      "styles": {
        "variant": "blue",
        "mark": {
          "backgroundColor": "rgba(219, 234, 254, 0.5)",
          "underlineColor": "#60a5fa",
          "color": "inherit",
          "fontWeight": 600
        }
      }
    }
  ]
}
```

多个内容组选中同一段文本时，Tiptap 内部会把多个组放入同一个 mark 的 `groups`。保存时转换器会返回多个 markDef，并让 `span.marks` 分别引用对应 `_key`。

## 命令

| 命令 | 参数 | 行为 |
| --- | --- | --- |
| `addContentOptionBlock(options)` | `Partial<ContentOptionBlockData>` | 给当前非空选区创建内容组选项。 |
| `insertContentOptionBlock(options)` | `Partial<ContentOptionBlockData>` | 与 add 行为一致，保留给兼容调用。 |
| `updateContentOptionBlock(options)` | `Partial<ContentOptionBlockData> & { _key }` | 按 `_key` 更新已有内容组。 |
| `removeContentOptionBlock(_key)` | `string` | 移除指定内容组；若同一范围还有其他组，会保留其他组。 |

## 工具栏交互

创建：

1. 选中正文。
2. 点击“内容选项”按钮。
3. 弹窗自动读取选区文本并生成选项。
4. 选择“按句子/按单词”和“单选/多选”。
5. 标记正确答案后保存。

编辑：

- 光标位于已有内容组上且没有选中文本时，点击按钮会打开编辑弹窗。
- 可修改名称、粒度、模式、正确答案。
- 可删除当前内容组。

切片规则：

- `sentence` 使用中英文句末标点切句。
- `word` 使用英文单词、数字、连字符词和中文单字切分。
- 单选模式只保留第一个正确答案。

## 编辑器内展示

`contentOptionBlock` 通过 ProseMirror decoration 生成视觉层：

- `WXE-content-option-line`：被标注文本下划线。
- `WXE-content-option-tag`：内容组标签。
- `data-content-option-key`：主内容组 key。
- `data-content-option-keys`：重叠内容组 key 列表。
- `data-content-option-lines`：每条下划线 lane、是否正确、线宽等元数据。

重叠范围会自动分配 lane，正确答案区域使用更粗的线。

## 渲染支持

`WeixueRenderVue` 和 `WeixueRenderHtml` 都支持：

- 读取 `markDefs` 中的 `contentOptionBlock`。
- 计算内容组选区范围。
- 为重叠内容组分配 lane。
- 对正确答案片段加粗下划线。
- 给内联原子节点也套上内容组选项样式，例如 `latexFormula`。

纯 HTML 渲染器会输出 `WXE-render-content-option` 和相关 `data-*` 属性。交互态 hover、selected 样式需要业务端引入全局 CSS。

## 使用注意

- `contentOptionBlock` 是 mark，不应作为顶级 `_type` 块保存。
- `range_content` 是创建时的文本快照，用于选项和正确答案计算；后续如果正文被大幅改写，选项文本可能需要重新编辑。
- 可以覆盖文本和部分内联原子节点。目前用于计算文本范围的内联原子节点包括 `latexFormula`。
- 修改此插件时必须同时验证转换器、编辑器 decoration、Vue 渲染器和 HTML 渲染器。
