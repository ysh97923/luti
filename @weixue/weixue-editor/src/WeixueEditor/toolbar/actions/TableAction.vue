<template>
  <div
    ref="triggerRef"
    class="WXE-toolbar-item WXE-table-action"
    :class="{ 'is-open': pickerVisible }"
    title="插入表格"
    @mousedown.prevent
    @click="togglePicker"
  >
    <svg class="WXE-icon-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
      <rect x="3" y="3" width="18" height="18" rx="2" />
      <path d="M3 9h18M3 15h18M9 3v18M15 3v18" />
    </svg>
    <span v-if="showLabel" class="WXE-label">表格</span>

    <!-- 先出 n*n 网格选择器，选定后再插入表格 -->
    <div
      v-show="pickerVisible"
      ref="pickerRef"
      class="WXE-table-picker"
      :style="pickerStyle"
      @mousedown.prevent.stop
      @click.stop
    >
      <div class="WXE-table-picker-header">
        <span>插入表格</span>
        <span class="WXE-table-picker-size">{{ hoveredRows }} x {{ hoveredCols }}</span>
      </div>
      <div class="WXE-table-picker-grid" @mouseleave="resetHover">
        <div v-for="row in MAX_SIZE" :key="'row-' + row" class="WXE-table-grid-row">
          <div
            v-for="col in MAX_SIZE"
            :key="'col-' + col"
            class="WXE-table-grid-cell"
            :class="{ 'is-active': row <= hoveredRows && col <= hoveredCols }"
            @mouseenter="hoverCell(row, col)"
            @click.stop="insertTable(row, col)"
          ></div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, inject, nextTick, onBeforeUnmount, ref, watch } from 'vue';

const editor = inject<any>('editor');
const injectedShowLabel = inject<any>('showLabel', { value: true });
const showLabel = computed(() => injectedShowLabel?.value);

const MAX_SIZE = 10;
const DEFAULT_SIZE = 3;
const VIEWPORT_PADDING = 8;

const pickerVisible = ref(false);
const hoveredRows = ref(DEFAULT_SIZE);
const hoveredCols = ref(DEFAULT_SIZE);
const triggerRef = ref<HTMLElement | null>(null);
const pickerRef = ref<HTMLElement | null>(null);
const pickerStyle = ref<Record<string, string>>({ left: '0px', top: '0px' });

const hoverCell = (row: number, col: number) => {
  hoveredRows.value = row;
  hoveredCols.value = col;
};

const resetHover = () => {
  hoveredRows.value = DEFAULT_SIZE;
  hoveredCols.value = DEFAULT_SIZE;
};

// 弹层相对触发按钮绝对定位：水平居中并对齐视口，空间不足时翻到按钮上方
const updatePickerPosition = () => {
  const trigger = triggerRef.value;
  const picker = pickerRef.value;
  if (!trigger || !picker) return;

  const triggerRect = trigger.getBoundingClientRect();
  const pickerRect = picker.getBoundingClientRect();

  const centeredLeft = triggerRect.left + triggerRect.width / 2 - pickerRect.width / 2;
  const maxLeft = window.innerWidth - pickerRect.width - VIEWPORT_PADDING;
  const left = Math.max(VIEWPORT_PADDING, Math.min(centeredLeft, Math.max(VIEWPORT_PADDING, maxLeft)));

  const below = triggerRect.bottom - triggerRect.top + 6;
  const above = -(pickerRect.height + 6);
  const hasRoomBelow = triggerRect.bottom + pickerRect.height + VIEWPORT_PADDING <= window.innerHeight;

  pickerStyle.value = {
    left: `${left - triggerRect.left}px`,
    top: `${hasRoomBelow ? below : above}px`,
  };
};

const openPicker = () => {
  resetHover();
  pickerVisible.value = true;
};

const closePicker = () => {
  pickerVisible.value = false;
};

const togglePicker = () => {
  if (pickerVisible.value) {
    closePicker();
  } else {
    openPicker();
  }
};

const insertTable = (rows: number, cols: number) => {
  const instance = editor?.value;
  if (!instance) return;
  closePicker();
  // isFocused 表示编辑器当前是否有焦点，未聚焦时插入到文档末尾
  const focusPos = instance.isFocused ? undefined : 'end';
  instance.chain().focus(focusPos).insertTable({ rows, cols, withHeaderRow: true }).run();
};

const handleDocumentMouseDown = (event: MouseEvent) => {
  const target = event.target as Node | null;
  if (target && triggerRef.value?.contains(target)) return;
  closePicker();
};

const handleKeyDown = (event: KeyboardEvent) => {
  if (event.key === 'Escape') closePicker();
};

const bindGlobalListeners = () => {
  document.addEventListener('mousedown', handleDocumentMouseDown, true);
  document.addEventListener('keydown', handleKeyDown);
  window.addEventListener('resize', closePicker);
  window.addEventListener('scroll', closePicker, true);
};

const unbindGlobalListeners = () => {
  document.removeEventListener('mousedown', handleDocumentMouseDown, true);
  document.removeEventListener('keydown', handleKeyDown);
  window.removeEventListener('resize', closePicker);
  window.removeEventListener('scroll', closePicker, true);
};

watch(pickerVisible, async (visible) => {
  if (visible) {
    bindGlobalListeners();
    await nextTick();
    updatePickerPosition();
  } else {
    unbindGlobalListeners();
  }
});

onBeforeUnmount(() => {
  unbindGlobalListeners();
});
</script>

<style lang="scss">
.WXE-table-action {
  position: relative;

  &.is-open {
    background-color: #f1f5f9;
    color: #1e293b;
  }
}

.WXE-table-picker {
  position: absolute;
  z-index: 1000;
  padding: 8px 10px 10px;
  background: #ffffff;
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  box-shadow: 0 8px 24px rgba(15, 23, 42, 0.12);
  cursor: default;
  user-select: none;
}

.WXE-table-picker-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 6px;
  font-size: 12px;
  line-height: 1.4;
  color: #64748b;
}

.WXE-table-picker-size {
  font-variant-numeric: tabular-nums;
  color: #1e293b;
}

.WXE-table-picker-grid {
  display: flex;
  flex-direction: column;
  gap: 3px;
}

.WXE-table-grid-row {
  display: flex;
  gap: 3px;
}

.WXE-table-grid-cell {
  width: 15px;
  height: 15px;
  box-sizing: border-box;
  border: 1px solid #e2e8f0;
  border-radius: 2px;
  background: #f8fafc;
  cursor: pointer;
  transition: background-color 0.1s ease, border-color 0.1s ease;

  &.is-active {
    background: #e1eaff;
    border-color: #1456f0;
  }
}
</style>
