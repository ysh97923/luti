# WeixueEditor 项目结构优化说明

## 优化目标

本次优化旨在提升项目的代码组织结构，实现以下目标：

1. 将渲染相关功能集中到Render模块中进行统一维护
2. 支持前端使用指定的导入方式
3. 提升代码可维护性和可扩展性
4. 建立清晰的模块间依赖关系

## 优化后的目录结构

```
src/
├── WeixueEditor/           # 核心编辑器模块
│   ├── extensions/         # Tiptap扩展
│   ├── nodes/              # 自定义节点组件
│   ├── utils/              # 工具函数
│   ├── render/             # 渲染模块
│   │   ├── WeixueRenderVue.vue  # Vue渲染组件
│   │   ├── WeixueRenderHtml.ts  # JSON转HTML渲染器
│   │   └── index.ts              # Render模块入口
│   ├── index.vue           # 编辑器主组件
│   └── index.ts            # 编辑器模块导出
├── weixue-editor.ts        # 主入口文件（导出WeixueEditor）
├── render.ts               # 渲染模块入口（导出WeixueRenderVue和WeixueRenderHtml）
└── views/                  # 示例页面
    ├── QuestionEditor.vue  # 编辑器使用示例
    └── RenderPage.vue      # 渲染组件使用示例
```

## 模块说明

### 1. 核心编辑器模块 (WeixueEditor)

- **index.vue**: 编辑器主组件，包含完整的编辑功能
- **index.ts**: 导出编辑器相关的扩展和工具函数
- **extensions/**: Tiptap编辑器扩展，包括图片、填空、方块等自定义功能
- **nodes/**: 自定义节点组件的实现
- **utils/**: 工具函数，包括数据转换等

### 2. 渲染模块 (Render)

- **WeixueRenderVue.vue**: Vue渲染组件，用于在Vue应用中渲染内容
- **WeixueRenderHtml.ts**: JSON转HTML渲染器，用于将内容JSON直接转换为HTML字符串
- **index.ts**: Render模块入口，导出渲染相关组件和工具

### 3. 入口文件

- **weixue-editor.ts**: 主入口文件，导出WeixueEditor组件
- **render.ts**: 渲染模块入口，导出WeixueRenderVue和WeixueRenderHtml

## 使用方式

### 前端导入方式

按照要求，前端可以使用以下导入方式：

```javascript
// 导入编辑器组件
import { WeixueEditor } from "WeixueEditor/index.js"

// 导入渲染组件
import { WeixueRenderVue, WeixueRenderHtml } from "WeixueEditor/render.js"
```

### 示例代码

#### 1. 使用WeixueEditor

```vue
<template>
  <WeixueEditor v-model="docData" />
</template>

<script setup>
import { ref } from 'vue'
import { WeixueEditor } from "WeixueEditor/index.js"

const docData = ref([])
</script>
```

#### 2. 使用WeixueRenderVue

```vue
<template>
  <WeixueRenderVue v-model="docData" />
</template>

<script setup>
import { ref } from 'vue'
import { WeixueRenderVue } from "WeixueEditor/render.js"

const docData = ref([])
</script>
```

#### 3. 使用WeixueRenderHtml

```javascript
import { WeixueRenderHtml } from "WeixueEditor/render.js"

const docData = [
  {
    _type: "block",
    _key: "block_1",
    style: "h1",
    markDefs: [],
    children: [
      {
        _type: "span",
        _key: "span_1",
        text: "Hello WeixueEditor",
        marks: ["strong"],
      },
    ],
  },
]

// 转换为HTML字符串
const html = WeixueRenderHtml(docData)
console.log(html)
```

## 构建配置

项目使用Vite构建，配置了两个入口点：

- **index**: 对应 `src/weixue-editor.ts`，构建为 `dist/WeixueEditor/index.js`
- **render**: 对应 `src/render.ts`，构建为 `dist/WeixueEditor/render.js`

构建命令：

```bash
npm run build:libs
```

## 功能特性

### WeixueRenderVue

- 完整的Vue3组件，支持v-model双向绑定
- 支持自定义渲染器配置
- 支持各种内容类型的渲染（文本、图片、视频、代码等）
- 支持教育标记（填空、方块、标记等）

### WeixueRenderHtml

- 纯函数实现，无依赖
- 支持与WeixueRenderVue相同的渲染逻辑
- 输出完整的HTML字符串
- 支持自定义渲染器配置

## 扩展性

项目结构设计考虑了扩展性：

1. **新渲染器类型**：可以在Render模块中添加新的渲染器，如WeixueRenderReact等
2. **自定义渲染逻辑**：通过options参数可以自定义各种类型的渲染逻辑
3. **模块化设计**：各模块职责清晰，便于维护和扩展

## 总结

本次优化通过合理的模块组织和构建配置，实现了：

1. 清晰的代码结构，将渲染相关功能集中到Render模块
2. 支持指定的前端导入方式
3. 完整保留了原有功能，无功能退化
4. 提升了代码的可维护性和可扩展性
5. 建立了清晰的模块间依赖关系

项目现在可以通过 `WeixueEditor/index.js` 导入编辑器，通过 `WeixueEditor/render.js` 导入渲染相关组件，满足了前端使用的需求。