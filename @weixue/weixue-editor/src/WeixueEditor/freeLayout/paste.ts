import type { JSONContent } from '@tiptap/core';
import type { Editor } from '@tiptap/core';
import type { PastedIdentityMapping } from '../plugin/types';
type FreeLayoutPasteContext = {editor: Editor; mappings: readonly PastedIdentityMapping[]};

/** 映射以结构路径限定容器，允许不同容器原本使用相同局部 key。 */
export function repairFreeLayoutPaste(content: JSONContent[], context: FreeLayoutPasteContext): JSONContent[] | null {
  let valid = true;
  const selection = context.editor.state.selection.$from;
  const target = selection.depth > 1 && ['paragraph','heading'].includes(selection.parent.type.name)
    && selection.node(selection.depth-1).type.name === 'freeLayoutContainer' ? selection.parent.attrs._key : null;
  const visit = (node: JSONContent, path: number[], scope?: number[]): JSONContent => {
    const containerScope = node.type === 'freeLayoutContainer' ? path : scope;
    let attrs = node.attrs;
    if (node.type === 'freeLayoutImage') {
      let anchorKey: string | null = null;
      if (scope) {
        const candidates = context.mappings.filter(mapping =>
          mapping.path.length === scope.length+1 && scope.every((part,index) => mapping.path[index]===part)
          && ['paragraph','heading'].includes(mapping.type) && mapping.sourceKey===node.attrs?.anchorKey);
        if (candidates.length===1) anchorKey=candidates[0].targetKey || null;
      } else anchorKey=target;
      if (!anchorKey) valid=false;
      else attrs={...attrs,anchorKey};
    }
    return {...node,...(attrs?{attrs}:{}),...(node.content?{content:node.content.map((child,index)=>visit(child,[...path,index],containerScope))}:{})};
  };
  const next=content.map((node,index)=>visit(node,[index]));
  return valid?next:null;
}
