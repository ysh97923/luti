import type { Editor } from '@tiptap/core';
import { closeHistory } from '@tiptap/pm/history';

export function changeStructure(editor: Editor, operation: string) {
  const entries: Array<{node:any;pos:number}> = [];
  editor.state.doc.descendants((node,pos)=>entries.push({node,pos}));
  const paragraph=entries.find(entry=>entry.node.attrs._key==='layout-paragraph-1')!;
  const second=entries.find(entry=>entry.node.attrs._key==='layout-paragraph-2')!;
  const image=entries.find(entry=>entry.node.type.name==='freeLayoutImage')!;
  const before=editor.getJSON();
  editor.view.dispatch(closeHistory(editor.state.tr));
  if (operation==='split') editor.chain().setTextSelection(paragraph.pos+40).splitBlock().run();
  if (operation==='merge') editor.chain().setTextSelection(second.pos+1).joinBackward().run();
  if (operation==='delete-anchor') editor.view.dispatch(editor.state.tr.delete(paragraph.pos,paragraph.pos+paragraph.node.nodeSize));
  if (operation==='delete-image') editor.view.dispatch(editor.state.tr.delete(image.pos+1,image.pos+image.node.nodeSize-1));
  if (operation==='clear-text') {
    const tr=editor.state.tr;
    entries.filter(entry=>['paragraph','heading'].includes(entry.node.type.name)).reverse().forEach(entry=>tr.delete(entry.pos,entry.pos+entry.node.nodeSize));
    editor.view.dispatch(tr);
  }
  const after=editor.getJSON();
  editor.commands.undo();
  return {before,after,undone:editor.getJSON()};
}
