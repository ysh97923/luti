import { Extension } from '@tiptap/core';
import { Plugin, PluginKey } from '@tiptap/pm/state';
import type { EditorView } from '@tiptap/pm/view';
import StarterKit from '@tiptap/starter-kit';
import Underline from '@tiptap/extension-underline';
import Highlight from '@tiptap/extension-highlight';
import Color from '@tiptap/extension-color';
import TextStyle from '@tiptap/extension-text-style';
import Placeholder from '@tiptap/extension-placeholder';
import Link from '@tiptap/extension-link';
import TextAlign from '@tiptap/extension-text-align';
import TaskList from '@tiptap/extension-task-list';
import TaskItem from '@tiptap/extension-task-item';
import { QuestionHighlight } from './extensions/types/highlight';
import { VerticalAlign } from './extensions/verticalAlign';
import { MarkdownPaste } from './extensions/markdownPaste';
import { PortableTextClipboard } from './extensions/portableTextClipboard';
import { repairFreeLayoutPaste } from './freeLayout/paste';
import { repairPluginPastedReferences } from './plugin/hooks';
import { regeneratePastedSliceIdentities } from './utils/pastedContentIdentity';
import { UnsupportedContentExtensions } from './extensions/unsupportedContent';

/**
 * 🚀 核心驱动：业务插件聚合层
 * 这行 import 非常关键！当你执行 * as BusinessExtensions 时，
 * 所有的 types/*.ts (如 blank.ts, square.ts) 都会被浏览器加载并执行。
 * 执行的结果是：它们各自内部的 registerTransformer 会立即向注册表“上报”自己的转换规则。
 */
import * as BusinessExtensions from './extensions/types';

/**
 * 生成符合 Portable Text 规范的随机 8 位 Key
 * 用于给段落、图片等节点“上户口”，方便后端精准定位
 */
function generateId(): string {
  return Math.random().toString(36).substring(2, 10);
}

const KEYED_NODE_TYPES = ['paragraph', 'heading', 'blockquote', 'listItem', 'image', 'audio', 'video', 'columns', 'column', 'latexFormula', 'flowChart', 'flowChartStep', 'freeLayoutContainer', 'freeLayoutImage', 'table', 'tableRow', 'tableCell', 'tableHeader'];

function getChangedRanges(transactions: readonly any[], docSize: number) {
  const ranges: Array<{ from: number; to: number }> = [];

  transactions.forEach((transaction) => {
    if (!transaction.docChanged) return;

    transaction.mapping.maps.forEach((map: any) => {
      map.forEach((_oldStart: number, _oldEnd: number, newStart: number, newEnd: number) => {
        const from = Math.max(0, Math.min(newStart, newEnd) - 1);
        const to = Math.min(docSize, Math.max(newStart, newEnd) + 1);
        if (to >= from) ranges.push({ from, to });
      });
    });
  });

  if (ranges.length <= 1) return ranges;

  return ranges
    .sort((a, b) => a.from - b.from || a.to - b.to)
    .reduce<Array<{ from: number; to: number }>>((merged, range) => {
      const previous = merged[merged.length - 1];
      if (previous && range.from <= previous.to + 1) {
        previous.to = Math.max(previous.to, range.to);
      } else {
        merged.push({ ...range });
      }
      return merged;
    }, []);
}


/**
 * =============================================================================
 * 1. 全局 Key 扩展 (PortableTextKeyExtension)

 * 职责：拦截所有编辑器动作，如果发现新生成的节点（如回车产生的新段落）没有 _key，
 * 则自动为其分配一个 ID。这保证了存入后端的数据每个节点都有唯一标识。
 * =============================================================================
 */
export const PortableTextKeyExtension = Extension.create<{
  types: string[];
  getAdditionalTypes?: () => readonly string[];
  getPluginHost?: () => import('./plugin/PluginHost').PluginHost | undefined;
}>({
  name: 'portableTextKey',
  addOptions() {
    return { types: KEYED_NODE_TYPES, getAdditionalTypes: undefined, getPluginHost: undefined };
  },
  addGlobalAttributes() {
    const keyedTypes = [...new Set([
      ...this.options.types,
      ...(this.options.getAdditionalTypes?.() || []),
    ])];
    return [
      {
        // 声明哪些节点类型需要自动带上 _key 属性
        types: keyedTypes,
        attributes: {
          _key: { default: null, keepOnSplit: false },
        },
      },
    ];
  },
  addProseMirrorPlugins() {
    const rejected = new WeakSet<object>();
    // appendTransaction 无法直接拿到 view，这里通过插件的 view 钩子记录当前 EditorView，
    // 用于判断是否正处于输入法（IME）组合中。
    let activeView: EditorView | null = null;

    return [
      new Plugin({
        key: new PluginKey('portableTextKeyAssigner'),
        view: (view) => {
          activeView = view;
          return {
            destroy: () => {
              if (activeView === view) activeView = null;
            },
          };
        },
        props: {
          // 粘贴得到的是新内容，不能继续复用来源节点的定位 key 或业务 id。
          transformPasted: (slice, view) => {
            rejected.delete(view);
            return regeneratePastedSliceIdentities(slice, view.state.doc, (content,mappings) => {
              const builtIn=repairFreeLayoutPaste(content,{mappings,editor:this.editor});
              const result=builtIn && repairPluginPastedReferences(this.options.getPluginHost?.(),builtIn,mappings,this.editor);
              if (result === null) rejected.add(view);
              return result;
            });
          },
          handlePaste: (view,event) => {
            if (!rejected.delete(view)) return false;
            event.preventDefault(); return true;
          },
          handleDrop: (view,event) => {
            if (!rejected.delete(view)) return false;
            event.preventDefault(); return true;
          },
        },
        // appendTransaction 会在文档变更后立即触发
        appendTransaction: (transactions, oldState, newState) => {
          if (!transactions.some(tr => tr.docChanged)) return;
          // 输入法组合期间绝不能再改文档：补 _key 会改变节点属性，ProseMirror 必须重建该节点
          if (activeView?.composing) return;

          const changedRanges = getChangedRanges(transactions, newState.doc.content.size);
          if (!changedRanges.length) return;

          let tr = newState.tr;
          let modified = false;
          const keyedTypes = new Set([
            ...this.options.types,
            ...(this.options.getAdditionalTypes?.() || []),
          ]);
          const seenKeys = new Set<string>();

          // splitBlock 和第三方插件命令可能复制原 attrs。按文档顺序保留首个
          // 身份，并同时为缺失或重复的 key 生成新值，避免保存出两个同身份块。
          newState.doc.descendants((node, pos) => {
            if (!keyedTypes.has(node.type.name)) return true;

            // 内容不符合 schema 的异常节点（例如历史数据里空的分栏列）无法通过
            // setNodeMarkup 改写 attrs，ProseMirror 会直接抛 RangeError。
            // 这里跳过它们，避免一次普通编辑就让整个编辑器崩溃。
            if (!node.type.validContent(node.content)) return true;

            let key = typeof node.attrs?._key === 'string' ? node.attrs._key : '';
            if (!key || seenKeys.has(key)) {
              do key = generateId(); while (seenKeys.has(key));
              tr.setNodeMarkup(pos, undefined, { ...node.attrs, _key: key });
              modified = true;
            }
            seenKeys.add(key);
            return true;
          });

          if (modified) return tr;
        },
      }),
    ];
  }
});

/**
 * =============================================================================
 * 2. 核心驱动函数：getDefaultExtensions
 * 职责：组装编辑器 schema 与基础输入能力。
 * 注意：这里的 enabledTools 是 NewEditor / VirtualWeixueEditor 通过
 * resolveEditorTools(defaultTools, enabledTools) 合并去重后的完整工具列表，
 * 仅用于工具栏显示和部分输入场景控制，不应用来裁掉已有内容所需的扩展，
 * 否则旧数据中的节点会在回显时被 schema 直接丢弃。
 * =============================================================================
 */
export interface CoreEditorExtensionOptions {
  placeholder?: string,
  // 合并后的工具列表（defaultTools + enabledTools），枚举见 utils/editorTools.ts
  enabledTools: string[],
  getEnabledTools?: () => readonly string[],
  // 图片上传相关配置（透传给 ImageBlock extension options）
  uploadHandler?: ((file: File, options: any) => Promise<{ url: string; asset?: any }>) | null,
  uploadApi?: string | null,
  uploadPath?: string | null,
  audioUploadPath?: string | null,
  videoUploadPath?: string | null,
  getDropdownBlanks?: () => import('./extensions/types/dropdownBlank').DropdownBlanks,
  onDropdownBlankClick?: (payload: import('./extensions/types/dropdownBlank').DropdownBlankClickPayload) => void,
  onNormalBlankClick?: (payload: import('./extensions/types/normalBlank').NormalBlankClickPayload) => void,
  getNormalBlankStartIndex?: () => number,
  getNormalBlankSequenceRevision?: () => number,
  questionSequenceLimit?: import('./utils/questionSequence').QuestionSequenceLimit,
  getQuestionSequenceCount?: () => number,
  getQuestionSequenceCounts?: () => import('./utils/questionSequence').QuestionSequenceCounts,
  keyedTypes?: string[],
  getKeyedTypes?: () => readonly string[],
  getPluginHost?: () => import('./plugin/PluginHost').PluginHost | undefined,
}

export function getDefaultExtensions(options: CoreEditorExtensionOptions) {

  /**
   * A. 基础套件（编辑器自带的常规功能）
   * 这些是 Tiptap 官方插件，负责加粗、斜体、对齐、占位符等。
   */
  const extensions: any[] = [
    PortableTextKeyExtension.configure({
      types: [...new Set([...KEYED_NODE_TYPES, ...(options.keyedTypes || [])])],
      getAdditionalTypes: options.getKeyedTypes,
      getPluginHost: options.getPluginHost,
    }), // 必选：自动 Key 插件

    // StarterKit 是 Tiptap 的全家桶，包含段落、列表、加粗、斜体等
    StarterKit.configure({
      // 这些基础 schema 需要始终存在，避免旧数据回显时因为缺节点/mark 被 Tiptap 清空。
      codeBlock: {},
      bold: {},
      italic: {},
      strike: {},
      orderedList: {},
      bulletList: {},
    }),

    Underline, // 下划线（StarterKit 不自带，需单独引入）
    TextStyle,
    Color,
    Highlight.configure({ multicolor: true }),

    Link.configure({
      openOnClick: false,
      HTMLAttributes: { class: 'text-blue-600 underline cursor-pointer' },
    }),

    Placeholder.configure({
      placeholder: options?.placeholder || '开始输入...',
      emptyEditorClass: 'is-editor-empty',
    }),

    // 对齐插件：支持居中、居右等排版
    TextAlign.configure({ types: ['paragraph', 'heading', 'blockquote'] }),
    // 垂直对齐插件
    VerticalAlign,
    // 编辑器内部结构化复制粘贴：优先用 Portable Text 保留表格结构
    PortableTextClipboard.configure({
      enabledTools: options.enabledTools,
      getPluginHost: options.getPluginHost,
    }),
    // Markdown/纯文本粘贴兼容：公式、图片、列表等在粘贴时转换为协议结构
    MarkdownPaste.configure({
      enabledTools: options.enabledTools,
      uploadHandler: options.uploadHandler ?? null,
      uploadApi: options.uploadApi ?? null,
      uploadPath: options.uploadPath ?? null,
      getPluginHost: options.getPluginHost,
    }),
    // 🚀 将高亮改为基础插件，不参与过滤，防止 Schema 报错
    QuestionHighlight,
    ...UnsupportedContentExtensions,
    // 分栏插件（作为基础结构插件）
    BusinessExtensions.Columns,
    BusinessExtensions.Column,
    // 任务插件
    TaskItem.configure({ nested: true })
  ];

  /**
   * B. 业务定制套件
   * 逻辑：所有协议相关扩展都进入 schema，保证已有内容始终可读可回显。
   * 合并后的工具列表仍由 ToolbarContainer / MarkdownPaste 等消费，用来控制图标和输入能力。
   * - 媒体插件：额外注入 uploadHandler 等上传配置
   */
  const rawExts = Object.values(BusinessExtensions);

  const businessExts: any[] = [];

  for (const ext of rawExts) {
    // 处理数组类型的插件组（如 TableExtensions = [Table, TableRow, ...]）
    if (Array.isArray(ext)) {
      businessExts.push(...ext);
      continue;
    }

    // 处理单个插件
    const extName = (ext as any).name;
    if (extName === 'columns' || extName === 'column' || extName === 'questionHighlight') continue;

    if (extName === 'dropdownBlank') {
      businessExts.push((ext as any).configure({
        getDropdownBlanks: options.getDropdownBlanks,
        onDropdownBlankClick: options.onDropdownBlankClick,
      }));
      continue;
    }

    if (extName === 'normalBlank') {
      businessExts.push((ext as any).configure({
        onNormalBlankClick: options.onNormalBlankClick,
        getNormalBlankStartIndex: options.getNormalBlankStartIndex,
        getNormalBlankSequenceRevision: options.getNormalBlankSequenceRevision,
      }));
      continue;
    }

    if (extName === 'freeLayoutImageInsertion') {
      businessExts.push((ext as any).configure({isEnabled: () => (options.getEnabledTools?.() || options.enabledTools).includes('freeLayout')}));
      continue;
    }

    if (extName === 'flowChart') {
      businessExts.push((ext as any).configure({
        getNormalBlankStartIndex: options.getNormalBlankStartIndex,
        getNormalBlankSequenceRevision: options.getNormalBlankSequenceRevision,
      }));
      continue;
    }

    if (extName === 'questionSequence') {
      businessExts.push((ext as any).configure({
        questionSequenceLimit: options.questionSequenceLimit,
        getQuestionSequenceCount: options.getQuestionSequenceCount,
        getQuestionSequenceCounts: options.getQuestionSequenceCounts,
      }));
      continue;
    }

    // 媒体插件：注入上传配置
    if (extName === 'image' || extName === 'audio' || extName === 'video') {
      const uploadPath =
        extName === 'audio'
          ? options.audioUploadPath ?? options.uploadPath ?? null
          : extName === 'video'
            ? options.videoUploadPath ?? options.uploadPath ?? null
            : options.uploadPath ?? null;

      businessExts.push((ext as any).configure({
        uploadHandler: options.uploadHandler ?? null,
        uploadApi: options.uploadApi ?? null,
        uploadPath,
      }));
      continue;
    }

    businessExts.push(ext);
  }

  // 合并【基础功能】和【教研定制功能】并返回
  return [...extensions, ...businessExts];
}
