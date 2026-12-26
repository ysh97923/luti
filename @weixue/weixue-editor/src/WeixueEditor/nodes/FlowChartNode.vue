<template>
  <NodeViewWrapper
    as="div"
    class="WXE-flow-chart-node-view"
    :class="{ 'is-selected': selected }"
    data-type="flowChart"
    @dblclick.stop="openEditor"
  >
    <div class="WXE-flow-chart-node-toolbar" contenteditable="false">
      <span>{{ chart.nodes.length }} 个节点 · {{ chart.edges.length }} 条连线</span>
      <button type="button" @mousedown.prevent @click.stop="openEditor">编辑流程图</button>
    </div>
    <FlowChartCanvas
      :chart="chart"
      mode="display"
      :normal-blank-start-index="normalBlankStartIndex"
      contenteditable="false"
    />
  </NodeViewWrapper>
</template>

<script setup lang="ts">
import { computed, inject } from "vue";
import { NodeViewWrapper, nodeViewProps } from "@tiptap/vue-3";
import FlowChartCanvas from "../components/FlowChartCanvas.vue";
import { normalizeFlowChart } from "../utils/flowChart";
import {
  countNumberedNormalBlanksBeforePosition,
  normalizeNormalBlankStartIndex,
} from "../utils/normalBlankSequence";

const props = defineProps(nodeViewProps);
const flowChartDialogOpener = inject<any>("flowChartDialogOpener", null);
const chart = computed(() => normalizeFlowChart({
  ...(props.node.attrs.chart || {}),
  _key: props.node.attrs._key || props.node.attrs.chart?._key,
}));
const normalBlankStartIndex = computed(() => {
  props.extension.options.getNormalBlankSequenceRevision?.();

  const baseIndex = normalizeNormalBlankStartIndex(
    props.extension.options.getNormalBlankStartIndex?.(),
  );
  const position = props.getPos?.();
  if (typeof position !== "number") return baseIndex;

  return baseIndex
    + countNumberedNormalBlanksBeforePosition(props.editor.state.doc, position);
});

const openEditor = () => {
  const position = props.getPos?.();
  if (typeof position !== "number") return;
  flowChartDialogOpener?.value?.({
    position,
    chart: chart.value,
  });
};
</script>

<style scoped>
.WXE-flow-chart-node-view {
  width: 100%;
  box-sizing: border-box;
  margin: 16px 0;
  border: 1px solid transparent;
  border-radius: 10px;
  padding: 8px;
  background: #fff;
}
.WXE-flow-chart-node-view.is-selected {
  border-color: #60a5fa;
  box-shadow: 0 0 0 2px #dbeafe;
}
.WXE-flow-chart-node-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 6px;
  color: #64748b;
  font-size: 12px;
}
.WXE-flow-chart-node-toolbar button {
  border: 1px solid #cbd5e1;
  border-radius: 5px;
  padding: 4px 9px;
  background: #fff;
  color: #334155;
  cursor: pointer;
}
</style>
