<template>
  <div class="WXE-toolbar-item" title="插入 LaTeX 公式" @mousedown.prevent="openDialog">
    <svg class="WXE-icon-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
      <path d="M18 7V5a1 1 0 0 0-1-1H6.5a.5.5 0 0 0-.4.8l4.5 6a2 2 0 0 1 0 2.4l-4.5 6a.5.5 0 0 0 .4.8H17a1 1 0 0 0 1-1v-2" />
    </svg>
    <span v-if="showLabel" class="WXE-label">公式</span>
  </div>

  <LatexFormulaDialog
    v-if="dialogVisible"
    :visible="dialogVisible"
    :initial-value="initialValue"
    @confirm="insertFormula"
    @cancel="dialogVisible = false"
  />
</template>

<script setup lang="ts">
import { computed, inject, ref } from "vue";
import LatexFormulaDialog from "../formula/LatexFormulaDialog.vue";
import type { LatexFormulaAttrs } from "../../formula/types";

const editor = inject<any>("editor");
const injectedShowLabel = inject<any>("showLabel", { value: true });
const showLabel = computed(() => injectedShowLabel?.value);
const dialogVisible = ref(false);
const initialValue = ref<Partial<LatexFormulaAttrs>>({});
const savedSelection = ref<{ from: number; to: number; isFormulaNode: boolean } | null>(null);

function generateFormulaKey(): string {
  if (typeof crypto !== "undefined" && "randomUUID" in crypto) {
    return crypto.randomUUID().slice(0, 8);
  }
  return Math.random().toString(36).slice(2, 10);
}

const openDialog = () => {
  const instance = editor.value;
  if (!instance) return;
  const { state } = instance;
  const selectedNode = state.selection?.node;
  savedSelection.value = {
    from: state.selection.from,
    to: state.selection.to,
    isFormulaNode: selectedNode?.type?.name === "latexFormula",
  };
  if (selectedNode?.type?.name === "latexFormula") {
    initialValue.value = { ...selectedNode.attrs };
  } else {
    initialValue.value = {};
  }
  dialogVisible.value = true;
};

const insertFormula = (attrs: LatexFormulaAttrs) => {
  const instance = editor.value;
  if (!instance) return;
  const selection = savedSelection.value;
  const nextAttrs = {
    ...attrs,
    _key: attrs._key || generateFormulaKey(),
  };

  if (selection?.isFormulaNode) {
    instance
      .chain()
      .focus()
      .setNodeSelection(Math.max(0, selection.from))
      .updateAttributes("latexFormula", nextAttrs)
      .run();
  } else {
    const docSize = instance.state.doc.content.size;
    const from = selection ? Math.max(1, Math.min(selection.from, docSize)) : docSize;
    const to = selection ? Math.max(from, Math.min(selection.to, docSize)) : docSize;
    instance
      .chain()
      .focus()
      .setTextSelection({ from, to })
      .insertContent({ type: "latexFormula", attrs: nextAttrs })
      .run();
  }
  dialogVisible.value = false;
  savedSelection.value = null;
};
</script>
