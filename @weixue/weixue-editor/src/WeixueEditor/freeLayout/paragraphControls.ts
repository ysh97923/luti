import type { Editor } from '@tiptap/core';
import { closeHistory } from '@tiptap/pm/history';
import { paragraphLayoutSettings } from './wrapping';

export function createParagraphControls(editor:Editor,root:HTMLElement,getPos:()=>number|undefined) {
  const holder=document.createElement('span');holder.className='wxe-paragraph-controls';
  const button=document.createElement('button');button.type='button';button.textContent='段落排版';button.className='wxe-layout-unwrap-region';holder.append(button);
  const panel=document.createElement('div');panel.className='wxe-paragraph-panel';panel.hidden=true;holder.append(panel);
  const choose=document.createElement('select');choose.setAttribute('aria-label','排版段落');panel.append(choose);
  const inputs=new Map<string,HTMLInputElement>();
  for(const [key,label,max] of [['spaceBefore','段前间距（px）','1000'],['leftIndent','左缩进（%）','90']]) {
    const row=document.createElement('label');row.textContent=label;
    const input=document.createElement('input');input.type='number';input.min='0';input.max=max;input.step='1';input.setAttribute('aria-label',label);row.append(input);panel.append(row);inputs.set(key,input);
  }
  const apply=document.createElement('button');apply.type='button';apply.textContent='应用段落排版';panel.append(apply);
  const error=document.createElement('span');error.setAttribute('role','status');panel.append(error);
  const target=()=>{
    const pos=getPos();if(typeof pos!=='number')return;
    const container=editor.state.doc.nodeAt(pos);let found:{pos:number;attrs:any}|undefined;
    container?.forEach((node,offset)=>{if(['paragraph','heading'].includes(node.type.name)&&node.attrs._key===choose.value)found={pos:pos+1+offset,attrs:node.attrs};});return found;
  };
  const fill=()=>{const settings=paragraphLayoutSettings(target()?.attrs.layoutParagraph);inputs.get('spaceBefore')!.value=String(settings.spaceBefore);inputs.get('leftIndent')!.value=String(Math.round(settings.leftIndent*10000)/100);};
  holder.addEventListener('mousedown',event=>{if((event.target as HTMLElement).closest('button'))event.preventDefault();});
  button.addEventListener('click',()=>{
    if(!editor.isEditable)return;
    panel.hidden=!panel.hidden;button.setAttribute('aria-expanded',String(!panel.hidden));if(panel.hidden)return;
    const pos=getPos();if(typeof pos!=='number')return;
    const container=editor.state.doc.nodeAt(pos),selection=editor.state.selection;
    choose.replaceChildren();let selected='';
    container?.forEach((node,offset)=>{
      if(!['paragraph','heading'].includes(node.type.name))return;
      const option=document.createElement('option');option.value=node.attrs._key;option.textContent=node.textContent.slice(0,28)||'空段落';choose.append(option);
      if(selection.from>=pos+1+offset && selection.from<pos+1+offset+node.nodeSize)selected=node.attrs._key;
    });
    if(selected)choose.value=selected;fill();error.textContent='';
  });
  choose.addEventListener('change',fill);
  apply.addEventListener('click',()=>{
    if(!editor.isEditable)return;
    const selected=target();if(!selected)return;
    if([...inputs.values()].some(input=>input.value==='' || !input.checkValidity())){error.textContent='请输入范围内的有效数值';return;}
    const layoutParagraph={...(selected.attrs.layoutParagraph || {}),spaceBefore:Number(inputs.get('spaceBefore')!.value),leftIndent:Number(inputs.get('leftIndent')!.value)/100};
    editor.view.dispatch(closeHistory(editor.state.tr).setNodeMarkup(selected.pos,undefined,{...selected.attrs,layoutParagraph}));
    panel.hidden=true;button.setAttribute('aria-expanded','false');editor.view.focus();
  });
  panel.addEventListener('keydown',event=>{if(event.key==='Escape'){event.preventDefault();panel.hidden=true;button.focus();}});
  return holder;
}
