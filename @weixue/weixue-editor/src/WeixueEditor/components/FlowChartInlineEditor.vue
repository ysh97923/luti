<template>
  <div class="WXE-flow-inline-editor">
    <NewEditor
      :model-value="modelValue"
      :default-tools="defaultTools"
      :enabled-tools="enabledTools"
      :show-label="false"
      :show-character-count="false"
      :show-plain-text-paste-switch="false"
      :model-update-delay="0"
      :markers-update-delay="0"
      :normal-blank-start-index="normalBlankStartIndex"
      placeholder="请输入内容..."
      @update:model-value="emit('update:modelValue', $event, sourceKey)"
    />
  </div>
</template>

<script setup lang="ts">
import NewEditor from "../NewEditor.vue";
import type { PortableTextContentInput } from "../utils/portableTextContent";
import {
  type DefaultEditorTool,
  type EnabledEditorTool,
} from "../utils/editorTools";

defineProps<{
  modelValue: PortableTextContentInput;
  sourceKey?: string;
  normalBlankStartIndex?: number;
}>();

const emit = defineEmits<{
  (event: "update:modelValue", value: PortableTextContentInput, sourceKey?: string): void;
}>();

// 流程图内嵌编辑器只保留这几个工具：bold/italic 属于 defaultTools，其余通过 enabledTools 开启，
// 显式传 defaultTools 是为了不继承外层编辑器的默认工具（如 image/fullscreen）。
const defaultTools: readonly DefaultEditorTool[] = ["bold", "italic"];
const enabledTools: readonly EnabledEditorTool[] = ["underline", "video", "normalBlank"];
</script>

<style scoped>
.WXE-flow-inline-editor :deep(.WXE-editor-wrapper) {
  border: 1px solid #cbd5e1;
  border-radius: 6px;
  background: #fff;
}

.WXE-flow-inline-editor :deep(.WXE-top-toolbar) {
  padding: 4px 8px;
}

.WXE-flow-inline-editor :deep(.WXE-editor-container) {
  min-height: 190px;
  padding: 8px 10px;
  font-size: 14px;
}

.WXE-flow-inline-editor :deep(.WXE-editor-container .ProseMirror) {
  min-height: 170px;
}
</style>
