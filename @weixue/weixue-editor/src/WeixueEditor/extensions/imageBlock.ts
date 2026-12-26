// src/editor/extensions/imageBlock.ts
import { Node, mergeAttributes } from '@tiptap/core';
import { VueNodeViewRenderer } from '@tiptap/vue-3';
import ImageBlockNode from '../nodes/ImageBlockNode.vue';

export const ImageBlock = Node.create({
  name: 'image',
  // 🚀 关键变更：设为 inline 允许其出现在文本中间
  group: 'inline',
  inline: true,
  atom: true,
  draggable: true,
  addOptions() {
    return {
      uploadHandler: null, // 初始为空
      uploadApi: null, // 后端签名接口
      uploadPath: null, // 上传路径
    }
  },
  addAttributes() {
    return {
      // ... 之前的 asset, src, status 属性保持不变
      asset: { default: null },
      src: { default: null },
      status: { default: 'success' },

      // 🚀 新增：显示模式
      // 'block' (整行显示) | 'inline' (随文显示)
      display: {
        default: 'block',
        parseHTML: element => element.getAttribute('data-display') || 'block',
        renderHTML: attributes => ({ 'data-display': attributes.display })
      },
      // 🚀 新增：对齐方式 (仅在 block 模式有效)
      alignment: { default: 'center' },
      // 🚀 新增：宽度 (行内模式可能需要固定宽度)
      width: { default: 'auto' },
      // 🚀 新增：高度
      height: { default: 'auto' }
    };
  },

  parseHTML() { return [{ tag: 'figure[data-type="image"]' }]; },
  renderHTML({ HTMLAttributes }) { return ['figure', mergeAttributes(HTMLAttributes, { 'data-type': 'image' })]; },
  addNodeView() {
    return VueNodeViewRenderer(ImageBlockNode);
  },
});