import { validContour, type ContourPoint } from './contour';
export const FREE_LAYOUT_VERSION = 1 as const;
export interface PortableValue { _type: string; _key?: string; [field: string]: unknown }
export interface FreeLayoutImage extends PortableValue {
  _type: 'freeLayoutImage'; _key: string; _version: 1; anchorKey: string;
  placement: { xRatio: number; offsetY: number };
  size: { widthRatio: number; aspectRatio: number };
  wrap: { mode: 'rectangular-both' | 'tight' | 'top-bottom' | 'in-front' | 'behind'; side?: 'both' | 'left' | 'right'; contour?: { points: ContourPoint[]; source?: string }; margin: { top: number; right: number; bottom: number; left: number } };
  content: [PortableValue & { _type: 'image' }];
}
export interface FreeLayoutContainer extends PortableValue {
  _type: 'freeLayoutContainer'; _key: string; _version: 1; content: PortableValue[];
}
export interface LayoutDiagnostic { code: string; key?: string; path: string; message: string; severity: 'error' | 'warning' }
const record = (value: unknown): value is Record<string, any> => !!value && typeof value === 'object' && !Array.isArray(value);
const key = (value: unknown): value is string => typeof value === 'string' && value.trim().length > 0;
const finite = (value: unknown): value is number => typeof value === 'number' && Number.isFinite(value);
const nonnegative = (value: unknown): value is number => finite(value) && value >= 0;
const ratio = (value: unknown): value is number => finite(value) && value > 0 && value <= 1;

/** 只报告，不钳制、迁移或覆盖导入原值。引用诊断与结构错误分开。 */
export function inspectFreeLayout(value: unknown): LayoutDiagnostic[] {
  const issues: LayoutDiagnostic[] = [];
  const error = (path: string, message: string, code = 'INVALID_LAYOUT_VALUE') => issues.push({code, path, message, severity:'error'});
  if (!record(value)) { error('', '布局数据必须是对象'); return issues; }
  if (value._version !== 1) error('_version', '未知自由布局版本，保留原数据', 'UNSUPPORTED_LAYOUT_VERSION');
  if (!key(value._key)) error('_key', '布局节点缺少稳定身份');
  if (value._type === 'freeLayoutImage') {
    if (!key(value.anchorKey)) error('anchorKey', '图片缺少段落引用');
    if (!record(value.placement) || !nonnegative(value.placement.xRatio) || value.placement.xRatio > 1 || !nonnegative(value.placement.offsetY)) error('placement', '位置必须是有限比例与非负垂直偏移');
    if (!record(value.size) || !ratio(value.size.widthRatio) || !finite(value.size.aspectRatio) || value.size.aspectRatio <= 0) error('size', '尺寸必须是正宽度比例与正宽高比');
    if (!record(value.wrap) || !['rectangular-both','tight','top-bottom','in-front','behind'].includes(value.wrap.mode) || !record(value.wrap.margin) || !['top','right','bottom','left'].every(side => nonnegative(value.wrap.margin[side]))) error('wrap', '绕排模式或四侧间距不合法');
    if(value.wrap?.side!==undefined && !['both','left','right'].includes(value.wrap.side))error('wrap.side','环绕侧不合法');
    if(value.wrap?.contour!==undefined && (!validContour(value.wrap.contour?.points) || (value.wrap.contour.source!==undefined && typeof value.wrap.contour.source!=='string')))error('wrap.contour','环绕轮廓须为 3 至 256 个不自交的归一化顶点');
    if (!Array.isArray(value.content) || value.content.length !== 1 || value.content[0]?._type !== 'image') error('content', '布局图片必须恰好包含一个已有图片');
  } else if (value._type === 'freeLayoutContainer') {
    if (!Array.isArray(value.content)) { error('content', '正文必须是 Portable Text 数组'); return issues; }
    const anchors = new Map<string, number>();
    for (const child of value.content) {
      if (child?._type === 'block' && ['normal','h1','h2','h3','h4','h5','h6'].includes(child.style || 'normal') && key(child._key)) anchors.set(child._key, (anchors.get(child._key) || 0)+1);
    }
    value.content.forEach((child: any, index: number) => {
      if (!record(child) || !key(child._type)) error(`content.${index}`, '正文项必须带有类型');
      if (child?._type === 'freeLayoutContainer') error(`content.${index}`, '第一版不支持嵌套容器，保全整块', 'NESTED_LAYOUT_CONTAINER');
      if (child?._type === 'freeLayoutImage') {
        issues.push(...inspectFreeLayout(child).map(issue => ({...issue, path:`content.${index}.${issue.path}`})));
        if (anchors.get(child.anchorKey) !== 1) issues.push({code:'UNRESOLVED_LAYOUT_ANCHOR',key:child._key,path:`content.${index}.anchorKey`,message:'段落引用不存在或存在歧义，需要显式重新关联',severity:'warning'});
      }
    });
  } else error('_type', '未知布局类型');
  return issues;
}

export function createLayoutKey() { return globalThis.crypto?.randomUUID?.() || `layout-${Date.now().toString(36)}-${Math.random().toString(36).slice(2)}`; }
export function createEmptyLayout(): FreeLayoutContainer {
  return {_type:'freeLayoutContainer',_key:createLayoutKey(),_version:1,content:[{_type:'block',_key:createLayoutKey(),style:'normal',markDefs:[],children:[]}]};
}
export function createLayoutImage(anchorKey: string, image: PortableValue, input: Partial<Pick<FreeLayoutImage,'placement'|'size'|'wrap'>> = {}): FreeLayoutImage {
  const value = {_type:'freeLayoutImage',_key:createLayoutKey(),_version:1,anchorKey,
    placement:{xRatio:0.35,offsetY:0},size:{widthRatio:0.3,aspectRatio:1.5},
    wrap:{mode:'rectangular-both',margin:{top:12,right:16,bottom:12,left:16}},content:[image],...input} as FreeLayoutImage;
  const issues = inspectFreeLayout(value);
  if (issues.length) throw new TypeError(issues.map(issue => issue.message).join('；'));
  return value;
}
