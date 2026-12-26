# LaTeX 公式组件 (Latex Formula)

`latexFormula` 用于插入数学、物理、化学等公式。它是内联原子节点，支持行内显示和独立显示，并提供公式编辑弹窗、模板、符号面板、虚拟键盘、MathLive 输入和 KaTeX 渲染。

## 基本信息

| 项目 | 值 |
| --- | --- |
| Tiptap 名称 | `latexFormula` |
| Portable Text `_type` | `latexFormula` |
| 节点类型 | inline node |
| 节点组 | `inline` |
| 是否原子节点 | 是，`atom: true` |
| 是否可选择 | 是 |
| 是否可拖拽 | 是 |
| HTML 识别 | `span[data-type="latexFormula"]` |
| 启用键（`enabledTools`） | `latexFormula` |
| 工具栏组件 | `LatexFormulaAction.vue` |
| NodeView | `LatexFormulaNode.vue` |
| 弹窗 | `toolbar/formula/LatexFormulaDialog.vue` |

## 字段

| 字段 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `_key` | `string \| null` | `null` | 公式唯一 key。插入时由 action 生成，缺失时也会被全局 key 扩展补充。 |
| `latex` | `string` | `""` | LaTeX 源码。 |
| `displayMode` | `inline \| block` | `inline` | 行内或独立显示。 |
| `subject` | `math \| physics \| chem` | `math` | 学科分类，用于模板和符号面板。 |
| `title` | `string` | `""` | 公式标题或模板名称。 |
| `source` | `manual \| template \| markdown \| ocr \| ai` | `manual` | 公式来源。 |
| `styles` | `Record<string, any>` | `{}` | 预留样式字段，例如字号、颜色、对齐。 |

HTML 序列化会写入 `data-key`、`data-latex`、`data-display-mode`、`data-subject`、`data-title`、`data-source` 和 `data-styles`。

## Portable Text 协议

公式作为文本块 `children` 内的内联对象保存。

```json
{
  "_key": "formula-key",
  "_type": "latexFormula",
  "latex": "\\frac{a}{b}",
  "displayMode": "inline",
  "subject": "math",
  "title": "分式",
  "source": "manual",
  "styles": {}
}
```

说明：

- 当前 `toPortableText` 输出不显式写 `_key`，但父级转换器会给内联对象补 `_key`。
- Markdown 粘贴生成的公式会使用 `source: "markdown"`。

## 命令

| 命令 | 参数 | 行为 |
| --- | --- | --- |
| `insertLatexFormula(attrs)` | `LatexFormulaAttrs` | 在当前光标处插入公式。 |

工具栏 action 还支持编辑已有公式：

- 如果当前选中的是 `latexFormula` 节点，打开弹窗时会读取节点 attrs。
- 确认后调用 `updateAttributes("latexFormula", nextAttrs)` 更新原节点。
- 如果不是公式节点，则在保存的选区位置插入新公式。

## 公式编辑弹窗

当前弹窗支持：

- LaTeX 源码输入。
- 实时预览。
- MathLive `math-field` 预览模式。
- 行内/独立显示切换。
- 模板搜索和学科切换。
- 数学年级层级筛选。
- 常用结构快捷按钮：分式、根号、上下标、求和、换行、矩阵。
- 矩阵行列选择。
- 虚拟键盘：数字、符号、字母、希腊字母。
- 撤销/重做、剪切/复制/粘贴。

## Markdown 粘贴支持

当合并后的工具列表包含 `latexFormula` 时（即把 `latexFormula` 传入 `enabledTools`），Markdown 粘贴会识别：

| 语法 | displayMode |
| --- | --- |
| `$...$` | `inline` |
| `\\(...\\)` | `inline` |
| `$$...$$` | `block` |
| `\\[...\\]` | `block` |

## 渲染支持

| 渲染器 | 行为 |
| --- | --- |
| `WeixueRenderVue` | 使用 `renderLatexHtml` 输出 KaTeX HTML，容器 class 为 `WXE-latex-formula` 和 `WXE-latex-formula-inline/block`。 |
| `WeixueRenderHtml` | 使用 `renderLatexFallbackHtml` 输出 HTML 字符串。 |

如果公式位于 `contentOptionBlock` 标注范围内，渲染器会把公式文本视为 `latex || title`，参与范围和正确答案计算。

## 独立导出与外层项目调用

除了在编辑器工具栏中作为插件内置使用，该公式弹窗组件已被公开导出，支持在外层项目中单独引入和调用，支持公式输入显示与保存。

### 导出项

```ts
import {
  LatexFormulaDialog,
  openLatexFormulaDialog,
  type LatexFormulaAttrs,
  type OpenLatexFormulaDialogOptions,
} from "@weixue/weixue-editor";
```

### 1. 组件方式调用 (`<LatexFormulaDialog>`)

支持通过 `v-model` 绑定 LaTeX 字符串或属性对象，支持 `v-model:visible` 控制显示隐藏，支持输入显示与保存：

```vue
<template>
  <button @click="visible = true">打开公式编辑器</button>

  <LatexFormulaDialog
    v-model:visible="visible"
    v-model="latex"
    @confirm="handleConfirm"
  />
</template>

<script setup lang="ts">
import { ref } from "vue";
import { LatexFormulaDialog, type LatexFormulaAttrs } from "@weixue/weixue-editor";

const visible = ref(false);
// 支持传入初始 LaTeX 字符串用于显示
const latex = ref("\\frac{a}{b}");

const handleConfirm = (data: LatexFormulaAttrs) => {
  console.log("保存的公式属性：", data);
  // data.latex 为标准化后的 LaTeX 字符串
};
</script>
```

#### 组件 Props

| 属性 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `visible` / `v-model:visible` | `boolean` | `true` | 控制弹窗显示或隐藏。每次变为 `true` 时自动同步并展示当前传入的公式。 |
| `modelValue` / `v-model` | `string \| Partial<LatexFormulaAttrs>` | `undefined` | 绑定的公式值。支持字符串或属性对象，保存时自动更新。 |
| `initialValue` | `Partial<LatexFormulaAttrs> \| string` | `{}` | 兼容原有传入方式，支持公式初始值对象或字符串。 |
| `latex` / `v-model:latex` | `string` | `undefined` | 单独指定的 LaTeX 字符串。 |
| `displayMode` | `"inline" \| "block"` | `"inline"` | 行内公式或独立公式。 |
| `subject` | `"math" \| "physics" \| "chem"` | `"math"` | 初始学科模式（数学、物理、化学）。 |
| `dialogTitle` | `string` | `"LaTeX"` | 弹窗顶部主标题。 |
| `dialogSubtitle` | `string` | `"多学科公式编辑 \| 威学一百"` | 弹窗顶部副标题。 |
| `teleportTo` | `string \| false \| null` | `"body"` | 挂载 DOM 容器，传 `false` 则不传送。 |
| `closeOnClickOverlay` | `boolean` | `false` | 点击遮罩层是否关闭弹窗。 |
| `allowEmpty` | `boolean` | `false` | 是否允许保存空内容。 |

#### 组件 Emits

| 事件 | 参数 | 说明 |
| --- | --- | --- |
| `confirm` | `(value: LatexFormulaAttrs)` | 点击“确定”时触发，返回保存的公式对象。 |
| `save` | `(value: LatexFormulaAttrs)` | 点击“确定”时触发（别名事件）。 |
| `cancel` | `()` | 点击“取消”或关闭时触发。 |
| `update:visible` | `(visible: boolean)` | 弹窗关闭时触发（返回 `false`）。 |
| `update:modelValue` | `(value: string \| LatexFormulaAttrs)` | 确认保存时触发，类型与传入的 `modelValue` 保持一致。 |
| `update:latex` | `(latex: string)` | 确认保存时更新 LaTeX 字符串。 |

---

### 2. 函数式/命令式调用 (`openLatexFormulaDialog`)

无需在模板中放置弹窗标签，可在任意事件处理函数中直接以 Promise 方式唤起弹窗：

```ts
import { openLatexFormulaDialog } from "@weixue/weixue-editor";

async function editFormula() {
  const result = await openLatexFormulaDialog({
    latex: "\\sqrt{x^2 + y^2}",
    displayMode: "inline",
  });

  if (result) {
    console.log("用户点击确定保存：", result.latex);
    // 保存至当前表单或后端接口
  } else {
    console.log("用户取消了编辑");
  }
}
```

---

## 使用注意

- 公式节点是 inline node；`displayMode: "block"` 只影响视觉表现，不改变 Tiptap schema。
- KaTeX/MathLive 依赖已在 package 中声明，构建库时需确保它们被正确打包或外部应用可解析。
- 需要新增学科模板时，应优先维护 `src/WeixueEditor/formula/formulaData.ts`，不要把模板写死在弹窗逻辑里。
