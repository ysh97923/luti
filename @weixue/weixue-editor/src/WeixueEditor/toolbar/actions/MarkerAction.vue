<template>
  <div
      class="WXE-toolbar-item"
      @click="handleInsertMarker"
      title="插入段落锚点 (📍)"
  >
    <span class="WXE-icon">📍</span>
    <span v-if="showLabel" class="WXE-label">段落锚点</span>
  </div>
</template>

<script setup lang="ts">
import { inject, computed } from 'vue';
import { generateParagraphId } from '../../utils/idGenerator';

// 🚀 核心：从 PtEditor.vue 注入的编辑器实例
const editor = inject<any>('editor');
const injectedShowLabel = inject<any>('showLabel', { value: true });
const showLabel = computed(() => injectedShowLabel?.value);

/**
 * 逻辑：生成唯一 ID 并调用 TipTap 命令插入节点
 */
const handleInsertMarker = () => {
  if (!editor.value) return;

  // 1. 生成符合业务逻辑的 ID
  const markerId = generateParagraphId(editor.value);

  // 2. 调用在 paragraphMarker.ts 中 addCommands 定义的指令
  // 使用 chain().focus() 确保插入后编辑器依然获得焦点
  editor.value.chain().focus().insertParagraphMarker(markerId).run();
};
</script>

<style scoped lang="scss">
/* 样式复用通用按钮样式，或者根据需要自定义 */
.WXE-toolbar-item {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 0 10px;
  height: 32px;
  cursor: pointer;
  border-radius: 6px;
  transition: all 0.2s ease;
  color: #475569;
  user-select: none;

  &:hover {
    background-color: #f1f5f9;
    color: #1e293b;
  }

  .WXE-icon {
    font-size: 16px;
  }

  .WXE-label {
    font-size: 13px;
  }
}
</style>