import type { Context } from "koa";
import { Controller, Get, Post } from "../decorators/route.js";
import type {
  FeishuDocConvertBody,
  PlainTextConvertBody,
  RichTextConvertBody,
} from "../dto/editor.dto.js";
import { FeishuDocImportService } from "../services/feishuDocImportService.js";
import { PlainTextConverterService } from "../services/plainTextConverterService.js";
import { RichTextConverterService } from "../services/richTextConverterService.js";
import baseConfig from "../config/base-config.js";
import { badRequest } from "../utils/http/httpError.js";

function getRequestBody<T>(ctx: Context): T {
  return ((ctx.request as unknown as { body?: T }).body || {}) as T;
}

@Controller("/api/editor")
export class EditorController {
  private readonly plainTextConverterService = new PlainTextConverterService();
  private readonly richTextConverterService = new RichTextConverterService();
  private readonly feishuDocImportService = new FeishuDocImportService();

  @Get("/health")
  health() {
    return {
      status: "ok",
      version: baseConfig.APP_VERSION,
    };
  }

  @Post("/convert/plain-text")
  convertPlainText(ctx: Context) {
    const body = getRequestBody<PlainTextConvertBody>(ctx);

    if (typeof body.text !== "string") {
      badRequest("text must be a string");
    }

    if (Array.from(body.text).length > baseConfig.LIMITS.CONVERSION_MAX_CHARACTERS) {
      badRequest(`text must not exceed ${baseConfig.LIMITS.CONVERSION_MAX_CHARACTERS} characters`);
    }

    if (body.target && !["portableText", "tiptap", "both"].includes(body.target)) {
      badRequest("target must be portableText, tiptap or both");
    }

    return this.plainTextConverterService.convertPlainTextToEditorJson(body.text, {
      target: body.target,
    });
  }

  @Post("/convert/rich-text")
  convertRichText(ctx: Context) {
    const body = getRequestBody<RichTextConvertBody>(ctx);

    if (typeof body.text !== "string") {
      badRequest("text must be a string");
    }

    if (Array.from(body.text).length > baseConfig.LIMITS.CONVERSION_MAX_CHARACTERS) {
      badRequest(`text must not exceed ${baseConfig.LIMITS.CONVERSION_MAX_CHARACTERS} characters`);
    }

    if (body.target && !["portableText", "tiptap", "both"].includes(body.target)) {
      badRequest("target must be portableText, tiptap or both");
    }

    return this.richTextConverterService.convertRichTextToEditorJson(body.text, {
      target: body.target,
    });
  }

  @Post("/convert/feishu-doc")
  async convertFeishuDoc(ctx: Context) {
    const body = getRequestBody<FeishuDocConvertBody>(ctx);

    if (body.target && body.target !== "portableText") {
      badRequest("target only supports portableText");
    }

    if (body.uploadAssets !== undefined && typeof body.uploadAssets !== "boolean") {
      badRequest("uploadAssets must be a boolean");
    }

    return this.feishuDocImportService.importFeishuDoc(body);
  }
}
