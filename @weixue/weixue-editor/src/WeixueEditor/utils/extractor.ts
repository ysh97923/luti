import { Editor } from "@tiptap/vue-3";
import {
    getContentOptionGroups,
    getContentOptionInlineText,
    normalizeContentOptionBlock
} from '../extensions/types/contentOption';
import { getFlowChartBlanks } from './flowChart';
import { normalizeImageBlankRegions } from './imageBlank';
import { createPluginHostSync, type PluginHost } from '../plugin/PluginHost';
import { createCorePlugin } from '../plugin/corePlugin';
import type { WeixueEditorPluginInput } from '../plugin/types';
import { tiptapNodeToPortableTextValue } from './transformer';

export interface MarkerExtractionOptions {
    host?: PluginHost;
    plugins?: readonly WeixueEditorPluginInput[];
}

function resolveMarkerHost(options: MarkerExtractionOptions = {}): PluginHost {
    return options.host || createPluginHostSync([createCorePlugin(), ...(options.plugins || [])]);
}

export function applyPluginMarkerExtractors(
    result: any,
    value: unknown,
    source: "tiptap" | "portableText",
    options: MarkerExtractionOptions = {},
    editor?: Editor,
) {
    const host = resolveMarkerHost(options);
    const pluginMarkers: any[] = [];
    host.markerExtractors.forEach(({ pluginId, extractor }) => {
        try {
            const extracted = extractor(value, {
                source,
                editor,
                getPluginApi: <T>(id: string) => host.getPluginApi<T>(id),
            });
            const values = Array.isArray(extracted) ? extracted : extracted == null ? [] : [extracted];
            values.forEach((entry: any) => {
                if (entry && typeof entry === "object" && !Array.isArray(entry)) {
                    const categoryEntries = Object.entries(entry).filter(
                        ([key, categoryValue]) => Array.isArray(categoryValue) && Array.isArray(result[key]),
                    );
                    if (categoryEntries.length) {
                        categoryEntries.forEach(([key, categoryValue]) => result[key].push(...categoryValue as any[]));
                        return;
                    }
                }
                pluginMarkers.push(
                    entry && typeof entry === "object"
                        ? { pluginId, ...entry }
                        : { pluginId, value: entry },
                );
            });
        } catch (cause) {
            host.report({
                pluginId,
                phase: "runtime",
                code: "PLUGIN_MARKER_EXTRACT_FAILED",
                fatal: false,
                message: `插件 ${pluginId} marker 提取失败`,
                cause,
            });
        }
    });
    if (pluginMarkers.length) result.pluginMarkers = pluginMarkers;
    return result;
}

const MARKER_NODE_TYPES = new Set([
    'blank',
    'insertSquare',
    'paragraphMarker',
    'wordBlank',
    'dropdownBlank',
    'normalBlank',
    'contentOptionBlock'
]);

const MARKER_MARK_TYPES = new Set([
    'questionHighlight',
    'contentOptionBlock'
]);

/**
 * 🚀 自动化标记提取引擎
 * 从编辑器当前的 Doc Tree 中，根据注册的策略自动提取所有业务数据
 */
export const extractAllMarkers = (editor: Editor, options: MarkerExtractionOptions = {}) => {
    if (!editor) return {
        highlights: [], markers: [], squares: [], blanks: [], wordBlanks: [], dropdownBlanks: [], normalBlanks: [], imageBlanks: [], contentOptions: []
    };

    const result: any = {
        highlights: [], // 对应 questionHighlight (Mark)
        markers: [],    // 对应 paragraphMarker (Node)
        squares: [],    // 对应 insertSquare (Node)
        blanks: [],     // 对应 blank (Node)
        wordBlanks: [], // 对应 wordBlank (Node)
        dropdownBlanks: [], // 对应 dropdownBlank (Node)
        normalBlanks: [], // 对应 normalBlank (Node)
        imageBlanks: [], // 对应 image 节点上的图片挖空区域
        contentOptions: [] // 对应 contentOptionBlock (Mark)
    };

    const highlightMap = new Map();
    const contentOptionMap = new Map();
    const host = resolveMarkerHost(options);

    // 遍历整个文档树
    editor.state.doc.descendants((node) => {

        if (node.type.name === 'flowChart' && node.attrs?.chart) {
            getFlowChartBlanks(node.attrs.chart).forEach((blank) => {
                result.normalBlanks.push({ ...blank, source: 'flowChart' });
            });
        }

        if (node.type.name === 'image' && Array.isArray(node.attrs?.blanks)) {
            normalizeImageBlankRegions(node.attrs.blanks).forEach((blank) => {
                result.imageBlanks.push({
                    ...blank,
                    source: 'image',
                    imageKey: node.attrs?._key || '',
                    imageSrc: node.attrs?.src || '',
                    imageCaption: node.attrs?.caption || '',
                });
            });
        }

        // 1. 处理节点 (Nodes) —— 查找注册过的 toPortableText 策略
        if (MARKER_NODE_TYPES.has(node.type.name)) {
            // ⚠️ 注意：descendants 遍历出的是 ProseMirror Node 对象，
            // 而 toPortableText 期望收到 JSONContent（普通 JS 对象）。
            // 用 node.toJSON() 统一转换，避免 Fragment 等 ProseMirror 专有属性导致崩溃。
            const nodeJson = (node as any).toJSON?.() ?? node;
            const data = tiptapNodeToPortableTextValue(nodeJson, "inline", { host }) as any;
            if (!data) return;

            // 根据插件定义的 _type 自动分类（table/image 等不在列表里会被安全忽略）
            if (data._type === 'blank') result.blanks.push(data);
            else if (data._type === 'insertSquare') result.squares.push(data);
            else if (data._type === 'paragraphMarker') result.markers.push(data);
            else if (data._type === 'wordBlank') result.wordBlanks.push(data);
            else if (data._type === 'dropdownBlank') result.dropdownBlanks.push(data);
            else if (data._type === 'normalBlank' && data.variant !== 'example') result.normalBlanks.push(data);
            else if (data._type === 'contentOptionBlock') {
                const group = normalizeContentOptionBlock(data);
                contentOptionMap.set(group._key, {
                    ...group,
                    id: group._key,
                    content: group.name || group.range_content,
                    __rangeText: ""
                });
            }
        }

        // 2. 处理标记 (Marks) —— 如划词高亮
        if (node.marks) {
            node.marks.forEach((mark) => {
                if (!MARKER_MARK_TYPES.has(mark.type.name)) return;

                // 如果是已注册的业务高亮类型
                if (mark.type.name === 'questionHighlight') {
                    const id = mark.attrs.id;
                    if (!highlightMap.has(id)) {
                        highlightMap.set(id, {
                            id,
                            type: 'highlight',
                            text: node.text || ""
                        });
                    } else {
                        // 解决跨节点（如中间有加粗）的文本拼接
                        highlightMap.get(id).text += (node.text || "");
                    }
                }
                if (mark.type.name === 'contentOptionBlock') {
                    const rangeText = getContentOptionInlineText(node as any);
                    getContentOptionGroups(mark.attrs).forEach((group) => {
                        if (!contentOptionMap.has(group._key)) {
                            contentOptionMap.set(group._key, {
                                ...group,
                                id: group._key,
                                content: group.name || group.range_content,
                                __rangeText: ""
                            });
                        }
                        const cached = contentOptionMap.get(group._key);
                        cached.__rangeText += rangeText;
                    });
                }
            });
        }
    });

    result.highlights = Array.from(highlightMap.values());
    result.contentOptions = Array.from(contentOptionMap.values()).map((group: any) => {
        const { __rangeText, ...rest } = group;
        return {
            ...rest,
            range_content: rest.range_content || (__rangeText || "").replace(/\s+/g, " ").trim()
        };
    });
    return applyPluginMarkerExtractors(result, editor.getJSON(), "tiptap", { host }, editor);
};
