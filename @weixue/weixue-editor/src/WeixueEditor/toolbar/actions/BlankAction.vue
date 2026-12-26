<template>
  <div
      class="WXE-toolbar-item"
      :class="{ 'is-active': editor?.isActive('blank') }"
      @click="handleButtonClick"
      title="字符格填空 (选中单词后点击)"
  >
    <svg class="WXE-icon-svg" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
      <path d="M11 4H4C2.89543 4 2 4.89543 2 6V20C2 21.1046 2.89543 22 4 22H18C19.1046 22 20 21.1046 20 20V13" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
      <path d="M18.5 2.5C19.8807 1.11929 22.1193 1.11929 23.5 2.5C24.8807 3.88071 24.8807 6.11929 23.5 7.5L14.5 16.5L9 18L10.5 12.5L19.5 3.5" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>
    <span v-if="showLabel" class="WXE-label">字符格插空</span>
  </div>

  <Teleport to="body">
    <div v-if="modal.visible" class="WXE-custom-modal-overlay" @click.self="closeModal">
      <div class="WXE-custom-modal">
        <h3>配置填空坑位</h3>

        <div class="WXE-form-group">
          <label>
            原词: <span class="original-text-highlight">{{ modal.originalText }}</span>
          </label>

          <label style="margin-top: 15px">🖱️ 点击或拖选字母切换 挖空(红线) / 提示(黑字)：</label>

          <div
              class="WXE-interactive-blank-config"
              @mouseleave="stopDrag"
          >
            <div
                v-for="(item, index) in modal.charConfigs"
                :key="index"
                class="WXE-config-char-box"
                :class="{ 'WXE-is-blank': item.isBlank }"
                @mousedown.prevent="startDrag(index)"
                @mouseenter="onDragEnter(index)"
            >
              <span class="WXE-char-text">{{ item.char }}</span>
              <span class="WXE-blank-line" v-if="item.isBlank"></span>
              <span class="WXE-hint-line" v-else></span>
            </div>
          </div>

          <p class="helper-text">
            💡 提示：红色下划线代表将被挖空，黑色字母代表将作为提示保留。
          </p>
        </div>

        <div class="WXE-modal-actions">
          <div class="WXE-btn-cancel" @click="closeModal">取消</div>

          <div
              v-if="modal.editingNodeId"
              class="WXE-btn-confirm WXE-btn-danger"
              @click="restoreToText"
          >
            还原为文本
          </div>

          <div class="WXE-btn-confirm" @click="confirmBlank">
            {{ modal.editingNodeId ? '更新配置' : '确认挖空' }}
          </div>
        </div>
      </div>
    </div>
  </Teleport>
</template>

<script setup lang="ts">
import { ref, inject, computed, onMounted, onBeforeUnmount } from 'vue';
import { generateBlankId } from '../../utils/idGenerator';

const injectedShowLabel = inject<any>('showLabel', { value: true });
const showLabel = computed(() => injectedShowLabel?.value);

// 从 PtEditor.vue 注入编辑器实例
const editor = inject<any>('editor');

// 拖拽选择状态
const isDragging = ref(false);
const dragTargetState = ref(false);

const startDrag = (index: number) => {
  isDragging.value = true;
  modal.value.charConfigs[index].isBlank = !modal.value.charConfigs[index].isBlank;
  dragTargetState.value = modal.value.charConfigs[index].isBlank;
  window.addEventListener('mouseup', stopDrag);
};

const onDragEnter = (index: number) => {
  if (isDragging.value) {
    modal.value.charConfigs[index].isBlank = dragTargetState.value;
  }
};

const stopDrag = () => {
  isDragging.value = false;
  window.removeEventListener('mouseup', stopDrag);
};

// 弹窗状态管理：从原 index.vue 完整迁移逻辑
const modal = ref({
  visible: false,
  originalText: '',
  charConfigs: [] as any[],
  editingNodeId: null as string | null,
  from: 0,
  to: 0
});

/**
 * 逻辑：点击工具栏按钮
 */
const handleButtonClick = () => {
  if (!editor.value) return;
  const { state } = editor.value;
  const { empty, from, to } = state.selection;

  // 1. 检查是否选中了已有的 blank 节点（用于编辑）
  let existingNode: any = null;
  state.doc.nodesBetween(from, to, (node: any) => {
    if (node.type.name === 'blank') {
      existingNode = node;
      return false;
    }
  });

  if (existingNode) {
    openModalForEdit(existingNode.attrs);
  } else {
    // 2. 新建模式：必须选中单词
    if (empty) {
      alert("请先选择需要插空的单词！");
      return;
    }
    openModalForCreate(from, to);
  }
};

/**
 * 逻辑：开启新建模式
 */
const openModalForCreate = (from: number, to: number) => {
  const selectedText = editor.value.state.doc.textBetween(from, to, ' ').trim();
  modal.value = {
    visible: true,
    editingNodeId: null,
    from,
    to,
    originalText: selectedText,
    charConfigs: selectedText.split('').map((char: string) => ({ char, isBlank: true }))
  };
};

/**
 * 逻辑：开启编辑模式 (对应双击或选中已有节点)
 */
const openModalForEdit = (attrs: any) => {
  modal.value = {
    visible: true,
    editingNodeId: attrs.id,
    from: 0,
    to: 0,
    originalText: attrs.original || '',
    charConfigs: (attrs.mark || []).map((m: any) => ({
      char: m.value,
      isBlank: m.is_input
    }))
  };
};

/**
 * 逻辑：确认并插入/更新 Tiptap 节点
 */
const confirmBlank = () => {
  const markArray = modal.value.charConfigs.map((item: any) => ({
    value: item.char,
    is_input: item.isBlank
  }));

  if (modal.value.editingNodeId) {
    // 驱动指令：更新现有节点
    editor.value.commands.updateBlank({
      id: modal.value.editingNodeId,
      mark: markArray,
      original: modal.value.originalText
    });
  } else {
    // 驱动指令：插入新节点
    editor.value.chain().focus()
        .setTextSelection({ from: modal.value.from, to: modal.value.to })
        .insertBlank({
          id: generateBlankId(editor.value),
          mark: markArray,
          original: modal.value.originalText
        })
        .run();
  }
  closeModal();
};

/**
 * 逻辑：还原为纯文本 (数据无损还原)
 */
const restoreToText = () => {
  if (modal.value.editingNodeId) {
    // 在文档中寻找该 ID 的节点并替换
    editor.value.state.doc.descendants((node: any, pos: number) => {
      if (node.type.name === 'blank' && node.attrs.id === modal.value.editingNodeId) {
        editor.value.chain().focus()
            .insertContentAt({ from: pos, to: pos + node.nodeSize }, modal.value.originalText)
            .run();
        return false;
      }
    });
  }
  closeModal();
};

const closeModal = () => { 
  modal.value.visible = false; 
  stopDrag();
};

// 监听 NodeView 单击事件，驱动编辑流程
const handleGlobalClick = (e: any) => openModalForEdit(e.detail);

onMounted(() => {
  window.addEventListener('editor-blank-clicked', handleGlobalClick);
});
onBeforeUnmount(() => {
  window.removeEventListener('editor-blank-clicked', handleGlobalClick);
});
</script>

<style scoped lang="scss">
.WXE-icon-svg {
  width: 16px;
  height: 16px;
  flex-shrink: 0;
}
/* ==================== 1. 工具栏按钮基础样式 ==================== */
/*.WXE-toolbar-item {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 0 10px;
  height: 32px;
  cursor: pointer;
  border-radius: 6px;
  transition: all 0.2s ease;
  color: #475569;
  user-select: none;

  &:hover {
    background-color: #f1f5f9;
    color: #1e293b;
  }

  &.is-active {
    background-color: #ede9fe;
    color: #7c3aed;
    font-weight: bold;
  }

  .WXE-icon {
    font-size: 16px;
  }

  .WXE-label {
    font-size: 13px;
  }
}*/

/* ==================== 2. 弹窗遮罩与主体 ==================== */
.WXE-custom-modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(15, 23, 42, 0.6); /* 使用更深邃的蓝黑色半透明 */
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 9999;
  backdrop-filter: blur(4px); /* 背景模糊，增加高级感 */
}

.WXE-custom-modal {
  background: white;
  width: 440px;
  padding: 24px;
  border-radius: 16px;
  box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04);
  animation: modal-in 0.3s ease-out;

  h3 {
    margin: 0 0 20px 0;
    font-size: 18px;
    color: #1e293b;
    font-weight: 600;
  }
}

@keyframes modal-in {
  from { opacity: 0; transform: translateY(10px) scale(0.95); }
  to { opacity: 1; transform: translateY(0) scale(1); }
}

/* ==================== 3. 表单与交互区域 ==================== */
.WXE-form-group {
  margin-bottom: 20px;

  label {
    display: block;
    font-size: 14px;
    color: #64748b;
    margin-bottom: 12px;
  }

  .original-text-highlight {
    color: #3b82f6;
    font-weight: 700;
    background: #eff6ff;
    padding: 2px 6px;
    border-radius: 4px;
  }
}

/* 核心：字母切片容器 */
.WXE-interactive-blank-config {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
  padding: 16px;
  background: #f8fafc;
  border-radius: 12px;
  border: 1px dashed #cbd5e1;
}

/* 核心：单个字母配置盒子 */
.WXE-config-char-box {
  width: 36px;
  height: 48px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  user-select: none;
  border-radius: 8px;
  background: #ffffff;
  border: 1px solid #e2e8f0;
  transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
  position: relative;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.05);

  &:hover {
    transform: translateY(-2px);
    box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
    border-color: #94a3b8;
  }

  .WXE-char-text {
    font-size: 20px;
    font-family: "Monaco", "Courier New", monospace;
    font-weight: 700;
    margin-bottom: 4px;
  }

  /* 状态线段 */
  .WXE-blank-line, .WXE-hint-line {
    width: 20px;
    height: 3px;
    border-radius: 2px;
  }

  /* 状态：挖空（红色线） */
  &.WXE-is-blank {
    background: #fff1f2;
    border-color: #fecaca;
    .WXE-char-text { color: #f87171; opacity: 0.5; }
    .WXE-blank-line { background-color: #ef4444; box-shadow: 0 0 4px rgba(239, 68, 68, 0.3); }
  }

  /* 状态：保留提示（黑色字）无下划线 */
  &:not(.WXE-is-blank) {
    .WXE-char-text { color: #1e293b; }
    .WXE-hint-line { display: none; }
  }
}

.helper-text {
  font-size: 12px;
  color: #94a3b8;
  margin-top: 12px;
  display: block;
}

/* ==================== 4. 底部操作按钮 ==================== */
.WXE-modal-actions {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  margin-top: 32px;
}

.WXE-btn-cancel, .WXE-btn-confirm {
  padding: 8px 16px;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
  user-select: none;
}

.WXE-btn-cancel {
  background: #f1f5f9;
  color: #475569;
  &:hover { background: #e2e8f0; }
}

.WXE-btn-confirm {
  background: #6a00f5;
  color: white;
  &:hover { background: #5b00d4; transform: translateY(-1px); }
  &:active { transform: translateY(0); }
}

.WXE-btn-danger {
  background: #fee2e2 !important;
  color: #ef4444 !important;
  border: 1px solid #fecaca !important;
  &:hover { background: #fecaca !important; }
}
</style>