"""Pearson 5A Chinese worksheets. Keep the teacher version as the page source.
Use its unfilled twin to separate prompts from overprinted answers.
"""
import collections
import json
import re
from pathlib import Path


import common_5a as c
from docx_extract import extract_docx
from weixue_builder import clean_pua_chars, strip_leaked_exam_headers

ROOT = Path(c.ROOT)
WS = Path(c.WS_DIR)
CFG = json.loads(Path(c.MANIFEST_PATH).read_text(encoding="utf8"))
SOURCES = CFG["sources"]
BASE = ROOT / CFG["base_dir"]
STUDENT = {Path(d['path']).stem: BASE / d['path'] for d in CFG['skipped']}
IMG = re.compile(r"\[\[IMG:[^\]]+?\]\]")
DRAW = re.compile(r"\[\[DRAWING(?:\s((?:[^\[\]]|\[\[.*?\]\])*)?)?\]\]", re.S)
NUM = re.compile(r"(?<![\da-zA-Z.])(\d{1,2})\.(?![a-zA-Z\d])")
RANGE = re.compile(r"[(（]\s*(\d+)\s*[–-]\s*(\d+)\s*[)）]|在第\s*(\d+)\s*[–-]\s*(\d+)\s*題[，,]")
ANSNUM = re.compile(r"(?:^|(?<=\t)|(?<= ))(\d{1,2}\.(?:\d(?=\t)|(?=\s|$)))")
PART = re.compile(r"(?m)^\(([a-h])\)\s*")
IMG_TAG = re.compile(r"⟦IMG:[^⟧]+⟧")


def student(src):
    alt = src['label'].removesuffix('_TE')
    choices = [alt] if alt != src['label'] else [alt.replace('_TE_', suf) for suf in ['_SE_', '_']]
    p = next(STUDENT[s] for s in choices if s in STUDENT)
    cache = WS / src['module'] / 'prompt_cache' / f'{p.stem}.json'
    if not cache.exists() or p.stat().st_mtime > cache.stat().st_mtime:
        cache.parent.mkdir(parents=True, exist_ok=True)
        d = extract_docx(str(p), c.RAW_MEDIA_DIR)
        cache.write_text(json.dumps(d, ensure_ascii=False), encoding='utf8')
    return json.loads(cache.read_text(encoding='utf8'))['blocks']


def tagfree(s):
    return DRAW.sub('', s).strip()


def plain(s):
    return IMG.sub('', tagfree(s)).strip()


def sec_code(s):
    m = re.search(r"5A0(\d)_0([1-6][ABC]*|1&02)c", s)
    return f"{m[1]}.{m[2]}".replace('&02', '及1.2').replace('BC', 'B及C')


def heading(s):
    return re.sub(r'\s+', '', s).replace(r'$(\frac{1}{2}absinC)$', '（½ab sin C）')


def norm(s):
    return re.sub('[^0-9A-C.]', '', s)


def split_raw(blocks):
    """Unfold tables with questions in parallel columns, retaining cell paragraphs."""
    for b in blocks:
        if 'text' in b:
            yield from DRAW.sub(lambda m:m[0].replace('\n',' '), b['text']).splitlines()
            continue
        rows = b['rows']
        if len(rows) > 1 and any(re.fullmatch(r'\d+\.', tagfree(cell)) and '\n' not in cell for cell in rows[0]):
            pivots = []
            for row in rows:
                starts = [i for i, cell in enumerate(row) if re.fullmatch(r'\d+\.', plain(cell))]
                if starts:
                    if pivots:
                        for lines in pivots:
                            yield from lines
                    pivots = [[] for _ in starts]
                    indices = starts
                if not pivots:
                    yield '\t'.join(row)
                    continue
                for slot, i in enumerate(indices):
                    end = indices[slot+1] if slot+1 < len(indices) else len(row)
                    for cell in row[i:end]:
                        yield_lines = cell.splitlines()
                        pivots[slot].extend(yield_lines)
            for lines in pivots:
                yield from lines
        else:
            for row in rows:
                if any(NUM.match(plain(z)) for z in row):
                    for z in row:
                        yield from z.splitlines()
                else:
                    yield '\t'.join(z.replace('\n', ' ') for z in row if z)


def check_parts(stem, ans, sol):
    labels = PART.findall(stem)
    if len(labels) < 2 or labels[0] != 'a' or labels == PART.findall(ans):
        return ans
    def by_label(text):
        bits = PART.split(text)
        return {k: v.strip() for k, v in zip(bits[1::2], bits[2::2])}
    explicit, worked = by_label(ans), by_label(sol)
    if not explicit and ans:
        return ans
    merged = {k: explicit.get(k) or worked.get(k) for k in labels}
    if all(merged.values()):
        return '\n'.join(f'({k}) {v}' for k, v in merged.items())
    return ans


def clean(s):
    s = re.sub(r'\$[\\\s]+\$', '', s)
    s = re.sub(r'\t+(?=\([a-h]\))', '\n', s)
    s = re.sub(r'(?m)^[ \t]*(\([a-h]\))[ \t]*', r'\1 ', s)
    s = s.replace('\uf052', '☑').replace('\uf050', '☐')
    s = re.sub(r'\$([A-Za-z]|\d+\.?\d*)(?=[，。；、\u4e00-\u9fff])', r'\\$\1', s)
    return c.clean(clean_pua_chars(strip_leaked_exam_headers(s)))


def make(qkey, akey, skey, orig, level, stem, answer='', analysis='', flags=()):
    stem, fs = clean(stem)
    answer, fa = clean(answer)
    analysis, fx = clean(analysis)
    flags = [*flags, *fs, *fa, *fx]
    if not answer and analysis:
        answer, akey = analysis, skey
        analysis = ''
    if not answer:
        flags.append('NO_ANSWER_SOURCE')
    if not stem:
        flags.append('MISSING_STEM')
    ans = check_parts(stem, answer, analysis)
    if ans != answer:
        answer, akey = ans, skey
    return dict(qkey=qkey, akey=akey, skey=skey, orig=str(orig), level=level,
                qtype='short_answer', stem=stem, answer=answer, analysis=analysis,
                options=None, correct=None, page=None, answer_page=None,
                flags=list(dict.fromkeys(flags)))


def save(mod, leaves):
    for i, x in enumerate(leaves, 1):
        x['order'] = i
    assert len(leaves) == len(set(x['title'] for x in leaves))
    items = [i for x in leaves for i in x['items']]
    print(mod, len(leaves), len(items), collections.Counter(f for i in items for f in i['flags']))
    c.write_leaves(mod, leaves)


def keys(lines, lesson=False):
    """An answer booklet may omit proofs/graphics. Never shift subsequent answers."""
    groups = {}
    sec = kind = last = None
    check_no = 0
    for raw in lines:
        text = tagfree(raw)
        h = re.match(r'^(?:鞏固|強化|課堂)工作紙\s*([1-6]\..*)$', text)
        if h:
            sec = norm(h[1])
            check_no, kind, last = 0, '', None
            continue
        if not sec or not text:
            continue
        if lesson and text in ('例題', '想一想', '做一做'):
            kind, last = text, None
            if kind == '想一想':
                check_no += 1
                kind += str(check_no)
            continue
        text = re.sub(r'^((?:\[\[IMG:[^\]]+\]\])+)(\d+\.)\s*', r'\2 \1 ', text)
        text = re.sub(r'(\d+\.)(?=\[\[IMG)',r'\1 ',text)
        if sec=='4.2' and text.startswith('6.') and len(IMG.findall(text))==2:
            text = '6.\t'+IMG.findall(text)[0]+'\t7.\t'+IMG.findall(text)[1]
        ms = [m for m in ANSNUM.finditer(text) if m[1].endswith('.') or (kind=='做一做' and m[1][-1] in '12' and (m.start()==0 or text[m.start()-2:m.start()]=='\t\t'))]
        head = text[:ms[0].start()].strip() if ms else text
        if head:
            if last is None and kind.startswith('想一想'):
                last = (sec, kind, '')
            if last:
                groups.setdefault(last, []).append(head)
        for i, m in enumerate(ms):
            key = (sec, kind, m[1].rstrip('.'))
            if key in groups:
                print('duplicate marker', key, text[:70])
            last = key
            groups.setdefault(key, []).append(text[m.end():ms[i+1].start() if i+1<len(ms) else None].strip())
    return {k: '\n'.join(v).strip() for k,v in groups.items()}


def split_questions(lines, remedial=False):
    """Match a fresh contiguous 1..n chain, then propagate range instructions."""
    boxes = []
    def replace(m):
        boxes.append(m[1] or '')
        return f'«{len(boxes)-1}»'
    def visible(t):
        return re.sub('«[0-9]+»', '', t).strip()
    def expand(t):
        return re.sub('«([0-9]+)»', lambda m: '[[DRAWING '+boxes[int(m[1])]+']]', t)
    lines = [re.sub(r'(?<!\d)3\t(?=\$8x)', '3.\t', DRAW.sub(replace, s).replace('.3.\t','3.\t')) for s in lines]
    hits = [(i,m) for i, s in enumerate(lines) for m in NUM.finditer(s)]
    start = max(k for k,(i,m) in enumerate(hits) if m[1]=='1')
    active = collections.defaultdict(list)
    n = 1
    for i,m in hits[start:]:
        if int(m[1]) == n:
            active[i].append(m)
            n += 1
    blocks = collections.defaultdict(list)
    intros = collections.defaultdict(list)
    notes = []
    first = min(active)
    pending = []
    row = []
    closed = False
    for i,t in enumerate(lines):
        v = visible(t)
        if '在本工作紙中' in v:
            notes.append(IMG.sub('', v))
            if IMG.search(v):
                pending.extend(IMG.findall(v))
            continue
        if i in active:
            marks = active[i]
            row = [int(m[1]) for m in marks]
            closed = False
            pre = t[:marks[0].start()].strip()
            if pending:
                pre = '\n'.join(pending) + '\n' + pre
                pending = []
            images = IMG.findall(pre)
            if not remedial:
                pre = ''.join(images)
            for j,m in enumerate(marks):
                body = t[m.end():marks[j+1].start() if j+1<len(marks) else None]
                if len(row) > 1 and len(images) == len(row):
                    lead = images[j]
                else:
                    lead = pre if j == 0 else ''
                blocks[row[j]].append(expand(lead + body.strip()))
            continue
        rm = RANGE.search(v)
        if rm:
            a,b = [int(x) for x in rm.groups() if x]
            if a <= b and a < n:
                guide = RANGE.sub('',v).strip()
                if not guide and i:
                    guide = visible(lines[i-1])
                stop = next((j for j in active if j>i), i+1)
                tail = [visible(s) for s in lines[i+1:stop] if visible(s)]
                if tail and (guide.endswith('，') or tail[0].startswith('(a)')):
                    guide += '\n' + '\n'.join(tail)
                for q in range(a,b+1):
                    intros[q].append(guide)
                closed = True
                continue
        if i < first or not row or closed:
            if not remedial and i+1 in active and IMG.fullmatch(v) and (i+1==first or (closed and not IMG.search(lines[i+1]))):
                pending.append(v)
            continue
        if not remedial:
            if re.fullmatch(r'(?:解\s*)+', v):
                closed = True
                continue
            if not v:
                continue
            t = v
        cols = [u.strip() for u in re.split(r'\t\s*\t| {5,}',t) if u.strip()]
        if len(row)>1 and len(cols)==len(row):
            for j,val in zip(row,cols):
                blocks[j].append(expand(val))
        elif len(row)>1 and len(IMG.findall(t))==len(row) and not IMG.sub('',t).strip():
            for j,val in zip(row,IMG.findall(t)):
                blocks[j].append(val)
        else:
            blocks[row[0]].append(expand(t.strip()))
    return blocks,intros,notes


def titles():
    table = {}
    for s in SOURCES:
        if s['module']!='lesson_ws' or s['role']=='answer':
            continue
        h = str(c.load_draft(s['key'])['blocks'][:2])
        title = next(t for t in DRAW.findall(h) if t and not t.startswith('[[') and t not in ('教師版','非基礎'))
        table[sec_code(s['label'])] = heading(title.replace('\\\\','\\'))
    return table


def worksheets():
    docs = [s for s in SOURCES if s['module']=='worksheets']
    refs = {}
    for s in docs:
        if s['role']=='question':
            continue
        refs['Basic' in s['label'], s['chapter'], s['role']] = (
            s['key'], keys(split_raw(c.load_draft(s['key'])['blocks'])))
    leaves = []
    names = titles()
    for s in sorted(docs, key=lambda s:s['label']):
        if s['role']!='question':
            continue
        basic, ch, code = 'Basic' in s['label'], s['chapter'], sec_code(s['label'])
        level = '鞏固' if basic else '強化'
        akey, amap = refs[basic,ch,'answer']
        skey, smap = refs[basic,ch,'solution']
        qkey = s['key']
        raw = c.load_draft(qkey)['blocks']
        title = names[code] if ch==6 else heading(plain(raw[0]['rows'][0][1]))
        title = f'{level} · {code} {title}'
        qs,intros,notes = split_questions(list(split_raw(raw)))
        # Floating pictures anchored to preceding answer spaces in Word.
        fixes = {(True,'5.4B'):{3:5,4:6,6:14},(True,'6.3'):{3:6},(False,'5.1B'):{3:7}}
        for target, image in fixes.get((basic,code),{}).items():
            name = f'[[IMG:{s["label"]}__image{image}.png]]'
            assert name in str(raw)
            for j in qs:
                qs[j] = [line.replace(name,'') for line in qs[j]]
            qs[target].insert(0,name)
        items = []
        for n,body in qs.items():
            ix = (norm(code),'',str(n))
            ans, sol = amap.get(ix,''),smap.get(ix,'')
            if basic and code=='4.1' and n<=5:
                ans = ans.replace('≤','☐')
            if not sol:
                print('no sol', title, n)
            guide = '\n'.join(intros[n])
            st = '\n'.join(body)
            if '(a)' in guide:
                header, sub = guide.split('(a)',1)
                st = header+'\n'+st+'\n(a)'+sub
                guide = ''
            stem = '\n'.join([*notes, guide, st])
            items.append(make(qkey,akey,skey,n,level,stem,ans,sol))
        for ix in set(smap)|set(amap):
            if ix[0]==norm(code) and (not ix[2].isdigit() or int(ix[2]) not in qs):
                print('extra',title,ix)
        leaves.append(dict(title=title,leaf_key=qkey,items=items))
    save('worksheets',leaves)




H = re.compile(r'^(例題|做一做)\s*(\d+(?:\.\d+)?)')


def lesson_lines(blocks):
    for i,b in enumerate(blocks):
        if 'text' in b:
            lines = ['想一想' if plain(b['text'])=='要點提示' and '兩個平面 ABCD 和 ABEF' in str(blocks[i+1:i+2]) else b['text']]
        else:
            rows = b['rows']
            if any(len(r)==2 and H.match(plain(r[0])) and H.match(plain(r[1])) for r in rows):
                same = [rows]
                if i+1<len(blocks) and 'rows' in blocks[i+1]:
                    nxt = blocks[i+1]['rows']
                    if len(nxt[0])==2 and not H.match(plain(nxt[0][0])) and len(nxt)==1:
                        same.append(nxt)
                lines = [r[k] for k in (0,1) for grid in same for r in grid if k<len(r)]
            elif i and 'rows' in blocks[i-1] and len(rows)==1 and len(rows[0])==2 and H.match(plain(blocks[i-1]['rows'][0][0])):
                continue
            elif len(rows[0])==9 and rows[0][0]=='1.':
                for k in range(3):
                    yield f'{k+1}.\t(a) '+rows[0][2+k*3]
                    yield '(b) '+rows[1][2+k*2]
                    yield rows[2][1+k*2]
                continue
            elif len(rows[0])==4 and rows[0][0]=='(a)' and rows[0][2]=='(b)':
                lines = [' '.join(row[k:k+2]) for k in (0,2) for row in rows]
            else:
                lines = ['\t'.join(cell.replace('\n',' ') for cell in row) for row in rows]
        for line in lines:
            if '讓我們試做課本' in line:
                line = IMG.sub('', line)
            yield from tagfree(line).splitlines()


def lesson_groups(blocks):
    current = None
    count = 0
    out = {}
    for raw in lesson_lines(blocks):
        text = plain(raw)
        if text.startswith('要點提示'):
            current = None
        elif text.startswith('想一想'):
            count += 1
            current = f'想一想{count}', ''
            out[current] = ([], [])
            pos = 0
        elif m:=H.match(text):
            current = m[1],m[2]
            assert current not in out
            out[current] = (IMG.findall(raw), [])
            pos = 0
        elif current:
            if text in ('解','解：','解:'):
                pos = 1
            else:
                out[current][pos].append(raw.strip())
    return out


def lesson():
    names = titles()
    docs = [s for s in SOURCES if s['module']=='lesson_ws']
    answers = {s['chapter']:(s['key'],keys(split_raw(c.load_draft(s['key'])['blocks']),True))
               for s in docs if s['role']=='answer'}
    leaves = []
    for s in sorted(docs,key=lambda d:d['label']):
        if s['role']=='answer':
            continue
        code = sec_code(s['label'])
        qkey = s['key']
        akey, amap = answers[s['chapter']]
        teacher = lesson_groups(c.load_draft(qkey)['blocks'])
        unfilled = lesson_groups(student(s))
        items = []
        for (kind,num),(body,sol) in teacher.items():
            if not kind.startswith('想'):
                ans = amap.get((norm(code),kind,num),'')
                st = '\n'.join(body)
                items.append(make(qkey, akey, qkey, kind+' '+num, kind, st, ans, '\n'.join(sol)))
                continue
            blank = unfilled[kind,num][0]
            guide = ''
            if any(NUM.search(plain(x)) for x in blank):
                if code=='5.4B' and kind.endswith('2'):
                    blank[0] = blank[0].replace('3.\t','1.\t')
                qs, _, _ = split_questions(blank,True)
                first = next(i for i,t in enumerate(blank) if NUM.search(plain(t)))
                guide = '\n'.join(blank[:first])
                guide = RANGE.sub('',guide)
            else:
                qs = {'':blank}
            for num, lines in qs.items():
                st = '\n'.join([guide,*lines])
                n = '3' if code=='5.4B' and kind.endswith('2') else str(num)
                ans = amap.get((norm(code),kind,n),'')
                if code=='2.3':
                    if kind.endswith('1'):
                        ans = IMG.findall('\n'.join(body))[int(n)-1]
                    else:
                        ans = amap.get((norm(code),'想一想1',n),'')
                if code=='5.4B':
                    ans = amap.get((norm(code),'想一想1',n),'')
                if code=='6.2':
                    ans='是' if ans else '不一定'
                if code=='6.1' and kind.endswith('2') and n=='1':
                    ans='(a) 於平面 ABEF 上過 X 作 AB 的垂線 XY。\n(b) 於平面 ABCD 上過 X 作 AB 的垂線 XZ。\n'+ans
                items.append(make(qkey, qkey if code=='2.3' and kind.endswith('1') else akey,
                                  qkey, f'{kind} {n}'.strip(), '想一想', st, ans))
        title = f'{code} {names[code]}'
        leaves.append(dict(leaf_key=qkey,title=title,items=items))
        keys_seen = set(teacher.keys())
        extra = [(k,n) for sec,k,n in amap if sec==norm(code) and not k.startswith('想') and (k,n) not in keys_seen]
        if extra: print('unused',title,extra)
        for it in items:
            t=it['stem']
            if not it['answer'] or not t or '∴' in t or '∵' in t:
                print('review',title,it['orig'], IMG_TAG.sub('ⓘ',t)[:84],it['answer'][:24])
    save('lesson_ws',leaves)


# Teacher annotations in floating text boxes, matched by worksheet and printed number.
ANS = {
20:'1、4、7;14、8、2|是;否;否|||||||a = 2，b = 2.5',
21:'(3, −3)|(2, 1)|(0.8, 0.7)|(−2, −1)|(1, −2)|(−1.8, −0.9)|(3, 1)|(−2, 3)',
33:'x > 13|x < −5|x ≤ 2|x ≥ 12|x ≥ −3|x ≤ −25|x ≥ −4|x < −3|x > 3|x < −8|x ≥ −5|x < −3|x < 2/5|x ≤ −2|x > 2|x ≤ −3|x ≤ −12|x > 3',
52:'RP、PQ、QR;∠R、∠P、∠Q|△ABC ≅ △ZXY;△EFG ≅ △NMP|x = 17|b = 40°|h = 9，k = 7|f = 70°，g = 65°|4 cm;1 cm|34°;16 cm',
53:'是（SSS）;否;是（ASA）;是（AAS）|△ABC ≅ △QRP（SSS）|△HIJ ≅ △PRQ（AAS）|△WUV ≅ △YXZ（RHS）|△ABC ≅ △WUV（ASA）|△ACF ≅ △AEB（SAS）',
54:'x = 45°|a = 140°|b = 44°|x = 60°，y = 27°|y = 30°|x = 50°，y = 3|是，∠YXZ = ∠XZY = 73°|否，三個內角為 22°、132°、26°|50°;是，∠DCE = ∠CDE',
55:r'∠Y、∠Z、∠X;YZ、ZX、YX|△ABC ~ △EFD;△EFG ~ △IJH|a = 45°|m = 64°，n = 38°|k = 12|y = 6，z = 7.5|57°|$\frac{3}{4}$;9 cm',
56:'△ABC ~ △FEG（AAA）|△ABC ~ △UXV（兩邊成比例且夾角相等）|△ABC ~ △FED（三邊成比例）|△XYZ ~ △KHJ（AAA）|△ABC ~ △HGK（三邊成比例）|△ABC ~ △AED（兩邊成比例且夾角相等）',
74:'||||||||x = 25，y = 15|x = 5，y = 20',
78:'@124 @125 @126;△ABC、△DEF、△PQR|x = 80°|y = 30°|z = 57°|x = 123°|7 cm²|@127 @128 @129;△ABC|x = 12|x = 124°|x = 23°，y = 134°|x = 45°|12 cm',
83:'3/5;4/5;3/4|2.43;−0.304;1.48;0.0805|3.69|2.96|3.25|5.66|18.9|10.2|60.1°|48.2°|36.9°',
87:'40°;45°|35°;20°|56.3°|38.7°|396 m|10 m|6.46 m',
88:'140°;300°|N38°E;S69°W|(i) 023° (ii) 125° (iii) 221° (iv) 310°;(i) N23°E (ii) S55°E (iii) S41°W (iv) N50°W|222°;S42°W|152°;S28°E|309°;N51°W|231°|N44°W|148°',
131:'||||x ≤ −2 或 x > 2;−3 < x < 2;−2 < x ≤ 1;x ≤ 0 或 x ≥ 2',
132:'x < −1 或 x > 7;−1 < x < 7|2 ≤ x ≤ 4;x ≤ 2 或 x ≥ 4|所有實數 x;沒有解|−3/2 < x < 0|x < −5/6 或 x > 1|x ≤ −1/2 或 x ≥ 4|所有實數 x|0 < x < 3|x < −4 或 x > 0|x ≤ −7 或 x ≥ 4|−2 ≤ x ≤ 7|−7 ≤ x ≤ 9|x ≤ −6 或 x ≥ 3',
133:'x < 3 或 x > 5|x ≤ −6 或 x ≥ 10|−9 < x < 8|−12 ≤ x ≤ −7/2|x < −4 或 x > 1|0 ≤ x ≤ 6|x ≤ −1/3 或 x ≥ 2|x < 1 或 x > 7|−4 < x < 9|x ≤ −5 或 x ≥ 2|−3 ≤ x ≤ −1/2',
134:'||||||||x ≤ −3|y > 2|y > 2x + 4|3x + 8y ≤ 6',
157:'6.90 cm²|12.6 cm²|63.6 cm²|2.93 cm²|26.3 cm²|10.3 cm²|7.92|4.98|10.9|58.2°|77.2°|59.0°',
161:'52.6°|30.2°|16.8 m|S17.3°E|301°|20.8 km',
162:'68°;55°;88°|∠BCG;∠ACG;∠FDG|∠ABD、∠ABC;AB;是|是;否;是;是;否|(i) C (ii) B;(i) AB (ii) DB (iii) DB|∠HBC;∠BEG|∠VCA;∠BVD;∠VCE 或 ∠VCA|∠CBF;∠ACE;∠CAF',
163:'∠BAC 或 ∠FED;∠ABC 或 ∠EFD|∠GEH 或 ∠BDC;∠EGH|∠CDE 或 ∠BAF;∠BEC|@157|QR;PQ、AB、XY、SR|∠ABC 或 ∠DEF;∠FGH;∠XID;∠XID',
164:'AB 在平面 π 上的投影是 CB，且 CB ⊥ PQ，故 AB ⊥ PQ（三垂線定理）。||||HD 在平面 ABC 上的投影是 CD，且 CD ⊥ AB，故 HD ⊥ AB（三垂線定理）。;∠HDC',
166:'圓周;直徑;半徑;弧;弦;扇形;扇形的角;弓形|優弧;劣弧;扇形的角;半圓;劣弓形;劣扇形;優弓形;優扇形|圓心;3;(i) 外接圓 (ii) 內切圓|@14;@13',
167:'||||||||7 cm',
168:'||||||∠ACB = 90°|∠BCD = 54°|∠BAC = 70°|是|不是|是',
173:'是，同弓形內的圓周角的逆定理|是，外角 = 內對角|否|是，對角互補|否|是，同弓形內的圓周角的逆定理',
174:'||||||是|否|是|否',
176:'x = 82°，y = 68°|x = 70°，y = 58°|||不是|是|是|不是'
}
# Positive indexes refer to Word groups; negatives to original embedded media.
GROUPS = {
52:{3:[39,-10],4:[40],5:[42],6:[43,41],7:[44],8:[45]},
53:{1:[],2:[53,54],3:[55,56],5:[57],6:[58]},
54:{1:[59],3:[60],4:[61],5:[62],6:[63],7:[65],8:[64],9:[66]},
55:{2:[69,68,-8],3:[70],4:[71],5:[-16],6:[72],7:[73],8:[74]},
56:{1:[-9],2:[75],3:[80],4:[81],5:[77,78,76],6:[79]},
78:{2:[-11],3:[-12],4:[-18],5:[-19],6:[-26],8:[-33],9:[-34],10:[-39],11:[-40]},
87:{1:[-7],2:[-8]},161:{3:[-15]},
162:{1:[141,140,139],2:[142,143,144],3:[],4:[146,147,149,150,148],5:[151],6:[151],7:[152],8:[153]},
163:{1:[],2:[155],3:[],4:[],5:[158]},164:{i:[158+i] for i in range(1,8)},165:{1:[],2:[]},
166:{1:[3,5,4,6,7],2:[8],3:[9,10,11,12],4:[]},
168:{4:[18],5:[19],6:[17],10:[22],11:[21],12:[20]},
169:{3:[26],4:[28],5:[27],6:[-7]},172:{7:[-11],8:[-14]},
173:{1:[30],2:[31],3:[32],4:[33],5:[35],6:[34]},174:{9:[119],10:[118]},176:{5:[121],6:[120],7:[122],8:[123]}
}
BBOX = {
(166,1):(1,[(202,253,323,334),(449,253,566,334),(687,253,803,334)]),
(53,1):(1,[(139,527,317,610),(533,527,706,610),(139,621,317,711),(533,621,706,711)]),
(162,3):(2,[(693,450,890,577)]),
(163,1):(1,[(413,524,613,677)]),
(163,3):(2,[(696,348,933,478)]),
(163,4):(2,[(651,612,865,760)]),
(165,1):(1,[(720,224,877,321)]),
(165,2):(1,[(693,587,916,680)])
}

def crops(src,k,n):
    if (k,n) not in BBOX: return []
    import crop_3x_tool as crop
    p=next(BASE.rglob(next(x for x in STUDENT if f'_{k}_' in x)+'.pdf'))
    pg,coords=BBOX[k,n]
    images=[]
    for j,box in enumerate(coords):
        file=Path(c.RAW_MEDIA_DIR)/f'student_{k}_{n}_{j}.png'
        if not file.exists():
            crop.set_source(str(p))
            crop.smart_crop_3x(pg,box,str(file),auto_expand=False,pad=10)
        images.append(f'[[IMG:{file.name}]]')
    return images


ABOX={
20:{3:(1,126,730,411,901),4:(1,540,730,861,901),5:(2,122,156,390,345),6:(2,541,156,788,352),7:(2,122,431,366,629),8:(2,540,431,816,649)},
21:{4:(2,642,72,910,266),5:(2,642,360,910,555),6:(2,580,614,907,808),7:(3,123,163,501,365),8:(3,525,163,814,365),9:(3,123,535,501,799),10:(3,526,535,909,799)},
106:{7:(2,126,639,343,804),8:(2,535,639,749,804)},
134:{1:(1,122,525,382,699),2:(1,525,525,782,699),3:(1,122,724,382,900),4:(1,525,724,782,900),5:(2,122,122,449,317),6:(2,525,122,855,317),7:(2,122,439,379,615),8:(2,525,439,780,615),13:(3,122,642,380,815),14:(3,525,642,782,815),15:(4,122,285,417,458),16:(4,525,267,819,444),17:(4,122,662,417,839),18:(4,525,662,862,839)},
135:{1:(1,120,481,415,660),2:(1,533,481,830,660),3:(1,120,751,453,925),4:(1,533,751,830,925),5:(2,120,214,378,392),6:(2,533,214,798,392),10:(3,120,286,417,460),11:(3,536,286,835,460),12:(3,122,681,425,856),13:(3,545,733,848,904)}
}

def marked(k,n):
    import crop_3x_tool as crop
    pg,*bb=ABOX[k][n]
    file=Path(c.RAW_MEDIA_DIR)/f'marked_{k}_{n}.png'
    if not file.exists():
        name=f'*_{k}_*_TE_c.pdf'
        p=next(BASE.rglob(name),next((WS/'remedial/docx_pdfs').glob(name)))
        crop.set_source(str(p))
        crop.smart_crop_3x(pg,bb,str(file),auto_expand=False,pad=10)
    return f'[[IMG:{file.name}]]'

ANS[165]='35.3°;45°|50.2°;22.6°|14.3 m;12.7°|80.3°;129°|72.0°;79.6°|(i) 6 cm² (ii) 2 cm;(i) AT 在平面 PQRS 上的投影是 ST，且 ST ⊥ PR，故 AT ⊥ PR（三垂線定理）。(ii) 68.2°'
ANS[21]+='|(0.7, 0.6)|(2.7, 3.3)'
ANS[106]='x = 1;(1, −1);向上;0;0 和 2||||向上，y 截距是 1。|向下，y 截距是 −2。|x = −1;(−1, 2);極大值是 2。|x = −0.5;(−0.5, −4);極小值是 −4。'
GROUPS[78].update({2:[-12],3:[-11],4:[-19],5:[-18],10:[-40],11:[-39]})
GROUPS[131]={5:[-21,131,132,-24]}
GROUPS[133]={7:[]}
GROUPS[136]={7:[-36]}


def vector(i):
    return f'[[IMG:vec_remedial_{i:03}.png]]'


def multipart(a):
    if ';' not in a: return a
    return '\n'.join(f'({chr(97+j)}) {t}' for j,t in enumerate(a.split(';')))


def remedial():
    leaves=[]
    number=lambda s:int(s['label'].split('_')[1])
    for s in sorted((x for x in SOURCES if x['module']=='remedial'),key=number):
        k=number(s)
        key=s['key']
        b=c.load_draft(key)['blocks']
        title=f"{k} {plain(b[1]['text']).removesuffix(' 非基礎')}"
        teacher,ii,notes=split_questions(list(split_raw(b)),True)
        std,_,_=split_questions(list(split_raw(student(s))),True)
        items=[]
        def picture(i):
            if i>0: return vector(i)
            return next(x for x in IMG.findall(str(b)) if f'__image{-i}.' in x)
        for n,row in teacher.items():
            raw='\n'.join(row)
            text='\n'.join(std[n])
            t=plain(raw)
            u=plain(text)
            guide=plain('\n'.join([*notes,*ii[n]]))
            a=(ANS.get(k,'').split('|')+['']*20)[n-1]
            a=re.sub(r'@(\d+)',lambda m:vector(int(m[1])),a)
            qpic=IMG.findall(tagfree(text))
            tpic=IMG.findall(tagfree(raw))
            pics=qpic or tpic
            if n in GROUPS.get(k,{}):
                pics=crops(s,k,n)+[picture(i) for i in GROUPS[k][n]]
            unique=lambda x:re.sub(r'\s','',x)
            qlines={unique(l) for l in u.splitlines()}
            sol='\n'.join(l.strip() for l in t.splitlines() if unique(l) not in qlines and l.strip())
            if k==20:
                if n==1:
                    u='根據已知的方程，完成各表。\n(a) y = x + 4，當 x = −3、0、3 時，y 分別為何？\n(b) 2x + y = 6，當 x = −4、−1、2 時，y 分別為何？'
                if n==2:
                    u=u.split('在下列各題中')[0]
                if 3<=n<=8:
                    guide='根據已知的方程，完成各表，並在所提供的直角坐標平面上，繪畫該方程的圖像。'
                    u+='\nx　'+['−2　0　2','1　3　4','0　3　6','−2　0　2','−1　1　2','−2　0　1'][n-3]+'\ny　___　___　___'
                    a=['1、3、5','−4、−2、−1','0、1、2','6、4、2','3、−1、−3','2、−1、−2.5'][n-3]
                sol=''
            if k==21:
                u=u.split('∵')[0].strip().rstrip('.')
                if n==4: 
                    u=u.replace('試完成下表。','試完成下表。y = x + 1')
                    pics=pics[:1]
                sol=''
            if k==33 and n>=3:
                pics=[]
                a+='\n'+vector([177,176,178,179,181,180,182,183,184,185,187,186,188,189,191,190][n-3])
            if k==56:
                u=t if n>=5 else ''
                sol=''
            if k==53 and n==1 or k==166 and n==1 or k==162 and n in (1,4) or k==131 and n==5:
                u=u.split('(a)')[0].split('\n')[0]
                captions=['']*8 if (k,n)!=(162,4) else ['XY ⊥ AB 及 XY ⊥ CD','XY ⊥ AB','Y 是 X 在 π 上的投影','π 是一個水平面，X 位於 Y 的正上方','π 不是一個水平面，X 位於 Y 的正上方']
                u+='\n'+multipart(';'.join(z+' '+p for z,p in zip(captions,pics)))
                pics=[]
            if k==78 and n==6: u=u.split('3.\tIn')[0].strip()
            if k==106:
                if n in (1,2,3,4,7,8): u=''
                else: u=u.splitlines()[0]
                if not a:a=t
                sol=''
            if k==131 and n!=5:
                u={6:'x − 1 < 2 及 x + 1 ≤ 3',7:'4x + 1 > 5 及 2 − x < 0'}.get(n,u.splitlines()[0])
                pics=[]
                a=next((line for line in t.splitlines() if '解是' in line),'')+'\n'+'\n'.join(tpic)
                sol='\n'.join(t.splitlines()[1:]).split('該複合')[0]
            if k==132 and n>=8:
                u=u.splitlines()[0]
                pics=[]
                sol+='\n'+'\n'.join(tpic)
            if k==134:
                u=u.splitlines()[0] if not 9<=n<=12 else ''
            if k==135:
                if 7<=n<=9:
                    a=t.splitlines()[-1]
                    u=''
                else:
                    u={1:'y ≤ 3 及 y > x',2:'x ≥ −2 及 y < x − 1',3:'y ≥ x 及 3x − 2y > −2',4:'x + y < 5 及 5x + y < 15',10:'x < −2 及 y < 2x + 3',11:'y ≥ 1 及 x + y ≤ 4'}.get(n,u.splitlines()[0])
                    sol=''
            if k==136:
                u=u.splitlines()[0]
                a='\n'.join(t.splitlines()[1:])
                sol=''
            if k==165 or k==164 and n>=5 or k==163 and n in [2,3]:
                u=re.split(r'\(a\)',u,2)
                u='(a)'.join(u[:2])
            if k in (52,53,54,55,56,162,163,166) or (k==78 and n in (1,7,11)):
                sol=''
            if n in ABOX.get(k,{}):
                graph=marked(k,n)
                if k==21 and n==4:a='−1、1、3;'+graph+';'+a
                elif k==21 and n in (5,6): a=graph+';'+a
                elif k==106:a=a.replace(';',' '+graph+';',1)
                else:a=(a+'\n'+graph).strip()
            under=re.findall(r'\\underline\{((?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})+)\}',t)
            values=['$'+v.strip('()')+'$' for v in under if v.strip('() ')]
            if not a and values:
                if k==156 and len(values)==4:
                    a=' 或 '.join(values[:2])+';'+' 或 '.join(values[2:])
                else:a=(' 或 ' if k in (156,159) else '，').join(values)
            if not a:
                a=sol or t
                sol=''
            if not sol and not a:
                print('blank',k,n,t[:30],DRAW.findall(raw)[:1])
            stem='\n'.join([guide,u,*pics]).strip()
            stem=stem.replace('\uf040','≅').replace('\uf050','✓').replace('\uf0fc','✓')
            items.append(make(key,key,key,n,'',stem,multipart(a),sol))
        leaves.append(dict(title=title,leaf_key=key,items=items))
    save('remedial',leaves)


if __name__=='__main__':
    worksheets()
    lesson()
    remedial()

