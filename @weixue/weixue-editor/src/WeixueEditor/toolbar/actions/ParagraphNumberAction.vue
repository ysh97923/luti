<template>
  <button
    type="button"
    class="WXE-toolbar-item"
    :class="{ 'is-active': hasNumber }"
    :disabled="!canEdit"
    :title="canEdit ? '设置段落序号' : '请将光标放在单个普通正文段落中'"
    aria-label="段落序号"
    @mousedown.prevent
    @click="openDialog"
  >
    <svg class="WXE-icon-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" aria-hidden="true">
      <path d="M3 5h2v5M3 10h4M11 6h10M11 10h10M11 15h10M11 19h10M3 15h4l-4 4h4" />
    </svg>
    <span v-if="showLabel" class="WXE-label">段落序号</span>
  </button>

  <Teleport to="body">
    <dialog
      v-if="visible"
      ref="dialog"
      class="WXE-paragraph-number-dialog"
      aria-label="设置段落序号"
      @cancel.prevent="closeDialog"
    >
      <form @submit.prevent="applyNumber(false)">
        <h3>段落序号</h3>
        <label>
          编号
          <input v-model="value" autofocus type="text" autocomplete="off" placeholder="例如：1、05、[3]、A" />
        </label>
        <p>按输入内容原样显示在段落左侧，不自动重排。</p>
        <div class="WXE-paragraph-number-fields">
          <label>
            字号（px）
            <input v-model="fontSize" type="number" min="8" max="72" step="any" placeholder="跟随正文" aria-label="编号字号" />
          </label>
          <label>
            文字颜色
            <div class="WXE-paragraph-number-color">
              <input :value="color || '#334155'" type="color" aria-label="编号颜色" @input="color = ($event.target as HTMLInputElement).value" />
              <button type="button" @click="color = ''">{{ color ? '跟随正文' : '默认' }}</button>
            </div>
          </label>
        </div>
        <div class="WXE-paragraph-number-format" role="group" aria-label="编号字形">
          <button type="button" :aria-pressed="bold" aria-label="编号加粗" @click="bold = !bold"><b>B</b> 加粗</button>
          <button type="button" :aria-pressed="italic" aria-label="编号斜体" @click="italic = !italic"><i>I</i> 斜体</button>
          <button type="button" :aria-pressed="underline" aria-label="编号下划线" @click="underline = !underline"><u>U</u> 下划线</button>
          <button type="button" class="WXE-paragraph-number-reset" @click="resetAppearance">恢复默认</button>
        </div>
        <div class="WXE-paragraph-number-preview" aria-label="编号样式预览" :style="previewLayout">
          <span :style="paragraphNumberLabelStyle"><span :style="previewTextStyle">{{ value || '1' }}</span></span>
          正文示例
        </div>
        <p v-if="error" class="WXE-paragraph-number-error" role="alert">{{ error }}</p>
        <div class="WXE-paragraph-number-actions">
          <button v-if="editingNumber" type="button" class="is-danger" @click="applyNumber(true)">移除编号</button>
          <button type="button" @click="closeDialog">取消</button>
          <button type="submit" class="is-primary" :disabled="!value.trim()">确认</button>
        </div>
      </form>
    </dialog>
  </Teleport>
</template>

<script setup lang="ts">
import { computed, inject, nextTick, onBeforeUnmount, ref, watch, type Ref } from 'vue';
import type { Editor } from '@tiptap/core';
import type { EditorSelectionHandle, WeixueToolbarContext } from '../../plugin/types';
import { getParagraphNumberTarget } from '../../extensions/paragraphNumberTarget';
import { normalizeParagraphNumber, normalizeParagraphNumberAppearance, paragraphNumberTextStyle, paragraphNumberStyle, paragraphNumberLabelStyle } from '../../utils/paragraphNumber';

const editor = inject<Ref<Editor | null>>('editor', ref(null));
const toolbarContext = inject<Ref<WeixueToolbarContext | null>>('toolbarContext', ref(null));
const injectedShowLabel = inject<Ref<boolean>>('showLabel', ref(true));
const showLabel = computed(() => injectedShowLabel.value !== false);
const canEdit = ref(false);
const hasNumber = ref(false);
const visible = ref(false);
const dialog = ref<HTMLDialogElement | null>(null);
const value = ref('');
const fontSize = ref<number | string>('');
const color = ref('');
const bold = ref(false);
const italic = ref(false);
const underline = ref(false);
const appearance = computed(() => normalizeParagraphNumberAppearance({
  fontSize: fontSize.value === '' ? undefined : Number(fontSize.value),
  color: color.value, bold: bold.value, italic: italic.value, underline: underline.value,
}));
const previewTextStyle = computed(() => paragraphNumberTextStyle(appearance.value));
const previewLayout = computed(() => paragraphNumberStyle(value.value || '1', appearance.value));

function resetAppearance() {
  fontSize.value = '';
  color.value = '';
  bold.value = italic.value = underline.value = false;
}
const editingNumber = ref(false);
const error = ref('');
let savedContext: WeixueToolbarContext | null = null;
let savedSelection: EditorSelectionHandle | null = null;
let targetKey: string | null = null;

watch(editor, (instance, _previous, onCleanup) => {
  const refresh = () => {
    const target = instance && !instance.isDestroyed ? getParagraphNumberTarget(instance.state) : null;
    canEdit.value = !!target && !!instance?.isEditable;
    hasNumber.value = normalizeParagraphNumber(target?.node.attrs.paragraphNumber) !== null;
  };
  refresh();
  instance?.on('transaction', refresh);
  onCleanup(() => instance?.off('transaction', refresh));
}, { immediate: true });

function releaseSelection() {
  if (savedSelection) savedContext?.releaseSelection(savedSelection);
  savedSelection = null;
  savedContext = null;
  targetKey = null;
}

function closeDialog() {
  dialog.value?.close();
  if (savedSelection) savedContext?.restoreSelection(savedSelection);
  releaseSelection();
  visible.value = false;
}

async function openDialog() {
  const instance = editor.value;
  const target = instance && getParagraphNumberTarget(instance.state);
  if (!instance?.isEditable || !target || !toolbarContext.value) return;
  savedContext = toolbarContext.value;
  savedSelection = savedContext.captureSelection();
  if (!savedSelection) { releaseSelection(); return; }
  targetKey = target.node.attrs._key;
  value.value = normalizeParagraphNumber(target.node.attrs.paragraphNumber) ?? '';
  const style = normalizeParagraphNumberAppearance(target.node.attrs.paragraphNumberStyle);
  fontSize.value = style?.fontSize ?? '';
  color.value = style?.color ?? '';
  bold.value = style?.bold ?? false;
  italic.value = style?.italic ?? false;
  underline.value = style?.underline ?? false;
  editingNumber.value = value.value !== '';
  error.value = '';
  visible.value = true;
  await nextTick();
  dialog.value?.showModal();
}

function applyNumber(remove: boolean) {
  const instance = editor.value;
  if (!instance?.isEditable || !savedSelection || !savedContext?.restoreSelection(savedSelection)) {
    error.value = '原段落已不可用，请关闭后重新选择段落。';
    return;
  }
  const target = getParagraphNumberTarget(instance.state);
  if (!target || target.node.attrs._key !== targetKey) {
    error.value = '原段落已发生变化，请关闭后重新选择段落。';
    return;
  }
  const applied = remove
    ? instance.commands.unsetParagraphNumber()
    : instance.commands.setParagraphNumber(value.value, appearance.value);
  if (applied) {
    closeDialog();
    instance.commands.focus();
  }
}

onBeforeUnmount(() => {
  dialog.value?.close();
  releaseSelection();
});
</script>

<style scoped>
.WXE-toolbar-item:disabled { opacity: 0.45; cursor: not-allowed; }
.WXE-toolbar-item.is-active { background: #eff6ff; color: #2563eb; }
.WXE-paragraph-number-dialog {
  position: fixed;
  inset: 12vh 0 auto;
  margin: 0 auto;
  max-height: calc(88vh - 24px);
  overflow-y: auto;
  width: min(440px, calc(100vw - 32px));
  box-sizing: border-box;
  padding: 22px;
  border: 1px solid #e2e8f0;
  border-radius: 10px;
  color: #334155;
  background: white;
  box-shadow: 0 16px 48px #0f172a26;
  font: 14px/1.5 sans-serif;
}
.WXE-paragraph-number-dialog::backdrop { background: #0f172a66; }
h3 { margin: 0 0 16px; font-size: 17px; }
label { display: grid; gap: 6px; }
input { width: 100%; box-sizing: border-box; padding: 8px 10px; border: 1px solid #cbd5e1; border-radius: 5px; font: inherit; }
p { margin: 10px 0 18px; color: #64748b; font-size: 12px; }
.WXE-paragraph-number-fields { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
.WXE-paragraph-number-color { display: flex; gap: 8px; align-items: center; }
.WXE-paragraph-number-color input { width: 44px; height: 38px; padding: 3px; flex-shrink: 0; }
.WXE-paragraph-number-color button, .WXE-paragraph-number-format button { padding: 6px 8px; border: 1px solid #cbd5e1; border-radius: 5px; background: white; color: #334155; font: inherit; cursor: pointer; }
.WXE-paragraph-number-format { display: flex; flex-wrap: wrap; gap: 6px; margin: 14px 0; }
.WXE-paragraph-number-format button[aria-pressed="true"] { color: #2563eb; border-color: #93c5fd; background: #eff6ff; }
.WXE-paragraph-number-format .WXE-paragraph-number-reset { margin-left: auto; }
.WXE-paragraph-number-preview { margin: 16px 0 20px; border-bottom: 1px solid #e2e8f0; padding-bottom: 12px; font: 16px/1.5 sans-serif; overflow-x: auto; }
@media (max-height: 500px) {
  .WXE-paragraph-number-dialog { top: 16px; max-height: calc(100vh - 32px); }
}
.WXE-paragraph-number-error { color: #b91c1c; }
.WXE-paragraph-number-actions { display: flex; justify-content: flex-end; gap: 8px; }
.WXE-paragraph-number-actions button { padding: 6px 12px; border: 1px solid #cbd5e1; border-radius: 5px; background: white; color: inherit; font: inherit; cursor: pointer; }
.WXE-paragraph-number-actions .is-danger { margin-right: auto; color: #b91c1c; }
.WXE-paragraph-number-actions .is-primary { background: #2563eb; color: white; border-color: #2563eb; }
.WXE-paragraph-number-actions button:disabled { opacity: 0.45; cursor: not-allowed; }
</style>
