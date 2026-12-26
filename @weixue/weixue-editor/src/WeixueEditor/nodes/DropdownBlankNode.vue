<template>
  <node-view-wrapper
    as="span"
    class="dropdown-blank-wrapper"
    :data-type="typeName"
    :data-id="node.attrs.id || ''"
  >
    <span
      class="dropdown-blank-chip"
      role="button"
      tabindex="-1"
      :aria-label="ariaLabel"
      :title="optionsTitle"
      @click="handleClick"
    >
      <span class="dropdown-blank-label">下拉空 {{ sequence }}</span>
      <span class="dropdown-blank-chevron" aria-hidden="true">▾</span>
    </span>
    <span v-if="options.length" class="dropdown-blank-options" aria-hidden="true">
      {{ options.map((option) => option.text).join(" / ") }}
    </span>
  </node-view-wrapper>
</template>

<script setup lang="ts">
import { computed } from "vue";
import { NodeViewWrapper, nodeViewProps } from "@tiptap/vue-3";
import type { DropdownBlankOption } from "../extensions/types/dropdownBlank";

const props = defineProps(nodeViewProps);
const typeName = "dropdown-blank";

const options = computed<DropdownBlankOption[]>(() => {
  const map = props.extension.options.getDropdownBlanks?.() || {};
  return Array.isArray(map[props.node.attrs.id]) ? map[props.node.attrs.id] : [];
});

const sequence = computed(() => {
  const position = props.getPos?.();
  if (typeof position !== "number") return 1;

  let index = 0;
  props.editor.state.doc.nodesBetween(0, position, (node: any) => {
    if (node.type.name === "dropdownBlank") index += 1;
  });
  return Math.max(1, index + 1);
});

const optionsTitle = computed(() =>
  options.value.length
    ? `候选项：${options.value.map((option) => option.text).join(" / ")}`
    : "暂无候选项",
);

const ariaLabel = computed(() => `下拉空 ${sequence.value}，${optionsTitle.value}`);

const handleClick = () => {
  props.extension.options.onDropdownBlankClick?.({
    type: "dropdownBlank",
    id: props.node.attrs.id,
    data: options.value.length ? options.value : null,
  });
};
</script>

<style scoped>
.dropdown-blank-wrapper {
  display: inline-flex;
  align-items: baseline;
  gap: 4px;
  margin: 0 3px;
  vertical-align: baseline;
}

.dropdown-blank-chip {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  border-bottom: 2px solid #ef4444;
  border-radius: 4px 4px 0 0;
  padding: 2px 7px 3px;
  color: #dc2626;
  background: #fff7f7;
  cursor: pointer;
  user-select: none;
}

.dropdown-blank-chip:hover {
  background: #fee2e2;
}

.dropdown-blank-label {
  font-weight: 600;
  white-space: nowrap;
}

.dropdown-blank-chevron {
  font-size: 14px;
  line-height: 1;
}

.dropdown-blank-options {
  max-width: 240px;
  overflow: hidden;
  color: #64748b;
  font-size: 11px;
  line-height: 1.2;
  text-overflow: ellipsis;
  white-space: nowrap;
  display: none;
}
</style>
