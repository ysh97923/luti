import { activeContour, contourBand } from './contour';
import type { Obstacle, VerticalAlign } from './layout';
export const isOverlay = (wrap:any) => wrap?.mode==='in-front' || wrap?.mode==='behind';

export function imageObstacle(attrs:any,frame:{left:number;top:number;width:number;height:number},containerWidth:number,src?:string): Obstacle {
  const {wrap}=attrs,margin=wrap.margin;
  const points=activeContour(wrap,src);
  const imageHeight=frame.width/attrs.size.aspectRatio;
  const left=frame.left-margin.left,right=frame.left+frame.width+margin.right;
  const top=frame.top-margin.top,bottom=frame.top+frame.height+margin.bottom;
  return {left,right,top,bottom,interval:(lineTop,lineBottom)=>{
    if(wrap.mode==='top-bottom')return [0,containerWidth];
    let span:[number,number] | null=[left,right];
    if(wrap.mode==='tight') {
      const band=contourBand(points,(lineTop-frame.top-margin.bottom)/imageHeight,(lineBottom-frame.top+margin.top)/imageHeight);
      span=band?[frame.left+band[0]*frame.width-margin.left,frame.left+band[1]*frame.width+margin.right]:null;
      if(frame.height>imageHeight && lineBottom>frame.top+imageHeight-margin.top && lineTop<bottom)span=[left,right];
    }
    if(!span)return null;
    return [wrap.side==='right'?0:span[0],wrap.side==='left'?containerWidth:span[1]];
  }};
}

export function paragraphLayoutSettings(value:any) {
  return {spaceBefore:typeof value?.spaceBefore==='number' && Number.isFinite(value.spaceBefore)?Math.max(0,Math.min(1000,value.spaceBefore)):0,
    leftIndent:typeof value?.leftIndent==='number' && Number.isFinite(value.leftIndent)?Math.max(0,Math.min(0.9,value.leftIndent)):0,
    verticalAlign: (['top','middle','bottom'].includes(value?.verticalAlign) ? value.verticalAlign : 'top') as VerticalAlign};
}
export function paragraphLayoutStyle(value:any) {
  if(!value)return {};
  const {spaceBefore,leftIndent}=paragraphLayoutSettings(value);
  return {'--wxe-paragraph-before':`${spaceBefore}px`,'--wxe-paragraph-indent':`${leftIndent*100}%`};
}
