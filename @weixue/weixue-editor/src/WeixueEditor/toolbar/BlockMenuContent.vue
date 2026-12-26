<template>
  <div
    ref="popupRef"
    :class="['block-menu-popup', `is-${popupPlacement}`]"
    :style="popupStyle"
    @mouseenter="emit('hover-enter')"
    @mouseleave="emit('hover-leave')"
  >
    <div class="menu-section">
      <div class="section-title">基础</div>
      <div class="icon-grid">
        <button type="button" class="grid-btn" @click="runCommand('h1')" title="H1">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 12h8"/><path d="M4 18V6"/><path d="M12 18V6"/><path d="m17 12 3-2v8"/></svg>
          </button>
          <button type="button" class="grid-btn" @click="runCommand('h2')" title="H2">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 12h8"/><path d="M4 18V6"/><path d="M12 18V6"/><path d="M21 18h-4c0-4 4-3 4-6 0-1.5-2-2.5-4-1"/></svg>
          </button>
          <button type="button" class="grid-btn" @click="runCommand('h3')" title="H3">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 12h8"/><path d="M4 18V6"/><path d="M12 18V6"/><path d="M17.5 10.5c1.7-1 3.5 0 3.5 1.5a2 2 0 0 1-2 2"/><path d="M17 17.5c2 1.5 4 .3 4-1.5a2 2 0 0 0-2-2"/></svg>
          </button>
          <button type="button" class="grid-btn" @click="runCommand('bulletList')" title="无序列表">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="8" y1="6" x2="21" y2="6"/><line x1="8" y1="12" x2="21" y2="12"/><line x1="8" y1="18" x2="21" y2="18"/><line x1="3" y1="6" x2="3.01" y2="6"/><line x1="3" y1="12" x2="3.01" y2="12"/><line x1="3" y1="18" x2="3.01" y2="18"/></svg>
          </button>
          <button type="button" class="grid-btn" @click="runCommand('orderedList')" title="有序列表">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="10" y1="6" x2="21" y2="6"/><line x1="10" y1="12" x2="21" y2="12"/><line x1="10" y1="18" x2="21" y2="18"/><path d="M4 6h1v4"/><path d="M4 10h2"/><path d="M4 14h2v4H4"/></svg>
          </button>
          <button type="button" class="grid-btn" @click="runCommand('horizontalRule')" title="分割线">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="4" y1="12" x2="20" y2="12"/><line x1="4" y1="6" x2="20" y2="6" stroke-dasharray="2 4"/><line x1="4" y1="18" x2="20" y2="18" stroke-dasharray="2 4"/></svg>
          </button>
          <button type="button" class="grid-btn" @click="runCommand('columns')" title="分栏/排版">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="2" ry="2"/><line x1="12" y1="3" x2="12" y2="21"/></svg>
          </button>
        </div>
      </div>
      
      <div class="menu-section">
        <div class="section-title">常用</div>
        <div class="list-menu">
          <!-- <div class="list-item" @click="runCommand('taskList')">
            <div class="icon-box" style="color: #4285f4;">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="9 11 12 14 22 4"/><path d="M21 12v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11"/></svg>
            </div>
            <span>任务</span>
          </div> -->
          <div class="list-item" @click="runCommand('image')">
            <div class="icon-box" style="color: #fbbc05;">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="2" ry="2"/><circle cx="8.5" cy="8.5" r="1.5"/><polyline points="21 15 16 10 5 21"/></svg>
            </div>
            <span>图片</span>
          </div>
          <div v-if="hasTool('audio')" class="list-item" @click="runCommand('audio')">
            <div class="icon-box" style="color: #2563eb;">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M9 18V5l12-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="18" cy="16" r="3"/></svg>
            </div>
            <span>音频</span>
          </div>
          <div v-if="hasTool('video')" class="list-item" @click="runCommand('video')">
            <div class="icon-box" style="color: #7c3aed;">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="5" width="18" height="14" rx="2" ry="2"/><path d="m10 9 5 3-5 3V9Z"/></svg>
            </div>
            <span>视频</span>
          </div>
          <div 
            v-if="hasTool('table')"
            ref="tableTriggerRef"
            class="list-item has-submenu" 
            @mouseenter="openSubmenu('table')"
            @mouseleave="scheduleCloseSubmenu"
          >
            <div class="icon-box" style="color: #0f9d58;">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="2" ry="2"/><line x1="3" y1="9" x2="21" y2="9"/><line x1="3" y1="15" x2="21" y2="15"/><line x1="9" y1="3" x2="9" y2="21"/><line x1="15" y1="3" x2="15" y2="21"/></svg>
            </div>
            <span style="flex: 1">表格</span>
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#ccc" stroke-width="2"><polyline points="15 18 9 12 15 6"/></svg>
            
            <!-- Table Submenu -->
            <div 
              ref="tableSubmenuRef"
              v-show="activeSubmenu === 'table'" 
              :class="['submenu-popup', `is-${submenuPlacements.table}`]"
              :style="getSubmenuStyle('table')"
              @mouseenter="cancelCloseSubmenu"
              @mouseleave="scheduleCloseSubmenu"
            >
              <div class="submenu-header">
                <span>插入支持富文本的表格</span>
                <span>{{ hoveredTableRows }} x {{ hoveredTableCols }}</span>
              </div>
              <div class="table-grid-picker" @mouseleave="resetTableHover">
                <div v-for="row in 10" :key="'r'+row" class="grid-row">
                  <div 
                    v-for="col in 10" :key="'c'+col" 
                    class="grid-cell"
                    :class="{ active: row <= hoveredTableRows && col <= hoveredTableCols }"
                    @mouseenter="hoverTable(row, col)"
                    @click.stop="insertTable(hoveredTableRows, hoveredTableCols)"
                  ></div>
                </div>
              </div>
            </div>
          </div>

          <div 
            ref="columnsTriggerRef"
            class="list-item has-submenu" 
            @mouseenter="openSubmenu('columns')"
            @mouseleave="scheduleCloseSubmenu"
          >
            <div class="icon-box" style="color: #4285f4;">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="2" ry="2"/><line x1="12" y1="3" x2="12" y2="21"/></svg>
            </div>
            <span style="flex: 1">分栏</span>
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#ccc" stroke-width="2"><polyline points="15 18 9 12 15 6"/></svg>
            
            <!-- Columns Submenu -->
            <div 
              ref="columnsSubmenuRef"
              v-show="activeSubmenu === 'columns'" 
              :class="['submenu-popup', 'columns-submenu', `is-${submenuPlacements.columns}`]"
              :style="getSubmenuStyle('columns')"
              @mouseenter="cancelCloseSubmenu"
              @mouseleave="scheduleCloseSubmenu"
            >
              <div class="submenu-header">
                <span>选择栏数</span>
              </div>
              <div class="columns-picker" @mouseleave="resetColumnsHover">
                <div 
                  v-for="col in 5" :key="'col'+col" 
                  class="column-cell"
                  :class="{ active: col <= hoveredColumns, disabled: col === 1 }"
                  @mouseenter="col > 1 ? hoverColumns(col) : null"
                  @click.stop="col > 1 ? insertColumns(hoveredColumns) : null"
                ></div>
              </div>
            </div>
          </div>
        </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, onMounted, reactive, ref, watch } from 'vue';
import { getDefaultColumnsLayout } from "../utils/columnsLayout";

type MenuKey = 'table' | 'columns';
type Placement = 'left' | 'right';

const props = withDefaults(defineProps<{
  editor: any;
  visible?: boolean;
}>(), {
  visible: true,
});
const emit = defineEmits(['close', 'hover-enter', 'hover-leave']);

const editor = computed(() => props.editor);
const activeSubmenu = ref<MenuKey | null>(null);
const popupRef = ref<HTMLElement | null>(null);
const tableTriggerRef = ref<HTMLElement | null>(null);
const tableSubmenuRef = ref<HTMLElement | null>(null);
const columnsTriggerRef = ref<HTMLElement | null>(null);
const columnsSubmenuRef = ref<HTMLElement | null>(null);
const popupPlacement = ref<Placement>('left');
const popupOffsetX = ref(0);
const popupOffsetY = ref(0);
const submenuPlacements = reactive<Record<MenuKey, Placement>>({
  table: 'left',
  columns: 'left',
});
const submenuOffsetsY = reactive<Record<MenuKey, number>>({
  table: 0,
  columns: 0,
});
const submenuOffsetsX = reactive<Record<MenuKey, number>>({
  table: 0,
  columns: 0,
});
let submenuTimer: ReturnType<typeof setTimeout> | null = null;
let placementFrame = 0;

const hoveredTableRows = ref(3);
const hoveredTableCols = ref(3);
const hoveredColumns = ref(2);

const VIEWPORT_PADDING = 8;
const PANEL_GAP = 8;

const clamp = (value: number, min: number, max: number) => {
  return Math.min(Math.max(value, min), max);
};

const getAnchorElement = (element: HTMLElement) => {
  const offsetParent = element.offsetParent;
  if (offsetParent instanceof HTMLElement) return offsetParent;
  return element.parentElement;
};

const computePlacement = (anchorEl: HTMLElement, popupEl: HTMLElement) => {
  const anchorRect = anchorEl.getBoundingClientRect();
  const popupRect = popupEl.getBoundingClientRect();
  const popupWidth = popupRect.width || popupEl.offsetWidth;
  const popupHeight = popupRect.height || popupEl.offsetHeight;
  const spaceLeft = anchorRect.left - VIEWPORT_PADDING - PANEL_GAP;
  const spaceRight = window.innerWidth - anchorRect.right - VIEWPORT_PADDING - PANEL_GAP;
  const placement: Placement =
    spaceLeft >= popupWidth || spaceLeft >= spaceRight ? 'left' : 'right';
  const defaultLeft =
    placement === 'left'
      ? anchorRect.left - PANEL_GAP - popupWidth
      : anchorRect.right + PANEL_GAP;
  const maxLeft = Math.max(
    VIEWPORT_PADDING,
    window.innerWidth - VIEWPORT_PADDING - popupWidth,
  );
  const clampedLeft = clamp(defaultLeft, VIEWPORT_PADDING, maxLeft);
  const maxTop = Math.max(
    VIEWPORT_PADDING,
    window.innerHeight - VIEWPORT_PADDING - popupHeight,
  );
  const clampedTop = clamp(anchorRect.top, VIEWPORT_PADDING, maxTop);

  return {
    placement,
    offsetX: clampedLeft - defaultLeft,
    offsetY: clampedTop - anchorRect.top,
  };
};

const updatePopupPlacement = () => {
  if (!props.visible || !popupRef.value || typeof window === 'undefined') return;
  const anchorEl = getAnchorElement(popupRef.value);
  if (!anchorEl) return;

  const { placement, offsetX, offsetY } = computePlacement(anchorEl, popupRef.value);
  popupPlacement.value = placement;
  popupOffsetX.value = offsetX;
  popupOffsetY.value = offsetY;
};

const getSubmenuElements = (menu: MenuKey) => {
  if (menu === 'table') {
    return {
      triggerEl: tableTriggerRef.value,
      popupEl: tableSubmenuRef.value,
    };
  }

  return {
    triggerEl: columnsTriggerRef.value,
    popupEl: columnsSubmenuRef.value,
  };
};

const updateSubmenuPlacement = (menu: MenuKey) => {
  if (activeSubmenu.value !== menu || typeof window === 'undefined') return;

  const { triggerEl, popupEl } = getSubmenuElements(menu);
  if (!triggerEl || !popupEl) return;

  const { placement, offsetX, offsetY } = computePlacement(triggerEl, popupEl);
  submenuPlacements[menu] = placement;
  submenuOffsetsX[menu] = offsetX;
  submenuOffsetsY[menu] = offsetY;
};

const schedulePlacementUpdate = (menu?: MenuKey) => {
  if (typeof window === 'undefined') return;

  cancelAnimationFrame(placementFrame);
  placementFrame = window.requestAnimationFrame(() => {
    updatePopupPlacement();

    const targetMenu = menu ?? activeSubmenu.value;
    if (!targetMenu) return;

    window.requestAnimationFrame(() => {
      updateSubmenuPlacement(targetMenu);
    });
  });
};

const popupStyle = computed(() => ({
  '--popup-offset-x': `${popupOffsetX.value}px`,
  '--popup-offset-y': `${popupOffsetY.value}px`,
}));

const getSubmenuStyle = (menu: MenuKey) => ({
  '--submenu-offset-x': `${submenuOffsetsX[menu]}px`,
  '--submenu-offset-y': `${submenuOffsetsY[menu]}px`,
});

const openSubmenu = (menu: MenuKey) => {
  cancelCloseSubmenu();
  activeSubmenu.value = menu;
  nextTick(() => schedulePlacementUpdate(menu));
};

const scheduleCloseSubmenu = () => {
  submenuTimer = setTimeout(() => {
    activeSubmenu.value = null;
  }, 150);
};

const cancelCloseSubmenu = () => {
  if (submenuTimer) {
    clearTimeout(submenuTimer);
    submenuTimer = null;
  }
};

const hoverTable = (row: number, col: number) => {
  hoveredTableRows.value = row;
  hoveredTableCols.value = col;
};

const resetTableHover = () => {
  hoveredTableRows.value = 3;
  hoveredTableCols.value = 3;
};

const hoverColumns = (col: number) => {
  hoveredColumns.value = col;
};

const resetColumnsHover = () => {
  hoveredColumns.value = 2;
};

const insertTable = (rows: number, cols: number) => {
  if (!editor.value) return;
  editor.value.chain().focus().insertTable({ rows, cols, withHeaderRow: true }).run();
  closeMenu();
};

const insertColumns = (cols: number) => {
  if (!editor.value) return;
  const layout = getDefaultColumnsLayout(cols);
  const content = Array.from({ length: cols }, () => ({ type: 'column', content: [{ type: 'paragraph' }] }));
  
  editor.value.chain().focus().insertContent({
    type: 'columns',
    attrs: { layout },
    content
  }).run();
  closeMenu();
};

const closeMenu = () => {
  cancelCloseSubmenu();
  activeSubmenu.value = null;
  emit('close');
};

const runCommand = (cmd: string) => {
  if (!editor.value) return;
  const ed = editor.value.chain().focus();
  
  switch(cmd) {
    case 'h1': ed.toggleHeading({ level: 1 }).run(); break;
    case 'h2': ed.toggleHeading({ level: 2 }).run(); break;
    case 'h3': ed.toggleHeading({ level: 3 }).run(); break;
    case 'bulletList': ed.toggleBulletList().run(); break;
    case 'orderedList': ed.toggleOrderedList().run(); break;
    case 'taskList': 
      if (editor.value.commands.toggleTaskList) ed.toggleTaskList().run(); 
      break;
    case 'codeBlock': ed.toggleCodeBlock().run(); break;
    case 'blockquote': ed.toggleBlockquote().run(); break;
    case 'horizontalRule': ed.setHorizontalRule().run(); break;
    case 'table': 
      ed.insertTable({ rows: 3, cols: 3, withHeaderRow: true }).run();
      break;
    case 'columns':
      ed.insertContent({
        type: 'columns',
        attrs: { layout: getDefaultColumnsLayout(2) },
        content: [
          { type: 'column', content: [{ type: 'paragraph' }] },
          { type: 'column', content: [{ type: 'paragraph' }] }
        ]
      }).run();
      break;
    case 'image':
      ed.insertContent({
        type: 'image',
        attrs: {
          status: 'idle',
          src: null,
          asset: null,
          display: 'block',
          alignment: 'center',
        },
      }).run();
      break;
    case 'audio':
      ed.insertContent({
        type: 'audio',
        attrs: {
          status: 'idle',
          src: null,
          asset: null,
          alignment: 'center',
          width: 'auto',
        },
      }).run();
      break;
    case 'video':
      ed.insertContent({
        type: 'video',
        attrs: {
          status: 'idle',
          source: 'upload',
          src: null,
          url: null,
          asset: null,
          alignment: 'center',
          width: 'auto',
          height: 'auto',
          caption: '',
        },
      }).run();
      break;
  }
  
  closeMenu();
};

const hasTool = (toolName: string) => {
  if (!editor.value) return false;
  return !!editor.value.extensionManager.extensions.find((ext: any) => ext.name === toolName);
};

const handleViewportChange = () => {
  if (!props.visible) return;
  schedulePlacementUpdate();
};

watch(
  () => props.visible,
  (visible) => {
    if (!visible) {
      activeSubmenu.value = null;
      return;
    }

    nextTick(() => schedulePlacementUpdate());
  },
  { immediate: true },
);

watch(activeSubmenu, (menu) => {
  if (!menu || !props.visible) return;
  nextTick(() => schedulePlacementUpdate(menu));
});

onMounted(() => {
  if (typeof window === 'undefined') return;
  window.addEventListener('resize', handleViewportChange);
  window.addEventListener('scroll', handleViewportChange, true);
});

onBeforeUnmount(() => {
  cancelCloseSubmenu();

  if (typeof window === 'undefined') return;
  cancelAnimationFrame(placementFrame);
  window.removeEventListener('resize', handleViewportChange);
  window.removeEventListener('scroll', handleViewportChange, true);
});
</script>

<style scoped>
.block-menu-popup {
  position: absolute;
  top: 0;
  background: white;
  border: 1px solid #e2e8f0;
  box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05);
  border-radius: 8px;
  width: min(260px, calc(100vw - 16px));
  max-height: calc(100vh - 16px);
  overflow: visible;
  z-index: 100;
  padding: 12px;
  transform: translate(var(--popup-offset-x, 0px), var(--popup-offset-y, 0px));
}

.block-menu-popup.is-left {
  right: 100%;
  left: auto;
  margin-right: 8px;
  margin-left: 0;
}

.block-menu-popup.is-right {
  left: 100%;
  right: auto;
  margin-left: 8px;
  margin-right: 0;
}

.block-menu-popup::before {
  content: '';
  position: absolute;
  top: 0;
  width: 8px;
  height: 100%;
}

.block-menu-popup.is-left::before {
  right: -8px;
  left: auto;
}

.block-menu-popup.is-right::before {
  left: -8px;
  right: auto;
}

.menu-section {
  margin-bottom: 12px;
}
.menu-section:last-child {
  margin-bottom: 0;
}

.section-title {
  font-size: 12px;
  color: #64748b;
  margin-bottom: 8px;
  padding: 0 4px;
}

.icon-grid {
  display: grid;
  grid-template-columns: repeat(6, 1fr);
  gap: 4px;
}

.grid-btn {
  width: 32px;
  height: 32px;
  border: none;
  background: transparent;
  color: #334155;
  border-radius: 4px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: background 0.2s;
}

.grid-btn:hover {
  background: #f1f5f9;
}

.list-menu {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.list-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 6px 8px;
  border-radius: 4px;
  cursor: pointer;
  transition: background 0.2s;
  font-size: 14px;
  color: #334155;
}

.list-item:hover {
  background: #f1f5f9;
}

.icon-box {
  width: 20px;
  height: 20px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f8fafc;
  border-radius: 4px;
}

.has-submenu {
  position: relative;
}

.submenu-popup {
  position: absolute;
  top: 0;
  background: white;
  border: 1px solid #e2e8f0;
  box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05);
  border-radius: 8px;
  padding: 12px;
  z-index: 105;
  width: max-content;
  max-width: calc(100vw - 16px);
  max-height: calc(100vh - 16px);
  overflow: visible;
  cursor: default;
  transform: translate(var(--submenu-offset-x, 0px), var(--submenu-offset-y, 0px));
}

.submenu-popup.is-left {
  right: 100%;
  left: auto;
  margin-right: 8px;
  margin-left: 0;
}

.submenu-popup.is-right {
  left: 100%;
  right: auto;
  margin-left: 8px;
  margin-right: 0;
}

/* Hover bridge for submenu */
.submenu-popup::before {
  content: '';
  position: absolute;
  top: 0;
  width: 8px;
  height: 100%;
}

.submenu-popup.is-left::before {
  right: -8px;
  left: auto;
}

.submenu-popup.is-right::before {
  left: -8px;
  right: auto;
}

.submenu-header {
  display: flex;
  justify-content: space-between;
  font-size: 12px;
  color: #64748b;
  margin-bottom: 12px;
  align-items: center;
}

.submenu-header span:last-child {
  font-weight: 500;
  color: #334155;
}

.table-grid-picker {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.grid-row {
  display: flex;
  gap: 2px;
}

.grid-cell {
  width: 16px;
  height: 16px;
  border: 1px solid #e2e8f0;
  background: #f8fafc;
  border-radius: 2px;
  cursor: pointer;
  transition: all 0.1s;
}

.grid-cell.active {
  background: #bfdbfe;
  border-color: #93c5fd;
}

.columns-picker {
  display: flex;
  gap: 4px;
  height: 60px;
}

.column-cell {
  width: 24px;
  height: 100%;
  border: 1px solid #e2e8f0;
  background: #f8fafc;
  border-radius: 4px;
  cursor: pointer;
  transition: all 0.1s;
}

.column-cell.disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.column-cell.active {
  background: #bfdbfe;
  border-color: #93c5fd;
  opacity: 1;
}
</style>
