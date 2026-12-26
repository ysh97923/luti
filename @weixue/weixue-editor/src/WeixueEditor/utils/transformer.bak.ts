import type { JSONContent } from "@tiptap/core";
import {
  PortableTextContent,
  PortableTextTextBlock,
  PortableTextChild,
  PortableTextMarkDef,
  PortableTextBlockStyle,
} from "./types";

// --- 基础映射配置 ---
const STYLE_TO_NODE_TYPE: Record<PortableTextBlockStyle, string> = {
  normal: "paragraph",
  h1: "heading",
  h2: "heading",
  h3: "heading",
  h4: "heading",
  h5: "heading",
  h6: "heading",
  blockquote: "blockquote",
};

const MARK_TO_DECORATOR: Record<string, string> = {
  bold: "strong",
  italic: "em",
  underline: "underline",
  strike: "strike",
  code: "code",
};

const DECORATOR_TO_MARK: Record<string, string> = Object.entries(
  MARK_TO_DECORATOR,
).reduce((acc, [key, value]) => ({ ...acc, [value]: key }), {});

function generateKey(): string {
  return Math.random().toString(36).substring(2, 10);
}

// =============================================================================
// 1. 数据回显 (Portable Text -> Tiptap)
// =============================================================================
export function portableTextToTiptap(
  content: PortableTextContent,
): JSONContent {
  if (!Array.isArray(content) || content.length === 0) {
    return { type: "doc", content: [{ type: "paragraph" }] };
  }
  const doc: JSONContent = { type: "doc", content: [] };

  for (const block of content) {
    if (block._type === "image" || block._type === "mainImage") {
      doc.content!.push({
        type: "image",
        attrs: {
          ...block,
          display: "block", // 顶级节点强制为块状显示
          status: "success", // 后端加载的数据默认为成功状态
        },
      });
    } else if (block._type === "block") {
      doc.content!.push(
        convertTextBlockToTiptap(block as PortableTextTextBlock),
      );
    } else {
      // 【兜底处理 - 异常块级节点回显】
      // 处理非标准格式数据（如 BlockNote 等其他编辑器格式）
      const textParts: string[] = [];

      // 尝试从 content 字段提取文本（BlockNote 格式）
      if ((block as any).content && Array.isArray((block as any).content)) {
        for (const item of (block as any).content) {
          if (item.text) textParts.push(item.text);
        }
      }

      // 尝试从 children 字段提取文本（标准格式）
      if ((block as any).children && Array.isArray((block as any).children)) {
        for (const item of (block as any).children) {
          if (item.text) textParts.push(item.text);
        }
      }

      if (textParts.length > 0) {
        // 有文本内容，创建段落显示（用空格连接）
        doc.content!.push({
          type: "paragraph",
          attrs: { _key: block._key || (block as any).id || generateKey() },
          content: [{ type: "text", text: textParts.join(" ") }],
        });
      } else {
        // 完全无法识别的格式，保留原始结构
        doc.content!.push({
          type: block._type || "paragraph",
          attrs: { ...block, status: "success" },
        });
      }
    }
  }
  return doc;
}

function convertTextBlockToTiptap(block: PortableTextTextBlock): JSONContent {
  const nodeType = STYLE_TO_NODE_TYPE[block.style] || "paragraph";
  const content = convertChildrenToTiptap(block.children, block.markDefs);

  const node: JSONContent = {
    type: nodeType,
    attrs: { _key: block._key },
    content: content,
  };

  if (nodeType === "heading") {
    node.attrs!.level = parseInt(block.style.replace("h", ""), 10);
  }
  return node;
}

function convertChildrenToTiptap(
  children: any[],
  markDefs: any[],
): JSONContent[] {
  if (!children) return [];
  const markDefMap = new Map(markDefs?.map((m) => [m._key, m]) || []);

  return children.map((child) => {
    if (child._type === "span") {
      // 过滤空文本节点，Tiptap 不允许空文本节点
      if (!child.text || child.text.trim() === "") {
        return null as any;
      }

      const textNode: JSONContent = { type: "text", text: child.text };
      if (child.marks?.length) {
        textNode.marks = child.marks
          .map((m) => {
            if (DECORATOR_TO_MARK[m]) return { type: DECORATOR_TO_MARK[m] };
            const def = markDefMap.get(m);
            // 【特殊标记处理 - 高亮回显】
            if (def?._type === "questionHighlight")
              return { type: "questionHighlight", attrs: { id: def._key } };
            return null;
          })
          .filter(Boolean);
      }
      return textNode;
    }

    /**
     * 【图片特殊处理 - 加载还原】
     * 识别后端的不同图片类型，并统一映射回具有显示属性的 Tiptap image 节点
     */
    if (child._type === "inlineImage" || child._type === "image") {
      return {
        type: "image",
        attrs: {
          ...child,
          // 如果后端没存 display，则根据 _type 推断
          display:
            child.display ||
            (child._type === "inlineImage" ? "inline" : "block"),
          status: "success",
        },
      };
    }

    // 【教育标记处理 - 填空/锚点回显】
    const attrs: any = { status: "success" };

    // 根据不同的节点类型，提取对应的属性
    if (child._type === "blank") {
      attrs.id = child.id;
      attrs.mark = child.mark;
      attrs.original = child.original;
    } else if (child._type === "insertSquare") {
      attrs.id = child.id;
    } else if (child._type === "paragraphMarker") {
      attrs.id = child.id;
    }

    const result = { type: child._type, attrs };
    return result;
  }).filter(Boolean);
}

// =============================================================================
// 2. 数据保存 (Tiptap -> Portable Text)
// =============================================================================
export function tiptapToPortableText(doc: JSONContent): PortableTextContent {
  if (!doc.content) return [];
  return doc.content
    .map((node) => convertTiptapNodeToPortableText(node))
    .filter(Boolean);
}

function convertTiptapNodeToPortableText(node: JSONContent): any {
  /**
   * 【图片特殊处理 - 顶级保存】
   * 如果图片显式声明为 display: block，将其作为顶级对象存储
   */
  if (node.type === "image" && node.attrs?.display === "block") {
    if (node.attrs.status !== "success") return null; // 状态清洗：未上传成功的不入库
    return {
      _key: node.attrs._key || generateKey(),
      _type: "image",
      asset: node.attrs.asset, // 阿里云 OSS 引用
      src: node.attrs.src,
      alignment: node.attrs.alignment,
      caption: node.attrs.caption,
    };
  }

  if (["paragraph", "heading", "blockquote"].includes(node.type!)) {
    const { children, markDefs } = convertTiptapContentToChildren(
      node.content || [],
    );
    let style =
      node.type === "heading"
        ? `h${node.attrs?.level || 1}`
        : node.type === "blockquote"
          ? "blockquote"
          : "normal";
    return {
      _key: node.attrs?._key || generateKey(),
      _type: "block",
      style,
      children,
      markDefs,
    };
  }

  /**
   * 【兜底处理 - 未知块级节点内容保全】
   * 如果遇到不认识的块级标签，但内部有文字，通过 convertTiptapContentToChildren 递归提取文字
   */
  if (node.content) {
    const { children } = convertTiptapContentToChildren(node.content);
    return {
      _key: generateKey(),
      _type: "block",
      style: "normal",
      children,
      markDefs: [],
    };
  }
  return null;
}

function convertTiptapContentToChildren(content: JSONContent[]): {
  children: any[];
  markDefs: any[];
} {
  const children: any[] = [];
  const markDefs: any[] = [];
  const markDefMap = new Map();

  for (const node of content) {
    if (node.type === "text") {
      const span: any = {
        _key: generateKey(),
        _type: "span",
        text: node.text || "",
        marks: [],
      };
      if (node.marks) {
        node.marks.forEach((mark) => {
          if (MARK_TO_DECORATOR[mark.type])
            span.marks.push(MARK_TO_DECORATOR[mark.type]);
          else if (mark.type === "questionHighlight") {
            const id = mark.attrs?.id || generateKey();
            if (!markDefMap.has(id)) {
              markDefMap.set(id, id);
              markDefs.push({ _key: id, _type: "questionHighlight" });
            }
            span.marks.push(id);
          }
        });
      }
      children.push(span);
    } else if (node.type === "image") {
      /**
       * 【图片特殊处理 - 行内/段落内保存】
       * 无论 Tiptap 定义是 inline 还是 block，只要在段落内，统一根据 display 属性映射后端类型
       */
      /**
       * 【图片特殊处理 - 导出分流】
       * 只要在段落内，就根据 display 属性决定后端存储的 _type
       */
      if (node.attrs?.status === "success") {
        const isInline = node.attrs.display === "inline";
        children.push({
          _key: generateKey(),
          _type: isInline ? "inlineImage" : "image", // 对应后端 schema
          src: node.attrs.src,
          asset: node.attrs.asset, // 阿里云 OSS 引用
          display: node.attrs.display,
          alignment: node.attrs.alignment,
          caption: node.attrs.caption,
        });
      }
    } else if (node.type === "blank") {
      /**
       * 【特殊处理 - Blank 标记】
       * 手动提取业务属性，确保 V2.0 字母级切片数据（mark 数组）不被 UI 状态污染
       */
      children.push({
        _key: node.attrs?._key || generateKey(),
        _type: "blank",
        id: node.attrs?.id,
        mark: node.attrs?.mark || [], // 🚀 关键：切片数据
        original: node.attrs?.original,
      });
    } else if (
      node.type === "insertSquare" ||
      node.type === "paragraphMarker"
    ) {
      children.push({
        _key: node.attrs?._key || generateKey(),
        _type: node.type,
        id: node.attrs?.id,
      });
    } else if (node.content) {
      /**
       * 【兜底处理 - 未知内联节点内容保全】
       * 遇到不认识的内联节点（如粘贴过来的未知 HTML），递归提取其内部 children 文本
       */
      const { children: innerChildren } = convertTiptapContentToChildren(
        node.content,
      );
      children.push(...innerChildren);
    }
  }

  if (children.length === 0)
    children.push({ _key: generateKey(), _type: "span", text: "" });
  return { children, markDefs };
}
