<template>
  <floating-menu
    v-if="editor"
    :editor="editor"
    :tippy-options="tippyOptions"
    class="WXE-block-menu-wrapper"
    :should-show="shouldShow"
  >
    <div class="menu-hover-container" @mouseenter="openMenu" @mouseleave="scheduleCloseMenu">
      <div class="plus-button-container">
        <button type="button" class="plus-button">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <line x1="12" y1="5" x2="12" y2="19"></line>
            <line x1="5" y1="12" x2="19" y2="12"></line>
          </svg>
        </button>
      </div>
      
      <BlockMenuContent
        v-show="isOpen"
        :editor="editor"
        :visible="isOpen"
        @close="closeMenu"
        @hover-enter="openMenu"
        @hover-leave="scheduleCloseMenu"
      />
    </div>
  </floating-menu>
</template>

<script setup lang="ts">
import { ref, inject, onBeforeUnmount } from 'vue';
import { FloatingMenu } from '@tiptap/vue-3';
import BlockMenuContent from './BlockMenuContent.vue';

const editorRef = inject<any>('editor');
const editor = editorRef; 
const isOpen = ref(false);
let closeTimer: ReturnType<typeof setTimeout> | null = null;

const tippyOptions = {
  duration: 100,
  placement: 'left' as const,
  offset: [0, 8] as [number, number],
  // 挂到 body，避免外层编辑区或宿主项目容器裁切弹层。
  appendTo: () => document.body,
  // 用 fixed 避免浮层超出视口时把 body 的滚动高度撑大。
  popperOptions: {
    strategy: 'fixed' as const,
  },
};

const clearCloseTimer = () => {
  if (closeTimer) {
    clearTimeout(closeTimer);
    closeTimer = null;
  }
};

const openMenu = () => {
  if (!editor.value?.isFocused) return;
  clearCloseTimer();
  isOpen.value = true;
};

const scheduleCloseMenu = () => {
  clearCloseTimer();
  closeTimer = setTimeout(() => {
    isOpen.value = false;
    closeTimer = null;
  }, 180);
};

const closeMenu = () => {
  clearCloseTimer();
  isOpen.value = false;
};

// 注入表格快捷菜单的显示状态
const tableBubbleVisible = inject<any>('tableBubbleVisible', ref(false));

const shouldShow = ({ view, state }: any) => {
  // 如果表格快捷菜单（或任何包含 tableHandle 的菜单）正在显示，则不显示加号按钮
  if (tableBubbleVisible.value) {
    isOpen.value = false;
    return false;
  }

  if (!view?.hasFocus?.() || !editor.value?.isEditable) {
    isOpen.value = false;
    return false;
  }

  const { selection } = state;
  const { $anchor, empty } = selection;
  
  if (!empty) {
    isOpen.value = false;
    return false;
  }
  
  const isTextBlock = $anchor.parent.isTextblock;
  const isCode = $anchor.parent.type.spec.code;
  // `textContent` 对公式这类 atom inline 节点会是空串，这里要按真实子节点结构判断是否为空段落。
  const isEmptyContent = $anchor.parent.content.size === 0;

  if (isTextBlock && !isCode && isEmptyContent) {
    return true;
  }
  
  isOpen.value = false;
  return false;
};

onBeforeUnmount(() => {
  clearCloseTimer();
});
</script>

<style scoped>
.WXE-block-menu-wrapper {
  display: flex;
  position: relative;
  align-items: center;
}

.menu-hover-container {
  position: relative;
}

.plus-button-container {
  padding: 4px;
}

.plus-button {
  width: 24px;
  height: 24px;
  border-radius: 4px;
  border: 1px solid #e2e8f0;
  background: white;
  color: #64748b;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: background 0.2s, color 0.2s;
}

.plus-button:hover {
  background: #f1f5f9;
  color: #334155;
}
</style>
