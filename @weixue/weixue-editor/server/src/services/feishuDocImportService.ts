import type { Readable } from "node:stream";
import baseConfig from "../config/base-config.js";
import type { FeishuDocConvertBody, FeishuDocConvertResult } from "../dto/editor.dto.js";
import { badRequest } from "../utils/http/httpError.js";
import { FeishuClientService } from "./feishuClientService.js";
import { FeishuDocxToPortableTextService } from "./feishuDocxToPortableTextService.js";
import { OssAssetService, type FeishuAssetKind, type UploadedFeishuAsset } from "./ossAssetService.js";

type FeishuSourceType = "wiki" | "docx";
type FeishuBlock = Record<string, any>;

interface ParsedFeishuInput {
  sourceType: FeishuSourceType;
  sourceToken: string;
}

interface ResolvedDocument {
  title?: string;
  objType: "docx";
  objToken: string;
  sourceType: FeishuSourceType;
  sourceToken: string;
  revisionId?: number;
  spaceId?: string;
  nodeToken?: string;
}

interface MediaReference {
  token: string;
  type: FeishuAssetKind;
  fileName?: string;
}

export class FeishuDocImportService {
  private readonly feishuClientService = new FeishuClientService();
  private readonly ossAssetService = new OssAssetService();
  private readonly converter = new FeishuDocxToPortableTextService();

  async importFeishuDoc(body: FeishuDocConvertBody): Promise<FeishuDocConvertResult> {
    const url = this.assertUrl(body.url);
    const uploadAssets = body.uploadAssets !== false;
    const source = this.parseFeishuInput(url);
    const client = this.feishuClientService.getClient();
    const warnings: string[] = [];
    const document = await this.resolveDocument(client, source);
    const blocks = await this.fetchAllBlocks(client, document.objToken);
    const mediaReferences = this.converter.collectMediaReferences(blocks);
    if (mediaReferences.size > baseConfig.LIMITS.FEISHU_MAX_ASSETS) {
      badRequest(`Feishu document must not contain more than ${baseConfig.LIMITS.FEISHU_MAX_ASSETS} assets`);
    }
    const uploadedAssets = uploadAssets
      ? await this.uploadMediaReferences(client, Array.from(mediaReferences.values()), warnings)
      : new Map<string, UploadedFeishuAsset>();
    const content = this.converter.convert(blocks, document.objToken, {
      assets: uploadedAssets,
      warnings,
    });

    return {
      target: "portableText",
      document,
      content,
      assets: Array.from(uploadedAssets.values()),
      warnings,
    };
  }

  private assertUrl(value: unknown): string {
    if (typeof value !== "string" || !value.trim()) {
      badRequest("url must be a non-empty Feishu wiki/docx URL");
    }

    return value.trim();
  }

  private parseFeishuInput(input: string): ParsedFeishuInput {
    let url: URL;
    try {
      url = new URL(input);
    } catch {
      badRequest("url must be a valid Feishu wiki/docx URL");
    }

    if (input.length > 2_048 || url.protocol !== "https:" || url.username || url.password) {
      badRequest("url must be an HTTPS Feishu wiki/docx URL without credentials");
    }

    const hostname = url.hostname.toLowerCase();
    const isAllowedHost = baseConfig.FEISHU_CONFIG.ALLOWED_HOST_SUFFIXES.some((suffix) => {
      const normalizedSuffix = suffix.toLowerCase();
      const rootHost = normalizedSuffix.startsWith(".") ? normalizedSuffix.slice(1) : normalizedSuffix;
      return hostname === rootHost || hostname.endsWith(`.${rootHost}`);
    });
    if (!isAllowedHost) {
      badRequest("url host is not an allowed Feishu domain");
    }

    const parts = url.pathname.split("/").filter(Boolean);
    const wikiIndex = parts.indexOf("wiki");
    if (wikiIndex >= 0 && parts[wikiIndex + 1]) {
      const sourceToken = this.assertToken(parts[wikiIndex + 1]);
      return {
        sourceType: "wiki",
        sourceToken,
      };
    }

    const docxIndex = parts.indexOf("docx");
    if (docxIndex >= 0 && parts[docxIndex + 1]) {
      const sourceToken = this.assertToken(parts[docxIndex + 1]);
      return {
        sourceType: "docx",
        sourceToken,
      };
    }

    badRequest("Only Feishu wiki/docx URLs are supported");
  }

  private assertToken(token: string): string {
    if (!/^[A-Za-z0-9_-]{4,256}$/.test(token)) {
      badRequest("Feishu document token has an invalid format");
    }
    return token;
  }

  private async resolveDocument(client: any, source: ParsedFeishuInput): Promise<ResolvedDocument> {
    if (source.sourceType === "docx") {
      const documentInfo = await client.docx.v1.document.get({
        path: {
          document_id: source.sourceToken,
        },
      });
      this.assertFeishuSuccess(documentInfo, "get docx document info");
      const document = documentInfo.data?.document;
      return {
        title: document?.title,
        objType: "docx",
        objToken: source.sourceToken,
        sourceType: "docx",
        sourceToken: source.sourceToken,
        revisionId: document?.revision_id,
      };
    }

    const nodeInfo = await client.wiki.v2.space.getNode({
      params: {
        token: source.sourceToken,
      },
    });
    this.assertFeishuSuccess(nodeInfo, "get wiki node");

    const node = nodeInfo.data?.node;
    if (!node?.obj_token) {
      badRequest("Feishu wiki node does not include obj_token");
    }

    if (node.obj_type !== "docx") {
      badRequest(`Only docx wiki nodes are supported, received ${node.obj_type}`);
    }

    const documentInfo = await client.docx.v1.document.get({
      path: {
        document_id: node.obj_token,
      },
    });
    this.assertFeishuSuccess(documentInfo, "get docx document info");

    return {
      title: documentInfo.data?.document?.title || node.title,
      objType: "docx",
      objToken: node.obj_token,
      sourceType: "wiki",
      sourceToken: source.sourceToken,
      revisionId: documentInfo.data?.document?.revision_id,
      spaceId: node.space_id,
      nodeToken: node.node_token,
    };
  }

  private async fetchAllBlocks(client: any, documentId: string): Promise<FeishuBlock[]> {
    const blocks: FeishuBlock[] = [];
    const seenPageTokens = new Set<string>();
    let pageToken: string | undefined;

    do {
      const response = await client.docx.v1.documentBlock.list({
        path: {
          document_id: documentId,
        },
        params: {
          page_size: 500,
          page_token: pageToken,
        },
      });
      this.assertFeishuSuccess(response, "list docx blocks");

      const nextBlocks = response.data?.items || [];
      if (blocks.length + nextBlocks.length > baseConfig.LIMITS.FEISHU_MAX_BLOCKS) {
        badRequest(`Feishu document must not contain more than ${baseConfig.LIMITS.FEISHU_MAX_BLOCKS} blocks`);
      }
      blocks.push(...nextBlocks);
      pageToken = response.data?.has_more ? response.data?.page_token : undefined;
      if (pageToken) {
        if (seenPageTokens.has(pageToken)) {
          throw new Error("Feishu returned a repeated pagination token");
        }
        seenPageTokens.add(pageToken);
      }
    } while (pageToken);

    return blocks;
  }

  private async uploadMediaReferences(
    client: any,
    mediaReferences: MediaReference[],
    warnings: string[],
  ): Promise<Map<string, UploadedFeishuAsset>> {
    const uploadedAssets = new Map<string, UploadedFeishuAsset>();

    for (const reference of mediaReferences) {
      try {
        const downloadResponse = await client.drive.v1.media.download({
          path: {
            file_token: reference.token,
          },
        });
        const headers = this.normalizeHeaders(downloadResponse.headers);
        const stream = downloadResponse.getReadableStream() as Readable;
        const contentType = headers["content-type"];
        const fileName = reference.fileName || this.getFileNameFromContentDisposition(headers["content-disposition"]);
        const uploadedAsset = await this.ossAssetService.uploadFeishuAsset({
          feishuToken: reference.token,
          type: reference.type,
          stream,
          fileName,
          contentType,
        });

        uploadedAssets.set(reference.token, uploadedAsset);
      } catch (error) {
        console.error(JSON.stringify({
          level: "error",
          event: "feishu_asset_upload_failed",
          error: this.getErrorMessage(error),
        }));
        warnings.push(`Failed to upload Feishu media ${reference.token}.`);
      }
    }

    return uploadedAssets;
  }

  private assertFeishuSuccess(response: { code?: number; msg?: string }, action: string): void {
    if (typeof response.code === "number" && response.code !== 0) {
      console.error(JSON.stringify({
        level: "error",
        event: "feishu_api_failed",
        action,
        code: response.code,
        message: response.msg,
      }));
      badRequest(`Feishu ${action} failed`);
    }
  }

  private normalizeHeaders(headers: Record<string, unknown> | undefined): Record<string, string> {
    const normalized: Record<string, string> = {};
    Object.entries(headers || {}).forEach(([key, value]) => {
      if (Array.isArray(value)) {
        normalized[key.toLowerCase()] = value.join("; ");
      } else if (typeof value === "string") {
        normalized[key.toLowerCase()] = value;
      } else if (value != null) {
        normalized[key.toLowerCase()] = String(value);
      }
    });
    return normalized;
  }

  private getFileNameFromContentDisposition(contentDisposition: string | undefined): string | undefined {
    if (!contentDisposition) return undefined;

    const encodedMatch = /filename\*=UTF-8''([^;]+)/i.exec(contentDisposition);
    if (encodedMatch?.[1]) {
      try {
        return decodeURIComponent(encodedMatch[1].trim().replace(/^"|"$/g, ""));
      } catch {
        return encodedMatch[1].trim().replace(/^"|"$/g, "");
      }
    }

    const match = /filename="?([^";]+)"?/i.exec(contentDisposition);
    return match?.[1]?.trim();
  }

  private getErrorMessage(error: unknown): string {
    if (error instanceof Error) return error.message;
    return String(error);
  }
}
