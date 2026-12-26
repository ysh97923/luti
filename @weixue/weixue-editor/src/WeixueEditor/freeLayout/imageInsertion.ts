import { Extension } from '@tiptap/core';
import { appendImageAtParagraph } from './commands';

declare module '@tiptap/core' {
  interface Commands<ReturnType> {
    contextualImage: {
      /** Optional contextual insertion; false lets the image toolbar use its default. */
      insertImagePlaceholder: () => ReturnType;
    };
  }
}

/** The core image toolbar only knows this command, not the container protocol. */
export const FreeLayoutImageInsertion = Extension.create<{isEnabled: () => boolean}>({
  name: 'freeLayoutImageInsertion',
  addOptions: () => ({isEnabled: () => false}),
  addCommands() {
    return {
      insertImagePlaceholder: () => ({ editor, tr, dispatch }) => {
        if (!this.options.isEnabled()) return false;
        const { $from, $to } = tr.selection;
        if (!$from.sameParent($to)) return false;
        let paragraphPos: number | undefined;
        if ($from.depth >= 2 && $from.node($from.depth - 1).type.name === 'freeLayoutContainer') {
          if (['paragraph', 'heading'].includes($from.parent.type.name)) paragraphPos = $from.before();
          else if ($from.parent.type.name === 'freeLayoutImage') {
            const containerPos = $from.before($from.depth - 1);
            $from.node($from.depth - 1).forEach((node, offset) => {
              if (['paragraph', 'heading'].includes(node.type.name) && node.attrs._key === $from.parent.attrs.anchorKey) paragraphPos = containerPos + 1 + offset;
            });
          }
        }
        if (paragraphPos === undefined || !editor.isEditable || !editor.schema.nodes.image) return false;
        if (dispatch) {
          if (!appendImageAtParagraph(editor, tr, paragraphPos, true)) return false;
          tr.scrollIntoView();
          editor.view.focus();
        }
        return true;
      },
    };
  },
});
