import { Node, mergeAttributes } from '@tiptap/core';
import { VueNodeViewRenderer } from '@tiptap/vue-3';
import ColumnsNode from '../../nodes/ColumnsNode.vue';
import { registerTransformer } from '../../utils/transformerRegistry';
import { getDefaultColumnsLayout, parseColumnsLayout } from '../../utils/columnsLayout';

function getDomColumnCount(element: HTMLElement) {
  const directColumns = Array.from(element.children).filter(
    (child) => child.getAttribute('data-type') === 'column'
  );

  return directColumns.length || 2;
}

export const Columns = Node.create({
  name: 'columns',
  group: 'block',
  content: 'column+',
  isolating: true,

  addAttributes() {
    return {
      _key: {
        default: null,
      },
      layout: {
        default: getDefaultColumnsLayout(2),
        parseHTML: element => {
          const layoutStr = element.getAttribute('data-layout');
          return parseColumnsLayout(layoutStr, getDomColumnCount(element as HTMLElement));
        },
      },
    };
  },

  parseHTML() {
    return [
      { tag: 'div[data-type="columns"]' },
    ];
  },

  renderHTML({ HTMLAttributes }) {
    const attrs = { ...HTMLAttributes };
    if (attrs.layout && Array.isArray(attrs.layout)) {
      attrs['data-layout'] = JSON.stringify(attrs.layout);
      delete attrs.layout;
    }
    return ['div', mergeAttributes(attrs, { 'data-type': 'columns' }), 0];
  },

  addNodeView() {
    return VueNodeViewRenderer(ColumnsNode);
  },
});

// 注册双向转换策略
registerTransformer('columns', {
  toTiptap: (block: any, context: any) => {
    // `columns` 的 content 是 `column+`：历史数据可能缺失或给空数组，这里至少保留一列。
    const sourceColumns: any[] = Array.isArray(block.columns) && block.columns.length
      ? block.columns
      : [{}];
    const columnCount = sourceColumns.length;
    const layout = parseColumnsLayout(block.styles?.layout || block.layout, columnCount);
    return {
      type: 'columns',
      attrs: {
        _key: block._key,
        layout: layout,
      },
      content: sourceColumns.map((col: any) => {
        const children = context.convertChildren(col?.children || [], 'block');
        return {
          type: 'column',
          attrs: {
            verticalAlign: col?.styles?.verticalAlign || col?.verticalAlign || 'top',
          },
          // `column` 的 content 是 `block+`：空列会被 Tiptap 宽松加载成非法节点，
          // 之后任何编辑触发 key 分配（setNodeMarkup）都会抛
          // "Invalid content for node type column"，因此补一个空段落。
          content: children.length ? children : [{ type: 'paragraph' }],
        };
      }),
    };
  },
  toPortableText: (node: any, context: any) => {
    const columnsData: any = {
      _type: 'columns',
      _key: node.attrs?._key,
      columns: (node.content || []).map((col: any) => ({
        _type: 'column',
        styles: {
          verticalAlign: col.attrs?.verticalAlign || 'top',
        },
        verticalAlign: col.attrs?.verticalAlign || 'top',
        children: context.convertChildren(col.content || [], 'block'),
      })),
    };

    if (node.attrs?.layout) {
      columnsData.styles = {
        layout: node.attrs.layout
      };
      // 向后兼容，保留在根节点
      columnsData.layout = node.attrs.layout;
    }

    return columnsData;
  },
});
