import type { UploadedFeishuAsset } from "./ossAssetService.js";

type FeishuBlock = Record<string, any>;
type PortableBlock = Record<string, any>;
type PortableMarkDef = Record<string, any>;

interface ConvertOptions {
  assets: Map<string, UploadedFeishuAsset>;
  warnings: string[];
}

interface TextConvertResult {
  children: PortableBlock[];
  markDefs: PortableMarkDef[];
}

const TEXT_BLOCK_KEYS = [
  "page",
  "text",
  "heading1",
  "heading2",
  "heading3",
  "heading4",
  "heading5",
  "heading6",
  "heading7",
  "heading8",
  "heading9",
  "bullet",
  "ordered",
  "code",
  "quote",
  "todo",
] as const;

export class FeishuDocxToPortableTextService {
  convert(blocks: FeishuBlock[], documentId: string, options: ConvertOptions): PortableBlock[] {
    const blockMap = new Map<string, FeishuBlock>();
    blocks.forEach((block) => {
      if (block.block_id) blockMap.set(block.block_id, block);
    });

    const root = blockMap.get(documentId) || blocks.find((block) => block.block_type === 1);
    const rootChildren = root?.children || blocks.filter((block) => !block.parent_id && block.block_id !== root?.block_id).map((block) => block.block_id);

    const content = rootChildren.flatMap((blockId: string) => this.convertBlock(blockMap.get(blockId), blockMap, options));
    return this.removeEmptyTrailingBlocks(content);
  }

  collectMediaReferences(blocks: FeishuBlock[]): Map<string, { token: string; type: "image" | "file" | "inlineFile"; fileName?: string }> {
    const references = new Map<string, { token: string; type: "image" | "file" | "inlineFile"; fileName?: string }>();

    blocks.forEach((block) => {
      const imageToken = block.image?.token;
      if (typeof imageToken === "string" && imageToken) {
        references.set(imageToken, { token: imageToken, type: "image" });
      }

      const fileToken = block.file?.token;
      if (typeof fileToken === "string" && fileToken) {
        references.set(fileToken, {
          token: fileToken,
          type: "file",
          fileName: typeof block.file?.name === "string" ? block.file.name : undefined,
        });
      }

      this.getTextData(block)?.elements?.forEach((element: any) => {
        const inlineFileToken = element.file?.file_token;
        if (typeof inlineFileToken === "string" && inlineFileToken) {
          references.set(inlineFileToken, {
            token: inlineFileToken,
            type: "inlineFile",
          });
        }
      });
    });

    return references;
  }

  private convertBlock(block: FeishuBlock | undefined, blockMap: Map<string, FeishuBlock>, options: ConvertOptions): PortableBlock[] {
    if (!block) return [];

    if (block.image?.token) {
      return [this.convertImageBlock(block, options)];
    }

    if (block.file?.token) {
      return [this.convertFileBlock(block, options)];
    }

    if (block.block_type === 22 || block.divider) {
      return [
        {
          _key: this.createKey("hr", block.block_id),
          _type: "horizontalRule",
        },
      ];
    }

    if (block.table) {
      return [this.convertTableBlock(block, blockMap, options)];
    }

    if (block.grid) {
      return [this.convertGridBlock(block, blockMap, options)];
    }

    if (block.table_cell) {
      return this.convertChildBlocks(block, blockMap, options);
    }

    const textData = this.getTextData(block);
    if (textData) {
      return [this.convertTextBlock(block, textData, options)];
    }

    if (block.children?.length) {
      options.warnings.push(`Unsupported Feishu block ${block.block_id || ""} type ${block.block_type}; converted its children.`);
      return this.convertChildBlocks(block, blockMap, options);
    }

    options.warnings.push(`Unsupported Feishu block ${block.block_id || ""} type ${block.block_type}; skipped.`);
    return [];
  }

  private convertChildBlocks(block: FeishuBlock, blockMap: Map<string, FeishuBlock>, options: ConvertOptions): PortableBlock[] {
    return (block.children || []).flatMap((childId: string) => this.convertBlock(blockMap.get(childId), blockMap, options));
  }

  private convertTextBlock(block: FeishuBlock, textData: any, options: ConvertOptions): PortableBlock {
    const { children, markDefs } = this.convertTextElements(textData.elements || [], options);
    const styles = this.convertTextStyle(textData.style);
    const portableBlock: PortableBlock = {
      _key: this.createKey("b", block.block_id),
      _type: "block",
      style: this.getPortableTextStyle(block),
      children: children.length ? children : [this.createSpan("")],
      markDefs,
    };

    if (block.bullet) {
      portableBlock.listItem = "bullet";
      portableBlock.level = 1;
    }

    if (block.ordered) {
      portableBlock.listItem = "number";
      portableBlock.level = 1;
    }

    if (Object.keys(styles).length) {
      portableBlock.styles = styles;
    }

    return portableBlock;
  }

  private convertTextElements(elements: any[], options: ConvertOptions): TextConvertResult {
    const children: PortableBlock[] = [];
    const markDefs: PortableMarkDef[] = [];

    elements.forEach((element) => {
      if (element.text_run) {
        const { marks, markDef } = this.convertTextElementStyle(element.text_run.text_element_style);
        if (markDef) markDefs.push(markDef);
        children.push(this.createSpan(element.text_run.content || "", marks));
        return;
      }

      if (element.equation) {
        children.push({
          _key: this.createKey("formula"),
          _type: "latexFormula",
          latex: element.equation.content || "",
          marks: this.convertSimpleMarks(element.equation.text_element_style),
          displayMode: "inline",
          source: "manual",
        });
        return;
      }

      if (element.mention_doc) {
        const title = element.mention_doc.title || element.mention_doc.url || element.mention_doc.token || "文档";
        const url = this.decodeUrl(element.mention_doc.url || "");
        children.push(this.createLinkedSpan(title, url, markDefs));
        return;
      }

      if (element.mention_user) {
        children.push(this.createSpan(`@${element.mention_user.user_id || ""}`, this.convertSimpleMarks(element.mention_user.text_element_style)));
        return;
      }

      if (element.file?.file_token) {
        const token = element.file.file_token;
        const asset = options.assets.get(token);
        if (asset) {
          children.push(this.createLinkedSpan(`附件：${asset.fileName}`, asset.url, markDefs));
        } else {
          children.push(this.createSpan(`附件：${token}`));
          options.warnings.push(`Inline file ${token} was not uploaded to OSS.`);
        }
        return;
      }

      if (element.link_preview?.url) {
        children.push(this.createLinkedSpan(element.link_preview.title || element.link_preview.url, element.link_preview.url, markDefs));
      }
    });

    return { children, markDefs };
  }

  private convertTextElementStyle(style: any): { marks: string[]; markDef: PortableMarkDef | null } {
    const marks = this.convertSimpleMarks(style);
    if (style?.link?.url) {
      const key = this.createKey("link");
      marks.push(key);
      return {
        marks,
        markDef: {
          _key: key,
          _type: "link",
          href: this.decodeUrl(style.link.url),
        },
      };
    }

    return { marks, markDef: null };
  }

  private convertSimpleMarks(style: any): string[] {
    const marks: string[] = [];
    if (style?.bold) marks.push("strong");
    if (style?.italic) marks.push("em");
    if (style?.underline) marks.push("underline");
    if (style?.strikethrough) marks.push("strike");
    if (style?.inline_code) marks.push("code");
    return marks;
  }

  private convertImageBlock(block: FeishuBlock, options: ConvertOptions): PortableBlock {
    const token = block.image.token;
    const asset = options.assets.get(token);

    if (!asset) {
      options.warnings.push(`Image ${token} was not uploaded to OSS.`);
      return this.createPlainTextBlock(`图片：${token}`);
    }

    const styles: Record<string, unknown> = {
      display: "block",
      alignment: this.convertAlign(block.image.align) || "center",
    };

    if (block.image.width) styles.width = block.image.width;
    if (block.image.height) styles.height = block.image.height;

    return {
      _key: this.createKey("img", block.block_id || token),
      _type: "image",
      src: asset.url,
      asset: {
        _type: "reference",
        _ref: `feishu-media:${token}`,
      },
      caption: "",
      display: "block",
      alignment: styles.alignment,
      width: block.image.width || "auto",
      height: block.image.height || "auto",
      styles,
    };
  }

  private convertFileBlock(block: FeishuBlock, options: ConvertOptions): PortableBlock {
    const token = block.file.token;
    const asset = options.assets.get(token);

    if (!asset) {
      options.warnings.push(`File ${token} was not uploaded to OSS.`);
      return this.createPlainTextBlock(`附件：${block.file.name || token}`);
    }

    const markKey = this.createKey("link");
    return {
      _key: this.createKey("file", block.block_id || token),
      _type: "block",
      style: "normal",
      children: [
        {
          _key: this.createKey("span"),
          _type: "span",
          text: `附件：${asset.fileName}`,
          marks: [markKey],
        },
      ],
      markDefs: [
        {
          _key: markKey,
          _type: "link",
          href: asset.url,
        },
      ],
    };
  }

  private convertTableBlock(block: FeishuBlock, blockMap: Map<string, FeishuBlock>, options: ConvertOptions): PortableBlock {
    const rowSize = block.table?.property?.row_size || 0;
    const columnSize = block.table?.property?.column_size || 0;
    const cellIds: string[] = block.table?.cells || block.children || [];
    const rows: PortableBlock[] = [];

    if (rowSize > 0 && columnSize > 0) {
      for (let rowIndex = 0; rowIndex < rowSize; rowIndex += 1) {
        rows.push(this.createTableRow(rowIndex, columnSize, cellIds, blockMap, options));
      }
    } else if (cellIds.length) {
      rows.push(this.createTableRow(0, cellIds.length, cellIds, blockMap, options));
    }

    return {
      _key: this.createKey("table", block.block_id),
      _type: "table",
      rows,
    };
  }

  private createTableRow(
    rowIndex: number,
    columnSize: number,
    cellIds: string[],
    blockMap: Map<string, FeishuBlock>,
    options: ConvertOptions,
  ): PortableBlock {
    const cells = Array.from({ length: columnSize }, (_, columnIndex) => {
      const cellId = cellIds[rowIndex * columnSize + columnIndex];
      const cellBlock = blockMap.get(cellId);
      return {
        _key: this.createKey("cell", cellId || `${rowIndex}_${columnIndex}`),
        _type: "tableCell",
        type: "cell",
        colspan: 1,
        rowspan: 1,
        content: cellBlock ? this.convertChildBlocks(cellBlock, blockMap, options) : [],
      };
    });

    return {
      _key: this.createKey("row", String(rowIndex)),
      _type: "tableRow",
      cells,
    };
  }

  private convertGridBlock(block: FeishuBlock, blockMap: Map<string, FeishuBlock>, options: ConvertOptions): PortableBlock {
    const columns = (block.children || []).map((childId: string) => {
      const columnBlock = blockMap.get(childId);
      return {
        _key: this.createKey("col", childId),
        _type: "column",
        children: columnBlock ? this.convertChildBlocks(columnBlock, blockMap, options) : [],
      };
    });

    return {
      _key: this.createKey("cols", block.block_id),
      _type: "columns",
      columns,
      styles: {
        layout: columns.length ? columns.map(() => Math.floor(100 / columns.length)) : [50, 50],
      },
    };
  }

  private getTextData(block: FeishuBlock): any | null {
    for (const key of TEXT_BLOCK_KEYS) {
      if (block[key]) return block[key];
    }

    return null;
  }

  private getPortableTextStyle(block: FeishuBlock): string {
    if (block.heading1) return "h1";
    if (block.heading2) return "h2";
    if (block.heading3) return "h3";
    if (block.heading4) return "h4";
    if (block.heading5) return "h5";
    if (block.heading6 || block.heading7 || block.heading8 || block.heading9) return "h6";
    if (block.quote) return "blockquote";
    return "normal";
  }

  private convertTextStyle(style: any): Record<string, unknown> {
    const styles: Record<string, unknown> = {};
    const textAlign = this.convertAlign(style?.align);
    if (textAlign) styles.textAlign = textAlign;
    return styles;
  }

  private convertAlign(align: unknown): "left" | "center" | "right" | undefined {
    if (align === 2) return "center";
    if (align === 3) return "right";
    if (align === 1) return "left";
    return undefined;
  }

  private createLinkedSpan(text: string, href: string, markDefs: PortableMarkDef[]): PortableBlock {
    if (!href) return this.createSpan(text);

    const markKey = this.createKey("link");
    markDefs.push({
      _key: markKey,
      _type: "link",
      href,
    });

    return this.createSpan(text, [markKey]);
  }

  private createPlainTextBlock(text: string): PortableBlock {
    return {
      _key: this.createKey("b"),
      _type: "block",
      style: "normal",
      children: [this.createSpan(text)],
      markDefs: [],
    };
  }

  private createSpan(text: string, marks: string[] = []): PortableBlock {
    return {
      _key: this.createKey("s"),
      _type: "span",
      text,
      marks,
    };
  }

  private removeEmptyTrailingBlocks(content: PortableBlock[]): PortableBlock[] {
    let end = content.length;
    while (end > 0) {
      const block = content[end - 1];
      const isEmptyTextBlock =
        block?._type === "block" &&
        (block.children || []).every((child: any) => child._type === "span" && !child.text);
      if (!isEmptyTextBlock) break;
      end -= 1;
    }

    return content.slice(0, end);
  }

  private decodeUrl(value: string): string {
    try {
      return decodeURIComponent(value);
    } catch {
      return value;
    }
  }

  private createKey(prefix: string, seed?: string): string {
    const normalizedSeed = seed?.replace(/[^\w-]/g, "").slice(-32);
    if (normalizedSeed) return `${prefix}_${normalizedSeed}`;
    return `${prefix}_${Math.random().toString(36).slice(2, 10)}`;
  }
}
