<template>
  <div class="WXE-toolbar-item" title="插入流程图题" @mousedown.prevent @click="openInsertDialog">
    <svg class="WXE-icon-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
      <rect x="4" y="3" width="16" height="4" rx="1" />
      <path d="M12 7v4m0 0-2-2m2 2 2-2" />
      <path d="M12 11H7v3m5-3h5v3" />
      <rect x="3" y="15" width="8" height="5" rx="1" />
      <path d="m17 14 4 3.5-4 3.5-4-3.5z" />
    </svg>
    <span v-if="showLabel" class="WXE-label">流程图题</span>
  </div>

  <Teleport to="body">
    <FlowChartEditorDialog
      v-if="dialogVisible"
      :key="dialogKey"
      :model-value="draftChart"
      :editing="editingPosition !== null"
      :normal-blank-start-index="dialogNormalBlankStartIndex"
      @save="saveChart"
      @cancel="closeDialog"
    />
  </Teleport>
</template>

<script setup lang="ts">
import { computed, inject, onBeforeUnmount, onMounted, ref } from "vue";
import FlowChartEditorDialog from "../../components/FlowChartEditorDialog.vue";
import {
  createFlowChartTemplate,
  normalizeFlowChart,
  type FlowChartData,
} from "../../utils/flowChart";
import {
  countNumberedNormalBlanksBeforePosition,
  normalizeNormalBlankStartIndex,
} from "../../utils/normalBlankSequence";

const editor = inject<any>("editor");
const flowChartDialogOpener = inject<any>("flowChartDialogOpener", null);
const injectedNormalBlankStartIndex = inject<any>("normalBlankStartIndex", { value: 0 });
const injectedShowLabel = inject<any>("showLabel", { value: true });
const showLabel = computed(() => injectedShowLabel?.value !== false);
const dialogVisible = ref(false);
const dialogKey = ref(0);
const editingPosition = ref<number | null>(null);
const dialogNormalBlankStartIndex = ref(0);
const draftChart = ref<FlowChartData>(createFlowChartTemplate("linear"));

const resolveNormalBlankStartIndex = (position: number) => {
  const instance = editor?.value;
  const baseIndex = normalizeNormalBlankStartIndex(injectedNormalBlankStartIndex?.value);
  return instance
    ? baseIndex + countNumberedNormalBlanksBeforePosition(instance.state.doc, position)
    : baseIndex;
};

const openInsertDialog = () => {
  if (!editor?.value) return;
  editingPosition.value = null;
  dialogNormalBlankStartIndex.value = resolveNormalBlankStartIndex(
    editor.value.state.selection.from,
  );
  draftChart.value = createFlowChartTemplate("linear");
  dialogKey.value += 1;
  dialogVisible.value = true;
};

const openStructureDialog = (payload?: { position?: number; chart?: FlowChartData }) => {
  if (!editor?.value || typeof payload?.position !== "number") return;
  editingPosition.value = payload.position;
  dialogNormalBlankStartIndex.value = resolveNormalBlankStartIndex(payload.position);
  draftChart.value = normalizeFlowChart(payload.chart);
  dialogKey.value += 1;
  dialogVisible.value = true;
};

onMounted(() => {
  if (flowChartDialogOpener) flowChartDialogOpener.value = openStructureDialog;
});

onBeforeUnmount(() => {
  if (flowChartDialogOpener?.value === openStructureDialog) flowChartDialogOpener.value = null;
});

const closeDialog = () => {
  dialogVisible.value = false;
  editingPosition.value = null;
  dialogNormalBlankStartIndex.value = 0;
};

const saveChart = (chart: FlowChartData) => {
  const instance = editor?.value;
  if (!instance) return;
  if (editingPosition.value === null) {
    (instance.chain().focus() as any).insertFlowChart(chart).run();
  } else {
    (instance.chain().focus() as any).updateFlowChartAt(editingPosition.value, chart).run();
  }
  closeDialog();
};
</script>
