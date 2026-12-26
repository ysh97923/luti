/**
 * ID生成器模块
 * 统一管理五个模块的ID生成，确保序号格式为001-999且基于当前最大值自动递增
 */

import type { Editor } from '@tiptap/vue-3';

// 模块ID前缀配置
export const ID_PREFIX = {
    HIGHLIGHT: 'high',      // 高亮模块
    SQUARE: 'sq',           // 句子方块
    WORD_BLANK: 'wb',       // 词汇填空模块
    DROPDOWN_BLANK: 'dropdown', // 下拉选词填空模块
    NORMAL_BLANK: 'nb',          // 普通填空模块
    BLANK: 'blank',         // 字符格空白块
    PARAGRAPH: 'parag',     // 段落锚点
    CONTENT_OPTION: 'copt', // 选项模块
} as const;

export type ModuleType = keyof typeof ID_PREFIX;

// 随机 ID 后缀长度，与系统内其它随机 key（8 位）保持一致
const ID_RANDOM_LENGTH = 8;

// 生成定长的随机后缀，避免出现"填空 1"这类顺序编号
function createRandomSuffix(): string {
  let suffix = "";
  while (suffix.length < ID_RANDOM_LENGTH) {
    suffix += Math.random().toString(36).slice(2);
  }
  return suffix.slice(0, ID_RANDOM_LENGTH);
}

// 解析ID中的数字部分，返回数字或0
function parseIdNumber(id: string, prefix: string): number {
    const regex = new RegExp(`^${prefix}-(\\d+)$`);
    const match = id.match(regex);
    if (match) {
        const num = parseInt(match[1], 10);
        return isNaN(num) ? 0 : num;
    }
    return 0;
}

/**
 * 扫描编辑器中指定模块的最大ID序号
 * @param editor 编辑器实例
 * @param prefix 模块前缀
 * @returns 最大序号值，如果没有则返回0
 */
export function scanMaxIdNumber(editor: Editor, prefix: string): number {
    let maxNum = 0;

    if (!editor || !editor.state) return maxNum;

    const { doc } = editor.state;

    doc.descendants((node) => {
        // 处理节点 (Nodes)
        if (node.attrs && node.attrs.id) {
            const num = parseIdNumber(node.attrs.id, prefix);
            if (num > maxNum) maxNum = num;
        }

        // 处理标记 (Marks) - 如高亮
        if (node.marks) {
            node.marks.forEach((mark) => {
                if (mark.attrs && mark.attrs.id) {
                    const num = parseIdNumber(mark.attrs.id, prefix);
                    if (num > maxNum) maxNum = num;
                }
            });
        }
    });

    return maxNum;
}

/**
 * 生成下一个序号ID
 * @param editor 编辑器实例
 * @param moduleType 模块类型
 * @returns 格式化后的ID字符串，如 "high-001"
 */
export function generateNextId(editor: Editor, moduleType: ModuleType): string {
    const prefix = ID_PREFIX[moduleType];
    const maxNum = scanMaxIdNumber(editor, prefix);
    const nextNum = maxNum + 1;

    // 限制在001-999范围内
    const limitedNum = Math.min(nextNum, 999);
    const formattedNum = String(limitedNum).padStart(3, '0');

    return `${prefix}-${formattedNum}`;
}

/**
 * 收集文档中已存在的 ID，用于随机 ID 去重
 * @param editor 编辑器实例
 * @returns 文档内全部节点/Mark 的 ID 集合
 */
export function collectExistingIds(editor: Editor): Set<string> {
  const ids = new Set<string>();

  if (!editor || !editor.state) return ids;

  editor.state.doc.descendants((node) => {
    if (node.attrs && node.attrs.id) ids.add(String(node.attrs.id));

    if (node.marks) {
      node.marks.forEach((mark) => {
        if (mark.attrs && mark.attrs.id) ids.add(String(mark.attrs.id));
      });
    }
  });

  return ids;
}

/**
 * 生成随机ID（前缀 + 随机码），如 "nb-3f9k2m1x"
 * 会跳过文档中已存在的 ID，避免与历史数据冲突
 */
export function generateRandomId(editor: Editor, moduleType: ModuleType): string {
  const prefix = ID_PREFIX[moduleType];
  const existing = collectExistingIds(editor);

  let id = `${prefix}-${createRandomSuffix()}`;
  let attempt = 0;
  while (existing.has(id) && attempt < 20) {
    id = `${prefix}-${createRandomSuffix()}`;
    attempt += 1;
  }

  return id;
}

/**
 * 生成不依赖编辑器实例的随机ID，用于回填缺失 ID
 */
export function generateStandaloneId(moduleType: ModuleType): string {
  return `${ID_PREFIX[moduleType]}-${createRandomSuffix()}`;
}

/**
 * 创建指定模块的随机ID生成函数
 */
export function createRandomIdGenerator(moduleType: ModuleType) {
  return (editor: Editor) => generateRandomId(editor, moduleType);
}

/**
 * 创建指定模块的ID生成函数
 * 返回一个可立即调用的函数，内部自动获取editor实例
 */
export function createIdGenerator(moduleType: ModuleType) {
    return (editor: Editor) => generateNextId(editor, moduleType);
}

// 预生成的各模块ID生成器
export const generateHighlightId = createIdGenerator('HIGHLIGHT');
export const generateSquareId = createIdGenerator('SQUARE');
export const generateWordBlankId = createIdGenerator('WORD_BLANK');
export const generateDropdownBlankId = createIdGenerator('DROPDOWN_BLANK');
// 普通填空使用随机ID，避免删除或移动节点后序号重排
export const generateNormalBlankId = createRandomIdGenerator('NORMAL_BLANK');
export const generateBlankId = createIdGenerator('BLANK');
export const generateParagraphId = createIdGenerator('PARAGRAPH');
export const generateContentOptionId = createIdGenerator('CONTENT_OPTION');
