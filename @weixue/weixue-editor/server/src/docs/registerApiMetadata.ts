import {
  ApiBadRequestResponse,
  ApiBody,
  ApiOkResponse,
  ApiOperation,
  ApiSchemas,
  ApiTags,
} from "../decorators/api.js";
import { EditorController } from "../controllers/editorController.js";
import { FormulaController } from "../controllers/formulaController.js";
import { editorOpenApiSchemas } from "./editorOpenApiSchemas.js";

let registered = false;

export function registerApiMetadata(): void {
  if (registered) return;
  registered = true;

  ApiTags({ name: "编辑器Editor", description: "编辑器数据转换接口" })(EditorController);
  ApiSchemas(editorOpenApiSchemas)(EditorController);
  ApiTags({ name: "公式Formula", description: "LaTeX 公式图片接口" })(FormulaController);

  decorate(EditorController, "health", [
    ApiOperation({ summary: "健康检查" }),
    ApiOkResponse({
      description: "服务正常",
      dataSchema: { $ref: "#/components/schemas/HealthData" },
    }),
  ]);

  const conversionResultSchema = {
    oneOf: [
      { $ref: "#/components/schemas/PortableTextResult" },
      { $ref: "#/components/schemas/TiptapResult" },
      { $ref: "#/components/schemas/BothResult" },
    ],
  };

  decorate(EditorController, "convertPlainText", [
    ApiOperation({
      summary: "纯文本转编辑器 JSON",
      description: "默认返回 Portable Text；target=tiptap 或 both 时返回对应结构。",
    }),
    ApiBody({
      schema: { $ref: "#/components/schemas/PlainTextConvertRequest" },
      examples: {
        portableText: { summary: "默认 Portable Text", value: { text: "第一段纯文本\n第二段纯文本" } },
        both: { summary: "同时返回两种结构", value: { text: "第一段纯文本\n第二段纯文本", target: "both" } },
      },
    }),
    ApiOkResponse({ description: "转换成功", dataSchema: conversionResultSchema }),
    ApiBadRequestResponse(),
  ]);

  decorate(EditorController, "convertRichText", [
    ApiOperation({
      summary: "富文本 HTML 转编辑器 JSON",
      description: "将富文本 HTML 转换为 Portable Text、Tiptap 或两者。",
    }),
    ApiBody({
      schema: { $ref: "#/components/schemas/RichTextConvertRequest" },
      examples: {
        portableText: { summary: "默认 Portable Text", value: { text: "<p>君子坦蕩·小人戚戚。</p>", target: "portableText" } },
        both: { summary: "同时返回两种结构", value: { text: "<p><strong>君子</strong>坦蕩·小人戚戚。</p>", target: "both" } },
      },
    }),
    ApiOkResponse({ description: "转换成功", dataSchema: conversionResultSchema }),
    ApiBadRequestResponse(),
  ]);

  decorate(EditorController, "convertFeishuDoc", [
    ApiOperation({
      summary: "飞书文档转编辑器 JSON",
      description: "读取飞书 wiki/docx 文档并将内容转换为 Portable Text，可把素材转存到 OSS。",
    }),
    ApiBody({
      schema: { $ref: "#/components/schemas/FeishuDocConvertRequest" },
      examples: {
        wiki: {
          summary: "Wiki 文档导入",
          value: { url: "https://example.feishu.cn/wiki/exampleToken", target: "portableText", uploadAssets: true },
        },
      },
    }),
    ApiOkResponse({
      description: "转换成功",
      dataSchema: { $ref: "#/components/schemas/FeishuDocConvertResult" },
    }),
    ApiBadRequestResponse(),
  ]);

  decorate(FormulaController, "formulaToSvg", [
    ApiOperation({
      summary: "LaTeX 公式转 SVG",
      description: "通过 formula 查询参数传入公式，例如 /formulaToSvg?formula=1-sin%5E2(x)。支持本机内存/磁盘缓存及相同公式并发合并，X-Formula-Cache 表示缓存来源。默认每 IP 每分钟最多 6000 次访问、1200 次新公式生成；超限返回 429，生成队列满返回 503，携带 Retry-After。",
    }),
    ApiOkResponse({
      description: "转换成功，直接返回 SVG 图片",
      mediaType: "image/svg+xml",
      schema: { type: "string" },
    }),
    ApiBadRequestResponse(),
  ]);
}

function decorate(
  ControllerClass: new () => object,
  propertyKey: string,
  decorators: MethodDecorator[],
): void {
  const descriptor = Object.getOwnPropertyDescriptor(ControllerClass.prototype, propertyKey);
  if (!descriptor) throw new Error(`Missing controller method ${ControllerClass.name}.${propertyKey}`);
  decorators.forEach((decorator) => decorator(ControllerClass.prototype, propertyKey, descriptor));
}
