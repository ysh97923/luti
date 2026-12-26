import type { Editor } from '@tiptap/core';
import { NodeSelection, TextSelection, type Transaction } from '@tiptap/pm/state';
import { closeHistory } from '@tiptap/pm/history';
import type { EditorSelectionHandle, WeixueToolbarContext } from '../plugin/types';
import { createLayoutKey } from './protocol';
import { freeLayoutKey } from './editorLayout';
import type { VerticalAlign } from './layout';

export function isSelectionInFreeLayout(editor: Editor) {
  const {$from}=editor.state.selection;
  for(let depth=$from.depth;depth>0;depth--) if($from.node(depth).type.name==='freeLayoutContainer')return true;
  return false;
}

function selectedLayoutParagraphs(editor: Editor) {
  const { $from, from, to, empty } = editor.state.selection;
  let depth = $from.depth;
  while (depth > 0 && $from.node(depth).type.name !== 'freeLayoutContainer') depth--;
  if (!depth) return null;
  const container = $from.node(depth);
  const containerPos = $from.before(depth);
  if (to > containerPos + container.nodeSize - 1) return null;
  const images = new Set<string>();
  const paragraphs: Array<{ pos: number; node: typeof container }> = [];
  container.forEach((node, offset) => {
    if (node.type.name === 'freeLayoutImage') images.add(node.attrs.anchorKey);
    if (!['paragraph', 'heading'].includes(node.type.name)) return;
    const pos = containerPos + 1 + offset;
    if (empty ? from >= pos && from <= pos + node.nodeSize : to > pos && from < pos + node.nodeSize) {
      paragraphs.push({ pos, node });
    }
  });
  return { paragraphs, images };
}

export function setFreeLayoutVerticalAlign(editor: Editor, align: VerticalAlign) {
  const selected = selectedLayoutParagraphs(editor);
  if (!selected?.paragraphs.length) return 'invalid-selection' as const;
  if (selected.paragraphs.some(({ node }) => !selected.images.has(node.attrs._key))) return 'no-image' as const;
  const tr = editor.state.tr;
  for (const { pos, node } of selected.paragraphs) {
    tr.setNodeMarkup(pos, undefined, {
      ...node.attrs,
      layoutParagraph: { ...(node.attrs.layoutParagraph || {}), verticalAlign: align },
    });
  }
  editor.view.dispatch(tr.scrollIntoView());
  editor.view.focus();
  return 'applied' as const;
}

export function isFreeLayoutVerticalAlign(editor: Editor, align: VerticalAlign) {
  const selected = selectedLayoutParagraphs(editor);
  return !!selected?.paragraphs.length && selected.paragraphs.every(({ node }) =>
    selected.images.has(node.attrs._key) && (node.attrs.layoutParagraph?.verticalAlign || 'top') === align);
}
export function insertEmptyContainer(toolbar: WeixueToolbarContext, selection: EditorSelectionHandle) {
  if(!toolbar.ready || !toolbar.restoreSelection(selection) || !toolbar.editor){toolbar.releaseSelection(selection);return false;}
  if(isSelectionInFreeLayout(toolbar.editor)){toolbar.releaseSelection(selection);return false;}
  const editor = toolbar.editor;
  toolbar.releaseSelection(selection);
  if (!editor.state.selection.$from.sameParent(editor.state.selection.$to)) return false;
  const type = editor.schema.nodes.freeLayoutContainer;
  if (!type) return false;
  const key = createLayoutKey();
  const container = type.create({_key:key,_version:1}, editor.schema.nodes.paragraph.create({_key:createLayoutKey()}));
  const tr = closeHistory(editor.state.tr).replaceSelectionWith(container);
  let position: number | undefined;
  tr.doc.descendants((node, pos) => { if (node.type === type && node.attrs._key === key) position = pos; });
  if (position === undefined) return false;
  // 插在已有段落旁时，默认选区可能留在原段落；显式进入新容器。
  tr.setSelection(TextSelection.near(tr.doc.resolve(position + 2)));
  editor.view.dispatch(tr.scrollIntoView());
  editor.view.focus();
  return true;
}
export function wrapSelectedParagraphs(toolbar: WeixueToolbarContext, selection: EditorSelectionHandle) {
  if(!toolbar.ready || !toolbar.restoreSelection(selection) || !toolbar.editor){toolbar.releaseSelection(selection);return false;}
  toolbar.releaseSelection(selection);
  const editor=toolbar.editor;
  const {$from,$to,empty}=editor.state.selection;
  if(empty || isSelectionInFreeLayout(editor) || $from.depth!==$to.depth || $from.depth<1 || $from.node($from.depth-1)!==$to.node($to.depth-1))return false;
  const from=$from.before();
  const endAtNextBlockStart=$to.parentOffset===0 && $to.pos>$from.pos;
  const to=endAtNextBlockStart?$to.before():$to.after();
  if(to<=from)return false;
  const content=editor.state.doc.slice(from,to).content;
  let valid=true;content.forEach(node=>{if(!['paragraph','heading'].includes(node.type.name))valid=false;});
  if(!valid)return false;
  const node=editor.schema.nodes.freeLayoutContainer.create({_key:createLayoutKey(),_version:1},content);
  const tr=closeHistory(editor.state.tr).replaceWith(from,to,node);
  tr.setSelection(TextSelection.near(tr.doc.resolve(from+2)));
  editor.view.dispatch(tr);editor.view.focus();return true;
}
export function insertAnchoredImage(toolbar: WeixueToolbarContext, selection: EditorSelectionHandle) {
  if(!toolbar.ready || !toolbar.restoreSelection(selection) || !toolbar.editor){toolbar.releaseSelection(selection);return false;}
  toolbar.releaseSelection(selection);
  const editor=toolbar.editor;
  const {$from,empty}=editor.state.selection;
  if(!empty || !editor.schema.nodes.image || $from.depth<2 || $from.node($from.depth-1).type.name!=='freeLayoutContainer' || !['paragraph','heading'].includes($from.parent.type.name))return false;
  return insertImageAtParagraph(editor, $from.before());
}

/** Resolve a current paragraph, never a stale selection or a guessed document offset. */
export function insertImageAtParagraph(editor: Editor, pos: number, select = false) {
  const tr=editor.state.tr;
  if(!appendImageAtParagraph(editor,tr,pos,select))return false;
  editor.view.dispatch(tr.scrollIntoView());
  editor.view.focus();return true;
}

export function appendImageAtParagraph(editor: Editor, tr: Transaction, pos: number, select = false) {
  if (!editor.isEditable || !editor.schema.nodes.image) return false;
  const paragraph=tr.doc.nodeAt(pos), $pos=tr.doc.resolve(pos);
  if (!paragraph || !['paragraph','heading'].includes(paragraph.type.name) || $pos.parent.type.name!=='freeLayoutContainer') return false;
  const anchorKey=paragraph.attrs._key;
  const layout=freeLayoutKey.getState(editor.state);
  const anchor=layout?.paragraphs.find(p=>p.pos===pos);
  const anchorTop=anchor?.anchorTop ?? anchor?.top ?? 0;
  const keys=new Set<string>();
  $pos.parent.forEach(child=>{if(child.type.name==='freeLayoutImage')keys.add(child.attrs._key);});
  const bottom=Math.max(0,...(layout?.images.filter(image=>keys.has(image.key)).map(image=>image.bottom) || []));
  const image=editor.schema.nodes.image.create({_key:createLayoutKey(),src:'',status:'success',width:'100%',height:'auto',display:'block'});
  const wrapper=editor.schema.nodes.freeLayoutImage.create({_key:createLayoutKey(),_version:1,anchorKey,placement:{xRatio:0.7,offsetY:Math.max(0,bottom-anchorTop)},size:{widthRatio:0.3,aspectRatio:1.5}},image);
  const at=pos+paragraph.nodeSize;
  closeHistory(tr).insert(at,wrapper);
  if(select)tr.setSelection(NodeSelection.create(tr.doc,at+1));
  return true;
}

/** Remove layout semantics while preserving logical blocks and image business data. */
export function unwrapLayoutContainer(editor: Editor, pos: number, expectedKey: string) {
  if (editor.isDestroyed || !editor.isEditable) return false;
  const container=editor.state.doc.nodeAt(pos);
  if(container?.type.name!=='freeLayoutContainer' || container.attrs._key!==expectedKey)return false;
  const paragraph=editor.schema.nodes.paragraph;
  const content: any[]=[];
  container.forEach(child=>{
    if(child.type.name==='freeLayoutImage') {
      if(child.content.size)content.push(paragraph.create({_key:createLayoutKey()},child.content));
    } else content.push(child);
  });
  if(!content.length)content.push(paragraph.create({_key:createLayoutKey()}));
  const tr=closeHistory(editor.state.tr).replaceWith(pos,pos+container.nodeSize,content);
  tr.setSelection(TextSelection.near(tr.doc.resolve(Math.min(pos+1,tr.doc.content.size))));
  editor.view.dispatch(tr.scrollIntoView());
  editor.view.focus();
  return true;
}

export function relinkLayoutImage(editor: Editor, imageKey: string, anchorKey: string) {
  let target: {pos:number;node:any} | undefined;
  editor.state.doc.descendants((container,pos)=>{
    if(container.type.name!=='freeLayoutContainer')return true;
    let anchors=0;container.forEach(node=>{if(['paragraph','heading'].includes(node.type.name) && node.attrs._key===anchorKey)anchors++;});
    if(anchors!==1)return false;
    container.forEach((node,offset)=>{if(node.type.name==='freeLayoutImage' && node.attrs._key===imageKey)target={node,pos:pos+1+offset};});
    return false;
  });
  if(!target)return false;
  const {node,pos}=target;
  if(node.attrs.anchorKey===anchorKey)return true;
  editor.view.dispatch(closeHistory(editor.state.tr).setNodeMarkup(pos,undefined,{...node.attrs,anchorKey,placement:{...node.attrs.placement,offsetY:0}}));
  return true;
}
