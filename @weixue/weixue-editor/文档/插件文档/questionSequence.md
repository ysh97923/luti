# 插入题序（Question Sequence）

`questionSequence` 用于在正文中插入由题目设置驱动的题序显示。工具栏按钮悬浮或获得焦点后，会显示三种当前暂定的题序类型：区间题序、单题题序、段落单题题序。

题序的显示值只来自宿主传入的外部题目数据，正文 Portable Text 只保存题序节点的类型和变体，不保存具体数字。

## 1. 基本信息

| 项目 | 值 |
| --- | --- |
| Tiptap 名称 | `questionSequence` |
| Portable Text `_type` | `questionSequence` |
| 节点类型 | inline atom |
| 工具栏键 | `questionSequence` |
| 工具栏名称 | 插入题序 |
| 外部组件 prop | `questionSequence` |
| HTML 渲染选项 | `questionSequence` |

当前变体字段为暂定协议，调用方应通过本文档中的语义使用，不要依赖界面文案以外的内部实现细节。

## 2. 外部题序源

编辑器和渲染器接收同一个题序源对象。段落单题题序使用独立的 `paragraph_question`，不再绑定 `question_start`：

```ts
import type { QuestionSequenceSource } from "WeixueEditor/index.js"

const questionSequence: QuestionSequenceSource = {
  question_start: "1",
  question_end: "5",
  paragraph_question: "3",
}
```

字段说明：

| 字段 | 类型 | 用途 |
| --- | --- | --- |
| `question_start` | `string \| number \| null` | 单题题序和区间题序的起始题序。 |
| `question_end` | `string \| number \| null` | 区间题序的第二个题序。 |
| `paragraph_question` | `string \| number \| null` | 段落单题题序使用的题序。 |

显示前会保留数字字符并移除其他字符。建议宿主表单直接维护数字字符串或数字，并在外部数据变化时保持对象响应式。

## 3. Portable Text 协议

正文节点只保存变体，不保存 `question_start`、`question_end` 或 `paragraph_question`：

```json
{
  "_key": "question-sequence-001",
  "_type": "questionSequence",
  "variant": "range"
}
```

当前暂定的 `variant` 值如下：

| `variant` | 语义 | 显示值 |
| --- | --- | --- |
| `range` | 区间题序 | `question_start-question_end`，显示两个题序框 |
| `single` | 单题题序 | `question_start`，显示一个题序框 |
| `paragraphSingle` | 段落单题题序 | `paragraph_question`，显示一个题序框 |

以下内容不应写入题序节点：

- `question_start`、`question_end` 的实际值；
- `paragraph_question` 的实际值；
- 题序所属题目的答案或解析；
- 依赖编辑器内部 Tiptap JSON 的属性作为业务数据。

题序不会进入 `update:markers` 的 `normalBlanks` 或其他标记数组。它只是正文中的显示节点，不提供题序点击配置事件。

## 4. 编辑器接入

在 `enabledTools` 中加入 `questionSequence` 后，工具栏显示“插入题序”。组件内部会把它与 `defaultTools` 合并去重（`resolveEditorTools`），默认保留的 bold、italic、image、fullscreen 不需要重复传入。

```vue
<script setup lang="ts">
import { ref } from "vue"

const article = ref([])
const questionSequence = ref({
  question_start: "1",
  question_end: "5",
  paragraph_question: "3",
})
</script>

<template>
  <WeixueEditor
    v-model="article"
    :enabled-tools="['questionSequence']"
    :question-sequence="questionSequence"
  />
</template>
```

操作流程：

1. 将光标放到正文位置。
2. 悬浮或聚焦“插入题序”按钮。
3. 选择区间题序、单题题序或段落单题题序。
4. 编辑器通过 `update:modelValue` 输出只含题序节点的 Portable Text。

也可以通过编辑器 ref 直接调用命令：

```ts
const editor = editorRef.value?.getEditor?.()
editor?.chain().focus().insertQuestionSequence("single").run()
```

外部修改 `questionSequence` 后，正文中已经插入的题序会立即使用新值显示；不需要修改 `article`。

### 数量限制

默认情况下，“区间题序”和“单题题序”只能选择其中一种，选定后最多插入一个；“段落单题题序”独立计算，最多插入一个。可通过 `questionSequenceLimit` 分别调整三种题序的数量：

```vue
<WeixueEditor
  v-model="article"
  :enabled-tools="['questionSequence']"
  :question-sequence="questionSequence"
  :question-sequence-limit="{
    range: 2,
    single: 3,
    paragraphSingle: 4,
  }"
/>
```

使用默认配置或对象配置时，“区间题序”和“单题题序”互斥：首次插入哪一种，后续只能继续插入该类型，直至达到对应上限；“段落单题题序”不参与互斥。对象中未提供的字段默认上限为 `1`。

每项传入 `null` 或负数表示不限数量，传入 `0` 表示禁止插入。为兼容旧调用，`questionSequenceLimit` 直接传数字或 `null` 时仍表示三种题序共用一个总额度。

数量限制只阻止新增，不会删除或修改 `modelValue` 中已有的题序节点。若已有数据同时包含区间题序和单题题序，会保留原数据并阻止继续新增这两类题序。通过 `getEditor()` 直接调用 `insertQuestionSequence` 时也会执行相同限制。

组件 ref 另外提供：

```ts
editorRef.value?.hasQuestionSequence?.()       // 是否已有题序
editorRef.value?.canInsertQuestionSequence?.() // 是否还有任一类型可插入
editorRef.value?.canInsertQuestionSequence?.("range") // 是否还能插入区间题序
```

## 5. VirtualWeixueEditor

`VirtualWeixueEditor` 使用相同的 prop 和数据协议：

```vue
<VirtualWeixueEditor
  v-model="article"
  :enabled-tools="['bold', 'italic', 'questionSequence']"
  :question-sequence="questionSequence"
  :question-sequence-limit="{ range: 1, single: 1, paragraphSingle: 2 }"
/>
```

虚拟编辑器的激活块和非激活块都会使用外部题序源渲染。

## 6. 独立渲染和原文提取

Vue 渲染器：

```vue
<WeixueRenderVue
  :model-value="article"
  :question-sequence="questionSequence"
/>
```

HTML 渲染器：

```ts
import { WeixueRenderHtml } from "WeixueEditor/render.js"

const html = WeixueRenderHtml(article.value, {
  questionSequence: questionSequence.value,
})
```

原文提取和字数统计也应传入同一个题序源，否则题序节点没有可用于提取和统计的显示值：

```ts
import { getEditorOriginContent } from "WeixueEditor/render.js"

const text = getEditorOriginContent(article.value, {
  questionSequence: questionSequence.value,
})
```

Vue 和 HTML 默认渲染均使用独立的 `WXE-question-sequence-*` 类名。需要完全自定义显示时，可分别通过 `components.types.questionSequence` 或 `WeixueRenderHtml` 的 `types.questionSequence` 覆盖默认渲染。

## 7. 保存与回显

保存题目时至少分别保存正文和外部题序源：

```ts
{
  article,                              // Portable Text 正文
  article_source: questionSequence,    // 题目设置中的外部题序源
}
```

加载时将 `article` 传给 `modelValue`，将 `article_source` 映射为 `questionSequence` prop。不要把题序源字段复制到 `questionSequence` Portable Text 节点中。

保存前建议调用 `editorRef.value.flush()`，确保正文的防抖更新已输出。

## 8. 接入检查清单

- `enabledTools` 已包含 `questionSequence`。
- `questionSequence.question_start`、`questionSequence.question_end` 和 `questionSequence.paragraph_question` 来自宿主的题目设置。
- 正文节点只保存 `_type` 和当前 `variant`，没有保存实际题序。
- 编辑器、VirtualWeixueEditor、Vue 渲染器和 HTML 渲染器使用同一题序源。
- `getEditorOriginContent` 和字数统计调用时传入了题序源。
- 未把题序节点当作普通填空或 `update:markers` 标记处理。
