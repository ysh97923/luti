import type { Editor } from '@tiptap/core';
import { EditorState, NodeSelection, TextSelection } from '@tiptap/pm/state';
import { Fragment, Slice } from '@tiptap/pm/model';
import { regeneratePastedContentIdentities, regeneratePastedSliceIdentities } from '../../../WeixueEditor/utils/pastedContentIdentity';
import { repairFreeLayoutPaste } from '../paste';

export function runPasteCases(editor: Editor) {
  const source=editor.getJSON().content![0];
  const input=[source,structuredClone(source)];
  const mappings: any[] = [];
  const repair=(content:any[],map:any) => {mappings.push(...map);return repairFreeLayoutPaste(content,{mappings:map,editor});};
  const copied=regeneratePastedContentIdentities(input,editor.state.doc,repair);
  const originalSlice=new Slice(Fragment.fromJSON(editor.schema,input),0,0);
  const native=regeneratePastedSliceIdentities(originalSlice,editor.state.doc,repair).content.toJSON();
  const picture=source.content!.find(node => node.type==='freeLayoutImage')!;
  const standalone=regeneratePastedContentIdentities([picture],editor.state.doc,repair);
  const outside=EditorState.create({doc:editor.schema.nodes.doc.create(null,editor.schema.nodes.paragraph.create())});
  const rejected=regeneratePastedContentIdentities([picture],outside.doc,(content,map) => repairFreeLayoutPaste(content,{mappings:map,editor:{state:outside} as Editor}));
  return {input,copied,native,mappings,standalone,target:editor.state.selection.$from.parent.attrs._key,rejected};
}

export function copyContainerAndPaste(editor: Editor) {
  const end=editor.state.doc.content.size;
  editor.view.dispatch(editor.state.tr.insert(end,editor.schema.nodes.paragraph.create()));
  editor.view.dispatch(editor.state.tr.setSelection(NodeSelection.create(editor.state.doc,0)));
  const data=new DataTransfer();
  editor.view.dom.dispatchEvent(new ClipboardEvent('copy',{bubbles:true,cancelable:true,clipboardData:data}));
  editor.view.dispatch(editor.state.tr.setSelection(TextSelection.create(editor.state.doc,editor.state.doc.content.size-1)));
  const before=editor.getJSON();
  editor.view.dom.dispatchEvent(new ClipboardEvent('paste',{bubbles:true,cancelable:true,clipboardData:data}));
  const after=editor.getJSON();
  editor.commands.undo();
  return {before,after,undone:editor.getJSON(),clipboardTypes:Array.from(data.types)};
}

export function copyPartialAndPaste(editor: Editor, kind: 'image'|'text'|'container', native: boolean, outside: boolean) {
  const source=editor.state.doc.firstChild!;
  let picturePos=0,paragraphPos=0;
  source.forEach((node,offset)=>{if(node.type.name==='freeLayoutImage')picturePos=offset+1;if(node.attrs._key==='layout-paragraph-1')paragraphPos=offset+1;});
  const selected=kind==='container'?NodeSelection.create(editor.state.doc,0):kind==='image'?NodeSelection.create(editor.state.doc,picturePos):TextSelection.create(editor.state.doc,paragraphPos+1,paragraphPos+10);
  editor.view.dispatch(editor.state.tr.setSelection(selected));
  const clipboard=new DataTransfer();editor.view.dom.dispatchEvent(new ClipboardEvent('copy',{bubbles:true,cancelable:true,clipboardData:clipboard}));
  if(native){clipboard.clearData('application/x-weixue-editor-portable-text');clipboard.clearData('text/x-weixue-editor-portable-text');}
  if(outside || kind==='container') {
    editor.view.dispatch(editor.state.tr.insert(editor.state.doc.content.size,editor.schema.nodes.paragraph.create()));
    editor.commands.setTextSelection(editor.state.doc.content.size-1);
  }else editor.commands.setTextSelection(paragraphPos+1);
  const before=editor.getJSON();
  editor.view.dom.dispatchEvent(new ClipboardEvent('paste',{bubbles:true,cancelable:true,clipboardData:clipboard}));
  const after=editor.getJSON();
  if(JSON.stringify(after)!==JSON.stringify(before))editor.commands.undo();
  return {before,after,undone:editor.getJSON(),html:clipboard.getData('text/html')};
}
