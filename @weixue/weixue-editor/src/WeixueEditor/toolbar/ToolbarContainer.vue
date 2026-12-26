<template>
  <div class="WXE-top-toolbar">
    <div class="WXE-format-toolbar">
      <slot v-if="$slots.toolbar" name="toolbar" />
      <template v-else>
        <slot name="prepend" />
        <div
          v-for="(toolName, index) in toolbarTools"
          :key="toolName"
          class="WXE-toolbar-entry"
        >
          <div v-if="index !== 0" class="WXE-divider"></div>
          <GenericAction
            v-if="baseTools[toolName]"
            v-bind="baseTools[toolName]"
          />
          <component
            v-else-if="businessComponents[toolName]"
            :is="businessComponents[toolName]"
          />
        </div>
        <slot name="append" />
      </template>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, defineAsyncComponent } from 'vue';
import GenericAction from './actions/GenericAction.vue';

// 接收 NewEditor 合并后的完整工具列表（defaultTools + enabledTools，见 utils/editorTools.ts）；
// 命名沿用 enabledTools，避免影响既有调用方。
const props = defineProps<{
  enabledTools: string[];
}>();

/**
 * 基础工具映射表 (对应 GenericAction)
 * 这样你就不用为 bold/italic 这种基础功能写独立文件了
 */
// const baseTools: Record<string, any> = {
//   bold: { name: 'bold', command: 'toggleBold', icon: 'B', title: '加粗' },
//   italic: { name: 'italic', command: 'toggleItalic', icon: 'I', title: '斜体' },
//   underline: { name: 'underline', command: 'toggleUnderline', icon: 'U', title: '下划线' },
//   bulletList: { name: 'bulletList', command: 'toggleBulletList', icon: '•', title: '无序列表' },
//   orderedList: { name: 'orderedList', command: 'toggleOrderedList', icon: '1.', title: '有序列表' },
// };
const baseTools: Record<string, any> = {
  bold: { name: 'bold', command: 'toggleBold', icon: 'bold', title: '加粗' },
  italic: { name: 'italic', command: 'toggleItalic', icon: 'italic', title: '斜体' },
  underline: { name: 'underline', command: 'toggleUnderline', icon: 'underline', title: '下划线' },
  bulletList: { name: 'bulletList', command: 'toggleBulletList', icon: 'bulletList', title: '无序列表' },
  orderedList: { name: 'orderedList', command: 'toggleOrderedList', icon: 'orderedList', title: '有序列表' },
};

/**
 * 业务工具映射表 (对应独立 Action 组件)
 */
const businessComponents: Record<string, any> = {
  blank: defineAsyncComponent(() => import('./actions/BlankAction.vue')),
  insertSquare: defineAsyncComponent(() => import('./actions/InsertSquareAction.vue')),
  paragraphMarker: defineAsyncComponent(() => import('./actions/MarkerAction.vue')),
  paragraphNumber: defineAsyncComponent(() => import('./actions/ParagraphNumberAction.vue')),
  questionHighlight: defineAsyncComponent(() => import('./actions/HighlightAction.vue')),
  image: defineAsyncComponent(() => import('./actions/ImageAction.vue')),
  audio: defineAsyncComponent(() => import('./actions/AudioAction.vue')),
  video: defineAsyncComponent(() => import('./actions/VideoAction.vue')),
  wordBlank: defineAsyncComponent(() => import('./actions/WordBlankAction.vue')),
  dropdownBlank: defineAsyncComponent(() => import('./actions/DropdownBlankAction.vue')),
  normalBlank: defineAsyncComponent(() => import('./actions/NormalBlankAction.vue')),
  table: defineAsyncComponent(() => import('./actions/TableAction.vue')),
  freeLayout: defineAsyncComponent(() => import('./actions/FreeLayoutAction.vue')),
  columns: defineAsyncComponent(() => import('./actions/ColumnsAction.vue')),
  contentOptionBlock: defineAsyncComponent(() => import('./actions/ContentOptionAction.vue')),
  latexFormula: defineAsyncComponent(() => import('./actions/LatexFormulaAction.vue')),
  flowChart: defineAsyncComponent(() => import('./actions/FlowChartAction.vue')),
  questionSequence: defineAsyncComponent(() => import('./actions/QuestionSequenceAction.vue')),
  fullscreen: defineAsyncComponent(() => import('./actions/FullscreenAction.vue')),
};

const toolbarTools = computed(() => {
  const tools = props.enabledTools.filter(
    (toolName) => toolName !== 'fullscreen' && (baseTools[toolName] || businessComponents[toolName]),
  );
  return props.enabledTools.includes('fullscreen') ? [...tools, 'fullscreen'] : tools;
});
</script>

<style lang="scss">
.WXE-top-toolbar {
  padding: 6px 12px;
  background: #ffffff; /* 纯白背景 */
  border-bottom: 1px solid #e2e8f0;
  box-shadow: 0 1px 2px 0 rgba(0, 0, 0, 0.05); /* 增加极细微的投影 */

  .WXE-format-toolbar {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    row-gap: 8px;
  }

  .WXE-toolbar-entry {
    display: flex;
    align-items: center;
    flex: 0 0 auto;
  }

  /* 🚀 优化后的分割线样式 */
  .WXE-divider {
    width: 1px;
    height: 18px;
    background: linear-gradient(
            to bottom,
            transparent,
            #e2e8f0 20%,
            #e2e8f0 80%,
            transparent
    );
    margin: 0 8px;
  }
}



/* 样式复用通用按钮样式，或者根据需要自定义 */
/*.WXE-toolbar-item {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 0 10px;
  height: 32px;
  cursor: pointer;
  border-radius: 6px;
  transition: all 0.2s ease;
  color: #475569;
  user-select: none;

  &:hover {
    background-color: #f1f5f9;
    color: #1e293b;
  }

  .WXE-icon {
    font-size: 16px;
  }

  .WXE-label {
    font-size: 13px;
  }
}

.WXE-icon-svg {
  width: 16px;
  height: 16px;
  flex-shrink: 0;
}*/

/* 激活状态下的图标颜色 */
.WXE-toolbar-item.is-active .WXE-icon-svg {
  color: #7c3aed;
}

.WXE-toolbar-item {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 0 10px;
  height: 32px;
  cursor: pointer;
  border-radius: 6px;
  transition: all 0.2s ease;
  color: #475569;
  user-select: none;
  /* 🚀 该 class 也会用在 <button> 上，这里统一清掉浏览器默认按钮外观，
     避免依赖各 Action 组件里的 scoped 样式（dist 产物未引入 style.css 时 scoped 样式会缺失） */
  border: 0;
  background: transparent;
  font: inherit;

  &:hover {
    background-color: #f1f5f9;
    color: #1e293b;
  }

  .WXE-icon {
    font-size: 14px;
    color: #1e293b;
    font-weight: bold;
    border: 1px solid #cbd5e1;
    width: 18px;
    height: 18px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: #fff;
    border-radius: 2px;
  }

  .WXE-label {
    font-size: 13px;
  }

  .WXE-icon-svg {
    /* 🚀 核心：强制限制图标大小 */
    width: 16px;
    height: 16px;
    /* 确保图标不会因为 flex 布局被挤压 */
    flex-shrink: 0;
    /* 保持线条粗细在小尺寸下依然清晰 */
    stroke-width: 2.5;
    /* 调整图标与文字的间距 */
    margin-right: 4px;
  }
}
</style>
