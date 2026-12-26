import landscapeUrl from './landscape.svg';

const span = (key: string, text: string, marks: string[] = []) => ({
  _type: 'span', _key: key, text, marks,
});

/** 固定身份与尺寸的验证输入；每次重置获得独立对象。 */
export function createFreeLayoutFixture(): any[] {
  return [{
    _type: 'freeLayoutContainer', _key: 'layout-fixture', _version: 1,
    content: [
      {
        _type: 'block', _key: 'layout-title', style: 'h2', markDefs: [],
        children: [span('title-text', 'Reading beside a picture')],
      },
      {
        _type: 'freeLayoutImage', _key: 'layout-picture', _version: 1,
        anchorKey: 'layout-paragraph-1',
        placement: { xRatio: 0.35, offsetY: 36 },
        size: { widthRatio: 0.3, aspectRatio: 1.5 },
        wrap: { mode: 'rectangular-both', margin: { top: 12, right: 16, bottom: 12, left: 16 } },
        content: [{
          _type: 'image', _key: 'landscape-image', src: landscapeUrl,
          asset: null, caption: '', display: 'block', alignment: 'center',
          width: '100%', height: 'auto',
        }],
      },
      {
        _type: 'block', _key: 'layout-paragraph-1', style: 'normal', markDefs: [],
        children: [
          span('intro', 'Many people enjoy reading stories with pictures. The words should flow from the left side of the picture to the right side, then continue on the next line. '),
          span('emphasis', 'This is one continuous paragraph. ', ['strong']),
          span('before-blank', 'Choose the missing word '),
          { _type: 'normalBlank', id: 'layout-blank-1' },
          span('after-blank', ' and keep reading. Moving the picture must not split this paragraph into separate text boxes. The line below the picture should use the full width again. '),
          span('hard-break', '\nThis is an intentional line break. Words and marks must survive saving and loading.'),
        ],
      },
      {
        _type: 'block', _key: 'layout-paragraph-2', style: 'normal', markDefs: [],
        children: [
          span('chinese', '这里是一段连续的中文正文。图片可以移动到中间，文字应该先从图片左边读到右边，再继续下一行。输入中文时，不能重复提交、丢失文字或让光标跳到其他段落。公式 '),
          { _type: 'latexFormula', _key: 'layout-formula', latex: 'a^2+b^2=c^2', displayMode: 'inline', subject: 'math', title: '', source: 'manual', styles: {} },
          span('after-formula', ' 作为完整的行内对象保留。图片不再占用当前行时，文字会恢复整行排版。'),
        ],
      },
      {
        _type: 'block', _key: 'layout-paragraph-3', style: 'normal', markDefs: [],
        children: [span('ending', 'The final paragraph remains editable. Try selecting text across the picture, using the arrow keys, adding a new sentence, and undoing the edit.')],
      },
    ],
  }];
}
