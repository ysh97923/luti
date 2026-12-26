<template>
  <node-view-wrapper as="span" class="toefl-blank-wrapper">
    <span
      class="blank-container"
      :class="{ 'is-selected': selected }"
      @click="handleClick"
    >
      <span
        v-for="(item, index) in node.attrs.mark"
        :key="index"
        :class="['char-box', { 'is-input': item.is_input }]"
      >
        {{ item.is_input ? "　" : item.value }}
      </span>

      <span v-if="selected && node.attrs.original" class="hover-tooltip">
        原词: {{ node.attrs.original }}
      </span>
    </span>
  </node-view-wrapper>
</template>

<script setup>
import { NodeViewWrapper, nodeViewProps } from "@tiptap/vue-3";

const props = defineProps(nodeViewProps);

const handleClick = () => {
  window.dispatchEvent(
    new CustomEvent("editor-blank-clicked", {
      detail: { ...props.node.attrs },
    }),
  );
};
</script>

<style scoped>
.toefl-blank-wrapper {
  display: inline-block;
  position: relative;
  vertical-align: bottom;
  margin: 0 4px;
}
.blank-container {
  display: inline-flex;
  align-items: flex-end;
  gap: 2px;
  cursor: pointer;
  user-select: none;
  transition: all 0.2s;
  border-radius: 4px;
  padding: 0 2px;
}
.blank-container.is-selected {
  background-color: #fee2e2;
  outline: 2px solid #ef4444;
}

/* 针对有提示字母和无提示字母的区别样式 */
.char-box {
  display: inline-block;
  min-width: 16px;
  text-align: center;
  border-bottom: 2px solid #ef4444;
  padding-bottom: 2px;
  font-weight: bold;
}
.char-box.is-input {
  color: transparent;
} /* 纯输入框，隐藏内容 */
.char-box:not(.is-input) {
  color: #1e293b;
  border-bottom: 2px solid #94a3b8;
} /* 提示字母，黑色字，灰色底线 */

.hover-tooltip {
  position: absolute;
  top: -24px;
  left: 50%;
  transform: translateX(-50%);
  background-color: #1e293b;
  color: white;
  font-size: 12px;
  padding: 2px 6px;
  border-radius: 4px;
  white-space: nowrap;
  pointer-events: none;
  z-index: 10;
}
</style>
