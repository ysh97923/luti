import { JSONContent } from "@tiptap/core";

// 定义转换策略接口
export interface NodeTransformer {
  // 从后端 Portable Text 转换为 Tiptap JSON (回显)
  toTiptap: (block: any, context: any) => JSONContent | JSONContent[] | null;
  // 从 Tiptap JSON 转换为后端 Portable Text (保存)
  toPortableText: (node: JSONContent, context: any) => any;
}

// 全局注册对象
const transformers: Record<string, NodeTransformer> = {};
let frozenSnapshot: Readonly<Record<string, NodeTransformer>> | null = null;

/**
 * 插件调用此方法注册自己的转换逻辑
 */
export const registerTransformer = (type: string, transformer: NodeTransformer) => {
  if (frozenSnapshot) {
    throw new Error(`Transformer registry 已冻结，不能在运行时注册：${type}`);
  }
  transformers[type] = transformer;
};

/**
 * 主转换器通过此方法获取具体的转换策略
 */
export const getTransformer = (type: string) => transformers[type];

/**
 * 仅供 CorePlugin 在创建实例级注册表时读取内置转换策略快照。
 * 外部插件不得使用此模块进行全局注册。
 */
export const getRegisteredTransformers = (): Readonly<Record<string, NodeTransformer>> =>
  Object.freeze({ ...transformers });

/**
 * CorePlugin 首次实例化时冻结内置注册结果。运行路径只查询实例级
 * PluginHost；旧的 registerTransformer 仅承担内置模块初始化适配。
 */
export const freezeRegisteredTransformers = (): Readonly<Record<string, NodeTransformer>> => {
  if (!frozenSnapshot) frozenSnapshot = Object.freeze({ ...transformers });
  return frozenSnapshot;
};
