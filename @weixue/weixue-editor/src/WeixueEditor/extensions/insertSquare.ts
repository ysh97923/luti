import { Node, mergeAttributes } from '@tiptap/core';
import { VueNodeViewRenderer } from '@tiptap/vue-3';
import SquareNode from '../nodes/InsertSquareNode.vue';

export const InsertSquare = Node.create({
  name: 'insertSquare',
  inline: true,
  group: 'inline',
  atom: true,

  addAttributes() {
    return { id: { default: null } };
  },

  parseHTML() { return [{ tag: 'span[data-type="insertSquare"]' }]; },
  renderHTML({ HTMLAttributes }) { return ['span', mergeAttributes(HTMLAttributes, { 'data-type': 'insertSquare' })]; },

  // 绑定 Vue 渲染器
  addNodeView() {
    return VueNodeViewRenderer(SquareNode);
  },

  addCommands() {
    return {
      insertSquare: (id: string) => ({ chain }) => {
        return chain().insertContent({ type: this.name, attrs: { id } }).run();
      }
    };
  }
});