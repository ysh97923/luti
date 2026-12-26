# 图片组件 (Image Block)

`image` 是支持上传状态、行内/块状展示、尺寸、对齐和图注的图片内联原子节点。虽然 Tiptap 中属于 `inline`，但通过 `display: "block"` 可以实现独占一行的块状视觉。

## 基本信息

| 项目 | 值 |
| --- | --- |
| Tiptap 名称 | `image` |
| Portable Text `_type` | `image` |
| 节点类型 | inline node |
| 节点组 | `inline` |
| 是否原子节点 | 是，`atom: true` |
| 是否可拖拽 | 是 |
| HTML 识别 | `figure[data-type="image"]` |
| 启用键 | `image` 属于 `defaultTools`，默认保留（图片上传能力在配置上传参数后按需开启） |
| 工具栏组件 | `ImageAction.vue` |
| NodeView | `ImageBlockNode.vue` |

## 字段

| 字段 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `_key` | `string \| null` | `null` | 块级定位 key，由 `PortableTextKeyExtension` 自动补充。 |
| `src` | `string \| null` | `null` | 图片 URL，上传成功后通常为 CDN 或 OSS URL。 |
| `asset` | `any \| null` | `null` | 后端资产引用对象。 |
| `status` | `idle \| uploading \| success \| error` | `idle` | 上传状态。只有 `success` 状态会保存为 Portable Text。 |
| `uploadId` | `string \| null` | `null` | 上传中的临时 ID，不输出到 HTML 和 Portable Text。 |
| `display` | `block \| inline` | `block` | 图片展示模式。 |
| `alignment` | `left \| center \| right` | `center` | 块状图片对齐方式。 |
| `verticalAlign` | `string \| null` | `null` | 行内图片垂直对齐，常见值为 `baseline`、`top`、`middle`、`bottom`。 |
| `width` | `string \| number` | `auto` | 图片宽度。 |
| `height` | `string \| number` | `auto` | 图片高度。 |
| `caption` | `string` | `""` | 图片图注。 |

HTML 序列化中会保留 `data-display`、`data-alignment`、`width`、`height` 等属性。

## Portable Text 协议

```json
{
  "_type": "image",
  "_key": "image-key",
  "src": "https://cdn.example.com/photo.jpg",
  "asset": {
    "_type": "reference",
    "_ref": "asset-id"
  },
  "caption": "图片说明",
  "styles": {
    "display": "block",
    "alignment": "center",
    "verticalAlign": "baseline",
    "width": "100%",
    "height": "auto"
  },
  "display": "block",
  "alignment": "center",
  "width": "100%",
  "height": "auto"
}
```

说明：

- `styles` 是当前推荐读取位置。
- 根节点上的 `display`、`alignment`、`width`、`height` 是向后兼容字段。
- 保存时如果 `status !== "success"`，转换器会返回 `null`，避免把上传失败或临时预览地址持久化。
- 旧数据里的 `inlineImage`（行内图片）和 `mainImage`（顶层大图）会被读取为 `image` 节点，缺少 `display` 时按 `_type` 推断；保存时统一收敛为 `_type: "image"`。

## 尺寸模式

图片工具栏提供两个尺寸模式（不额外占用数据字段，由 `width` / `height` 是否为 `auto` 推导）：

| 模式 | 判定 | 行为 |
| --- | --- | --- |
| 自适应 `auto` | `width` 与 `height` 都是 `auto` | 按图片原始尺寸显示，受容器 `max-width: 100%` 约束，与 `WeixueRenderVue` / `WeixueRenderHtml` 表现一致 |
| 具体尺寸 `fixed` | `width` 或 `height` 存在具体数值 | 按指定像素显示，可继续调整宽、高与缩放比例 |

- 历史数据里 `width: "auto"` 的内容读取后仍是自适应模式，编辑器不会把 `auto` 改写成像素。
- 「图片框」（挖空区域）依赖确定的像素尺寸，只有**具体尺寸**模式下可用；切回自适应会退出绘制模式，已绘制的挖空区域数据保留。
- 上传完成的超大图（原始宽或高 ≥ 1000px）会自动套用 1/10 的默认缩放，此时图片转为具体尺寸模式；该缩放只在上传完成时触发，不会改写已保存的数据。

## 上传配置

图片上传支持组件 props 和全局 `install(app, options)` 两种来源，props 优先级更高。

| 配置 | 类型 | 说明 |
| --- | --- | --- |
| `uploadHandler` | `(file, options) => Promise<{ url, asset? }>` | 推荐方式，自定义上传逻辑。 |
| `uploadApi` | `string` | 上传接口地址，传给上传工具。 |
| `uploadPath` | `string` | 上传路径，传给上传工具。 |

示例：

```ts
app.use(WeixueEditor, {
  uploadHandler: async (file, options) => {
    return {
      url: "https://cdn.example.com/photo.jpg",
      asset: { _type: "reference", _ref: "asset-id" }
    }
  }
})
```

## 行为

- 支持工具栏插入。
- 支持粘贴和拖拽图片文件；有 `uploadHandler` 时会先插入本地预览，再异步更新为上传结果。
- Markdown 粘贴中的 `![caption](url)` 会生成 `image`，单独成段时会被标记为块状图片。

## 渲染支持

`WeixueRenderVue` 和 `WeixueRenderHtml` 默认支持：

- `display: "inline"` 时输出行内图片。
- `display: "block"` 时输出块状容器，并应用 `alignment`。
- 有 `caption` 时输出图注。
- 尺寸读取 `styles.width`、`styles.height`，没有时回退到根字段。

## 使用注意

- 因为 Tiptap 节点是 inline，业务上需要“独占一行”时请依赖 `display: "block"`，不要改变节点组。
- 用户内容输出到 HTML 属性时要注意转义；当前 HTML 渲染器对图片 `src` 和 `caption` 的部分拼接仍应由上层保证来源可信或进一步加固。
