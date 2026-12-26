import { Node, mergeAttributes } from '@tiptap/core';

export const Column = Node.create({
  name: 'column',
  group: 'block',
  content: 'block+',
  isolating: true,

  addAttributes() {
    return {
      verticalAlign: {
        default: 'top',
        parseHTML: element => element.getAttribute('data-valign') || 'top',
        renderHTML: attributes => {
          if (attributes.verticalAlign === 'top' || !attributes.verticalAlign) {
            return {};
          }
          return { 'data-valign': attributes.verticalAlign };
        },
      },
    };
  },

  parseHTML() {
    return [
      {
        tag: 'div[data-type="column"]',
        contentElement: (element) => {
          return element.querySelector('.wxe-column-inner') || element;
        }
      },
    ];
  },

  renderHTML({ HTMLAttributes }) {
    return ['div', mergeAttributes(HTMLAttributes, { 'data-type': 'column' }), ['div', { class: 'wxe-column-inner' }, 0]];
  },
});
