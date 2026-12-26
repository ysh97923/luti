import { Extension } from '@tiptap/core';

declare module '@tiptap/core' {
  interface Commands<ReturnType> {
    verticalAlign: {
      /**
       * Set the vertical align attribute
       */
      setVerticalAlign: (alignment: string) => ReturnType;
      /**
       * Unset the vertical align attribute
       */
      unsetVerticalAlign: () => ReturnType;
    };
  }
}

export const VerticalAlign = Extension.create({
  name: 'verticalAlign',

  addOptions() {
    return {
      types: ['textStyle', 'image'],
      alignments: ['top', 'middle', 'bottom', 'baseline', 'text-top', 'text-bottom'],
      defaultAlignment: null,
    };
  },

  addGlobalAttributes() {
    return [
      {
        types: this.options.types,
        attributes: {
          verticalAlign: {
            default: this.options.defaultAlignment,
            parseHTML: element => element.style.verticalAlign || this.options.defaultAlignment,
            renderHTML: attributes => {
              if (attributes.verticalAlign === this.options.defaultAlignment) {
                return {};
              }
              return { style: `vertical-align: ${attributes.verticalAlign}` };
            },
          },
        },
      },
    ];
  },

  addCommands() {
    return {
      setVerticalAlign: (alignment: string) => ({ commands, chain }) => {
        if (!this.options.alignments.includes(alignment)) {
          return false;
        }

        return chain()
          .setMark('textStyle', { verticalAlign: alignment })
          .updateAttributes('image', { verticalAlign: alignment })
          .run();
      },
      unsetVerticalAlign: () => ({ chain }) => {
        return chain()
          .setMark('textStyle', { verticalAlign: null })
          .updateAttributes('image', { verticalAlign: null })
          .removeEmptyTextStyle()
          .run();
      },
    };
  },
});
