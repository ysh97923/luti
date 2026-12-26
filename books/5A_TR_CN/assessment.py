"""Chinese Pearson 5A assessment papers. Pair by document and printed number."""
import re
from collections import Counter
from pathlib import Path
import common_5a as c


# Concise results transcribed from the paired marking guides.  Each row starts
# immediately after that paper's MC section. A | separates printed subparts.
# @n references the nth embedded solution diagram in that question.
RESULTS = {
    '1.2': ['40°', '2', '6 cm', '11 cm'],
    '1.3': ['111°', '38°', '28°', 'AC 是該圓的一條直徑。', 'AB 不是該圓的一條直徑。'],
    '1.4': ['4 cm', '144°', '9 cm', '30°', '75°'],
    '1.5': ['34°', '83°', '120°|83°', '37°'],
    '1.6': ['ABCD 是一個圓內接四邊形。', 'A、B、E 和 D 共圓。', 'A、B、C 和 D 共圓。',
            'ABCD 是一個圓內接四邊形。', 'DCFE 是一個圓內接四邊形。'],
    '1': ['140°', 'QO ∥ RS', 'O、B、C 和 D 共圓。', '88°'],
    '2.1': ['52°', 'BC 是圓於 B 的切線。', '35°', r'$\frac{20}{9}$ cm'],
    '2.2': ['22 cm', '64°|64°', '56°', '41°'],
    '2.3': ['TC 是圓於 C 的切線。', '74°', '△ABT ∼ △BCT|8 cm'],
    '2': ['BC 是圓於 B 的切線。', '20|8', 'FC 是圓於 C 的切線。', 'TA ∥ BC|△TAB 是一個等邊三角形。'],
    '3.1A': [r'$-2\le x\le 4$ @1|4', r'$-6<x\le -\frac{27}{14}$ @1|–5'],
    '3.1BC': [r'$x<\frac{33}{7}$ 或 $x>11$ @1|$11<x\le 12$',
              r'$x\le -4$ 或 $x>\frac{119}{23}$ @1|9 個', '6、7、8、9 和 10'],
    '3.2': [r'$x<-5$ 或 $x>2$', r'$-\frac{1}{2}\le x\le 3$', r'$-7\le x\le 2$', '除 x = –10 以外的所有實數 x'],
    '3.3': [r'$x\le -2$ 或 $x\ge 4$', r'$x<-2$ 或 $x>\frac{1}{3}$', '所有實數 x'],
    '3.4': ['16', '4', r'$0<r\le 1$'],
    '3': ['$x>4$|所有實數 x', '對於所有實數 k，拋物線與直線總相交於兩個相異點。',
          r'$-\frac{13}{12}<p<-1$ 或 $p>1$', r'$\$(-3n^{2}+206n-40)$|19 個手袋',
          r'$(4x^{2}-74x+300)$ m²|$20.5\le BC\le 22$（單位為 m）'],
    '4.1': ['@1', r'$2x-7y+5\le 0$|是', '$7x-3y>4$|5'],
    '4.2': ['@1', r'$\begin{cases}x\ge 0\\2x-5y\le 10\\4x+3y\le 12\end{cases}$', '@1|17 個'],
    '4.3': ['極大值為 11，極小值為 –32。', '@1|極大值為 13，極小值為 –35。',
            '極大值為 5，極小值為 –7.5。|極大值為 5，極小值為 –6。'],
    '4.4': [r'$\begin{cases}x+y\le 1000\\x\ge 3y\\x\ge 0\\y\ge 0\end{cases}$|@1|750 L 液化石油氣及 250 L 液化氫氣，每星期的最大利潤是 \$27 500。',
            r'$\begin{cases}x\ge 5\\y\le 20\\y\le 2x\\2x+y\le 48\\x,y\in\mathbb{Z}_{\ge 0}\end{cases}$|@1|14 件紅襯衣和 20 件白襯衣。'],
    '4': [r'$\begin{cases}5x+3y<15\\3x+4y\le 12\\x,y\in\mathbb{Z}_{\ge 0}\end{cases}$|極大值為 3，極小值為 –4。',
          r'$L_3:x=2$，$L_4:y=-3$|$\begin{cases}2x-y+1\ge 0\\2x+3y+9\ge 0\\x\le 2\\y\ge -3\end{cases}$|極大值為 $\frac{15}{2}$，極小值為 –12。',
          r'$\begin{cases}x+y\le 100\\y\le 4x\\x\ge 0\\y\ge 40\end{cases}$|@1|不同意，最大盈利是 \$6800。|\$6500'],
    '5.1A': ['7.77 cm²|32.0 cm²', '9.53', '62.9 cm²', '5.80 cm²'],
    '5.1B': ['26.7 cm²', '6.90', '25.9 cm²'],
    '5.2': ['14.8', '107°', '8.72 cm|26.7 cm²', 'x = 28.8°，y = 16.4'],
    '5.3': ['5.70', '86.3°|銳角三角形', '225°', '17.1 cm|46.5°'],
    '5.4A': ['52°|19°', '23.7 m', '83.8 m', '34.1°|35.9 m'],
    '5.4B': ['329°|S31°E|303°', 'N67.7°W', '15.6 km', '85.5 m|230°'],
    '5': ['6.06 cm|34.9 cm²', '5.03 cm|4.84 cm', '71.5 m|17.1°', '205 m|73.4 m', '60.6 m|36.2 m'],
    '6.1': ['13.6 cm|21.6°', '59.0°|29.0°', '94.2 cm|29.7°'],
    '6.2': ['63.4°|68.2°', r'$\frac{16}{5}$ cm|$\frac{16}{25}$|同意。'],
    '6.3': ['57.1 m|57.7°', 'AD = 46.8 cm，CD = 21.5 cm|29.6°', '39.0 m|29.4°'],
    '6': ['19.5 cm|81.3°', 'AF = 13.4 cm，DF = 20.9 cm|56.2°', '82.4 cm²',
          '98.9 m|40.6°', '46.2°|(i) 73.8°\n(ii) 是，交角超過 80°。'],
    'PaperI': [r'$x\ge \frac{26}{3}$|9', r'$(x-1)(9x-1)$|$x\le \frac{1}{9}$ 或 $x\ge 1$',
               r'$\begin{cases}4x-6y\le 21\\5x+4y\le 9\\x\ge -3\end{cases}$',
               '@1|極大值為 4，極小值為 –16。', '41°', '△ABE ∼ △CDE，BE = 30 cm|是，AC 是該圓的直徑。',
               '∠QOR = 80°，∠PRQ = 32°', '89.8 cm²', r'$\frac{8}{17}$|$\sin A=\frac{15}{17}$，$\sin C=\frac{84}{85}$',
               '$-11<k<1$|7.5', '(i) 92.0 m\n(ii) 77.2 m|59.1 m|190°',
               'OBMD 是一個圓內接四邊形。|∠MCD = ∠MDC|同意，E 是 AC 的中點。',
               '11.5 cm|(i) △ABD\n(ii) 78.5°\n(iii) 113 cm³'],
    'PaperI_2025': [r'$-5\le x<-\frac{21}{8}$|–3', r'$\frac{-3-\sqrt{5}}{2}<x<\frac{-3+\sqrt{5}}{2}$',
                    '$-1<q<3$', 'P(2, 3)、Q(6, 7)、R(14, 0)、S(4, 0)|(i) 26\n(ii) 4', '32°|106°',
                    '∠TCA = 41°，∠DTB = 82°', '(i) Q、Y、X 和 B 共圓。\n(ii) Q、Z、C 和 Y 共圓。|同意，X、Y 和 Z 共線。',
                    '95.7°', '76.8 cm', '285 km|N18.6°E',
                    r'$\begin{cases}x+y\le 5\\2x+y\ge 7\\y\ge 0\end{cases}$|同意，總生產成本不可能少於 \$4000。',
                    r'△BAD、△ACD 及 △BCA|$\frac{841}{21}$ cm', '16.7 cm|38.7°|(i) 9.62 cm\n(ii) 259 cm³'],
    'PaperII': [], 'PaperII_2025': [],
}

DRAW = re.compile(r'\[\[DRAWING(?: ([^\]]*))?\]\]')
IMG = re.compile(r'\[\[IMG:([^\]]+)\]\]')
NUM = re.compile(r'^((?:\[\[(?:DRAWING|IMG:)[^\]]*\]\]\s*)*)(\d{1,2})\.(?!\d)\s*(.*)$', re.S)
OPT = re.compile(r'(?m)(?:^|\t+)\s*([A-D])\.[ \t]*')
FOOTER = re.compile(r'^[~\-\s]*全卷完|^[甲乙]部\s*\(|^建議題解|^下列每題|^佔分')
RANGE = re.compile(r'(.+)。\((\d+)\s*[–‒-]\s*(\d+)\)')
# Floats anchored in a blank paragraph immediately above their question,
# except for the following figures anchored AFTER the draw-on grid exercise.
AFTER = {('4.2', 4), ('4.3', 3), ('4.4', 3), ('5.3', 5)}

# Normalized original Word-PDF coordinates, from the page grids. A few Word
# groups have a negative clipping origin. The graph labels are separate text
# boxes outside the bitmap, so recover each as one complete labelled figure.
CROPS = {
    '005': ('1_Section_2_Quiz_C', 3, [706,75,917,215]),
    '010': ('1_Section_3_Quiz_C', 2, [606,302,894,442]),
    '013': ('1_Section_3_Quiz_C', 3, [610,483,948,633]),
    '014': ('1_Section_4_Quiz_C', 1, [681,314,875,454]),
    '022': ('1_Section_5_Quiz_C', 2, [705,70,899,218]),
    '023': ('1_Section_5_Quiz_C', 2, [598,456,902,605]),
    '038': ('1_Test_C', 2, [656,63,884,220]),
    '044': ('2_Section_1_Quiz_C', 1, [694,301,912,496]),
    'graph_1': ('3_Section_2_Quiz_C', 1, [126,290,543,473]),
    'graph_2': ('3_Section_2_Quiz_C', 1, [126,590,528,793]),
    'graph_3': ('3_Section_2_Quiz_C', 2, [126,91,494,294]),
    'graph_4': ('3_Section_2_Quiz_C_Marking', 1, [126,500,510,670]),
    'graph_5': ('3_Section_2_Quiz_C_Marking', 2, [168,330,554,506]),
    'graph_6': ('3_Section_2_Quiz_C_Marking', 3, [126,130,460,298]),
    'graph_7': ('3_Section_2_Quiz_C_Marking', 3, [126,509,520,679]),
    'graph_8': ('3_Test_C', 1, [574,714,861,896]),
}


def recover_diagrams():
    from crop_3x_tool import set_source, smart_crop_3x
    root = Path(c.WS_DIR)/'cont_kit'/'docx_pdfs'
    for tag, (paper, page, rect) in CROPS.items():
        set_source(str(root/f'cont_kit_5A0{paper}.pdf'))
        path = Path(c.RAW_MEDIA_DIR)/f'vec_cont_kit_{tag}.png'
        # Remove the adjacent answer checkbox right below the x-axis.
        erase = [[828,850,875,910]] if tag == 'graph_8' else None
        info = smart_crop_3x(page, rect, str(path), pad=18, auto_expand=False, erase_rects=erase)
        if min(info['ink_margins']) < 4:
            print('EDGE_CLIP_RISK', tag, info['ink_margins'])


def restore_arcs(text):
    # Equation Editor dropped the marks above pairs in these SIX questions.
    # Only touch the math spans from the source, not the plain chord options.
    def span(m):
        return re.sub(r'(?<![A-Z{])(?:AB|BC|CA|CD|DC|AD|DA|PQ|QR)(?![A-Z}])',
                      lambda x: r'\overset{\frown}{'+x[0]+'}', m[0])
    return re.sub(r'\$[^$\n]+\$', span, text)


def blocks(key):
    lines = []
    for b in c.load_draft(key)['blocks']:
        if 'text' in b:
            lines.append(b['text'].replace('[[DRAWING 非基礎]]', '').replace('[[DRAWING]]', '')
                         .replace('(把答案寫在預留的空位內。)', '').strip())
        else:
            rows = b['rows']
            if not rows[0][0].startswith('評分標準'):
                for row in rows:
                    lines.append(' ｜ '.join(cell for cell in row if not re.fullmatch(r'\d[MA]', cell)).rstrip(' ｜'))
    return [x for x in lines if x]


def headings(key, lines):
    head = [DRAW.sub('', x).strip() for x in lines[:2]]
    if key.startswith('term_exam'):
        code = key.split('_Exam_')[-1][:-2]
        return code, ' '.join(' '.join(head).split())
    code = key.split('5A0')[-1].removesuffix('_C').replace('_Section_', '.').removesuffix('_Quiz').removesuffix('_Test')
    title = head[0]
    if '.' not in code:
        title += ' · ' + head[1]
    elif code == '3.1BC':
        title += head[1]
    return code, ' '.join(title.split()).replace(r'$(\frac{1}{2}absinC)$', '(½ab sin C)')


def sections(code, lines, marking=False):
    chunks, qn = {}, 0
    shared, instructions = '', {}
    for i, line in enumerate(lines):
        if FOOTER.match(line):
            continue
        if not marking and qn == 0 and ('除特別' in line):
            shared = line.strip('()')
            continue
        if not marking and (m := RANGE.fullmatch(line)):
            for j in range(int(m[2]), int(m[3])+1):
                instructions[j] = m[1]+'。'
            continue
        if not marking and code == '3.2' and line.count('[[IMG:') == 2:
            # One blank coordinate grid under each of questions 4 and 5.
            left, right = IMG.finditer(line)
            chunks[4].append(left.group())
            chunks[5].append(right.group())
            continue
        for x in re.split(r'\t+(?=\d{1,2}\.\t)', line):
            m = NUM.match(x)
            if m:
                qn = int(m[2])
                assert qn == len(chunks)+1, (code, qn, chunks.keys())
                body = (m[3],m[1]) if marking and code.startswith('PaperII') else (m[1],m[3])
                chunks[qn] = [s for s in (shared, instructions.get(qn), *body) if s]
            elif not marking and not DRAW.sub('', IMG.sub('', x)).strip() and (code, qn) not in AFTER and i+1<len(lines) and NUM.match(lines[i+1]):
                lines[i+1] = x + lines[i+1]
            elif qn:
                chunks[qn].append(x)
    return {n: '\n'.join(v) for n, v in chunks.items()}


def preprocess(text, marking):
    def label(m):
        note = (m[1] or '').strip()
        if re.match(r'^(\d[AM]|任何|只有|給|接受|非基礎)', note):
            return ''
        if note.startswith('在這陰影'):
            return note
        return m[0]
    text = DRAW.sub(label, text)
    # The 5A Chinese MTEF decoder retains Chinese connectors in expressions.
    # Only the arc notation is still flagged as unknown; c.clean maps it to
    # overset/frown. Preserve any remaining unrecognised equation flags.
    text = re.sub(r'(\$[^$\n]*⌢[^$\n]*\$)\[\[CHECK\]\]', r'\1', text)
    text = re.sub(r'(?<!\\)\$(?=(?:\d+(?: \d{3})*|P)\s*[。；，、\u4e00-\u9fff])', '⟪HKD⟫', text)
    text = re.sub(r'\(\s*\d+\s*分\s*\)', '', text)
    text = re.sub(r'(?<=\]\])(?=\([a-d]\)\s)', '\n', text)
    text = re.sub(r'(?m)^([ \t]*)(\([a-d]\))\s*', r'\2 ', text)
    if marking:
        text = re.sub(r'(?m)(?:\t+ *|^| +(?=\d[AM] *$))(?:[12345][AM](?=\s|\+|$)|給任何一項|給所有項|給兩項|給全部|給每|給一|只給|接受下列).*$', '', text)
        text = re.sub(r'(?m)\t{3,} *[1-4] *$', '', text)
        text = re.sub(r'(?m)^ *\(準確至三位有效數字\)\s*$', '', text)
        text = text.replace(' ()','').replace('角界', '周界')
        text = re.sub(r'外角 = 內對角\s+1$', '（外角 = 內對角）', text)
        text = re.sub(r'同弓形內的圓周角\s+1\s+的逆定理', '（同弓形內的圓周角的逆定理）', text)
        text = re.sub(r'的\s+交錯弓形的圓周角的逆定理\s+1\s+切線。', '的切線。（交錯弓形的圓周角的逆定理）', text)
    return text.strip()


def parse_paper(key):
    mk = key + '_Marking'
    qlines, mlines = blocks(key), blocks(mk)
    code, title = headings(key, qlines)
    stem = sections(code, qlines)
    key_letters = {}
    if code.startswith('PaperII'):
        idx = [i for i, s in enumerate(mlines) if re.match(r'^1\.\s*[A-D]$', s)]
        assert len(idx) == 2
        key_letters = {int(m[1]): m[2] for s in mlines[:idx[1]] if (m:=re.fullmatch(r'(\d+)\.\s*([A-D])',s))}
        assert len(key_letters) == 36
        mlines = mlines[idx[1]:]
    marking = sections(code, mlines, True)
    if code == 'PaperI_2025':
        # The floating view of the pyramid precedes its question number.
        fig = '[[IMG:HKDSE_MIA3E_5A_Term_Exam_PaperI_2025_C_Marking__image48.png]]'
        assert fig in marking[7]
        marking[7] = marking[7].replace(fig, '')
        marking[8] = fig + '\n' + marking[8]
    assert stem.keys() == marking.keys(), (code, stem.keys(), marking.keys())
    nmc = len(stem) - len(RESULTS[code])
    if not code.startswith('Paper'):
        assert nmc == int(next(re.search(r'– (\d+)\)', x)[1] for x in qlines if '下列每題' in x))
    items = []
    for n, raw in stem.items():
        flags = set()

        def clean(s):
            cleaned, fs = c.clean(s)
            flags.update(fs)
            if '[[DRAWING ' in s:
                flags.add('VECTOR_DRAWING_CHECK')
            return cleaned.replace('⟪HKD⟫', r'\$')

        q, sol = preprocess(raw, False), preprocess(marking[n], True)
        if (code == '1.4' and n in (1,2,4)) or (code == '1' and n in (4,6,7)):
            q, sol = restore_arcs(q), restore_arcs(sol)
            if code == '1.4' and n == 1:
                sol = sol.replace('∴\tACB :', '∴\t∠ACB :')
        if code == '3.2' or (code,n) == ('3',4):
            tag = n if code == '3.2' else 8
            def graph(s):
                assert len(IMG.findall(s)) == 1
                return IMG.sub(f'[[IMG:vec_cont_kit_graph_{tag}.png]]', DRAW.sub('',s))
            if tag in (1,2,3,8):
                q = graph(q)
            else:
                sol = graph(sol)
        if (code,n) in {('1.5',5),('1.5',6),('PaperI_2025',5)}:
            # White, empty OLE spacers (rId35/40/45/50 and rId67).
            sol = re.sub(r'\[\[IMG:[^\]]+__olepreview_rId(?:35|40|45|50|67)\.png\]\]', '', sol)
        if (code, n) == ('1.5', 2):
            # Off-page GeoGebra scratch image, absent from the published paper.
            q = q.replace('[[IMG:5A01_Section 5 Quiz_C__image2.png]]','')
        if (code, n) == ('1.4', 6):
            sol = sol.replace(r'BC ⌢}\frac{\angle BOC}', r'BC ⌢} \\ \frac{\angle BOC}')
            sol = sol.replace(r'(24+6) cm}\angle BOC', r'(24+6) cm} \\ \angle BOC')
        if (code, n) == ('PaperI', 5):
            sol = sol.replace(r'{x}=1\angle BCD=x', r'{x}=1 \\ \angle BCD=x')
        if (code, n) == ('5.1A', 3):
            # Floating anchors are in reverse order: the triangle is (a).
            pics = list(IMG.finditer(q))
            q = q[:pics[0].start()]+'(a) '+pics[1][0]+'\n(b) '+pics[0][0]
        if (code, n) == ('PaperII', 6):
            # Word stores the right-hand image first in both rows (PDF p.2).
            pics = list(IMG.finditer(q))
            q = q[:pics[0].start()] + '\n'.join(f'{k}. {pics[j][0]}' for k,j in zip('ABCD',(1,0,3,2)))
        if (code, n) == ('PaperI_2025', 4):
            q = q.replace('\n求 A =', '\n(i) 求 A =')
        if (code, n) == ('PaperI_2025', 10):
            sol = re.sub(r'(\[\[IMG:[^\]]+image66\.png\]\])\s*\(b\)\s*', r'(b) \1 ', sol)
        if (code, n) == ('PaperI_2025', 13):
            q = re.sub(r'(\[\[IMG:[^\]]+\]\])\s*\(c\)\s*', r'(c) \1 ', q)
        if (code, n) == ('6', 8):
            flags.add('SOURCE_UNIT_CONFLICT')
        if (code, n) == ('6.3', 3):
            flags.add('SOURCE_ANGLE_CONFLICT')
        options, correct = None, None
        if n <= nmc:
            parts = OPT.split(q)
            assert parts[1::2] == list('ABCD'), (code,n,q)
            options = [clean(x.strip()) for x in parts[2::2]]
            assert all(options), (code, n, options)
            q = parts[0]
            ans, sol = sol.split('\n', 1)
            ans = ans.strip()
            assert ans in list('ABCD') and key_letters.get(n,ans)==ans, (code,n,ans)
            correct = 'ABCD'.index(ans)+1
        else:
            ans = RESULTS[code][n-nmc-1]
            if '|' in ans:
                ans = '\n'.join(f'({letter}) {val}' for letter, val in zip('abcd',ans.split('|')))
            figs = IMG.findall(sol)
            ans = re.sub(r'@(\d+)', lambda m: '⟦IMG:'+figs[int(m[1])-1]+'⟧', ans)
        q, sol = clean(q.strip()), clean(sol.strip())
        if (code, n) in {('4.3',5), ('5',9), ('4.4',3), ('4.4',4), ('4',8)}:
            # The trailing illustration is shared, or a grid for the graph in (b).
            before, fig = q.rsplit('⟦IMG:', 1)
            anchor = '\n(a)' if code in {'4.3', '5'} else '\n(c)'
            q = before.rstrip().replace(anchor, '\n⟦IMG:' + fig + anchor, 1)
        if (code, n) == ('4.4', 4):
            sol = re.sub(r'(在這陰影區域內，.*?⟧)\s*\(b\)', r'(b) \1', sol)
        if (code, n) in {('5.4B', 3), ('5', 9)}:
            # Keep the shared diagram when the builder splits the analyses.
            intro, body = sol.split('\n(a)', 1)
            sol = '(a) ' + intro + body
        if (code, n) == ('6', 8):
            # The OLE symbol before ABP is broken even in the marking PDF.
            sol = sol.replace(r'=2\times ABP 的面積', r'=2\times \triangle ABP 的面積')
            flags.discard('CHECK_REMOVED')
        assert q and sol and ans, (code,n,q,sol,ans)
        assert re.findall(r'^\(([a-d])\)',q,re.M) == re.findall(r'^\(([a-d])\)',ans,re.M), (code,n,q,ans)
        assert re.findall(r'^\(([a-d])\)',q,re.M) == re.findall(r'^\(([a-d])\)',sol,re.M), (code,n,q,sol)
        items.append(dict(orig=str(n), level='', qtype='single_choice' if correct else 'short_answer',
                          stem=q, options=options, correct=correct, answer=ans, analysis=sol, page=None,
                          answer_page=None, flags=sorted(flags), qkey=key, akey=mk, skey=mk))
    return dict(leaf_key=code, title=title, items=items)


def main():
    recover_diagrams()
    sources = c.load_sources()
    for mod in ('cont_kit','term_exam'):
        docs = sorted(s['key'] for s in sources if s['module']==mod and s['role']=='question')
        if mod == 'term_exam':
            docs.sort(key=lambda key: ('2025' in key, 'PaperII' in key))
        leaves = [dict(parse_paper(doc),order=i) for i,doc in enumerate(docs,1)]
        assert len(leaves) == (32 if mod=='cont_kit' else 4)
        c.write_leaves(mod,leaves)
        items = [it for leaf in leaves for it in leaf['items']]
        print(mod, len(items), Counter(i['qtype'] for i in items), Counter(f for i in items for f in i['flags']))
    print('PUA', c.PUA_LOG)


if __name__ == '__main__':
    main()
