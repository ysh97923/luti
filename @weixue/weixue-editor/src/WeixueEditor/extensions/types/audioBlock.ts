import { Node, mergeAttributes } from '@tiptap/core';
import { Plugin, PluginKey } from '@tiptap/pm/state';
import { VueNodeViewRenderer } from '@tiptap/vue-3';
import AudioBlockNode from '../../nodes/AudioBlockNode.vue';
import { registerTransformer } from '../../utils/transformerRegistry';
import {
  createMediaUploadId,
  extractAudioFiles,
  type EditorMediaUploadHandler,
  uploadEditorMedia,
} from '../../utils/imageUpload';

const audioUploadPluginKey = new PluginKey('audioUpload');

function findAudioNodeByUploadId(doc: any, uploadId: string) {
  let match: { node: any; pos: number } | null = null;

  doc.descendants((node: any, pos: number) => {
    if (node.type.name === 'audio' && node.attrs.uploadId === uploadId) {
      match = { node, pos };
      return false;
    }

    return true;
  });

  return match;
}

function updateAudioNodeByUploadId(
  editor: any,
  uploadId: string,
  attrs: Record<string, any>
) {
  const match = findAudioNodeByUploadId(editor.state.doc, uploadId) as {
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

function insertAudioFromFile(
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

  const uploadId = createMediaUploadId('audio');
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
        type: 'audio',
        attrs: {
          src: localPreview,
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

  void uploadEditorMedia(file, { ...options, mediaType: 'audio' })
    .then((result) => {
      updateAudioNodeByUploadId(editor, uploadId, {
        src: result.url,
        asset: result.asset ?? null,
        fileName: result.fileName || file.name,
        mimeType: result.mimeType || file.type,
        size: result.size || file.size,
        status: 'success',
        uploadId: null,
      });
    })
    .catch(() => {
      updateAudioNodeByUploadId(editor, uploadId, { status: 'error' });
    })
    .finally(() => {
      URL.revokeObjectURL(localPreview);
    });

  return true;
}

export const AudioBlock = Node.create({
  name: 'audio',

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
      status: { default: 'idle' },
      uploadId: { default: null, rendered: false },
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
    };
  },

  parseHTML() {
    return [{ tag: 'figure[data-type="audio"]' }];
  },

  renderHTML({ HTMLAttributes }: { HTMLAttributes: Record<string, any> }) {
    return ['figure', mergeAttributes(HTMLAttributes, { 'data-type': 'audio' })];
  },

  addNodeView() {
    return VueNodeViewRenderer(AudioBlockNode);
  },

  addProseMirrorPlugins() {
    return [
      new Plugin({
        key: audioUploadPluginKey,
        props: {
          handlePaste: (view, event) => {
            const audioFiles = extractAudioFiles(event.clipboardData?.files);

            if (!audioFiles.length || !this.options.uploadHandler) {
              return false;
            }

            event.preventDefault();

            let insertPos = view.state.selection.from;
            audioFiles.forEach((file, index) => {
              const handled = insertAudioFromFile(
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
            const audioFiles = extractAudioFiles(event.dataTransfer?.files);

            if (!audioFiles.length || !this.options.uploadHandler) {
              return false;
            }

            const coords = view.posAtCoords({
              left: event.clientX,
              top: event.clientY,
            });

            event.preventDefault();

            let insertPos = coords?.pos ?? view.state.selection.from;
            audioFiles.forEach((file) => {
              const handled = insertAudioFromFile(this.editor, file, this.options, insertPos);
              if (handled) insertPos += 1;
            });

            return true;
          },
        },
      }),
    ];
  },
});

registerTransformer('audio', {
  toTiptap: (block) => ({
    type: 'audio',
    attrs: {
      _key: block._key,
      src: block.src || block.url || null,
      asset: block.asset || null,
      status: block.src || block.url ? 'success' : 'idle',
      fileName: block.fileName || block.filename || '',
      mimeType: block.mimeType || block.mime || '',
      size: block.size || null,
      alignment: block.styles?.alignment || block.alignment || 'center',
      width: block.styles?.width || block.width || 'auto',
    },
  }),

  toPortableText: (node) => {
    if (node.attrs?.status !== 'success') return null;

    const styles: any = {};
    if (node.attrs?.alignment) styles.alignment = node.attrs.alignment;
    if (node.attrs?.width) styles.width = node.attrs.width;

    const audioData: any = {
      _type: 'audio',
      src: node.attrs?.src || null,
      asset: node.attrs?.asset || null,
      fileName: node.attrs?.fileName || '',
      mimeType: node.attrs?.mimeType || '',
      size: node.attrs?.size || null,
      alignment: node.attrs?.alignment || 'center',
      width: node.attrs?.width || 'auto',
    };

    if (Object.keys(styles).length > 0) {
      audioData.styles = styles;
    }

    return audioData;
  },
});
