<template>
  <div class="WXE-toolbar-item" @mousedown.prevent="insertImagePlaceHolder" title="插入图片">
    <svg class="WXE-icon-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
      <rect x="3" y="3" width="18" height="18" rx="2" ry="2" />
      <circle cx="8.5" cy="8.5" r="1.5" />
      <polyline points="21 15 16 10 5 21" />
    </svg>
    <span v-if="showLabel" class="WXE-label">图片块</span>
  </div>
</template>

<script setup lang="ts">
import { inject, computed } from 'vue';

const editor = inject<any>('editor');
const injectedShowLabel = inject<any>('showLabel', { value: true });
const showLabel = computed(() => injectedShowLabel?.value);

/**
 * 点击工具栏「图片块」按钮：
 * 在光标处插入一个空的 image 占位节点（status='idle'）。
 *
 * 焦点策略：
 *  - 编辑器已聚焦 → 保持当前光标位置插入
 *  - 编辑器未聚焦 → focus('end') 移到文档末尾后插入，避免默认插到首行
 */
const insertImagePlaceHolder = () => {
  if (!editor.value) return;

  // Optional contextual insertion supplied by an instance extension.
  // Returning false retains the standard image insertion path below.
  if (editor.value.commands.insertImagePlaceholder?.()) return;

  // isFocused 表示编辑器当前是否有焦点
  const focusPos = editor.value.isFocused ? undefined : 'end';

  editor.value.chain().focus(focusPos).insertContent({
    type: 'image',
    attrs: {
      status: 'idle',   // 触发 NodeView 的"占位 UI"模式
      src: null,
      asset: null,
      display: 'block',
      alignment: 'center',
    },
  }).run();
};
</script>