// eslint-disable-next-line @typescript-eslint/ban-ts-comment
// @ts-ignore – prosemirror-tables 已安装但类型声明在本项目 tsconfig 中未自动解析
import { goToNextCell, TableView } from '@tiptap/pm/tables';
import { Extension } from '@tiptap/core';
import { Table } from '@tiptap/extension-table';
import { TableRow } from '@tiptap/extension-table-row';
import { TableCell } from '@tiptap/extension-table-cell';
import { TableHeader } from '@tiptap/extension-table-header';
import { registerTransformer } from '../../utils/transformerRegistry';

// ====================================================================
// WXETableView — 继承 prosemirror-tables 的 TableView
// ====================================================================
/**
 * 为什么继承 TableView 而不用 VueNodeViewRenderer？
 *
 * VueNodeViewRenderer 的 <node-view-content> 会渲染成 <div>，
 * 而 <div> 放在 <table> 内部是非法 HTML，浏览器会把它移走。
 *
 * prosemirror-tables 的 TableView 会正确创建：
 *   <div class="tableWrapper">   ← this.dom
 *     <table>                    ← this.table
 *       <colgroup>
 *       <tbody>...rows...</tbody> ← this.contentDOM
 *     </table>
 *   </div>
 *
 * 我们只在外层 wrapper 追加 widget 容器，不会破坏 table 内部结构。
 */
class WXETableView extends TableView {
    // 告诉 TypeScript TableView 上有这两个属性
    declare dom: HTMLDivElement;
    declare table: HTMLTableElement;

    constructor(node: any, cellMinWidth: number) {
        super(node, cellMinWidth);

        // 给 tableWrapper 和 <table> 打上我们的 class
        this.dom.classList.add('WXE-table-wrapper');
        if (this.table) {
            this.table.classList.add('WXE-table');
        }

        // 注入 widgets 容器，TableOverlay.vue 可以悬浮定位在这里
        const widgetsContainer = document.createElement('div');
        widgetsContainer.className = 'WXE-table-widgets';
        widgetsContainer.style.cssText =
            'position:absolute;top:0;left:0;right:0;bottom:0;pointer-events:none;';
        this.dom.style.position = 'relative';
        this.dom.appendChild(widgetsContainer);
    }
}

// ====================================================================
// WXETableKeyboard — BlockNote 同款键盘行为
// ====================================================================
const WXETableKeyboard = Extension.create({
    name: 'WXETableKeyboard',

    addKeyboardShortcuts() {
        return {
            /**
             * Tab → 跳到下一个单元格
             * 在最后一格按 Tab → 自动追加新行（prosemirror-tables 内置行为）
             */
            Tab: () =>
                this.editor.commands.command(
                    ({ state, dispatch, view }: any) =>
                        goToNextCell(1)(state, dispatch, view)
                ),

            /**
             * Shift-Tab → 跳到上一个单元格
             */
            'Shift-Tab': () =>
                this.editor.commands.command(
                    ({ state, dispatch, view }: any) =>
                        goToNextCell(-1)(state, dispatch, view)
                ),

            /**
             * Enter → 在表格单元格内换行（hardBreak），而不是创建新段落
             * 与 BlockNote / Notion 行为一致
             */
            Enter: () => {
                const { empty, $head } = this.editor.state.selection;
                if (!empty) return false;

                for (let d = $head.depth; d > 0; d--) {
                    const name = $head.node(d).type.name;
                    if (name === 'tableCell' || name === 'tableHeader') {
                        this.editor.commands.insertContent({ type: 'hardBreak' });
                        return true;
                    }
                }
                return false;
            },

            /**
             * Backspace → 光标在单元格段落开头时，阻止删除表格
             * 与 BlockNote 行为一致
             */
            Backspace: () => {
                const { empty, $head } = this.editor.state.selection;
                if (!empty || $head.parentOffset !== 0) return false;

                const parent = $head.node($head.depth - 1);
                if (
                    parent &&
                    (parent.type.name === 'tableCell' ||
                        parent.type.name === 'tableHeader')
                ) {
                    return true; // 消耗事件，阻止默认行为
                }
                return false;
            },
        };
    },
});

// ====================================================================
// WXETable — 注入自定义 NodeView 的 Table 扩展
// ====================================================================
/**
 * 通过 addNodeView() 覆盖默认 TableView，使用我们的 WXETableView。
 * 这样 columnResizing 和 tableEditing 插件都能正常运行且 DOM 结构正确。
 */
const WXETable = Table.configure({
    resizable: true,
    lastColumnResizable: true,
    allowTableNodeSelection: true,
    HTMLAttributes: { class: 'WXE-table' },
}).extend({
    addNodeView() {
        return ({ node }: any) => new WXETableView(node, 35) as any;
    },
});

const CustomTableRow = TableRow.extend({
    addAttributes() {
        return {
            ...this.parent?.(),
            height: {
                default: null,
                parseHTML: element => element.style.height || null,
                renderHTML: attributes => {
                    if (!attributes.height) return {};
                    return { style: `height: ${attributes.height} !important;` };
                },
            },
        };
    },
});

const CustomTableCell = TableCell.extend({
    addAttributes() {
        return {
            ...this.parent?.(),
            backgroundColor: {
                default: null,
                parseHTML: element => element.style.backgroundColor || null,
                renderHTML: attributes => {
                    if (!attributes.backgroundColor) return {};
                    return { style: `background-color: ${attributes.backgroundColor}` };
                },
            },
            verticalAlign: {
                default: null,
                parseHTML: element => element.style.verticalAlign || null,
                renderHTML: attributes => {
                    if (!attributes.verticalAlign) return {};
                    return { style: `vertical-align: ${attributes.verticalAlign}` };
                },
            },
        };
    },
});

const CustomTableHeader = TableHeader.extend({
    addAttributes() {
        return {
            ...this.parent?.(),
            backgroundColor: {
                default: null,
                parseHTML: element => element.style.backgroundColor || null,
                renderHTML: attributes => {
                    if (!attributes.backgroundColor) return {};
                    return { style: `background-color: ${attributes.backgroundColor}` };
                },
            },
            verticalAlign: {
                default: null,
                parseHTML: element => element.style.verticalAlign || null,
                renderHTML: attributes => {
                    if (!attributes.verticalAlign) return {};
                    return { style: `vertical-align: ${attributes.verticalAlign}` };
                },
            },
        };
    },
});

// ====================================================================
// 导出插件组
// ====================================================================
/**
 * ⚠️ WXETable 必须排第一！
 * 驱动器（index.ts）用 ext[0].name 匹配 tools，
 * 这里传入的是 defaultTools + enabledTools 合并后的工具列表，
 * WXETable.name = 'table' 对应列表中的 'table'。
 * 如果 WXETableKeyboard 排第一，其 name 是 'WXETableKeyboard'，匹配不上，整组被过滤。
 */
export const TableExtensions = [
    WXETable,           // name: 'table' — 驱动器用此匹配 enabledTools
    WXETableKeyboard,   // name: 'WXETableKeyboard' — 键盘行为扩展
    CustomTableRow,
    CustomTableHeader,
    CustomTableCell,
];

// Transformer logic has been moved to transformer.ts for recursive processing
