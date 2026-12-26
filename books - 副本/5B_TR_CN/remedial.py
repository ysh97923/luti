"""Align printed question numbers and the two worksheet editions."""
from fixes import W,D,DRAW,IMG,norm
import json,re,shutil
from pathlib import Path

def table(b):
    return '\n'.join(' | '.join(row) for row in b['rows'])

def sections(blocks):
    out={}
    dest=[]
    for b in blocks:
        v=table(b) if b['type']=='tbl' else b['text']
        v=DRAW.sub('',v).strip()
        if m:=re.match(r'^(\d+)\.\s*(.*)',v,re.S):
            dest=out[int(m[1])]=[m[2]]
        elif not re.search(r'\(\d+\s*[–-]\s*\d+\)$',v):
            dest.append(v)
    return out

def parts(vals):
    return '\n'.join(f'({chr(97+i)}) {s}' for i,s in enumerate(vals))

def fix(items,bs,key,idx):
    n=idx+1
    student=W/'compare/docx_draft'
    sb=json.loads((student/(key+'.json')).read_text('utf8'))['blocks']
    bynum=sections(sb)
    tb=sections(bs)
    for it in items:
        q=it['orig_qnum']
        if n in (3,4,5):
            continue
        if n in (1,2) and q in tb:
            first,*work=tb[q]
            if '\\\\' in first:
                work.insert(0,first)
                first=first.split('\\\\')[0].strip()+'$'
            it['stem_lines']=[it['stem_lines'][0],first]
            sol='\n'.join(work)
            if n==1:
                ans=[x for x in work if '\\underline' in x]
                if len(ans)>1:
                    it['ans_raw']='；'.join(x.split('=')[0].strip(' .$')+' = $'+x.split('=')[-1].strip(' $')+'$' for x in ans)
            elif 5<=q<=8:
                sol=re.sub(r'(?<=[0-9)}])(?=x\^\{2\}\+y\^\{2\})',r' \\\\ ',sol)
            it['sol_raw']=sol
            continue
        if n in (14,15) and (q<=8 if n==14 else q<=4):continue
        if q not in bynum or q not in tb:continue
        st=bynum[q]
        if n in (8,) and q<3:
            st=[it['stem_lines'][0],*st]
        if n==7 and q>=6:
            st=[it['stem_lines'][0],*st]
        stem='\n'.join(st)
        for fn in IMG.findall(stem):
            if (student/'raw_media'/fn).is_file():
                shutil.copyfile(student/'raw_media'/fn,D/'raw_media'/fn)
        it.update(stem_lines=[norm(stem)],has_drawing=False)
        te=tb[q]
        if n==7 and q in (6,7):
            it['ans_raw']='、'.join(re.findall(r'\(([<>=])\)','\n'.join(te)))
        elif n==9:
            it['ans_raw']=parts(['分佈域','標準差','四分位數間距','標準差','分佈域'] if q==1 else ['標準差 / 方差','分佈域','四分位數間距'])
        elif n==11 and q<=2:
            it['ans_raw']=parts(re.findall(r'\(\s*([\d.]+%)\s*\)','\n'.join(te)))
        elif n==16 and q==1:
            it['ans_raw']=parts('組合 排列 組合 組合 排列 排列'.split())
        elif n==17:
            lines=re.split(r'(?m)^\s*\(([a-d])\)\s*',stem)
            it['stem_lines']=[lines[0]]+[f'({k}) {v}' for k,v in sorted(zip(lines[1::2],lines[2::2]))]
            it['ans_raw']=parts(['否，{7}','是','是','否，{♥Q, ♦2}'] if q==1 else ['是','否，{2, 4}','否，{♣K}','是'])
        elif n==18 and q==4:
            it.update(ans_raw='0.65',sol_raw='\n'.join(te[1:]))
        elif n==19 and q==1:
            it['ans_raw']=parts(['是','否','否','是'])
        elif n==20 and q==1:
            it['ans_raw']=parts([te[2],r'(i) $\frac16, \frac16, \frac1{36}$，獨立。'+'\n'+r'(ii) $\frac12, \frac5{12}, \frac14$，不獨立。'])
        elif n==8 and q in (1,2):
            it['ans_raw']='；'.join(x.split('=')[0].strip(' $')+' = $'+x.split('=')[-1].split('$')[0]+'$' for x in te[1:] if '\\underline' in x)
        elif n in (6,7,10,11,12,16,18,19,20,21):
            if n==7 and q==5:
                it['ans_raw']=te[-1]
            elif re.search(r'\(a\)',stem):
                segs=re.split(r'(?:^|\n|\|)\s*\(([a-f])\)\s*','\n'.join(te))
                sub={}
                for k,v in zip(segs[1::2],segs[2::2]):
                    values=re.findall(r'\\underline\{((?:[^{}]|\{[^{}]*\})+)\}',v)
                    if values:
                        sub[k]='，'.join('$'+x+'$' for x in values)
                if sub and set(sub)==set(re.findall(r'\(([a-f])\)',stem)):
                    it['ans_raw']='\n'.join(f'({k}) {v}' for k,v in sorted(sub.items()))
                    it['sol_raw']='\n'.join(te[1:])
    if n in (3,4,5):
        for b in bs:
            if b['type']!='tbl':continue
            rows=b['rows']
            for j,row in enumerate(rows):
                for col,cell in enumerate(row):
                    s=DRAW.sub('',cell).strip()
                    if not (m:=re.match(r'^(\d+)\.\s*(.*)',s,re.S)):continue
                    q=int(m[1])
                    it=items[q-1]
                    stem=m[2]
                    if len(rows)==1:
                        lines=stem.splitlines()
                        boundary=2 if q>=9 else 1
                        stem='\n'.join(lines[:boundary])
                        sol='\n'.join(lines[boundary:])
                    else:
                        sol=rows[j+1][col]
                    if n==5 and q<=6:
                        stem=f'[[IMG:circle181_{q}.png]]'
                        ans=['$2x-y-5=0$','$x+y+6=0$','$2x+3y-4=0$','$x-2y+8=0$','$y=7$','$x=-6$'][q-1]
                    else:
                        ans=sol.splitlines()[-1].strip('∴\t ')
                    it.update(stem_lines=[it['stem_lines'][0],stem],sol_raw=DRAW.sub('',sol),ans_raw=ans,has_drawing=False)
    return items
