export const editorOpenApiSchemas = {
  HealthData: {
    type: "object",
    required: ["status", "version"],
    properties: {
      status: { type: "string", example: "ok" },
      version: { type: "string", example: "1.0.0" },
    },
  },
  PlainTextConvertRequest: {
    type: "object",
    required: ["text"],
    properties: {
      text: {
        type: "string",
        description: "要转换的纯文本；非空行会转换为独立普通段落。",
        example: "第一段纯文本\n第二段纯文本",
      },
      target: {
        type: "string",
        enum: ["portableText", "tiptap", "both"],
        default: "portableText",
      },
    },
  },
  RichTextConvertRequest: {
    type: "object",
    required: ["text"],
    properties: {
      text: {
        type: "string",
        description: "要转换的富文本 HTML 字符串；会转换为编辑器对外 v-model 使用的 Portable Text 风格 JSON。",
        example: "<p>君子坦蕩·小人戚戚。</p>",
      },
      target: {
        type: "string",
        enum: ["portableText", "tiptap", "both"],
        default: "portableText",
      },
    },
  },
  FeishuDocConvertRequest: {
    type: "object",
    required: ["url"],
    properties: {
      url: {
        type: "string",
        description: "飞书 wiki/docx 文档链接，例如 https://xxx.feishu.cn/wiki/xxx 或 https://xxx.feishu.cn/docx/xxx。",
        example: "https://example.feishu.cn/wiki/exampleToken",
      },
      target: {
        type: "string",
        enum: ["portableText"],
        default: "portableText",
        description: "当前接口返回编辑器对外 v-model 使用的 Portable Text 数组。",
      },
      uploadAssets: {
        type: "boolean",
        default: true,
        description: "是否将飞书素材下载后转存到 OSS。生产导入建议保持 true。",
      },
    },
  },
  FeishuDocConvertResult: {
    type: "object",
    required: ["target", "document", "content", "assets", "warnings"],
    properties: {
      target: { type: "string", enum: ["portableText"] },
      document: {
        type: "object",
        properties: {
          title: { type: "string" },
          objType: { type: "string", enum: ["docx"] },
          objToken: { type: "string" },
          sourceType: { type: "string", enum: ["wiki", "docx"] },
          sourceToken: { type: "string" },
          revisionId: { type: "number" },
          spaceId: { type: "string" },
          nodeToken: { type: "string" },
        },
      },
      content: {
        type: "array",
        description: "编辑器对外 v-model 使用的 Portable Text 风格 JSON 数组。",
        items: { type: "object" },
      },
      assets: {
        type: "array",
        items: { $ref: "#/components/schemas/FeishuDocAsset" },
      },
      warnings: {
        type: "array",
        items: { type: "string" },
      },
    },
  },
  FeishuDocAsset: {
    type: "object",
    required: ["feishuToken", "type", "fileName", "ossKey", "url"],
    properties: {
      feishuToken: { type: "string" },
      type: { type: "string", enum: ["image", "file", "inlineFile"] },
      fileName: { type: "string" },
      contentType: { type: "string" },
      ossKey: { type: "string" },
      url: { type: "string" },
    },
  },
  PortableTextResult: {
    type: "object",
    required: ["target", "content"],
    properties: {
      target: { type: "string", enum: ["portableText"] },
      content: {
        type: "array",
        items: { $ref: "#/components/schemas/PortableTextBlock" },
      },
    },
  },
  TiptapResult: {
    type: "object",
    required: ["target", "content"],
    properties: {
      target: { type: "string", enum: ["tiptap"] },
      content: { $ref: "#/components/schemas/TiptapDocument" },
    },
  },
  BothResult: {
    type: "object",
    required: ["target", "portableText", "tiptap"],
    properties: {
      target: { type: "string", enum: ["both"] },
      portableText: {
        type: "array",
        items: { $ref: "#/components/schemas/PortableTextBlock" },
      },
      tiptap: { $ref: "#/components/schemas/TiptapDocument" },
    },
  },
  PortableTextBlock: {
    type: "object",
    required: ["_key", "_type"],
    properties: {
      _key: { type: "string", example: "p6zv8dzu" },
      _type: { type: "string", example: "block" },
      style: { type: "string", enum: ["normal", "h1", "h2", "h3", "h4", "h5", "h6", "blockquote"] },
      listItem: { type: "string", enum: ["bullet", "number"] },
      level: { type: "number" },
      children: {
        type: "array",
        items: { $ref: "#/components/schemas/PortableTextChild" },
      },
      markDefs: { type: "array", items: { type: "object" } },
      styles: { type: "object", additionalProperties: true },
    },
  },
  PortableTextSpan: {
    type: "object",
    required: ["_key", "_type", "text", "marks"],
    properties: {
      _key: { type: "string", example: "ujk91n8o" },
      _type: { type: "string", enum: ["span"] },
      text: { type: "string", example: "第一段纯文本" },
      marks: { type: "array", items: { type: "string" } },
    },
  },
  PortableTextLatexFormula: {
    type: "object",
    required: ["_key", "_type", "latex"],
    properties: {
      _key: { type: "string", example: "formula_ujk91n8o" },
      _type: { type: "string", enum: ["latexFormula"] },
      latex: { type: "string", example: "\\frac{1}{2}" },
      marks: { type: "array", items: { type: "string" } },
      displayMode: { type: "string", enum: ["inline", "block"] },
      subject: { type: "string", enum: ["math", "physics", "chem"] },
      title: { type: "string" },
      source: { type: "string", enum: ["manual", "template", "ocr", "ai", "markdown"] },
      styles: { type: "object", additionalProperties: true },
    },
  },
  PortableTextChild: {
    oneOf: [
      { $ref: "#/components/schemas/PortableTextSpan" },
      { $ref: "#/components/schemas/PortableTextLatexFormula" },
    ],
  },
  TiptapDocument: {
    type: "object",
    required: ["type", "content"],
    properties: {
      type: { type: "string", enum: ["doc"] },
      content: { type: "array", items: { $ref: "#/components/schemas/TiptapNode" } },
    },
  },
  TiptapNode: {
    type: "object",
    required: ["type"],
    properties: {
      type: { type: "string", example: "paragraph" },
      attrs: { type: "object", additionalProperties: true },
      content: { type: "array", items: { type: "object" } },
      marks: { type: "array", items: { type: "object" } },
      text: { type: "string" },
    },
  },
  TiptapParagraph: {
    type: "object",
    required: ["type"],
    properties: {
      type: { type: "string", enum: ["paragraph"] },
      attrs: {
        type: "object",
        properties: { _key: { type: "string", example: "p6zv8dzu" } },
      },
      content: {
        type: "array",
        items: { $ref: "#/components/schemas/TiptapText" },
      },
    },
  },
  TiptapText: {
    type: "object",
    required: ["type", "text"],
    properties: {
      type: { type: "string", enum: ["text"] },
      text: { type: "string", example: "第一段纯文本" },
    },
  },
} as const;
