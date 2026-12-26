<template>
  <node-view-wrapper as="span" class="WXE-content-option-wrapper">
    <span
      class="WXE-content-option-block"
      :data-id="node.attrs.id"
      @click="handleClick"
    >
      <span class="WXE-content-option-id-badge" v-if="node.attrs.id">[{{ node.attrs.id }}] </span>
      <span class="WXE-content-option-content">{{ node.attrs.content }}</span>
    </span>
  </node-view-wrapper>
</template>
<script setup lang="ts">
import { NodeViewWrapper, nodeViewProps } from '@tiptap/vue-3';

const props = defineProps(nodeViewProps);

const handleClick = () => {
  const event = new CustomEvent('editor-content-option-clicked', {
    detail: props.node.attrs
  });
  window.dispatchEvent(event);
};
</script>

<style scoped lang="scss">
.WXE-content-option-wrapper {
  display: inline;
}

.WXE-content-option-block {
  outline: 1px solid #ef4444;
  background-color: #fef2f2;
  color: inherit;
  border-radius: 4px;
  cursor: pointer;
  transition: background-color 0.2s;
  padding: 0 2px;
  box-decoration-break: clone;
  -webkit-box-decoration-break: clone;

  &:hover {
    background-color: #fee2e2;
  }

  .WXE-content-option-id-badge {
    font-weight: bold;
    color: #ef4444;
    margin-right: 2px;
  }

  .WXE-content-option-content {
    font-size: inherit;
  }
}
</style>
