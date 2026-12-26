<template>
  <bubble-menu
    v-if="editor"
    :editor="editor"
    :tippy-options="tippyOptions"
    class="WXE-format-bubble-menu"
    :should-show="shouldShow"
  >
    <div class="menu-inner">
      <!-- Text Type / Size -->
      <div class="dropdown-container" @mouseenter="showTextType = true" @mouseleave="showTextType = false">
        <button type="button" class="menu-btn with-arrow" title="文字大小" @mousedown.prevent>
          T
          <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="6 9 12 15 18 9"/></svg>
        </button>
        <div v-show="showTextType" class="dropdown-menu">
          <div class="dropdown-item" @mousedown.prevent @click="editor.chain().focus().setParagraph().run()" :class="{ 'is-active': editor.isActive('paragraph') }">正文</div>
          <div class="dropdown-item" @mousedown.prevent @click="editor.chain().focus().toggleHeading({ level: 1 }).run()" :class="{ 'is-active': editor.isActive('heading', { level: 1 }) }">标题 1</div>
          <div class="dropdown-item" @mousedown.prevent @click="editor.chain().focus().toggleHeading({ level: 2 }).run()" :class="{ 'is-active': editor.isActive('heading', { level: 2 }) }">标题 2</div>
          <div class="dropdown-item" @mousedown.prevent @click="editor.chain().focus().toggleHeading({ level: 3 }).run()" :class="{ 'is-active': editor.isActive('heading', { level: 3 }) }">标题 3</div>
        </div>
      </div>

      <div class="divider"></div>

      <!-- Alignment -->
      <div class="dropdown-container" @mouseenter="showAlign = true; verticalAlignMessage = ''" @mouseleave="showAlign = false">
        <button type="button" class="menu-btn with-arrow" title="对齐效果" @mousedown.prevent>
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="3" y1="6" x2="21" y2="6"/><line x1="3" y1="12" x2="15" y2="12"/><line x1="3" y1="18" x2="21" y2="18"/></svg>
          <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="6 9 12 15 18 9"/></svg>
        </button>
        <div v-show="showAlign" class="dropdown-menu align-menu">
          <div class="dropdown-item" @mousedown.prevent @click="editor.chain().focus().setTextAlign('left').run()" :class="{ 'is-active': editor.isActive({ textAlign: 'left' }) }">
            <svg class="align-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="3" y1="6" x2="15" y2="6"/><line x1="3" y1="12" x2="21" y2="12"/><line x1="3" y1="18" x2="15" y2="18"/></svg>
            <span class="align-text">左对齐</span>
            <svg v-if="editor.isActive({ textAlign: 'left' })" class="check-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="20 6 9 17 4 12"/></svg>
          </div>
          <div class="dropdown-item" @mousedown.prevent @click="editor.chain().focus().setTextAlign('center').run()" :class="{ 'is-active': editor.isActive({ textAlign: 'center' }) }">
            <svg class="align-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="6" y1="6" x2="18" y2="6"/><line x1="3" y1="12" x2="21" y2="12"/><line x1="6" y1="18" x2="18" y2="18"/></svg>
            <span class="align-text">居中对齐</span>
            <svg v-if="editor.isActive({ textAlign: 'center' })" class="check-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="20 6 9 17 4 12"/></svg>
          </div>
          <div class="dropdown-item" @mousedown.prevent @click="editor.chain().focus().setTextAlign('right').run()" :class="{ 'is-active': editor.isActive({ textAlign: 'right' }) }">
            <svg class="align-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="9" y1="6" x2="21" y2="6"/><line x1="3" y1="12" x2="21" y2="12"/><line x1="9" y1="18" x2="21" y2="18"/></svg>
            <span class="align-text">右对齐</span>
            <svg v-if="editor.isActive({ textAlign: 'right' })" class="check-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="20 6 9 17 4 12"/></svg>
          </div>
          <div class="dropdown-item" @mousedown.prevent @click="editor.chain().focus().setTextAlign('justify').run()" :class="{ 'is-active': editor.isActive({ textAlign: 'justify' }) }">
            <svg class="align-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="3" y1="6" x2="21" y2="6"/><line x1="3" y1="12" x2="21" y2="12"/><line x1="3" y1="18" x2="21" y2="18"/></svg>
            <span class="align-text">两端对齐</span>
            <svg v-if="editor.isActive({ textAlign: 'justify' })" class="check-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="20 6 9 17 4 12"/></svg>
          </div>
          <div class="divider-horizontal"></div>
          <div class="dropdown-item" @mousedown.prevent @click="setVerticalAlign('top')" :class="{ 'is-active': isVerticalAlign('top') }">
            <svg class="align-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="4" y1="4" x2="20" y2="4"/><line x1="12" y1="8" x2="12" y2="20"/><polyline points="8 12 12 8 16 12"/></svg>
            <span class="align-text">顶部对齐</span>
            <svg v-if="isVerticalAlign('top')" class="check-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="20 6 9 17 4 12"/></svg>
          </div>
          <div class="dropdown-item" @mousedown.prevent @click="setVerticalAlign('middle')" :class="{ 'is-active': isVerticalAlign('middle') }">
            <svg class="align-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="4" y1="12" x2="20" y2="12"/><line x1="12" y1="4" x2="12" y2="8"/><polyline points="8 8 12 12 16 8"/><line x1="12" y1="20" x2="12" y2="16"/><polyline points="8 16 12 12 16 16"/></svg>
            <span class="align-text">垂直居中</span>
            <svg v-if="isVerticalAlign('middle')" class="check-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="20 6 9 17 4 12"/></svg>
          </div>
          <div class="dropdown-item" @mousedown.prevent @click="setVerticalAlign('bottom')" :class="{ 'is-active': isVerticalAlign('bottom') }">
            <svg class="align-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="4" y1="20" x2="20" y2="20"/><line x1="12" y1="4" x2="12" y2="16"/><polyline points="8 12 12 16 16 12"/></svg>
            <span class="align-text">底部对齐</span>
            <svg v-if="isVerticalAlign('bottom')" class="check-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="20 6 9 17 4 12"/></svg>
          </div>
          <div v-if="verticalAlignMessage" class="align-message" role="status">{{ verticalAlignMessage }}</div>
        </div>
      </div>

      <template v-if="!isFormulaSelection">
        <div class="divider"></div>

        <!-- Bold -->
        <button
          type="button"
          class="menu-btn font-bold" 
          :class="{ 'is-active': editor.isActive('bold') }" 
          @mousedown.prevent
          @click="editor.chain().focus().toggleBold().run()"
          title="加粗"
        >
          B
        </button>

        <!-- Italic -->
        <button
          type="button"
          class="menu-btn font-italic" 
          :class="{ 'is-active': editor.isActive('italic') }" 
          @mousedown.prevent
          @click="editor.chain().focus().toggleItalic().run()"
          title="斜体"
        >
          I
        </button>

        <!-- Underline -->
        <button
          type="button"
          class="menu-btn font-underline" 
          :class="{ 'is-active': editor.isActive('underline') }" 
          @mousedown.prevent
          @click="editor.chain().focus().toggleUnderline().run()"
          title="下划线"
        >
          U
        </button>

        <div class="divider"></div>
      </template>

      <!-- Question Highlight Marker (From HighlightBubble.vue) -->
      <template v-if="!isFormulaSelection && hasHighlightTool && activeHighlightIds.length > 0">
        <div class="WXE-bubble-tag-group">
          <span
            v-for="id in activeHighlightIds"
            :key="id"
            class="WXE-bubble-tag"
          >
            已标记
            <i class="close-icon" @mousedown.prevent @click.stop="removeHighlight(id)">×</i>
          </span>
        </div>
      </template>

      <button
        type="button"
        v-if="!isFormulaSelection && hasHighlightTool"
        class="menu-btn highlight-btn" 
        @mousedown.prevent
        @click="addHighlight"
        title="标记高亮"
      >
        <span class="icon">🖍️</span>
      </button>

      <!-- Color / Background Color Dropdown -->
      <div class="dropdown-container" @mouseenter="showColor = true" @mouseleave="showColor = false">
        <button type="button" class="menu-btn with-arrow" title="颜色/背景色" @mousedown.prevent>
          A
          <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="6 9 12 15 18 9"/></svg>
        </button>
        <div v-show="showColor" class="dropdown-menu color-menu">
          <div class="color-section">
            <div class="color-title">文字颜色</div>
            <div class="color-grid">
              <div v-for="c in colors" :key="'text'+c" class="color-btn" :style="{ backgroundColor: c }" @mousedown.prevent @click="editor.chain().focus().setColor(c).run()"></div>
              <div class="color-btn reset-btn" @mousedown.prevent @click="editor.chain().focus().unsetColor().run()" title="默认颜色">✕</div>
            </div>
          </div>
          <div class="color-section">
            <div class="color-title">背景色</div>
            <div class="color-grid">
              <div v-for="c in bgColors" :key="'bg'+c" class="color-btn" :style="{ backgroundColor: c }" @mousedown.prevent @click="setBackgroundColor(c)"></div>
              <div class="color-btn reset-btn" @mousedown.prevent @click="unsetBackgroundColor()" title="默认背景">✕</div>
            </div>
          </div>
        </div>
      </div>

      <!-- Table Actions (visible only in table) -->
      <template v-if="editor.isActive('table')">
        <div class="divider"></div>

        <!-- 单元格底色 (飞书色盘) -->
        <div class="dropdown-container" @mouseenter="showCellBg = true" @mouseleave="showCellBg = false">
          <button type="button" class="menu-btn with-arrow" title="单元格底色" @mousedown.prevent>
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <path d="M19 11l-8-8-8.5 8.5a2.12 2.12 0 0 0 0 3l5.5 5.5"/>
              <path d="M22 20H2"/>
              <path d="M14 6l6 6"/>
              <path d="M17 13l-4 4"/>
            </svg>
            <svg width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="6 9 12 15 18 9"/></svg>
          </button>
          <div v-show="showCellBg" class="dropdown-menu color-menu">
            <div class="color-section">
              <div class="color-title">单元格底色</div>
              <div class="color-grid">
                <div v-for="c in feishuCellBgList" :key="'cell-bg-'+c.color" class="color-btn" :style="{ backgroundColor: c.color }" :title="c.label" @mousedown.prevent @click="setBackgroundColor(c.color)"></div>
                <div class="color-btn reset-btn" @mousedown.prevent @click="unsetBackgroundColor()" title="清除底色">✕</div>
              </div>
            </div>
          </div>
        </div>

        <!-- Merge Cells -->
        <button
          type="button"
          class="menu-btn" 
          :disabled="!editor.can().mergeCells()"
          :style="{ opacity: editor.can().mergeCells() ? 1 : 0.4, cursor: editor.can().mergeCells() ? 'pointer' : 'not-allowed' }"
          @mousedown.prevent
          @click="editor.chain().focus().mergeCells().run()"
          title="合并单元格"
        >
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <rect width="18" height="18" x="3" y="3" rx="2" ry="2"/>
            <path d="M9 3v18M15 3v18" stroke-dasharray="2 2" v-if="!editor.can().mergeCells()"/>
            <path d="M15 12H9M11 10l-2 2 2 2M13 10l2 2-2 2" v-if="editor.can().mergeCells()"/>
            <path d="M15 12H9" v-else/>
          </svg>
        </button>
        <!-- Split Cell -->
        <button
          type="button"
          class="menu-btn" 
          :disabled="!editor.can().splitCell()"
          :style="{ opacity: editor.can().splitCell() ? 1 : 0.4, cursor: editor.can().splitCell() ? 'pointer' : 'not-allowed' }"
          @mousedown.prevent
          @click="editor.chain().focus().splitCell().run()"
          title="拆分单元格"
        >
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <rect width="18" height="18" x="3" y="3" rx="2" ry="2"/>
            <line x1="12" y1="3" x2="12" y2="21"/>
            <path d="M9 12h6M11 10l-2 2 2 2M13 10l2 2-2 2"/>
          </svg>
        </button>

        <!-- 行列快捷操作 -->
        <div class="dropdown-container" @mouseenter="showTableOps = true" @mouseleave="showTableOps = false">
          <button type="button" class="menu-btn with-arrow" title="表格行列操作" @mousedown.prevent>
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <rect x="3" y="3" width="18" height="18" rx="2"/>
              <line x1="3" y1="12" x2="21" y2="12"/>
              <line x1="12" y1="3" x2="12" y2="21"/>
            </svg>
            <svg width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="6 9 12 15 18 9"/></svg>
          </button>
          <div v-show="showTableOps" class="dropdown-menu table-ops-menu">
            <div class="dropdown-item" @mousedown.prevent @click="editor.chain().focus().addRowBefore().run()">在上方插入行</div>
            <div class="dropdown-item" @mousedown.prevent @click="editor.chain().focus().addRowAfter().run()">在下方插入行</div>
            <div class="dropdown-item" @mousedown.prevent @click="editor.chain().focus().addColumnBefore().run()">在左侧插入列</div>
            <div class="dropdown-item" @mousedown.prevent @click="editor.chain().focus().addColumnAfter().run()">在右侧插入列</div>
            <div class="divider-horizontal"></div>
            <div class="dropdown-item" @mousedown.prevent @click="editor.chain().focus().deleteRow().run()">删除当前行</div>
            <div class="dropdown-item" @mousedown.prevent @click="editor.chain().focus().deleteColumn().run()">删除当前列</div>
            <div class="dropdown-item danger" @mousedown.prevent @click="editor.chain().focus().deleteTable().run()">删除表格</div>
          </div>
        </div>
      </template>

    </div>
  </bubble-menu>
</template>

<script setup lang="ts">
import { ref, inject, computed } from 'vue';
import { BubbleMenu } from '@tiptap/vue-3';
import { posToDOMRect } from '@tiptap/core';
import { generateHighlightId } from '../utils/idGenerator';
import { isFreeLayoutVerticalAlign, isSelectionInFreeLayout, setFreeLayoutVerticalAlign } from '../freeLayout/commands';
import type { VerticalAlign as LayoutVerticalAlign } from '../freeLayout/layout';

const editorRef = inject<any>('editor');
const editor = editorRef;

const showTextType = ref(false);
const showAlign = ref(false);
const verticalAlignMessage = ref('');
const showColor = ref(false);
const showCellBg = ref(false);
const showTableOps = ref(false);

// 飞书标准单元格背景配色盘
const feishuCellBgList = [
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

const hasHighlightTool = computed(() => {
  if (!editor.value) return false;
  return editor.value.extensionManager.extensions.some((e: any) => e.name === 'questionHighlight');
});

const colors = ['#e03131', '#ea580c', '#d97706', '#65a30d', '#16a34a', '#0d9488', '#0891b2', '#0284c7', '#2563eb', '#4f46e5', '#7c3aed', '#9333ea', '#c026d3', '#db2777'];
const bgColors = ['#fee2e2', '#ffedd5', '#fef3c7', '#fefce8', '#ecfccb', '#dcfce7', '#d1fae5', '#ccfbf1', '#cffafe', '#e0f2fe', '#e0e7ff', '#e2e8f0', '#ede9fe', '#f3e8ff', '#fae8ff', '#fce7f3'];

/**
 * 获取当前选区内所有的高亮 ID
 */
const activeHighlightIds = computed(() => {
  if (!editor.value) return [];
  const { state } = editor.value;
  const { from, to } = state.selection;
  const ids = new Set<string>();

  state.doc.nodesBetween(from, to, (node: any) => {
    if (node.marks) {
      node.marks.forEach((mark: any) => {
        if (mark.type.name === 'questionHighlight' && mark.attrs.id) {
          ids.add(mark.attrs.id);
        }
      });
    }
  });
  return Array.from(ids);
});

/**
 * 命令：添加高亮
 */
const addHighlight = () => {
  if (!editor.value) return;
  const { state } = editor.value;
  const { from, to } = state.selection;

  let isAlreadyHighlighted = false;
  state.doc.nodesBetween(from, to, (node: any) => {
    if (
        node.marks &&
        node.marks.some((m: any) => m.type.name === "questionHighlight")
    ) {
      isAlreadyHighlighted = true;
    }
  });
  if (isAlreadyHighlighted) {
    alert(
        "该区域已存在标记高亮！\n\n- 如果多道题考同一句话，请直接在右侧题库中关联现有的锚点。\n- 如果需要扩大高亮范围，请先点击【×】删除原锚点后再重新标记。"
    );
    return;
  }
  const id = generateHighlightId(editor.value);
  editor.value.chain().focus().addQuestionHighlight(id).run();
};

/**
 * 命令：移除特定高亮
 */
const removeHighlight = (id: string) => {
  editor.value.chain().focus().removeQuestionHighlight(id).run();
};

const isCellSelection = (selection: any) => {
  return selection && (selection.isCellSelection || selection.constructor.name === 'CellSelection' || !!selection.$anchorCell);
};

const setBackgroundColor = (color: string) => {
  if (!editor.value) return;
  const { state } = editor.value;
  if (isCellSelection(state.selection) || (editor.value.isActive('table') && state.selection.empty)) {
    editor.value.chain().focus().setCellAttribute('backgroundColor', color).run();
  } else {
    editor.value.chain().focus().toggleHighlight({ color }).run();
  }
};

const unsetBackgroundColor = () => {
  if (!editor.value) return;
  const { state } = editor.value;
  if (isCellSelection(state.selection) || (editor.value.isActive('table') && state.selection.empty)) {
    editor.value.chain().focus().setCellAttribute('backgroundColor', null).run();
  } else {
    editor.value.chain().focus().unsetHighlight().run();
  }
};

const setVerticalAlign = (align: string) => {
  if (!editor.value) return;
  verticalAlignMessage.value = '';
  if (isSelectionInFreeLayout(editor.value)) {
    const result = setFreeLayoutVerticalAlign(editor.value, align as LayoutVerticalAlign);
    if (result === 'no-image') verticalAlignMessage.value = '所选段落没有关联图片，无法进行纵向对齐。';
    else if (result === 'invalid-selection') verticalAlignMessage.value = '请选择同一自由布局区域内的段落。';
    return;
  }
  const { state } = editor.value;
  if (isCellSelection(state.selection) || (editor.value.isActive('table') && state.selection.empty)) {
    editor.value.chain().focus().setCellAttribute('verticalAlign', align).run();
  } else if (editor.value.isActive('column')) {
    editor.value.chain().focus().updateAttributes('column', { verticalAlign: align }).run();
  } else {
    editor.value.chain().focus().setVerticalAlign(align).run();
  }
};

const isVerticalAlign = (align: string) => {
  if (!editor.value) return false;
  if (isSelectionInFreeLayout(editor.value)) {
    return isFreeLayoutVerticalAlign(editor.value, align as LayoutVerticalAlign);
  }
  if (editor.value.isActive('tableCell') || editor.value.isActive('tableHeader')) {
    return editor.value.isActive('tableCell', { verticalAlign: align }) || 
           editor.value.isActive('tableHeader', { verticalAlign: align });
  }
  if (editor.value.isActive('column')) {
    return editor.value.isActive('column', { verticalAlign: align });
  }
  return editor.value.isActive('textStyle', { verticalAlign: align }) ||
         editor.value.isActive('image', { verticalAlign: align });
};

/**
 * 气泡菜单（含内边距与边框）的预留高度，
 * 用于判断选区上方是否还有足够空间展示菜单。
 */
const BUBBLE_MENU_RESERVED_HEIGHT = 56;

/**
 * 计算气泡菜单应显示的方位。
 * 当选区位于编辑器首行、上方空间不足以完整展示菜单时，
 * 改为显示在选区下方，避免菜单遮挡编辑器顶部内容。
 */
const resolveBubblePlacement = (): 'top' | 'bottom' => {
  if (!editor.value) return 'top';

  const { state, view } = editor.value;
  const { from, to, empty } = state.selection;
  if (empty) return 'top';

  let selectionRect: DOMRect;
  try {
    selectionRect = posToDOMRect(view, from, to);
  } catch (error) {
    return 'top';
  }

  const editorElement: HTMLElement | undefined = editor.value.options?.element;
  const editorRect = editorElement?.getBoundingClientRect?.();
  if (!editorRect) return 'top';

  // 选区顶部距编辑器内容区顶部的距离不足以放下菜单时，改为显示在下方
  return selectionRect.top - editorRect.top < BUBBLE_MENU_RESERVED_HEIGHT ? 'bottom' : 'top';
};

/**
 * 同步气泡菜单方位。tippy 只在创建时读取一次 placement，
 * 因此需要在生命周期钩子里重新计算并按需更新。
 */
const syncBubblePlacement = (instance: any) => {
  if (!instance) return;
  const nextPlacement = resolveBubblePlacement();
  if (instance.props?.placement === nextPlacement) return;
  instance.setProps({ placement: nextPlacement });
};

const tippyOptions = {
  duration: 150,
  placement: 'top' as const,
  offset: [0, 8] as [number, number],
  // 首次显示时确定方位
  onShow: (instance: any) => {
    syncBubblePlacement(instance);
  },
  // 菜单已显示时选区发生变化，重新同步方位
  onAfterUpdate: (instance: any) => {
    syncBubblePlacement(instance);
  },
};

const selectionContainsLatexFormula = (state: any, from = state.selection.from, to = state.selection.to) => {
  if (state.selection?.node?.type?.name === 'latexFormula') return true;

  let found = false;
  state.doc.nodesBetween(from, to, (node: any) => {
    if (node.type?.name === 'latexFormula') {
      found = true;
      return false;
    }
    return !found;
  });
  return found;
};

const isFormulaSelection = computed(() => {
  if (!editor.value) return false;
  const { state } = editor.value;
  return selectionContainsLatexFormula(state);
});

const shouldShow = ({ editor: ed, view, state, from, to }: any) => {
  if (isCellSelection(state.selection)) return true;
  const { empty } = state.selection;
  if (empty) return false;
  if (ed.isActive('image') || ed.isActive('video')) return false;
  return true;
};
</script>

<style scoped>
.WXE-format-bubble-menu {
  background: white;
  border: 1px solid #e2e8f0;
  box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05);
  border-radius: 8px;
  padding: 4px;
  z-index: 300;
  width: max-content;
}

.menu-inner {
  display: flex;
  align-items: center;
  gap: 2px;
  flex-wrap: nowrap;
  white-space: nowrap;
  width: max-content;
}

.menu-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 4px;
  min-width: 28px;
  height: 28px;
  border: none;
  background: transparent;
  color: #475569;
  border-radius: 4px;
  cursor: pointer;
  font-size: 14px;
  padding: 0 6px;
  transition: all 0.2s;
}

.menu-btn:hover {
  background: #f1f5f9;
  color: #0f172a;
}

.menu-btn.is-active {
  background: #e2e8f0;
  color: #0f172a;
}

.font-bold { font-weight: bold; }
.font-strike { text-decoration: line-through; }
.font-italic { font-style: italic; font-family: serif; }
.font-underline { text-decoration: underline; }

.with-arrow {
  padding-right: 4px;
}

.divider {
  width: 1px;
  height: 16px;
  background: #e2e8f0;
  margin: 0 4px;
}

.dropdown-container {
  position: relative;
}

.dropdown-menu {
  position: absolute;
  top: 100%;
  left: 0;
  margin-top: 4px;
  background: white;
  border: 1px solid #e2e8f0;
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
  border-radius: 6px;
  padding: 4px;
  min-width: 120px;
  z-index: 310;
}

.dropdown-menu::before {
  content: '';
  position: absolute;
  left: 0;
  top: -10px;
  width: 100%;
  height: 10px;
}

.dropdown-item {
  padding: 6px 12px;
  font-size: 14px;
  color: #334155;
  cursor: pointer;
  border-radius: 4px;
  white-space: nowrap;
  display: flex;
  align-items: center;
}

.align-message {
  max-width: 220px;
  padding: 6px 10px;
  color: #9a3412;
  font-size: 12px;
  line-height: 1.4;
  white-space: normal;
}

.align-menu .dropdown-item {
  justify-content: flex-start;
  min-width: 140px;
}

.align-menu .align-icon {
  margin-right: 8px;
  color: #64748b;
}

.align-menu .align-text {
  flex-grow: 1;
}

.align-menu .check-icon {
  color: #3b82f6;
  margin-left: 8px;
}

.dropdown-item:hover {
  background: #f1f5f9;
}

.dropdown-item.is-active {
  background: #e0f2fe;
  color: #0284c7;
}

.divider-horizontal {
  height: 1px;
  background: #e2e8f0;
  margin: 4px 0;
}

.table-options-menu,
.table-ops-menu {
  width: 140px;
}

.table-options-menu .dropdown-item,
.table-ops-menu .dropdown-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.table-options-menu .dropdown-item.danger,
.table-ops-menu .dropdown-item.danger {
  color: #ef4444;
}
.table-options-menu .dropdown-item.danger:hover,
.table-ops-menu .dropdown-item.danger:hover {
  background: #fef2f2;
}

.toggle-item {
  justify-content: space-between;
}

.toggle-switch {
  width: 28px;
  height: 16px;
  background: #cbd5e1;
  border-radius: 10px;
  position: relative;
  transition: background 0.3s;
}
.toggle-switch::after {
  content: '';
  position: absolute;
  top: 2px;
  left: 2px;
  width: 12px;
  height: 12px;
  background: white;
  border-radius: 50%;
  transition: transform 0.3s;
}
.toggle-switch.is-active {
  background: #3b82f6;
}
.toggle-switch.is-active::after {
  transform: translateX(12px);
}

.has-submenu {
  position: relative;
}

.submenu {
  position: absolute;
  top: 0;
  left: 100%;
  margin-left: 4px;
  background: white;
  border-radius: 8px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
  border: 1px solid #e2e8f0;
  padding: 4px;
  min-width: 140px;
  z-index: 301;
}

.submenu.block-menu-override {
  padding: 0;
  border: none;
  box-shadow: none;
  background: transparent;
}

.color-menu {
  width: 200px;
  padding: 12px;
}

.color-section {
  margin-bottom: 12px;
}
.color-section:last-child {
  margin-bottom: 0;
}

.color-title {
  font-size: 12px;
  color: #64748b;
  margin-bottom: 6px;
}

.color-grid {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  gap: 4px;
}

.color-btn {
  width: 20px;
  height: 20px;
  border-radius: 4px;
  cursor: pointer;
  border: 1px solid rgba(0,0,0,0.1);
  transition: transform 0.1s;
}

.color-btn:hover {
  transform: scale(1.1);
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.reset-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  background: white;
  font-size: 12px;
  color: #94a3b8;
}
.WXE-bubble-tag-group {
  display: flex;
  gap: 4px;
  border-right: 1px solid #e2e8f0;
  padding-right: 4px;
  margin-right: 4px;
}

.WXE-bubble-tag {
  background: #eab308;
  color: #422006;
  font-size: 11px;
  font-weight: bold;
  padding: 2px 6px;
  border-radius: 4px;
  display: flex;
  align-items: center;
  gap: 4px;
}

.WXE-bubble-tag .close-icon {
  cursor: pointer;
  font-style: normal;
  font-size: 14px;
}

.WXE-bubble-tag .close-icon:hover {
  color: #ef4444;
}

.highlight-btn .icon {
  font-size: 14px;
}
</style>
