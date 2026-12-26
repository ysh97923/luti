"""Handle Pearson's grouped answers, graphical choices and inline teacher solutions."""
import re,json
from pathlib import Path
from build_sources import ROOT,BOOK
from weixue_builder import clean_pua_chars,escape_hkd_currency_safe,strip_leaked_exam_headers
W=ROOT/'workspaces'/BOOK
D=W/'docx_draft'
IMG=re.compile(r'\[\[IMG:([^\]]+)\]\]')
DRAW=re.compile(r'\[\[DRAWING(?: [^\]]*?)?\]\]')
def norm(s):
    s=s.replace('^{}','')
    s=strip_leaked_exam_headers(clean_pua_chars(s.replace('\uf066','∅').replace('\uf063','□')))
    s=re.sub(r'\[\[DRAWING \[(?:new|old[^\]]*)\]\]\]','',s)
    s=re.sub(r'\[\[DRAWING (?:非基礎|DSE|\uf041)\]\]','',s)
    s=re.sub(r'(?m)^\(把答案寫在預留的空位內。\)$','',s)
    if '$' in s:
        spans=re.split(r'(\$[^$\n]+\$)',s)
        for i,v in enumerate(spans):
            if i%2==0 or (re.search('[\u4e00-\u9fff]| \\| ',v) and '\\' not in v):
                spans[i]=escape_hkd_currency_safe(v)
        s=''.join(spans)
    return s.strip()

def options(it,key):
    q=it['orig_qnum']
    if it.get('orig_id') in ('5B07E044','5B08E008'):
        it['opts']={c:f"[[IMG:opt_{it['orig_id']}_{c}.png]]" for c in 'ABCD'}
        it['stem_lines']=[DRAW.sub('',s) for s in it['stem_lines']]
        return
    if 'PaperII' in key and q in (12,17):
        # Image relationship order differs from the printed grid on the 2026 sheet.
        def asset(c):
            if '2026' in key:
                n=({12:[19,20,22,21],17:[31,30,32,33,29]})[q]['ABCDS'.index(c)]
                return f'[[IMG:HKDSE_MIA3E_5B_Final_Exam_PaperII_C (2026)__image{n}.png]]'
            return f'[[IMG:paperII_{q}{c}.png]]'
        it['opts']={c:asset(c) for c in 'ABCD'}
        it['stem_lines']=[DRAW.sub('',IMG.sub('',v)) for v in it['stem_lines'] if not re.search(r'[AC]\.\s+[BD]\.',v)]
        if q==17:
            it['stem_lines'].append(asset('S'))
        return
    if not it.get('mc_letter') and not it.get('opts'):
        return
    opts={}
    stem=[]
    for s in it['stem_lines']+[k+'.\t'+v for k,v in it['opts'].items()]:
        s=norm(s).replace('\n多項選擇題','')
        if not s:continue
        labels=list(re.finditer(r'(?:^|(?<=[\n\t。？])|(?<=\| ))([A-D])\.(?=\s|\[\[|$)',s))
        if not labels:
            stem.append(s)
            continue
        before=s[:labels[0].start()].strip(' |\t\n')
        if before:
            stem.append(before)
        for i,m in enumerate(labels):
            val=s[m.end():labels[i+1].start() if i+1<len(labels) else None].strip(' |\t\n')
            if 'PaperII' in key and q==16:
                val=re.sub(r'平方單位\s*\$\\frac\{1\}\{(?:12|6)\}\$','平方單位',val)
            if val or m[1] not in opts:
                opts[m[1]]=val
    it.update(stem_lines=stem,opts=opts)

def answer_maps(blocks):
    tries,checks={},[]
    out=None
    kind=''
    for b in blocks:
        s=b.get('text') if b['type']=='p' else '\n'.join(' | '.join(r) for r in b['rows'])
        if re.match('^例題',s):
            kind=''
        elif re.match('^做一做',s):
            kind='try'
            out=None
        elif re.match('^想一想',s):
            kind='check'
            out=[]
            checks.append(out)
        elif kind=='try':
            if m:=re.match(r'^(\d+(?:\.\d+)?)\.?\s+(.*)',s,re.S):
                out=tries.setdefault(m[1],[])
                out.append(m[2])
            elif out is not None:
                out.append(s)
        elif kind=='check':
            out.append(s)
    return tries,checks

def lesson(bs,answers,sec):
    first=next(i for i,b in enumerate(answers) if b.get('text','').strip()=='課堂工作紙 '+sec)
    body=answers[first+1:]
    end=next((i for i,b in enumerate(body) if b.get('text','').startswith('課堂工作紙')),len(body))
    tries,checks=answer_maps(body[:end])
    result=[]
    ci=0
    def emit(stem,ans,sol,kind,token=None):
        stem=re.sub(r'^\s*(?:解|題解)\s*$','',stem,flags=re.M).strip()
        if not stem:return
        result.append(dict(stem_lines=stem.splitlines(),ans_raw=ans or None,sol_raw=sol or None,
                           opts={},orig_qnum=len(result)+1,try_token=token,_lesson_kind=kind))
    def exercise(text):
        header,*lines=text.splitlines()
        token=re.search(r'做一做\s*(\d+(?:\.\d+)?)',header)[1]
        parts=re.split(r'(?m)^\s*(?:解|題解)\s*[:：]?\s*$', '\n'.join(lines),maxsplit=1)
        ans='\n'.join(tries.get(token,[]))
        emit(parts[0],ans,parts[1] if len(parts)>1 else '','try',token)
    def start(b):
        if b['type']=='tbl':
            return re.search('做一做|例題',str(b['rows']))
        return re.match(r'^(?:做一做|想一想|要點提示|例題|進一步|延伸練習|重點：)',DRAW.sub('',b['text']).strip())
    for i,b in enumerate(bs):
        if b['type']=='tbl':
            rows=b['rows']
            for j,row in enumerate(rows):
                for c,cell in enumerate(row):
                    if re.search(r'做一做\s*\d',cell):
                        exercise('做一做'+'\n'.join(r[c] for r in rows[j:] if c<len(r)).split('做一做',1)[1])
            continue
        h=DRAW.sub('',b['text']).strip()
        if not re.match(r'^(?:想一想|做一做)',h): continue
        section=[]
        for nxt in bs[i+1:]:
            if start(nxt):break
            section.append(nxt)
        def text(t):
            return t['text'] if t['type']=='p' else '\n'.join(' | '.join(r) for r in t['rows'])
        if h.startswith('做一做'):
            exercise(h+'\n'+'\n'.join(map(text,section)))
            continue
        ans='\n'.join(checks[ci]) if ci<len(checks) else ''
        ci+=1
        # Multi-row true/false exercises carry the actual answers in the last column.
        if sec=='8.2':
            for k,(condition,answer) in enumerate([
                    (r'P 與兩條平行線 L$_{1}$ 和 L$_{2}$ 保持相等距離。','一條與兩直線平行且位於它們正中間的直線。'),
                    ('P 與線段 L 保持固定距離 2 單位。','兩條與 L 平行且相距 L 兩個單位的等長線段，以及以 L 的兩端點為圓心、半徑為 2 的兩個外側半圓。')]):
                emit('根據下列條件，繪畫一動點 P 的軌跡。\n'+condition,answer+f'\n[[IMG:HKDSE_MIA3E_LessonWS_5B08_02c_TE__image{7+k}.png]]','','check')
            continue
        if sec in ('11.3','11.5','11.6'):
            intro='\n'.join(DRAW.sub('',text(x)) for x in section if x['type']=='p')
            for tb in section:
                for row in tb.get('rows',[]):
                    if re.match(r'\d+\.',row[0]):
                        emit(intro+'\n'+re.sub(r'^\d+\.\s*','',row[0]),row[-1],'','check')
            continue
        stem='\n'.join(DRAW.sub('',text(x)) for x in section)
        def numbered(s):
            parts=re.split(r'(?m)^\s*(\d{1,2})\.\s+',s)
            return parts[0],dict(zip(parts[1::2],parts[2::2]))
        intro,qs=numbered(stem)
        _,aa=numbered(ans)
        if qs and qs.keys()==aa.keys():
            for n,v in qs.items():
                emit(intro+v,aa[n],'','check')
        else:
            emit(stem,ans,'','check')
    return result
