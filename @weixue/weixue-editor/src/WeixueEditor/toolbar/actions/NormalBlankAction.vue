<template>
  <div
    class="WXE-toolbar-item normal-blank-action"
    role="button"
    title="填空"
    @mousedown.prevent
    @click.stop="toggleMenu"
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
      <path d="M4 5h16" />
      <path d="M4 19h16" />
      <path d="M7 12h10" />
      <path d="m14 9 3 3-3 3" />
    </svg>
    <span v-if="showLabel" class="WXE-label">插入填空</span>
    <svg
      class="normal-blank-chevron"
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
    <div v-if="menuOpen" class="normal-blank-menu" @mousedown.prevent @click.stop>
      <button type="button" class="normal-blank-option" :disabled="!hasTextSelection" @click="markExampleBlank">
        标记示例空
      </button>
      <button type="button" class="normal-blank-option" @click="insertNormalBlank">
        插入填空
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, inject, onBeforeUnmount, ref } from "vue";
import { generateNormalBlankId } from "../../utils/idGenerator";

const editor = inject<any>("editor");
const injectedShowLabel = inject<any>("showLabel", { value: true });
const showLabel = computed(() => injectedShowLabel?.value !== false);
const menuOpen = ref(false);

const hasTextSelection = computed(() => {
  const instance = editor?.value;
  if (!instance) return false;

  const { from, to, empty } = instance.state.selection;
  if (empty) return false;

  return !!instance.state.doc.textBetween(from, to, " ").replace(/\u00A0/g, " ").trim();
});

const closeMenu = () => {
  menuOpen.value = false;
};

const toggleMenu = () => {
  menuOpen.value = !menuOpen.value;
  if (menuOpen.value) {
    window.addEventListener("click", closeMenu, { once: true });
  }
};

const insertNormalBlank = () => {
  const instance = editor?.value;
  if (!instance) return;

  const id = generateNormalBlankId(instance);
  instance.chain().focus().insertNormalBlank(id).run();
  closeMenu();
};

const markExampleBlank = () => {
  const instance = editor?.value;
  if (!instance || !hasTextSelection.value) return;

  const id = generateNormalBlankId(instance);
  instance.chain().focus().markExampleBlank(id).run();
  closeMenu();
};

onBeforeUnmount(() => {
  window.removeEventListener("click", closeMenu);
});
</script>

<style scoped>
.normal-blank-action {
  position: relative;
}

.WXE-icon-svg {
  width: 16px;
  height: 16px;
  flex-shrink: 0;
}

.normal-blank-chevron {
  width: 12px;
  height: 12px;
  flex-shrink: 0;
}

.normal-blank-menu {
  position: absolute;
  top: calc(100% + 6px);
  left: 0;
  z-index: 30;
  min-width: 112px;
  padding: 4px;
  border: 1px solid #d5dbe5;
  border-radius: 6px;
  background: #ffffff;
  box-shadow: 0 8px 24px rgba(15, 23, 42, 0.16);
}

.normal-blank-option {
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

.normal-blank-option:hover:not(:disabled) {
  background: #f1f5f9;
}

.normal-blank-option:disabled {
  color: #9ca3af;
  cursor: not-allowed;
}
</style>
