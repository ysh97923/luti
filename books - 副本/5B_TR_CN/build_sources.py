"""Inventory Pearson 5B Chinese. Use publisher vector exports as the docx_to_pdf cache."""
import collections
import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BOOK = HERE.name
SRC = ROOT / 'docs/培生 高中數學與生活【教师资源 中文版】/培生 高中數學與生活【教师资源 中文版】5B'
SERIES = SRC.parent.name
MODULES = dict(zip('cont_kit term_exam qb adv_mcq cross_mcq add_rev worksheets lesson_ws remedial'.split(),
    '持續評核試卷套 期終試卷 題目庫 進階選擇題特訓班 基礎選擇題特訓班 額外重溫練習 鞏固及強化工作紙 課堂工作紙 補底工作紙'.split()))
FOLDERS = dict(zip('25 26 27 12 10 22 23 24 21'.split(), MODULES))
TITLES = {k:f'{i:02} {v}' for i,(k,v) in enumerate(MODULES.items(),1)}
CH = {f'{i:02}': f'第{i}章 {s}' for i,s in enumerate('圓的方程 軌跡 離差的量度 排列與組合 續概率'.split(),7)}
SEC = dict(zip('7.1 7.2 7.3 8.2 8.3 9.2 9.3 9.4 9.5 9.6 9.7 10.1 10.2 10.3 11.1 11.2 11.3 11.4 11.5 11.6'.split(),
    '圓的方程 續圓的方程 直線與圓相交的各種情況 繪畫及描述軌跡 軌跡的代數方程 分佈域及四分位數間距 框線圖 標準差 使用適當的量度比較離差 標準差的應用 數據的變化對離差的量度的影響 數數的基本原理 排列 組合 集合語言 概率中的集合語言 概率的加法定律 獨立事件中概率的乘法定律 條件概率和相關事件中概率的乘法定律 使用排列與組合解概率問題'.split()))
SEC['9.4&9.5']='標準差及使用適當的量度比較離差'
REMEDIAL = '求圓的圓心和半徑 求圓的方程 判斷一點位於圓內、圓外還是圓上 直線與圓相交的各種情況 求圓的切線的方程 分佈域 框線圖 標準差 使用適當的量度比較離差 標準分 正態分佈 數據的變化對離差的影響 數數的基本原理 排列 組合 區別排列與組合 互斥事件與非互斥事件 概率的加法定律 互補事件 獨立事件中概率的乘法定律 條件概率和相關事件中概率的乘法定律'.split()

def classify(mod, name):
    role = ('answer' if re.search('_Ans(?:wers)?_', name) else
            'solution' if re.search('_Marking|_Sol_',name) else 'question')
    if mod == 'remedial':
        if '_TE_' not in name:
            return 'student_copy'
        n = int(name.split('_')[1])
        return role, name, f'{n} {REMEDIAL[n-177]}', n
    if mod == 'term_exam':
        year = 2026 if '2026' in name else 2025
        paper = 2 if 'PaperII' in name else 1
        return role, f'{year}_P{paper}', f'{year} 期終試卷 卷{"二" if paper==2 else "一"}', (year,paper)
    ch = re.search(r'5B(\d\d)', name)[1]
    pair, leaf, order = '5B'+ch, CH[ch], (ch,99)
    if mod == 'qb' and '_Qs_SOL_' not in name:
        return 'included_in_qs_sol'
    if mod == 'cont_kit':
        pair = name.removesuffix('_Marking')
        leaf = f'全章測驗 · {leaf}'
        if m := re.search(r'Section (\S+) Quiz',name):
            sec = '&'.join(f'{int(ch)}.{i}' for i in m[1].split('&'))
            order = (ch,int(m[1][0]))
            leaf = f'分段小測 {sec} {SEC[sec]}'
    if mod in ('cross_mcq','adv_mcq') and '5B07_08' in name:
        pair,leaf = '5B0708','第7及8章 圓的方程及軌跡'
    if mod in ('lesson_ws','worksheets'):
        if mod=='lesson_ws' and role=='question' and not name.endswith('_TE'):
            return 'guided_copy' if '[Guided]' in name else 'student_copy'
        tier = 'Basic' if 'BasicWS' in name else 'Enhanced'
        prefix = ''
        if mod=='worksheets':
            pair=tier+'_'+pair
            prefix='鞏固 · ' if tier=='Basic' else '強化 · '
        if role=='question':
            suffix=re.search(r'5B\d\d_([\d_]+)c',name)[1]
            sec='&'.join(f'{int(ch)}.{int(i)}' for i in suffix.split('_'))
            leaf=f'{prefix}{sec} {SEC[sec]}'
            order=(ch,int(suffix[:2]))
            if mod=='lesson_ws':
                pair+='_'+sec
        order=(tier,*order)
    return role,pair,leaf,order

def build():
    pdfs = {}
    skipped, sources, seen = [], [], {}
    for p in sorted(SRC.rglob('*.pdf')):
        assert p.stem not in pdfs
        pdfs[p.stem]=p.relative_to(SRC).as_posix()
    for p in sorted(SRC.rglob('*.docx')):
        rel=p.relative_to(SRC).as_posix()
        mod=FOLDERS[rel[:2]]
        if p.name.startswith(('~$','.~')):
            continue
        twin=pdfs.pop(p.stem,None)
        if twin:
            skipped.append(dict(path=twin,reason='docx_counterpart'))
        result=classify(mod,p.stem)
        if isinstance(result,str):
            skipped.append(dict(path=rel,reason=result))
            continue
        role,pair,leaf,order=result
        digest=hashlib.md5(p.read_bytes()).hexdigest()
        sig=(mod,digest,role)
        if sig in seen:
            skipped.append(dict(path=rel,reason='identical_content',duplicate_of=seen[sig]))
            continue
        seen[sig]=rel
        sources.append(dict(module=mod,chapter=mod,module_title=TITLES[mod],role=role,
            sub_dir=Path(*p.relative_to(SRC).parts[1:-1]).as_posix(),label=p.stem,
            pair_key=pair,leaf_title=leaf if role=='question' else None,path=rel,
            md5=digest,twin_pdf=twin,order=order))
    assert not pdfs,pdfs
    sources.sort(key=lambda s:(list(MODULES).index(s['module']),s['order'],['question','answer','solution'].index(s['role'])))
    counts=collections.Counter()
    for s in sources:
        mod=s['module']
        counts[mod]+=1
        s['key']=f'{mod}_{counts[mod]:03}_'+re.sub('[^A-Za-z0-9_]+','_',s['label'])[:60].strip('_')
        del s['order']
    data=dict(book_id=BOOK,book_name=SERIES+' 5B',series=SERIES,category='教师资源 中文版',
        subject_id=9,subject_name='必修数学',base_dir=SRC.relative_to(ROOT).as_posix(),
        meta=dict(module_order=list(MODULES),module_titles=TITLES,ch_titles=CH,sec_titles=SEC),
        archives=[],skipped=skipped,sources=sources)
    (HERE/'sources.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
    print(counts,len(sources),collections.Counter(s['reason'] for s in skipped))
    return data

if __name__=='__main__':
    data=build()
    if '--export' in sys.argv:
        sys.path.insert(0,str(HERE.parent/'5B_TR'))
        import run_export
        run_export.BOOK=BOOK
        failed=[m for m in MODULES if not run_export.export_mod(data,m)]
        if failed:
            raise SystemExit(failed)
