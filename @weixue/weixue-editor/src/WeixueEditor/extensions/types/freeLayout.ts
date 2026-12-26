import { Node } from '@tiptap/core';
import { inspectFreeLayout } from '../../freeLayout/protocol';
import { createLayoutImageView } from '../../freeLayout/interaction';
import { createLayoutContainerView } from '../../freeLayout/containerView';
import '../../freeLayout/transformers';
import '../../freeLayout/styles.css';

export { FreeLayoutStructure } from '../../freeLayout/structure';
export { FreeLayoutExtension } from '../../freeLayout/editorLayout';
export { FreeLayoutImageInsertion } from '../../freeLayout/imageInsertion';

export const FreeLayoutContainerNode = Node.create({
  addNodeView: () => createLayoutContainerView,
  name: 'freeLayoutContainer', group: 'block', content: 'block+', isolating: true,
  addAttributes: () => ({ _key: { default: null }, _version: { default: 1 }, source: { default: null, rendered: false } }),
  parseHTML: () => [{ tag: 'section[data-free-layout-container]', getAttrs: element => ({_key:element.getAttribute('data-free-layout-container'),_version:1}) }],
  renderHTML: ({ node }) => ['section', { 'data-free-layout-container': node.attrs._key, class: 'wxe-free-layout-container' }, 0],
});

export const FreeLayoutImageNode = Node.create({
  addNodeView: () => createLayoutImageView,
  name: 'freeLayoutImage', group: 'block', content: 'inline*', isolating: true,
  addAttributes: () => ({
    source: { default: null, rendered: false },
    _key: { default: null }, _version: { default: 1 }, anchorKey: { default: null },
    placement: { default: { xRatio: 0.35, offsetY: 36 } },
    size: { default: { widthRatio: 0.3, aspectRatio: 1.5 } },
    wrap: { default: { mode: 'rectangular-both', margin: { top: 12, right: 16, bottom: 12, left: 16 } } },
  }),
  parseHTML: () => [{ tag: 'div[data-free-layout-image]', getAttrs: element => {
    try {
      const attrs=JSON.parse(element.getAttribute('data-layout-attrs') || 'null');
      if(!attrs || inspectFreeLayout({...attrs,_type:'freeLayoutImage',content:[{_type:'image'}]}).some(issue=>issue.severity==='error'))return false;
      return attrs;
    } catch {return false;}
  } }],
  renderHTML: ({ node }) => {
    const {source,...attrs}=node.attrs;
    return ['div', { 'data-free-layout-image': node.attrs._key, 'data-layout-attrs':JSON.stringify(attrs), class: 'wxe-free-layout-image' }, 0];
  },
});

