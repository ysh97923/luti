<template>
  <node-view-wrapper as="div" class="wxe-columns-wrapper" :style="wrapperStyles">
    <node-view-content as="div" class="wxe-columns-content" />
    
    <div 
      v-for="(pos, index) in resizerPositions"
      :key="index"
      class="wxe-columns-resizer" 
      @mousedown="startResize($event, index)"
      :style="{ left: pos + '%' }"
    >
      <div class="resizer-handle"></div>
    </div>
  </node-view-wrapper>
</template>

<script setup>
import { computed, ref } from 'vue';
import { NodeViewWrapper, NodeViewContent, nodeViewProps } from '@tiptap/vue-3';
import { parseColumnsLayout } from '../utils/columnsLayout';

const props = defineProps(nodeViewProps);

const layout = computed(() => {
  return parseColumnsLayout(props.node.attrs.layout, props.node.childCount || 2);
});

const wrapperStyles = computed(() => {
  const styles = {};
  layout.value.forEach((width, index) => {
    styles[`--wxe-col-${index + 1}`] = width + '%';
  });
  return styles;
});

const resizerPositions = computed(() => {
  const positions = [];
  let current = 0;
  for (let i = 0; i < layout.value.length - 1; i++) {
    current += layout.value[i];
    positions.push(current);
  }
  return positions;
});

const isResizing = ref(false);
let startX = 0;
let startLayout = [];
let containerWidth = 0;
let currentResizerIndex = 0;

const startResize = (e, index) => {
  e.preventDefault();
  isResizing.value = true;
  startX = e.clientX;
  startLayout = [...layout.value];
  currentResizerIndex = index;
  
  const container = e.target.closest('.wxe-columns-wrapper');
  containerWidth = container.getBoundingClientRect().width;

  document.addEventListener('mousemove', onMouseMove);
  document.addEventListener('mouseup', onMouseUp);
  document.body.style.userSelect = 'none';
  document.body.style.cursor = 'col-resize';
};

const onMouseMove = (e) => {
  if (!isResizing.value) return;
  
  const dx = e.clientX - startX;
  const percentChange = (dx / containerWidth) * 100;
  
  let newLeftWidth = startLayout[currentResizerIndex] + percentChange;
  let newRightWidth = startLayout[currentResizerIndex + 1] - percentChange;
  
  // 限制最小宽度为 5%
  const minWidth = 5;
  if (newLeftWidth < minWidth) {
    newLeftWidth = minWidth;
    newRightWidth = startLayout[currentResizerIndex] + startLayout[currentResizerIndex + 1] - minWidth;
  } else if (newRightWidth < minWidth) {
    newRightWidth = minWidth;
    newLeftWidth = startLayout[currentResizerIndex] + startLayout[currentResizerIndex + 1] - minWidth;
  }
  
  const newLayout = [...startLayout];
  newLayout[currentResizerIndex] = newLeftWidth;
  newLayout[currentResizerIndex + 1] = newRightWidth;
  
  props.updateAttributes({
    layout: newLayout
  });
};

const onMouseUp = () => {
  isResizing.value = false;
  document.removeEventListener('mousemove', onMouseMove);
  document.removeEventListener('mouseup', onMouseUp);
  document.body.style.userSelect = '';
  document.body.style.cursor = '';
};
</script>

<style lang="scss">
/* 注意：为了让 node-view-content 内部的子元素生效，这里使用全局或深层选择器 */
.wxe-columns-wrapper {
  position: relative;
  margin: 16px 0;
  border: 1px solid transparent;
  border-radius: 4px;
  
  &:hover {
    border-color: #e2e8f0;
    
    .wxe-columns-resizer {
      opacity: 1;
    }
  }
}

.wxe-columns-content {
  display: flex;
  gap: 16px; /* 中间的间距 */
  width: 100%;
}

.wxe-columns-content > [data-type="column"] {
  flex: 1 1 0;
  min-width: 0;
  padding: 8px;
  border: 1px dashed #e2e8f0;
  border-radius: 4px;
  display: flex;
  flex-direction: row;
  align-items: flex-start;
}

.wxe-columns-content > [data-type="column"] > .wxe-column-inner {
  width: 100%;
}

.wxe-columns-content > [data-type="column"][data-valign="middle"] {
  align-items: center;
}

.wxe-columns-content > [data-type="column"][data-valign="bottom"] {
  align-items: flex-end;
}

/* 支持最多 5 列的动态宽度 */
.wxe-columns-content > [data-type="column"]:nth-child(1) { flex-basis: calc(var(--wxe-col-1, 100%) - 8px); }
.wxe-columns-content > [data-type="column"]:nth-child(2) { flex-basis: calc(var(--wxe-col-2, 0%) - 8px); }
.wxe-columns-content > [data-type="column"]:nth-child(3) { flex-basis: calc(var(--wxe-col-3, 0%) - 8px); }
.wxe-columns-content > [data-type="column"]:nth-child(4) { flex-basis: calc(var(--wxe-col-4, 0%) - 8px); }
.wxe-columns-content > [data-type="column"]:nth-child(5) { flex-basis: calc(var(--wxe-col-5, 0%) - 8px); }

.wxe-columns-resizer {
  position: absolute;
  top: 0;
  bottom: 0;
  width: 16px;
  margin-left: -8px;
  cursor: col-resize;
  z-index: 10;
  display: flex;
  align-items: center;
  justify-content: center;
  opacity: 0;
  transition: opacity 0.2s;
  
  .resizer-handle {
    width: 4px;
    height: 24px;
    background-color: #cbd5e1;
    border-radius: 2px;
    transition: background-color 0.2s;
  }
  
  &:hover .resizer-handle,
  &:active .resizer-handle {
    background-color: #3b82f6;
  }
}
</style>
