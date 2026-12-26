src/editor/
├── extensions/            # Tiptap 逻辑扩展 (Schema, Commands)
│   ├── blank.ts
│   ├── insertSquare.ts
│   └── highlight.ts
├── nodes/                 # Vue 渲染组件 (UI/UX)
│   ├── BlankNode.vue
│   └── SquareNode.vue
├── utils/                 # 编辑器专属工具层 👈 放到这里
│   ├── transformer.ts     # 数据双向转换层
│   └── types.ts           # Portable Text 相关的类型定义
├── WeixueEditor.vue           # 编辑器 Vue 主组件 (入口)
└── index.ts               # 统一导出所有扩展