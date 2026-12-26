import { TextSelection, type EditorState } from '@tiptap/pm/state';

/** 首期只编辑普通正文段落（包括分栏内正文），避免覆盖列表和特殊布局编号。 */
export function getParagraphNumberTarget(state: Pick<EditorState, 'selection'>) {
  const { selection } = state;
  const { $from, $to } = selection;
  if (!(selection instanceof TextSelection) || !$from.sameParent($to)) return null;
  if ($from.parent.type.name !== 'paragraph') return null;
  for (let depth = 1; depth < $from.depth; depth += 1) {
    if (!['columns', 'column'].includes($from.node(depth).type.name)) return null;
  }
  return { node: $from.parent, pos: $from.before() };
}
