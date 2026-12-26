import { h } from 'vue';
import FreeLayoutRenderer from './FreeLayoutRenderer.vue';
import './styles.css';

export function renderFreeLayoutVue(value: any, context: {renderChildren: (values: any[]) => any}) {
  return value._type === 'freeLayoutContainer'
    ? h(FreeLayoutRenderer, {value, context})
    : h('div', {'data-free-layout-image':value._key,'data-wrap-mode':value.wrap?.mode || 'rectangular-both',class:'wxe-free-layout-image'},context.renderChildren(value.content || []));
}
