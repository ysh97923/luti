"""5A Chinese QB. The combined Qs_SOL files contain one 解 block per printed ID."""
from collections import Counter
from pathlib import Path
import json
import re
import xml.etree.ElementTree as ET
from zipfile import ZipFile

from PIL import Image

import common_5a as c
from docx_extract import NS
from crop_3x_tool import set_source, smart_crop_3x


# Normalized coordinates read from the full merged Word pages, including the
# independent floating label M on the worked diagram for 5A06E042.
REPAIRS = {
    21: (432, [100, 477, 332, 704]),
    95: (726, [108, 451, 435, 625]),
    96: (727, [108, 196, 435, 364]),
    107: (749, [97, 156, 365, 295]),
    108: (749, [90, 498, 360, 638]),
    175: (2106, [99, 339, 379, 534]),
}


def restore_prime_labels(s):
    # 5A06B056 pp. 1987–1988. MathType dropped the prime on the projection
    # A' in several objects. Keep the original A for the metal triangle.
    s = (s.replace("$ABC$", "$A'BC$").replace('AAD', "AA'D")
          .replace(r'及 $AD\perp', r"及 $A'D\perp")
          .replace('$AB=20', "$A'B=20").replace('$AC=21', "$A'C=21")
          .replace('{AB+AC+BC}', "{A'B+A'C+BC}")
          .replace('(s-AB)(s-AC)', "(s-A'B)(s-A'C)")
          .replace('{AD}{AD}', "{A'D}{AD}")
          .replace(r'\triangle ABC 的面積=\frac{BC\times AD}', r"\triangle A'BC 的面積=\frac{BC\times A'D}")
          .replace('(AD)(AD)', "(AD)(A'D)")
          .replace(r'\approx 108.1665 cm^{2}=', r'\approx 108.1665 cm^{2} \\ ='))
    if s.startswith(r"$\triangle A'BC 的面積=\frac{AD"):
        s = s.replace('AD', "A'D")
    if s.startswith(r'$\begin{cases} \begin{array}{c}當'):
        s = '當 θ 由 20° 增加至 45°，△AA′D 的面積增加。當 θ 由 45° 增加至 70°，△AA′D 的面積減少。'
    return s


def restore_images():
    folder = Path(c.WS_DIR) / 'qb'
    raw = Path(c.RAW_MEDIA_DIR)
    set_source(str(folder / 'merged_source.pdf'), str(folder / 'pages_3x'))
    images = {}
    for index, (p, box) in REPAIRS.items():
        name = f'vec_qb_fix_{index:03d}.png'
        smart_crop_3x(p, box, str(raw / name), auto_expand=False, use_lanczos_refine=False, pad=20)
        images[f'vec_qb_{index:03d}.png'] = name

    # Respect the print-area percentages embedded by Word. A number of the
    # sources use only part of a larger multi-diagram image.
    cfg = json.loads(Path(c.MANIFEST_PATH).read_text('utf8'))
    for src in cfg['sources']:
        if src['module'] != 'qb':
            continue
        draft = c.load_draft(src['key'])
        with ZipFile(Path(c.ROOT)/cfg['base_dir']/src['path']) as doc:
            root = ET.fromstring(doc.read('word/document.xml'))
            rels = {e.get('Id'): e.get('Target') for e in ET.fromstring(doc.read('word/_rels/document.xml.rels'))}
        for w in root.findall('.//w:drawing', NS):
            gd = w.find('.//a:graphicData', NS)
            if gd is None or not gd.get('uri').endswith('picture'):
                continue
            rect = gd.find('.//a:srcRect', NS)
            if rect is None:
                continue
            l, t, r, b = [max(int(rect.get(k, 0)), 0) / 100000 for k in 'ltrb']
            if not any((l, t, r, b)):
                continue
            rid = gd.find('.//a:blip', NS).get('{' + NS['r'] + '}embed')
            name = draft['extracted_media'][rels[rid]]
            assert name not in images
            output = 'rect_' + name + '.png'
            with Image.open(raw/name) as im:
                x, y = im.size
                im.crop((round(l*x), round(t*y), round((1-r)*x), round((1-b)*y))).save(raw/output)
            images[name] = output
    return images


CODE = re.compile(r'^\((5A0[1-6]([A-E])(\d{3}))\)')
LEVEL = ('程度一題目', '程度二題目', '程度三題目', '考試模式題目', '多項選擇題')
HEAD = re.compile(r'^§(\d+\.\d+[ABC]?)\s+(.+)$')
PART = re.compile(r'^\(([a-f])\)\s*(.*)')
SUB = re.compile(r'^\((i{1,3}|iv|v)\)\s*(.*)')
OPT = re.compile(r'(?:^|(?<=[\s\]？]))([A-D])\.\s*', re.M)
A_MARK = re.compile(r'(?:^|\s)[1-5]\s?A(?=$|[\s$+(*])')
MARK = re.compile(r'(?<![\w.])[1-5]\s?[MA](?:\s*\+\s*[1-5]\s?[MA])*(?=\s*(?:$|\$|\\|\*|\[|\())')
RUBRIC = re.compile(r'\(?(?:給?(?:任何一項|其中一項|兩項皆正確|兩項正確|全部正確)|給測試(?:一點\s*\+?|全部點))\)?[ \t]*\**')
POINTS = re.compile(r'\(\s*\d+\s*分\s*\)\s*$')
# In chapter 3 both level headers 3.1B, 3.1C precede the first "或" exercise.
OR_RANGES = {'A': range(42, 75), 'B': range(27, 48)}
# These are currency amounts in prose. Dollar pairs enclosing formulas are left intact.
HKD = re.compile(r'(?<!\\)\$(?=(?:\d+(?: \d{3})*(?:\.\d+)?|[ACIkPRx]|[23]C|1\.5k|\((?:2x \+ 1|x \+ 40)\))\s*(?:[，。、；：\u4e00-\u9fff]|<\s*\$|$))')


def lines(blocks):
    for block in blocks:
        if block['type'] == 'p':
            yield from block['text'].splitlines()
        else:
            for row in block['rows']:
                cells = [s for s in row if not re.match(r'^\s*(?:1\s+)?[1-5][AM](?:\s|$)', s)]
                while cells and not cells[-1]:
                    cells.pop()
                if cells and cells[0] in ('(a)', '(b)', '(c)', '(d)', '(e)'):
                    cells = [cells[0] + ' ' + ' '.join(cells[1:])]
                if cells:
                    yield ' | '.join(cells).strip(' |')


def segment(key, n):
    raw = [s.strip() for s in lines(c.load_draft(key)['blocks']) if s.strip()]
    assert raw[0].startswith(f'第 {n} 章')
    names, groups = {}, []
    counts = Counter()
    section = level = group = None
    for s in raw[1:]:
        h = HEAD.match(s)
        m = CODE.match(s)
        if s in LEVEL:
            level = s
            section = group = None
            if s in LEVEL[2:]:
                names[s] = f'第{n}章 {s}'
        elif h:
            section, name = h.groups()
            name = re.sub(r'\s*(?:\[\[DRAWING )?非基礎(?:\]\])?$', '', name)
            name = re.sub(r'\s*\[\[IMG:[^\]]+\]\]$', '', name)
            name = name.replace(r'$(\frac{1}{2}absinC)$', '（½ab sin C）')
            names[section] = f'{section} {name}'
            group = None
        elif m:
            code, kind, number = m.groups()
            counts[kind] += 1
            assert int(number) == counts[kind] and LEVEL[ord(kind)-65] == level, code
            selected = section or level
            if section == '3.1C' and int(number) in OR_RANGES[kind]:
                selected = '3.1B'
            group = []
            groups.append((code, level, selected, group))
        elif group is not None and not s.startswith('[[DRAWING 附有正確理由'):
            group.append(s)
        else:
            assert s.startswith('[[DRAWING 附有正確理由'), s
    assert len(groups) == raw.count('解') == (363, 333, 502, 285, 302, 221)[n-1]
    return names, groups


def format_lines(code, raw):
    out = []
    for line in raw:
        line = POINTS.sub('', line).strip()
        if not line:
            continue
        if line.startswith('(a)') and code != '5A06C008':
            line = re.sub(r'\s+(?=\(b\))', '\n', line, count=1)
        if code == '5A06A029':
            line = line.replace('。(a)', '。\n(a)')
        if code in ('5A06A021', '5A06A059'):
            line = re.sub(r'^(\[\[IMG:.*?\]\])\(b\)', r'(b) \1\n', line)
        if code == '5A06C008':
            # Printed (b) restarts at (a), (b). Use (i), (ii) as in the matching 解.
            line = line.replace('(a)\t求由 C', '(i)\t求由 C').replace('(b)\t若由 B', '(ii)\t若由 B')
        for s in line.splitlines():
            if code == '5A06B056':
                s = restore_prime_labels(s)
            if code == '5A06A041':
                s = s.replace('500=0 (t-', r'500=0 \\ (t-').replace('2650)=0t=', r'2650)=0 \\ t=')
            if code in ('5A06B036', '5A06B066'):
                # Verified against printed Heron formulas on pp. 1944 and 2011.
                s = s.replace('$設 s=', '設 $s=').replace('。$[[CHECK]]', '$。')
                if s == '∴' + '\t' + r'$s=\frac{14+11+13}{2} cm \\ =19 cm$[[CHECK]]':
                    s = s.removesuffix('[[CHECK]]')
            s = re.sub(r'\\circ(?=[a-zA-Z])', r'\\circ ', s)
            s = re.sub(r'(?<!\\)(sin|cos|tan)(?=[A-Z0-9\\(])', r'\\\1 ', s) if s.startswith('$') and s.endswith(('$', '[[CHECK]]')) else s
            if code[3] in '34':
                s = HKD.sub(r'\\$', s)
            if code in ('5A04B079', '5A04B086') and s.startswith('則總盈利'):
                s = re.sub(r'(?<!\\)\$', r'\\$', s)
            if code == '5A04C009' and s.startswith('$2x_{11}') and r'\\' not in s:
                s = re.sub(r'(?<=0 000) (?=x_)', lambda _: r' \\ ', s)
            if code == '5A01B071' and s.count('}') == s.count('{') + 1:
                s = s[:s.rfind('}')] + s[s.rfind('}')+1:]
                s = s.removesuffix('[[CHECK]]')
            def arc(m):
                body = m[1]
                if '⌢' not in body:
                    return m[0]
                body = c.ARC_RE.sub(lambda pair: r'\overset{\frown}{'+pair[1]+'}', body)
                assert '⌢' not in body, (code, body)
                return '$' + body + '$'
            s = re.sub(r'\$([^$]+)\$\[\[CHECK\]\]', arc, s)
            out.append(s.strip())
    return out


def unmark(line):
    line = re.sub(r'\$[1-5][MA]\s*\\\\\s*[1-5][MA]\$', '', line)
    line = RUBRIC.sub('', line)
    line = MARK.sub('', line)
    while '_{}' in line:
        line = line.replace('_{}', '')
    line = re.sub(r'\s+\*+(?=\s*(?:\$|\\\\|$))', '', line)
    if re.fullmatch(r'\$\s*\$(?:\[\[CHECK\]\])?', line):
        return ''
    return re.sub(r'[ \t]+', ' ', line).strip(' |')


def part_map(lines, regex=PART):
    by = {'': []}
    label = ''
    for s in lines:
        m = regex.match(s)
        if m:
            label, s = m.groups()
            assert label not in by, lines
            by[label] = []
        if s:
            by[label].append(s)
    return by


def last_step(s):
    # A display often has several steps, finishing with the underlined value.
    s = re.sub('^[∴=]\\s*', '', s)
    if r'\\' in s and r'\begin' not in s and not re.search(r'\{\s*\$(?:\[\[CHECK\]\])?', s):
        a, sep, b = s.rpartition(r'\\')
        if b.count('{') == b.count('}') and len(re.findall(r'(?<!\\)\$', b)) == 1:
            s = '$' + b.strip()
    s = re.sub(r'^\$\s*=\s*', '$', s)
    return s.strip()


def final_lines(raw):
    sub = part_map(raw, SUB)
    if 'i' in sub and 'ii' in sub:
        return '\n'.join(f'({label}) {final_lines(lines)}' for label, lines in sub.items() if label)
    rows = [(unmark(s), bool(A_MARK.search(s)), r'\underline' in s) for s in raw if unmark(s)]
    if not rows:
        return ''
    # Drawings and textual inequalities are both required when a number line is requested.
    graph = [s for s, _, _ in rows if s.startswith('[[IMG:') and 'olepreview' not in s]
    selected = [s for s, _, under in rows if under]
    if len(rows) > 1 and all(' | ' in s for s, _, _ in rows):
        return '\n'.join(s for s, _, _ in rows)
    if selected and rows[-1][1] and '約束條件為：' in [s for s, _, _ in rows]:
        selected.append(rows[-1][0])
    if not selected or (rows[-1][1] and rows[-1][0] not in selected):
        selected = [rows[-1][0]]
    if graph and rows[-1][0] in graph:
        text = [s for s, has_a, _ in rows if has_a and s not in graph]
        selected = text[-1:] + graph[-1:]
    elif graph and '陰影' in rows[-1][0]:
        selected = graph[-1:] + selected
    if len(rows) >= 2 and rows[-1][0].startswith(('和 ', '及 ')):
        selected = [rows[-2][0]] + selected
    return '\n'.join(last_step(s) for s in selected)


def build(key, code, level, raw):
    assert raw.count('解') == 1, code
    idx = raw.index('解')
    stem, sol = format_lines(code, raw[:idx]), format_lines(code, raw[idx+1:])
    stem = '\n'.join(stem)
    flags = set()
    # Printed key versus worked result on pp. 369–370 and 2093, and the
    # inequality x >= 2y versus the graphed region on pp. 1310–1311.
    if code in ('5A01E086', '5A06E033', '5A04B088'):
        flags.add('SOURCE_ANSWER_CONFLICT')

    def clean(s, strip=False):
        if '[[DRAWING' in s:
            flags.add('VECTOR_DRAWING_CHECK')
            s = re.sub(r'\[\[DRAWING[^\[\]]*\]\]', '⟦VEC⟧', s)
        text, extra = c.clean(s, strip_underline=strip)
        flags.update(extra)
        return text

    options = correct = None
    if level == LEVEL[-1]:
        pieces = OPT.split(stem)
        assert pieces[1::2] == list('ABCD'), (code, pieces)
        stem = pieces[0].strip(' |\n\t')
        options = [clean(x.strip(' |\n\t')) for x in pieces[2::2]]
        assert all(options), (code, pieces)
        answer = sol.pop(0).rstrip('_')
        assert re.fullmatch('[ABCD]', answer), (code, answer)
        correct = ord(answer) - 64
    else:
        parts = part_map(sol)
        assert list(part_map(stem.splitlines())) == list(parts), (code, stem, sol)
        if len(parts) > 1:
            answer = '\n'.join(f'({k}) {final_lines(v)}' for k, v in parts.items() if k)
        else:
            answer = final_lines(sol)
        answer = clean(answer, True)
    analysis = clean('\n'.join(unmark(s) for s in sol))
    stem = clean(stem)
    if not answer:
        flags.add('NO_ANSWER_SOURCE')
    if not analysis:
        flags.add('NO_ANALYSIS_SOURCE')
    assert stem, code
    return dict(orig=code, level=level, qtype='single_choice' if options else 'short_answer',
                stem=stem, options=options, correct=correct, answer=answer, analysis=analysis,
                page=None, answer_page=None, qkey=key, akey=key, skey=key, flags=sorted(flags))


def main():
    images = restore_images()
    leaves = []
    keys = sorted(s['key'] for s in c.load_sources() if s['module'] == 'qb')
    assert len(keys) == 6
    for n, key in enumerate(keys, 1):
        names, groups = segment(key, n)
        buckets = {sec: [] for sec in names}
        for code, level, sec, lines_ in groups:
            def mapped(m):
                # Seven empty MathType objects, distinct from the two actual
                # Word.Picture plots in 5A04A047 and 5A04C005.
                if '__olepreview_' in m[1]:
                    with Image.open(Path(c.RAW_MEDIA_DIR) / m[1]) as im:
                        if im.getextrema() == ((255, 255),) * 3:
                            return ''
                return '[[IMG:' + images.get(m[1], m[1]) + ']]'
            revised = [re.sub(r'\[\[IMG:([^\]]+)\]\]', mapped, s.replace(
                '[[DRAWING M]][[IMG:vec_qb_175.png]]', '[[IMG:vec_qb_175.png]]')) for s in lines_]
            buckets[sec].append(build(key, code, level, revised))
        for sec, items in buckets.items():
            assert items, (n, sec)
            suffix = sec if sec not in LEVEL else 'CDE'[LEVEL.index(sec)-2]
            chunks = [('', items)]
            if sec == '3.3':
                chunks = [(lvl, [it for it in items if it['level'] == lvl]) for lvl in LEVEL[:2]]
            elif len(items) > 99:
                chunks = [(f'第{i+1}–{min(i+99, len(items))}題', items[i:i+99]) for i in range(0,len(items),99)]
            for index, (extra, chunk) in enumerate(chunks, 1):
                assert 0 < len(chunk) <= 99
                title = names[sec] + (f'（{extra}）' if extra else '')
                subkey = f'qb_c{n}_{suffix}' + (f'_{index}' if extra else '')
                leaves.append(dict(order=len(leaves)+1, leaf_key=subkey, title=title, items=chunk))
        print(n, len(groups), {s:len(v) for s,v in buckets.items()})
    flat = [it for leaf in leaves for it in leaf['items']]
    assert len(leaves) == 48 and len(flat) == len({x['orig'] for x in flat}) == 2006
    print(len(leaves), Counter(it['qtype'] for it in flat))
    print(Counter(f for it in flat for f in it['flags']), c.PUA_LOG)
    print(c.write_leaves('qb', leaves))


if __name__ == '__main__':
    main()
