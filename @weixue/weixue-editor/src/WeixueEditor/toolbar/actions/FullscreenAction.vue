<template>
  <button
    type="button"
    class="WXE-toolbar-item WXE-fullscreen-action"
    :class="{ 'is-active': isFullscreen }"
    :title="isFullscreen ? '退出全屏' : '全屏'"
    :aria-label="isFullscreen ? '退出全屏' : '全屏'"
    @mousedown.prevent
    @click="toggleFullscreen"
  >
    <svg
      v-if="!isFullscreen"
      class="WXE-icon-svg"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      stroke-width="2"
      stroke-linecap="round"
      stroke-linejoin="round"
      aria-hidden="true"
    >
      <path d="M8 3H5a2 2 0 0 0-2 2v3" />
      <path d="M16 3h3a2 2 0 0 1 2 2v3" />
      <path d="M8 21H5a2 2 0 0 1-2-2v-3" />
      <path d="M16 21h3a2 2 0 0 0 2-2v-3" />
    </svg>
    <svg
      v-else
      class="WXE-icon-svg"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      stroke-width="2"
      stroke-linecap="round"
      stroke-linejoin="round"
      aria-hidden="true"
    >
      <path d="M8 3v3a2 2 0 0 1-2 2H3" />
      <path d="M16 3v3a2 2 0 0 0 2 2h3" />
      <path d="M8 21v-3a2 2 0 0 0-2-2H3" />
      <path d="M16 21v-3a2 2 0 0 1 2-2h3" />
    </svg>
    <span v-if="showLabel" class="WXE-label">{{ isFullscreen ? '退出全屏' : '全屏' }}</span>
  </button>
</template>

<script setup lang="ts">
import { computed, inject } from "vue";

const injectedShowLabel = inject<any>("showLabel", { value: true });
const fullscreenState = inject<any>("fullscreenState", { value: false });
const toggleFullscreen = inject<() => void>("toggleFullscreen", () => undefined);
const showLabel = computed(() => injectedShowLabel?.value !== false);
const isFullscreen = computed(() => fullscreenState?.value === true);
</script>

<style scoped lang="scss">
.WXE-fullscreen-action {
  border: 0;
  background: transparent;
  font: inherit;
}
</style>
