import OSS from "ali-oss";
import path from "node:path";
import { Transform, type Readable } from "node:stream";
import baseConfig from "../config/base-config.js";

const SAFE_INLINE_IMAGE_TYPES = new Set([
  "image/jpeg",
  "image/png",
  "image/gif",
  "image/webp",
]);

export type FeishuAssetKind = "image" | "file" | "inlineFile";

export interface UploadFeishuAssetOptions {
  feishuToken: string;
  type: FeishuAssetKind;
  stream: Readable;
  fileName?: string;
  contentType?: string;
}

export interface UploadedFeishuAsset {
  feishuToken: string;
  type: FeishuAssetKind;
  fileName: string;
  contentType?: string;
  ossKey: string;
  url: string;
}

export class OssAssetService {
  private client: OSS | null = null;

  async uploadFeishuAsset(options: UploadFeishuAssetOptions): Promise<UploadedFeishuAsset> {
    const client = this.getClient();
    const fileName = this.normalizeFileName(options.fileName, options.feishuToken, options.contentType);
    const ossKey = this.createObjectKey(options.type, options.feishuToken, fileName);
    const contentType = this.normalizeContentType(options.contentType);
    if (options.type === "image" && (!contentType || !SAFE_INLINE_IMAGE_TYPES.has(contentType))) {
      throw new Error("Feishu image has an unsupported content type");
    }

    const limitedStream = this.createLimitedStream(options.stream);
    const disposition = options.type === "image"
      ? "inline"
      : `attachment; filename*=UTF-8''${encodeURIComponent(fileName)}`;

    await client.putStream(
      ossKey,
      limitedStream,
      ({
        mime: contentType || "application/octet-stream",
        timeout: 60_000,
        headers: {
          "Content-Disposition": disposition,
        },
      } as OSS.PutStreamOptions),
    );

    return {
      feishuToken: options.feishuToken,
      type: options.type,
      fileName,
      contentType,
      ossKey,
      url: this.createPublicUrl(ossKey),
    };
  }

  private getClient(): OSS {
    const config = baseConfig.OSS;
    if (!config.ACCESS_KEY_ID || !config.ACCESS_KEY_SECRET || !config.BUCKET) {
      throw new Error("OSS integration is not configured");
    }

    if (!this.client) {
      this.client = new OSS({
        region: config.REGION,
        endpoint: config.ENDPOINT,
        accessKeyId: config.ACCESS_KEY_ID,
        accessKeySecret: config.ACCESS_KEY_SECRET,
        bucket: config.BUCKET,
        secure: true,
      });
    }

    return this.client;
  }

  private createObjectKey(type: FeishuAssetKind, feishuToken: string, fileName: string): string {
    const prefix = baseConfig.OSS.PREFIX.replace(/^\/+|\/+$/g, "");
    const today = new Date().toISOString().slice(0, 10).replace(/-/g, "");
    const safeToken = this.sanitizePathPart(feishuToken).slice(0, 48);
    const safeName = this.sanitizePathPart(fileName);
    return `${prefix}/feishu/${type}/${today}/${safeToken}-${safeName}`;
  }

  private createPublicUrl(ossKey: string): string {
    if (baseConfig.OSS.PUBLIC_BASE_URL) {
      return `${baseConfig.OSS.PUBLIC_BASE_URL.replace(/\/+$/, "")}/${this.encodeObjectKey(ossKey)}`;
    }
    const endpoint = baseConfig.OSS.ENDPOINT.replace(/^https?:\/\//, "");
    return `https://${baseConfig.OSS.BUCKET}.${endpoint}/${this.encodeObjectKey(ossKey)}`;
  }

  private normalizeFileName(fileName: string | undefined, feishuToken: string, contentType: string | undefined): string {
    const trimmed = fileName?.trim();
    if (trimmed) return trimmed.slice(0, 128);

    return `${feishuToken}${this.extensionFromContentType(contentType)}`;
  }

  private extensionFromContentType(contentType: string | undefined): string {
    const normalized = contentType?.split(";")[0]?.trim().toLowerCase();
    if (!normalized) return "";

    const knownExtensions: Record<string, string> = {
      "image/jpeg": ".jpg",
      "image/png": ".png",
      "image/gif": ".gif",
      "image/webp": ".webp",
      "image/svg+xml": ".svg",
      "application/pdf": ".pdf",
      "application/zip": ".zip",
      "application/msword": ".doc",
      "application/vnd.openxmlformats-officedocument.wordprocessingml.document": ".docx",
      "application/vnd.ms-excel": ".xls",
      "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": ".xlsx",
      "application/vnd.ms-powerpoint": ".ppt",
      "application/vnd.openxmlformats-officedocument.presentationml.presentation": ".pptx",
    };

    return knownExtensions[normalized] || "";
  }

  private sanitizePathPart(value: string): string {
    const parsed = path.posix.basename(value);
    return parsed.replace(/[^\w.-]+/g, "_").replace(/^_+|_+$/g, "") || "asset";
  }

  private normalizeContentType(contentType: string | undefined): string | undefined {
    const normalized = contentType?.split(";", 1)[0]?.trim().toLowerCase();
    return normalized && /^[a-z0-9][a-z0-9!#$&^_.+-]*\/[a-z0-9][a-z0-9!#$&^_.+-]*$/.test(normalized)
      ? normalized
      : undefined;
  }

  private createLimitedStream(stream: Readable): Transform {
    let receivedBytes = 0;
    const maxBytes = baseConfig.LIMITS.FEISHU_MAX_ASSET_BYTES;
    const limiter = new Transform({
      transform(chunk: Buffer, _encoding, callback) {
        receivedBytes += chunk.length;
        if (receivedBytes > maxBytes) {
          callback(new Error(`Feishu asset must not exceed ${maxBytes} bytes`));
          return;
        }
        callback(null, chunk);
      },
    });
    stream.on("error", (error) => limiter.destroy(error));
    return stream.pipe(limiter);
  }

  private encodeObjectKey(ossKey: string): string {
    return ossKey.split("/").map(encodeURIComponent).join("/");
  }
}
