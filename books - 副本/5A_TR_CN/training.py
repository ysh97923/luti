"""MCQ training and additional revision, paired by source chapter, stream and number."""
import re
from collections import Counter, defaultdict
import common_5a as c

IMG = r'\[\[IMG:[^\]]+\]\]'
OPT = re.compile(r'(?m)(?:^|(?<=[\s\]]))([A-D])(?:\.|(?=\t))(?=[^\d]|$)')
NUMBER = re.compile(r'(?m)(?:^|(?<=[\t\]]))(\d{1,2})\.(?!\d)')
PART = re.compile(r'(?m)^\(([a-h])\)\s*')
CHS = ['圓的基本性質','圓的切線','不等式','線性規畫','三角學的應用：二維空間','三角學的應用：三維空間']


def lines(key):
    for i,b in enumerate(c.load_draft(key)['blocks']):
        if 'rows' in b:
            for row in b['rows']:
                if len(b['rows'])==1:
                    if key=='add_rev_Add_Rev_5A06_c' and i==179:
                        # Two long cells span three pages. Restore printed order.
                        runs=[]
                        for cell in row:
                            runs.extend(re.split(r'(?m)(?=^(?:'+IMG+r')?\d+\.\t)',cell))
                        for cell in sorted(filter(bool,runs),key=lambda t:int(NUMBER.search(t)[1])):
                            yield i,cell
                    else:
                        for cell in row:
                            yield i,cell
                else:
                    yield i,' ｜ '.join(row)
        else:
            yield i,b['text']


def parse(key, role, ch, rev):
    data={}
    intro={}
    default=''
    active=None
    mc=not rev
    level='初階' if rev else '多項選擇題'
    nextn=1
    for idx,raw in lines(key):
        if rev and role=='question' and idx==1:
            default=re.sub(r'\[\[DRAWING.*?\]\]', '',raw).strip()
        if rev and role=='question' and idx<2:continue
        if not rev and role=='question' and idx==0:continue
        raw=re.sub(r'\[\[DRAWING(?: (.*?))?\]\]',lambda m:m[1].replace(' | ','\n') if m[1] and (m[1].startswith('I.') or m[1]=='多項選擇題') else '',raw,flags=re.S)
        for t in raw.splitlines():
            t=t.strip()
            if not t:continue
            if t in ('初階','進階','多項選擇題'):
                level=t
                if level=='多項選擇題' and not mc:
                    mc=True
                    nextn=1
                active=None
                continue
            if rev and role=='question' and not mc:
                m=re.match(r'(.*)\((\d+) [–−-] (\d+)\)$',t)
                if m:
                    for num in range(int(m[2]),int(m[3])+1):
                        intro[num]=m[1].strip()
                    continue
                if (ch,idx) in [(1,5),(1,7),(5,8),(5,11),(5,50),(5,52),(4,23),(4,25),(4,31),(4,34)]:
                    for j,z in enumerate(re.split(r'\t\s*\t',t)):
                        data[(False,active[1]-1+j)][1].append(z)
                    continue
                if ch==4 and idx in [5,7,13,15]:
                    a,b=re.findall(IMG,t)
                    old=data[active][1].pop()
                    old=old.replace('(b)',a+'\n(b)')+b
                    data[active][1].append(old)
                    continue
            if not rev and role=='question':
                t=re.sub(r'第\s*(\d+)\s*題',r'\1.\t',t)
                t=re.sub(r'\[跨課題[：:].*?\]|非基礎','',t)
            t=re.sub(r'^((?:'+IMG+r')+)(\d{1,2}\.)(?!\d)',r'\2\t\1',t)
            start=0
            for m in NUMBER.finditer(t):
                num=int(m[1])
                if num!=nextn and not (rev and role=='answer' and num>=nextn):continue
                if t[start:m.start()].strip() and active:
                    data[active][1].append(t[start:m.start()].strip())
                active=(mc,num)
                data[active]=(level,[])
                if role=='question' and not mc:
                    data[active][1].extend([default,intro.get(num,'')])
                nextn=num+1
                start=m.end()
            if t[start:].strip() and active:
                data[active][1].append(t[start:].strip())
    result={k:(v[0],'\n'.join(x for x in v[1] if x)) for k,v in data.items()}
    if rev and role=='question':
        # Matched against the numbered page illustrations. Floating anchors can
        # live one paragraph ahead of the question, even when it is on a new page.
        targets={
            1:{10:9,11:10,15:13,16:14,18:16,19:17,24:20,28:23,32:27,42:33,43:34},
            2:{17:16,21:20,33:30,36:32,37:33},
            5:{10:10,21:25,33:38,40:45,52:55,54:57},
            6:{5:5,22:20}
        }.get(ch,{})
        for im,n in targets.items():
            tag=f'[[IMG:Add_Rev_5A0{ch}_c__image{im}.png]]'
            old,= [k for k,v in result.items() if tag in v[1]]
            level,t=result[old]
            result[old]=(level,t.replace(tag,'').strip())
            level,t=result[False,n]
            result[False,n]=(level,tag+'\n'+t)
    return result


def splitparts(t):
    pieces=PART.split(t)
    return dict(zip(pieces[1::2],pieces[2::2]))


def item(mod,ch,k,docs,qs,ans,sol):
    mc,n=k
    tag=mod,ch,k
    level,q=qs[k]
    a=ans.get(k,('', ''))[1]
    s=sol.get(k,('', ''))[1]
    flags=set()
    def clean(t):
        t=re.sub(r'\t+(?=\([a-f]\))','\n',t)
        t=re.sub(r'(?m)^(\([a-h]\))[ \t]*',r'\1 ',t)
        t=re.sub(r'(?<!\\)\$(?=(?:\d+(?:[ ,]\d{3})*(?:\.\d+)?|[xy])\s*(?:[\u4e00-\u9fff，。；、]|$))',r'\\$',t)
        z,f=c.clean(t)
        flags.update(f)
        return z.strip()
    options=correct=None
    ak=docs['answer']
    if mc:
        s=re.sub(r'^(?:答案[：:]\s*)?([A-D])_?(?:\s+|$)',r'\1\n',s)
        sl,sep,body=s.partition('\n')
        if sl.strip() in list('ABCD'):
            if sl.strip()!=a.strip(): print('CONFLICT',tag,a,sl)
            s=body
        parts=OPT.split(q)
        if parts[1::2]==list('ABCD'):
            q=parts[0]
            options=[clean(x) for x in parts[2::2]]
        elif ch==1 and mod!='add_rev':
            vals=q.splitlines()
            q='\n'.join(vals[:-4])
            options=[clean(x) for x in vals[-4:]]
        else:
            print('OPT',tag,q[:270])
        if tag==('adv_mcq',4,(True,15)):
            # Chinese page 80 repeats I. Parallel edition B reads "II only".
            options[1]='只有 II'
            flags.add('SOURCE_OPTION_CORRECTED')
        if tag==('adv_mcq',4,(True,18)):
            q=q.replace('\nII.\t$bh','\nIII.\t$bh')
            flags.add('SOURCE_NUMERAL_CORRECTED')
        if not options or not all(options) or len(set(options))!=4 or a.strip() not in list('ABCD'):
            print('CHOICE',tag,a[:44],options)
            flags.add('CHOICE_ALIGNMENT_CHECK')
        if options and a.strip() in list('ABCD'):correct=ord(a.strip())-64
    q=re.sub(r'\[\[IMG:Add_Rev_5A0[1256]_c__image(?:12|4|39|18)\.emf\.png\]\]', '', q)
    q=re.sub(r'('+IMG+r')\(([a-d])\)',r'\n(\2) \1 ',q)
    q,a,s=clean(q),clean(a),clean(s)
    if not s:flags.add('NO_ANALYSIS_SOURCE')
    if not mc:
        if ch==6 and n==1:a=a.replace('(c) 45°\n(b)','(c) 45°\n(d)')
        labels=splitparts(q)
        explicit,worked=splitparts(a),splitparts(s)
        if len(labels)>1 and explicit.keys()!=labels.keys():
            parts={name:explicit.get(name) or worked.get(name) for name in labels}
            if all(parts.values()):
                a='\n'.join(f'({name}) {val.strip()}' for name,val in parts.items())
            else:print('PART',tag,list(labels),list(explicit),list(worked))
        if k not in ans:ak=docs['solution']
        if not a:
            a=s
            ak=docs['solution']
    if not a or not q or not s:
        print('EMPTY',tag,len(q),len(a),len(s))
    return dict(qkey=docs['question'],akey=ak,skey=docs['solution'],orig=str(n),level=level,
                qtype='single_choice' if correct else 'short_answer',stem=q,options=options,
                correct=correct,answer=a,analysis=s,flags=sorted(flags))


def main():
    for mod in ('cross_mcq','adv_mcq','add_rev'):
        docs=defaultdict(dict)
        for src in c.load_sources():
            if src['module']==mod:docs[src['chapter']][src['role']]=src['key']
        leaves=[]
        for ch,d in sorted(docs.items()):
            rev=mod=='add_rev'
            qs,ans,sol=[parse(d[r],r,ch,rev) for r in ['question','answer','solution']]
            print(mod,ch,len(qs),len(ans),len(sol),'diff',qs.keys()^sol.keys(),'extra answers',ans.keys()-qs.keys())
            items=[item(mod,ch,k,d,qs,ans,sol) for k in qs]
            title=f'第{ch}章 '+CHS[ch-1] if rev or ch<5 else '第5及6章 三角學的應用：二維及三維空間'
            leaves.append(dict(order=ch,title=title,leaf_key=f'ch{ch}',items=items))
        c.write_leaves(mod,leaves)


if __name__=='__main__':
    main()
