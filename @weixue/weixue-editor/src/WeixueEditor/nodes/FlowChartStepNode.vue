<template>
  <NodeViewWrapper as="div" class="WXE-flow-chart-step">
    <NodeViewContent as="div" class="WXE-flow-chart-step-content" />
  </NodeViewWrapper>
</template>

<script setup lang="ts">
import { NodeViewContent, NodeViewWrapper } from '@tiptap/vue-3';
</script>

<style lang="scss">
.WXE-flow-chart-step {
  position: relative;
  min-height: 38px;
  padding: 8px 12px;
  border: 1px solid #94a3b8;
  background: #fff;
  text-align: center;
  overflow-wrap: anywhere;

  &:not(:last-child) {
    margin-bottom: 30px;

    &::after {
      position: absolute;
      left: 50%;
      bottom: -24px;
      width: 1px;
      height: 17px;
      background: #64748b;
      content: '';
    }

    &::before {
      position: absolute;
      left: calc(50% - 4px);
      bottom: -25px;
      width: 0;
      height: 0;
      border-top: 6px solid #64748b;
      border-right: 4px solid transparent;
      border-left: 4px solid transparent;
      content: '';
    }
  }

  &.ProseMirror-selectednode,
  &:focus-within {
    border-color: #3b82f6;
    box-shadow: 0 0 0 2px #bfdbfe;
  }
}

.WXE-flow-chart-step-content {
  min-height: 22px;
  outline: 0;
}
</style>
