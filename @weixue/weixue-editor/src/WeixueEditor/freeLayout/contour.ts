export interface ContourPoint { x: number; y: number }
export const rectangleContour = (): ContourPoint[] => [{x:0,y:0},{x:1,y:0},{x:1,y:1},{x:0,y:1}];

export function validContour(points: unknown): points is ContourPoint[] {
  if (!Array.isArray(points) || points.length < 3 || points.length > 256) return false;
  if (points.some(p => !p || !Number.isFinite(p.x) || !Number.isFinite(p.y) || p.x < 0 || p.x > 1 || p.y < 0 || p.y > 1)) return false;
  const cross = (a: ContourPoint,b: ContourPoint,c: ContourPoint) => (b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x);
  const on = (a: ContourPoint,b: ContourPoint,c: ContourPoint) => Math.abs(cross(a,b,c))<1e-10 && c.x>=Math.min(a.x,b.x)-1e-10 && c.x<=Math.max(a.x,b.x)+1e-10 && c.y>=Math.min(a.y,b.y)-1e-10 && c.y<=Math.max(a.y,b.y)+1e-10;
  let area=0;
  for(let i=0;i<points.length;i++) {
    const a=points[i],b=points[(i+1)%points.length];
    if(Math.hypot(a.x-b.x,a.y-b.y)<1e-6)return false;
    area+=a.x*b.y-b.x*a.y;
    for(let j=i+2;j<points.length;j++) {
      if(i===0 && j===points.length-1)continue;
      const c=points[j],d=points[(j+1)%points.length];
      if((cross(a,b,c)*cross(a,b,d)<0 && cross(c,d,a)*cross(c,d,b)<0) || on(a,b,c)||on(a,b,d)||on(c,d,a)||on(c,d,b))return false;
    }
  }
  return Math.abs(area)>1e-5;
}

/** 外轮廓在完整行高带内的投影，保留凹处但不穿越内部孔洞。 */
export function contourBand(points: ContourPoint[], top: number, bottom: number): [number,number] | null {
  const xs:number[]=[];
  for(let i=0;i<points.length;i++) {
    const a=points[i],b=points[(i+1)%points.length];
    if(a.y>=top && a.y<=bottom)xs.push(a.x);
    if(a.y!==b.y)for(const y of [top,bottom]) {
      const t=(y-a.y)/(b.y-a.y);
      if(t>=0 && t<=1)xs.push(a.x+(b.x-a.x)*t);
    }
  }
  return xs.length?[Math.min(...xs),Math.max(...xs)]:null;
}

export function imageFingerprint(src: string): string {
  let hash=2166136261;
  for(let i=0;i<src.length;i++)hash=Math.imul(hash^src.charCodeAt(i),16777619);
  return `${src.length}-${hash>>>0}`;
}

export function activeContour(wrap: any, src?: string): ContourPoint[] {
  const contour=wrap?.contour;
  if(contour && (!src || !contour.source || contour.source===imageFingerprint(src)) && validContour(contour.points))return contour.points;
  return rectangleContour();
}

/** 按水平带保守提取包络；不读取背景颜色、不抠图、不请求外部服务。 */
export function contourFromAlpha(data: Uint8ClampedArray,width:number,height:number): ContourPoint[] | null {
  const left:ContourPoint[]=[],right:ContourPoint[]=[];
  const step=Math.max(1,Math.ceil(height/32));
  for(let y=0;y<height;y+=step) {
    let min=width,max=-1;
    for(let row=y;row<Math.min(y+step,height);row++)for(let x=0;x<width;x++) {
      if(data[(row*width+x)*4+3]>16){min=Math.min(min,x);max=Math.max(max,x);}
    }
    if(max<0)continue;
    const y1=y/height,y2=Math.min(y+step,height)/height;
    left.push({x:Math.max(0,min-1)/width,y:y1},{x:Math.max(0,min-1)/width,y:y2});
    right.push({x:Math.min(width,max+2)/width,y:y1},{x:Math.min(width,max+2)/width,y:y2});
  }
  const points=[...left,...right.reverse()].filter((p,i,all)=>!i || p.x!==all[i-1].x || p.y!==all[i-1].y);
  // 去掉同一直线上的冗余点，降低拖动时的计算开销。
  let changed=true;
  while(changed && points.length>3) {
    changed=false;
    for(let i=0;i<points.length;i++) {
      const a=points[(i+points.length-1)%points.length],b=points[i],c=points[(i+1)%points.length];
      if(Math.abs((b.x-a.x)*(c.y-b.y)-(b.y-a.y)*(c.x-b.x))<1e-10){points.splice(i,1);changed=true;break;}
    }
  }
  return validContour(points)?points:null;
}

export async function detectContour(src:string): Promise<ContourPoint[]> {
  const image=new Image();image.crossOrigin='anonymous';
  await new Promise<void>((resolve,reject)=>{
    const timer=setTimeout(()=>{image.onload=null;image.onerror=null;reject(new Error('图片读取超时，可手动编辑环绕顶点'));},8000);
    image.onload=()=>{clearTimeout(timer);resolve();};
    image.onerror=()=>{clearTimeout(timer);reject(new Error('无法读取图片，请使用允许跨域读取的素材或手动编辑环绕顶点'));};
    image.src=src;
  });
  const scale=Math.min(1,256/Math.max(image.naturalWidth,image.naturalHeight));
  const canvas=document.createElement('canvas');canvas.width=Math.max(1,Math.round(image.naturalWidth*scale));canvas.height=Math.max(1,Math.round(image.naturalHeight*scale));
  const context=canvas.getContext('2d',{willReadFrequently:true})!;
  context.drawImage(image,0,0,canvas.width,canvas.height);
  let pixels:ImageData;
  try{pixels=context.getImageData(0,0,canvas.width,canvas.height);}catch{throw new Error('无法读取图片透明信息，可手动编辑环绕顶点');}
  const points=contourFromAlpha(pixels.data,canvas.width,canvas.height);
  if(!points)throw new Error('未找到有效主体，可手动编辑环绕顶点');
  return points;
}
