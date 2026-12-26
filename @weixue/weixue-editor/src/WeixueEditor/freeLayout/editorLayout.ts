import { imageFrame, framesOverlap } from './imageGeometry';
import { imageObstacle, isOverlay, paragraphLayoutSettings, paragraphLayoutStyle } from './wrapping';
import { Extension } from '@tiptap/core';
import type { Node as ProseMirrorNode } from '@tiptap/pm/model';
import { Plugin, PluginKey } from '@tiptap/pm/state';
import { Decoration, DecorationSet, type EditorView } from '@tiptap/pm/view';
import { canStretchAfter, layoutAlignedParagraph, segmentTextForLayout, type HorizontalAlign, type MeasuredToken, type Obstacle, type ParagraphLayout } from './layout';
import { createLayoutWidget, createTextMeter, createLineMeter } from './domMeasurement';

export const FREE_LAYOUT_PREVIEW = 'free-layout-preview';
export interface LayoutPreview { key: string; attrs: Record<string, any> }
interface FreeLayoutState {
  preview?: LayoutPreview | null;
  decorations: DecorationSet;
  paragraphs: Array<ParagraphLayout & { key: string; pos: number }>;
  images: Array<Obstacle & { key: string }>;
  duration: number;
  revision: number;
  error?: string;
}

export const freeLayoutKey = new PluginKey<FreeLayoutState>('freeLayout');

function measureTokens(view: EditorView, node: ProseMirrorNode, pos: number, meter: ReturnType<typeof createTextMeter>, lines: ReturnType<typeof createLineMeter>) {
  const tokens: MeasuredToken[] = [];
  node.forEach((child, offset) => {
    const from = pos + 1 + offset;
    if (child.isText) {
      const dom = view.domAtPos(from + Math.min(1, child.nodeSize)).node;
      const parent = dom.nodeType === 1 ? dom as HTMLElement : dom.parentElement!;
      for (const part of segmentTextForLayout(child.text || '')) {
        tokens.push({
          from: from + part.index, to: from + part.index + part.segment.length,
          width: meter.width(part.segment, parent),
          metrics: lines.text(parent),
          hardBreak: part.segment === '\n',
          stretchAfter: canStretchAfter(part.segment),
        });
      }
    } else if (child.type.name === 'hardBreak') {
      tokens.push({ from, to: from + child.nodeSize, width: 0, hardBreak: true, metrics: lines.base });
    } else {
      const dom = view.nodeDOM(from) as HTMLElement | null;
      const style = dom ? getComputedStyle(dom) : null;
      tokens.push({ from, to: from + child.nodeSize,
        metrics: dom ? lines.atom(dom) : lines.base,
        width: (dom?.getBoundingClientRect().width || 0)
          + (parseFloat(style?.marginLeft || '') || 0) + (parseFloat(style?.marginRight || '') || 0),
      });
    }
  });
  return tokens;
}

type MeasurementCache = WeakMap<ProseMirrorNode, {tokens:MeasuredToken[];base:{ascent:number;descent:number};font:string}>;
function measureLayout(view: EditorView, cache: MeasurementCache): Omit<FreeLayoutState, 'revision'> {
  const started = performance.now();
  const decorations: Decoration[] = [];
  const paragraphs: FreeLayoutState['paragraphs'] = [];
  const images: FreeLayoutState['images'] = [];
  const meter = createTextMeter();
  try {
    view.state.doc.descendants((container, containerPos) => {
      if (container.type.name !== 'freeLayoutContainer') return true;
      const dom = view.nodeDOM(containerPos) as HTMLElement;
      const width = dom.clientWidth;
      if (!width) return false;
      const candidates: Array<{ node: ProseMirrorNode; pos: number }> = [];
      container.forEach((node, offset) => {
        if (node.type.name === 'freeLayoutImage') candidates.push({ node, pos: containerPos + 1 + offset });
      });
      const anchorCounts = new Map<string, number>();
      container.forEach(node => {
        if (['paragraph','heading'].includes(node.type.name)) anchorCounts.set(node.attrs._key,(anchorCounts.get(node.attrs._key)||0)+1);
      });
      if (candidates.some(item => anchorCounts.get(item.node.attrs.anchorKey) !== 1)) {
        decorations.push(Decoration.node(containerPos,containerPos+container.nodeSize,{'data-layout-error':'图片关联的段落不存在或存在重复身份，请重新关联'}));
        return false;
      }
      const obstacles: Obstacle[] = [];
      const frames: ReturnType<typeof imageFrame>[] = [];
      let overlap=false;
      let top = 0;
      container.forEach((node, offset) => {
        if (node.type.name === 'freeLayoutImage') return;
        const pos = containerPos + offset + 1;
        if (!['paragraph', 'heading'].includes(node.type.name)) {
          const block = view.nodeDOM(pos) as HTMLElement;
          const styles = getComputedStyle(block);
          const clearTop = Math.max(top,...obstacles.map(rect => rect.bottom));
          const gap = clearTop-top;
          decorations.push(Decoration.node(pos,pos+node.nodeSize,{style:`margin-top:${gap}px;`}));
          top = clearTop + block.getBoundingClientRect().height + (parseFloat(styles.marginBottom)||0);
          return;
        }
        const paragraph = view.nodeDOM(pos) as HTMLElement;
        const computed = getComputedStyle(paragraph);
        const lineHeight = parseFloat(computed.lineHeight) || 30;
        let anchoredImageBottom: number | undefined;
        for (const candidate of candidates.filter(item => {
          const preview=freeLayoutKey.getState(view.state)?.preview;
          return (preview?.key===item.node.attrs._key?preview.attrs.anchorKey:item.node.attrs.anchorKey)===node.attrs._key;
        })) {
          const preview=freeLayoutKey.getState(view.state)?.preview;
          const attrs=preview?.key===candidate.node.attrs._key?{...candidate.node.attrs,...preview.attrs}:candidate.node.attrs;
          const {size,wrap}=attrs;
          const frame=imageFrame({...attrs,caption:candidate.node.firstChild?.attrs.caption},width,top);
          if(!isOverlay(wrap)) {overlap ||= frames.some(previous=>framesOverlap(previous,frame));frames.push(frame);}
          const {left,width:imageWidth,top:imageTop,height:imageHeight}=frame;
          anchoredImageBottom=Math.max(anchoredImageBottom ?? 0,imageTop+imageHeight);
          const rect = imageObstacle(attrs,frame,width,candidate.node.firstChild?.attrs.src);
          if(!isOverlay(wrap))obstacles.push(rect);
          images.push({ key: candidate.node.attrs._key, ...rect });
          decorations.push(Decoration.node(candidate.pos, candidate.pos + candidate.node.nodeSize, {
            style: `position:absolute;left:${left}px;top:${imageTop}px;width:${imageWidth}px;--wxe-layout-aspect:${size.aspectRatio};`,
          }));
        }
        const font=[computed.font,computed.letterSpacing,computed.wordSpacing,computed.fontFeatureSettings,computed.fontVariationSettings].join('|');
        let measured=cache.get(node);
        if(!measured || measured.font!==font) {
          const lines=createLineMeter(paragraph);
          try {
            measured={font,base:lines.base,tokens:measureTokens(view,node,pos,meter,lines).map(token=>({...token,from:token.from-pos,to:token.to-pos}))};
            cache.set(node,measured);
          } finally {lines.destroy();}
        }
        const paragraphSettings=paragraphLayoutSettings(node.attrs.layoutParagraph);
        top+=paragraphSettings.spaceBefore;
        const textAlign: HorizontalAlign = ['left','center','right','justify'].includes(node.attrs.textAlign) ? node.attrs.textAlign : 'left';
        const layout=layoutAlignedParagraph(measured.tokens.map(token=>({...token,from:token.from+pos,to:token.to+pos})),width,top,lineHeight,obstacles,3*parseFloat(computed.fontSize),measured.base,width*paragraphSettings.leftIndent,textAlign,paragraphSettings.verticalAlign,anchoredImageBottom);
        paragraphs.push({ key: node.attrs._key, pos, ...layout,anchorTop:top-paragraphSettings.spaceBefore });
        for (const widget of layout.widgets) {
          decorations.push(Decoration.widget(widget.at, () => createLayoutWidget(widget.breaks, widget.gap), {
            side: -1, key: `${widget.at}:${widget.breaks}:${widget.gap}`, ignoreSelection: true,
          }));
        }
        top = layout.bottom + (parseFloat(computed.marginBottom) || 0);
      });
      decorations.push(Decoration.node(containerPos, containerPos + container.nodeSize, {
        'data-layout-active': '',
        ...(overlap?{'data-layout-warning':'图片发生重叠，请调整位置。'}:{}),
        style: `min-height:${Math.max(top, ...images.filter(image=>candidates.some(item=>item.node.attrs._key===image.key)).map(rect => rect.bottom))}px;`,
      }));
      return false;
    });
    return { decorations: DecorationSet.create(view.state.doc, decorations), paragraphs, images, duration: performance.now() - started };
  } finally {
    meter.destroy();
  }
}

export const FreeLayoutExtension = Extension.create({
  addGlobalAttributes:()=>[{types:['paragraph','heading'],attributes:{layoutParagraph:{default:null,
    parseHTML:element=>{try{return JSON.parse(element.getAttribute('data-layout-paragraph') || 'null');}catch{return null;}},
    renderHTML:attrs=>attrs.layoutParagraph?{'data-layout-paragraph':JSON.stringify(attrs.layoutParagraph),style:Object.entries(paragraphLayoutStyle(attrs.layoutParagraph)).map(([k,v])=>`${k}:${v}`).join(';')}:{},
  }}}],
  name: 'freeLayoutGeometry',
  addProseMirrorPlugins() {
    return [new Plugin<FreeLayoutState>({
      key: freeLayoutKey,
      state: {
        init: () => ({ decorations: DecorationSet.empty, paragraphs: [], images: [], duration: 0, revision: 0 }),
        apply: (tr, previous) => {
          const preview=tr.getMeta(FREE_LAYOUT_PREVIEW);
          if (preview !== undefined) return {...previous,preview,decorations:previous.decorations.map(tr.mapping,tr.doc)};
          return tr.getMeta(freeLayoutKey) || {...previous,decorations:previous.decorations.map(tr.mapping,tr.doc)};
        },
      },
      props: { decorations: state => freeLayoutKey.getState(state)?.decorations },
      view(view) {
        let frame = 0;
        let destroyed = false;
        let cache: MeasurementCache = new WeakMap();
        const observed=new Set<Element>();
        const dimensions=new WeakMap<Element,string>();
        const schedule = () => {
          if (destroyed || frame) return;
          frame = requestAnimationFrame(() => {
            frame = 0;
            if (destroyed || view.composing) return;
            const previous = freeLayoutKey.getState(view.state)!;
            let next: FreeLayoutState;
            try { next = { ...measureLayout(view,cache), preview: previous.preview, revision: previous.revision + 1 }; }
            catch (cause) {
              const fallback: Decoration[]=[];
              view.state.doc.descendants((node,pos)=>{if(node.type.name==='freeLayoutContainer')fallback.push(Decoration.node(pos,pos+node.nodeSize,{'data-layout-error':'当前内容无法完成绕排，已保留原文。'}));});
              next={decorations:DecorationSet.create(view.state.doc,fallback),paragraphs:[],images:[],duration:0,error:String(cause),revision:previous.revision+1};
            }
            view.dispatch(view.state.tr.setMeta(freeLayoutKey, next).setMeta('addToHistory', false));
          });
        };
        const invalidate=()=>{cache=new WeakMap();schedule();};
        const observer = new ResizeObserver(entries => {
          let changed=false,remeasure=false;
          for(const entry of entries) {
            const box=entry.borderBoxSize?.[0];
            const width=box?.inlineSize ?? entry.contentRect.width;
            const height=box?.blockSize ?? entry.contentRect.height;
            const container=entry.target===view.dom || entry.target.matches('[data-free-layout-container]');
            const signature=container?String(width):`${width}:${height}`;
            if(dimensions.get(entry.target)!==signature) {
              dimensions.set(entry.target,signature);changed=true;
              if(!entry.target.matches('.main-img'))remeasure=true;
            }
          }
          if(changed){if(remeasure)cache=new WeakMap();schedule();}
        });
        const observe=()=>{
          const next=new Set<Element>([view.dom,...view.dom.querySelectorAll('[data-free-layout-container], .normal-blank-wrapper, .WXE-latex-node, .main-img')]);
          for(const element of observed)if(!next.has(element)){observer.unobserve(element);observed.delete(element);}
          for(const element of next)if(!observed.has(element)){observed.add(element);observer.observe(element);}
        };
        observe();
        view.dom.addEventListener('load', invalidate, true);
        view.dom.addEventListener('compositionend', invalidate);
        document.fonts.addEventListener('loadingdone', invalidate);
        document.fonts.ready.then(()=>{if(!destroyed)invalidate();});
        schedule();
        return {
          update: (nextView, previous) => { observe(); if (!nextView.state.doc.eq(previous.doc) || freeLayoutKey.getState(nextView.state)?.preview !== freeLayoutKey.getState(previous)?.preview) schedule(); },
          destroy: () => {
            destroyed = true;
            cancelAnimationFrame(frame);
            observer.disconnect();observed.clear();cache=new WeakMap();
            view.dom.removeEventListener('load', invalidate, true);
            view.dom.removeEventListener('compositionend', invalidate);
            document.fonts.removeEventListener('loadingdone', invalidate);
          },
        };
      },
    })];
  },
});
