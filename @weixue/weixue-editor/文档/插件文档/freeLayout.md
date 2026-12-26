# 自由布局容器

自由布局是编辑器内置的可选工具，通过 `enabledTools` 中的 `freeLayout` 开启，自动出现在默认工具栏中。无需配置 `plugins`、工具栏 slot 或复制业务插件源码。实现位于 `src/WeixueEditor/freeLayout/`，不会自动转换旧图片或分栏。QuestionEditor 首页 `/` 已接入；`/free-layout-probe` 提供图文样例与渲染对比。

区域右上角的“删除区域”会删除整个区域及其中的正文、图片，可通过一次撤销完整恢复。

在 QuestionEditor 中使用：

1. 将光标放在正文中，点击工具栏的自由布局图标（悬停提示“自由布局”），创建带浅色边框的“图文区域”。也可选中连续段落中的任意文字，系统会自动扩展到完整段落或标题后转入区域。光标已在区域内时图标显示启用状态，再次点击会提示当前状态，不会创建嵌套区域。
2. 在区域的段落或标题中输入或粘贴正文，然后点击编辑器原有的“插入图片”按钮，再用图片占位框上传。第一张新图片默认以约 30% 宽度靠右，图片自动关联当前段落；选中区域中的现有图片时再次插入，会沿用它的关联段落并在已有图片下方寻找空位。区域右上角不设置独立的添加按钮。
3. 点击图片显示选中框，拖动左上角的移动柄调整位置，拖动其余三个角点等比缩放。点击正文收起图片操作。
4. 图片上方提供布局选项、靠左、居中、靠右、图文间距和图片工具图标。间距可直接选择“紧凑 / 标准 / 宽松”，四侧数值收在“自定义”中。正常使用无需选择关联段落；导入数据的关联失效时，选中图片点击“重新关联段落”修复。

绕排模式下文字随图片位置自动避让，覆盖模式下文字正常排版。图片始终随所在段落移动。图片接近容器左侧、中心、右侧或段落顶部时会在 8px 范围内吸附并显示辅助线，离开范围后恢复自由移动。英文区域按完整单词的实际宽度逐个退让。两张绕排图片重叠时会提示并恢复原位置；涉及覆盖图片时允许重叠。新增图片排在已有图片下方。位置、缩放、间距和修复操作均支持一次撤销。通过“图片工具”可使用原有图片挖空功能。

## Word 式布局选项

选中图片，点击“布局选项”图标，选择以下模式：

| 界面名称 | `wrap.mode` | 文字行为 |
| --- | --- | --- |
| 四周型 | `rectangular-both` | 避让图片矩形，旧数据默认模式 |
| 紧密型 | `tight` | 避让主体外轮廓，文字进入透明空白 |
| 上下型 | `top-bottom` | 图片占用高度内不排正文 |
| 置于文字上方 | `in-front` | 不避让，图片覆盖正文 |
| 置于文字下方 | `behind` | 不避让，正文覆盖图片 |

四周型、紧密型支持 `wrap.side` 的 `both`（默认）、`left`（仅左侧文字）、`right`（仅右侧文字）。覆盖模式禁用环绕侧、间距及轮廓操作，但保留原配置，切回绕排时恢复。图片位置和尺寸不因模式切换改变。层级只作用于当前图文区域，同层按文档顺序叠放；选择底图只提升操作控件，不提升图片像素。

被遮挡的图片可通过图文区域右上角“选择图片”选中。底图不抢占正文点击；透明轮廓外的正文同样可以点击、选中和输入。顶图会遮住正文；透明素材的空白可透出正文。文字的背景色和高亮仍会覆盖底图。

紧密型首次选择时尝试识别图片透明边缘，并保存 `wrap.contour.points`（0–1 归一化坐标）。“编辑环绕顶点”支持拖动顶点、点击边上的 `+` 加点、顶点聚焦后按 Delete/Backspace 删点、方向键微调，Esc 取消当前拖动。“重置为矩形”恢复四角；“识别透明轮廓”重新读取素材。轮廓不能自交，最多 256 个点。图片替换后旧素材轮廓失效，使用矩形回退，可重新识别。轮廓只控制避让，不裁剪图片、不抠除白底、不穿越内部孔洞。跨域素材须允许浏览器读取像素，否则使用手动编辑。

区域右上角“段落排版”设置所选段落的段前间距（0–1000px）和左缩进（0–90% 容器宽）。Portable Text 文本块保存 `layoutParagraph: { spaceBefore: 60, leftIndent: 0.25, verticalAlign: 'middle' }`；`verticalAlign` 可选，默认 `top`。段前距仅移动段落文字起点，不额外推下同段关联图片。选中文字后的对齐菜单中，水平对齐按每行的可用区域计算；顶部、居中、底部对齐在自由布局内作用于整段文字，参照该段落关联图片的底部，多图取最下方，无关联图片时提示不可用。段落比图片占用高度更长时，居中从图片高度中部开始，底部从图片下方开始，正文继续自然向下排，不裁剪。自由布局之外仍使用原有行内垂直对齐。制作吉他示例时，可使用透明素材、紧密型、仅右侧环绕，并对标题和正文设置一致左缩进。

编辑器、Vue 和挂载后的 HTML 共用几何引擎，持久化保留轮廓、模式、段落设置。无脚本基础 HTML 使用可读的自然文档顺序，不提供精确覆盖排版。

区域右上角提供“解除布局”和“删除区域”。“解除布局”保留正文、标题、复杂块以及图片资产、说明和挖空数据，将布局图片转换为普通图片段落；“删除区域”仍删除其中全部内容。两种操作都可以一次撤销。

## 开启功能

```vue
<script setup lang="ts">
import { ref } from 'vue';
import { WeixueEditor, type PortableTextContent } from 'WeixueEditor/index.js';
import 'WeixueEditor/style.css';

const content = ref<PortableTextContent>([]);
const enabledTools = ['freeLayout'];
</script>

<template>
  <WeixueEditor v-model="content" :enabled-tools="enabledTools" />
</template>
```

已有 `enabledTools` 时，在原数组追加 `'freeLayout'`，保留其他工具。`VirtualWeixueEditor` 使用同样配置。图片属于默认工具；如果自行覆盖了 `defaultTools` 并移除了图片入口，可在 `enabledTools` 中补充 `'image'`。

未配置 `freeLayout` 时不显示自由布局入口。动态移除该配置不会清空已有区域，原数据仍可编辑、回显、保存和独立渲染；此时原图片按钮走普通图片插入路径。重新添加配置即可恢复创建入口和区域内布局图片插入。若宿主使用 `#toolbar` 完全替换默认工具栏，则需要保留默认工具栏才能自动显示此入口。

工具栏通过自由布局图标根据选区执行空容器插入或完整段落包裹，图片插入统一使用原有图片按钮。鼠标操作在焦点变化前捕获选区，键盘激活使用编辑器保留的选区；失效句柄、跨容器、跨单元格或部分复杂块选区会明确失败。图片仍使用现有上传和图片挖空组件；自由布局内不提供描述输入框，已有说明以只读文字保留。上传配置既可通过组件 props 提供，也可通过 `install(app, options)` 提供，组件配置优先。

原图片工具在焦点变化前尝试实例扩展的 `insertImagePlaceholder()` 命令：返回 `true` 表示已处理，返回 `false` 或未提供命令时走原有普通图片路径。内置自由布局扩展在工具开启时通过该命令在当前直属段落/标题或已选中的布局图片关联段落中插入；核心工具栏不包含容器类型判断。命令使用调用方 transaction，支持 `can()`、命令链和单步撤销。

需要从业务代码构造内容时，可从 `WeixueEditor/index.js` 导入 `createEmptyLayout()`、`createLayoutImage(anchorKey, image, options?)` 和 `inspectFreeLayout(value)`。前两个返回 Portable Text 对象，加入组件 `v-model` 的内容数组即可；不要持久化 Tiptap 内部 JSON。编辑器聚焦时会保护当前选区并跳过外部内容重置，程序替换文档应在失焦后进行。

## 数据与图片关联

```json
[{
  "_type": "freeLayoutContainer", "_key": "layout-1", "_version": 1,
  "content": [{
    "_type": "block", "_key": "paragraph-1", "style": "normal",
    "children": [{"_type": "span", "text": "正文保持连续。", "marks": []}], "markDefs": []
  }, {
    "_type": "freeLayoutImage", "_key": "layout-image-1", "_version": 1,
    "anchorKey": "paragraph-1",
    "placement": {"xRatio": 0.35, "offsetY": 0},
    "size": {"widthRatio": 0.3, "aspectRatio": 1.5},
    "wrap": {"mode": "rectangular-both", "margin": {"top": 12, "right": 16, "bottom": 12, "left": 16}},
    "content": [{"_type": "image", "_key": "image-1", "src": "https://example.com/image.png", "caption": "图片说明"}]
  }]
}]
```

图片可以在容器内拖动，文字同一行先排图片左侧再排右侧，在图片下方恢复整行。图片左上角相对于关联段落的避让前起点定位，前方正文增减时跟随段落。拖到原段落上方会关联新的上方段落；拆分保留原关联，合并重算偏移，删除关联段落时依次寻找后方、前方或补入的空段落。损坏的导入引用保留并提示，通过图片“重新关联段落”显式修复。

水平位置与宽度为容器宽度的比例；垂直偏移和四侧间距为非负 CSS 像素。图片说明采用一行高度，长说明可横向阅读。移动、等比缩放与设置均可撤销；拖动期间不写入业务数据，Escape、指针取消、碰撞或容器删除会取消操作。图片 key、资产与挖空 ID 不因移动改变。

段落、标题、marks、内联填空和公式参与逐行排版。表格、列表、分栏、代码和其他复杂块整体移到前序图片下方。窄屏时不足三个字号宽度的阅读区域被跳过；两个区域均放不下时继续下移。超宽不可拆分内容保留可访问溢出，不截断其业务数据。第一版不支持嵌套自由布局容器、竖排、双向文字或沿透明轮廓绕排。

## Vue、HTML 和原文

```ts
import { WeixueRenderHtml, getEditorOriginContent, mountFreeLayout } from 'WeixueEditor/render.js';
import 'WeixueEditor/style.css';

const html = WeixueRenderHtml(content);
host.innerHTML = html;
const mounted = mountFreeLayout(host);
// 宿主主动更换内容时，先销毁，再更新 HTML 并重新挂载。
mounted.destroy();
```

`WeixueRenderVue` 直接传入 `modelValue`，无需开关或插件配置。Vue renderer 递归使用宿主配置，包括下拉选项、图片挖空答题状态与更新事件；无需创建 Editor。虚拟编辑器将整个顶层容器放在同一个分块内。

同步 HTML 包含完整正文、图片和经过属性转义的布局元数据，不包含自动执行脚本。**基础 HTML 可直接阅读，但不保证中央双侧排版。** 已确认的消费方式允许宿主运行浏览器脚本，增强模块 `html.ts` 独立于 Editor。挂载需要实际字体、宽度和样式；字体加载、容器及行内组件尺寸变化后会重排。重复挂载替换旧实例；`refresh()` 重建当前宿主内容的布局；`destroy()` 清理装饰、观察器、加载监听和待执行任务，恢复原始文本节点与属性。不要在尚未销毁的 Vue 渲染树上手动替换 HTML。

原文提取沿用已有 `getEditorOriginContent` 纯文本契约：递归提取正文与填空答案，跳过图片等媒体本体，不引入图片 HTML、视觉软换行或装饰空格。完整图文请使用 Vue 或 HTML renderer。

## 保全、环境与验证边界

关闭工具时，内置 schema 与转换器仍然保留，自由布局内容正常回显和保存。未知版本、非法布局值、嵌套容器或图片扩展缺失保留原值并诊断。上传中或失败时保存原资产或可重试的空图片，不保存临时 blob URL；删除节点后上传完成不会复活节点。

当前实测环境为 macOS、Chrome 153。默认目标假设为近期桌面 Chrome/Edge，典型规模约每容器 3,000 字、5 张图；尚未单独在 Edge、Safari、Firefox 或移动端执行验收。Chrome 中 3,360 字/5 图样例单次重排约 4–15ms，验收预算为 100ms；更大容器按实际字体和行内组件数量重新评估。性能数字不是所有设备的时延保证。

可重复验证：

```sh
node tests/freeLayout/protocol.verify.mjs
node tests/freeLayout/geometry.verify.mjs
node tests/freeLayout/html.verify.mjs
node --experimental-websocket tests/freeLayout/probe.browser.mjs
node --experimental-websocket tests/freeLayout/acceptance.browser.mjs
node --experimental-websocket tests/freeLayout/ux.browser.mjs
node --experimental-websocket tests/freeLayout/builtin.browser.mjs
```

浏览器测试默认访问 `http://127.0.0.1:5173/free-layout-probe`，可用 `FREE_LAYOUT_TEST_URL` 覆盖，证据输出到 `/tmp/free-layout-probe`。真实中文输入法由用户试用确认输入与光标正常，自动组合事件测试不替代这项人工结果。
