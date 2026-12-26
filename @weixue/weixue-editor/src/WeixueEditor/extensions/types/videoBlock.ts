import { Node, mergeAttributes } from '@tiptap/core';
import { Plugin, PluginKey } from '@tiptap/pm/state';
import { VueNodeViewRenderer } from '@tiptap/vue-3';
import VideoBlockNode from '../../nodes/VideoBlockNode.vue';
import { registerTransformer } from '../../utils/transformerRegistry';
import {
  createMediaUploadId,
  extractVideoFiles,
  type EditorMediaUploadHandler,
  uploadEditorMedia,
} from '../../utils/imageUpload';

const videoUploadPluginKey = new PluginKey('videoUpload');

function findVideoNodeByUploadId(doc: any, uploadId: string) {
  let match: { node: any; pos: number } | null = null;

  doc.descendants((node: any, pos: number) => {
    if (node.type.name === 'video' && node.attrs.uploadId === uploadId) {
      match = { node, pos };
      return false;
    }

    return true;
  });

  return match;
}

function updateVideoNodeByUploadId(
  editor: any,
  uploadId: string,
  attrs: Record<string, any>
) {
  const match = findVideoNodeByUploadId(editor.state.doc, uploadId) as {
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

function insertVideoFromFile(
  editor: any,
  file: File,
  options: {
    uploadHandler?: EditorMediaUploadHandler | null;
    uploadApi?: string | null;
    uploadPath?: string | null;
  },
  position?: number | { from: number; to: number }
) {
  if (!options.uploadHandler) return false;

  const uploadId = createMediaUploadId('video');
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
        type: 'video',
        attrs: {
          src: localPreview,
          url: localPreview,
          source: 'upload',
          status: 'uploading',
          uploadId,
          fileName: file.name,
          mimeType: file.type,
          size: file.size,
        },
      },
      { updateSelection: false }
    )
    .run();

  if (!inserted) {
    URL.revokeObjectURL(localPreview);
    return false;
  }

  void uploadEditorMedia(file, { ...options, mediaType: 'video' })
    .then((result) => {
      updateVideoNodeByUploadId(editor, uploadId, {
        src: result.url,
        url: result.url,
        asset: result.asset ?? null,
        poster: result.poster || null,
        fileName: result.fileName || file.name,
        mimeType: result.mimeType || file.type,
        size: result.size || file.size,
        status: 'success',
        uploadId: null,
      });
    })
    .catch(() => {
      updateVideoNodeByUploadId(editor, uploadId, { status: 'error' });
    })
    .finally(() => {
      URL.revokeObjectURL(localPreview);
    });

  return true;
}

export const VideoBlock = Node.create({
  name: 'video',

  group: 'block',
  atom: true,
  draggable: true,

  addOptions() {
    return {
      uploadHandler: null as EditorMediaUploadHandler | null,
      uploadApi: null as string | null,
      uploadPath: null as string | null,
    };
  },

  addAttributes() {
    return {
      asset: { default: null },
      src: { default: null },
      url: { default: null },
      source: { default: 'upload' },
      poster: { default: '' },
      status: { default: 'idle' },
      uploadId: { default: null, rendered: false },
      caption: { default: '' },
      fileName: { default: '' },
      mimeType: { default: '' },
      size: { default: null },
      alignment: {
        default: 'center',
        parseHTML: (element: HTMLElement) => element.getAttribute('data-alignment') || 'center',
        renderHTML: (attributes: Record<string, any>) => ({ 'data-alignment': attributes.alignment }),
      },
      width: {
        default: 'auto',
        parseHTML: (element: HTMLElement) => element.getAttribute('width') || 'auto',
        renderHTML: (attributes: Record<string, any>) => ({ width: attributes.width }),
      },
      height: {
        default: 'auto',
        parseHTML: (element: HTMLElement) => element.getAttribute('height') || 'auto',
        renderHTML: (attributes: Record<string, any>) => ({ height: attributes.height }),
      },
    };
  },

  parseHTML() {
    return [{ tag: 'figure[data-type="video"]' }];
  },

  renderHTML({ HTMLAttributes }: { HTMLAttributes: Record<string, any> }) {
    return ['figure', mergeAttributes(HTMLAttributes, { 'data-type': 'video' })];
  },

  addNodeView() {
    return VueNodeViewRenderer(VideoBlockNode);
  },

  addProseMirrorPlugins() {
    return [
      new Plugin({
        key: videoUploadPluginKey,
        props: {
          handlePaste: (view, event) => {
            const videoFiles = extractVideoFiles(event.clipboardData?.files);

            if (!videoFiles.length || !this.options.uploadHandler) {
              return false;
            }

            event.preventDefault();

            let insertPos = view.state.selection.from;
            videoFiles.forEach((file, index) => {
              const handled = insertVideoFromFile(
                this.editor,
                file,
                this.options,
                index === 0
                  ? { from: view.state.selection.from, to: view.state.selection.to }
                  : insertPos
              );

              if (handled) insertPos += 1;
            });

            return true;
          },
          handleDrop: (view, event) => {
            const videoFiles = extractVideoFiles(event.dataTransfer?.files);

            if (!videoFiles.length || !this.options.uploadHandler) {
              return false;
            }

            const coords = view.posAtCoords({
              left: event.clientX,
              top: event.clientY,
            });

            event.preventDefault();

            let insertPos = coords?.pos ?? view.state.selection.from;
            videoFiles.forEach((file) => {
              const handled = insertVideoFromFile(this.editor, file, this.options, insertPos);
              if (handled) insertPos += 1;
            });

            return true;
          },
        },
      }),
    ];
  },
});

registerTransformer('video', {
  toTiptap: (block) => ({
    type: 'video',
    attrs: {
      _key: block._key,
      src: block.src || block.url || null,
      url: block.url || block.src || null,
      source: block.source || 'upload',
      asset: block.asset || null,
      poster: block.poster || '',
      status: block.src || block.url ? 'success' : 'idle',
      caption: block.caption || '',
      fileName: block.fileName || block.filename || '',
      mimeType: block.mimeType || block.mime || '',
      size: block.size || null,
      alignment: block.styles?.alignment || block.alignment || 'center',
      width: block.styles?.width || block.width || 'auto',
      height: block.styles?.height || block.height || 'auto',
    },
  }),

  toPortableText: (node) => {
    if (node.attrs?.status !== 'success') return null;

    const styles: any = {};
    if (node.attrs?.alignment) styles.alignment = node.attrs.alignment;
    if (node.attrs?.width) styles.width = node.attrs.width;
    if (node.attrs?.height) styles.height = node.attrs.height;

    const videoData: any = {
      _type: 'video',
      source: node.attrs?.source || 'upload',
      src: node.attrs?.src || node.attrs?.url || null,
      url: node.attrs?.url || node.attrs?.src || null,
      asset: node.attrs?.asset || null,
      poster: node.attrs?.poster || '',
      caption: node.attrs?.caption || '',
      fileName: node.attrs?.fileName || '',
      mimeType: node.attrs?.mimeType || '',
      size: node.attrs?.size || null,
      alignment: node.attrs?.alignment || 'center',
      width: node.attrs?.width || 'auto',
      height: node.attrs?.height || 'auto',
    };

    if (Object.keys(styles).length > 0) {
      videoData.styles = styles;
    }

    return videoData;
  },
});
