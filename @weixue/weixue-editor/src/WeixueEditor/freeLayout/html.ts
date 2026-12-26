import './styles.css';
import { mountReadOnlyLayout } from './readOnlyLayout';

/** HTML 只携带布局身份与尺寸，不在元数据中复制正文、图片资产或答案。 */
export function layoutMetadata(value: any) {
  return {_type:value._type,_key:value._key,_version:value._version,content:Array.isArray(value.content)?value.content.map((block:any)=>
    block._type==='freeLayoutImage'?{_type:block._type,_key:block._key,_version:block._version,anchorKey:block.anchorKey,placement:block.placement,size:block.size,wrap:block.wrap,content:[{_type:'image',caption:block.content?.[0]?.caption || ''}]}:{_type:block._type,_key:block._key,style:block.style || 'normal',...(block.layoutParagraph?{layoutParagraph:block.layoutParagraph}:{}),...(block.styles?.textAlign?{styles:{textAlign:block.styles.textAlign}}:{})}):[]};
}
export interface FreeLayoutMount { refresh(): void; destroy(): void }
const mounts=new WeakMap<HTMLElement,FreeLayoutMount>();
/** 宿主显式挂载；重复挂载替换旧实例，旧句柄不会销毁新实例。 */
export function mountFreeLayout(root: HTMLElement): FreeLayoutMount {
  mounts.get(root)?.destroy();
  let destroyed=false;
  let diagnostics: Array<() => void> = [];
  let mounted: Array<ReturnType<typeof mountReadOnlyLayout>>=[];
  const refresh=()=>{
    if(destroyed)return;
    mounted.forEach(item=>item.destroy());mounted=[];
    diagnostics.forEach(clear=>clear());diagnostics=[];
    const elements=[...(root.matches('[data-free-layout-meta]')?[root]:[]),...root.querySelectorAll<HTMLElement>('[data-free-layout-meta]')];
    for(const element of elements) {
      try { mounted.push(mountReadOnlyLayout(element,JSON.parse(element.dataset.freeLayoutMeta || 'null'))); }
      catch {
        const original=element.getAttribute('data-layout-error');
        element.setAttribute('data-layout-error','布局元数据无效，已保留原文。');
        diagnostics.push(()=>{if(original===null)element.removeAttribute('data-layout-error');else element.setAttribute('data-layout-error',original);});
      }
    }
  };
  const handle={refresh,destroy:()=>{
    if(destroyed)return;destroyed=true;mounted.forEach(item=>item.destroy());mounted=[];
    diagnostics.forEach(clear=>clear());diagnostics=[];
    if(mounts.get(root)===handle)mounts.delete(root);
  }};
  mounts.set(root,handle);refresh();return handle;
}
