"""Render original Word drawing groups on separate pages with their XML dimensions."""
from pathlib import Path
from copy import deepcopy
from collections import defaultdict
import json, re, sys, zipfile
from lxml import etree as et
from build_sources import WS, SRC, HERE, ROOT, save
sys.path.insert(0,str(ROOT/'scripts'))
from docx_extract import NS
from docx_to_pdf import convert_docx_batch_word_com
import fitz

V = WS/'vector_native'
V.mkdir(exist_ok=True)
sources = json.loads((HERE/'sources.json').read_text('utf8'))['sources']


def selected(mod, t, width, height, kind):
    if mod in ('cross_mcq','adv_mcq'):
        return '特訓班' not in t
    if mod in ('term_exam','cont_kit'):
        return not re.fullmatch(r'非基礎|任何一項|\d+(?:分數|Marks)|70',t)
    if mod == 'qb':
        return True
    if mod == 'remedial':
        return not re.search('技巧|提示|理由|例：|公式|∵|△內角和',t) and max(width,height)>24
    if mod in ('worksheets','lesson_ws'):
        return not re.search(r'[\u4e00-\u9fff]|First|work|~',t) and max(width,height)>40
    return False


def generate(mod):
    base=SRC/sources[0]['path']
    with zipfile.ZipFile(base) as z:
        data={n:z.read(n) for n in z.namelist()}
    root=et.fromstring(data['word/document.xml'])
    body=root.find('w:body',NS)
    body.clear()
    relname='word/_rels/document.xml.rels'
    rels=et.fromstring(data[relname])
    types=et.fromstring(data['[Content_Types].xml'])
    manifest=[]
    nrel=0
    def child(parent,tag,**attr):
        return et.SubElement(parent,'{'+NS['w']+'}'+tag,{'{'+NS['w']+'}'+k:str(v) for k,v in attr.items()})
    for s in sources:
        if s['module']!=mod:continue
        with zipfile.ZipFile(SRC/s['path']) as z:
            doc=et.fromstring(z.read('word/document.xml'))
            original={x.get('Id'):x for x in et.fromstring(z.read(relname))}
            ct=et.fromstring(z.read('[Content_Types].xml'))
            for w in doc.findall('.//w:drawing',NS):
                gd=w.find('.//a:graphicData',NS)
                if gd is None: continue
                kind=gd.get('uri').split('/')[-1]
                if kind not in ('wordprocessingGroup','wordprocessingCanvas'): continue
                pr=w.find('.//wp:docPr',NS)
                ext=w.find('.//wp:extent',NS)
                t=re.sub(r'\s+','',''.join(x.text or '' for x in w.findall('.//w:t',NS)))
                width,height=(int(ext.get(k))/12700 for k in ['cx','cy'])
                if not selected(mod,t,width,height,kind): continue
                page=len(manifest)+1
                manifest.append(dict(key=s['key'],shape=pr.get('name')+'::'+pr.get('id'),text=t,
                                     width=width,height=height,file=f'vec_{mod}_{page:03d}.png'))
                p=child(body,'p')
                pp=child(p,'pPr')
                if page>1:child(pp,'pageBreakBefore')
                child(pp,'spacing',before=0,after=0)
                drawing=child(child(p,'r'),'drawing')
                inline=et.SubElement(drawing,'{'+NS['wp']+'}inline')
                inline.append(deepcopy(ext))
                newpr=deepcopy(pr)
                newpr.set('id',str(page))
                newpr.set('name','Figure '+str(page))
                inline.append(newpr)
                graph=deepcopy(w.find('.//a:graphic',NS))
                inline.append(graph)
                for obj in graph.iter():
                    for att,rid in list(obj.attrib.items()):
                        if not att.startswith('{'+NS['r']+'}'):continue
                        rel=deepcopy(original[rid])
                        target=rel.get('Target')
                        assert target.startswith(('media/','embeddings/')),target
                        nrel+=1
                        new='vRel'+str(nrel)
                        newtarget=str(Path(target).with_name(new+Path(target).suffix)).replace('\\','/')
                        rel.set('Id',new)
                        rel.set('Target',newtarget)
                        obj.set(att,new)
                        rels.append(rel)
                        data['word/'+newtarget]=z.read('word/'+target)
                        for entry in ct:
                            if entry.get('Extension')==Path(target).suffix[1:] and not any(a.get('Extension')==entry.get('Extension') for a in types):
                                types.append(deepcopy(entry))
                            if entry.get('PartName')=='/word/'+target:
                                newct=deepcopy(entry)
                                newct.set('PartName','/word/'+newtarget)
                                types.append(newct)
    if not manifest: return
    sect=child(body,'sectPr')
    child(sect,'pgSz',w=16000,h=19000)
    child(sect,'pgMar',left=400,right=400,top=400,bottom=400,header=0,footer=0,gutter=0)
    for path,el in [('word/document.xml',root),(relname,rels),('[Content_Types].xml',types)]:
        data[path]=et.tostring(el,encoding='UTF-8',xml_declaration=True,standalone=True)
    with zipfile.ZipFile(V/(mod+'.docx'),'w',zipfile.ZIP_DEFLATED) as z:
        for k,v in data.items():z.writestr(k,v)
    save(V/(mod+'.json'),manifest)
    print(mod,len(manifest),flush=True)


def render(mod):
    entries=json.loads((V/(mod+'.json')).read_text('utf8'))
    pdf=fitz.open(V/(mod+'.pdf'))
    assert len(pdf)==len(entries),(mod,len(pdf),len(entries))
    index=defaultdict(dict)
    for pg,e in zip(pdf,entries):
        w,h=e['width'],e['height']
        rect=fitz.Rect(10,10,30+w,34+h)
        im=pg.get_pixmap(matrix=fitz.Matrix(3,3),clip=rect)
        im.save(str(WS/'docx_draft'/'raw_media'/e['file']))
        index[e['key']][e['shape']]=dict(file=e['file'],extent=[round(im.width*4/9),round(im.height*4/9)])
    for key,assets in index.items():
        save(V/key/'assets.json',assets)
    print(mod,len(entries),flush=True)


if __name__=='__main__':
    from build_sources import TITLES
    mods=[m for m in TITLES if m!='add_rev']
    if 'generate' in sys.argv:
        for m in mods: generate(m)
    if 'export' in sys.argv:
        convert_docx_batch_word_com([(str(V/(m+'.docx')),str(V/(m+'.pdf'))) for m in mods])
    if 'render' in sys.argv:
        for m in mods:render(m)
