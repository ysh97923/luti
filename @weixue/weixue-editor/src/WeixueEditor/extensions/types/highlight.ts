import { Mark, mergeAttributes } from '@tiptap/core';
import { registerTransformer } from '../../utils/transformerRegistry';

export const QuestionHighlight = Mark.create({
  name: 'questionHighlight',

  inclusive: false, 
  excludes: '', // 允许重叠标记

  addAttributes() {
    return {
      id: {
        default: null,
        parseHTML: element => element.getAttribute('data-highlight-id'),
        renderHTML: attributes => {
          if (!attributes.id) return {};
          return { 'data-highlight-id': attributes.id };
        },
      },
    };
  },

  parseHTML() {
    return [{ tag: 'mark[data-highlight-id]' }];
  },

  renderHTML({ HTMLAttributes }) {
    // 渲染带有高亮样式和标识 class 的 mark 标签
    return ['mark', mergeAttributes(HTMLAttributes, { 
      class: 'toefl-highlight', 
      style: 'background-color: rgba(254, 240, 138, 0.5); border-bottom: 2px solid #eab308; padding: 2px 0; cursor: pointer;' 
    }), 0];
  },

  addCommands() {
    return {
      addQuestionHighlight: (id: string) => ({ tr, state, dispatch }) => {
        const { selection } = state;
        const { empty, from, to } = selection;
        if (empty) return false;
        
        // 🚀 核心拦截逻辑：检查当前选区是否已经包含了该标记
        let hasExistingMark = false;
        state.doc.nodesBetween(from, to, (node) => {
          // 如果发现了文本节点，并且它身上带有 questionHighlight 标记
          if (node.isText && node.marks.some(m => m.type === this.type)) {
            hasExistingMark = true;
            return false; // 停止向下遍历
          }
        });

        // 如果已经存在，直接阻止添加，保护数据纯洁性！
        if (hasExistingMark) {
          return false;
        }
        
        if (dispatch) {
          const mark = this.type.create({ id });
          tr.addMark(from, to, mark);
        }
        return true;
      },
      removeQuestionHighlight: (id: string) => ({ tr, state, dispatch }) => {
        const { selection } = state;
        const { empty, from, to } = selection;
        if (empty) return false;

        if (dispatch) {
          state.doc.nodesBetween(from, to, (node, pos) => {
            // 1. 处理文本节点上的高亮标记
            if (node.isText) {
              const mark = node.marks.find(m => m.type === this.type && m.attrs.id === id);
              if (mark) {
                tr.removeMark(Math.max(pos, from), Math.min(pos + node.nodeSize, to), mark);
              }
            }
            // 2. 处理内联节点（段落锚点、句子黑方块等）上的高亮标记
            else if (node.isInline && node.marks) {
              const mark = node.marks.find(m => m.type === this.type && m.attrs.id === id);
              if (mark) {
                // 使用 removeMark 清除内联节点上的高亮标记
                tr.removeMark(pos, pos + node.nodeSize, mark);
              }
            }
          });
        }
        return true;
      },
    };
  },
});

/**
 * 🚀 数据转换协议 (针对 Mark 的特殊处理)
 * 注意：Mark 通常在 transformer.ts 的递归中通过 markDefMap 处理，
 * 这里的策略供主提取引擎在 convertChildrenToTiptap 中分发使用。
 */
registerTransformer('questionHighlight', {
  // 从后端 MarkDef 还原回 Tiptap Mark
  toTiptap: (def) => ({
    type: 'questionHighlight',
    attrs: { id: def._key }
  }),
  // 从 Tiptap Mark 转换回后端 MarkDef 结构
  toPortableText: (node) => ({
    _type: 'questionHighlight',
    _key: node.attrs?.id
  })
});