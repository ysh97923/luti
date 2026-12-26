<template>
  <div class="WXE-toolbar-item" @mousedown="insertVideoPlaceHolder" title="插入视频">
    <svg class="WXE-icon-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
      <rect x="3" y="5" width="18" height="14" rx="2" ry="2" />
      <path d="m10 9 5 3-5 3V9Z" />
    </svg>
    <span v-if="showLabel" class="WXE-label">视频</span>
  </div>
</template>

<script setup lang="ts">
import { computed, inject } from 'vue';

const editor = inject<any>('editor');
const injectedShowLabel = inject<any>('showLabel', { value: true });
const showLabel = computed(() => injectedShowLabel?.value);

const insertVideoPlaceHolder = () => {
  if (!editor.value) return;

  const focusPos = editor.value.isFocused ? undefined : 'end';

  editor.value.chain().focus(focusPos).insertContent({
    type: 'video',
    attrs: {
      status: 'idle',
      source: 'upload',
      src: null,
      url: null,
      asset: null,
      alignment: 'center',
      width: 'auto',
      height: 'auto',
      caption: '',
    },
  }).run();
};
</script>
