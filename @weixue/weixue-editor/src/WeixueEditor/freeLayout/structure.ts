import { Extension } from '@tiptap/core';
import { Plugin, PluginKey } from '@tiptap/pm/state';
import { Mapping } from '@tiptap/pm/transform';
import type { Node as PMNode } from '@tiptap/pm/model';
import { createLayoutKey } from './protocol';
import { freeLayoutKey } from './editorLayout';
const isAnchor = (node: PMNode) => ['paragraph','heading'].includes(node.type.name);
function children(container: PMNode, pos: number) {
  const values: Array<{node:PMNode;pos:number}> = [];
  container.forEach((node,offset)=>values.push({node,pos:pos+1+offset}));
  return values;
}

/** 正文结构与关联图片作为同一可撤销操作维护，导入的坏引用不自动改写。 */
export const FreeLayoutStructure = Extension.create({
  name:'freeLayoutStructure',
  addProseMirrorPlugins() {
    return [new Plugin({
      key:new PluginKey('freeLayoutStructure'),
      filterTransaction(tr) {
        if (!tr.docChanged) return true;
        let valid=true;
        tr.doc.descendants(node => {
          if (node.type.name==='freeLayoutImage' && (node.childCount>1 || node.childCount===1 && node.firstChild?.type.name!=='image')) valid=false;
        });
        return valid;
      },
      appendTransaction(transactions,oldState,newState) {
        if (!transactions.some(tr=>tr.docChanged)) return;
        const tr=newState.tr;
        const map=new Mapping(); transactions.forEach(transaction=>map.appendMapping(transaction.mapping));
        const previous=new Map<string,{node:PMNode;pos:number}>();
        oldState.doc.descendants((node,pos)=>{if(node.type.name==='freeLayoutContainer')previous.set(node.attrs._key,{node,pos});});
        const oldLayout=freeLayoutKey.getState(oldState);
        const containers: Array<{node:PMNode;pos:number}> = [];
        newState.doc.descendants((node,pos)=>{if(node.type.name==='freeLayoutContainer')containers.push({node,pos});});
        for (const container of containers.reverse()) {
          const entries=children(container.node,container.pos);
          const anchors=entries.filter(entry=>isAnchor(entry.node));
          if (!anchors.length) {
            const paragraph=newState.schema.nodes.paragraph.create({_key:createLayoutKey()});
            const pos=container.pos+container.node.nodeSize-1;
            tr.insert(pos,paragraph); anchors.push({node:paragraph,pos});
          }
          const before=previous.get(container.node.attrs._key);
          const oldEntries=before?children(before.node,before.pos):[];
          for (const image of entries.filter(entry=>entry.node.type.name==='freeLayoutImage').reverse()) {
            if (!image.node.childCount) {tr.delete(image.pos,image.pos+image.node.nodeSize);continue;}
            if (anchors.some(anchor=>anchor.node.attrs._key===image.node.attrs.anchorKey)) continue;
            const oldImage=oldEntries.find(entry=>entry.node.attrs._key===image.node.attrs._key && entry.node.type.name==='freeLayoutImage');
            const oldAnchor=oldEntries.find(entry=>entry.node.attrs._key===oldImage?.node.attrs.anchorKey && isAnchor(entry.node));
            if (!oldImage || !oldAnchor) continue;
            // Only carry an image when its original paragraph was actually removed/merged.
            // An explicit reference edit (including undoing a repair) must remain reversible.
            if (anchors.some(anchor=>anchor.node.attrs._key===oldAnchor.node.attrs._key)) continue;
            // 图片仍存在、原先引用合法且正文发生了可映射的结构变动，才自动承接。
            const mappedResult=map.mapResult(oldAnchor.pos+1,1);
            const mapped=mappedResult.pos;
            const merged=!mappedResult.deletedAcross && anchors.find(anchor=>mapped>anchor.pos && mapped<anchor.pos+anchor.node.nodeSize);
            const target=merged || anchors.find(anchor=>anchor.pos>=mapped) || anchors.at(-1)!;
            let offsetY=image.node.attrs.placement.offsetY;
            if (merged) {
              const oldTarget=oldEntries.find(entry=>entry.node.attrs._key===target.node.attrs._key);
              const anchorLayout=oldLayout?.paragraphs.find(p=>p.pos===oldAnchor.pos);
              const targetLayout=oldLayout?.paragraphs.find(p=>p.pos===oldTarget?.pos);
              if(anchorLayout && targetLayout) offsetY=Math.max(0,offsetY+anchorLayout.top-targetLayout.top);
            }
            tr.setNodeMarkup(image.pos,undefined,{...image.node.attrs,anchorKey:target.node.attrs._key,placement:{...image.node.attrs.placement,offsetY}});
          }
        }
        return tr.docChanged?tr:undefined;
      },
    })];
  },
});
