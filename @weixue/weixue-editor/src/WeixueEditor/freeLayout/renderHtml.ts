import { layoutMetadata } from './html';
import { escapeAttr } from '../plugin/safeHtml';

export function renderFreeLayoutHtml(value: any, context: {renderChildren: (values: any[]) => string}) {
  const children = context.renderChildren(Array.isArray(value.content) ? value.content : []);
  return value._type === 'freeLayoutContainer'
    ? `<section class="wxe-free-layout-container" data-free-layout-container="${escapeAttr(value._key)}" data-free-layout-meta="${escapeAttr(JSON.stringify(layoutMetadata(value)))}">${children}</section>`
    : `<div class="wxe-free-layout-image" data-wrap-mode="${escapeAttr(value.wrap?.mode || 'rectangular-both')}" data-free-layout-image="${escapeAttr(value._key)}">${children}</div>`;
}
