<template>
  <node-view-wrapper
    as="span"
    class="WXE-question-sequence-wrapper"
    contenteditable="false"
    :aria-label="ariaLabel"
  >
    <span
      class="WXE-question-sequence"
      :class="[
        `is-${variant}`,
        { 'is-selected': selected },
      ]"
    >
      <template v-if="variant === 'range'">
        <span class="WXE-question-sequence-box">{{ values.start }}</span>
        <span class="WXE-question-sequence-separator">-</span>
        <span class="WXE-question-sequence-box">{{ values.end }}</span>
      </template>
      <span v-else class="WXE-question-sequence-box">{{ singleValue }}</span>
    </span>
  </node-view-wrapper>
</template>

<script setup lang="ts">
import { computed, inject } from "vue";
import { NodeViewWrapper, nodeViewProps } from "@tiptap/vue-3";
import {
  getQuestionSequenceLabel,
  normalizeQuestionSequenceSource,
  normalizeQuestionSequenceVariant,
} from "../utils/questionSequence";

const props = defineProps(nodeViewProps);
const questionSequenceSource = inject<any>("questionSequenceSource", { value: {} });

const variant = computed(() =>
  normalizeQuestionSequenceVariant(props.node?.attrs?.variant),
);
const values = computed(() =>
  normalizeQuestionSequenceSource(questionSequenceSource?.value),
);
const singleValue = computed(() =>
  variant.value === "paragraphSingle" ? values.value.paragraph : values.value.start,
);
const ariaLabel = computed(() =>
  `题序 ${getQuestionSequenceLabel(variant.value, questionSequenceSource?.value)}`,
);
</script>

<style scoped>
.WXE-question-sequence-wrapper {
  display: inline-block;
  margin: 0 3px;
  vertical-align: baseline;
}

.WXE-question-sequence {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  color: #475569;
  user-select: none;
  white-space: nowrap;
}

.WXE-question-sequence-box {
  display: inline-flex;
  min-width: 24px;
  height: 22px;
  box-sizing: border-box;
  align-items: center;
  justify-content: center;
  padding: 1px 5px;
  border-bottom: 1px dashed #ef4444;
  background: #fff7f7;
  color: #dc2626;
  font-size: 13px;
  line-height: 1;
}

.WXE-question-sequence-box:empty::before {
  content: " ";
}

.WXE-question-sequence-separator {
  color: #64748b;
  line-height: 1;
}

.WXE-question-sequence.is-selected .WXE-question-sequence-box {
  outline: 1px solid #93c5fd;
  outline-offset: 1px;
}
</style>
