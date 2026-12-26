// src/editor/extensions/types/imageBlock.ts
import { Node, mergeAttributes } from '@tiptap/core';
import { Plugin, PluginKey } from '@tiptap/pm/state';
import { VueNodeViewRenderer } from '@tiptap/vue-3';
import ImageBlockNode from '../../nodes/ImageBlockNode.vue';
import { registerTransformer } from '../../utils/transformerRegistry';
import {
  createImageAttrs,
  createImageUploadId,
  extractImageFiles,
  type EditorImageUploadHandler,
  uploadEditorImage,
} from '../../utils/imageUpload';
import { normalizeImageBlankRegions } from '../../utils/imageBlank';

const imageUploadPluginKey = new PluginKey('imageUpload');

function findImageNodeByUploadId(doc: any, uploadId: string) {
  let match: { node: any; pos: number } | null = null;

  doc.descendants((node: any, pos: number) => {
    if (node.type.name === 'image' && node.attrs.uploadId === uploadId) {
      match = { node, pos };
      return false;
    }

    return true;
  });

  return match;
}

function updateImageNodeByUploadId(
  editor: any,
  uploadId: string,
  attrs: Record<string, any>
) {
  const match = findImageNodeByUploadId(editor.state.doc, uploadId) as {
    node: any;
    pos: number;
  } | null;

  if (!match) return false;

  const tr = editor.state.tr.setNodeMarkup(match.pos, undefined, {
    ...match.node.attrs,
    ...attrs,
  });

  editor.view.dispatch(tr);
  return true;
}

function insertImageFromFile(
  editor: any,
  file: File,
  options: {
    uploadHandler?: EditorImageUploadHandler | null;
    uploadApi?: string | null;
    uploadPath?: string | null;
  },
  position?: number | { from: number; to: number }
) {
  if (!options.uploadHandler) return false;

  const uploadId = createImageUploadId();
  const localPreview = URL.createObjectURL(file);
  const selection = editor.state.selection;
  const insertRange =
    typeof position === 'number'
      ? { from: position, to: position }
      : position || { from: selection.from, to: selection.to };

  const inserted = editor
    .chain()
    .focus()
    .insertContentAt(
      insertRange,
      {
        type: 'image',
        attrs: createImageAttrs({
          src: localPreview,
          status: 'uploading',
          uploadId,
        }),
      },
      { updateSelection: false }
    )
    .run();

  if (!inserted) {
    URL.revokeObjectURL(localPreview);
    return false;
  }

  void uploadEditorImage(file, options)
    .then((result) => {
      updateImageNodeByUploadId(editor, uploadId, {
        src: result.url,
        asset: result.asset ?? null,
        status: 'success',
        uploadId: null,
      });
    })
    .catch(() => {
      updateImageNodeByUploadId(editor, uploadId, {
        status: 'error',
      });
    })
    .finally(() => {
      URL.revokeObjectURL(localPreview);
    });

  return true;
}

// ============================================================
// 1. Tiptap Node 定义（结构、属性、渲染、NodeView）
// ============================================================
export const ImageBlock = Node.create({
  name: 'image',

  // 图片节点属于段落内联元素（可穿插于文本中）
  group: 'inline',
  inline: true,
  atom: true,
  draggable: true,

  addOptions() {
    return {
      uploadHandler: null as EditorImageUploadHandler | null,
      uploadApi: null as string | null,
      uploadPath: null as string | null,
    };
  },

  addAttributes() {
    return {
      // 后端资产引用对象（OSS asset 信息）
      asset: { default: null },
      // 图片的 CDN/预览 URL
      src: { default: null },
      // 上传状态：'idle' | 'uploading' | 'success' | 'error'
      status: { default: 'idle' },
      uploadId: { default: null, rendered: false },
      // 显示模式：'block'（整行）| 'inline'（随文）
      display: {
        default: 'block',
        parseHTML: (element: HTMLElement) => element.getAttribute('data-display') || 'block',
        renderHTML: (attributes: Record<string, any>) => ({ 'data-display': attributes.display }),
      },
      // 对齐方式（仅 block 模式有效）
      alignment: {
        default: 'center',
        parseHTML: (element: HTMLElement) => element.getAttribute('data-alignment') || 'center',
        renderHTML: (attributes: Record<string, any>) => ({ 'data-alignment': attributes.alignment }),
      },
      // 宽度（行内模式可指定固定宽度）
      width: {
        default: 'auto',
        parseHTML: (element: HTMLElement) => element.getAttribute('width') || 'auto',
        renderHTML: (attributes: Record<string, any>) => ({ width: attributes.width }),
      },
      // 高度
      height: {
        default: 'auto',
        parseHTML: (element: HTMLElement) => element.getAttribute('height') || 'auto',
        renderHTML: (attributes: Record<string, any>) => ({ height: attributes.height }),
      },
      // 图片描述
      caption: { default: '' },
      // 图片挖空区域，坐标使用图片百分比
      blanks: { default: [], rendered: false },
    };
  },

  parseHTML() {
    return [{ tag: 'figure[data-type="image"]' }];
  },

  renderHTML({ HTMLAttributes }: { HTMLAttributes: Record<string, any> }) {
    return ['figure', mergeAttributes(HTMLAttributes, { 'data-type': 'image' })];
  },

  addNodeView() {
    return VueNodeViewRenderer(ImageBlockNode);
  },

  addProseMirrorPlugins() {
    return [
      new Plugin({
        key: imageUploadPluginKey,
        props: {
          handlePaste: (view, event) => {
            const imageFiles = extractImageFiles(event.clipboardData?.files);

            if (!imageFiles.length || !this.options.uploadHandler) {
              return false;
            }

            event.preventDefault();

            let insertPos = view.state.selection.from;

            imageFiles.forEach((file, index) => {
              const handled = insertImageFromFile(this.editor, file, this.options, index === 0
                ? { from: view.state.selection.from, to: view.state.selection.to }
                : insertPos);

              if (handled) {
                insertPos += 1;
              }
            });

            return true;
          },
          handleDrop: (view, event) => {
            const imageFiles = extractImageFiles(event.dataTransfer?.files);

            if (!imageFiles.length || !this.options.uploadHandler) {
              return false;
            }

            const coords = view.posAtCoords({
              left: event.clientX,
              top: event.clientY,
            });

            event.preventDefault();

            let insertPos = coords?.pos ?? view.state.selection.from;

            imageFiles.forEach((file) => {
              const handled = insertImageFromFile(this.editor, file, this.options, insertPos);

              if (handled) {
                insertPos += 1;
              }
            });

            return true;
          },
        },
      }),
    ];
  },
});

// ============================================================
// 2. 向调度中心注册双向转换策略
//    - toTiptap:       后端 PortableText → Tiptap 节点（数据回显）
//    - toPortableText: Tiptap 节点 → 后端 PortableText（数据保存）
// ============================================================
/**
 * 数据回显：后端存储的 image block 转换为 Tiptap 节点
 *
 * 后端数据格式示例：
 * {
 *   _type: 'image',
 *   _key: 'abc123',
 *   src: 'https://cdn.example.com/photo.jpg',
 *   asset: { _type: 'reference', _ref: 'media-xxx' },
 *   display: 'block',
 *   alignment: 'center',
 * }
 */
const imageToTiptap = (block: any) => ({
  type: 'image',
  attrs: {
    _key: block._key,
    src: block.src || null,
    asset: block.asset || null,
    status: block.src ? 'success' : 'idle', // 有 src 则表示已上传成功
    display: block.styles?.display || block.display || 'block',
    alignment: block.styles?.alignment || block.alignment || 'center',
    verticalAlign: block.styles?.verticalAlign || block.verticalAlign || null,
    width: block.styles?.width || block.width || 'auto',
    height: block.styles?.height || block.height || 'auto',
    caption: block.caption || '',
    blanks: normalizeImageBlankRegions(block.blanks),
  },
});

/**
 * 数据保存：Tiptap 节点转换为后端存储格式
 *
 * Tiptap 节点的 attrs 示例：
 * { src: 'https://...', asset: {...}, status: 'success', display: 'block', alignment: 'center' }
 */
const imageToPortableText = (node: any) => {
  if (node.attrs?.status !== 'success') return null;

  const styles: any = {};
  if (node.attrs?.display) styles.display = node.attrs.display;
  if (node.attrs?.alignment) styles.alignment = node.attrs.alignment;
  if (node.attrs?.verticalAlign) styles.verticalAlign = node.attrs.verticalAlign;
  if (node.attrs?.width) styles.width = node.attrs.width;
  if (node.attrs?.height) styles.height = node.attrs.height;

  const blanks = normalizeImageBlankRegions(node.attrs?.blanks);
  const imageData: any = {
    _type: 'image',
    src: node.attrs?.src || null,
    asset: node.attrs?.asset || null,
    caption: node.attrs?.caption || '',
  };

  if (blanks.length > 0) imageData.blanks = blanks;

  if (Object.keys(styles).length > 0) {
    imageData.styles = styles;
  }

  // 向后兼容，保留在根节点，但也放到 styles 中
  imageData.display = node.attrs?.display || 'block';
  imageData.alignment = node.attrs?.alignment || 'center';
  imageData.width = node.attrs?.width || 'auto';
  imageData.height = node.attrs?.height || 'auto';

  return imageData;
};

registerTransformer('image', {
  toTiptap: imageToTiptap,
  toPortableText: imageToPortableText,
});

/**
 * 兼容旧数据：历史版本会把段落内的行内图片存成 inlineImage、把顶级大图存成 mainImage。
 * 读取时统一还原为 image 节点（缺少 display 时按 _type 推断），保存时收敛为规范的 _type: "image"。
 */
const LEGACY_IMAGE_TYPES: Record<string, 'block' | 'inline'> = {
  inlineImage: 'inline',
  mainImage: 'block',
};

Object.entries(LEGACY_IMAGE_TYPES).forEach(([legacyType, fallbackDisplay]) => {
  registerTransformer(legacyType, {
    toTiptap: (block: any) => imageToTiptap({
      ...block,
      display: block.styles?.display || block.display || fallbackDisplay,
    }),
    toPortableText: imageToPortableText,
  });
});
