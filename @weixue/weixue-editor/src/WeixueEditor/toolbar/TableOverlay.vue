<template>
  <Teleport to="body">

    <!-- ① 表格左上角飞书同款胶囊手柄（包含下拉菜单） -->
    <Transition name="wt-fade">
      <div
        v-if="tableHandleStyle"
        class="WXE-tg-table-handle-container"
        :style="tableHandleStyle"
        @mouseenter="keepVisible"
        @mouseleave="onControlLeave"
      >
        <div
          class="WXE-tg-table-handle"
          :class="{ 'is-active': showTableMenu }"
          @pointerdown.stop
          @click.stop="toggleTableMenu"
          title="表格选项"
        >
          <!-- 飞书 DataSheetOutlined 绿色表格图标 -->
          <svg class="table-icon" width="14" height="14" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M19.5 4.25v15.5H4V4.25h15.5ZM4 2.25a2 2 0 0 0-2 2v15.5a2 2 0 0 0 2 2h15.5a2 2 0 0 0 2-2V4.25a2 2 0 0 0-2-2H4Z" fill="currentColor"/>
            <path d="M9.997 4.25v3.835H19.5v2H9.997v3.83H19.5v2H9.997v3.835h-2v-3.835H4v-2h3.997v-3.83H4v-2h3.997V4.25h2Z" fill="currentColor"/>
          </svg>
          <!-- 飞书 DragOutlined 6点拖拽图标 -->
          <svg class="drag-icon" width="14" height="14" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M8.25 6.5a1.75 1.75 0 1 0 0-3.5 1.75 1.75 0 0 0 0 3.5Zm0 7.25a1.75 1.75 0 1 0 0-3.5 1.75 1.75 0 0 0 0 3.5Zm1.75 5.5a1.75 1.75 0 1 1-3.5 0 1.75 1.75 0 0 1 3.5 0ZM14.753 6.5a1.75 1.75 0 1 0 0-3.5 1.75 1.75 0 0 0 0 3.5ZM16.5 12a1.75 1.75 0 1 1-3.5 0 1.75 1.75 0 0 1 3.5 0Zm-1.747 9a1.75 1.75 0 1 0 0-3.5 1.75 1.75 0 0 0 0 3.5Z" fill="currentColor"/>
          </svg>
        </div>

        <!-- 飞书同款表格选项下拉菜单 -->
        <div v-show="showTableMenu" class="WXE-table-options-menu" @pointerdown.stop @click.stop>
          <div class="dropdown-item toggle-item" @mousedown.prevent @click="toggleHeaderRow">
            <span>标题行</span>
            <div class="toggle-switch" :class="{ 'is-active': isHeaderRowActive }"></div>
          </div>
          <div class="dropdown-item toggle-item" @mousedown.prevent @click="toggleHeaderColumn">
            <span>标题列</span>
            <div class="toggle-switch" :class="{ 'is-active': isHeaderColActive }"></div>
          </div>
          <div class="dropdown-item" @mousedown.prevent @click="distributeColumns">
            <span>均分列宽</span>
          </div>
          <div class="divider-horizontal"></div>
          <div class="dropdown-item" @mousedown.prevent @click="insertRowAbove">
            <span>在上方插入行</span>
          </div>
          <div class="dropdown-item" @mousedown.prevent @click="insertRowBelow">
            <span>在下方插入行</span>
          </div>
          <div class="dropdown-item" @mousedown.prevent @click="insertColLeft">
            <span>在左侧插入列</span>
          </div>
          <div class="dropdown-item" @mousedown.prevent @click="insertColRight">
            <span>在右侧插入列</span>
          </div>
          <div class="divider-horizontal"></div>
          <div class="dropdown-item has-submenu" @mouseenter="showAddBelow = true" @mouseleave="showAddBelow = false">
            <span>在下方添加</span>
            <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="9 18 15 12 9 6"/></svg>
            <div v-show="showAddBelow" class="submenu block-menu-override">
              <BlockMenuContent :editor="editorRef" :visible="showAddBelow" @close="showTableMenu = false; showAddBelow = false" />
            </div>
          </div>
          <div class="dropdown-item" @mousedown.prevent @click="clearTableContent">
            <span>清空表格内容</span>
          </div>
          <div class="divider-horizontal"></div>
          <div class="dropdown-item danger" @mousedown.prevent @click="deleteTable">
            <span>删除表格</span>
          </div>
        </div>
      </div>
    </Transition>

    <!-- ② 顶部列控制条 (table-header-bar--col) -->
    <Transition name="wt-fade">
      <div v-if="tableRect && isHoveringTable" class="WXE-tg-col-headers">
        <div
          v-for="(col, i) in originalCols" :key="'col-header-'+i"
          class="col-header-tab-wrapper"
          :class="{ 'is-hover': hoveredHeaderCol === i }"
          :style="{ position: 'fixed', left: `${col.left}px`, top: `${tableRect.top - 14}px`, width: `${col.width}px`, height: '14px' }"
          @mouseenter="hoveredHeaderCol = i; keepVisible()"
          @mouseleave="hoveredHeaderCol = null; onControlLeave()"
          @click.stop="selectColumn(i)"
        >
          <div
            class="col-header-tab"
            :class="{
              'is-selected': isColSelected(i),
              'is-hover': hoveredHeaderCol === i,
              'first-col': i === 0,
              'last-col': i === originalCols.length - 1
            }"
          ></div>
          <!-- 飞书同款 Tooltip: 点击选中该列 -->
          <div v-if="hoveredHeaderCol === i" class="feishu-tooltip feishu-tooltip-top">
            <span>点击选中该列</span>
            <div class="tooltip-arrow-down"></div>
          </div>
        </div>
      </div>
    </Transition>

    <!-- ③ 左侧行控制条 (table-header-bar--row) -->
    <Transition name="wt-fade">
      <div v-if="tableRect && isHoveringTable" class="WXE-tg-row-headers">
        <div
          v-for="(row, i) in originalRows" :key="'row-header-'+i"
          class="row-header-tab-wrapper"
          :class="{ 'is-hover': hoveredHeaderRow === i }"
          :style="{ position: 'fixed', left: `${tableRect.left - 14}px`, top: `${row.top}px`, width: '14px', height: `${row.height}px` }"
          @mouseenter="hoveredHeaderRow = i; keepVisible()"
          @mouseleave="hoveredHeaderRow = null; onControlLeave()"
          @click.stop="selectRow(i)"
        >
          <div
            class="row-header-tab"
            :class="{
              'is-selected': isRowSelected(i),
              'is-hover': hoveredHeaderRow === i,
              'first-row': i === 0,
              'last-row': i === originalRows.length - 1
            }"
          ></div>
          <!-- 飞书同款 Tooltip: 点击选中该行 -->
          <div v-if="hoveredHeaderRow === i" class="feishu-tooltip feishu-tooltip-left">
            <span>点击选中该行</span>
            <div class="tooltip-arrow-right"></div>
          </div>
        </div>
      </div>
    </Transition>

    <!-- ④ 列插入微点与展开的加号蓝钮、贯穿引导线和 Tooltip -->
    <Transition name="wt-fade">
      <div v-if="tableRect && isHoveringTable" class="WXE-tg-col-dots">
        <div 
          v-for="(col, i) in columns" :key="'col-insert-'+i"
          class="col-insert-hotzone"
          :style="{ position: 'fixed', left: `${col.left - 8}px`, top: `${tableRect.top - 20}px`, width: '16px', height: '16px' }"
          @mouseenter="hoveredColIndex = i; keepVisible()"
          @mouseleave="hoveredColIndex = null; onControlLeave()"
          @click.stop="insertColumnAt(col)"
        >
          <!-- 默认 3px 微点 -->
          <div v-show="hoveredColIndex !== i" class="insert-point-dot"></div>
          
          <!-- 悬停时展开的 16px 飞书蓝加号圆钮 -->
          <div v-show="hoveredColIndex === i" class="insert-plus-btn">
            <svg width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round">
              <line x1="12" y1="5" x2="12" y2="19"/>
              <line x1="5" y1="12" x2="19" y2="12"/>
            </svg>
            <!-- 飞书同款 Tooltip -->
            <div class="feishu-tooltip feishu-tooltip-top">
              <span>插入列</span>
              <div class="tooltip-arrow-down"></div>
            </div>
          </div>
        </div>

        <!-- 悬停列对应的贯穿整表的 2px 蓝色引导线 -->
        <div
          v-if="hoveredColIndex !== null && columns[hoveredColIndex]"
          class="insert-guideline-vertical"
          :style="{
            position: 'fixed',
            left: `${columns[hoveredColIndex].left - 1}px`,
            top: `${tableRect.top}px`,
            width: '2px',
            height: `${tableRect.height}px`
          }"
        ></div>
      </div>
    </Transition>

    <!-- ⑤ 行插入微点与展开的加号蓝钮、贯穿引导线和 Tooltip -->
    <Transition name="wt-fade">
      <div v-if="tableRect && isHoveringTable" class="WXE-tg-row-dots">
        <div 
          v-for="(row, i) in rows" :key="'row-insert-'+i"
          class="row-insert-hotzone"
          :style="{ position: 'fixed', left: `${tableRect.left - 20}px`, top: `${row.top - 8}px`, width: '16px', height: '16px' }"
          @mouseenter="hoveredRowIndex = i; keepVisible()"
          @mouseleave="hoveredRowIndex = null; onControlLeave()"
          @click.stop="insertRowAt(row)"
        >
          <!-- 默认 3px 微点 -->
          <div v-show="hoveredRowIndex !== i" class="insert-point-dot"></div>
          
          <!-- 悬停时展开的 16px 飞书蓝加号圆钮 -->
          <div v-show="hoveredRowIndex === i" class="insert-plus-btn">
            <svg width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round">
              <line x1="12" y1="5" x2="12" y2="19"/>
              <line x1="5" y1="12" x2="19" y2="12"/>
            </svg>
            <!-- 飞书同款 Tooltip -->
            <div class="feishu-tooltip feishu-tooltip-right">
              <span>插入行</span>
              <div class="tooltip-arrow-left"></div>
            </div>
          </div>
        </div>

        <!-- 悬停行对应的贯穿整表的 2px 蓝色引导线 -->
        <div
          v-if="hoveredRowIndex !== null && rows[hoveredRowIndex]"
          class="insert-guideline-horizontal"
          :style="{
            position: 'fixed',
            left: `${tableRect.left}px`,
            top: `${rows[hoveredRowIndex].top - 1}px`,
            height: '2px',
            width: `${tableRect.width}px`
          }"
        ></div>
      </div>
    </Transition>

    <!-- ⑥ 行高拖拽手柄 (Row Resize Handles inside table) -->
    <Transition name="wt-fade">
      <div v-if="tableRect && isHoveringTable" class="WXE-tg-row-resizers">
        <div
          v-for="(row, i) in originalRows" :key="'row-resizer-'+i"
          class="inner-row-resize-handle"
          :class="{ 'is-resizing': isResizingRow && resizingRowIndex === i }"
          :style="{ position: 'fixed', left: `${tableRect.left}px`, top: `${row.top + row.height - 3}px`, width: `${tableRect.width}px`, height: '6px' }"
          @mouseenter="keepVisible"
          @mouseleave="onControlLeave"
          @mousedown.stop.prevent="startRowResize($event, i)"
        >
          <div class="row-resizer-line"></div>
        </div>
      </div>
    </Transition>

    <!-- ⑦ 飞书同款表格右键上下文菜单 -->
    <Transition name="wt-fade">
      <div
        v-if="showContextMenu"
        class="WXE-table-context-menu"
        :style="{ position: 'fixed', left: `${contextMenuPos.x}px`, top: `${contextMenuPos.y}px` }"
        @pointerdown.stop
        @click.stop
      >
        <div class="dropdown-item" @mousedown.prevent @click="insertRowAbove">
          <span>在上方插入 1 行</span>
        </div>
        <div class="dropdown-item" @mousedown.prevent @click="insertRowBelow">
          <span>在下方插入 1 行</span>
        </div>
        <div class="dropdown-item" @mousedown.prevent @click="insertColLeft">
          <span>在左侧插入 1 列</span>
        </div>
        <div class="dropdown-item" @mousedown.prevent @click="insertColRight">
          <span>在右侧插入 1 列</span>
        </div>
        <div class="divider-horizontal"></div>

        <!-- 合并单元格 -->
        <div
          class="dropdown-item"
          :class="{ 'is-disabled': !canMergeCells }"
          @mousedown.prevent="canMergeCells && mergeCells()"
        >
          <span>合并单元格</span>
        </div>
        <!-- 拆分单元格 -->
        <div
          class="dropdown-item"
          :class="{ 'is-disabled': !canSplitCell }"
          @mousedown.prevent="canSplitCell && splitCell()"
        >
          <span>拆分单元格</span>
        </div>
        <div class="divider-horizontal"></div>

        <!-- 单元格背景色色盘 -->
        <div class="context-submenu-section">
          <div class="context-section-label">单元格背景色</div>
          <div class="feishu-color-grid">
            <div
              v-for="c in feishuCellBgColors"
              :key="'feishu-bg-'+c.color"
              class="feishu-color-circle"
              :style="{ backgroundColor: c.color }"
              :title="c.label"
              @mousedown.prevent
              @click="setCellBg(c.color)"
            ></div>
            <div class="feishu-color-circle reset-circle" title="清除背景" @mousedown.prevent @click="setCellBg(null)">
              <svg width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>
            </div>
          </div>
        </div>
        <div class="divider-horizontal"></div>

        <!-- 对齐方式 -->
        <div class="dropdown-item has-submenu" @mouseenter="showAlignSub = true" @mouseleave="showAlignSub = false">
          <span>对齐方式</span>
          <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="9 18 15 12 9 6"/></svg>
          <div v-show="showAlignSub" class="submenu align-submenu">
            <div class="dropdown-item" @mousedown.prevent @click="setTextAlign('left')">左对齐</div>
            <div class="dropdown-item" @mousedown.prevent @click="setTextAlign('center')">居中对齐</div>
            <div class="dropdown-item" @mousedown.prevent @click="setTextAlign('right')">右对齐</div>
            <div class="divider-horizontal"></div>
            <div class="dropdown-item" @mousedown.prevent @click="setVerticalAlign('top')">顶部对齐</div>
            <div class="dropdown-item" @mousedown.prevent @click="setVerticalAlign('middle')">垂直居中</div>
            <div class="dropdown-item" @mousedown.prevent @click="setVerticalAlign('bottom')">底部对齐</div>
          </div>
        </div>

        <div class="divider-horizontal"></div>
        <div class="dropdown-item" @mousedown.prevent @click="deleteRow">
          <span>删除当前行</span>
        </div>
        <div class="dropdown-item" @mousedown.prevent @click="deleteColumn">
          <span>删除当前列</span>
        </div>
        <div class="dropdown-item" @mousedown.prevent @click="clearTableContent">
          <span>清空表格内容</span>
        </div>
        <div class="divider-horizontal"></div>
        <div class="dropdown-item danger" @mousedown.prevent @click="deleteTable">
          <span>删除表格</span>
        </div>
      </div>
    </Transition>

  </Teleport>
</template>

<script setup lang="ts">
import { inject, ref, computed, onMounted, onBeforeUnmount, nextTick } from 'vue';
import { CellSelection } from '@tiptap/pm/tables';
import BlockMenuContent from './BlockMenuContent.vue';

const editorRef = inject<any>('editor');

// BubbleMenu 可见性（由 NewEditor.vue provide）
const tableBubbleVisible = inject<any>('tableBubbleVisible', ref(false));

// ── 位置状态 ─────────────────────────────────────────────────────────
interface Rect { top: number; left: number; right: number; bottom: number; width: number; height: number; }

const tableRect = inject<any>('tableRect', ref<Rect | null>(null));
const hoveredTable = ref<HTMLTableElement | null>(null);
const isHoveringTable = ref(false);
const isOverControl   = ref(false);

const showTableMenu = ref(false);
const showAddBelow = ref(false);
const showContextMenu = ref(false);
const showAlignSub = ref(false);
const contextMenuPos = ref({ x: 0, y: 0 });

const originalCols = ref<{ left: number, width: number, index: number }[]>([]);
const originalRows = ref<{ top: number, height: number, index: number }[]>([]);

const columns = ref<{ left: number, index: number, type: 'before' | 'after' }[]>([]);
const rows = ref<{ top: number, index: number, type: 'before' | 'after' }[]>([]);
const hoveredColIndex = ref<number | null>(null);
const hoveredRowIndex = ref<number | null>(null);
const hoveredHeaderCol = ref<number | null>(null);
const hoveredHeaderRow = ref<number | null>(null);

const activeColIndices = ref<number[]>([]);
const activeRowIndices = ref<number[]>([]);

// 飞书标准单元格背景配色盘
const feishuCellBgColors = [
  { color: '#ffffff', label: '默认白色' },
  { color: '#fee2e2', label: '浅红' },
  { color: '#ffedd5', label: '浅橙' },
  { color: '#fef3c7', label: '浅黄' },
  { color: '#dcfce7', label: '浅绿' },
  { color: '#ccfbf1', label: '浅青' },
  { color: '#e0f2fe', label: '浅蓝' },
  { color: '#ede9fe', label: '浅紫' },
  { color: '#f1f5f9', label: '浅灰' },
];

// ── 行高拖拽状态 ──────────────────────────────────────────────────────
const isResizingRow = ref(false);
const resizingRowIndex = ref<number | null>(null);
let startY = 0;
let startHeight = 0;

// ── 最后鼠标位置 ──────────────────────────────────────────────────────
let lastMouseX = 0, lastMouseY = 0;
let hideTimer: ReturnType<typeof setTimeout> | null = null;
let _handleClickPending = false;

// ── 计算状态 ──────────────────────────────────────────────────────────
const isHeaderRowActive = computed(() => {
  return !!editorRef?.value?.isActive('tableHeader');
});

const isHeaderColActive = computed(() => {
  // 检查首列是否包含表头
  const editor = editorRef?.value;
  if (!editor) return false;
  return false;
});

const canMergeCells = computed(() => {
  return !!editorRef?.value?.can().mergeCells();
});

const canSplitCell = computed(() => {
  return !!editorRef?.value?.can().splitCell();
});

// ── 左上角胶囊 handle 样式（紧贴表格左上方） ─────────────────────────
const tableHandleStyle = computed(() => {
  if (!tableRect.value) return null;
  const { top, left } = tableRect.value;
  return { 
    position: 'fixed' as const, 
    top: `${top - 26}px`, 
    left: `${left - 42}px`, 
    width: `42px`, 
    height: `24px` 
  };
});

// ── 鼠标位置与尺寸计算 ─────────────────────────────────────────────────
const getBRect = (el: HTMLElement): Rect => {
  const r = el.getBoundingClientRect();
  return { top: r.top, left: r.left, right: r.right, bottom: r.bottom, width: r.width, height: r.height };
};

const updatePositions = (table: HTMLElement) => {
  const tbl = getBRect(table);
  tableRect.value = tbl;

  // 读取所有列
  const firstRow = table.querySelector('tr');
  if (firstRow) {
    const cols = Array.prototype.slice.call(firstRow.children) as HTMLElement[];
    const newColumns: { left: number, index: number, type: 'before' | 'after' }[] = [];
    const origCols: { left: number, width: number, index: number }[] = [];
    
    cols.forEach((col, i) => {
      const r = getBRect(col);
      origCols.push({ left: r.left, width: r.width, index: i });
      newColumns.push({ left: r.left, index: i, type: 'before' });
      if (i === cols.length - 1) {
        newColumns.push({ left: r.right, index: i, type: 'after' });
      }
    });
    columns.value = newColumns;
    originalCols.value = origCols;
  }

  // 读取所有行
  const allRows = Array.prototype.slice.call(table.querySelectorAll('tr')) as HTMLElement[];
  const newRows: { top: number, index: number, type: 'before' | 'after' }[] = [];
  const origRows: { top: number, height: number, index: number }[] = [];
  
  allRows.forEach((r, i) => {
    const rect = getBRect(r);
    origRows.push({ top: rect.top, height: rect.height, index: i });
    newRows.push({ top: rect.top, index: i, type: 'before' });
    if (i === allRows.length - 1) {
      newRows.push({ top: rect.bottom, index: i, type: 'after' });
    }
  });
  rows.value = newRows;
  originalRows.value = origRows;

  updateSelectionState();
};

const updateSelectionState = () => {
  const editor = editorRef?.value;
  if (!editor) return;
  const sel = editor.state.selection;
  if (sel instanceof CellSelection) {
    if (sel.isColSelection && sel.isColSelection()) {
      // 正在列选中
    } else if (sel.isRowSelection && sel.isRowSelection()) {
      // 正在行选中
    }
  }
};

const isColSelected = (colIdx: number) => {
  return activeColIndices.value.includes(colIdx);
};

const isRowSelected = (rowIdx: number) => {
  return activeRowIndices.value.includes(rowIdx);
};

// ── 行高拖拽逻辑 ──────────────────────────────────────────────────────
const startRowResize = (e: MouseEvent, index: number) => {
  isResizingRow.value = true;
  resizingRowIndex.value = index;
  startY = e.clientY;
  startHeight = originalRows.value[index].height;

  document.addEventListener('mousemove', onRowResizeMove);
  document.addEventListener('mouseup', onRowResizeEnd);
  document.body.style.cursor = 'row-resize';
  document.body.style.userSelect = 'none';
};

const onRowResizeMove = (e: MouseEvent) => {
  if (!isResizingRow.value || resizingRowIndex.value === null) return;
  const delta = e.clientY - startY;
  const newHeight = Math.max(30, startHeight + delta); // 最小行高 30px
  
  const table = hoveredTable.value || (editorRef?.value?.view?.dom?.querySelector('table') as HTMLElement | null);
  if (table) {
    const row = table.querySelectorAll('tr')[resizingRowIndex.value];
    if (row) {
      row.style.setProperty('height', `${newHeight}px`, 'important');
      const cells = row.querySelectorAll('td, th');
      cells.forEach((cell) => {
        (cell as HTMLElement).style.setProperty('height', `${newHeight}px`, 'important');
        const pTags = cell.querySelectorAll('p');
        pTags.forEach(p => (p as HTMLElement).style.setProperty('margin', '0', 'important'));
      });
      updatePositions(table);
    }
  }
};

const onRowResizeEnd = (e: MouseEvent) => {
  document.removeEventListener('mousemove', onRowResizeMove);
  document.removeEventListener('mouseup', onRowResizeEnd);
  document.body.style.cursor = '';
  document.body.style.userSelect = '';
  
  if (!isResizingRow.value || resizingRowIndex.value === null) {
    isResizingRow.value = false;
    resizingRowIndex.value = null;
    return;
  }
  
  const editor = editorRef?.value;
  const table = hoveredTable.value || (editor?.view?.dom?.querySelector('table') as HTMLElement | null);

  if (editor && table) {
    const rowIndex = resizingRowIndex.value;
    const row = table.querySelectorAll('tr')[rowIndex];
    if (row) {
      const currentHeight = `${Math.max(30, startHeight + (e.clientY - startY))}px`;
      row.style.removeProperty('height');
      const cells = row.querySelectorAll('td, th');
      cells.forEach((cell) => {
        (cell as HTMLElement).style.removeProperty('height');
        const pTags = cell.querySelectorAll('p');
        pTags.forEach(p => (p as HTMLElement).style.removeProperty('margin'));
      });
      
      const cell = row.children[0] as HTMLElement;
      if (cell) {
        try {
          const pos = editor.view.posAtDOM(cell, 0);
          const $pos = editor.view.state.doc.resolve(pos);
          let rowPos = -1;
          for (let d = $pos.depth; d > 0; d--) {
            if ($pos.node(d).type.name === 'tableRow') {
              rowPos = $pos.before(d);
              break;
            }
          }
          if (rowPos !== -1) {
            const tr = editor.view.state.tr;
            const node = editor.view.state.doc.nodeAt(rowPos);
            if (node) {
              tr.setNodeMarkup(rowPos, null, { ...node.attrs, height: currentHeight });
              editor.view.dispatch(tr);
            }
          }
        } catch (err) {
          console.warn("Error setting row height", err);
        }
      }
    }
  }

  isResizingRow.value = false;
  resizingRowIndex.value = null;
  if (table) updatePositions(table);
};

// ── 鼠标与悬停状态 ────────────────────────────────────────────────────
const handleMouseMove = (e: MouseEvent) => {
  if (!editorRef?.value) return;
  lastMouseX = e.clientX; lastMouseY = e.clientY;
  cancelHide();
  isOverControl.value = false;

  const target = e.target as HTMLElement;
  const table = target.closest('table');

  if (!table) { scheduleHide(); return; }
  
  hoveredTable.value = table;
  isHoveringTable.value = true;
  updatePositions(table);
};

const handleScroll = () => {
  if (isHoveringTable.value && hoveredTable.value) {
    updatePositions(hoveredTable.value);
    showTableMenu.value = false;
    showContextMenu.value = false;
  }
};

const handleMouseLeave = () => scheduleHide();

const keepVisible  = () => { cancelHide(); isOverControl.value = true; };
const cancelHide   = () => { if (hideTimer) { clearTimeout(hideTimer); hideTimer = null; } };

const onControlLeave = () => {
  isOverControl.value = false;
  scheduleHide();
};

const scheduleHide = () => {
  if (hideTimer) clearTimeout(hideTimer);
  hideTimer = setTimeout(() => {
    if (isOverControl.value || isResizingRow.value || showTableMenu.value || showContextMenu.value) return;

    const el = document.elementFromPoint(lastMouseX, lastMouseY);
    const stillOnAny = el && (
      !!el.closest('table') ||
      !!el.closest('.WXE-tg-table-handle-container') ||
      !!el.closest('.WXE-tg-col-headers') ||
      !!el.closest('.WXE-tg-row-headers') ||
      !!el.closest('.WXE-tg-col-dots') ||
      !!el.closest('.WXE-tg-row-dots') ||
      !!el.closest('.WXE-tg-row-resizers') ||
      !!el.closest('.WXE-table-context-menu')
    );
    if (stillOnAny) return;

    tableRect.value = null;
    isHoveringTable.value = false;
    showTableMenu.value = false;
    showContextMenu.value = false;
    tableBubbleVisible.value = false;
    activeColIndices.value = [];
    activeRowIndices.value = [];
  }, 200);
};

const onEditorPointerDown = (e: MouseEvent) => {
  showContextMenu.value = false;
  if (!e.target || !(e.target as HTMLElement).closest('.WXE-table-options-menu')) {
    showTableMenu.value = false;
  }
};

// ── 右键菜单事件 ──────────────────────────────────────────────────────
const handleContextMenu = (e: MouseEvent) => {
  const target = e.target as HTMLElement;
  const table = target.closest('table');
  if (!table) return;

  const cell = target.closest('td, th') as HTMLElement;
  if (!cell) return;

  e.preventDefault();
  contextMenuPos.value = { x: e.clientX, y: e.clientY };
  showContextMenu.value = true;
  keepVisible();

  // 如果右键单击的单元格尚未处于当前选择中，则聚焦该单元格
  focusCell(cell);
};

// ── 表格操作命令 ──────────────────────────────────────────────────────
const toggleTableMenu = () => {
  showTableMenu.value = !showTableMenu.value;
  if (showTableMenu.value) {
    tableBubbleVisible.value = true;
    const editor = editorRef?.value;
    if (!editor) return;
    const table = hoveredTable.value || (editor.view?.dom?.querySelector('table') as HTMLElement | null);
    if (table) {
      const firstCell = table.querySelector('td, th') as HTMLElement;
      if (firstCell) focusCell(firstCell);
    }
  } else {
    tableBubbleVisible.value = false;
  }
};

const deleteTable = () => {
  editorRef.value?.chain().focus().deleteTable().run();
  showTableMenu.value = false;
  showContextMenu.value = false;
  tableRect.value = null;
};

const toggleHeaderRow = () => {
  editorRef.value?.chain().focus().toggleHeaderRow().run();
};

const toggleHeaderColumn = () => {
  editorRef.value?.chain().focus().toggleHeaderColumn().run();
};

const distributeColumns = () => {
  const ed = editorRef.value;
  if (!ed) return;
  ed.chain().focus().command(({ tr, state }: any) => {
    let pos = -1;
    const { $from } = state.selection;
    for (let i = $from.depth; i > 0; i--) {
      if ($from.node(i).type.name === 'table') {
        pos = $from.before(i);
        break;
      }
    }
    if (pos !== -1) {
      const table = tr.doc.nodeAt(pos);
      if (table) {
        table.descendants((node: any, p: number) => {
          if (node.type.name === 'tableCell' || node.type.name === 'tableHeader') {
            if (node.attrs.colwidth) {
              tr.setNodeMarkup(pos + 1 + p, null, { ...node.attrs, colwidth: null });
            }
          }
        });
      }
    }
    return true;
  }).run();
  showTableMenu.value = false;
  nextTick(refreshTableRect);
};

const clearTableContent = () => {
  const ed = editorRef.value;
  if (!ed) return;
  ed.chain().focus().command(({ tr, state }: any) => {
    const { $from } = state.selection;
    for (let i = $from.depth; i > 0; i--) {
      if ($from.node(i).type.name === 'table') {
        const pos = $from.before(i);
        const table = tr.doc.nodeAt(pos);
        if (table) {
          table.descendants((node: any, p: number) => {
            if (node.type.name === 'tableCell' || node.type.name === 'tableHeader') {
              const cellPos = pos + 1 + p;
              const cellNode = tr.doc.nodeAt(cellPos);
              if (cellNode && cellNode.content.size > 0) {
                tr.replaceWith(cellPos + 1, cellPos + cellNode.nodeSize - 1, state.schema.nodes.paragraph.create());
              }
            }
          });
        }
        break;
      }
    }
    return true;
  }).run();
  showTableMenu.value = false;
  showContextMenu.value = false;
};

const focusCell = (cell: HTMLElement) => {
  const editor = editorRef?.value;
  if (!editor) return;
  try {
    const pos = editor.view.posAtDOM(cell, 0);
    const { state } = editor.view;
    const sel = (state.selection.constructor as any).near(state.doc.resolve(pos));
    editor.view.dispatch(state.tr.setSelection(sel));
  } catch { cell.click(); }
};

const selectColumn = (index: number) => {
  const editor = editorRef?.value; if (!editor) return;
  const table = hoveredTable.value || (editor.view?.dom?.querySelector('table') as HTMLElement | null);
  if (!table) return;
  const firstRow = table.querySelector('tr');
  const cell = firstRow?.children[index] as HTMLElement;
  if (!cell) return;
  
  try {
    let pos = editor.view.posAtDOM(cell, 0);
    let $pos = editor.view.state.doc.resolve(pos);
    for (let d = $pos.depth; d > 0; d--) {
      if ($pos.node(d).type.name === 'tableCell' || $pos.node(d).type.name === 'tableHeader') {
        pos = $pos.before(d);
        break;
      }
    }
    const $cellPos = editor.view.state.doc.resolve(pos);
    const sel = CellSelection.colSelection($cellPos);
    editor.view.dispatch(editor.view.state.tr.setSelection(sel));
    editor.chain().focus().run();
    tableBubbleVisible.value = true;
    activeColIndices.value = [index];
    activeRowIndices.value = [];
  } catch (e) {
    console.warn("Failed to select column", e);
  }
};

const selectRow = (index: number) => {
  const editor = editorRef?.value; if (!editor) return;
  const table = hoveredTable.value || (editor.view?.dom?.querySelector('table') as HTMLElement | null);
  const row = table?.querySelectorAll('tr')[index];
  const cell = row?.children[0] as HTMLElement;
  if (!cell) return;

  try {
    let pos = editor.view.posAtDOM(cell, 0);
    let $pos = editor.view.state.doc.resolve(pos);
    for (let d = $pos.depth; d > 0; d--) {
      if ($pos.node(d).type.name === 'tableCell' || $pos.node(d).type.name === 'tableHeader') {
        pos = $pos.before(d);
        break;
      }
    }
    const $cellPos = editor.view.state.doc.resolve(pos);
    const sel = CellSelection.rowSelection($cellPos);
    editor.view.dispatch(editor.view.state.tr.setSelection(sel));
    editor.chain().focus().run();
    tableBubbleVisible.value = true;
    activeRowIndices.value = [index];
    activeColIndices.value = [];
  } catch (e) {
    console.warn("Failed to select row", e);
  }
};

const insertColumnAt = (col: { index: number, type: 'before' | 'after' }) => {
  const editor = editorRef?.value; if (!editor) return;
  const table = hoveredTable.value || (editor.view?.dom?.querySelector('table') as HTMLElement | null);
  if (!table) return;
  const firstRow = table.querySelector('tr');
  if (!firstRow) return;
  const cell = firstRow.children[col.index] as HTMLElement;
  if (cell) {
    focusCell(cell);
    if (col.type === 'before') {
      editor.chain().focus().addColumnBefore().run();
    } else {
      editor.chain().focus().addColumnAfter().run();
    }
    nextTick(refreshTableRect);
  }
};

const insertRowAt = (rowItem: { index: number, type: 'before' | 'after' }) => {
  const editor = editorRef?.value; if (!editor) return;
  const table = hoveredTable.value || (editor.view?.dom?.querySelector('table') as HTMLElement | null);
  if (!table) return;
  const rowsNodes = Array.prototype.slice.call(table.querySelectorAll('tr')) as HTMLElement[];
  const row = rowsNodes[rowItem.index];
  if (!row) return;
  const cell = row.children[0] as HTMLElement;
  if (cell) {
    focusCell(cell);
    if (rowItem.type === 'before') {
      editor.chain().focus().addRowBefore().run();
    } else {
      editor.chain().focus().addRowAfter().run();
    }
    nextTick(refreshTableRect);
  }
};

const insertRowAbove = () => {
  editorRef.value?.chain().focus().addRowBefore().run();
  showTableMenu.value = false;
  showContextMenu.value = false;
  nextTick(refreshTableRect);
};

const insertRowBelow = () => {
  editorRef.value?.chain().focus().addRowAfter().run();
  showTableMenu.value = false;
  showContextMenu.value = false;
  nextTick(refreshTableRect);
};

const insertColLeft = () => {
  editorRef.value?.chain().focus().addColumnBefore().run();
  showTableMenu.value = false;
  showContextMenu.value = false;
  nextTick(refreshTableRect);
};

const insertColRight = () => {
  editorRef.value?.chain().focus().addColumnAfter().run();
  showTableMenu.value = false;
  showContextMenu.value = false;
  nextTick(refreshTableRect);
};

const deleteRow = () => {
  editorRef.value?.chain().focus().deleteRow().run();
  showContextMenu.value = false;
  nextTick(refreshTableRect);
};

const deleteColumn = () => {
  editorRef.value?.chain().focus().deleteColumn().run();
  showContextMenu.value = false;
  nextTick(refreshTableRect);
};

const mergeCells = () => {
  editorRef.value?.chain().focus().mergeCells().run();
  showContextMenu.value = false;
  nextTick(refreshTableRect);
};

const splitCell = () => {
  editorRef.value?.chain().focus().splitCell().run();
  showContextMenu.value = false;
  nextTick(refreshTableRect);
};

const setCellBg = (color: string | null) => {
  const ed = editorRef.value;
  if (!ed) return;
  ed.chain().focus().setCellAttribute('backgroundColor', color).run();
  showContextMenu.value = false;
};

const setTextAlign = (align: string) => {
  editorRef.value?.chain().focus().setTextAlign(align).run();
  showContextMenu.value = false;
};

const setVerticalAlign = (align: string) => {
  editorRef.value?.chain().focus().setCellAttribute('verticalAlign', align).run();
  showContextMenu.value = false;
};

const refreshTableRect = () => {
  const table = hoveredTable.value || (editorRef?.value?.view?.dom?.querySelector('table') as HTMLElement | null);
  if (table && isHoveringTable.value) {
    updatePositions(table);
  }
};

// ── 生命周期 ──────────────────────────────────────────────────────────
let editorDomRef: HTMLElement | null = null;
let scrollContainer: HTMLElement | null = null;

const attachListeners = () => {
  const dom: HTMLElement | null = editorRef?.value?.view?.dom ?? null;
  if (dom) {
    editorDomRef = dom;
    dom.addEventListener('mousemove', handleMouseMove);
    dom.addEventListener('mouseleave', handleMouseLeave);
    dom.addEventListener('pointerdown', onEditorPointerDown);
    dom.addEventListener('contextmenu', handleContextMenu);
    
    scrollContainer = window as any;
    if (scrollContainer) {
      scrollContainer.addEventListener('scroll', handleScroll, { capture: true, passive: true });
    }
  } else { setTimeout(attachListeners, 300); }
};

onMounted(() => attachListeners());
onBeforeUnmount(() => {
  editorDomRef?.removeEventListener('mousemove', handleMouseMove);
  editorDomRef?.removeEventListener('mouseleave', handleMouseLeave);
  editorDomRef?.removeEventListener('pointerdown', onEditorPointerDown);
  editorDomRef?.removeEventListener('contextmenu', handleContextMenu);
  if (scrollContainer) {
    scrollContainer.removeEventListener('scroll', handleScroll, { capture: true } as any);
  }
  if (hideTimer) clearTimeout(hideTimer);
});
</script>

<style scoped>
:deep(.WXE-table td), :deep(.WXE-table th) {
  box-sizing: border-box;
}
:deep(.WXE-table tr) {
  box-sizing: border-box;
}

/* ① 左上角飞书同款胶囊手柄 */
.WXE-tg-table-handle-container {
  z-index: 200;
  pointer-events: auto;
}

.WXE-tg-table-handle {
  display: flex;
  align-items: center;
  justify-content: center;
  background: #ffffff;
  color: #8f959e;
  border: 1px solid #dee0e3;
  border-radius: 6px;
  cursor: grab;
  width: 100%;
  height: 100%;
  box-sizing: border-box;
  box-shadow: 0 2px 4px rgba(31, 35, 41, 0.08);
  transition: background 0.15s, border-color 0.15s, box-shadow 0.15s;
  user-select: none;
}

.WXE-tg-table-handle:hover,
.WXE-tg-table-handle.is-active {
  background: #f5f6f7;
  border-color: #bbbfc4;
  box-shadow: 0 4px 8px rgba(31, 35, 41, 0.12);
}

.WXE-tg-table-handle .table-icon {
  color: #2dbeab;
  margin-right: 4px;
}

.WXE-tg-table-handle .drag-icon {
  color: #8f959e;
}

/* 飞书同款下拉菜单 */
.WXE-table-options-menu,
.WXE-table-context-menu {
  position: absolute;
  top: 100%;
  left: 0;
  margin-top: 6px;
  background: #ffffff;
  border: 1px solid #dee0e3;
  box-shadow: 0 8px 24px rgba(31, 35, 41, 0.12), 0 2px 6px rgba(31, 35, 41, 0.04);
  border-radius: 8px;
  padding: 4px;
  min-width: 160px;
  z-index: 250;
  user-select: none;
}

.WXE-table-context-menu {
  position: fixed;
  margin-top: 0;
}

.dropdown-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 6px 12px;
  font-size: 13px;
  color: #1f2329;
  border-radius: 4px;
  cursor: pointer;
  white-space: nowrap;
  transition: background 0.12s;
}

.dropdown-item:hover {
  background: #f5f6f7;
  color: #1f2329;
}

.dropdown-item.is-disabled {
  opacity: 0.4;
  cursor: not-allowed;
  pointer-events: none;
}

.dropdown-item.danger {
  color: #f54a45;
}

.dropdown-item.danger:hover {
  background: #fee2e2;
  color: #d83935;
}

.divider-horizontal {
  height: 1px;
  background: #dee0e3;
  margin: 4px 0;
}

.toggle-switch {
  width: 28px;
  height: 16px;
  background: #dee0e3;
  border-radius: 8px;
  position: relative;
  transition: all 0.2s;
}

.toggle-switch::after {
  content: '';
  position: absolute;
  left: 2px;
  top: 2px;
  width: 12px;
  height: 12px;
  background: white;
  border-radius: 50%;
  box-shadow: 0 1px 2px rgba(0,0,0,0.2);
  transition: all 0.2s;
}

.toggle-switch.is-active {
  background: #1456f0;
}

.toggle-switch.is-active::after {
  transform: translateX(12px);
}

.has-submenu { position: relative; }
.submenu {
  position: absolute;
  left: 100%;
  top: -4px;
  margin-left: 4px;
  z-index: 260;
  background: #ffffff;
  border: 1px solid #dee0e3;
  box-shadow: 0 8px 24px rgba(31, 35, 41, 0.12);
  border-radius: 8px;
  padding: 4px;
  min-width: 120px;
}

/* ② 顶部列控制条 (table-header-bar--col) */
.WXE-tg-col-headers {
  pointer-events: none;
  z-index: 202;
}

.col-header-tab-wrapper {
  pointer-events: auto;
  box-sizing: border-box;
  display: flex;
  align-items: flex-end;
  position: relative;
}

.col-header-tab-wrapper.is-hover {
  z-index: 210;
}

.col-header-tab {
  width: 100%;
  height: 10px;
  margin: 0 1px;
  background: #eff0f1;
  border-radius: 4px 4px 0 0;
  cursor: pointer;
  transition: background 0.15s ease;
}

.col-header-tab:hover,
.col-header-tab.is-hover {
  background: #dee0e3;
}

.col-header-tab.is-selected {
  background: #1456f0 !important;
}

/* ③ 左侧行控制条 (table-header-bar--row) */
.WXE-tg-row-headers {
  pointer-events: none;
  z-index: 202;
}

.row-header-tab-wrapper {
  pointer-events: auto;
  box-sizing: border-box;
  display: flex;
  justify-content: flex-end;
  position: relative;
}

.row-header-tab-wrapper.is-hover {
  z-index: 210;
}

.row-header-tab {
  width: 10px;
  height: 100%;
  margin: 1px 0;
  background: #eff0f1;
  border-radius: 4px 0 0 4px;
  cursor: pointer;
  transition: background 0.15s ease;
}

.row-header-tab:hover,
.row-header-tab.is-hover {
  background: #dee0e3;
}

.row-header-tab.is-selected {
  background: #1456f0 !important;
}

/* ④ 插入点与贯穿引导线 */
.WXE-tg-col-dots, .WXE-tg-row-dots, .WXE-tg-row-resizers {
  pointer-events: none;
  z-index: 205;
}

.col-insert-hotzone, .row-insert-hotzone {
  pointer-events: auto;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
}

.insert-point-dot {
  width: 3px;
  height: 3px;
  background: #bbbfc4;
  border-radius: 50%;
  transition: transform 0.15s ease, background 0.15s ease;
}

.insert-plus-btn {
  position: relative;
  width: 16px;
  height: 16px;
  border-radius: 50%;
  background: #1456f0;
  color: #ffffff;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 2px 6px rgba(20, 86, 240, 0.4);
  transition: transform 0.15s ease;
}

.insert-plus-btn:hover {
  transform: scale(1.1);
}

.insert-guideline-vertical {
  background: #1456f0;
  pointer-events: none;
  z-index: 204;
}

.insert-guideline-horizontal {
  background: #1456f0;
  pointer-events: none;
  z-index: 204;
}

/* 飞书同款 Tooltip */
.feishu-tooltip {
  position: absolute;
  background: #1f2329;
  color: #ffffff;
  font-size: 12px;
  padding: 4px 8px;
  border-radius: 4px;
  white-space: nowrap;
  pointer-events: none;
  box-shadow: 0 4px 8px rgba(0, 0, 0, 0.2);
  z-index: 270;
  line-height: 1.2;
}

.feishu-tooltip-top {
  bottom: calc(100% + 6px);
  left: 50%;
  transform: translateX(-50%);
}

.feishu-tooltip-right {
  left: calc(100% + 6px);
  top: 50%;
  transform: translateY(-50%);
}

.feishu-tooltip-left {
  right: calc(100% + 6px);
  top: 50%;
  transform: translateY(-50%);
}

.feishu-tooltip-bottom {
  top: calc(100% + 6px);
  left: 50%;
  transform: translateX(-50%);
}

.tooltip-arrow-down {
  position: absolute;
  top: 100%;
  left: 50%;
  transform: translateX(-50%);
  width: 0;
  height: 0;
  border-left: 4px solid transparent;
  border-right: 4px solid transparent;
  border-top: 4px solid #1f2329;
}

.tooltip-arrow-up {
  position: absolute;
  bottom: 100%;
  left: 50%;
  transform: translateX(-50%);
  width: 0;
  height: 0;
  border-left: 4px solid transparent;
  border-right: 4px solid transparent;
  border-bottom: 4px solid #1f2329;
}

.tooltip-arrow-left {
  position: absolute;
  right: 100%;
  top: 50%;
  transform: translateY(-50%);
  width: 0;
  height: 0;
  border-top: 4px solid transparent;
  border-bottom: 4px solid transparent;
  border-right: 4px solid #1f2329;
}

.tooltip-arrow-right {
  position: absolute;
  left: 100%;
  top: 50%;
  transform: translateY(-50%);
  width: 0;
  height: 0;
  border-top: 4px solid transparent;
  border-bottom: 4px solid transparent;
  border-left: 4px solid #1f2329;
}

/* ⑥ 行高拖拽手柄 */
.inner-row-resize-handle {
  position: absolute;
  cursor: row-resize;
  pointer-events: auto;
  z-index: 206;
  display: flex;
  align-items: center;
}

.row-resizer-line {
  width: 100%;
  height: 2px;
  background: transparent;
  transition: background 0.15s ease;
}

.inner-row-resize-handle:hover .row-resizer-line,
.inner-row-resize-handle.is-resizing .row-resizer-line {
  background: #1456f0;
}

/* 单元格底色面板 */
.context-submenu-section {
  padding: 4px 10px;
}

.context-section-label {
  font-size: 11px;
  color: #8f959e;
  margin-bottom: 6px;
}

.feishu-color-grid {
  display: grid;
  grid-template-columns: repeat(5, 20px);
  gap: 6px;
}

.feishu-color-circle {
  width: 20px;
  height: 20px;
  border-radius: 4px;
  border: 1px solid #dee0e3;
  cursor: pointer;
  box-sizing: border-box;
  transition: transform 0.12s, border-color 0.12s;
}

.feishu-color-circle:hover {
  transform: scale(1.15);
  border-color: #1456f0;
}

.feishu-color-circle.reset-circle {
  display: flex;
  align-items: center;
  justify-content: center;
  background: #ffffff;
  color: #8f959e;
}

.wt-fade-enter-active, .wt-fade-leave-active { transition: opacity .15s, transform .15s; }
.wt-fade-enter-from, .wt-fade-leave-to { opacity: 0; transform: scale(.95); }
</style>
