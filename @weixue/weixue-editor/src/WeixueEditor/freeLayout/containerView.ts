import type { NodeViewRendererProps } from '@tiptap/core';
import { closeHistory } from '@tiptap/pm/history';
import { Selection } from '@tiptap/pm/state';
import { unwrapLayoutContainer } from './commands';
import { createParagraphControls } from './paragraphControls';

/** Chrome sits outside the measured content box; the body shares its origin and width. */
export function createLayoutContainerView({ editor, node, getPos }: NodeViewRendererProps) {
  const dom = document.createElement('section');
  dom.className = 'wxe-free-layout-container wxe-layout-editor-region';
  dom.dataset.freeLayoutContainer = node.attrs._key;
  const contentDOM = document.createElement('div');
  contentDOM.className = 'wxe-layout-body';
  const chrome = document.createElement('div');
  chrome.className = 'wxe-layout-region-bar';
  chrome.contentEditable = 'false';
  const label = document.createElement('span');
  label.textContent = '图文区域';
  const actions = document.createElement('span');
  actions.className = 'wxe-layout-region-actions';
  const unwrap = document.createElement('button');
  unwrap.type = 'button';
  unwrap.className = 'wxe-layout-unwrap-region';
  unwrap.dataset.layoutUnwrapRegion = '';
  unwrap.textContent = '解除布局';
  unwrap.title = '保留正文和图片，转换为普通内容';
  unwrap.setAttribute('aria-label', '解除自由布局并保留内容');
  unwrap.addEventListener('mousedown', event => event.preventDefault());
  unwrap.addEventListener('click', () => {
    const pos = getPos();
    if (typeof pos === 'number') unwrapLayoutContainer(editor, pos, node.attrs._key);
  });
  const remove = document.createElement('button');
  remove.type = 'button';
  remove.className = 'wxe-layout-delete-region';
  remove.dataset.layoutDeleteRegion = '';
  remove.textContent = '删除区域';
  remove.title = '删除图文区域及其中的内容';
  remove.setAttribute('aria-label', '删除图文区域');
  remove.addEventListener('mousedown', event => event.preventDefault());
  remove.addEventListener('click', () => {
    if (editor.isDestroyed || !editor.isEditable) return;
    const pos = getPos();
    if (typeof pos !== 'number') return;
    const current = editor.state.doc.nodeAt(pos);
    if (current?.type !== node.type || current.attrs._key !== node.attrs._key) return;
    const tr = closeHistory(editor.state.tr).delete(pos, pos + current.nodeSize);
    tr.setSelection(Selection.near(tr.doc.resolve(Math.min(pos, tr.doc.content.size))));
    editor.view.dispatch(tr.scrollIntoView());
    editor.view.focus();
  });
  const picker=document.createElement('select');picker.className='wxe-layout-image-picker';picker.setAttribute('aria-label','选择图片');
  picker.addEventListener('change',()=>{
    const pos=getPos();if(typeof pos!=='number' || !editor.isEditable)return;
    const current=editor.state.doc.nodeAt(pos);let target:number|undefined;
    current?.forEach((image,offset)=>{if(image.type.name==='freeLayoutImage' && image.attrs._key===picker.value)target=pos+1+offset;});
    if(target!==undefined){editor.commands.setNodeSelection(target);(editor.view.nodeDOM(target) as HTMLElement)?.focus();}
    picker.value='';
  });
  actions.append(picker,createParagraphControls(editor,dom,()=>{const pos=getPos();return typeof pos==='number'?pos:undefined;}),unwrap, remove);
  chrome.append(label, actions);
  const hint = document.createElement('span');
  hint.className = 'wxe-layout-empty-hint'; hint.contentEditable = 'false';
  hint.textContent = '输入或粘贴正文，使用工具栏插入图片';
  dom.append(chrome, contentDOM, hint);
  const sync = () => {
    picker.replaceChildren();const placeholder=document.createElement('option');placeholder.value='';placeholder.textContent='选择图片';picker.append(placeholder);
    let count=0;
    const labels:Record<string,string>={'in-front':'文字上方',behind:'文字下方',tight:'紧密型','top-bottom':'上下型','rectangular-both':'四周型'};
    node.forEach(image=>{if(image.type.name!=='freeLayoutImage')return;const option=document.createElement('option');option.value=image.attrs._key;option.textContent=`图片 ${++count} · ${labels[image.attrs.wrap?.mode] || '四周型'}`;picker.append(option);});
    picker.hidden=count===0;picker.disabled=!editor.isEditable;
    hint.hidden = node.childCount !== 1 || node.firstChild?.type.name !== 'paragraph' || !!node.firstChild.content.size;
    chrome.hidden = !editor.isEditable;
    unwrap.disabled = !editor.isEditable;
    remove.disabled = !editor.isEditable;
  };
  sync();
  return { dom, contentDOM,
    update(next: typeof node) { if (next.type !== node.type) return false; node = next; dom.dataset.freeLayoutContainer = node.attrs._key; sync(); return true; },
    stopEvent: (event: Event) => chrome.contains(event.target as globalThis.Node),
    ignoreMutation: (mutation: any) => mutation.type !== 'selection' && !contentDOM.contains(mutation.target),
  };
}
