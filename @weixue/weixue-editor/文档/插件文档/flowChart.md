# 流程图题组件（Flow Chart v2）

`flowChart` 是自由画布流程图题块。节点和连线均使用数组保存，节点数量不设业务上限；支持线性、分支、循环、文字分支和空白画布模板，也可以在创建后继续增加任意节点和连接关系。

| 项目 | 值 |
| --- | --- |
| Tiptap 名称 | `flowChart` |
| Portable Text `_type` | `flowChart` |
| 当前协议版本 | `2` |
| 工具开关 | `flowChart` |
| 工具栏组件 | `FlowChartAction.vue` |
| NodeView | `FlowChartNode.vue` |

旧版 `flowChartStep` 仍保留在 schema 中用于读取历史 Tiptap JSON；旧 Portable Text `steps` 数据加载时会自动迁移为 v2 节点和连线。

## 支持能力

- 图形：无边框文字、矩形、圆角矩形、菱形、椭圆、起止节点、连接点。
- 连线：直线、正交折线、贝塞尔曲线；无箭头、尾部箭头或双向箭头。
- 内容：多行文字、连线标签、节点内填空、连线填空。
- 答题：备选答案拖入、移动端点击答案后点击空格、直接输入、复核模式。
- 画布：节点拖动、复制、删除、持续扩展画布和无限新增节点。

## Portable Text 结构

```json
{
  "_type": "flowChart",
  "_key": "flow-chart-001",
  "version": 2,
  "canvas": { "width": 960, "height": 640 },
  "nodes": [
    {
      "_type": "flowChartNode",
      "_key": "node-001",
      "shape": "roundedRectangle",
      "bounds": { "x": 390, "y": 50, "width": 180, "height": 64 },
      "children": [
        { "_type": "span", "_key": "span-001", "text": "第一步", "marks": [] }
      ],
      "markDefs": [],
      "styles": { "textAlign": "center", "fontSize": 16, "fontWeight": 400 }
    }
  ],
  "edges": [],
  "answerBank": []
}
```

节点或连线标签中的流程图填空复用 `normalBlank` 语义，并可保存该题需要的交互信息：

```json
{
  "_type": "normalBlank",
  "_key": "blank-001",
  "id": "flow-blank-001",
  "presentation": "dotted",
  "minWidth": 96,
  "answer": "glucose",
  "acceptedAnswers": ["sugar"],
  "allowDrag": true,
  "allowInput": true
}
```

学生作答值不写回 Portable Text。Vue 渲染器通过 `flowChartResponses` 接收答案，并通过 `update:flowChartResponses` 输出新值。

```vue
<WeixueRenderVue
  :model-value="content"
  flow-chart-mode="answer"
  :flow-chart-responses="responses"
  @update:flow-chart-responses="responses = $event"
/>
```

`flowChartMode` 可取：

- `display`：只展示题目和空格。
- `answer`：允许拖入答案或直接输入。
- `review`：锁定输入并根据标准答案显示结果。

`WeixueRenderHtml` 支持同名 `flowChartMode` 和 `flowChartResponses` 选项。HTML 输出会带 `data-blank-id`、`data-flow-answer-value` 等属性，但纯函数不会注入脚本，宿主应用可据此绑定交互。

## 编辑行为

- 工具栏点击“流程图题”打开专用自由画布弹窗。
- 双击已有流程图块，或点击块上方“编辑流程图”，重新打开编辑弹窗。
- 连线操作先选中起点，点击“从当前节点连线”，再点击目标节点。
- 节点内容中的 `{{fb-xxx}}` 表示一个填空；界面的“插入空格”按钮会自动创建唯一 ID。
- 弹窗内不再提供“普通填空设置”面板：填空的答案、变体、解析、题号均不在流程图侧配置，删除填空直接在节点/连线内容编辑器中处理内容和空格。
- 保存流程图时整体提交一次 ProseMirror transaction，因此可通过主编辑器撤销。
- 复制粘贴整个流程图时，会重新生成图、节点、连线和填空标识，避免与原题冲突。

## 渲染与提取

Vue 与 HTML 渲染均采用 SVG 连线层和定位节点层。`getEditorOriginContent` 会先提取节点内容，再提取连线标签；流程图填空优先提取标准答案，没有标准答案时保留填空 ID。markers 提取会递归扫描节点和连线标签中的 `normalBlank`。
