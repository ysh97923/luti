/** 手工编号只接受非空字符串，不把 05、[3] 等值转换成数字。 */
export interface ParagraphNumberAppearance {
  /** 字号（px），不设置时跟随正文。 */
  fontSize?: number;
  /** 六位十六进制颜色，不设置时跟随正文。 */
  color?: string;
  bold?: boolean;
  italic?: boolean;
  underline?: boolean;
}

export function normalizeParagraphNumberAppearance(value: unknown): ParagraphNumberAppearance | null {
  if (!value || typeof value !== 'object') return null;
  const source = value as ParagraphNumberAppearance;
  const result: ParagraphNumberAppearance = {};
  if (typeof source.fontSize === 'number' && Number.isFinite(source.fontSize)
    && source.fontSize >= 8 && source.fontSize <= 72) result.fontSize = source.fontSize;
  if (typeof source.color === 'string' && /^#[0-9a-f]{6}$/i.test(source.color)) result.color = source.color;
  for (const key of ['bold', 'italic', 'underline'] as const) {
    if (source[key] === true) result[key] = true;
  }
  return Object.keys(result).length ? result : null;
}

export function paragraphNumberTextStyle(value: unknown): Record<string, string> {
  const appearance = normalizeParagraphNumberAppearance(value);
  return {
    'font-size': appearance?.fontSize ? `${appearance.fontSize}px` : 'inherit',
    color: appearance?.color || 'inherit',
    'font-weight': appearance?.bold ? '700' : '400',
    'font-style': appearance?.italic ? 'italic' : 'normal',
    'text-decoration': appearance?.underline ? 'underline' : 'none',
    ...(appearance?.fontSize ? { 'line-height': '1.2' } : {}),
  };
}

export function normalizeParagraphNumber(value: unknown): string | null {
  return typeof value === 'string' && value.trim() ? value : null;
}

/** 以整份内容中最长的编号确定留白，虚拟分块也使用相同宽度。 */
export function paragraphNumberGutterWidth(content: unknown): string {
  let width = 0;
  let pixels = 0;
  const visit = (value: any) => {
    if (Array.isArray(value)) { value.forEach(visit); return; }
    if (!value || typeof value !== 'object') return;
    const label = normalizeParagraphNumber(value.paragraphNumber);
    if (label !== null) {
      const appearance = normalizeParagraphNumberAppearance(value.paragraphNumberStyle);
      const units = Math.max(2, Array.from(label).length) * (appearance?.bold ? 1.1 : 1);
      if (appearance?.fontSize) pixels = Math.max(pixels, units * appearance.fontSize);
      else width = Math.max(width, units);
    }
    for (const key of ['children', 'content', 'columns', 'rows', 'cells']) {
      if (Array.isArray(value[key])) visit(value[key]);
    }
  };
  visit(content);
  return pixels ? `max(${width}em, ${pixels}px)` : `${width}em`;
}

export function paragraphNumberGutterStyle(width: string): Record<string, string> {
  return width === '0em' ? {} : {
    '--wxe-paragraph-number-gutter': `max(var(--wxe-paragraph-number-virtual-gutter, 0em), ${width})`,
  };
}

export function paragraphNumberStyle(value: unknown, appearanceValue?: unknown): Record<string, string> {
  const label = normalizeParagraphNumber(value);
  if (label === null) return {};
  const appearance = normalizeParagraphNumberAppearance(appearanceValue);
  const fallbackWidth = paragraphNumberGutterWidth({ paragraphNumber: label, paragraphNumberStyle: appearance });
  return {
    '--wxe-paragraph-number-width': `var(--wxe-paragraph-number-gutter, ${fallbackWidth})`,
    position: 'relative',
    'padding-inline-start': 'calc(var(--wxe-paragraph-number-width) + 0.75em)',
    'min-height': appearance?.fontSize ? `max(1lh, ${appearance.fontSize * 1.2}px)` : '1lh',
  };
}

export const paragraphNumberLabelStyle = {
  position: 'absolute',
  'inset-inline-start': '0',
  top: '0',
  width: 'var(--wxe-paragraph-number-width)',
  'text-align': 'right',
  'text-indent': '0',
  'white-space': 'pre',
  'font-weight': 'normal',
  'user-select': 'none',
  'pointer-events': 'none',
} as const;

export function paragraphNumberStyleText(style: Record<string, string>): string {
  return Object.entries(style).map(([key, value]) => `${key}:${value}`).join(';');
}
