import { registerTransformer } from '../utils/transformerRegistry';
import type { PortableTextTransformer } from '../plugin/types';
import { inspectFreeLayout, type PortableValue } from './protocol';

const invalid = (value: unknown) => inspectFreeLayout(value).find(issue => issue.severity === 'error');
const preserve = (value: any, _code: string, _message: string) => ({type:'unsupportedBlock',attrs:{portableType:value._type,rawValue:value}});
const transformers: PortableTextTransformer[] = [
      {
        portableType: 'freeLayoutContainer', tiptapType: 'freeLayoutContainer', kind: 'node', keyed: true,
        toTiptap: (value, context) => {
          const issue = invalid(value);
          if (issue) return preserve(value,issue.code,issue.message);
          const content = context.convertChildren(value.content, 'block');
          if (!content.some(node => ['paragraph','heading'].includes(node.type || ''))) content.push({type:'paragraph',attrs:{_key:context.createKey()}});
          return {type:'freeLayoutContainer',attrs:{_key:value._key,_version:1,source:{...value,content:undefined}},content};
        },
        toPortableText: (node, context) => ({ ...node.attrs?.source, _type: 'freeLayoutContainer', _key: node.attrs?._key, _version: node.attrs?._version, content: context.convertChildren(node.content || [], 'block') }),
      },
      {
        portableType: 'freeLayoutImage', tiptapType: 'freeLayoutImage', kind: 'node', keyed: true,
        toTiptap: (value, context) => {
          const issue = invalid(value);
          if (issue) return preserve(value,issue.code,issue.message);
          if (context.hasNodeType?.('image') === false) return preserve(value,'LAYOUT_IMAGE_DEPENDENCY_MISSING','图片扩展未启用，保留布局图片原始内容');
          return { type: 'freeLayoutImage', attrs: {
          source: {...value},
          _key: value._key, _version: value._version, anchorKey: value.anchorKey,
          placement: value.placement, size: value.size, wrap: value.wrap,
        }, content: context.convertChildren(value.content, 'inline') };
        },
        toPortableText: (node, context) => {
          const {source, ...attrs} = node.attrs || {};
          const isImage = (value: unknown): value is PortableValue => !!value && typeof value === 'object' && (value as PortableValue)._type === 'image';
          let content=context.convertChildren(node.content || [],'inline');
          // 上传状态属于运行时。保留已有资产或可重试空图片，绝不持久化临时 blob URL。
          if (!content.some(isImage) && node.content?.[0]?.type === 'image') {
            const image=node.content[0];
            const original=source?.content?.[0];
            const src=original?.src && !String(original.src).startsWith('blob:') ? original.src : null;
            const stable={...image,attrs:{...image.attrs,src,asset:original?.asset ?? null,status:'success'}};
            content=context.convertChildren([stable],'inline');
          }
          if (isImage(content[0]) && source?.content?.[0]) content[0]={...source.content[0],...content[0]};
          return {...source,...attrs,_type:'freeLayoutImage',content};
        },
      },
    ];

for (const transformer of transformers) registerTransformer(transformer.portableType, transformer);
