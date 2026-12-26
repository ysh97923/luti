import { Node, mergeAttributes } from '@tiptap/core';
import { VueNodeViewRenderer } from '@tiptap/vue-3';
import WordBlankNode from '../../nodes/WordBlankNode.vue';
import { registerTransformer } from '../../utils/transformerRegistry';

// ============================================================
// 1. Tiptap Node 定义
//    业务含义：造句题"词汇整词挖空"节点
//    与 blank（字符格插空）的区别：
//      - blank:     字母级粒度，可部分挖空（"en___ronm___"）
//      - wordBlank: 词级粒度，整个词变成一个输入框（[________]）
// ============================================================
export const WordBlank = Node.create({
  name: 'wordBlank',
  inline: true,
  group: 'inline',
  atom: true,
  draggable: true,

  addAttributes() {
    return {
      // 节点唯一 ID（用于渲染端绑定答题数据）
      id: { default: null },
      // 教研设置的原词（冗余存储，用于查看答案/还原文本）
      original: { default: '' },
    };
  },

  parseHTML() {
    return [
      {
        tag: 'span[data-type="word-blank"]',
        getAttrs: (node) => {
          const el = node as HTMLElement;
          return {
            id: el.getAttribute('data-id') || null,
            original: el.getAttribute('data-original') || '',
          };
        },
      },
    ];
  },

  renderHTML({ HTMLAttributes }) {
    const { id, original, ...restAttrs } = HTMLAttributes;
    return [
      'span',
      mergeAttributes(restAttrs, {
        'data-type': 'word-blank',
        'data-id': id || '',
        'data-original': original || '',
      }),
    ];
  },

  addNodeView() {
    return VueNodeViewRenderer(WordBlankNode);
  },

  addCommands() {
    return {
      // 插入一个新的词汇挖空节点
      insertWordBlank:
        (options: { id: string; original: string }) =>
        ({ chain }: any) => {
          return chain()
            .insertContent({ type: 'wordBlank', attrs: options })
            .run();
        },

      // 根据 ID 更新已有节点的 original
      updateWordBlank:
        (options: { id: string; original: string }) =>
        ({ tr, state, dispatch }: any) => {
          let found = false;
          state.doc.nodesBetween(0, state.doc.content.size, (node: any, pos: number) => {
            if (found) return;
            if (node.type.name === 'wordBlank' && node.attrs.id === options.id) {
              if (dispatch) {
                tr.setNodeMarkup(pos, undefined, { ...node.attrs, original: options.original });
              }
              found = true;
            }
          });
          return found;
        },
    };
  },
});

// ============================================================
// 2. 向调度中心注册双向转换策略
// ============================================================
registerTransformer('wordBlank', {
  /**
   * 数据回显：后端 → Tiptap
   *
   * 后端格式：
   * { _type: 'wordBlank', id: 'wb-xxx', original: 'environment' }
   */
  toTiptap: (child) => ({
    type: 'wordBlank',
    attrs: {
      id: child.id,
      original: child.original || '',
    },
  }),

  /**
   * 数据保存：Tiptap → 后端
   */
  toPortableText: (node) => ({
    _type: 'wordBlank',
    id: node.attrs?.id,
    original: node.attrs?.original || '',
  }),
});
