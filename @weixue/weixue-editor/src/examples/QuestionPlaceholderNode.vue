<template>
  <NodeViewWrapper
    as="span"
    class="question-placeholder"
    :class="[`is-${node.attrs.appearance}`, `is-${node.attrs.width}`]"
    :data-id="node.attrs.id"
    :data-label="node.attrs.label"
    contenteditable="false"
    @click="handleClick"
  >
    <span class="question-placeholder__label">{{ node.attrs.label }}</span>
  </NodeViewWrapper>
</template>

<script setup lang="ts">
import { NodeViewWrapper, nodeViewProps } from "@tiptap/vue-3";

const props = defineProps(nodeViewProps);

const handleClick = () => {
  props.extension.options.onClick?.({
    id: props.node.attrs.id,
    label: props.node.attrs.label,
    appearance: props.node.attrs.appearance,
    width: props.node.attrs.width,
    position: props.getPos(),
  });
};
</script>

<style scoped>
.question-placeholder {
  display: inline-flex;
  min-width: 72px;
  min-height: 1.6em;
  box-sizing: border-box;
  align-items: center;
  justify-content: center;
  margin: 0 4px;
  padding: 0 8px;
  vertical-align: baseline;
  color: #7c2d12;
  background: #fff7ed;
  border-bottom: 2px solid #f97316;
  border-radius: 3px;
  cursor: pointer;
  user-select: none;
}

.question-placeholder.is-small { min-width: 72px; }
.question-placeholder.is-medium { min-width: 112px; }
.question-placeholder.is-large { min-width: 168px; }
.question-placeholder.is-box { border: 1px solid #f97316; }
.question-placeholder__label {
  overflow: hidden;
  max-width: 100%;
  text-overflow: ellipsis;
  white-space: nowrap;
  font-size: 12px;
}
</style>
