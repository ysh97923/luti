<template>
  <div
    class="WXE-toolbar-item question-highlight-action"
    role="button"
    title="标记高亮"
    @mousedown.prevent
    @click="addQuestionHighlight"
  >
    <svg
      class="WXE-icon-svg"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      stroke-width="2"
      stroke-linecap="round"
      stroke-linejoin="round"
      aria-hidden="true"
    >
      <path d="m9 11 4 4" />
      <path d="m4 20 5-1 10-10a2.12 2.12 0 0 0-3-3L6 16l-2 4Z" />
      <path d="m14.5 7.5 3 3" />
      <path d="M3 22h12" />
    </svg>
    <span v-if="showLabel" class="WXE-label">标记高亮</span>
  </div>
</template>

<script setup lang="ts">
import { computed, inject } from "vue";
import { generateHighlightId } from "../../utils/idGenerator";

const editor = inject<any>("editor");
const injectedShowLabel = inject<any>("showLabel", { value: true });
const showLabel = computed(() => injectedShowLabel?.value !== false);

const addQuestionHighlight = () => {
  const instance = editor?.value;
  if (!instance) return;

  instance
    .chain()
    .focus()
    .addQuestionHighlight(generateHighlightId(instance))
    .run();
};
</script>

<style scoped>
.WXE-icon-svg {
  width: 16px;
  height: 16px;
  flex-shrink: 0;
}
</style>
