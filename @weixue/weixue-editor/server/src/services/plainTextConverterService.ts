import type {
  EditorJsonTarget,
  PlainTextConvertOptions,
  PlainTextConvertResult,
  PortableTextContent,
  PortableTextTextBlock,
  TiptapDocument,
  TiptapParagraphNode,
} from "../dto/editor.dto.js";

export class PlainTextConverterService {
  convertPlainTextToEditorJson(input: string, options: PlainTextConvertOptions = {}): PlainTextConvertResult {
    const target = this.normalizeTarget(options.target);
    const portableText = this.plainTextToPortableText(input);

    if (target === "tiptap") {
      return {
        target,
        content: this.portableTextToTiptap(portableText),
      };
    }

    if (target === "both") {
      return {
        target,
        portableText,
        tiptap: this.portableTextToTiptap(portableText),
      };
    }

    return {
      target,
      content: portableText,
    };
  }

  plainTextToPortableText(input: string): PortableTextContent {
    const lines = this.splitPlainTextLines(input);
    if (!lines.length) return [];

    return lines.map<PortableTextTextBlock>((line) => ({
      _key: this.createKey(),
      _type: "block",
      style: "normal",
      children: [
        {
          _key: this.createKey(),
          _type: "span",
          text: line,
          marks: [],
        },
      ],
      markDefs: [],
    }));
  }

  portableTextToTiptap(content: PortableTextContent): TiptapDocument {
    if (!content.length) {
      return {
        type: "doc",
        content: [{ type: "paragraph" }],
      };
    }

    return {
      type: "doc",
      content: content.map<TiptapParagraphNode>((block) => {
        const textBlock = block as PortableTextTextBlock;
        const text = textBlock.children
          .map((child) => (child._type === "span" ? child.text : child.latex || child.title || ""))
          .join("");
        return {
          type: "paragraph",
          attrs: {
            _key: textBlock._key,
          },
          ...(text ? { content: [{ type: "text", text }] } : {}),
        };
      }),
    };
  }

  private createKey(): string {
    return Math.random().toString(36).slice(2, 10);
  }

  private normalizeText(input: string): string {
    return input.replace(/^\uFEFF/, "").replace(/\r\n?/g, "\n");
  }

  private normalizeTarget(target: unknown): EditorJsonTarget {
    if (target === "tiptap" || target === "both") return target;
    return "portableText";
  }

  private splitPlainTextLines(input: string): string[] {
    return this.normalizeText(input)
      .split("\n")
      .filter((line) => line.trim().length > 0);
  }
}
