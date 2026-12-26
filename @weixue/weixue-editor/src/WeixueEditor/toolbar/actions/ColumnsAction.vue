<template>
  <div class="WXE-toolbar-item" @click="insertColumns" title="插入分栏">
    <svg class="WXE-icon-svg" viewBox="0 0 24 24" width="16" height="16" stroke="currentColor" stroke-width="2" fill="none">
      <rect x="3" y="3" width="18" height="18" rx="2" ry="2" />
      <line x1="12" y1="3" x2="12" y2="21" />
    </svg>
    <!-- <span class="WXE-label">分栏</span> -->
  </div>
</template>

<script setup lang="ts">
import { inject, Ref } from "vue";
import { Editor } from "@tiptap/vue-3";
import { getDefaultColumnsLayout } from "../../utils/columnsLayout";

const editor = inject("editor") as Ref<Editor>;

const insertColumns = () => {
  if (!editor.value) return;
  
  editor.value.chain().focus().insertContent({
    type: 'columns',
    attrs: { layout: getDefaultColumnsLayout(2) },
    content: [
      {
        type: 'column',
        content: [{ type: 'paragraph' }]
      },
      {
        type: 'column',
        content: [{ type: 'paragraph' }]
      }
    ]
  }).run();
};
</script>

<style scoped lang="scss">
.WXE-icon-svg {
  width: 16px;
  height: 16px;
  flex-shrink: 0;
}
</style>
