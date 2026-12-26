<template>
  <node-view-wrapper as="span" class="toefl-square-wrapper">
    <span
      class="square-icon"
      :class="{ 'is-selected': selected }"
      @click="handleClick"
      title="句子插入题位置"
      contenteditable="false"
    >
      [■ <span>{{ node.attrs.id }}</span>]
    </span>
  </node-view-wrapper>
</template>

<script setup>
import { NodeViewWrapper, nodeViewProps } from "@tiptap/vue-3";

const props = defineProps(nodeViewProps);

const handleClick = () => {
  window.dispatchEvent(
    new CustomEvent("editor-square-clicked", {
      detail: { id: props.node.attrs.id },
    })
  );
};
</script>

<style scoped>
.toefl-square-wrapper {
  display: inline-block;
  margin: 0 4px;
}
.square-icon {
  cursor: pointer;
  font-size: 14px;
  color: #000;
  transition: color 0.2s;
  padding: 0 2px;
}
.square-icon span{
  color: #eb6b59;
}
/* .square-icon:hover, .square-icon.is-selected { color: #3b82f6; } */
</style>
