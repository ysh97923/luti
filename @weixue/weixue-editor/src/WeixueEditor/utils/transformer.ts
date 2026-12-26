import type { JSONContent } from "@tiptap/core";
import { normalizeParagraphNumber, normalizeParagraphNumberAppearance } from './paragraphNumber';
import type { PluginHost } from "../plugin/PluginHost";
import { createPluginHostSync, PluginHostError } from "../plugin/PluginHost";
import { createCorePlugin } from "../plugin/corePlugin";
import type {
  PortableContentLocation,
  ToPortableTextContext,
  ToTiptapContext,
  WeixueEditorPluginInput,
} from "../plugin/types";
import {
  PortableTextContent,
  PortableTextTextBlock,
  PortableTextChild,
  PortableTextMarkDef,
  PortableTextBlockStyle,
} from "./types";
import {
  normalizePortableTextContent,
  type PortableTextContentInput,
} from "./portableTextContent";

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

export interface PortableTextTransformOptions {
  plugins?: readonly WeixueEditorPluginInput[];
  host?: PluginHost;
}

function resolveTransformHost(options: PortableTextTransformOptions = {}): PluginHost {
  return options.host || createPluginHostSync([createCorePlugin(), ...(options.plugins || [])]);
}

function createTransformError(
  host: PluginHost,
  pluginId: string,
  code: string,
  message: string,
  cause?: unknown,
): PluginHostError {
  const pluginError = { pluginId, phase: "transform" as const, code, fatal: true, message, cause };
  host.report(pluginError);
  return new PluginHostError(pluginError);
}

function rethrowTransformError(
  host: PluginHost,
  pluginId: string,
  code: string,
  message: string,
  cause: unknown,
): never {
  if (cause instanceof PluginHostError) throw cause;
  throw createTransformError(host, pluginId, code, message, cause);
}

function invokeToTiptap(
  host: PluginHost,
  strategy: ReturnType<PluginHost["getTransformerForPortable"]>,
  value: any,
  context: ToTiptapContext,
) {
  try {
    return strategy!.toTiptap(value, context);
  } catch (cause) {
    rethrowTransformError(
      host,
      strategy!.pluginId || "<unknown>",
      "TO_TIPTAP_FAILED",
      `无法把 ${value?._type || strategy!.portableType} 转换为 Tiptap`,
      cause,
    );
  }
}

function invokeToPortableText(
  host: PluginHost,
  strategy: ReturnType<PluginHost["getTransformerForTiptap"]>,
  node: JSONContent,
  context: ToPortableTextContext,
) {
  try {
    return strategy!.toPortableText(node, context);
  } catch (cause) {
    rethrowTransformError(
      host,
      strategy!.pluginId || "<unknown>",
      "TO_PORTABLE_TEXT_FAILED",
      `无法把 ${node.type || strategy!.tiptapType} 转换为 Portable Text（${strategy!.portableType}）`,
      cause,
    );
  }
}

function cloneUnsupportedPortableValue(value: any, host: PluginHost, portableType: string): any {
  const seen = new WeakSet<object>();
  const validate = (entry: any): void => {
    if (entry === null || typeof entry === "string" || typeof entry === "boolean") return;
    if (typeof entry === "number" && Number.isFinite(entry)) return;
    if (Array.isArray(entry)) {
      entry.forEach(validate);
      return;
    }
    if (entry && Object.getPrototypeOf(entry) === Object.prototype) {
      if (seen.has(entry)) {
        throw createTransformError(host, "weixue.core", "UNSAFE_UNSUPPORTED_CONTENT", `未知内容 ${portableType} 包含循环引用，无法安全保全`);
      }
      seen.add(entry);
      Object.entries(entry).forEach(([key, child]) => {
        if (child === undefined || ["function", "symbol", "bigint"].includes(typeof child)) {
          throw createTransformError(host, "weixue.core", "UNSAFE_UNSUPPORTED_CONTENT", `未知内容 ${portableType} 的字段 ${key} 不是可持久化 JSON`);
        }
        validate(child);
      });
      seen.delete(entry);
      return;
    }
    throw createTransformError(host, "weixue.core", "UNSAFE_UNSUPPORTED_CONTENT", `未知内容 ${portableType} 不是可持久化 JSON`);
  };

  validate(value);
  return JSON.parse(JSON.stringify(value));
}

function createToTiptapContext(host: PluginHost): ToTiptapContext {
  const context: ToTiptapContext = {
    hasNodeType: name => host.hasNodeType(name),
    getPluginApi: <T>(pluginId: string) => host.getPluginApi<T>(pluginId),
    createKey: generateKey,
    fail: (pluginId, code, message, cause) => {
      throw createTransformError(host, pluginId, code, message, cause);
    },
    convert: (value, location = "unknown") => convertPortableValueToTiptap(value, location, host, context),
    convertChildren: (values, location = "inline") => (values || [])
      .flatMap((value) => {
        const converted = convertPortableValueToTiptap(value, location, host, context);
        return Array.isArray(converted) ? converted : converted ? [converted] : [];
      }),
  };
  return context;
}

function createToPortableTextContext(host: PluginHost): ToPortableTextContext {
  const context: ToPortableTextContext = {
    getPluginApi: <T>(pluginId: string) => host.getPluginApi<T>(pluginId),
    createKey: generateKey,
    fail: (pluginId, code, message, cause) => {
      throw createTransformError(host, pluginId, code, message, cause);
    },
    convert: (node, location = "unknown") => convertTiptapValueToPortableText(node, location, host, context),
    convertChildren: (nodes, location = "inline") => (nodes || [])
      .flatMap((node) => {
        const converted = convertTiptapValueToPortableText(node, location, host, context);
        return Array.isArray(converted) ? converted : converted ? [converted] : [];
      }),
  };
  return context;
}

function applyPluginMigrations(content: any, host: PluginHost): any {
  const visit = (value: any): any => {
    if (Array.isArray(value)) return value.map(visit);
    if (!value || typeof value !== "object") return value;

    let migrated: any = Object.fromEntries(
      Object.entries(value).map(([key, child]) => [key, visit(child)]),
    );
    host.migrations.forEach((migrations, pluginId) => {
      const pluginTypes = host.portableTypesByPlugin.get(pluginId) || new Set<string>();
      for (const migration of migrations) {
        const targetType = migration.portableType;
        if (targetType ? migrated._type !== targetType : !pluginTypes.has(migrated._type)) continue;
        const versionField = migration.versionField || "_version";
        const version = Number(migrated[versionField] ?? 0);
        if (version !== migration.fromVersion) continue;
        try {
          const result = migration.migrate(migrated, {
            pluginId,
            getPluginApi: <T>(id: string) => host.getPluginApi<T>(id),
          });
          if (!result || typeof result !== "object") {
            throw new Error("migration 必须返回对象");
          }
          migrated = { ...(result as any), [versionField]: migration.toVersion };
        } catch (cause) {
          throw createTransformError(host, pluginId, "PLUGIN_MIGRATION_FAILED", `插件 ${pluginId} 数据迁移失败：${migrated._type || "unknown"} ${migration.fromVersion}→${migration.toVersion}`, cause);
        }
      }
    });
    return migrated;
  };

  return visit(content);
}

// =============================================================================
// 1. 数据回显 (Portable Text -> Tiptap)
// =============================================================================

/**
 * 主转换函数：将后端存储的数组还原为编辑器 JSON
 */
export function portableTextToTiptap(
  content: PortableTextContentInput,
  options: PortableTextTransformOptions = {},
): JSONContent {
  const host = resolveTransformHost(options);
  const context = createToTiptapContext(host);
  const normalizedContent = normalizePortableTextContent(applyPluginMigrations(content, host) as any);

  // 严格保持原有逻辑：空内容返回标准空段落
  // 注意：这里必须带上 _key。初始段落若缺 _key，首次输入时 PortableTextKeyExtension
  // 会补 key 造成节点属性变更，ProseMirror 需要重建段落（首次输入时甚至重建整块内容 DOM），
  // 这会打断浏览器输入法组合，导致拼音首字母被重复提交（xu → xxu）。
  if (normalizedContent.length === 0) {
    return { type: "doc", content: [{ type: "paragraph", attrs: { _key: generateKey() } }] };
  }
  const doc: JSONContent = { type: "doc", content: [] };

  for (const block of normalizedContent) {
    const tiptapNode = convertPortableTextBlockToTiptap(block, host, context);
    if (Array.isArray(tiptapNode)) doc.content!.push(...tiptapNode);
    else if (tiptapNode) doc.content!.push(tiptapNode);
  }
  return doc;
}

function convertPortableValueToTiptap(
  value: any,
  location: PortableContentLocation,
  host: PluginHost,
  context: ToTiptapContext,
): JSONContent | JSONContent[] | null {
  if (location === "block") return convertPortableTextBlockToTiptap(value, host, context);
  if (location === "inline") return convertPortableInlineToTiptap(value, new Map(), host, context);
  const strategy = host.getTransformerForPortable(value?._type);
  if (strategy) return invokeToTiptap(host, strategy, value, context);
  if (value?._type === "block") return convertPortableTextBlockToTiptap(value, host, context);
  if (value?._type === "span") return convertPortableInlineToTiptap(value, new Map(), host, context);
  if (location === "mark") {
    const rawValue = cloneUnsupportedPortableValue(value, host, value?._type || "unknown");
    return {
      type: "unsupportedMark",
      attrs: {
        markKey: value?._key || generateKey(),
        portableType: value?._type || "unknown",
        rawValue,
      },
    };
  }
  throw createTransformError(host, "weixue.core", "UNKNOWN_CONTENT_LOCATION", `无法确定未知内容 ${value?._type || "unknown"} 应使用 block 还是 inline 占位`);
}

function convertPortableTextBlockToTiptap(
  block: any,
  host: PluginHost,
  context: ToTiptapContext,
): JSONContent | JSONContent[] | null {
  if (!block) return null;

  // 1. 处理注册表中的自定义块
  const strategy = host.getTransformerForPortable(block._type);
  if (strategy) {
    return invokeToTiptap(host, strategy, block, context);
  }

  // 2. 处理标准文字块 (Block)
  if (block._type === "block") {
    return convertTextBlockToTiptap(block as PortableTextTextBlock, host, context);
  }

  if (block._type === "horizontalRule") {
    return {
      type: "horizontalRule",
      attrs: { _key: block._key },
    };
  }

  // 3. 处理列表
  if (["bulletList", "orderedList"].includes(block._type)) {
    return {
      type: block._type,
      attrs: { _key: block._key },
      content: context.convertChildren(block.children || [], "block"),
    };
  }
  if (block._type === "listItem") {
    return {
      type: "listItem",
      attrs: { _key: block._key },
      content: context.convertChildren(block.children || [], "block"),
    };
  }

  // 4. 处理表格
  if (block._type === "table") {
    return {
      type: "table",
      attrs: { _key: block._key },
      content: (block.rows || []).map((row: any) => ({
        type: "tableRow",
        attrs: {
          _key: row._key,
          height: row.styles?.height || row.height || null,
        },
        content: (row.cells || []).map((cell: any) => ({
          type: cell.type === "header" ? "tableHeader" : "tableCell",
          attrs: {
            _key: cell._key,
            backgroundColor: cell.styles?.backgroundColor || cell.backgroundColor || null,
            verticalAlign: cell.styles?.verticalAlign || cell.verticalAlign || null,
            colspan: cell.colspan || 1,
            rowspan: cell.rowspan || 1,
            colwidth: cell.styles?.colwidth || cell.colwidth || null,
            // 单元格也接收行的 height 属性，保证渲染高度可缩小
            height: row.styles?.height || row.height || null,
          },
          content: cell.content?.length > 0
            ? context.convertChildren(cell.content, "block")
            // 同空文档：自动补出的空段落也要自带 _key，避免首次输入时再补 key
            : [{ type: "paragraph", attrs: { _key: generateKey() } }],
        })),
      })),
    };
  }

  // 5. 兜底旧数据
  if (block._type) {
    const rawValue = cloneUnsupportedPortableValue(block, host, block._type);
    return {
      type: "unsupportedBlock",
      attrs: { portableType: block._type, rawValue },
    };
  }
  return convertLegacyDataToTiptap(block);
}

/**
 * 将 Portable Text 的 block 映射为 Tiptap 的块级节点
 */
function convertTextBlockToTiptap(
  block: PortableTextTextBlock,
  host: PluginHost,
  context: ToTiptapContext,
): JSONContent {
  const nodeType = STYLE_TO_NODE_TYPE[block.style] || "paragraph";
  const content = convertChildrenToTiptap(block.children, block.markDefs, host, context);

  const node: JSONContent = {
    type: nodeType,
    // 历史数据可能没有 _key，回显时补齐，避免首次输入才补 key 打断输入法组合
    attrs: { _key: block._key || generateKey() },
    content: content,
  };

  if ((block as any).styles?.textAlign) {
    node.attrs!.textAlign = (block as any).styles.textAlign;
  }

  if ((block as any).layoutParagraph) node.attrs!.layoutParagraph = (block as any).layoutParagraph;
  const paragraphNumber = normalizeParagraphNumber(block.paragraphNumber);
  if (paragraphNumber !== null) {
    node.attrs!.paragraphNumber = paragraphNumber;
    const appearance = normalizeParagraphNumberAppearance(block.paragraphNumberStyle);
    if (appearance) node.attrs!.paragraphNumberStyle = appearance;
  }

  if (nodeType === "heading") {
    node.attrs!.level = parseInt(block.style.replace("h", ""), 10);
  }
  return node;
}

/**
 * 🛡️ 【兼容旧数据】将不认识的旧数据块转换为 Tiptap 段落
 * 优先提取 text 字段，如果 content 是数组则递归提取其中的 text
 */
function convertLegacyDataToTiptap(block: any): JSONContent | null {
  let text = "";

  // 1. 优先使用 block.text 字段
  if (typeof block.text === "string") {
    text = block.text;
  }
  // 2. 如果没有 text，尝试从 content 数组中提取
  else if (Array.isArray(block.content) && block.content.length > 0) {
    text = extractTextFromLegacyContent(block.content);
  }

  // 如果没有有效文本，返回 null（不生成空段落）
  if (!text) return null;

  return {
    type: "paragraph",
    attrs: { _key: block.id || block._key || generateKey() },
    content: [
      {
        type: "text",
        text: text,
      },
    ],
  };
}

/**
 * 从旧数据 content 数组中递归提取文本
 */
function extractTextFromLegacyContent(items: any[]): string {
  return items
    .map((item) => {
      if (typeof item.text === "string") {
        return item.text;
      }
      if (Array.isArray(item.content)) {
        return extractTextFromLegacyContent(item.content);
      }
      return "";
    })
    .join("");
}

/**
 * 处理段落内的内联子节点 (Inline Nodes)
 */
function convertPortableMarksToTiptapMarks(
  markKeys: any[] = [],
  markDefMap: Map<any, any>,
  host: PluginHost,
  context: ToTiptapContext,
  options: { includeDecorators?: boolean; allowedMarkDefTypes?: string[] } = {},
) {
  const marks: any[] = [];
  const contentOptionDefs: any[] = [];
  const includeDecorators = options.includeDecorators !== false;
  const allowedMarkDefTypes = options.allowedMarkDefTypes
    ? new Set(options.allowedMarkDefTypes)
    : null;

  markKeys.forEach((m: any) => {
    if (typeof m !== "string") return;

    if (includeDecorators && DECORATOR_TO_MARK[m]) {
      marks.push({ type: DECORATOR_TO_MARK[m] });
      return;
    }

    if (includeDecorators && m.startsWith("color:")) {
      marks.push({ type: "textStyle", attrs: { color: m.replace("color:", "") } });
      return;
    }
    if (includeDecorators && m.startsWith("valign:")) {
      marks.push({ type: "textStyle", attrs: { verticalAlign: m.replace("valign:", "") } });
      return;
    }
    if (includeDecorators && m.startsWith("bg:")) {
      marks.push({ type: "highlight", attrs: { color: m.replace("bg:", "") } });
      return;
    }

    const def = markDefMap.get(m);
    if (allowedMarkDefTypes && !allowedMarkDefTypes.has(def?._type)) return;

    if (def?._type === "contentOptionBlock") {
      contentOptionDefs.push(def);
      return;
    }
    if (def?._type === "link" && def.href) {
      marks.push({
        type: "link",
        attrs: {
          href: def.href,
          title: def.title || null,
          target: def.blank === false ? null : "_blank",
        },
      });
      return;
    }
    const markStrategy = host.getTransformerForPortable(def?._type);
    if (markStrategy) {
      const converted = invokeToTiptap(host, markStrategy, def, context);
      if (Array.isArray(converted)) marks.push(...converted);
      else if (converted) marks.push(converted);
      return;
    }

    const rawValue = def
      ? cloneUnsupportedPortableValue(def, host, def._type || "unknown")
      : null;
    marks.push({
      type: "unsupportedMark",
      attrs: {
        markKey: m,
        portableType: def?._type || "decorator",
        rawValue,
      },
    });
  });

  if (contentOptionDefs.length) {
    const markStrategy = host.getTransformerForPortable("contentOptionBlock");
    const groups = contentOptionDefs
      .map((def) => {
        const converted = markStrategy ? invokeToTiptap(host, markStrategy, def, context) : null;
        return Array.isArray(converted) ? converted[0]?.attrs : converted?.attrs;
      })
      .filter(Boolean)
      .flatMap((attrs: any) => (Array.isArray(attrs.groups) ? attrs.groups : [attrs]));
    if (groups.length) {
      marks.push({
        type: "contentOptionBlock",
        attrs: {
          ...groups[0],
          groups,
        },
      });
    }
  }

  return marks.filter(Boolean);
}

function convertPortableInlineToTiptap(
  child: any,
  markDefMap: Map<any, any>,
  host: PluginHost,
  context: ToTiptapContext,
): JSONContent | JSONContent[] | null {
  if (!child) return null;
  const strategy = host.getTransformerForPortable(child._type);
  if (strategy) {
    const converted = invokeToTiptap(host, strategy, child, context);
    const nodes = Array.isArray(converted) ? converted : converted ? [converted] : [];
    if (child.marks?.length) {
      const marks = convertPortableMarksToTiptapMarks(child.marks, markDefMap, host, context, {
        includeDecorators: false,
        allowedMarkDefTypes: ["contentOptionBlock"],
      });
      nodes.forEach((node) => {
        if (marks.length) node.marks = marks;
      });
    }
    return Array.isArray(converted) ? nodes : nodes[0] || null;
  }

  if (child._type === "span") {
    if (typeof child.text !== "string" || child.text.length === 0) return null;
    const textNode: JSONContent = { type: "text", text: child.text };
    if (child.marks?.length) {
      textNode.marks = convertPortableMarksToTiptapMarks(child.marks, markDefMap, host, context).filter(Boolean);
    }
    return textNode;
  }

  const rawValue = cloneUnsupportedPortableValue(child, host, child._type || "unknown");
  return {
    type: "unsupportedInline",
    attrs: { portableType: child._type || "unknown", rawValue },
  };
}

function convertChildrenToTiptap(
  children: any[],
  markDefs: any[],
  host: PluginHost,
  context: ToTiptapContext,
): JSONContent[] {
  if (!children) return [];
  const markDefMap = new Map(markDefs?.map((m) => [m._key, m]) || []);

  return children.flatMap((child) => {
    const converted = convertPortableInlineToTiptap(child, markDefMap, host, context);
    return Array.isArray(converted) ? converted : converted ? [converted] : [];
  });
}

/**
 * =============================================================================
 * 2. 数据保存 (Tiptap -> Portable Text)
 * =============================================================================
 */
export function tiptapToPortableText(
  doc: JSONContent,
  options: PortableTextTransformOptions = {},
): PortableTextContent {
  if (!doc.content) return [];
  const host = resolveTransformHost(options);
  const context = createToPortableTextContext(host);

  const portableText = doc.content
    .flatMap((node) => {
      const converted = convertTiptapNodeToPortableText(node, host, context);
      return Array.isArray(converted) ? converted : converted ? [converted] : [];
    });

  // 判断整个文档是否只包含空格、回车等无意义内容
  let isEmpty = true;
  for (const block of portableText) {
    // 用户已设置编号的空段落仍然是有效内容。
    if (normalizeParagraphNumber(block.paragraphNumber) !== null) {
      isEmpty = false;
      break;
    }
    // 如果包含非基础文本块（如图片、表格、组件等），则认为非空
    if (block._type !== 'block') {
      isEmpty = false;
      break;
    }

    // 如果包含自定义标记（如高亮等），认为非空
    if (block.markDefs && block.markDefs.length > 0) {
      isEmpty = false;
      break;
    }

    // 检查子节点
    if (block.children && block.children.length > 0) {
      for (const child of block.children) {
        // 如果包含非普通文本span（如填空、插入点等），认为非空
        if (child._type !== 'span') {
          isEmpty = false;
          break;
        }
        // 如果span包含除空白符以外的实际文本，认为非空
        if (child.text && child.text.trim() !== '') {
          isEmpty = false;
          break;
        }
      }
    }

    if (!isEmpty) break;
  }

  if (isEmpty) {
    return [];
  }

  return portableText;
}

/** 供无 Editor 实例的渲染/提取链路复用同一递归转换环境。 */
export function tiptapNodeToPortableTextValue(
  node: JSONContent,
  location: PortableContentLocation,
  options: PortableTextTransformOptions = {},
): unknown {
  const host = resolveTransformHost(options);
  return convertTiptapValueToPortableText(
    node,
    location,
    host,
    createToPortableTextContext(host),
  );
}

/**
 * 顶级节点提取逻辑
 */
function convertTiptapValueToPortableText(
  node: JSONContent,
  location: PortableContentLocation,
  host: PluginHost,
  context: ToPortableTextContext,
): unknown {
  if (location === "inline") {
    const { children } = convertTiptapContentToChildren([node], host, context);
    return children.length === 1 ? children[0] : children;
  }
  const strategy = host.getTransformerForTiptap(node.type!);
  if (strategy) return invokeToPortableText(host, strategy, node, context);
  if (["paragraph", "heading", "blockquote", "bulletList", "orderedList", "listItem", "table", "horizontalRule", "unsupportedBlock"].includes(node.type!)) {
    return convertTiptapNodeToPortableText(node, host, context);
  }
  if (location === "mark" && node.type === "unsupportedMark") return node.attrs?.rawValue ?? null;
  if (location === "unknown") {
    throw createTransformError(host, "weixue.core", "UNKNOWN_TIPTAP_CONTENT_LOCATION", `无法确定 Tiptap 节点 ${node.type || "unknown"} 的 Portable Text 位置`);
  }
  return convertTiptapNodeToPortableText(node, host, context);
}

function convertTiptapNodeToPortableText(
  node: JSONContent,
  host: PluginHost,
  context: ToPortableTextContext,
): any {
  if (node.type === "unsupportedBlock" || node.type === "unsupportedInline") {
    return node.attrs?.rawValue ?? null;
  }

  // 1. 🚀 优先调度：查找该 Tiptap 节点类型是否有注册的“导出策略”
  const strategy = host.getTransformerForTiptap(node.type!);
  if (strategy) {
    const result: any = invokeToPortableText(host, strategy, node, context);
    if (Array.isArray(result)) return result;
    return result ? { _key: node.attrs?._key || generateKey(), ...result } : null;
  }

  // 1.5. 处理无序列表和有序列表
  if (["bulletList", "orderedList", "listItem"].includes(node.type!)) {
    return {
      _key: node.attrs?._key || generateKey(),
      _type: node.type,
      children: context.convertChildren(node.content || [], "block"),
    };
  }

  // 1.6 处理表格
  if (node.type === "table") {
    return {
      _key: node.attrs?._key || generateKey(),
      _type: "table",
      rows: (node.content || []).map((rowNode: any) => {
        const rowData: any = {
          _key: rowNode.attrs?._key || generateKey(),
          _type: "tableRow",
          cells: (rowNode.content || []).map((cellNode: any) => {
            const styles: any = {};
            if (cellNode.attrs?.backgroundColor) styles.backgroundColor = cellNode.attrs.backgroundColor;
            if (cellNode.attrs?.verticalAlign) styles.verticalAlign = cellNode.attrs.verticalAlign;
            if (cellNode.attrs?.colwidth) styles.colwidth = cellNode.attrs.colwidth;

            const cellData: any = {
              _key: cellNode.attrs?._key || generateKey(),
              _type: "tableCell",
              type: cellNode.type === "tableHeader" ? "header" : "cell",
              colspan: cellNode.attrs?.colspan || 1,
              rowspan: cellNode.attrs?.rowspan || 1,
              content: context.convertChildren(cellNode.content || [], "block"),
            };

            if (Object.keys(styles).length > 0) {
              cellData.styles = styles;
            }

            return cellData;
          }),
        };

        if (rowNode.attrs?.height) {
          rowData.styles = { height: rowNode.attrs.height };
        }
        return rowData;
      }),
    };
  }

  if (node.type === "horizontalRule") {
    return {
      _key: node.attrs?._key || generateKey(),
      _type: "horizontalRule",
    };
  }

  // 2. 标准处理：处理已知的块级文本容器
  if (["paragraph", "heading", "blockquote"].includes(node.type!)) {
    const { children, markDefs } = convertTiptapContentToChildren(node.content || [], host, context);
    const style = node.type === "heading" ? `h${node.attrs?.level || 1}` :
      node.type === "blockquote" ? "blockquote" : "normal";

    const portableTextBlock: any = {
      _key: node.attrs?._key || generateKey(),
      _type: "block",
      style,
      children,
      markDefs,
    };

    if (node.attrs?.textAlign) {
      portableTextBlock.styles = {
        textAlign: node.attrs.textAlign
      };
    }

    if (node.attrs?.layoutParagraph) portableTextBlock.layoutParagraph = node.attrs.layoutParagraph;
    const paragraphNumber = normalizeParagraphNumber(node.attrs?.paragraphNumber);
    if (paragraphNumber !== null) {
      portableTextBlock.paragraphNumber = paragraphNumber;
      const appearance = normalizeParagraphNumberAppearance(node.attrs?.paragraphNumberStyle);
      if (appearance) portableTextBlock.paragraphNumberStyle = appearance;
    }
    return portableTextBlock;
  }

  /**
   * 3. 🛡️ 【核心补回：内容保全兜底】
   * 如果以上策略都没命中（遇到不认识的块级标签），但内部有内容，
   * 则通过递归提取文字，将其转化为标准 'normal' 文本块存入后端。
   * 这能有效防止因插件配置缺失或第三方粘贴导致的数据“原地消失”。
   */
  throw createTransformError(host, "weixue.core", "UNSERIALIZABLE_TIPTAP_NODE", `Tiptap 节点 ${node.type || "unknown"} 没有 Portable Text transformer，已阻止破坏性输出`);
}

/**
 * 段落内子节点提取逻辑
 */
function applyTiptapMarksToPortableChild(
  child: any,
  marks: any[] = [],
  markDefs: any[],
  markDefMap: Map<any, any>,
  host: PluginHost,
  context: ToPortableTextContext,
  options: { includeDecorators?: boolean; allowedMarkTypes?: string[] } = {},
) {
  if (!marks.length) return;

  const includeDecorators = options.includeDecorators !== false;
  const allowedMarkTypes = options.allowedMarkTypes ? new Set(options.allowedMarkTypes) : null;
  child.marks = child.marks || [];

  marks.forEach((mark) => {
    if (allowedMarkTypes && !allowedMarkTypes.has(mark.type)) return;

    if (includeDecorators && MARK_TO_DECORATOR[mark.type]) {
      child.marks.push(MARK_TO_DECORATOR[mark.type]);
      return;
    }

    if (includeDecorators && (mark.type === "textStyle" || mark.type === "highlight")) {
      child.styles = child.styles || {};
      if (mark.attrs?.color && mark.type === "textStyle") {
        child.styles.color = mark.attrs.color;
        child.marks.push(`color:${mark.attrs.color}`);
      }
      if (mark.attrs?.verticalAlign && mark.type === "textStyle") {
        child.styles.verticalAlign = mark.attrs.verticalAlign;
        child.marks.push(`valign:${mark.attrs.verticalAlign}`);
      }
      if (mark.attrs?.color && mark.type === "highlight") {
        child.styles.backgroundColor = mark.attrs.color;
        child.marks.push(`bg:${mark.attrs.color}`);
      }
      return;
    }

    if (includeDecorators && mark.type === "link" && mark.attrs?.href) {
      const mapKey = [
        "link",
        mark.attrs.href,
        mark.attrs.title || "",
        mark.attrs.target || "",
      ].join(":");
      let defKey = markDefMap.get(mapKey);
      if (!defKey) {
        defKey = mark.attrs._key || generateKey();
        markDefMap.set(mapKey, defKey);
        markDefs.push({
          _key: defKey,
          _type: "link",
          href: mark.attrs.href,
          title: mark.attrs.title || "",
          blank: mark.attrs.target !== null,
        });
      }
      child.marks.push(defKey);
      return;
    }

    if (mark.type === "unsupportedMark") {
      const markKey = mark.attrs?.markKey || generateKey();
      const rawValue = mark.attrs?.rawValue;
      if (rawValue && !markDefMap.has(markKey)) {
        markDefMap.set(markKey, markKey);
        markDefs.push(rawValue);
      }
      child.marks.push(markKey);
      return;
    }

    const markStrategy = host.getTransformerForTiptap(mark.type);
    if (markStrategy) {
      const defs = invokeToPortableText(host, markStrategy, mark, context);
      (Array.isArray(defs) ? defs : [defs]).filter(Boolean).forEach((def) => {
        if (!markDefMap.has(def._key)) {
          markDefMap.set(def._key, def._key);
          markDefs.push(def);
        }
        child.marks.push(markDefMap.get(def._key));
      });
    }
  });

  if (!child.marks.length) delete child.marks;
}

function convertTiptapContentToChildren(
  content: JSONContent[],
  host: PluginHost,
  context: ToPortableTextContext,
): { children: any[]; markDefs: any[]; } {
  const children: any[] = [];
  const markDefs: any[] = [];
  const markDefMap = new Map();

  for (const node of content) {
    if (node.type === "unsupportedInline") {
      if (node.attrs?.rawValue) children.push(node.attrs.rawValue);
      continue;
    }

    // 1. 🚀 优先调度：分发自定义内联节点策略（如 Blank, InlineImage）
    const strategy = host.getTransformerForTiptap(node.type!);
    if (strategy) {
      const result = strategy.toPortableText(node, context);
      if (result) {
        (Array.isArray(result) ? result : [result]).forEach((entry) => {
          const child = { _key: node.attrs?._key || generateKey(), ...entry };
          applyTiptapMarksToPortableChild(child, node.marks || [], markDefs, markDefMap, host, context, {
            includeDecorators: false,
            allowedMarkTypes: ["contentOptionBlock"],
          });
          children.push(child);
        });
      }
      continue;
    }

    // 2. 标准文本处理
    if (node.type === "text") {
      const span: any = { _key: generateKey(), _type: "span", text: node.text || "", marks: [] };
      if (node.marks) {
        applyTiptapMarksToPortableChild(span, node.marks, markDefs, markDefMap, host, context);
      }
      children.push(span);
    }
    else if (node.type === "hardBreak") {
      children.push({ _key: generateKey(), _type: "span", text: "\n", marks: [] });
    } else {
      throw createTransformError(host, "weixue.core", "UNSERIALIZABLE_TIPTAP_INLINE", `Tiptap 内联节点 ${node.type || "unknown"} 没有 Portable Text transformer，已阻止破坏性输出`);
    }
  }

  // 补位逻辑：保持原有功能，空 block 需补一个空 span
  if (children.length === 0) children.push({ _key: generateKey(), _type: "span", text: "" });
  return { children, markDefs };
}
