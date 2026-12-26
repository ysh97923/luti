import type { Editor, NodeViewRendererProps } from '@tiptap/core';
import { closeHistory } from '@tiptap/pm/history';
import { FREE_LAYOUT_PREVIEW, freeLayoutKey, type LayoutPreview } from './editorLayout';
import { framesOverlap, imageFrame } from './imageGeometry';
import { createWrappingControls } from './wrappingControls';
import { isOverlay } from './wrapping';

const SNAP_DISTANCE = 8;

export function proposeImageLayout(editor: Editor, pos: number, left: number, top: number, widthRatio?: number, snap = true) {
  const node=editor.state.doc.nodeAt(pos);
  const $pos=editor.state.doc.resolve(pos);
  if(node?.type.name!=='freeLayoutImage' || $pos.parent.type.name!=='freeLayoutContainer') return null;
  const containerPos=$pos.before($pos.depth);
  const root=editor.view.nodeDOM(containerPos) as HTMLElement;
  const width=root.clientWidth;
  const layout=freeLayoutKey.getState(editor.state);
  const anchors=layout?.paragraphs.filter(p=>p.pos>containerPos && p.pos<containerPos+$pos.parent.nodeSize) || [];
  if(!anchors.length || !width) return null;
  const size={...node.attrs.size,widthRatio:Math.max(0.05,Math.min(1,widthRatio ?? node.attrs.size.widthRatio))};
  const height=width*size.widthRatio/size.aspectRatio+(node.firstChild?.attrs.caption?38:0);
  top=Math.max(0,Math.min(top,Math.max(0,root.clientHeight-height)));
  left=Math.max(0,Math.min(left,width-width*size.widthRatio));
  let snapX: {name:'left'|'center'|'right';at:number} | undefined;
  let snapY: number | undefined;
  if(snap) {
    const imageWidth=width*size.widthRatio;
    const horizontal: Array<{name:'left'|'center'|'right';left:number;at:number}>=[
      {name:'left',left:0,at:0},
      {name:'center',left:(width-imageWidth)/2,at:width/2},
      {name:'right',left:width-imageWidth,at:width},
    ];
    const nearest=horizontal.sort((a,b)=>Math.abs(a.left-left)-Math.abs(b.left-left))[0];
    if(Math.abs(nearest.left-left)<=SNAP_DISTANCE){left=nearest.left;snapX={name:nearest.name,at:nearest.at};}
    const nearestTop=[0,...anchors.map(anchor=>anchor.anchorTop ?? anchor.top)].sort((a,b)=>Math.abs(a-top)-Math.abs(b-top))[0];
    if(Math.abs(nearestTop-top)<=SNAP_DISTANCE){top=nearestTop;snapY=nearestTop;}
  }
  const anchor=[...anchors].reverse().find(p=>(p.anchorTop ?? p.top)<=top) || anchors[0];
  const anchorTop=anchor.anchorTop ?? anchor.top;
  const attrs={anchorKey:anchor.key,size,placement:{xRatio:left/width,offsetY:Math.max(0,top-anchorTop)}};
  const frame=imageFrame({...node.attrs,...attrs,caption:node.firstChild?.attrs.caption},width,anchorTop);
  let collision=false;
  $pos.parent.forEach(other=>{
    if(other.type.name!=='freeLayoutImage' || other.attrs._key===node.attrs._key || isOverlay(node.attrs.wrap) || isOverlay(other.attrs.wrap)) return;
    const otherAnchor=anchors.find(p=>p.key===other.attrs.anchorKey);
    if(otherAnchor && framesOverlap(frame,imageFrame({...other.attrs,caption:other.firstChild?.attrs.caption},width,otherAnchor.anchorTop ?? otherAnchor.top))) collision=true;
  });
  return {preview:{key:node.attrs._key,attrs} satisfies LayoutPreview,valid:!collision,anchorKey:anchor.key,snapX,snapY};
}

export function createLayoutImageView({editor,node,getPos}: NodeViewRendererProps) {
  const dom=document.createElement('div'); dom.className='wxe-free-layout-image'; dom.dataset.freeLayoutImage=node.attrs._key;
  dom.tabIndex=0;dom.setAttribute('aria-label','布局图片');
  const contentDOM=document.createElement('div'); contentDOM.className='wxe-layout-image-content';dom.append(contentDOM);
  const caption=document.createElement('div');caption.className='wxe-layout-caption';caption.contentEditable='false';dom.append(caption);
  const controls=document.createElement('div');controls.className='wxe-layout-image-controls';controls.contentEditable='false';dom.append(controls);
  const actions=document.createElement('div');actions.className='wxe-layout-image-actions';actions.setAttribute('role','toolbar');actions.setAttribute('aria-label','图片排版');controls.append(actions);
  const status=document.createElement('span');status.className='wxe-layout-image-status';status.setAttribute('role','status');controls.append(status);
  const panel=document.createElement('div');panel.className='wxe-layout-image-panel';panel.hidden=true;controls.append(panel);
  const configureIconButton=(button:HTMLButtonElement,label:string,svg:string)=>{
    button.innerHTML=svg;button.title=label;button.setAttribute('aria-label',label);
  };
  let cancel: (()=>void) | undefined;
  let destroying=false;
  const selected=(value:boolean)=>{
    if(value && editor.isEditable)dom.dataset.layoutSelected='';
    else {delete dom.dataset.layoutSelected;delete dom.dataset.layoutImageTools;panel.hidden=true;}
  };
  const syncSelection=()=>{
    const pos=getPos();if(typeof pos!=='number')return;
    const {from,to}=editor.state.selection;
    selected(from>=pos && to<=pos+node.nodeSize);
  };
  const selectFromPointer=(event:PointerEvent)=>{if(dom.contains(event.target as globalThis.Node))selected(true);else selected(false);};
  document.addEventListener('pointerdown',selectFromPointer,true);
  dom.addEventListener('focus',()=>selected(true));
  dom.addEventListener('keydown',event=>{if(event.key==='Escape' && !cancel && !wrapping.isDragging()){panel.hidden=true;selected(false);}});
  controls.addEventListener('mousedown',event=>{if((event.target as HTMLElement).closest('button'))event.preventDefault();});
  editor.on('selectionUpdate',syncSelection);
  const setPreview=(preview: LayoutPreview | null) => {if(!editor.isDestroyed)editor.view.dispatch(editor.state.tr.setMeta(FREE_LAYOUT_PREVIEW,preview).setMeta('addToHistory',false));};
  const commit=(attrs:Record<string,any>)=>{
    const pos=getPos();if(typeof pos!=='number' || !editor.isEditable)return;
    const current=editor.state.doc.nodeAt(pos);if(current?.attrs._key!==node.attrs._key)return;
    const next={...current.attrs,...attrs};
    if(JSON.stringify(next)!==JSON.stringify(current.attrs))editor.view.dispatch(closeHistory(editor.state.tr).setNodeMarkup(pos,undefined,next));
  };
  const wrapping=createWrappingControls({dom,controls,actions,
    current:()=>{const pos=getPos();return typeof pos==='number'?editor.state.doc.nodeAt(pos):node;},
    editable:()=>!destroying && editor.isEditable,
    commit,preview:attrs=>{
      if(destroying){queueMicrotask(()=>{if(!editor.isDestroyed && freeLayoutKey.getState(editor.state)?.preview?.key===node.attrs._key)setPreview(null);});return;}
      setPreview(attrs?{key:node.attrs._key,attrs}:null);
    },
  });
  // The centre remains available to upload and image-blank controls.
  const handles=[{mode:'move',edge:'',corner:'nw'},...['se','ne','sw'].map(corner=>({mode:'resize',edge:'',corner}))];
  for(const {mode,edge,corner} of handles) {
    const handle=document.createElement('button');handle.type='button';handle.dataset.layoutHandle=mode;
    if(edge)handle.dataset.edge=edge;if(corner)handle.dataset.corner=corner;
    handle.setAttribute('aria-label',mode==='move'?'移动图片':'缩放图片');
    if(mode==='move')handle.innerHTML='<svg aria-hidden="true" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 3v18M3 12h18M8 7l4-4 4 4M8 17l4 4 4-4M7 8l-4 4 4 4M17 8l4 4-4 4"/></svg>';handle.tabIndex=-1;controls.append(handle);
    handle.addEventListener('pointerdown',event=>{
      if(event.button!==0 || !editor.isEditable) return;
      event.preventDefault();event.stopPropagation();cancel?.();wrapping.cancel();selected(true);panel.hidden=true;
      const pos=getPos();if(typeof pos!=='number')return;
      const current=editor.state.doc.nodeAt(pos);if(!current)return;
      const root=dom.closest('[data-free-layout-container]') as HTMLElement;
      const guideX=document.createElement('span');guideX.className='wxe-layout-snap-guide wxe-layout-snap-guide-x';guideX.contentEditable='false';guideX.hidden=true;
      const guideY=document.createElement('span');guideY.className='wxe-layout-snap-guide wxe-layout-snap-guide-y';guideY.contentEditable='false';guideY.hidden=true;
      root.append(guideX,guideY);
      const rect=dom.getBoundingClientRect(),origin=root.getBoundingClientRect();
      const start={x:event.clientX,y:event.clientY,left:rect.left-origin.left,top:rect.top-origin.top,width:rect.width};
      const original={anchorKey:current.attrs.anchorKey,size:current.attrs.size,placement:current.attrs.placement};
      let candidate: ReturnType<typeof proposeImageLayout>=null;
      let active=true;
      handle.setPointerCapture(event.pointerId);
      const finish=(shouldCommit: boolean) => {
        if(!active)return;active=false;
        handle.removeEventListener('pointermove',move);handle.removeEventListener('pointerup',up);handle.removeEventListener('pointercancel',abort);handle.removeEventListener('lostpointercapture',abort);document.removeEventListener('keydown',keyboard);
        if(handle.hasPointerCapture(event.pointerId))handle.releasePointerCapture(event.pointerId);
        guideX.remove();guideY.remove();
        const invalid=shouldCommit && candidate && !candidate.valid;
        delete dom.dataset.layoutInvalid;delete dom.dataset.layoutAnchor;
        if(destroying)queueMicrotask(()=>{if(!editor.isDestroyed && freeLayoutKey.getState(editor.state)?.preview?.key===current.attrs._key)setPreview(null);});
        else setPreview(null);
        cancel=undefined;
        status.textContent=invalid?'此处与另一张图片重叠，已恢复原位置':'';
        if(!shouldCommit || !candidate?.valid || editor.isDestroyed || JSON.stringify(original)===JSON.stringify(candidate.preview.attrs))return;
        commit(candidate.preview.attrs);
      };
      const move=(event: PointerEvent) => {
        const pos=getPos();if(typeof pos!=='number'){finish(false);return;}
        const dx=event.clientX-start.x,dy=event.clientY-start.y;
        let left=start.left+dx,top=start.top+dy,ratio: number | undefined;
        if(mode==='resize') {
          const west=corner.includes('w'),north=corner.includes('n'),aspect=current.attrs.size.aspectRatio;
          const horizontal=dx*(west?-1:1),vertical=dy*(north?-1:1)*aspect;
          const delta=Math.abs(horizontal)>=Math.abs(vertical)?horizontal:vertical;
          const width=Math.max(root.clientWidth*0.05,Math.min(root.clientWidth,start.width+delta));
          ratio=width/root.clientWidth;
          left=start.left-(west?width-start.width:0);
          top=start.top-(north?(width-start.width)/aspect:0);
        }
        candidate=proposeImageLayout(editor,pos,left,top,ratio,mode==='move');
        if(candidate){
          dom.dataset.layoutInvalid=String(!candidate.valid);dom.dataset.layoutAnchor=candidate.anchorKey;
          guideX.hidden=!candidate.snapX;guideY.hidden=candidate.snapY===undefined;
          if(candidate.snapX)guideX.style.left=`${candidate.snapX.at}px`;
          if(candidate.snapY!==undefined)guideY.style.top=`${candidate.snapY}px`;
          const paragraph=freeLayoutKey.getState(editor.state)?.paragraphs.find(p=>p.key===candidate?.anchorKey);const text=paragraph?editor.state.doc.nodeAt(paragraph.pos)?.textContent.slice(0,16):'';
          const snapped=candidate.snapX?` · ${candidate.snapX.name==='left'?'靠左':candidate.snapX.name==='center'?'居中':'靠右'}`:candidate.snapY!==undefined?' · 对齐段落':'';
          status.textContent=candidate.valid?`随段落：${text || '空段落'}${snapped}`:'此处与另一张图片重叠';setPreview(candidate.preview);
        }
      };
      const up=()=>finish(true),abort=()=>finish(false),keyboard=(event:KeyboardEvent)=>{if(event.key==='Escape'){event.preventDefault();finish(false);}};
      cancel=abort;
      handle.addEventListener('pointermove',move);handle.addEventListener('pointerup',up);handle.addEventListener('pointercancel',abort);handle.addEventListener('lostpointercapture',abort);document.addEventListener('keydown',keyboard);
    });
  }
  const alignIcons={
    left:'<svg aria-hidden="true" viewBox="0 0 20 20"><path d="M4 3v14M7 6h9M7 10h6M7 14h9"/></svg>',
    center:'<svg aria-hidden="true" viewBox="0 0 20 20"><path d="M10 3v14M5 6h10M7 10h6M5 14h10"/></svg>',
    right:'<svg aria-hidden="true" viewBox="0 0 20 20"><path d="M16 3v14M4 6h9M7 10h6M4 14h9"/></svg>',
  } as const;
  for(const [alignment,label] of [['left','靠左'],['center','居中'],['right','靠右']] as const) {
    const button=document.createElement('button');button.type='button';button.dataset.layoutAlign=alignment;configureIconButton(button,label,alignIcons[alignment]);actions.append(button);
    button.addEventListener('click',()=>{
      const pos=getPos();if(typeof pos!=='number' || !editor.isEditable)return;
      const root=dom.closest('[data-free-layout-container]') as HTMLElement;
      const rect=dom.getBoundingClientRect(),origin=root.getBoundingClientRect();
      const left=alignment==='left'?0:alignment==='right'?root.clientWidth-rect.width:(root.clientWidth-rect.width)/2;
      const candidate=proposeImageLayout(editor,pos,left,rect.top-origin.top);
      if(candidate?.valid){commit(candidate.preview.attrs);status.textContent='';}
      else status.textContent='此处与另一张图片重叠，请先调整图片位置';
    });
  }
  const settings=document.createElement('button');settings.type='button';settings.className='wxe-layout-settings';configureIconButton(settings,'图文间距','<svg aria-hidden="true" viewBox="0 0 20 20"><rect x="7" y="6" width="6" height="8" rx="1"/><path d="M2 10h3m-1.5-1.5L5 10l-1.5 1.5M18 10h-3m1.5-1.5L15 10l1.5 1.5"/></svg>');actions.append(settings);
  const repair=document.createElement('button');repair.type='button';repair.textContent='重新关联段落';repair.className='wxe-layout-repair';actions.append(repair);
  const imageTools=document.createElement('button');imageTools.type='button';imageTools.dataset.layoutImageToolsToggle='';configureIconButton(imageTools,'图片工具','<svg aria-hidden="true" viewBox="0 0 20 20"><rect x="3" y="4" width="14" height="12" rx="2"/><circle cx="7" cy="8" r="1"/><path d="m4 14 4-4 3 3 2-2 3 3"/></svg>');imageTools.setAttribute('aria-expanded','false');actions.append(imageTools);
  imageTools.addEventListener('click',()=>{
    const pos=getPos();if(typeof pos!=='number')return;
    const open=!dom.hasAttribute('data-layout-image-tools');
    editor.commands.setNodeSelection(pos+1);selected(true);
    if(open)dom.dataset.layoutImageTools='';else delete dom.dataset.layoutImageTools;
    imageTools.setAttribute('aria-expanded',String(open));panel.hidden=true;
  });
  const presets=document.createElement('div');presets.className='wxe-layout-spacing-presets';panel.append(presets);
  const spacingPresets={
    tight:{label:'紧凑',margin:{top:6,right:8,bottom:6,left:8}},
    standard:{label:'标准',margin:{top:12,right:16,bottom:12,left:16}},
    loose:{label:'宽松',margin:{top:20,right:24,bottom:20,left:24}},
  } as const;
  for(const [name,preset] of Object.entries(spacingPresets)) {
    const button=document.createElement('button');button.type='button';button.textContent=preset.label;button.dataset.layoutSpacingPreset=name;presets.append(button);
    button.addEventListener('click',()=>{
      const pos=getPos();if(typeof pos!=='number')return;
      const current=editor.state.doc.nodeAt(pos);if(!current)return;
      commit({wrap:{...current.attrs.wrap,margin:{...preset.margin}}});panel.hidden=true;settings.focus();
    });
  }
  const custom=document.createElement('button');custom.type='button';custom.textContent='自定义';custom.className='wxe-layout-spacing-custom';presets.append(custom);
  const anchor=document.createElement('select');anchor.setAttribute('aria-label','重新关联段落');panel.append(anchor);
  const inputs=new Map<string,HTMLInputElement>();
  const rows:HTMLLabelElement[]=[];
  for(const [side,label] of [['top','上'],['right','右'],['bottom','下'],['left','左']]) {
    const row=document.createElement('label');row.textContent=`${label}侧间距`;
    const input=document.createElement('input');input.type='number';input.min='0';input.step='1';input.setAttribute('aria-label',`${label}侧间距`);row.append(input);panel.append(row);inputs.set(side,input);rows.push(row);
  }
  const apply=document.createElement('button');apply.type='button';apply.textContent='应用';panel.append(apply);
  let repairing=false;
  let customizing=false;
  const validAnchor=()=>{
    const pos=getPos();if(typeof pos!=='number')return true;
    let matches=0;editor.state.doc.resolve(pos).parent.forEach(p=>{if(['paragraph','heading'].includes(p.type.name) && p.attrs._key===node.attrs.anchorKey)matches++;});
    return matches===1;
  };
  const sync=()=>{
    wrapping.sync();
    settings.disabled=isOverlay(node.attrs.wrap);
    caption.textContent=node.firstChild?.attrs.caption || '';caption.hidden=!caption.textContent;
    const valid=validAnchor();repair.hidden=valid;imageTools.hidden=!node.firstChild?.attrs.src || node.firstChild?.attrs.status!=='success';
    dom.dataset.layoutToolbarEdge=node.attrs.placement.xRatio>0.5?'right':'left';
    status.textContent=valid?'':'关联段落已失效，请重新关联';
  };
  const openPanel=(repairMode:boolean)=>{
    const pos=getPos();if(typeof pos!=='number')return;
    const current=editor.state.doc.nodeAt(pos);if(!current)return;
    selected(true);delete dom.dataset.layoutImageTools;imageTools.setAttribute('aria-expanded','false');const wasOpen=!panel.hidden && repairing===repairMode;repairing=repairMode;customizing=false;
    anchor.replaceChildren();
    const placeholder=document.createElement('option');placeholder.value='';placeholder.textContent='请选择图片所在段落';anchor.append(placeholder);
    editor.state.doc.resolve(pos).parent.forEach(paragraph=>{
      if(!['paragraph','heading'].includes(paragraph.type.name))return;
      const option=document.createElement('option');option.value=paragraph.attrs._key;option.textContent=paragraph.textContent.slice(0,24)||'空段落';anchor.append(option);
    });
    anchor.value=validAnchor()?current.attrs.anchorKey:'';anchor.hidden=!repairMode;
    presets.hidden=repairMode;
    rows.forEach(row=>row.hidden=true);
    apply.hidden=!repairMode;
    inputs.forEach((input,side)=>{input.value=String(current.attrs.wrap.margin[side]);});
    panel.hidden=wasOpen;
    if(!panel.hidden)(repairMode?anchor:presets.querySelector('button'))?.focus();
  };
  custom.addEventListener('click',()=>{customizing=true;rows.forEach(row=>row.hidden=false);apply.hidden=false;inputs.get('top')?.focus();});
  settings.addEventListener('click',()=>openPanel(false));repair.addEventListener('click',()=>openPanel(true));
  apply.addEventListener('click',()=>{
    const pos=getPos();if(typeof pos!=='number' || !editor.isEditable)return;
    const current=editor.state.doc.nodeAt(pos);if(!current)return;
    if(repairing){
      let matches=0;editor.state.doc.resolve(pos).parent.forEach(p=>{if(['paragraph','heading'].includes(p.type.name) && p.attrs._key===anchor.value)matches++;});
      if(matches!==1){status.textContent='请选择一个有效段落';return;}
      commit({anchorKey:anchor.value,placement:{...current.attrs.placement,offsetY:0}});
    } else if(customizing) {
      const margin=Object.fromEntries(Array.from(inputs,([side,input])=>[side,Number(input.value)]));
      if([...inputs.values()].some(input=>input.value==='') || Object.values(margin).some(value=>!Number.isFinite(value)||value<0)){status.textContent='间距请输入大于等于 0 的数值';return;}
      commit({wrap:{...current.attrs.wrap,margin}});
    }
    panel.hidden=true;settings.focus();
  });
  panel.addEventListener('keydown',event=>{if(event.key==='Escape'){event.preventDefault();event.stopPropagation();panel.hidden=true;settings.focus();}});
  editor.on('update',sync);
  // getPos is not guaranteed to be available until the view has been mounted.
  queueMicrotask(()=>{if(!destroying){sync();syncSelection();}});
  return {dom,contentDOM,
    selectNode:()=>selected(true),deselectNode:()=>selected(false),
    update(next: typeof node){if(next.type!==node.type)return false;const changed=next!==node;node=next;dom.dataset.freeLayoutImage=next.attrs._key;if(changed)queueMicrotask(()=>{if(!destroying)sync();});return true;},
    stopEvent:(event:Event)=>controls.contains(event.target as globalThis.Node),
    ignoreMutation:(mutation:any)=>mutation.type!=='selection' && !contentDOM.contains(mutation.target),
    destroy:()=>{destroying=true;cancel?.();wrapping.destroy();document.removeEventListener('pointerdown',selectFromPointer,true);editor.off('selectionUpdate',syncSelection);editor.off('update',sync);},
  };
}
