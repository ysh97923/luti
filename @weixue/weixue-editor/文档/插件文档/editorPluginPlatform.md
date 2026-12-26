# 编辑器通用插件平台

通用插件平台用于让业务应用在不修改编辑器库源码的前提下，注册新的 Tiptap Node、Mark、NodeView、命令和 ProseMirror Plugin，并让新内容贯通 Portable Text、工具栏、Vue/HTML 渲染、原文、markers、Markdown、剪贴板和迁移链路。

插件是实例级可信代码。编辑器不会把 Tiptap JSON 作为业务数据输出；组件 `v-model`、持久化和传输仍使用 Portable Text 风格数组。

## 先选你的接入方式

| 需求 | 业务方要做什么 | 是否修改编辑器库 |
| --- | --- | --- |
| 使用已有插件，在工具栏增加业务按钮 | 传入 `plugins`，使用 `toolbar-prepend` 或 `toolbar-append` | 否 |
| 完全替换工具栏 | 传入 `plugins`，使用 `toolbar` | 否 |
| 定义编辑器从未支持的新内容类型 | 在业务项目中定义 Tiptap extension 和插件 contributions | 否 |
| 只定制已有 Portable Text 类型的展示 | 传入 renderer 配置或插件 renderer contribution | 否 |
| 修改编辑器内置工具行为 | 这不属于业务插件接入，需要单独评估兼容性 | 是 |

业务接入应遵守四条边界：

1. 持久化、接口传输和 `v-model` 始终使用 Portable Text 数组。
2. 工具图标由业务组件通过 slot 提供，不加入编辑器的 `enabledTools` 或内置 action 映射。
3. 新内容类型必须至少提供 Tiptap extension 和双向 transformer；需要独立展示时再补 Vue、HTML 和原文 renderer。
4. 业务插件是可信代码，与宿主页面同权限运行；只加载已审核的插件。

## 阅读路径

- 只想接入现有业务插件：阅读“安装共享运行时”“业务方在工具栏插入工具”“配置插件与工具栏”。
- 需要开发全新内容类型：继续阅读“定义插件”“递归内容转换”“可选 contributions”。
- 涉及异步弹窗或接口：必须阅读“异步流程保持插入位置”。
- 上线前：阅读“插件缺失与错误处理”“信任和安全边界”“验证清单”。

完整可运行示例位于：

- `src/examples/businessBlankBarPlugin.ts`
- `src/examples/BusinessBlankBarNode.vue`
- `src/examples/questionPlaceholderPlugin.ts`
- `src/examples/QuestionPlaceholderNode.vue`
- `src/views/QuestionEditor.vue`（业务方组合工具栏并在题目设置面板管理占位符）
- `src/views/TestNewEditor.vue`

## 业务方在工具栏插入工具

下面是可直接迁移到业务项目的完整模式。调用方保留原有 `defaultTools` / `enabledTools` 配置，通过 `plugins` 注册内容能力，并使用 `toolbar-append` 向现有工具栏插入业务图标。按钮属于调用方 slot，不进入编辑器内置工具映射。

```vue
<script setup lang="ts">
import { ref, shallowRef } from "vue"
import {
  WeixueEditor,
  configureWeixueEditorPlugin,
  type EditorSelectionHandle,
  type WeixuePluginEvent,
  type WeixueToolbarContext,
} from "WeixueEditor/index.js"
import { questionPlaceholderPlugin, type QuestionPlaceholderApi } from "./questionPlaceholderPlugin"

const content = ref([])
const selection = shallowRef<EditorSelectionHandle | null>(null)
const placeholders = ref<any[]>([])
const activePlaceholderId = ref("")

const plugins = [configureWeixueEditorPlugin(
  questionPlaceholderPlugin,
  { defaultLabel: "", defaultAppearance: "underline", defaultWidth: "medium" },
  "question-placeholder:v1:blank:underline:medium",
)]

function capturePlaceholderPosition(toolbar: WeixueToolbarContext) {
  selection.value = toolbar.captureSelection()
}

function insertPlaceholder(toolbar: WeixueToolbarContext) {
  const handle = selection.value || toolbar.captureSelection()
  const api = toolbar.plugins.get<QuestionPlaceholderApi>("business.question-placeholder")
  if (!handle || !api) return

  const node = api.createContent({ label: "", appearance: "underline", width: "medium" })
  const inserted = toolbar.insertContent(node, {
    selection: handle,
    focus: true,
  })
  if (!inserted) toolbar.releaseSelection(handle)
  if (inserted) activePlaceholderId.value = String(node.attrs?.id || "")
  selection.value = null
}

function handleMarkersUpdate(markers: any) {
  placeholders.value = Array.isArray(markers.pluginMarkers)
    ? markers.pluginMarkers.filter((item: any) => item?.type === "questionPlaceholder")
    : []
  const ids = new Set(placeholders.value.map((item) => item.id))
  if (!ids.has(activePlaceholderId.value)) {
    activePlaceholderId.value = placeholders.value[0]?.id || ""
  }
}
</script>

<template>
  <WeixueEditor
    v-model="content"
    :plugins="plugins"
    @update:markers="handleMarkersUpdate"
  >
    <template #toolbar-append="toolbar">
      <button
        type="button"
        aria-label="插入业务占位符"
        :disabled="!toolbar.ready"
        @mousedown.prevent="capturePlaceholderPosition(toolbar)"
        @click="insertPlaceholder(toolbar)"
      >
        <svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true">
          <path d="M4 7h16v10H4zM8 12h8M7 9v6M17 9v6" fill="none" stroke="currentColor" />
        </svg>
      </button>
    </template>
  </WeixueEditor>

  <select v-model="activePlaceholderId">
    <option value="">-- 暂未选择 --</option>
    <option v-for="item in placeholders" :key="item.id" :value="item.id">
      {{ item.label || "（空白）" }}
    </option>
  </select>
</template>
```

同步插入也要在 `mousedown` 阶段捕获选区，因为点击工具图标会让编辑器失焦。插入失败必须释放 handle；目标位置失效时不要猜测新的光标位置。

题目设置面板从 `update:markers` 的 `pluginMarkers` 读取占位符列表，以业务 ID 维护当前选中项。点击插件 NodeView 时，也可以通过 `plugin-event` 同步 `activePlaceholderId`：

```ts
function handlePluginEvent(event: WeixuePluginEvent<any>) {
  if (event.pluginId === "business.question-placeholder" && event.name === "placeholder-click") {
    activePlaceholderId.value = event.payload?.id || ""
  }
}
```

如果只需要在内置工具前插入，把 `toolbar-append` 改为 `toolbar-prepend`。如果要完全替换内置工具栏，使用 `toolbar`；三者的优先级见“配置插件与工具栏”。

## 安装共享运行时

编辑器和业务插件必须使用同一份 Vue、Tiptap 2 和 ProseMirror 运行时。宿主项目需安装编辑器声明的 peer dependencies，所有 `@tiptap/*` 包应使用同一兼容版本：

```bash
npm install vue@^3.3.4 \
  @tiptap/core@^2.27.2 \
  @tiptap/vue-3@^2.27.2 \
  @tiptap/pm@^2.27.2 \
  @tiptap/starter-kit@^2.27.2
```

如果宿主使用编辑器内置的 link、table、task list 等能力，还需安装包清单中列出的同版本 `@tiptap/extension-*` peers。业务插件只从 `@tiptap/pm/*` 导入 ProseMirror API，例如：

```ts
import { Plugin, PluginKey } from "@tiptap/pm/state"
import { Decoration, DecorationSet } from "@tiptap/pm/view"
```

不要直接安装或导入另一份 `prosemirror-state`、`prosemirror-model`、`prosemirror-view` 或 `prosemirror-tables`，否则可能出现 schema、Selection 或 Plugin 类型来自不同运行时的问题。

## 定义插件

只有在业务要定义编辑器从未支持过的新内容类型时，才需要编写插件定义。插件从公共入口导入 SDK，无需访问 `src/WeixueEditor/**`：

```ts
import { Node, mergeAttributes, type Editor } from "@tiptap/core"
import {
  PLUGIN_API_VERSION,
  defineWeixueEditorPlugin,
  type PluginHtmlRenderContext,
} from "WeixueEditor/index.js"

interface BlankOptions {
  defaultWidth: "small" | "medium" | "large"
}

interface BlankApi {
  createContent(): Record<string, unknown>
  insert(editor: Editor): boolean
}

declare module "@tiptap/core" {
  interface Commands<ReturnType> {
    businessBlankBar: {
      insertBusinessBlankBar(): ReturnType
    }
  }
}

export const businessBlankBarPlugin = defineWeixueEditorPlugin<BlankOptions, BlankApi>({
  id: "business.blank-bar",
  version: "1.0.0",
  apiVersion: PLUGIN_API_VERSION,
  create(context, options) {
    const BusinessBlankBar = Node.create({
      name: "businessBlankBar",
      group: "inline",
      inline: true,
      atom: true,
      addAttributes: () => ({
        _key: { default: null },
        id: { default: null },
        width: { default: options.defaultWidth },
      }),
      parseHTML: () => [{ tag: 'span[data-type="business-blank-bar"]' }],
      renderHTML: ({ HTMLAttributes }) => [
        "span",
        mergeAttributes(HTMLAttributes, { "data-type": "business-blank-bar" }),
      ],
      addCommands() {
        return {
          insertBusinessBlankBar: () => ({ commands }) => commands.insertContent({
            type: this.name,
            attrs: { id: crypto.randomUUID(), width: options.defaultWidth },
          }),
        }
      },
    })

    const createContent = () => ({
      type: "businessBlankBar",
      attrs: { id: crypto.randomUUID(), width: options.defaultWidth },
    })

    return {
      extensions: [BusinessBlankBar],
      keyedTypes: ["businessBlankBar"],
      transformers: [{
        portableType: "businessBlankBar",
        tiptapType: "businessBlankBar",
        kind: "node",
        keyed: true,
        toTiptap: (value) => ({ type: "businessBlankBar", attrs: value }),
        toPortableText: (node) => ({
          _type: "businessBlankBar",
          ...node.attrs,
        }),
      }],
      renderers: {
        vue: {
          types: {
            businessBlankBar: (value) => `____(${value.width})`,
          },
        },
        html: {
          types: {
            businessBlankBar: (value, render: PluginHtmlRenderContext) =>
              `<span data-id="${render.escapeAttr(value.id)}">____</span>`,
          },
        },
        origin: {
          businessBlankBar: (value) => `[blank:${value.id}]`,
        },
      },
      markers: [(value) => {
        // 实际项目应递归访问自身业务结构并返回 marker 数组。
        return null
      }],
      api: {
        createContent,
        insert: (editor) => editor.commands.insertBusinessBlankBar(),
      },
      setup: () => context.emit("initialized", { width: options.defaultWidth }),
    }
  },
})
```

`extensions` 接受 Tiptap 的任意 `Node`、`Mark` 或 `Extension`。NodeView、commands、input rules、paste rules、keyboard shortcuts 和底层 ProseMirror Plugin 都由标准 Tiptap 扩展提供，平台不限制内容形态。

## 配置插件与工具栏

使用稳定的 `configSignature` 描述会影响 schema 或 contributions 的配置：

```ts
import { configureWeixueEditorPlugin } from "WeixueEditor/index.js"
import { businessBlankBarPlugin } from "./businessBlankBarPlugin"

const plugins = [
  configureWeixueEditorPlugin(
    businessBlankBarPlugin,
    { defaultWidth: "medium" },
    "business-blank-bar:v1:medium",
  ),
]
```

完整替换内置工具栏：

```vue
<WeixueEditor v-model="content" :plugins="plugins">
  <template #toolbar="toolbar">
    <button
      :disabled="!toolbar.ready"
      @mousedown.prevent
      @click="insertBlank(toolbar)"
    >
      插入业务空白栏
    </button>
  </template>
</WeixueEditor>

<script setup lang="ts">
import type { WeixueToolbarContext } from "WeixueEditor/index.js"
import type { BlankApi } from "./businessBlankBarPlugin"

function insertBlank(toolbar: WeixueToolbarContext) {
  const api = toolbar.plugins.get<BlankApi>("business.blank-bar")
  if (api) toolbar.insertContent(api.createContent())
}
</script>
```

工具栏 slots 的优先级如下：

1. 提供 `toolbar` 时，完整替换内置工具栏。
2. 未提供 `toolbar` 时，可用 `toolbar-prepend`、内置工具、`toolbar-append` 进行组合。
3. 未提供任何 slot 时，`ToolbarContainer`、`enabledTools`、`showLabel` 和原有顺序不变。

slot context 提供 `editor`、`ready`、`showLabel`、只读插件 API registry、`captureSelection()`、`restoreSelection()`、`releaseSelection()` 和 `insertContent()`。

## 异步流程保持插入位置

打开弹窗或等待接口会让编辑器失焦。开始异步流程前捕获 selection handle，确认后把内容插回经过 transaction mapping 更新的原逻辑位置：

```ts
async function insertAfterDialog(toolbar: WeixueToolbarContext) {
  const selection = toolbar.captureSelection()
  if (!selection) return

  const result = await openBusinessDialog()
  if (!result) {
    toolbar.releaseSelection(selection)
    return
  }

  const api = toolbar.plugins.get<BlankApi>("business.blank-bar")
  const inserted = api && toolbar.insertContent(api.createContent(result), {
    selection,
    focus: true,
  })

  if (!inserted) {
    toolbar.releaseSelection(selection)
    // 目标范围可能已被完全删除，应提示用户重新选择；不要猜测当前光标。
  }
}
```

成功插入、焦点恢复和替换选区发生在一个可撤销 transaction 中。editor 销毁、主动释放或目标范围完全失效后，旧 handle 返回失败。

## 递归内容转换

嵌套业务 block 的 transformer 使用 context 递归处理 children：

```ts
{
  portableType: "businessPanel",
  tiptapType: "businessPanel",
  kind: "node",
  keyed: true,
  toTiptap: (value, context) => ({
    type: "businessPanel",
    attrs: { _key: value._key, variant: value.variant },
    content: context.convertChildren(value.children || [], "block"),
  }),
  toPortableText: (node, context) => ({
    _type: "businessPanel",
    _key: node.attrs?._key,
    variant: node.attrs?.variant,
    children: context.convertChildren(node.content || [], "block"),
  }),
}
```

自定义 Mark 同时声明 `kind: "mark"`，Portable Text 值保存到同级 `markDefs`，span 的 `marks` 只保存 `_key` 引用。

声明 `keyed: true` 或把 Tiptap 类型加入 `keyedTypes` 后，平台会为新建、拆分和粘贴出的节点补充唯一 `_key`。业务样式应保存为语义 attrs，例如 `appearance: "underline"`，各 renderer 分别解释；不要把任意 HTML/CSS 当作持久化协议。

## 可选 contributions

| contribution | 用途 |
| --- | --- |
| `extensions` | 任意 Tiptap Node、Mark、Extension、NodeView、命令和 ProseMirror Plugin |
| `transformers` | Portable Text 与 Tiptap JSON 双向递归转换 |
| `renderers.vue` | `WeixueRenderVue` 的 type/mark renderer |
| `renderers.html` | `WeixueRenderHtml` 的 type/mark renderer |
| `renderers.origin` | `getEditorOriginContent` 与字符统计的业务语义 |
| `markers` | 普通编辑器与虚拟编辑器 markers 汇总 |
| `markdown` | Markdown、飞书 Markdown 和粘贴文本处理 |
| `clipboard` | 内部结构化复制和粘贴转换、业务身份再生成 |
| `migrations` | 按 `_version` 或指定版本字段有序迁移旧数据 |
| `api` | 当前 editor 实例对应的只读公开业务 API |
| `setup` / `destroy` | 初始化与逆序清理生命周期 |

多个插件按依赖拓扑稳定排序。依赖缺失、版本不兼容、循环依赖，以及插件 ID、extension name 或 transformer 映射冲突会在 Editor 创建前失败。可在测试中预检：

```ts
const result = await validateWeixueEditorPlugins(plugins)
if (!result.valid) console.error(result.diagnostics)
```

诊断只包含插件 ID、阶段、错误码和注册摘要，不输出完整业务内容。

## 动态重建

插件 ID、版本或 `configSignature` 改变时，编辑器会：

1. flush 当前 Portable Text 和 markers。
2. 销毁旧 Editor 与 PluginHost。
3. 使用新 contributions 重建 schema。
4. 重新加载 Portable Text，并尽可能恢复有效选区。

schema 重建会明确清空 undo/redo 历史。插件内部普通响应式状态变化不应改变 `configSignature`，也不会触发重建。

## 虚拟编辑器和独立渲染

`VirtualWeixueEditor` 同样接收 `plugins` 和三种工具栏 slots。插件配置会传给活动 `WeixueEditor`、非活动 `WeixueRenderVue`、原文/字符统计和 markers；切换分块前旧 editor 会 flush 并释放 selection handles。

独立渲染显式传入同一插件集合：

```ts
const html = WeixueRenderHtml(content, { plugins })
const text = getEditorOriginContent(content, { plugins })
```

```vue
<WeixueRenderVue :model-value="content" :plugins="plugins" />
```

这些入口只消费 Portable Text 和插件渲染协议，不创建或读取 Tiptap Editor。

## 插件缺失与错误处理

插件缺失时，编辑器使用 `unsupportedBlock`、`unsupportedInline` 和 `unsupportedMark` 安全占位，同时保存原始 Portable Text JSON。再次保存会还原原值，不会把占位协议写入业务数据；重新安装插件后会恢复真实 Node/Mark。

无法安全占位或 transformer 失败时，编辑器保持上一次安全 model，并发出 fatal `plugin-error`，不会用部分转换结果覆盖业务数据。组件事件包括：

- `plugins-ready`：当前插件集合已初始化，工具栏可以执行命令。
- `plugin-event`：`{ pluginId, name, payload }`，用于 NodeView 等业务事件。
- `plugin-error`：`{ pluginId, phase, code, fatal, message, cause }`。

## 信任和安全边界

插件与宿主页面同权限运行，不提供 iframe、Worker、权限或资源沙箱。插件可以执行任意页面代码、注册键盘/粘贴行为、访问其主动获取的数据并发起网络请求，因此宿主只能加载经过审核的可信插件。

HTML renderer 的作者对自定义 HTML 的最终安全负责。用户内容写入不同上下文时必须使用对应 helper：

- HTML 文本：`escapeHtml(value)`
- HTML 属性：`escapeAttr(value)`
- URL：`sanitizeUrl(value)`，危险协议会返回空字符串

不要把 helper 当作插件沙箱，也不要把用户提供的 HTML 直接拼接到 `innerHTML`、事件属性或 style 中。

## 从旧版本迁移

这是一次主版本发布契约变化，但既有文件入口保持不变：

```ts
import { WeixueEditor, VirtualWeixueEditor } from "WeixueEditor/index.js"
import { WeixueRenderVue, WeixueRenderHtml } from "WeixueEditor/render.js"
```

升级步骤：

1. 按 package manager 的 peer dependency 提示安装同版本 Vue、`@tiptap/*` 和 `@tiptap/pm`。
2. 删除宿主或业务插件直接安装的 `prosemirror-*` 副本，改从 `@tiptap/pm/*` 导入。
3. 确认依赖树只有一套 Tiptap 2.27.x 与 Vue 3 runtime。
4. 不使用外部插件的调用方无需修改组件 props、`v-model` 或旧导入语句。
5. 插件集合运行时变化会重建 schema 并清空历史，产品交互应避免在用户未保存时频繁切换。

建议运行 `npm ls @tiptap/core @tiptap/pm @tiptap/vue-3 vue` 检查重复或不兼容版本。

## 验证清单

业务插件交付前至少确认：

- 插件静态验证无依赖、版本、ID、extension name 或 transformer 冲突。
- 插入、替换选区、撤销、重做和重新加载均保持业务字段。
- 输出仍是 Portable Text 数组；空文档仍输出 `[]`。
- NodeView、`WeixueRenderVue`、`WeixueRenderHtml` 和 `getEditorOriginContent` 使用同一插件集合时语义一致。
- markers 能覆盖普通编辑器和虚拟编辑器，并能在内容删除后移除失效业务项。
- 同步及异步工具按钮均使用 selection handle；失效时明确失败。
- 缺少插件时原始 block、inline 和 mark 数据仍可逆保全。
- HTML 文本、属性和 URL 分别使用正确的安全 helper。
- 不传 `plugins` 和 toolbar slots 时，现有编辑器及工具栏行为不变。

本仓库建议执行：

```bash
npm run build:libs
node tests/pluginPlatform.verify.mjs
node tests/corePortableText.verify.mjs
```

涉及业务 UI 时，还应运行对应浏览器回归并检查 `/`、`/editor` 和 `/render` 示例页。
