/**
 * 图片上传服务
 * 负责将本地图片、base64图片或非weixue100的在线图片上传到服务器
 */

import { aliossUpload } from "./aliossUpload";

type MediaLike = string | Blob | File;
type MediaType = "image" | "audio" | "video";

interface AliossResult {
  url?: string;
  aliyunAddress?: string;
  attachment?: string;
  host?: string;
}

interface ProcessResult {
  url: string;
  aliyunAddress: string | null;
  uploaded: boolean;
}

/**
 * 判断图片URL是否为weixue100的OSS地址
 */
export function isWeixue100OssUrl(url: string | null | undefined): boolean {
  if (!url || typeof url !== "string") return false;
  return url.includes("weixue-public.oss");
}

/**
 * 判断是否为base64图片
 */
export function isBase64Image(url: string | null | undefined): boolean {
  if (!url || typeof url !== "string") return false;
  return url.startsWith("data:image/");
}

export function isBase64Media(
  url: string | null | undefined,
  mediaType: MediaType = "image"
): boolean {
  if (!url || typeof url !== "string") return false;
  return url.startsWith(`data:${mediaType}/`);
}

/**
 * 判断是否为Blob URL
 */
export function isBlobUrl(url: string | null | undefined): boolean {
  if (!url || typeof url !== "string") return false;
  return url.startsWith("blob:");
}

/**
 * 判断图片是否需要上传
 * 规则：
 * 1. base64图片需要上传
 * 2. Blob URL需要上传
 * 3. 非weixue-public.oss的在线图片需要上传
 * 4. weixue-public.oss的在线图片不需要上传
 */
export function needUpload(url: string | null | undefined): boolean {
  if (!url) return false;

  if (isBase64Image(url)) return true;
  if (isBlobUrl(url)) return true;

  // 检查是否为在线地址
  if (url.startsWith("http://") || url.startsWith("https://")) {
    return !isWeixue100OssUrl(url);
  }

  return false;
}

/**
 * 将Blob/File转换为base64
 */
export function fileToBase64(
  file: Blob | File
): Promise<string | ArrayBuffer | null> {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(reader.result);
    reader.onerror = reject;
    reader.readAsDataURL(file);
  });
}

/**
 * 将base64转换为Blob
 */
export function base64ToBlob(base64: string, mimeType = "image/png"): Blob {
  const base64Data = base64.split(",")[1];
  const byteCharacters = atob(base64Data);
  const byteArrays: Uint8Array[] = [];

  for (let offset = 0; offset < byteCharacters.length; offset += 512) {
    const slice = byteCharacters.slice(offset, offset + 512);
    const byteNumbers = new Array(slice.length);

    for (let i = 0; i < slice.length; i++) {
      byteNumbers[i] = slice.charCodeAt(i);
    }

    const byteArray = new Uint8Array(byteNumbers);
    byteArrays.push(byteArray);
  }

  return new Blob(byteArrays, { type: mimeType });
}

/**
 * 获取base64的MIME类型
 */
export function getBase64MimeType(base64: string): string {
  const match = base64.match(/^data:((image|audio|video)\/[a-zA-Z0-9+.-]+);base64,/);
  return match ? match[1] : "image/png";
}

/**
 * 上传图片到服务器
 * 注意：这是一个示例实现，实际使用时需要替换为真实的上传接口
 *
 * @param {string|Blob|File} image - 图片（可以是base64、Blob、File或URL）
 * @param {Object} options - 上传配置
 * @param {string} options.uploadApi - 上传接口URL（可选）
 * @param {string} options.uploadPath - 上传路径（可选，由外部父页面传入）
 * @returns {Promise<{url: string, aliyunAddress: string}>}
 */
export async function uploadImageToServer(
  image: MediaLike,
  options: { uploadApi?: string; uploadPath?: string; mediaType?: MediaType } = {}
): Promise<AliossResult> {
  try {
    const mediaType = options.mediaType || "image";

    // 如果是需要下载的在线图片，先下载下来
    if (typeof image === "string" && image.startsWith("http")) {
      const response = await fetch(image, { credentials: "omit" });
      const blob = await response.blob();
      image = blob;
    }

    // 如果是base64，转换为Blob
    if (typeof image === "string" && isBase64Media(image, mediaType)) {
      image = base64ToBlob(image, getBase64MimeType(image));
    }

    const aliRes: AliossResult = await new Promise((resolve, reject) => {
      aliossUpload({
        file: image as File,
        type: mediaType,
        api: options.uploadApi ? options.uploadApi : undefined,
        path: options.uploadPath ? options.uploadPath : undefined, // 传入上传路径
        successCallback: (res) => {
          resolve(res as AliossResult);
        },
        errCallBack: (err) => reject(err),
      }).catch(reject);
    });

    return aliRes;
  } catch (error: any) {
    console.error("图片上传失败:", error);
    throw new Error(`图片上传失败: ${error?.message || String(error)}`);
  }
}

/**
 * 统一处理图片：如果需要上传则上传，否则直接返回原URL
 *
 * @param {string|Blob|File} image - 图片
 * @param {Object} options - 上传配置
 * @returns {Promise<{url: string, aliyunAddress: string, uploaded: boolean}>}
 */
export async function processImage(
  image: MediaLike,
  options: { uploadApi?: string; uploadPath?: string; mediaType?: MediaType } = {}
): Promise<ProcessResult> {
  const url = typeof image === "string" ? image : null;

  // 如果是字符串 URL 且不需要上传，则直接返回原始 URL
  if (url && !needUpload(url)) {
    return {
      url: url,
      aliyunAddress: null,
      uploaded: false,
    };
  }

  // 需要上传（file/blob，或需要上传的在线图片/base64）
  const result = await uploadImageToServer(image, options);
  // 兼容 aliossUpload 返回格式，保证包含 url 和 aliyunAddress 字段
  return {
    url:
      (result &&
        (result.url ||
          (result.host && result.host + "/" + result.aliyunAddress))) ||
      String(result || ""),
    aliyunAddress: result?.aliyunAddress || null,
    uploaded: true,
  };
}

/**
 * 阿里云 OSS 上传处理器
 * 适配编辑器需要的 { url, asset } 结构
 *
 * @param {File} file - 要上传的文件
 * @param {Object} options - 上传配置
 * @param {string} options.uploadApi - 后端签名接口
 * @param {string} options.uploadPath - 上传路径
 * @returns {Promise<{url: string, asset: {_type: string, _ref: string}}>}
 */
export async function myOssUploader(
  file: File,
  options: { uploadApi?: string; uploadPath?: string; mediaType?: MediaType } = {}
) {
  try {
    const mediaType = options.mediaType || "image";
    // 调用现有的统一图片处理服务
    const result = await processImage(file, {
      uploadApi: options.uploadApi,
      uploadPath: options.uploadPath,
      mediaType,
    });

    // 构造符合编辑器存储规范的返回结果
    return {
      url: result.url, // 完整的 CDN 访问地址
      fileName: file.name,
      mimeType: file.type,
      size: file.size,
      asset: {
        _type: "reference",
        _ref: result.aliyunAddress, // 存储在数据库的 OSS Key (例如: articles/images/uuid.jpg)
      },
    };
  } catch (error) {
    console.error("上传至阿里云 OSS 失败:", error);
    throw error; // 抛出错误，触发编辑器的错误状态 UI
  }
}
