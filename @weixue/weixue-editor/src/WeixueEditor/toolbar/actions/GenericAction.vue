<!--<template>
  <div
      class="WXE-toolbar-item"
      :class="{ 'is-active': isActive }"
      @click="execute"
      :title="title"
  >
    <span class="WXE-icon-wrapper">{{ icon }}</span>
  </div>
</template>

<script setup lang="ts">
import { computed, inject } from 'vue';

const props = defineProps<{
  name: string;
  command: string;
  icon: string;
  title: string;
}>();

const editor = inject<any>('editor');
const isActive = computed(() => editor.value?.isActive(props.name));

const execute = () => {
  editor.value?.chain().focus()[props.command]().run();
};
</script>-->

<style scoped lang="scss">
/*.WXE-toolbar-item {
  width: 32px;
  height: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  border-radius: 6px; !* 更现代的小圆角 *!
  transition: all 0.2s ease;
  color: #475569; !* 稍微柔和的深灰色 *!
  user-select: none;

  &:hover {
    background-color: #f1f5f9;
    color: #1e293b;
  }

  &.is-active {
    background-color: #ede9fe; !* 浅紫色背景 *!
    color: #7c3aed; !* 亮紫色文字 *!
    font-weight: bold;
  }

  .WXE-icon-wrapper {
    font-family: "Georgia", serif; !* 给 B I U 这种字母一点衬线感，更像排版工具 *!
    font-size: 15px;
  }
}*/
</style>

<template>
  <div
      class="WXE-toolbar-item"
      :class="{ 'is-active': isActive }"
      @click="execute"
      :title="title"
  >
    <span class="WXE-icon-wrapper" v-html="currentIcon"></span>

    <span v-if="showLabel" class="WXE-label">{{ title }}</span>
  </div>
</template>

<script setup lang="ts">
import { computed, inject } from 'vue';

const props = defineProps<{
  name: string;
  command: string;
  icon: string; // 这里可以传入预设的 key，如 'bold'
  title: string;
}>();

const editor = inject<any>('editor');
// 注入来自 NewEditor.vue 的全局显示指令 (computed ref)
const injectedShowLabel = inject<any>('showLabel', { value: true });
const showLabel = computed(() => injectedShowLabel.value);

const isActive = computed(() => editor.value?.isActive(props.name));

/**
 * 🚀 预设的基础功能图标库 (SVG)
 */
const ICON_MAP: Record<string, string> = {
  bold: `<svg viewBox="0 0 24 24" width="16" height="16" stroke="currentColor" stroke-width="2.5" fill="none"><path d="M6 4h8a4 4 0 0 1 4 4 4 4 0 0 1-4 4H6z"/><path d="M6 12h9a4 4 0 0 1 4 4 4 4 0 0 1-4 4H6z"/></svg>`,
  italic: `<svg viewBox="0 0 24 24" width="16" height="16" stroke="currentColor" stroke-width="2.5" fill="none"><line x1="19" y1="4" x2="10" y2="4"/><line x1="14" y1="20" x2="5" y2="20"/><line x1="15" y1="4" x2="9" y2="20"/></svg>`,
  underline: `<svg viewBox="0 0 24 24" width="16" height="16" stroke="currentColor" stroke-width="2.5" fill="none"><path d="M6 3v7a6 6 0 0 0 6 6 6 6 0 0 0 6-6V3"/><line x1="4" y1="21" x2="20" y2="21"/></svg>`,
  bulletList: `<svg viewBox="0 0 24 24" width="16" height="16" stroke="currentColor" stroke-width="2.5" fill="none"><line x1="8" y1="6" x2="21" y2="6"/><line x1="8" y1="12" x2="21" y2="12"/><line x1="8" y1="18" x2="21" y2="18"/><line x1="3" y1="6" x2="3.01" y2="6"/><line x1="3" y1="12" x2="3.01" y2="12"/><line x1="3" y1="18" x2="3.01" y2="18"/></svg>`,
  orderedList: `<svg viewBox="0 0 24 24" width="16" height="16" stroke="currentColor" stroke-width="2.5" fill="none"><line x1="10" y1="6" x2="21" y2="6"/><line x1="10" y1="12" x2="21" y2="12"/><line x1="10" y1="18" x2="21" y2="18"/><polyline points="3 6 4 5 4 11"/><path d="M4 18h1.1a1.9 1.9 0 0 0 1.9-1.9v-.2a1.9 1.9 0 0 0-3.8 0"/></svg>`,
};

const currentIcon = computed(() => ICON_MAP[props.icon] || props.icon);

const execute = () => {
  editor.value?.chain().focus()[props.command]().run();
};
</script>

<style scoped lang="scss">
.WXE-toolbar-item {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 0 8px;
  height: 32px;
  min-width: 32px;
  justify-content: center;
  cursor: pointer;
  border-radius: 6px;
  transition: all 0.2s;
  color: #475569;

  &:hover { background: #f1f5f9; color: #1e293b; }
  &.is-active { background: #ede9fe; color: #7c3aed; }

  .WXE-icon-wrapper {
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .WXE-label {
    font-size: 13px;
    white-space: nowrap;
  }
}
</style>