<template>
  <node-view-wrapper
    as="span"
    class="normal-blank-wrapper"
    :data-type="typeName"
    :data-id="node.attrs.id || ''"
    :data-variant="node.attrs.variant || undefined"
  >
    <span
      class="normal-blank-chip"
      :class="{ 'is-selected': selected, 'is-example': isExample }"
      role="button"
      tabindex="-1"
      :aria-label="label"
      :title="label"
      contenteditable="false"
      @click="handleClick"
    >
      {{ label }}
      <button
        v-if="isExample"
        type="button"
        class="normal-blank-restore"
        title="恢复文字"
        aria-label="恢复文字"
        @mousedown.prevent.stop
        @click.prevent.stop="restoreText"
      >
        x
      </button>
    </span>
  </node-view-wrapper>
</template>

<script setup lang="ts">
import { computed, ref } from "vue";
import { NodeViewWrapper, nodeViewProps } from "@tiptap/vue-3";
import type { NormalBlankClickPayload } from "../extensions/types/normalBlank";
import { generateStandaloneId } from "../utils/idGenerator";

const props = defineProps(nodeViewProps);
const typeName = "normal-blank";
const isExample = computed(() => props.node.attrs.variant === "example");
const exampleText = computed(() => props.node.attrs.text || "");

// 历史数据可能没有 id，这里在组件内补一个稳定的显示用 id，避免回退成顺序编号
const fallbackId = ref("");

const label = computed(() => {
  if (isExample.value) return exampleText.value;

  const id = props.node.attrs.id;
  if (id) return String(id);
  if (!fallbackId.value) fallbackId.value = generateStandaloneId("NORMAL_BLANK");
  return fallbackId.value;
});

const handleClick = () => {
  const payload: NormalBlankClickPayload = {
    type: "normalBlank",
    id: props.node.attrs.id,
    variant: props.node.attrs.variant || undefined,
    text: props.node.attrs.text || undefined,
  };
  props.extension.options.onNormalBlankClick?.(payload);
};

const restoreText = () => {
  const position = props.getPos?.();
  if (typeof position !== "number") return;

  props.editor.commands.restoreExampleBlank(position);
};
</script>

<style scoped>
.normal-blank-wrapper {
  display: inline-flex;
  align-items: baseline;
  margin: 0 3px;
  vertical-align: baseline;
}

.normal-blank-chip {
  display: inline-flex;
  align-items: center;
  position: relative;
  min-width: 72px;
  justify-content: center;
  box-sizing: border-box;
  padding: 7px 14px;
  border: 2px solid #fecaca;
  border-bottom: 3px solid #ef4444;
  border-radius: 7px;
  color: #dc2626;
  background: #fff7f7;
  font-size: 15px;
  font-weight: 600;
  line-height: 1.25;
  cursor: pointer;
  user-select: none;
}

.normal-blank-chip:hover,
.normal-blank-chip.is-selected {
  background: #fee2e2;
  border-color: #fca5a5;
}

.normal-blank-chip.is-example {
  min-width: 0;
  padding: 5px 20px;
  border: 2px solid #cbd5e1;
  border-bottom: 3px solid #94a3b8;
  border-radius: 6px;
  color: #667085;
  background: #f8fafc;
  box-shadow: inset 0 -1px 0 rgba(148, 163, 184, 0.35);
}

.normal-blank-chip.is-example:hover,
.normal-blank-chip.is-example.is-selected {
  background: #eef2f7;
  border-color: #aeb8c6;
}

.normal-blank-restore {
  position: absolute;
  top: -8px;
  right: -8px;
  display: none;
  width: 16px;
  height: 16px;
  box-sizing: border-box;
  border: 1px solid #cbd5e1;
  border-radius: 999px;
  padding: 0;
  align-items: center;
  justify-content: center;
  background: #ffffff;
  color: #64748b;
  font-size: 11px;
  line-height: 1;
  cursor: pointer;
  box-shadow: 0 2px 6px rgba(15, 23, 42, 0.16);
}

.normal-blank-chip.is-example:hover .normal-blank-restore,
.normal-blank-chip.is-example.is-selected .normal-blank-restore,
.normal-blank-restore:focus-visible {
  display: inline-flex;
}

.normal-blank-restore:hover {
  border-color: #94a3b8;
  color: #334155;
  background: #f8fafc;
}
</style>
