import { Extension } from '@tiptap/core';
import { Plugin, PluginKey } from '@tiptap/pm/state';
import { Mapping, ReplaceStep } from '@tiptap/pm/transform';
import { Slice, type Node as ProseMirrorNode } from '@tiptap/pm/model';
import { Decoration, DecorationSet } from '@tiptap/pm/view';
import { closeHistory, isHistoryTransaction } from '@tiptap/pm/history';
import { getParagraphNumberTarget } from '../paragraphNumberTarget';
import {
  normalizeParagraphNumber,
  paragraphNumberStyle,
  paragraphNumberStyleText,
  paragraphNumberGutterWidth,
  paragraphNumberGutterStyle,
  normalizeParagraphNumberAppearance,
  paragraphNumberLabelStyle,
  paragraphNumberTextStyle,
  type ParagraphNumberAppearance,
} from '../../utils/paragraphNumber';

function getGutterWidth(doc: ProseMirrorNode): string {
  const labels: Array<{ paragraphNumber: unknown; paragraphNumberStyle: unknown }> = [];
  doc.descendants(node => {
    if (node.isTextblock) labels.push({ paragraphNumber: node.attrs.paragraphNumber, paragraphNumberStyle: node.attrs.paragraphNumberStyle });
  });
  return paragraphNumberGutterWidth(labels);
}

function numberDecorations(doc: ProseMirrorNode): DecorationSet {
  const decorations: Decoration[] = [];
  doc.descendants((node, pos) => {
    const label = normalizeParagraphNumber(node.attrs.paragraphNumber);
    if (!node.isTextblock || label === null) return;
    decorations.push(Decoration.widget(pos + 1, view => {
      const element = view.dom.ownerDocument.createElement('span');
      element.setAttribute('data-wxe-paragraph-number-label', '');
      element.contentEditable = 'false';
      element.style.cssText = paragraphNumberStyleText(paragraphNumberLabelStyle);
      const text = view.dom.ownerDocument.createElement('span');
      text.style.cssText = paragraphNumberStyleText(paragraphNumberTextStyle(node.attrs.paragraphNumberStyle));
      text.textContent = label;
      element.append(text);
      return element;
    }, {
      key: JSON.stringify([node.attrs._key || pos, label, normalizeParagraphNumberAppearance(node.attrs.paragraphNumberStyle)]),
      side: -1,
      ignoreSelection: true,
      stopEvent: () => true,
    }));
  });
  return DecorationSet.create(doc, decorations);
}

declare module '@tiptap/core' {
  interface Commands<ReturnType> {
    paragraphNumber: {
      setParagraphNumber: (value: string, appearance?: ParagraphNumberAppearance | null) => ReturnType;
      unsetParagraphNumber: () => ReturnType;
    };
  }
}

export const ParagraphNumber = Extension.create({
  name: 'paragraphNumber',

  addGlobalAttributes() {
    return [{
      // 保留段落转标题后再转回正文时的编号；工具栏只对普通正文开放。
      types: ['paragraph', 'heading', 'blockquote'],
      attributes: {
        paragraphNumber: {
          default: null,
          keepOnSplit: false,
          parseHTML: element => normalizeParagraphNumber(element.getAttribute('data-paragraph-number')),
          renderHTML: attributes => {
            const label = normalizeParagraphNumber(attributes.paragraphNumber);
            return label === null ? {} : {
              'data-paragraph-number': label,
              class: 'WXE-numbered-paragraph',
              style: paragraphNumberStyleText(paragraphNumberStyle(label, attributes.paragraphNumberStyle)),
            };
          },
        },
        paragraphNumberStyle: {
          default: null,
          keepOnSplit: false,
          parseHTML: element => {
            try { return normalizeParagraphNumberAppearance(JSON.parse(element.getAttribute('data-paragraph-number-style') || 'null')); }
            catch { return null; }
          },
          renderHTML: attributes => {
            const appearance = normalizeParagraphNumberAppearance(attributes.paragraphNumberStyle);
            return normalizeParagraphNumber(attributes.paragraphNumber) !== null && appearance
              ? { 'data-paragraph-number-style': JSON.stringify(appearance) } : {};
          },
        },
      },
    }];
  },

  addCommands() {
    return {
      setParagraphNumber: (value, appearance) => ({ state, tr, dispatch, editor }) => {
        const label = normalizeParagraphNumber(value);
        const target = getParagraphNumberTarget(state);
        if (!editor.isEditable || !target || label === null) return false;
        const style = normalizeParagraphNumberAppearance(appearance === undefined ? target.node.attrs.paragraphNumberStyle : appearance);
        if (dispatch && (target.node.attrs.paragraphNumber !== label
          || JSON.stringify(target.node.attrs.paragraphNumberStyle) !== JSON.stringify(style))) {
          closeHistory(tr).setNodeMarkup(target.pos, undefined, { ...target.node.attrs, paragraphNumber: label, paragraphNumberStyle: style });
        }
        return true;
      },
      unsetParagraphNumber: () => ({ state, tr, dispatch, editor }) => {
        const target = getParagraphNumberTarget(state);
        if (!editor.isEditable || !target) return false;
        if (dispatch && target.node.attrs.paragraphNumber !== null) {
          closeHistory(tr).setNodeMarkup(target.pos, undefined, { ...target.node.attrs, paragraphNumber: null, paragraphNumberStyle: null });
        }
        return true;
      },
    };
  },

  addProseMirrorPlugins() {
    const key = new PluginKey<{ width: string; decorations: DecorationSet }>('paragraphNumberSplit');
    return [new Plugin({
      key,
      state: {
        init: (_config, state) => ({ width: getGutterWidth(state.doc), decorations: numberDecorations(state.doc) }),
        apply: (tr, previous) => tr.docChanged ? { width: getGutterWidth(tr.doc), decorations: numberDecorations(tr.doc) } : previous,
      },
      props: {
        attributes: state => ({ style: paragraphNumberStyleText(paragraphNumberGutterStyle(key.getState(state)?.width || '0em')) }),
        decorations: state => key.getState(state)?.decorations || null,
        transformPasted(slice) {
          if (slice.openStart > 1 || slice.openEnd > 1) return slice;
          let numbered = false;
          slice.content.forEach(node => {
            if (node.isTextblock && normalizeParagraphNumber(node.attrs.paragraphNumber) !== null) numbered = true;
          });
          // 带编号的文本块作为完整段落粘贴，避免开放 slice 与目标段落合并时丢失属性。
          return numbered ? new Slice(slice.content, 0, 0) : slice;
        },
        transformPastedHTML(html) {
          if (!html.includes('data-paragraph-number')) return html;
          const template = document.createElement('template');
          template.innerHTML = html;
          // 阅读视图的装饰编号不能被粘贴成正文；将阅读视图的块恢复为段落标签。
          template.content.querySelectorAll('[data-wxe-paragraph-number-label]').forEach(label => label.remove());
          template.content.querySelectorAll('div[data-paragraph-number]').forEach(block => {
            const heading = Array.from(block.classList).find(name => /^WXE-block-h[1-6]$/.test(name));
            const paragraph = document.createElement(heading ? heading.slice('WXE-block-'.length) : 'p');
            Array.from(block.attributes).forEach(attribute => paragraph.setAttribute(attribute.name, attribute.value));
            paragraph.append(...Array.from(block.childNodes));
            block.replaceWith(paragraph);
          });
          return template.innerHTML;
        },
      },
      appendTransaction(transactions, _oldState, newState) {
        const tr = newState.tr;
        transactions.forEach((transaction, transactionIndex) => {
          if (isHistoryTransaction(transaction)) return;
          transaction.steps.forEach((step, stepIndex) => {
            // Tiptap 2 的段中 splitBlock 没有使用 keepOnSplit；只修正结构拆分，
            // 不处理普通粘贴，也不改写撤销/重做恢复出来的编号。
            if (!(step instanceof ReplaceStep) || !(step as any).structure
              || step.from !== step.to || step.slice.openStart !== 1
              || step.slice.openEnd !== 1 || step.slice.content.childCount !== 2) return;
            const right = step.slice.content.lastChild;
            if (right?.type.name !== 'paragraph' || normalizeParagraphNumber(right.attrs.paragraphNumber) === null) return;
            const mapping = new Mapping(transaction.mapping.maps.slice(stepIndex + 1));
            transactions.slice(transactionIndex + 1).forEach(later => mapping.appendMapping(later.mapping));
            // 映射段内位置，避免补 _key 的 setNodeMarkup 把段落边界标为删除。
            const mapped = mapping.mapResult(step.from + 2, 1);
            if (mapped.deleted) return;
            const $pos = tr.doc.resolve(mapped.pos);
            const node = $pos.parent;
            if (node.type.name === 'paragraph' && node.attrs.paragraphNumber === right.attrs.paragraphNumber) {
              tr.setNodeMarkup($pos.before(), undefined, { ...node.attrs, paragraphNumber: null, paragraphNumberStyle: null });
            }
          });
        });
        return tr.docChanged ? tr : null;
      },
    })];
  },
});
