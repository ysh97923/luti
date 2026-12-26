# 段落序号（paragraphNumber）

内置工具，在普通正文段落左侧显示用户输入的编号，与首行对齐。编号是字符串，`1`、`05`、`[3]`、`A` 等均按输入原样保存；允许重复，不递增、不随删除或移动段落自动重排。这是每段一个编号，不按排版行数计算行号。

## 启用

```vue
<WeixueEditor v-model="content" :enabled-tools="['paragraphNumber']" />
```

`VirtualWeixueEditor` 使用相同配置。默认隐藏入口；移除 `enabledTools` 中的该项只隐藏按钮，已有编号仍然保存并回显。使用自定义 `toolbar` 插槽会替换内置工具栏。

## 使用

1. 将光标放入普通正文段落，点击“段落序号”。
2. 输入编号，可设置字号（8–72 px）、文字颜色、加粗、斜体和下划线。弹窗提供实时预览，“恢复默认”会恢复跟随正文字号、颜色和普通字形。
3. 点击确认保存编号和样式。空白输入不能确认，不会提供自动编号。
4. 再次打开时回填编号和样式，可修改或点击“移除编号”。取消和 Escape 不修改内容。

弹窗水平居中，顶部距视口约 12%；小高度窗口改为距顶 16px，内容可滚动。样式仅作用于编号，不改变正文格式。

每次只设置一个段落；跨段选区时按钮禁用。支持顶层正文和分栏正文；列表、表格、引用、标题、流程图及自由布局中的段落不开放设置入口。段落转成标题时仍保留已有编号元数据，转回正文后可再次编辑。

回车拆分段落时，原段落保留编号，新段落不重复继承。合并段落按编辑器现有行为保留合并后段落的属性。设置、修改、移除和拆分均支持撤销重做。

## 数据协议

编号保存在现有 Portable Text 文本块的可选字段中，不插入正文 span，也不创建新的 `_type`：

```json
{
  "_key": "paragraph-1",
  "_type": "block",
  "style": "normal",
  "paragraphNumber": "05",
  "paragraphNumberStyle": { "fontSize": 20, "color": "#2563eb", "bold": true },
  "children": [{ "_key": "span-1", "_type": "span", "text": "正文内容", "marks": [] }],
  "markDefs": []
}
```

`paragraphNumberStyle` 可选，字段为 `fontSize`、`color`（六位十六进制）、`bold`、`italic`、`underline`。未配置或恢复默认时不输出样式字段；旧文档的编号继续使用默认样式。移除编号后同时移除编号和样式字段。仅含编号的空段落仍会保存；既无编号又无正文的空文档仍输出 `[]`。旧文档无需迁移。

## 渲染与提取

- 编辑器、`WeixueRenderVue` 和 `WeixueRenderHtml` 均保留左侧编号及换行后的正文对齐。
- HTML 输出转义编号文本和属性值，编号的布局样式随 HTML 输出。
- `getEditorOriginContent` 只提取正文，编号不进入原文或字数统计。
- `components.types.block` / `options.types.block` 自定义渲染接管整个文本块时，业务方应自行处理 `paragraphNumber`。
- 编号与 `paragraphMarker` 段落锚点各自独立，不加入 `update:markers` 的锚点集合。

编辑器命令可通过 `getEditor()` 获取实例后调用：

```ts
editor.commands.setParagraphNumber('05') // 保留当前样式
editor.commands.setParagraphNumber('05', { fontSize: 20, color: '#2563eb', bold: true })
editor.commands.setParagraphNumber('05', null) // 恢复默认样式
editor.commands.unsetParagraphNumber()
```

命令作用于当前单个普通正文段落，不修改选区正文。
