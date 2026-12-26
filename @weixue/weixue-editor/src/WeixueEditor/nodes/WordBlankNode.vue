<template>
  <node-view-wrapper as="span" class="word-blank-wrapper">
    <span
      class="word-blank-chip"
      :class="{ 'is-selected': selected }"
      @click="handleClick"
      @mouseenter="isHovered = true"
      @mouseleave="isHovered = false"
    >
      <!-- 空框：直接显示词汇整词 -->
      <span class="blank-underline" :style="{ minWidth: minWidth }">
        <span class="blank-placeholder">{{ node.attrs.original }}</span>
      </span>

      <!-- 鼠标 hover 时显示 ID 提示 -->
      <span v-if="isHovered && node.attrs.id" class="word-tooltip">
        ID: {{ node.attrs.id }}
      </span>
    </span>
  </node-view-wrapper>
</template>

<script setup lang="ts">
import { computed, ref } from "vue";
import { NodeViewWrapper, nodeViewProps } from "@tiptap/vue-3";

const props = defineProps(nodeViewProps);

const isHovered = ref(false);

// 根据原词长度计算输入框最小宽度
const minWidth = computed(() => {
  const len = props.node.attrs.original?.length || 4;
  return `${Math.max(40, len * 10)}px`;
});

// 单击：通知渲染端（学生作答场景），同时通知编辑器端触发编辑弹窗
const handleClick = () => {
  window.dispatchEvent(
    new CustomEvent("editor-word-blank-clicked", {
      // 事件会被所有编辑器实例监听；携带来源实例，避免其他实例也打开弹窗。
      detail: {
        attrs: { ...props.node.attrs },
        editor: props.editor,
      },
    })
  );
};
</script>

<style scoped>
.word-blank-wrapper {
  display: inline-block;
  position: relative;
  vertical-align: bottom;
  margin: 0 3px;
}

.word-blank-chip {
  display: inline-flex;
  align-items: flex-end;
  cursor: pointer;
  user-select: none;
  border-radius: 4px;
  padding: 0 2px;
  transition: all 0.2s;
}

.word-blank-chip.is-selected {
  background-color: #ede9fe;
  outline: 2px solid #7c3aed;
}

/* 输入框主体：下划线样式 */
.blank-underline {
  display: inline-block;
  border-bottom: 2.5px solid #7c3aed;
  padding: 0 4px 2px;
  position: relative;
  transition: border-color 0.2s;
}

/* 括号标记 */
.blank-underline::before {
  content: "[";
  color: #7c3aed;
  font-weight: bold;
  margin-right: 1px;
  font-size: 0.9em;
}
.blank-underline::after {
  content: "]";
  color: #7c3aed;
  font-weight: bold;
  margin-left: 1px;
  font-size: 0.9em;
}

/* 占位内容 */
.blank-placeholder {
  color: #7c3aed;
  font-size: 1em;
  letter-spacing: 0.05em;
  font-weight: 500;
}

.word-blank-chip:hover .blank-underline {
  border-color: #5b21b6;
}

/* 悬停提示：显示原词（教研查看用） */
.word-tooltip {
  position: absolute;
  top: -28px;
  left: 50%;
  transform: translateX(-50%);
  background: #1e293b;
  color: white;
  font-size: 12px;
  padding: 3px 8px;
  border-radius: 5px;
  white-space: nowrap;
  pointer-events: none;
  z-index: 20;
  font-weight: 600;

  /* 小三角 */
  &::after {
    content: "";
    position: absolute;
    top: 100%;
    left: 50%;
    transform: translateX(-50%);
    border: 4px solid transparent;
    border-top-color: #1e293b;
  }
}
</style>
