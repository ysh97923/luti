"""Index original page labels within each module, including numbering resets."""
import json, re
from collections import defaultdict
import fitz
from build_sources import WS, save


def read(path):
    return json.loads(path.read_text('utf8'))


def norm(t):
    return re.sub(r'[^A-Za-z0-9\u4e00-\u9fff]', '',t)


def probes(t):
    t=re.sub(r'⟦.*?⟧|\$[^$]*\$','',t or '')
    return [v[i:i+7] for v in map(norm,t.splitlines()) for i in range(0,len(v)-4,5)]


class Pages:
    def __init__(self,mod):
        self.mod=mod
        base=WS/mod
        self.pm=read(base/'page_map.json')
        self.docs={e['key']:e for e in self.pm['entries']}
        path=base/'texts.json'
        if not path.exists() or len(read(path))!=self.pm['total_pages']:
            with fitz.open(base/'merged_source.pdf') as pdf:
                save(path,[pg.get_text() for pg in pdf])
        self.text=['']+read(path)
        self.flat=list(map(norm,self.text))
        self.marks=defaultdict(list)
        self.codes={}
        self.unknown=[]
        self.anchor={}
        for key,d in self.docs.items():
            sec=''
            kind=''
            counter=0
            mc=False
            for p in range(d['start_page'],d['end_page']+1):
                t=self.text[p]
                if mod=='qb':
                    for m in re.finditer(r'5\s*A\s*0\s*\d\s*[A-E]\s*\d\s*\d\s*\d|^解\s*$',t,re.M):
                        if m[0].startswith('5'):
                            code=norm(m[0])
                            self.codes[code]=[p,None]
                        elif self.codes[code][1] is None:self.codes[code][1]=p
                    continue
                if mod=='add_rev' and d['role']=='question' and '多項選擇題' in t:mc=True
                for line in t.splitlines():
                    z=re.sub(r'\s','',line)
                    if '多項選擇題' in z:mc=True
                    if mod in ('worksheets','lesson_ws') and d['role']!='question':
                        m=re.search(r'工作紙(\d\.\d[ABC]?)',z)
                        if m:sec=m[1];kind='';counter=0
                        if mod=='lesson_ws':
                            if z.startswith('想一想'):
                                counter+=1
                                self.marks[key,sec,'想一想'+str(counter)].append(p)
                            if z in ('例題','做一做'):kind=z
                            m=re.match(r'^(例題|做一做)(\d+(?:\.\d+)?)',z)
                            if m:self.marks[key,sec,m[0]].append(p)
                    m=re.match(r'^第(\d+)題',z)
                    if m:self.marks[key,'',m[1]].append(p)
                    m=re.match(r'^(\d{1,2})\.(?!\d)',line.strip())
                    if mod=='lesson_ws' and (sub:=re.match(r'^(\d+\.\d)(?:\.?\s|$)',line)):
                        self.marks[key,sec,kind+sub[1]].append(p)
                    if m:self.marks[key,('mc' if mc else sec),kind+m[1]].append(p)
        if mod=='qb':
            assert len(self.codes)==2006
            print('qb unmatched answer anchors',[k for k,v in self.codes.items() if not v[1]])

    def page(self,key,it,leaf,field):
        d=self.docs[key]
        a,b=d['start_page'],d['end_page']
        if a==b:return a
        n=it['orig'].split(' ')[0] if it['orig'].startswith('想一想') else it['orig'].replace(' ','')
        if self.mod=='qb':
            q,s=self.codes[n]
            return q if field=='stem' else s or q
        sec=''
        if self.mod=='add_rev' and it['level']=='多項選擇題':sec='mc'
        if self.mod in ('worksheets','lesson_ws') and key!=it['qkey']:
            sec=re.search(r'\d\.\d[ABC]?',leaf['title'])[0]
        if self.mod=='lesson_ws' and key==it['qkey']:
            s=re.search(r'(\d\.\d[ABC]?)',leaf['title'])[0]
            sec=s
        choice=self.marks[key,sec,n]
        if self.mod=='lesson_ws' and not choice:
            choice=self.marks[key,'',n]
        if self.mod=='add_rev' and not choice:
            choice=self.marks[key,'mc' if not sec else '',n]
        anchor=(key,sec,field)
        low=self.anchor.get(anchor,a)
        if choice and max(choice)>=low:choice=[p for p in choice if p>=low]
        possible=set(choice) or set(range(low,b+1))
        hints=probes(it[field])
        def score(p):
            return (sum(1 for x in hints if x in self.flat[p]),p if self.mod=='worksheets' and field=='stem' else -p)
        page=max(possible,key=score)
        if not choice and not score(page)[0]:
            self.unknown.append((leaf['order'],n,field,page,key))
        self.anchor[anchor]=page
        return page

    def meta(self,it,leaf):
        out=dict(total_pages=self.pm['total_pages'],source_key=it['qkey'],orig_qnum=it['orig'])
        for name,key,field in [('question','qkey','stem'),('answer','akey','answer'),('analysis','skey','analysis')]:
            doc=it.get(key) or it['qkey']
            out[name+'_doc']={k:self.docs[doc][k] for k in ('key','label','start_page','end_page')}
            if doc==it['qkey'] and name!='question' and self.mod!='qb':p=out['page']
            elif name=='analysis' and doc==it['akey']:p=out['answer_page']
            else:p=self.page(doc,it,leaf,field)
            out['page' if name=='question' else name+'_page']=p
        return out


if __name__=='__main__':
    for path in WS.glob('*/leaves.json'):
        m=Pages(path.parent.name)
        for leaf in read(path)['leaves']:
            for it in leaf['items']:m.meta(it,leaf)
        print(m.mod,len(m.unknown),[(i,j,k,p) for i,j,k,p,_ in m.unknown][:18])
        save(path.parent/'unmatched.json',m.unknown)
