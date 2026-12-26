<template>
  <node-view-wrapper class="WXE-table-node-view">
    <div class="table-container-relative">
      <table ref="tableRef">
        <node-view-content />
      </table>

      <div class="WXE-table-add-col" @click="addColumn" title="添加列">
        <div class="add-icon">＋</div>
      </div>

      <div class="WXE-table-add-row" @click="addRow" title="添加行">
        <div class="add-icon">＋</div>
      </div>
    </div>
  </node-view-wrapper>
</template>

<script setup lang="ts">
import { nodeViewProps, NodeViewWrapper, NodeViewContent } from '@tiptap/vue-3';

const props = defineProps(nodeViewProps);

const addRow = () => {
  props.editor.chain().focus().addRowAfter().run();
};

const addColumn = () => {
  props.editor.chain().focus().addColumnAfter().run();
};
</script>

<style scoped lang="scss">
.WXE-table-node-view {
  margin: 1.5rem 0;
  position: relative;

  .table-container-relative {
    position: relative;
    display: inline-block;
    width: 100%;
    overflow-x: auto;
  }

  /* 表格主体 */
  table {
    border-collapse: collapse;
    table-layout: fixed;
    width: 100%;
    margin: 0;
    border: 1.5px solid #e2e8f0;
    border-radius: 8px;
    overflow: hidden;

    td, th {
      min-width: 60px;
      border: 1px solid #e2e8f0;
      padding: 10px 12px;
      vertical-align: top;
      box-sizing: border-box;
      position: relative;

      > * { margin-bottom: 0; }

      /* 光标在单元格内时的 focus 感 */
      &:focus-within {
        outline: 2px solid rgba(124, 58, 237, 0.3);
        outline-offset: -1px;
      }
    }

    /* 表头样式 */
    th {
      font-weight: 600;
      text-align: left;
      background-color: #f8fafc;
      color: #475569;
      user-select: none;
    }

    /* 列拖动选中 (Tiptap 默认类名) */
    .selectedCell {
      background-color: rgba(124, 58, 237, 0.08);
      border-color: #7c3aed;
    }
  }

  /* 列宽调整手柄 */
  .column-resize-handle {
    position: absolute;
    right: -2px;
    top: 0;
    bottom: 0;
    width: 4px;
    background-color: #7c3aed;
    pointer-events: none;
    border-radius: 2px;
  }

  /* 加行 / 加列的加号按钮 */
  .WXE-table-add-col, .WXE-table-add-row {
    position: absolute;
    display: flex;
    align-items: center;
    justify-content: center;
    background: transparent;
    cursor: pointer;
    transition: all 0.2s;
    opacity: 0;

    .add-icon {
      background: #7c3aed;
      color: white;
      width: 22px;
      height: 22px;
      border-radius: 50%;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 15px;
      box-shadow: 0 2px 6px rgba(124, 58, 237, 0.35);
    }

    &:hover {
      opacity: 1;
      .add-icon { transform: scale(1.1); }
    }
  }

  .WXE-table-add-col {
    top: 0;
    right: -24px;
    width: 24px;
    height: 100%;
  }

  .WXE-table-add-row {
    bottom: -24px;
    left: 0;
    width: 100%;
    height: 24px;
  }

  /* 鼠标悬停在整个容器时，加号隐约可见 */
  .table-container-relative:hover {
    .WXE-table-add-col, .WXE-table-add-row {
      opacity: 0.35;
      &:hover { opacity: 1; }
    }
  }
}
</style>