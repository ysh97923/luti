<template>
  <div
    class="WXE-toolbar-item"
    :class="{ 'is-active': editor?.isActive('wordBlank') }"
    @click="handleButtonClick"
    title="词汇整词挖空 (选中单词或光标处插入)"
  >
    <!-- 图标：方框 + 下划线，区别于字符格插空 -->
    <svg
      class="WXE-icon-svg"
      viewBox="0 0 24 24"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
    >
      <rect
        x="3"
        y="6"
        width="18"
        height="9"
        rx="2"
        stroke="currentColor"
        stroke-width="2"
      />
      <line
        x1="3"
        y1="19"
        x2="21"
        y2="19"
        stroke="currentColor"
        stroke-width="2.5"
        stroke-linecap="round"
      />
    </svg>
    <span v-if="showLabel" class="WXE-label">词汇插空</span>
  </div>

  <!-- 弹窗：使用 Teleport 挂到 body，避免被编辑器层级遮挡 -->
  <Teleport to="body">
    <div v-if="modal.visible" class="WXE-custom-modal-overlay">
      <div class="WXE-custom-modal">
        <h3>{{ modal.editingNodeId ? "编辑词汇挖空" : "插入词汇挖空" }}</h3>

        <div class="WXE-form-group">
          <label v-if="modal.words.length === 1">答案词：</label>
          <label v-else>答案词（共 {{ modal.words.length }} 空）：</label>

          <div class="words-list">
            <div
              v-for="(word, index) in modal.words"
              :key="index"
              class="word-item"
            >
              <span class="word-index">{{ Number(index) + 1 }}.</span>
              <input
                :ref="el => { if(el) inputRefs[index] = el as HTMLInputElement }"
                v-model="modal.words[index]"
                class="word-input"
                placeholder="输入要挖空的单词"
                @keydown.enter="confirmWordBlank"
              />
              <div
                v-if="modal.words.length > 1"
                @click="removeWord(index)"
                class="btn-remove"
                title="删除此空"
              >
                <svg
                  viewBox="0 0 24 24"
                  width="16"
                  height="16"
                  stroke="currentColor"
                  stroke-width="2"
                  fill="none"
                >
                  <line x1="18" y1="6" x2="6" y2="18"></line>
                  <line x1="6" y1="6" x2="18" y2="18"></line>
                </svg>
              </div>
            </div>
          </div>

          <p class="helper-text">
            💡 学生将看到与该词等宽的空白输入框 [ &nbsp;&nbsp;&nbsp;&nbsp;
            ]，需填写完整单词。
          </p>
        </div>

        <!-- 预览区 -->
        <div v-if="modal.words.some((w: string) => w)" class="preview-area">
          <span class="preview-label">预览效果：</span>
          <div class="preview-chips">
            <template v-for="(word, index) in modal.words" :key="index">
              <span v-if="word" class="preview-chip">
                [<span
                  class="preview-underline"
                  :style="{ minWidth: getPreviewWidth(word) }"
                  >{{ word }}</span
                >]
              </span>
            </template>
          </div>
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
          <div class="WXE-btn-confirm" @click="confirmWordBlank">
            {{ modal.editingNodeId ? "更新" : "确认挖空" }}
          </div>
        </div>
      </div>
    </div>
  </Teleport>
</template>

<script setup lang="ts">
import {
  ref,
  computed,
  inject,
  nextTick,
  onMounted,
  onBeforeUnmount,
} from "vue";
import { generateWordBlankId } from "../../utils/idGenerator";

const editor = inject<any>("editor");
const injectedShowLabel = inject<any>("showLabel", { value: true });
const showLabel = computed(() => injectedShowLabel?.value);

const inputRefs = ref<HTMLInputElement[]>([]);

const modal = ref({
  visible: false,
  editingNodeId: null as string | null,
  from: 0,
  to: 0,
  words: [] as string[],
});

// 预览框宽度（与 NodeView 中逻辑一致）
const getPreviewWidth = (word: string) => {
  const len = word.length || 4;
  return `${Math.max(40, len * 10)}px`;
};

// ============================================================
// 核心：点击工具栏按钮
// ============================================================
const handleButtonClick = () => {
  if (!editor.value) return;
  const { state } = editor.value;
  const { empty, from, to } = state.selection;

  // 1. 检查是否选中了已有的 wordBlank 节点 → 编辑模式
  let existingNode: any = null;
  state.doc.nodesBetween(from, to, (node: any) => {
    if (node.type.name === "wordBlank") {
      existingNode = node;
      return false;
    }
  });

  if (existingNode) {
    openForEdit(existingNode.attrs);
    return;
  }

  // 2. 有选中文本 → 预填原词
  if (!empty) {
    const selectedText = state.doc.textBetween(from, to, " ").trim();
    openForCreate(from, to, selectedText);
    return;
  }

  // 3. 光标处插入 → 弹窗手动输入词
  openForCreate(from, to, "");
};

const openForCreate = (from: number, to: number, prefill: string) => {
  const normalizedPrefill = prefill.replace(/\u00A0/g, " ");
  let words = normalizedPrefill
    .split(/\s{2,}/)
    .filter((w: string) => w.trim() !== "");
  if (words.length === 0) words = [""];
  modal.value = { visible: true, editingNodeId: null, from, to, words };
  nextTick(() => inputRefs.value[0]?.focus());
};

const openForEdit = (attrs: any) => {
  modal.value = {
    visible: true,
    editingNodeId: attrs.id,
    from: 0,
    to: 0,
    words: [attrs.original || ""],
  };
  nextTick(() => inputRefs.value[0]?.focus());
};

const removeWord = (index: number) => {
  modal.value.words.splice(index, 1);
};

// ============================================================
// 确认插入 / 更新
// ============================================================
const confirmWordBlank = () => {
  const validWords = modal.value.words.filter((w: string) => w.trim() !== "");
  if (!validWords.length) {
    if (inputRefs.value[0]) inputRefs.value[0].focus();
    return;
  }

  if (modal.value.editingNodeId) {
    // 更新已有节点
    if (validWords.length === 1) {
      editor.value.commands.updateWordBlank({
        id: modal.value.editingNodeId,
        original: validWords[0],
      });
    } else {
      const targetId = modal.value.editingNodeId;
      editor.value.state.doc.descendants((node: any, pos: number) => {
        if (node.type.name === "wordBlank" && node.attrs.id === targetId) {
          const contentToInsert: any[] = [];
          const startIdStr = generateWordBlankId(editor.value);
          const baseNum = parseInt(startIdStr.split("-")[1], 10);
          validWords.forEach((word: string, index: number) => {
            const nextId = `wb-${String(
              Math.min(baseNum + index, 999)
            ).padStart(3, "0")}`;
            contentToInsert.push({
              type: "wordBlank",
              attrs: { id: nextId, original: word },
            });
            if (index < validWords.length - 1) {
              contentToInsert.push({ type: "text", text: "  " });
            }
          });
          editor.value
            .chain()
            .focus()
            .insertContentAt(
              { from: pos, to: pos + node.nodeSize },
              contentToInsert
            )
            .run();
          return false;
        }
      });
    }
  } else {
    // 新建：如果有选区就替换，无选区就在光标处插入
    const { from, to } = modal.value;
    const hasSelection = from !== to;

    const contentToInsert: any[] = [];
    const startIdStr = generateWordBlankId(editor.value);
    const baseNum = parseInt(startIdStr.split("-")[1], 10);
    validWords.forEach((word: string, index: number) => {
      const nextId = `wb-${String(Math.min(baseNum + index, 999)).padStart(
        3,
        "0"
      )}`;
      contentToInsert.push({
        type: "wordBlank",
        attrs: { id: nextId, original: word },
      });
      if (index < validWords.length - 1) {
        contentToInsert.push({ type: "text", text: "  " });
      }
    });

    if (hasSelection) {
      editor.value
        .chain()
        .focus()
        .insertContentAt({ from, to }, contentToInsert)
        .run();
    } else {
      editor.value.chain().focus().insertContent(contentToInsert).run();
    }
  }

  closeModal();
};

// ============================================================
// 还原为纯文本
// ============================================================
const restoreToText = () => {
  if (!modal.value.editingNodeId) return;
  const targetId = modal.value.editingNodeId;
  const originalWord = modal.value.words[0] || "";

  editor.value.state.doc.descendants((node: any, pos: number) => {
    if (node.type.name === "wordBlank" && node.attrs.id === targetId) {
      editor.value
        .chain()
        .focus()
        .insertContentAt({ from: pos, to: pos + node.nodeSize }, originalWord)
        .run();
      return false;
    }
  });

  closeModal();
};

const closeModal = () => {
  modal.value.visible = false;
};

// 监听 NodeView 单击事件，弹出编辑弹窗
const handleSingleClick = (e: any) => {
  const { attrs, editor: sourceEditor } = e.detail || {};
  if (sourceEditor !== editor.value || !attrs) return;
  openForEdit(attrs);
};
onMounted(() =>
  window.addEventListener("editor-word-blank-clicked", handleSingleClick)
);
onBeforeUnmount(() =>
  window.removeEventListener("editor-word-blank-clicked", handleSingleClick)
);
</script>

<style scoped lang="scss">
.WXE-icon-svg {
  width: 16px;
  height: 16px;
  flex-shrink: 0;
}

/* ========== 弹窗 ========== */
.WXE-custom-modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(15, 23, 42, 0.6);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 9999;
  backdrop-filter: blur(4px);
}

.WXE-custom-modal {
  background: white;
  width: 420px;
  padding: 28px;
  border-radius: 16px;
  box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1),
    0 10px 10px -5px rgba(0, 0, 0, 0.04);
  animation: modal-in 0.25s ease-out;

  h3 {
    margin: 0 0 20px;
    font-size: 17px;
    color: #1e293b;
    font-weight: 600;
  }
}

@keyframes modal-in {
  from {
    opacity: 0;
    transform: translateY(8px) scale(0.96);
  }
  to {
    opacity: 1;
    transform: translateY(0) scale(1);
  }
}

.WXE-form-group {
  label {
    display: block;
    font-size: 13px;
    color: #64748b;
    margin-bottom: 8px;
    font-weight: 500;
  }
}

/* 单词输入框 */
.word-input {
  width: 100%;
  box-sizing: border-box;
  height: 42px;
  border: 1.5px solid #e2e8f0;
  border-radius: 8px;
  padding: 0 12px;
  font-size: 15px;
  font-family: "Monaco", "Courier New", monospace;
  outline: none;
  transition: border-color 0.2s;
  color: #1e293b;

  &:focus {
    border-color: #7c3aed;
    box-shadow: 0 0 0 3px rgba(124, 58, 237, 0.12);
  }
}

.helper-text {
  font-size: 12px;
  color: #94a3b8;
  margin-top: 10px;
}

.words-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
  max-height: 250px;
  overflow-y: auto;
  margin-bottom: 12px;
  padding-right: 4px;
}

.word-item {
  display: flex;
  align-items: center;
  gap: 8px;
}

.word-index {
  font-size: 13px;
  color: #64748b;
  font-weight: 500;
  min-width: 16px;
}

.WXE-add-btn {
  display: inline-flex;
  align-items: center;
  font-size: 13px;
  color: #7c3aed;
  cursor: pointer;
  font-weight: 500;
  margin-top: 4px;
  transition: opacity 0.2s;

  &:hover {
    opacity: 0.8;
  }
}

.btn-remove {
  display: flex;
  align-items: center;
  justify-content: center;
  color: #ef4444;
  cursor: pointer;
  padding: 4px;
  border-radius: 4px;
  transition: background 0.2s;

  &:hover {
    background: #fee2e2;
  }
}

/* 预览区 */
.preview-area {
  margin-top: 16px;
  padding: 12px 14px;
  background: #faf5ff;
  border-radius: 8px;
  border: 1px solid #e9d5ff;
  display: flex;
  align-items: center;
  gap: 10px;

  .preview-label {
    font-size: 1em;
    white-space: nowrap;
  }
  .preview-chips {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
  }
  .preview-chip {
    display: inline-flex;
    align-items: flex-end;
    gap: 1px;
  }
  .preview-underline {
    display: inline-block;
    border-bottom: 2.5px solid #7c3aed;
    height: 1.2em;
    text-align: center;
    line-height: 1.2em;
  }
}

/* ========== 按钮 ========== */
.WXE-modal-actions {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
  margin-top: 24px;
}

.WXE-btn-cancel,
.WXE-btn-confirm {
  padding: 8px 18px;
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
  &:hover {
    background: #e2e8f0;
  }
}

.WXE-btn-confirm {
  background: #7c3aed;
  color: white;
  &:hover {
    background: #6d28d9;
    transform: translateY(-1px);
  }
  &:active {
    transform: translateY(0);
  }
}

.WXE-btn-danger {
  background: #fee2e2 !important;
  color: #ef4444 !important;
  border: 1px solid #fecaca !important;
  &:hover {
    background: #fecaca !important;
  }
}
</style>
