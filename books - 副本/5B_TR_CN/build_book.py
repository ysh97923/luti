"""Chinese Pearson 5B: parse the nine modules and publish a local review draft."""
from build_sources import BOOK, ROOT, HERE, SEC, MODULES, TITLES
from collections import Counter, defaultdict
from datetime import datetime
from functools import lru_cache
import hashlib
import json
import re
import sys

sys.path.insert(0,str(ROOT/'scripts'))
import parse_5b_tr as en
import parse_4a_tr_cn as cn
from weixue_builder import ChapterBuilder, register_book_manifest, sync_book_outputs
import fixes
import remedial

W=ROOT/'workspaces'/BOOK
D=W/'docx_draft'
cfg=json.loads((HERE/'sources.json').read_text('utf8'))
name=cfg['book_name']
for lib in (en,en.p4a,cn,cn.base,cn.p1b):
    lib.BOOK_ID,lib.BOOK_NAME=BOOK,name
    lib.WS_DIR,lib.DRAFT_DIR,lib.RAW_MEDIA_DIR=map(str,(W,D,D/'raw_media'))
    lib.MANIFEST_PATH=str(HERE/'sources.json')
for attr in ('ANSWER_OVERRIDES','FIGURE_CROPS','FIGURE_EXCEPTIONS','ICON_EXCLUSIONS'):
    setattr(cn,attr,{})
cn.SOURCE_MD5={s['key']:s['md5'] for s in cfg['sources']}
en.DECORATIVE_MD5_BLACKLIST.update((HERE/'decorations.txt').read_text('utf8').split())
cn.clean_text_4a_cn=en.clean_text_5b
en.p4a.strip_mark_tokens=cn.strip_mark_tokens
en.p4a.CUSTOM_SKIP_RE=cn.CUSTOM_SKIP_RE
en.p4a.strip_nf_blocks=cn.strip_badge_blocks
en.p4a.INSTR_RANGE_RE=cn.INSTR_RANGE_RE
segment=cn._segment_answer
def last_step(s):
    def final(m):
        eq=m[1].split('\\\\')[-1].strip()
        return '$'+eq.lstrip('= ')+'$'
    return segment(re.sub(r'\$([^$\n]*?\\\\[^$\n]*)\$',final,s))
cn._segment_answer=last_step

def dump(path,data):
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')

@lru_cache(maxsize=12)
def draft(key):
    if not key:
        return {}
    return json.loads((D/(key+'.json')).read_text('utf8'))

def para(text):
    return dict(type='p',text=text)

def clean(s):
    s=fixes.norm(s.replace('[[DRAWING 多項選擇題]]','多項選擇題'))
    s=re.sub(r'(?<=\s)[1-9][MA](?:\s*\+\s*\d[MA])?(?=\s*(?:\\\\|\$|$))','',s)
    s=re.sub(r'^\[\[DRAWING\]\]\s*','',s.strip())
    s=re.sub(r'^\s*([A-D])\t',r'\1.\t',s)
    return s.replace('\uf0ba','≡').replace('\uf07c','|')

def read(key):
    result=[]
    for b in draft(key).get('blocks',[]):
        if b['type']=='tbl':
            result.append(dict(b,rows=[[clean(c) for c in row] for row in b['rows']]))
        else:
            s=clean(b['text'])
            if s:
                result.extend(para(t) for t in re.split(r'\n(?=\d{1,2}\.\s+[A-D]\s*$)',s) if t)
    return result

def bank(blocks,ch):
    # Scope every segment to its printed identifier, including non-sectioned C/D and E.
    sec=None
    groups=[]
    for b in blocks:
        s=b.get('text','')
        if re.match(r'^(程度[一二三]題目|多項選擇題)$',s):
            sec=None
            continue
        if m:=re.match(r'^(?:§\s*|(?=9\.))(\d+\.\d)\s+',s):
            if m[1] in SEC and SEC[m[1]] in s:
                sec='9.4&9.5' if m[1] in ('9.4','9.5') else m[1]
                continue
        if m:=re.match(r'^\((5B\d\d([A-Z])\d{3})\)',s):
            code=m[1]
            leaf={'C':'程度三題目','D':'程度三題目','E':'多項選擇題'}.get(m[2])
            title=f'第{ch}章 {leaf}' if leaf else f'{sec} {SEC[sec]}'
            groups.append((code,title,[]))
        elif groups:
            groups[-1][2].append(b)
    for code,title,bs in groups:
        stem,sol,options=[],[],{}
        dest=stem
        for b in cn.p1b._preprocess_blocks_for_parse(cn.strip_badge_blocks(bs)):
            s=cn._table_text(b) if b['type']=='tbl' else b.get('text','').strip()
            if re.fullmatch(r'(?:解|題解)\s*[:：]?',s):
                dest=sol
                continue
            if not s or re.fullmatch(r'[（(]\d+\s*分[)）]',s):
                continue
            if dest is stem and code[4]=='E' and (m:=re.match(r'^([A-D])\.\s*(.*)',s,re.S)):
                options[m[1]]=m[2]
            else:
                dest.append(s)
        letter=None
        if code[4]=='E' and sol and (m:=re.match(r'^([A-D])(?:\s+|$)',sol[0])):
            letter=m[1]
            sol[0]=sol[0][m.end():]
        yield title,dict(orig_id=code,orig_qnum=int(code[-3:]),stem_lines=stem,opts=options,
                         sol_raw=cn.strip_mark_tokens('\n'.join(sol),True),mc_letter=letter)

# Start of exercises after the objectives and key-points sections, in original block indices.
WS_START=[16,9,19,9,12,6,6,9,5,7,22,14,12,17,16,19,13,15,10,
          16,9,19,8,12,6,6,9,5,7,22,14,11,17,16,19,13,15,10]

def worksheet(key,index):
    output=[]
    in_working=False
    for b in draft(key)['blocks'][WS_START[index]:]:
        if b['type']=='tbl':
            if not in_working or re.match(r'^\d+\.',b['rows'][0][0]):
                output.append(b)
            continue
        s=clean(re.sub(r'\[\[DRAWING[^\]]*\]\]','',b['text']))
        if re.match(r'^(?:\[\[IMG:.*?\]\]\s*)*\d+\.\s',s):
            in_working=False
        if in_working:
            continue
        parts=re.split(r'(?m)^\s*解(?:\s+解)*\s*$',s,maxsplit=1)
        if parts[0].strip():
            output.append(para(parts[0]))
        if len(parts)>1:
            in_working=True
    return output

def parse(mod,qs,idx,pairs):
    pair=qs['pair_key']
    keys=pairs[mod,pair]
    q=qs['key']
    a=keys.get('answer')
    sol=keys.get('solution')
    blocks=read(q)
    if mod=='qb':
        return bank(blocks,int(pair[2:])),q,q
    if mod in ('cont_kit','term_exam'):
        marking=read(sol)
        if 'PaperII' in q:
            start=next((i for i,b in enumerate(marking) if b.get('text','').startswith('建議題解')),0)
            marking=marking[start:]
        items=en.items_from_stems_and_marking_5b(blocks,marking)
        a=sol
    elif mod in ('cross_mcq','adv_mcq'):
        items=cn.items_mcq_training(blocks,read(a),read(sol))
        for it in items:
            it['opts']={k:re.sub(r'^'+k+r'\.\s*','',v) for k,v in it['opts'].items()}
            it['stem_lines']=[s for s in it['stem_lines'] if not re.match(r'^(?:非基礎$|\[跨課題)',s)]
    elif mod=='add_rev':
        items=en.items_grouped_5b(blocks,read(a),read(sol),cn.GROUP_HEADERS_ADDREV)
    elif mod=='worksheets':
        sec=qs['leaf_title'].split()[2]
        def section(k):
            result=[]
            take=False
            for b in read(k):
                if m:=re.match(r'^(?:鞏固|強化)工作紙\s*([\d.]+(?:\s*及\s*[\d.]+)?)',b.get('text','')):
                    take=re.sub(r'\s*及\s*','&',m[1])==sec
                elif take:
                    result.append(b)
            return result
        items=en.items_grouped_5b(worksheet(q,idx),section(a),section(sol),None)
    elif mod=='lesson_ws':
        chapter,sec=pair.split('_')
        a=pairs[mod,chapter]['answer']
        items=fixes.lesson(blocks,read(a),sec)
        sol=q
    else:
        items=cn.items_remedial(blocks)
        items.sort(key=lambda it:it['orig_qnum'])
        items=remedial.fix(items,blocks,q,idx)
        a=sol=q
    return [(qs['leaf_title'],it) for it in items],a,sol

def build_module(mod,num):
    ws=W/mod
    ws.mkdir(exist_ok=True)
    stats=Counter()
    ctx=cn.ItemCtx(stats)
    pairs=defaultdict(dict)
    for s in cfg['sources']:
        pairs[s['module'],s['pair_key']][s['role']]=s['key']
    pages=cn.build_page_index(mod)
    cb=ChapterBuilder(ch_num=num,ch_title=TITLES[mod],ws_sub=mod,book_prefix=BOOK,
                      book_name=name,source_pdf=str(ws/'merged_source.pdf'))
    cb.page_base=f'/workspaces/{BOOK}/{mod}/pages_3x'
    cb.fig_url_prefix=f'/workspaces/{BOOK}/{mod}/figures'
    counts=Counter()
    missing=[]
    raw=[]
    for idx,qs in enumerate(s for s in cfg['sources'] if s['module']==mod and s['role']=='question'):
        key=qs['key']
        group,a,sol=parse(mod,qs,idx,pairs)
        ext={k:v for src in {key,a,sol} for k,v in draft(src).get('media_extents',{}).items()}
        before=len(cb.items)
        for leaf,it in group:
            fixes.options(it,key)
            counts[leaf]+=1
            entry=cn.process_item(cb,ctx,pages,mod,str(ws/'figures'),{},it,leaf,list(counts).index(leaf)+1,
                                  counts[leaf],key,a,sol,ext,False)
            if entry:
                if mod=='remedial' and idx==4 and it['orig_qnum']<=6:
                    for field in ('page','answer_page','analysis_page'):
                        entry['_meta'][field]=12 if it['orig_qnum']<3 else 13
                entry['_meta']['orig_qnum']=it['orig_qnum']
                raw.append(dict(id=entry['id'],**it))
            else:
                counts[leaf]-=1
                missing.append([key,it.get('orig_id') or it['orig_qnum']])
        if before==len(cb.items):
            missing.append([key,'empty'])
    dump(ws/'parsed.json',raw)
    dump(ws/'skipped_items.json',missing)
    cb.save(label=f'{name} · {TITLES[mod]}',update_manifest=False)
    print(mod,len(cb.items),len(counts),dict(stats),'skipped',missing[:10],flush=True)

def merge():
    tree,items,datasets=[],[],[]
    stamp=datetime.now().strftime('%Y%m%d_%H%M%S')
    catalog=[f'# {name}', '', '学科为 DSE 必修数学（ID 9）。','']
    for mod in MODULES:
        ws=W/mod
        batch=json.loads((ws/'items.json').read_text('utf8'))['items']
        pages=json.loads((ws/'page_map.json').read_text('utf8'))['total_pages']
        counts=Counter(it['_meta']['section_name'] for it in batch)
        title=TITLES[mod]
        tree.append(dict(name=title,full_name=title,count=len(batch),answer_pages=[],
                         children=[dict(name=k,count=v) for k,v in counts.items()]))
        catalog.extend([f'## {title}（{len(batch)} 题）',''])
        catalog.extend(f'- {title[:2]}.{i:02} {k}（{v} 题）' for i,(k,v) in enumerate(counts.items(),1))
        catalog.append('')
        items.extend(batch)
        datasets.append(dict(id=f'{BOOK}_{mod}',label=f'{name} · {title}',shortLabel=title,count=len(batch),
                             itemsUrl=f'/workspaces/{BOOK}/{mod}/items.json',pagesBaseUrl=batch[0]['_meta']['page_base'],
                             totalPages=pages,storageKey=f'weixue_review_{BOOK}_{mod}_v1'))
    (HERE/'CATALOG.md').write_text('\n'.join(catalog),encoding='utf8')
    total=sum(ds['totalPages'] for ds in datasets)
    nsq=sum(len(i['exercise']['item_list']) for i in items)
    subject=dict(id=9,name='必修数学')
    flags=Counter(f for it in items for f in it['_meta']['flags'])
    dump(W/'full_book_items.json',dict(build_id=stamp,pipeline='docx',book_id=BOOK,book_name=name,chapter_version=name,
        subject=subject,subject_id=9,subject_name=subject['name'],source_pdf=str(ROOT/cfg['base_dir']),
        source_manifest=f'books/{BOOK}/sources.json',pages_base_url=datasets[0]['pagesBaseUrl'],
        total_pages=total,chapter_tree=tree,quality_gate=dict(status='REVIEW_DRAFT',ready_for_sync=False,flags=flags),items=items))
    dump(W/'full_book_mcp_import.json',dict(schema_target='weixue-question-bank-线上 / question_import_submit',
        subject=subject,chapter_version=name,chapter_tree=tree,summary=dict(total_items=len(items),total_sub_questions=nsq),
        list=[dict(type=i['type'],content=i['content'],exercise={**i['exercise'],'item_list':[
        {k:v for k,v in sq.items() if k!='relationTags'} for sq in i['exercise']['item_list']]}) for i in items]))
    print(sync_book_outputs(str(W),json.loads((W/'full_book_items.json').read_text('utf8'))))
    default=dict(id=f'{BOOK}_full',label=f'{name} · 全册 ({len(items)}题)',shortLabel='全册',count=len(items),
                 itemsUrl=f'/workspaces/{BOOK}/full_book_items.json',pagesBaseUrl=datasets[0]['pagesBaseUrl'],
                 totalPages=total,storageKey=f'weixue_review_{BOOK}_full_v1')
    register_book_manifest(book_id=BOOK,title=name,source_pdf_rel=cfg['base_dir'],subject_name=subject['name'],
        default_dataset=default,chapter_datasets=datasets,total_pages=total,question_count=len(items),subquestion_count=nsq,
        figure_count=len(list(W.glob('*/figures/*'))),chapter_count=len(tree),build_id=stamp,
        series=cfg['series'],category=cfg['category'])
    print(len(items),nsq,total,flags)

if __name__=='__main__':
    args=sys.argv[1:]
    for n,mod in enumerate(MODULES,1):
        if not args or mod in args:
            build_module(mod,n)
    if not args or 'merge' in args:
        merge()
