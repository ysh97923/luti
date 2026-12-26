<template>
  <label
    class="WXE-plain-paste-switch"
    :class="{ 'is-active': modelValue }"
    :title="title || `开启后粘贴内容将去除所有格式`"
  >
    <input
      class="WXE-plain-paste-switch-input"
      type="checkbox"
      role="switch"
      :checked="modelValue"
      :aria-checked="modelValue"
      @change="handleChange"
    />
    <span class="WXE-plain-paste-switch-track" aria-hidden="true">
      <span class="WXE-plain-paste-switch-thumb" />
    </span>
    <span class="WXE-plain-paste-switch-text">{{ label }}</span>
  </label>
</template>

<script setup lang="ts">
interface Props {
  modelValue: boolean;
  label?: string;
  title?: string;
}

withDefaults(defineProps<Props>(), {
  label: "无格式粘贴",
  title: "",
});

const emit = defineEmits<{
  (event: "update:modelValue", value: boolean): void;
}>();

const handleChange = (event: Event) => {
  emit("update:modelValue", (event.target as HTMLInputElement).checked);
};
</script>

<style scoped lang="scss">
.WXE-plain-paste-switch {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  user-select: none;

  .WXE-plain-paste-switch-input {
    position: absolute;
    width: 1px;
    height: 1px;
    margin: 0;
    padding: 0;
    border: 0;
    opacity: 0;
    pointer-events: none;
  }

  .WXE-plain-paste-switch-track {
    display: inline-flex;
    flex: 0 0 auto;
    align-items: center;
    box-sizing: border-box;
    width: 32px;
    height: 18px;
    padding: 2px;
    border-radius: 999px;
    background: #cbd5e1;
    transition: background-color 0.18s ease;
  }

  .WXE-plain-paste-switch-thumb {
    display: block;
    width: 14px;
    height: 14px;
    border-radius: 50%;
    background: #fff;
    box-shadow: 0 1px 2px rgba(15, 23, 42, 0.2);
    transition: transform 0.18s ease;
  }

  .WXE-plain-paste-switch-text {
    color: #64748b;
    font-size: 13px;
    line-height: 18px;
    white-space: nowrap;
  }

  &:hover .WXE-plain-paste-switch-track {
    background: #94a3b8;
  }

  &.is-active {
    .WXE-plain-paste-switch-track {
      background: #1456f0;
    }

    .WXE-plain-paste-switch-thumb {
      transform: translateX(14px);
    }

    .WXE-plain-paste-switch-text {
      color: #1456f0;
    }

    &:hover .WXE-plain-paste-switch-track {
      background: #0f47c8;
    }
  }

  .WXE-plain-paste-switch-input:focus-visible + .WXE-plain-paste-switch-track {
    outline: 2px solid #1456f0;
    outline-offset: 2px;
  }
}
</style>
