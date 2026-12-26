export function imageFrame(attrs: any, width: number, anchorTop: number) {
  const imageWidth=Math.min(width,Math.max(1,width*attrs.size.widthRatio));
  const left=Math.min(Math.max(0,width*attrs.placement.xRatio),width-imageWidth);
  return {left,top:anchorTop+attrs.placement.offsetY,width:imageWidth,height:imageWidth/attrs.size.aspectRatio+(attrs.caption?38:0)};
}
export function framesOverlap(a: {left:number;top:number;width:number;height:number},b: {left:number;top:number;width:number;height:number}) {
  return a.left<b.left+b.width-0.5 && a.left+a.width>b.left+0.5 && a.top<b.top+b.height-0.5 && a.top+a.height>b.top+0.5;
}
