<template>
  <div
      class="WXE-toolbar-item"
      @click="handleInsertSquare"
      title="插入句子插入方块 [■]"
  >
    <span class="WXE-icon">■</span>
    <span v-if="showLabel" class="WXE-label">插入方块</span>
  </div>
</template>

<script setup lang="ts">
import { inject, computed } from 'vue';
import { generateSquareId } from '../../utils/idGenerator';

// 注入编辑器实例
const editor = inject<any>('editor');
const injectedShowLabel = inject<any>('showLabel', { value: true });
const showLabel = computed(() => injectedShowLabel?.value);

/**
 * 逻辑：调用 insertSquare 指令
 */
const handleInsertSquare = () => {
  if (!editor.value) return;

  // 生成序号ID (例如 sq-001)
  const squareId = generateSquareId(editor.value);

  // 调用 insertSquare 命令
  editor.value.chain().focus().insertSquare(squareId).run();
};
</script>

<style scoped lang="scss">
/*.WXE-toolbar-item {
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
    font-size: 14px;
    color: #1e293b;
    font-weight: bold;
    border: 1px solid #cbd5e1;
    width: 18px;
    height: 18px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: #fff;
    border-radius: 2px;
  }

  .WXE-label {
    font-size: 13px;
  }
}*/
</style>