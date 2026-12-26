<template>
  <div
    class="WXE-toolbar-item WXE-question-sequence-action"
    role="button"
    tabindex="0"
    title="插入题序"
    @mouseenter="openMenu"
    @mouseleave="scheduleClose"
    @focusin="openMenu"
    @focusout="scheduleClose"
    @keydown.esc="closeMenu"
  >
    <svg
      class="WXE-question-sequence-icon"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      stroke-width="2"
      stroke-linecap="round"
      stroke-linejoin="round"
      aria-hidden="true"
    >
      <rect x="4" y="3" width="16" height="18" rx="2" />
      <path d="M8 8h8M8 12h5M8 16h4" />
    </svg>
    <span v-if="showLabel" class="WXE-label">题序</span>
    <svg
      class="WXE-question-sequence-chevron"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      stroke-width="2"
      stroke-linecap="round"
      stroke-linejoin="round"
      aria-hidden="true"
    >
      <path d="m6 9 6 6 6-6" />
    </svg>

    <div
      v-if="menuOpen"
      class="WXE-question-sequence-menu"
      @mouseenter="openMenu"
      @mouseleave="scheduleClose"
    >
      <button type="button" :disabled="!canInsert.range" @mousedown.prevent @click.stop="insert('range')">
        区间题序
      </button>
      <button type="button" :disabled="!canInsert.single" @mousedown.prevent @click.stop="insert('single')">
        单题题序
      </button>
      <button type="button" :disabled="!canInsert.paragraphSingle" @mousedown.prevent @click.stop="insert('paragraphSingle')">
        段落单题题序
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, inject, onBeforeUnmount, ref } from "vue";
import type { QuestionSequenceVariant } from "../../utils/questionSequence";

const editor = inject<any>("editor");
const injectedShowLabel = inject<any>("showLabel", { value: true });
const injectedCanInsert = inject<(variant?: QuestionSequenceVariant) => boolean>(
  "canInsertQuestionSequence",
  () => true,
);
const showLabel = computed(() => injectedShowLabel?.value !== false);
const canInsert = ref<Record<QuestionSequenceVariant, boolean>>({
  range: true,
  single: true,
  paragraphSingle: true,
});
const menuOpen = ref(false);
let closeTimer: ReturnType<typeof setTimeout> | null = null;

const refreshCanInsert = () => {
  canInsert.value = {
    range: injectedCanInsert("range"),
    single: injectedCanInsert("single"),
    paragraphSingle: injectedCanInsert("paragraphSingle"),
  };
};

const clearCloseTimer = () => {
  if (!closeTimer) return;
  clearTimeout(closeTimer);
  closeTimer = null;
};

const openMenu = () => {
  clearCloseTimer();
  refreshCanInsert();
  menuOpen.value = true;
};

const scheduleClose = () => {
  clearCloseTimer();
  closeTimer = setTimeout(() => {
    menuOpen.value = false;
    closeTimer = null;
  }, 120);
};

const closeMenu = () => {
  clearCloseTimer();
  menuOpen.value = false;
};

const insert = (variant: QuestionSequenceVariant) => {
  const instance = editor?.value;
  if (!instance || !injectedCanInsert(variant)) return;

  (instance.chain().focus() as any).insertQuestionSequence(variant).run();
  refreshCanInsert();
  closeMenu();
};

onBeforeUnmount(clearCloseTimer);
</script>

<style scoped>
.WXE-question-sequence-action {
  position: relative;
}

.WXE-question-sequence-icon {
  width: 16px;
  height: 16px;
  flex-shrink: 0;
}

.WXE-question-sequence-chevron {
  width: 12px;
  height: 12px;
  flex-shrink: 0;
}

.WXE-question-sequence-menu {
  position: absolute;
  top: calc(100% + 6px);
  left: 0;
  z-index: 30;
  min-width: 132px;
  padding: 4px;
  border: 1px solid #d5dbe5;
  border-radius: 6px;
  background: #ffffff;
  box-shadow: 0 8px 24px rgba(15, 23, 42, 0.16);
}

.WXE-question-sequence-menu button {
  display: block;
  width: 100%;
  box-sizing: border-box;
  border: 0;
  border-radius: 4px;
  padding: 7px 9px;
  background: transparent;
  color: #1f2937;
  font-size: 13px;
  line-height: 1.2;
  text-align: left;
  white-space: nowrap;
  cursor: pointer;
}

.WXE-question-sequence-menu button:hover,
.WXE-question-sequence-menu button:focus-visible {
  background: #f1f5f9;
  outline: none;
}

.WXE-question-sequence-menu button:disabled {
  color: #9ca3af;
  cursor: not-allowed;
}

.WXE-question-sequence-menu button:disabled:hover {
  background: transparent;
}
</style>
