<template>
  <NodeViewWrapper
    as="span"
    class="business-blank-bar"
    :class="[`is-${node.attrs.appearance}`, `is-${node.attrs.width}`]"
    :data-id="node.attrs.id"
    contenteditable="false"
    @click="handleClick"
  >
    <span class="business-blank-bar__line" aria-hidden="true"></span>
  </NodeViewWrapper>
</template>

<script setup lang="ts">
import { NodeViewWrapper, nodeViewProps } from "@tiptap/vue-3";

const props = defineProps(nodeViewProps);

const handleClick = () => {
  props.extension.options.onClick?.({
    id: props.node.attrs.id,
    appearance: props.node.attrs.appearance,
    width: props.node.attrs.width,
    position: props.getPos(),
  });
};
</script>

<style scoped>
.business-blank-bar {
  display: inline-flex;
  min-width: 72px;
  height: 1.25em;
  box-sizing: border-box;
  align-items: flex-end;
  margin: 0 4px;
  vertical-align: baseline;
  cursor: pointer;
}

.business-blank-bar.is-small { min-width: 48px; }
.business-blank-bar.is-medium { min-width: 96px; }
.business-blank-bar.is-large { min-width: 144px; }
.business-blank-bar__line { width: 100%; border-bottom: 2px solid #7c3aed; }
.business-blank-bar.is-box { border: 1px solid #7c3aed; border-radius: 4px; }
.business-blank-bar.is-box .business-blank-bar__line { border-bottom: 0; }
</style>
