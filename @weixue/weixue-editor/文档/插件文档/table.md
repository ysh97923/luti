# 表格组件 (Table)

表格基于 `@tiptap/extension-table` 系列扩展和 `prosemirror-tables` 定制，支持列宽、行高、单元格背景色、垂直对齐、合并/拆分单元格和表格键盘行为。

## 基本信息

| 项目 | 值 |
| --- | --- |
| Tiptap 名称 | `table`、`tableRow`、`tableCell`、`tableHeader` |
| Portable Text `_type` | `table`、`tableRow`、`tableCell` |
| 节点类型 | block node |
| 启用键（`enabledTools`） | `table`，可选，默认关闭 |
| 工具栏组件 | `TableAction.vue` |
| 悬浮层 | `TableOverlay.vue` |
| 自定义 TableView | `WXETableView` |
| 键盘扩展 | `WXETableKeyboard` |

`TableExtensions` 必须保持 `WXETable` 排在数组第一位，因为聚合层通过数组第一个扩展的 `name` 和 `enabledTools` 匹配。

## 字段

### table

| 字段 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `_key` | `string \| null` | `null` | 表格唯一 key。 |

### tableRow

| 字段 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `_key` | `string \| null` | `null` | 行唯一 key。 |
| `height` | `string \| null` | `null` | 行高，例如 `"162px"`。HTML 中写入 `style="height: ... !important"`。 |

### tableCell / tableHeader

| 字段 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `_key` | `string \| null` | `null` | 单元格唯一 key。 |
| `backgroundColor` | `string \| null` | `null` | 单元格背景色。 |
| `verticalAlign` | `top \| middle \| bottom \| null` | `null` | 单元格内容垂直对齐。 |
| `colwidth` | `number[] \| null` | `null` | 列宽数组，单位 px。 |
| `colspan` | `number` | `1` | 跨列数。 |
| `rowspan` | `number` | `1` | 跨行数。 |

## Portable Text 协议

```json
{
  "_type": "table",
  "_key": "table-key",
  "rows": [
    {
      "_type": "tableRow",
      "_key": "row-key",
      "styles": {
        "height": "120px"
      },
      "cells": [
        {
          "_type": "tableCell",
          "_key": "cell-key",
          "type": "header",
          "colspan": 1,
          "rowspan": 1,
          "styles": {
            "backgroundColor": "#f1f5f9",
            "verticalAlign": "middle",
            "colwidth": [160]
          },
          "content": [
            {
              "_type": "block",
              "_key": "block-key",
              "style": "normal",
              "children": [
                { "_type": "span", "_key": "span-key", "text": "表头", "marks": [] }
              ],
              "markDefs": []
            }
          ]
        }
      ]
    }
  ]
}
```

说明：

- 单元格内容是 Portable Text 块数组，转换器递归处理。
- `styles` 是推荐读取位置；旧字段 `height`、`backgroundColor`、`verticalAlign`、`colwidth` 仍可回显。
- `type: "header"` 对应 Tiptap `tableHeader`，其他值按普通 `tableCell` 处理。

## 交互与键盘行为

| 操作 | 行为 |
| --- | --- |
| `Tab` | 跳到下一个单元格；最后一格会追加新行。 |
| `Shift-Tab` | 跳到上一个单元格。 |
| `Enter` | 在单元格内插入 `hardBreak`，不跳出表格。 |
| `Backspace` | 光标在单元格开头时阻止误删整个表格。 |
| 合并单元格 | 气泡菜单在表格内显示合并按钮。 |
| 拆分单元格 | 气泡菜单在表格内显示拆分按钮。 |
| 背景色 | 气泡菜单颜色面板在单元格选区内会调用 `setCellAttribute("backgroundColor", color)`。 |
| 垂直对齐 | 气泡菜单对齐面板在单元格选区内会调用 `setCellAttribute("verticalAlign", align)`。 |

## DOM 与样式

- 外层 wrapper class：`WXE-table-wrapper`。
- 表格 class：`WXE-table`。
- widget 容器 class：`WXE-table-widgets`。
- 列宽通过 ProseMirror table 的 `colgroup` 和 `colwidth` 维护。

## 渲染支持

`WeixueRenderVue` 和 `WeixueRenderHtml` 都支持默认表格渲染：

- `tableHeader` 输出为 `th`，普通单元格输出为 `td`。
- 应用 `backgroundColor`、`verticalAlign`、`height`、`colwidth`。
- 单元格内容递归渲染。

## 使用注意

- 表格转换逻辑当前在 `utils/transformer.ts` 中处理递归内容，不在 `extensions/types/table.ts` 注册转换器。
- 修改表格字段时要同步检查编辑器、Vue 渲染器和 HTML 渲染器。
