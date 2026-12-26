<script lang="ts">
import { defineComponent, h, onBeforeUnmount, onBeforeUpdate, onMounted, onUpdated, ref } from 'vue';
import { mountReadOnlyLayout } from './readOnlyLayout';

export default defineComponent({
  props: { value: { type: Object, required: true }, context: { type: Object, required: true } },
  setup(props) {
    const root = ref<HTMLElement>();
    let mounted: ReturnType<typeof mountReadOnlyLayout> | undefined;
    const mount = () => {
      mounted = mountReadOnlyLayout(root.value!, props.value);
      // 验证页从根 DOM 获取布局诊断，不依赖 Editor 或全局 registry。
      (root.value as any).__probeLayout = mounted.snapshot;
    };
    const clear = () => { mounted?.destroy(); mounted = undefined; };
    onMounted(mount);
    onBeforeUpdate(clear);
    onUpdated(mount);
    onBeforeUnmount(clear);
    return () => h('section', { ref: root, class: 'wxe-free-layout-container', 'data-free-layout-container': props.value._key }, props.context.renderChildren(props.value.content));
  },
});
</script>
