import { Node, mergeAttributes } from "@tiptap/core";
import { VueNodeViewRenderer } from '@tiptap/vue-3';
import BlankNode from '../../nodes/BlankNode.vue';
import { registerTransformer } from '../../utils/transformerRegistry';

// 1. 定义 Tiptap 节点 (逻辑与渲染)
export const Blank = Node.create({
    name: "blank",
    inline: true,
    group: "inline",
    atom: true,
    draggable: true,

    addAttributes() {
        return {
            id: { default: null },
            mark: { default: [] }, // 🚀 核心：存储切片数组
            original: { default: "" },
            status: { default: 'idle' }, // 🚀 补上状态字段，用于 UI 表现（如 loading）
        };
    },

    parseHTML() {
        return [
            {
                tag: 'span[data-type="blank"]',
                getAttrs: (node) => {
                    const el = node as HTMLElement;
                    return {
                        id: el.getAttribute("data-id") || null,
                        mark: el.getAttribute("data-mark")
                            ? JSON.parse(el.getAttribute("data-mark")!)
                            : [],
                        original: el.getAttribute("data-original") || "",
                    };
                },
            },
        ];
    },

    renderHTML({ HTMLAttributes }) {
        const { id, mark, original, ...restAttrs } = HTMLAttributes;
        return [
            "span",
            mergeAttributes(restAttrs, {
                "data-type": "blank",
                "data-id": id || "",
                "data-mark": Array.isArray(mark) ? JSON.stringify(mark) : "[]",
                "data-original": original || "",
            }),
        ];
    },

    addNodeView() {
        return VueNodeViewRenderer(BlankNode);
    },

    addCommands() {
        return {
            insertBlank:
                (options: { id: string; mark: any[]; original: string }) =>
                    ({ chain }) => {
                        return chain()
                            .insertContent({ type: this.name, attrs: options })
                            .run();
                    },
            updateBlank:
                (options: { id: string; mark: any[]; original: string }) =>
                    ({ tr, state, dispatch }) => {
                        let found = false;
                        state.doc.nodesBetween(
                            0,
                            state.doc.content.size,
                            (node: any, pos: number) => {
                                if (found) return;
                                if (node.type.name === "blank" && node.attrs.id === options.id) {
                                    if (dispatch) {
                                        tr.setNodeMarkup(pos, undefined, {
                                            ...node.attrs,
                                            mark: options.mark,
                                            original: options.original,
                                        });
                                    }
                                    found = true;
                                }
                            }
                        );
                        return found;
                    },
        };
    },
});

registerTransformer('blank', {
    // 处理数据回显：将后端存储的 blank 转换为 Tiptap 节点
    toTiptap: (child) => ({
        type: 'blank',
        attrs: {
            id: child.id,
            mark: child.mark || [], // V2.0 引入的字母级切片数据
            original: child.original,
            status: 'success'
        }
    }),
    // 处理数据保存：将 Tiptap 节点转换回后端存储格式
    toPortableText: (node) => ({
        _type: 'blank',
        id: node.attrs?.id,
        mark: node.attrs?.mark || [],
        original: node.attrs?.original // 原词冗余用于快速还原
    })
});

