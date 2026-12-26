import { activeContour, detectContour, imageFingerprint, rectangleContour, validContour, type ContourPoint } from './contour';
import { isOverlay } from './wrapping';

interface Options {
  dom:HTMLElement; controls:HTMLElement; actions:HTMLElement;
  current:()=>any; editable:()=>boolean;
  commit:(attrs:Record<string,any>)=>void;
  preview:(attrs:Record<string,any> | null)=>void;
}

export function createWrappingControls({dom,controls,actions,current,editable,commit,preview}:Options) {
  const button=(label:string,parent:HTMLElement,action:()=>void)=>{
    const b=document.createElement('button');b.type='button';b.textContent=label;b.setAttribute('aria-label',label);parent.append(b);
    b.addEventListener('click',()=>{if(editable())action();});return b;
  };
  const panel=document.createElement('div');panel.className='wxe-wrap-panel';panel.hidden=true;controls.append(panel);
  const toggle=button('布局选项',actions,()=>{panel.hidden=!panel.hidden;sync();});toggle.className='wxe-wrap-toggle';toggle.title='布局选项';
  toggle.innerHTML='<svg aria-hidden="true" viewBox="0 0 20 20"><path d="M2 4h16M2 8h3m10 0h3M2 12h3m10 0h3M2 16h16"/><rect x="7" y="7" width="6" height="6" rx="1"/></svg>';
  const modes=document.createElement('div');modes.className='wxe-wrap-modes';panel.append(modes);
  const modeButtons=new Map<string,HTMLButtonElement>();
  let request=0,destroyed=false,editing=false,points:ContourPoint[]=[],dragCancel:(()=>void)|undefined;
  const message=document.createElement('div');message.className='wxe-wrap-message';message.setAttribute('role','status');
  const src=()=>current()?.firstChild?.attrs.src || '';
  const savePoints=(next:ContourPoint[])=>{
    if(!validContour(next)){message.textContent='轮廓不能交叉或重叠，请调整顶点';return false;}
    const wrap=current()?.attrs.wrap;if(!wrap)return false;
    commit({wrap:{...wrap,mode:'tight',contour:{points:next,source:imageFingerprint(src())}}});message.textContent='';return true;
  };
  const auto=async(pendingWrap?:any)=>{
    const id=++request,source=src(),before=current()?.attrs.wrap;
    if(!source){if(pendingWrap){commit({wrap:pendingWrap});sync();}message.textContent='请先插入图片，或手动编辑环绕顶点';return;}
    message.textContent='正在识别透明轮廓…';
    try {
      const next=await detectContour(source);
      if(destroyed || id!==request || source!==src() || !editable() || current()?.attrs.wrap!==before)return;
      savePoints(next);sync();
    }catch(error){if(!destroyed && id===request){if(pendingWrap && source===src() && current()?.attrs.wrap===before && editable()){commit({wrap:pendingWrap});sync();}message.textContent=error instanceof Error?error.message:'识别失败，可手动编辑环绕顶点';}}
  };
  for(const [mode,label,path] of [
    ['rectangular-both','四周型','M2 4h20M2 8h3m14 0h3M2 12h3m14 0h3M2 16h3m14 0h3M2 20h20'],
    ['tight','紧密型','M2 4h20M2 8h5m10 0h5M2 12h3m14 0h3M2 16h5m10 0h5M2 20h20'],
    ['top-bottom','上下型','M2 4h20M2 20h20'],
    ['in-front','置于文字上方','M2 4h20M2 8h5m10 0h5M2 12h3m14 0h3M2 16h5m10 0h5M2 20h20'],
    ['behind','置于文字下方','M2 4h20M2 8h20M2 12h20M2 16h20M2 20h20'],
  ]) {
    const b=button(label,modes,()=>{
      request++;dragCancel?.();editing=false;
      const wrap=current()?.attrs.wrap;if(!wrap)return;
      if(mode==='tight' && !wrap.contour)void auto({...wrap,mode});
      else {commit({wrap:{...wrap,mode}});sync();}
    });
    b.dataset.wrapMode=mode;b.innerHTML=`<svg aria-hidden="true" viewBox="0 0 24 24"><path d="${path}"/><path d="M10 7h4l3 9H7Z"/></svg><span>${label}</span>`;modeButtons.set(mode,b);
  }
  const row=document.createElement('label');row.textContent='文字环绕侧';panel.append(row);
  const side=document.createElement('select');side.setAttribute('aria-label','文字环绕侧');row.append(side);
  for(const [value,label] of [['both','两侧'],['left','仅左侧'],['right','仅右侧']]){const o=document.createElement('option');o.value=value;o.textContent=label;side.append(o);}
  side.addEventListener('change',()=>{if(editable()){request++;commit({wrap:{...current().attrs.wrap,side:side.value}});sync();}});
  const tools=document.createElement('div');tools.className='wxe-wrap-tools';panel.append(tools);
  const edit=button('编辑环绕顶点',tools,()=>{
    request++;dragCancel?.();editing=!editing;
    if(editing){commit({wrap:{...current().attrs.wrap,mode:'tight'}});points=activeContour(current().attrs.wrap,src()).map(p=>({...p}));}
    message.textContent='';sync();
  });edit.dataset.wrapEdit='';
  button('识别透明轮廓',tools,()=>void auto());
  button('重置为矩形',tools,()=>{request++;dragCancel?.();savePoints(rectangleContour());sync();});
  const help=document.createElement('p');help.textContent='拖动顶点调整范围；点击边上的 + 加点，选中顶点按 Delete 删点，Esc 取消拖动。';help.className='wxe-wrap-help';panel.append(help);
  panel.append(message);
  const follow=document.createElement('p');follow.className='wxe-wrap-follow';follow.textContent='随所在段落移动';panel.append(follow);

  const ns='http://www.w3.org/2000/svg';
  const hit=document.createElementNS(ns,'svg');hit.classList.add('wxe-wrap-hit');hit.setAttribute('viewBox','0 0 1 1');hit.setAttribute('preserveAspectRatio','none');
  const polygon=document.createElementNS(ns,'polygon');hit.append(polygon);dom.insertBefore(hit,controls);
  polygon.addEventListener('pointerdown',()=>{if(editable())dom.focus();});
  const overlay=document.createElement('div');overlay.className='wxe-contour-editor';overlay.hidden=true;controls.append(overlay);
  const outline=document.createElementNS(ns,'svg');outline.setAttribute('viewBox','0 0 1 1');outline.setAttribute('preserveAspectRatio','none');
  const line=document.createElementNS(ns,'polygon');outline.append(line);overlay.append(outline);
  let vertices:HTMLButtonElement[]=[],edges:HTMLButtonElement[]=[];
  const draw=()=>{
    line.setAttribute('points',points.map(p=>`${p.x},${p.y}`).join(' '));
    if(vertices.length!==points.length) {
      vertices.forEach(v=>v.remove());edges.forEach(v=>v.remove());vertices=[];edges=[];
      points.forEach((_,index)=>{
        const vertex=button(`环绕顶点 ${index+1}`,overlay,()=>{});vertex.textContent='';vertex.className='wxe-contour-vertex';vertex.dataset.contourVertex=String(index);vertices.push(vertex);
        vertex.addEventListener('keydown',event=>{
          if(!editable())return;
          if(event.key==='Delete' || event.key==='Backspace') {
            event.preventDefault();event.stopPropagation();request++;
            if(points.length>3 && savePoints(points.filter((_,i)=>i!==index)))sync();
          }else if(['ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].includes(event.key)) {
            event.preventDefault();event.stopPropagation();request++;
            const next=points.map(p=>({...p})),amount=event.shiftKey?0.02:0.005;
            next[index].x=Math.max(0,Math.min(1,next[index].x+(event.key==='ArrowLeft'?-amount:event.key==='ArrowRight'?amount:0)));
            next[index].y=Math.max(0,Math.min(1,next[index].y+(event.key==='ArrowUp'?-amount:event.key==='ArrowDown'?amount:0)));
            if(savePoints(next))sync();
          }
        });
        vertex.addEventListener('pointerdown',event=>{
          if(event.button!==0 || !editable())return;
          event.preventDefault();event.stopPropagation();request++;dragCancel?.();vertex.focus();
          const original=points.map(p=>({...p})),rect=overlay.getBoundingClientRect();
          let active=true;vertex.setPointerCapture(event.pointerId);
          const finish=(apply:boolean)=>{
            if(!active)return;active=false;
            vertex.removeEventListener('pointermove',move);vertex.removeEventListener('pointerup',up);vertex.removeEventListener('pointercancel',abort);vertex.removeEventListener('lostpointercapture',abort);document.removeEventListener('keydown',key);
            if(vertex.hasPointerCapture(event.pointerId))vertex.releasePointerCapture(event.pointerId);
            const result=points;points=original;dragCancel=undefined;preview(null);
            if(apply)savePoints(result);sync();
          };
          const move=(event:PointerEvent)=>{
            points=points.map((p,i)=>i===index?{x:Math.max(0,Math.min(1,(event.clientX-rect.left)/rect.width)),y:Math.max(0,Math.min(1,(event.clientY-rect.top)/rect.height))}:p);
            const valid=validContour(points);overlay.dataset.invalid=String(!valid);draw();
            if(valid)preview({wrap:{...current().attrs.wrap,mode:'tight',contour:{points,source:imageFingerprint(src())}}});
          };
          const up=()=>finish(true),abort=()=>finish(false),key=(event:KeyboardEvent)=>{if(event.key==='Escape'){event.preventDefault();event.stopPropagation();finish(false);}};
          dragCancel=abort;vertex.addEventListener('pointermove',move);vertex.addEventListener('pointerup',up);vertex.addEventListener('pointercancel',abort);vertex.addEventListener('lostpointercapture',abort);document.addEventListener('keydown',key);
        });
        const edge=button(`添加环绕顶点 ${index+1}`,overlay,()=>{
          if(points.length>=256)return;request++;
          const a=points[index],b=points[(index+1)%points.length],next=[...points];next.splice(index+1,0,{x:(a.x+b.x)/2,y:(a.y+b.y)/2});
          if(savePoints(next))sync();
        });edge.textContent='+';edge.className='wxe-contour-add';edges.push(edge);
      });
    }
    points.forEach((p,i)=>{
      const b=points[(i+1)%points.length];
      vertices[i].style.left=`${p.x*100}%`;vertices[i].style.top=`${p.y*100}%`;
      edges[i].style.left=`${(p.x+b.x)*50}%`;edges[i].style.top=`${(p.y+b.y)*50}%`;
    });
  };
  function sync() {
    const node=current();if(!node)return;
    const wrap=node.attrs.wrap,tight=wrap.mode==='tight';
    dom.dataset.wrapMode=wrap.mode;
    toggle.setAttribute('aria-expanded',String(!panel.hidden));
    modeButtons.forEach((button,mode)=>button.setAttribute('aria-pressed',String(mode===wrap.mode)));
    side.value=wrap.side || 'both';side.disabled=wrap.mode==='top-bottom' || isOverlay(wrap);
    tools.querySelectorAll('button').forEach(button=>button.disabled=isOverlay(wrap));
    // Let CSS use the final decorated width, rather than an intermediate NodeView width.
    hit.style.aspectRatio=String(node.attrs.size.aspectRatio);overlay.style.aspectRatio=String(node.attrs.size.aspectRatio);
    hit.style.height='auto';overlay.style.height='auto';
    polygon.setAttribute('points',activeContour(wrap,src()).map(p=>`${p.x},${p.y}`).join(' '));hit.style.display=tight?'block':'none';
    editing=editing && tight;overlay.hidden=!editing;help.hidden=!editing;
    edit.textContent=editing?'完成顶点编辑':'编辑环绕顶点';edit.setAttribute('aria-pressed',String(editing));
    if(editing && !dragCancel){points=activeContour(wrap,src()).map(p=>({...p}));delete overlay.dataset.invalid;draw();}
  }
  const resize=new ResizeObserver(()=>sync());resize.observe(dom);
  const escape=(event:KeyboardEvent)=>{if(event.key==='Escape' && !dragCancel){editing=false;panel.hidden=true;sync();}};
  dom.addEventListener('keydown',escape);
  return {sync,isDragging:()=>!!dragCancel,cancel:()=>dragCancel?.(),destroy:()=>{destroyed=true;request++;dragCancel?.();resize.disconnect();dom.removeEventListener('keydown',escape);}};
}
