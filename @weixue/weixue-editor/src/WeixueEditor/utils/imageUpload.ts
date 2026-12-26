export type EditorMediaType = 'image' | 'audio' | 'video';

export interface EditorMediaUploadOptions {
  uploadApi?: string | null;
  uploadPath?: string | null;
  mediaType?: EditorMediaType;
}

export interface EditorMediaUploadResult {
  url: string;
  asset?: any;
  fileName?: string;
  mimeType?: string;
  size?: number;
  poster?: string;
}

export type EditorMediaUploadHandler = (
  file: File,
  options: EditorMediaUploadOptions
) => Promise<EditorMediaUploadResult>;

export type EditorImageUploadOptions = EditorMediaUploadOptions;
export type EditorImageUploadResult = EditorMediaUploadResult;
export type EditorImageUploadHandler = EditorMediaUploadHandler;

export interface EditorImageAttrs {
  src: string | null;
  asset: any;
  status: 'idle' | 'uploading' | 'success' | 'error';
  display: 'block' | 'inline';
  alignment: 'left' | 'center' | 'right';
  width: string;
}

export const defaultImageAttrs: EditorImageAttrs = {
  src: null,
  asset: null,
  status: 'idle',
  display: 'block',
  alignment: 'center',
  width: 'auto',
};

export function createImageAttrs(
  attrs: Partial<EditorImageAttrs> & Record<string, any> = {}
) {
  return {
    ...defaultImageAttrs,
    ...attrs,
  };
}

export function createImageUploadId() {
  return `image-upload-${Date.now()}-${Math.random().toString(36).slice(2, 8)}`;
}

export function createMediaUploadId(mediaType: EditorMediaType) {
  return `${mediaType}-upload-${Date.now()}-${Math.random().toString(36).slice(2, 8)}`;
}

export function isImageFile(file?: File | null): file is File {
  return Boolean(file && file.type.startsWith('image/'));
}

export function isAudioFile(file?: File | null): file is File {
  return Boolean(file && file.type.startsWith('audio/'));
}

export function isVideoFile(file?: File | null): file is File {
  return Boolean(file && file.type.startsWith('video/'));
}

export function extractImageFiles(fileList?: FileList | null): File[] {
  return Array.from(fileList || []).filter(isImageFile);
}

export function extractAudioFiles(fileList?: FileList | null): File[] {
  return Array.from(fileList || []).filter(isAudioFile);
}

export function extractVideoFiles(fileList?: FileList | null): File[] {
  return Array.from(fileList || []).filter(isVideoFile);
}

export async function uploadEditorMedia(
  file: File,
  options: {
    uploadHandler?: EditorMediaUploadHandler | null;
    uploadApi?: string | null;
    uploadPath?: string | null;
    mediaType: EditorMediaType;
  }
) {
  if (!options.uploadHandler) {
    throw new Error('缺少 uploadHandler');
  }

  return options.uploadHandler(file, {
    uploadApi: options.uploadApi ?? null,
    uploadPath: options.uploadPath ?? null,
    mediaType: options.mediaType,
  });
}

export async function uploadEditorImage(
  file: File,
  options: {
    uploadHandler?: EditorImageUploadHandler | null;
    uploadApi?: string | null;
    uploadPath?: string | null;
  }
) {
  return uploadEditorMedia(file, {
    uploadHandler: options.uploadHandler,
    uploadApi: options.uploadApi,
    uploadPath: options.uploadPath,
    mediaType: 'image',
  });
}
