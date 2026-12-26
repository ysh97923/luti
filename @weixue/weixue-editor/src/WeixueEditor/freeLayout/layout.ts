/** 与 DOM、Vue 和 ProseMirror 无关的几何层。 */
export interface Obstacle { left: number; right: number; top: number; bottom: number; interval?: (top:number,bottom:number)=>[number,number] | null }
export interface LineMetrics { ascent: number; descent: number }
export interface MeasuredToken { from: number; to: number; width: number; hardBreak?: boolean; stretchAfter?: boolean; metrics?: LineMetrics }
export interface LayoutWidget { at: number; breaks: number; gap: number }
/** y 为段落基准 strut 的顶部；lineTop 为该行完整占用带顶部。 */
export interface PlacedToken extends MeasuredToken { x: number; y: number; lineTop: number }
export interface LayoutLine extends LineMetrics { top: number; from: number; to: number }
export interface ParagraphLayout { top: number; anchorTop?: number; widgets: LayoutWidget[]; tokens: PlacedToken[]; lines: LayoutLine[]; bottom: number }

export interface LayoutTextSegment { segment: string; index: number }
export type HorizontalAlign = 'left' | 'center' | 'right' | 'justify';
export type VerticalAlign = 'top' | 'middle' | 'bottom';

export function canStretchAfter(segment: string) {
  return /\s$/u.test(segment) || /[\p{Script=Han}\p{Script=Hiragana}\p{Script=Katakana}]$/u.test(segment);
}

/**
 * Keep the following whitespace with its word so a narrow interval cannot accept
 * a space by itself and then push the word away. Newlines stay independent.
 */
export function segmentTextForLayout(text: string): LayoutTextSegment[] {
  const parts = Array.from(new Intl.Segmenter('en', { granularity: 'word' }).segment(text));
  const result: LayoutTextSegment[] = [];
  for (const part of parts) {
    const whitespace = /^\s+$/u.test(part.segment);
    if (whitespace && !/[\r\n]/u.test(part.segment) && result.length) {
      result[result.length - 1].segment += part.segment;
    } else {
      result.push({ segment: part.segment, index: part.index });
    }
  }
  return result;
}

export function availableIntervals(width: number, top: number, height: number, obstacles: Obstacle[], _minimum = 0) {
  const occupied = obstacles.filter(rect => rect.top < top + height && rect.bottom > top)
    .map(rect => rect.interval ? rect.interval(top,top+height) : [rect.left,rect.right])
    .filter((span): span is number[] => span!==null)
    .map(([left,right])=>[Math.max(0,left),Math.min(width,right)])
    .filter(([left, right]) => right > left).sort((a, b) => a[0] - b[0]);
  const intervals: number[][] = [];
  let x = 0;
  for (const [left, right] of occupied) {
    if (left > x) intervals.push([x, left]);
    x = Math.max(x, right);
  }
  if (width > x) intervals.push([x, width]);
  return intervals;
}

export function layoutParagraph(
  tokens: MeasuredToken[], width: number, top: number, lineHeight: number,
  obstacles: Obstacle[], minimum: number,
  base: LineMetrics = { ascent: lineHeight / 2, descent: lineHeight / 2 }, indent = 0,
  textAlign: HorizontalAlign = 'left',
): ParagraphLayout {
  if (!Number.isFinite(width) || width <= 0 || !Number.isFinite(base.ascent + base.descent) || base.ascent + base.descent <= 0) throw new RangeError('布局宽度与行高必须为正有限数值');
  if (tokens.some(token => !Number.isFinite(token.width) || token.width < 0)) throw new RangeError('内容尺寸无法测量');
  let attempts = 0;
  const widgets: LayoutWidget[] = [];
  const placed: PlacedToken[] = [];
  const lines: LayoutLine[] = [];
  let y = top, start = 0, lineIndex = 0, lastLine = 0, lastX = 0;
  const maxBottom = Math.max(top, ...obstacles.map(rect => rect.bottom));
  const metricsFor = (end: number): LineMetrics => {
    let { ascent, descent } = base;
    for (let i = start; i < end; i++) {
      ascent = Math.max(ascent, tokens[i].metrics?.ascent || 0);
      descent = Math.max(descent, tokens[i].metrics?.descent || 0);
    }
    return { ascent, descent };
  };
  const fill = (end: number, metrics: LineMetrics) => {
    // Every positive interval remains available. Each complete token decides whether
    // it fits, avoiding the previous bulk retreat at the fixed minimum threshold.
    const intervals = availableIntervals(width, y, metrics.ascent + metrics.descent, obstacles, minimum).map(([l,r])=>[Math.max(l,indent),r]).filter(([l,r])=>r>l);
    const positions: number[] = [];
    let x = 0;
    for (let i = start; i < end; i++) {
      const token = tokens[i];
      if (!token.hardBreak) {
        const region = intervals.find(([left, right]) => Math.max(x, left) + token.width <= right + 0.01);
        if (region) x = Math.max(x, region[0]);
        else if (!(i === start && y >= maxBottom && token.width > width-indent)) break;
        else x=indent;
      }
      positions.push(x);
      x += token.width;
    }
    return positions;
  };
  while (start < tokens.length) {
    if (++attempts > tokens.length + 10000) throw new RangeError('布局超出可测量范围，保留正文并停止重排');
    let end = start;
    let metrics = { ...base };
    let positions: number[] = [];
    while (end < tokens.length) {
      const nextMetrics = metricsFor(end + 1);
      const nextPositions = fill(end + 1, nextMetrics);
      if (nextPositions.length !== end + 1 - start) {
        // 高节点改变相交区域时，回退到它之前仍能容纳的前缀；
        // 重新以真实前缀高度求交，不能保留已移走节点的高度。
        break;
      }
      metrics = nextMetrics;
      positions = nextPositions;
      if (tokens[end++].hardBreak) break;
    }
    if (end === start) {
      y += base.ascent + base.descent;
      lineIndex++;
      continue;
    }
    if (textAlign !== 'left') {
      const intervals = availableIntervals(width, y, metrics.ascent + metrics.descent, obstacles)
        .map(([left, right]) => [Math.max(left, indent), right]).filter(([left, right]) => right > left);
      const lineEndsParagraph = end === tokens.length || tokens[end - 1].hardBreak;
      let groupStart = 0;
      while (groupStart < positions.length) {
        const token = tokens[start + groupStart];
        const intervalIndex = intervals.findIndex(([left, right]) =>
          positions[groupStart] >= left - 0.01 && positions[groupStart] + token.width <= right + 0.01);
        if (intervalIndex < 0) { groupStart++; continue; }
        let groupEnd = groupStart + 1;
        while (groupEnd < positions.length) {
          const next = tokens[start + groupEnd];
          const [left, right] = intervals[intervalIndex];
          if (positions[groupEnd] < left - 0.01 || positions[groupEnd] + next.width > right + 0.01) break;
          groupEnd++;
        }
        const [, right] = intervals[intervalIndex];
        const last = groupEnd - 1;
        const slack = Math.max(0, right - positions[last] - tokens[start + last].width);
        if (textAlign === 'center' || textAlign === 'right') {
          const shift = textAlign === 'center' ? slack / 2 : slack;
          for (let i = groupStart; i < groupEnd; i++) positions[i] += shift;
        } else if (textAlign === 'justify' && !lineEndsParagraph) {
          const gaps = new Set<number>();
          for (let i = groupStart; i < last; i++) {
            if (tokens[start + i].stretchAfter && !tokens[start + i].hardBreak) gaps.add(i);
          }
          if (gaps.size) {
            let passed = 0;
            for (let i = groupStart; i < groupEnd; i++) {
              positions[i] += slack * passed / gaps.size;
              if (gaps.has(i)) passed++;
            }
          }
        }
        groupStart = groupEnd;
      }
    }
    lines.push({ top: y, ...metrics, from: tokens[start].from, to: tokens[end - 1].to });
    for (let i = start; i < end; i++) {
      const token = tokens[i];
      const x = positions[i - start];
      const breaks = lineIndex - lastLine;
      const gap = breaks ? x : x - lastX;
      if (breaks || gap > 0.01) widgets.push({ at: token.from, breaks, gap });
      placed.push({ ...token, x, y: y + metrics.ascent - base.ascent, lineTop: y });
      lastLine = lineIndex;
      lastX = x + token.width;
      if (token.hardBreak) { lastLine++; lastX = 0; }
    }
    y += metrics.ascent + metrics.descent;
    lineIndex++;
    start = end;
  }
  if (!tokens.length || tokens[tokens.length - 1].hardBreak) y += base.ascent + base.descent;
  return { top, widgets, tokens: placed, lines, bottom: y };
}

/** Position a paragraph inside the vertical space occupied by its anchored images. */
export function layoutAlignedParagraph(
  tokens: MeasuredToken[], width: number, top: number, lineHeight: number,
  obstacles: Obstacle[], minimum: number, base: LineMetrics, indent: number,
  textAlign: HorizontalAlign, verticalAlign: VerticalAlign, imageBottom?: number,
): ParagraphLayout {
  const run = (start: number) => layoutParagraph(tokens, width, start, lineHeight, obstacles, minimum, base, indent, textAlign);
  if (!Number.isFinite(imageBottom) || verticalAlign === 'top') return run(top);
  let start = top;
  let result = run(start);
  const factor = verticalAlign === 'middle' ? 0.5 : 1;
  const availableHeight = Math.max(0, imageBottom! - top);
  if (result.bottom - start >= availableHeight) {
    // A paragraph taller than its image cannot fit inside the image's vertical band.
    // Start it at the chosen image landmark so bottom alignment still has an effect.
    return run(top + availableHeight * factor);
  }
  for (let attempt = 0; attempt < 5; attempt++) {
    const next = top + Math.max(0, availableHeight - (result.bottom - start)) * factor;
    if (Math.abs(next - start) < 0.5) break;
    start = next;
    result = run(start);
    if (result.bottom - start >= availableHeight) return run(top + availableHeight * factor);
  }
  return result;
}
