<template>
  <node-view-wrapper as="span" class="toefl-marker-wrapper">
    <span
      class="marker-icon"
      :class="{ 'is-selected': selected }"
      @click="handleClick"
    >
      📍
      <span class="marker-id">{{ node.attrs.id }}</span>
    </span>
  </node-view-wrapper>
</template>

<script setup>
import { NodeViewWrapper, nodeViewProps } from "@tiptap/vue-3";

const props = defineProps(nodeViewProps);

const handleClick = () => {
  // 抛出全局事件，传递 id
  window.dispatchEvent(
    new CustomEvent("editor-marker-clicked", {
      detail: { id: props.node.attrs.id },
    })
  );
};
</script>

<style scoped>
.toefl-marker-wrapper {
  display: inline-block;
  margin: 0 4px;
  vertical-align: baseline;
}

.marker-icon {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 2px 6px;
  background: #e0e7ff;
  color: #f03a17;
  border-radius: 4px;
  cursor: pointer;
  user-select: none;
  font-weight: bold;
  transition: all 0.2s;
}

.marker-id {
  font-size: 14px;
  font-weight: normal;
  opacity: 0.8;
}
</style>
