import { Node, mergeAttributes } from '@tiptap/core';
import { VueNodeViewRenderer } from '@tiptap/vue-3';
import MarkerNode from '../../nodes/MarkerNode.vue'; // 引入视图组件
import { registerTransformer } from '../../utils/transformerRegistry';

export const ParagraphMarker = Node.create({
  name: 'paragraphMarker',
  inline: true,
  group: 'inline',
  atom: true,
  draggable: true,

  addAttributes() {
    return {
      id: { default: null },
    };
  },

  parseHTML() {
    return [{ tag: 'span[data-type="paragraphMarker"]' }];
  },

  renderHTML({ HTMLAttributes }) {
    // 仅用于序列化输出
    return ['span', mergeAttributes(HTMLAttributes, { 'data-type': 'paragraphMarker' })];
  },

  // 绑定 Vue 渲染器
  addNodeView() {
    return VueNodeViewRenderer(MarkerNode);
  },

  addCommands() {
    return {
      insertParagraphMarker: (id: string) => ({ chain }) => {
        return chain().insertContent({
          type: this.name,
          attrs: { id }
        }).run();
      },
    };
  },
});

/**
 * 🚀 数据转换协议
 */
registerTransformer('paragraphMarker', {
  toTiptap: (child) => ({
    type: 'paragraphMarker',
    attrs: { id: child.id, status: 'success' }
  }),
  toPortableText: (node) => ({
    _type: 'paragraphMarker',
    id: node.attrs?.id
  })
});