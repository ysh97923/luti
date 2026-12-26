<template>
  <div
    class="WXE-toolbar-item dropdown-blank-action"
    role="button"
    title="插入下拉框"
    @mousedown.prevent
    @click="insertDropdownBlank"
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
      <rect x="3" y="5" width="18" height="14" rx="2" />
      <path d="M7 10h6" />
      <path d="m15 10 2 2 2-2" />
    </svg>
    <span v-if="showLabel" class="WXE-label">插入下拉框</span>
  </div>
</template>

<script setup lang="ts">
import { computed, inject } from "vue";
import { generateDropdownBlankId } from "../../utils/idGenerator";

const editor = inject<any>("editor");
const injectedShowLabel = inject<any>("showLabel", { value: true });
const showLabel = computed(() => injectedShowLabel?.value !== false);

const insertDropdownBlank = () => {
  const instance = editor?.value;
  if (!instance) return;

  const id = generateDropdownBlankId(instance);
  instance.chain().focus().insertDropdownBlank(id).run();
};
</script>

<style scoped>
.WXE-icon-svg {
  width: 16px;
  height: 16px;
  flex-shrink: 0;
}
</style>
