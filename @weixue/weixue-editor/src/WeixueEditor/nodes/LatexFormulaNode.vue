<template>
  <NodeViewWrapper
    as="span"
    class="WXE-latex-node"
    :class="[
      `WXE-latex-node-${attrs.displayMode || 'inline'}`,
      {
        'WXE-content-option-line': Boolean(contentOptionPrimary),
        'is-right': contentOptionHasRight,
      },
    ]"
    :data-latex="attrs.latex"
    :data-type="contentOptionPrimary ? 'content-option-block' : undefined"
    :data-content-option-key="contentOptionPrimary?._key"
    :data-content-option-keys="contentOptionKeys"
    :data-content-option-lines="contentOptionLinesMeta"
    :data-content-option-name="contentOptionPrimary?.name"
    :data-content-option="contentOptionPrimaryPayload"
    :data-content-options="contentOptionGroupsPayload"
    :data-content-option-lane="contentOptionPrimary ? '0' : undefined"
    :data-content-option-count="contentOptionGroups.length || undefined"
    :data-mode="contentOptionPrimary?.mode"
    :style="contentOptionStyle"
    title="双击编辑公式"
    @dblclick.stop="openDialog"
  >
    <span ref="formulaEl" class="WXE-latex-node-render"></span>
    <LatexFormulaDialog
      v-if="dialogVisible"
      :visible="dialogVisible"
      :initial-value="attrs"
      @confirm="confirmEdit"
      @cancel="dialogVisible = false"
    />
  </NodeViewWrapper>
</template>

<script setup lang="ts">
import { computed, nextTick, onMounted, ref, watch } from "vue";
import { NodeViewWrapper } from "@tiptap/vue-3";
import LatexFormulaDialog from "../toolbar/formula/LatexFormulaDialog.vue";
import { renderLatexElement } from "../formula/katex";
import type { LatexFormulaAttrs } from "../formula/types";
import {
  contentOptionLinesStyle,
  findContentOptionRightRanges,
  getContentOptionGroups,
  isContentOptionRightRange,
  type ContentOptionBlockData,
} from "../extensions/types/contentOption";

const props = defineProps<{
  node: any;
  updateAttributes: (attrs: Record<string, any>) => void;
}>();

const formulaEl = ref<HTMLElement | null>(null);
const dialogVisible = ref(false);

const attrs = computed<LatexFormulaAttrs>(() => ({
  _key: props.node.attrs?._key,
  latex: props.node.attrs?.latex || "",
  displayMode: props.node.attrs?.displayMode || "inline",
  subject: props.node.attrs?.subject || "math",
  title: props.node.attrs?.title || "",
  source: props.node.attrs?.source || "manual",
  styles: props.node.attrs?.styles || {},
}));

const contentOptionGroups = computed<ContentOptionBlockData[]>(() => {
  const map = new Map<string, ContentOptionBlockData>();
  (props.node.marks || []).forEach((mark: any) => {
    if (mark.type?.name !== "contentOptionBlock") return;
    getContentOptionGroups(mark.attrs).forEach((group) => map.set(group._key, group));
  });
  return Array.from(map.values());
});

const contentOptionLines = computed(() => {
  const sourceText = attrs.value.latex || attrs.value.title || "";
  return contentOptionGroups.value.map((group, index) => {
    const rightRanges = findContentOptionRightRanges(group, sourceText);
    return {
      group,
      lane: index,
      isRight: isContentOptionRightRange(rightRanges, 0, sourceText.length),
    };
  });
});

const contentOptionPrimary = computed(() => contentOptionGroups.value[0] || null);
const contentOptionHasRight = computed(() => contentOptionLines.value.some((line) => line.isRight));
const contentOptionKeys = computed(() => {
  return contentOptionGroups.value.length
    ? contentOptionGroups.value.map((group) => group._key).join(" ")
    : undefined;
});
const contentOptionLinesMeta = computed(() => {
  return contentOptionLines.value.length
    ? JSON.stringify(
        contentOptionLines.value.map((line) => ({
          key: line.group._key,
          lane: line.lane,
          isRight: Boolean(line.isRight),
          lineSize: line.isRight ? 4 : 2,
        })),
      )
    : undefined;
});
const contentOptionPrimaryPayload = computed(() => {
  return contentOptionPrimary.value ? JSON.stringify(contentOptionPrimary.value) : undefined;
});
const contentOptionGroupsPayload = computed(() => {
  return contentOptionGroups.value.length ? JSON.stringify(contentOptionGroups.value) : undefined;
});
const contentOptionStyle = computed(() => {
  return contentOptionLines.value.length ? contentOptionLinesStyle(contentOptionLines.value) : undefined;
});

const render = async () => {
  await nextTick();
  renderLatexElement(formulaEl.value, attrs.value.latex, attrs.value.displayMode);
};

const openDialog = () => {
  dialogVisible.value = true;
};

const confirmEdit = (nextAttrs: LatexFormulaAttrs) => {
  props.updateAttributes(nextAttrs);
  dialogVisible.value = false;
};

onMounted(render);
watch(() => [attrs.value.latex, attrs.value.displayMode], render);
</script>

<style scoped lang="scss">
.WXE-latex-node {
  display: inline-block;
  vertical-align: middle;
  min-width: 18px;
  min-height: 18px;
  padding: 1px 3px;
  border-radius: 4px;
  cursor: pointer;

  &:hover {
    background: #eff6ff;
    box-shadow: 0 0 0 1px #bfdbfe inset;
  }

  &.ProseMirror-selectednode {
    background: #dbeafe;
    box-shadow: 0 0 0 2px #60a5fa inset;
  }
}

.WXE-latex-node-block {
  display: block;
  width: 100%;
  margin: 12px 0;
  padding: 6px 0;
  text-align: center;
}

.WXE-latex-node-render {
  display: inline-block;
  max-width: 100%;
}

.WXE-latex-node-block .WXE-latex-node-render {
  display: block;
  width: 100%;
}

.WXE-latex-node-block :deep(.katex-display) {
  margin: 0;
  overflow-x: auto;
  overflow-y: hidden;
}

:deep(.WXE-latex-mixed) {
  display: inline;
  white-space: pre-wrap;
}

:deep(.WXE-latex-mixed-text) {
  display: inline;
  vertical-align: baseline;
}

:deep(.WXE-latex-mixed .katex) {
  vertical-align: baseline;
}

:deep(.WXE-latex-render-error) {
  color: #b91c1c;
  font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", "Courier New", monospace;
}
</style>
