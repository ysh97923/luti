<template>
  <div class="WXE-toolbar-item" @mousedown="insertAudioPlaceHolder" title="插入音频">
    <svg class="WXE-icon-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
      <path d="M9 18V5l12-2v13" />
      <circle cx="6" cy="18" r="3" />
      <circle cx="18" cy="16" r="3" />
    </svg>
    <span v-if="showLabel" class="WXE-label">音频</span>
  </div>
</template>

<script setup lang="ts">
import { computed, inject } from 'vue';

const editor = inject<any>('editor');
const injectedShowLabel = inject<any>('showLabel', { value: true });
const showLabel = computed(() => injectedShowLabel?.value);

const insertAudioPlaceHolder = () => {
  if (!editor.value) return;

  const focusPos = editor.value.isFocused ? undefined : 'end';

  editor.value.chain().focus(focusPos).insertContent({
    type: 'audio',
    attrs: {
      status: 'idle',
      src: null,
      asset: null,
      alignment: 'center',
      width: 'auto',
    },
  }).run();
};
</script>
