import { imageFrame, framesOverlap } from './imageGeometry';
import { imageObstacle, isOverlay, paragraphLayoutSettings } from './wrapping';
import { inspectFreeLayout } from './protocol';
import { createLayoutWidget, createTextMeter, createLineMeter } from './domMeasurement';
import { canStretchAfter, layoutAlignedParagraph, segmentTextForLayout, type HorizontalAlign, type MeasuredToken, type Obstacle, type ParagraphLayout } from './layout';

const atomSelector = '[data-type="normal-blank"], [data-type="dropdown-blank"], .WXE-word-blank, .WXE-blank, .WXE-marker, .toefl-square-wrapper, .WXE-latex-formula, img, br';
interface Point { node: Node; offset?: number }
export interface ReadOnlyLayoutSnapshot { paragraphs: ParagraphLayout[]; images: Obstacle[]; duration: number; revision: number; error?: string }

function measureParagraph(root: HTMLElement, meter: ReturnType<typeof createTextMeter>, lines: ReturnType<typeof createLineMeter>) {
  const tokens: MeasuredToken[] = [];
  const points = new Map<number, Point>();
  let offset = 0;
  const visit = (node: Node) => {
    if (node.nodeType === Node.TEXT_NODE) {
      for (const part of segmentTextForLayout(node.textContent || '')) {
        points.set(offset, { node, offset: part.index });
        tokens.push({ from: offset, to: offset + part.segment.length, width: meter.width(part.segment, node.parentElement!), metrics: lines.text(node.parentElement!), hardBreak: part.segment === '\n', stretchAfter: canStretchAfter(part.segment) });
        offset += part.segment.length;
      }
      return;
    }
    if (!(node instanceof HTMLElement)) return;
    if (node.matches(atomSelector)) {
      const style = getComputedStyle(node);
      points.set(offset, { node });
      tokens.push({ from: offset, to: offset + 1,
        width: node.getBoundingClientRect().width + (parseFloat(style.marginLeft) || 0) + (parseFloat(style.marginRight) || 0),
        metrics: node.tagName === 'BR' ? lines.base : lines.atom(node),
        hardBreak: node.tagName === 'BR',
      });
      offset++;
      return;
    }
    node.childNodes.forEach(visit);
  };
  root.childNodes.forEach(visit);
  return { tokens, points };
}

/** 独立只读挂载器；只操作本次插入的派生 DOM，清理时恢复原有文字节点。 */
export function mountReadOnlyLayout(root: HTMLElement, value: any) {
  const issues = inspectFreeLayout(value);
  if (issues.length) {
    const original = root.getAttribute('data-layout-error');
    const error = issues.map(issue => issue.message).join('；');
    root.setAttribute('data-layout-error',error);
    return { snapshot: (): ReadOnlyLayoutSnapshot => ({paragraphs:[],images:[],duration:0,revision:1,error}), destroy: () => {
      if (original === null) root.removeAttribute('data-layout-error'); else root.setAttribute('data-layout-error',original);
    } };
  }
  const initialStyles=new Map([root,...Array.from(root.children) as HTMLElement[]].map(element=>[element,element.getAttribute('style')]));
  const activeAttribute = root.getAttribute('data-layout-active');
  const originalError=root.getAttribute('data-layout-error');
  const originalWarning=root.getAttribute('data-layout-warning');
  root.setAttribute('data-layout-active', '');
  let cleanup: Array<() => void> = [];
  let frame = 0;
  let destroyed = false;
  let state: ReadOnlyLayoutSnapshot = { paragraphs: [], images: [], duration: 0, revision: 0 };
  const clear = () => { cleanup.reverse().forEach(restore => restore()); cleanup = []; };
  const setStyle = (element: HTMLElement, styles: Partial<CSSStyleDeclaration>) => {
    const original = element.getAttribute('style');
    Object.assign(element.style, styles);
    cleanup.push(() => { if(original===null){element.getAttribute('style');element.removeAttribute('style');}else element.setAttribute('style',original); });
  };
  const layout = () => {
    clear();
    const started = performance.now();
    const meter = createTextMeter();
    try {
      const elements = Array.from(root.children) as HTMLElement[];
      const width = root.clientWidth;
      const paragraphs: ParagraphLayout[] = [];
      const obstacles: Obstacle[] = [];
      const images: Obstacle[] = [];
      const frames: ReturnType<typeof imageFrame>[] = [];
      let overlap=false;
      root.removeAttribute('data-layout-error');
      root.setAttribute('data-layout-active','');
      let top = 0;
      value.content.forEach((block: any, index: number) => {
        if (block._type === 'freeLayoutImage') return;
        const paragraph = elements[index];
        const computed = getComputedStyle(paragraph);
        let anchoredImageBottom: number | undefined;
        value.content.forEach((image: any, imageIndex: number) => {
          if (image._type !== 'freeLayoutImage' || image.anchorKey !== block._key) return;
          const frame=imageFrame({...image,caption:image.content?.[0]?.caption},width,top);
          if(!isOverlay(image.wrap)){overlap ||= frames.some(previous=>framesOverlap(previous,frame));frames.push(frame);}
          const {left,width:imageWidth,top:imageTop,height:imageHeight}=frame;
          anchoredImageBottom=Math.max(anchoredImageBottom ?? 0,imageTop+imageHeight);
          const obstacle=imageObstacle(image,frame,width,(elements[imageIndex].querySelector('img') as HTMLImageElement | null)?.getAttribute('src') || undefined);
          images.push(obstacle);if(!isOverlay(image.wrap))obstacles.push(obstacle);
          setStyle(elements[imageIndex], { position: 'absolute', left: `${left}px`, top: `${imageTop}px`, width: `${imageWidth}px` });
          if(image.wrap.mode==='tight')setStyle(elements[imageIndex],{pointerEvents:'none'});
          const original=elements[imageIndex].style.getPropertyValue('--wxe-layout-aspect');
          elements[imageIndex].style.setProperty('--wxe-layout-aspect',String(image.size.aspectRatio));
          cleanup.push(()=>{ if(original)elements[imageIndex].style.setProperty('--wxe-layout-aspect',original);else elements[imageIndex].style.removeProperty('--wxe-layout-aspect'); });
        });
        if (block._type !== 'block') {
          const clearTop = Math.max(top,...obstacles.map(rect => rect.bottom));
          setStyle(paragraph,{marginTop:`${clearTop-top}px`});
          top=clearTop+paragraph.getBoundingClientRect().height+(parseFloat(computed.marginBottom)||0);
          return;
        }
        const lines = createLineMeter(paragraph);
        let measured: ReturnType<typeof measureParagraph>;
        let result: ParagraphLayout;
        try {
          measured = measureParagraph(paragraph, meter, lines);
          const paragraphSettings=paragraphLayoutSettings(block.layoutParagraph);
          top+=paragraphSettings.spaceBefore;
          const textAlign: HorizontalAlign = ['left','center','right','justify'].includes(block.styles?.textAlign) ? block.styles.textAlign : 'left';
          result = layoutAlignedParagraph(measured.tokens, width, top, parseFloat(computed.lineHeight), obstacles, 3 * parseFloat(computed.fontSize), lines.base,width*paragraphSettings.leftIndent,textAlign,paragraphSettings.verticalAlign,anchoredImageBottom);
        } finally { lines.destroy(); }
        paragraphs.push(result);
        // 反向插入，避免前面的文本偏移被后面的 splitText 改变；反向恢复保留 Vue 原文字节点身份。
        for (const spec of [...result.widgets].reverse()) {
          const point = measured.points.get(spec.at)!;
          const widget = createLayoutWidget(spec.breaks, spec.gap);
          if (point.node instanceof Text) {
            const text = point.node;
            const tail = text.splitText(point.offset!);
            tail.parentNode!.insertBefore(widget, tail);
            cleanup.push(() => { text.appendData(tail.data); tail.remove(); widget.remove(); });
          } else {
            point.node.parentNode!.insertBefore(widget, point.node);
            cleanup.push(() => widget.remove());
          }
        }
        top = result.bottom + (parseFloat(computed.marginBottom) || 0);
      });
      setStyle(root, { minHeight: `${Math.max(top, ...images.map(rect => rect.bottom))}px` });
      if(overlap)root.setAttribute('data-layout-warning','图片发生重叠，请调整位置。');else root.removeAttribute('data-layout-warning');
      state = { paragraphs, images, duration: performance.now() - started, revision: state.revision + 1 };
    } catch (cause) {
      clear();
      root.removeAttribute('data-layout-active');
      root.setAttribute('data-layout-error','当前内容无法完成绕排，已保留原文。');
      state = { ...state, error: String(cause), revision: state.revision + 1 };
    } finally { meter.destroy(); }
  };
  const schedule = () => {
    if (destroyed || frame) return;
    frame = requestAnimationFrame(() => { frame = 0; if (!destroyed) layout(); });
  };
  const dimensions=new WeakMap<Element,string>();
  const observer = new ResizeObserver(entries => {
    let changed=false;
    for(const entry of entries) {
      const box=entry.borderBoxSize?.[0];
      const width=box?.inlineSize ?? entry.contentRect.width;
      const height=box?.blockSize ?? entry.contentRect.height;
      const signature=entry.target===root?String(width):`${width}:${height}`;
      if(dimensions.get(entry.target)!==signature){dimensions.set(entry.target,signature);changed=true;}
    }
    if(changed)schedule();
  });
  observer.observe(root);
  root.querySelectorAll(atomSelector).forEach(element=>observer.observe(element));
  root.addEventListener('load', schedule, true);
  document.fonts.addEventListener('loadingdone', schedule);
  document.fonts.ready.then(schedule);
  schedule();
  return {
    snapshot: () => state,
    destroy: () => {
      if(destroyed)return;
      destroyed = true;
      cancelAnimationFrame(frame);
      observer.disconnect();
      root.removeEventListener('load', schedule, true);
      document.fonts.removeEventListener('loadingdone', schedule);
      clear();
      initialStyles.forEach((style,element)=>{if(style===null){element.getAttribute('style');element.removeAttribute('style');}else element.setAttribute('style',style);});
      if(originalError===null)root.removeAttribute('data-layout-error');else root.setAttribute('data-layout-error',originalError);
      if(originalWarning===null)root.removeAttribute('data-layout-warning');else root.setAttribute('data-layout-warning',originalWarning);
      if (activeAttribute === null) root.removeAttribute('data-layout-active');
      else root.setAttribute('data-layout-active', activeAttribute);
    },
  };
}
