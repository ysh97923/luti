"""Build the 2A teacher-resource review draft; unresolved gates stay explicit."""
from pathlib import Path
from collections import Counter
import json,re,sys,hashlib,shutil
from datetime import datetime
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts'))
import parse_1a_tr as base
from page_index import SourcePages
from table_text import table_text
from weixue_builder import ChapterBuilder,register_book_manifest,text_to_pt,split_parts,make_key
BOOK='2A_TR';WS=ROOT/'workspaces'/BOOK;DRAFT=WS/'docx_draft'
base.BOOK_ID=BOOK;base.WS_DIR=str(WS);base.RAW_MEDIA_DIR=str(DRAFT/'raw_media')
Q=re.compile(r'^(\d{1,3})\.\s+(.*)$',re.S)
def qmatch(text):
 text=re.sub(r'\[\[DRAWING.*?\]\]','',text)
 m=Q.match(text)
 if m:return m
 m=re.search(r'(\d{1,3})\.\t+(.*)$',text,re.S)
 return m

def load(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def save(p,o):Path(p).write_text(json.dumps(o,ensure_ascii=False,indent=2),encoding='utf-8')

def regenerate_verified_crops(specifications):
 from crop_3x_tool import set_source,smart_crop_3x
 for spec in specifications.values():
  directory=WS/spec['module']
  set_source(str(directory/'merged_source.pdf'),str(directory/'pages_3x'))
  for part in spec.get('parts',[spec]):
   target=directory/'figures'/part['file']
   # Crop the verified full-page render. MuPDF's clipped renderer can omit
   # zero-height vector paths (e.g. triangle F's horizontal base on p526).
   smart_crop_3x(part.get('page',spec.get('page')),part['bbox_norm'],str(target),pad=18,auto_expand=False,use_lanczos_refine=False)
   if part.get('white_border'):
    from PIL import Image,ImageOps
    with Image.open(target) as source:
     ImageOps.expand(source,border=part['white_border'],fill='white').save(target)
def blocks(s):return load(DRAFT/(s['key']+'.json'))['blocks']
def raw(b):
 if b['type']=='p':return b['text']
 if not any('[[IMG:' in cell or '[[DRAWING' in cell for row in b['rows'] for cell in row):return table_text(b['rows'])
 rows=b['rows'];lines=[];index=0
 while index<len(rows):
  row=rows[index]
  captions=rows[index+1] if index+1<len(rows) else []
  if len(row)==len(captions) and any('[[IMG:' in cell for cell in row) and all(re.fullmatch(r'[A-Z]|[A-D]\.|\([a-f]\)',caption.strip()) for caption in captions):
   for cell,caption in zip(row,captions):
    label=caption.strip()
    if re.fullmatch(r'[A-Z]',label):label='Figure '+label+':'
    lines.append(label+'\n'+cell)
   index+=2
  else:
   lines.append(' | '.join(row));index+=1
 return '\n'.join(lines)
def trim(s):
 # Drawing hints can contain nested image tokens. Remove the entire outer token.
 # MTEF's left-brace PILE has its brace after the rows; retain all decoded rows.
 s=re.sub(r'\$([^$]*?\\\\[^$]*?)\{\s*\$\[\[CHECK\]\]',lambda m:'$\\begin{cases} '+m[1]+' \\end{cases}$',s)
 s=s.replace('\uf040','≅')
 # Terminate degree commands before adjacent variable or Celsius text.
 s=s.replace(r'\circn',r'\circ{}n').replace(r'\circC',r'\circ{}C')
 images=[];drawing=False
 def token(m):
  nonlocal drawing
  t=m[0]
  if t.startswith('[[DRAWING'):drawing=True;return ''
  images.append(t[6:-2]);return ''
 s=re.sub(r'\[\[DRAWING(?:[^\[]|\[\[IMG:[^\]]+\]\])*?\]\]|\[\[IMG:[^\]]+\]\]',token,s)
 lines=[]
 for line in s.splitlines():
  if re.match(r'^(?:Workbook \d[A-B]\s+Chapter|Instant Practice|Self Check|Level \d|Lesson Worksheets)',line,re.I):continue
  if re.match(r'^\s*(?:Refer to (?:HK|TSA|Book)|Public Exam Reference:|\(\d+\s*marks?\)|END\s*$)',line,re.I):continue
  line=re.sub(r'\s+\d+[AM](?:\s*\+\s*\d+[AM])*\s*$','',line)
  line=re.sub(r'\s*\(\d+\s*marks?\)\s*$','',line,flags=re.I)
  # Escape currency only outside balanced formula tokens.
  parts=re.split(r'(\$\$.*?\$\$|\$(?:\\.|[^$\n])+\$)',line)
  for i in range(1,len(parts),2):
   token=parts[i];inner=token[2:-2] if token.startswith('$$') else token[1:-1]
   words=re.sub(r'\\[A-Za-z]+','',inner)
   if re.match(r'\d',inner) and re.search(r'\b[A-Za-z]{3,}\b',words) and not re.search(r'\\(?:text|mathrm|operatorname)\b',inner):
    parts[i]=r'\$'+inner+r'\$'
   else:
    inner=re.sub(r'(?<!\\)%',r'\\%',inner)
    if '\\\\' in inner and not re.search(r'\\begin\{(?:cases|array|aligned)',inner):inner=r'\begin{aligned}'+inner+r'\end{aligned}'
    parts[i]=('$$'+inner+'$$') if token.startswith('$$') or '\\begin{aligned}' in inner else '$'+inner+'$'
  for i in range(0,len(parts),2):parts[i]=re.sub(r'(?<!\\)\$(?=[\w\d])',r'\\$',parts[i])
  line=''.join(parts).replace('\uf0ae','→').replace('\uf0e8','⇒').replace('\uf0a2',"'")
  if line.strip():lines.append(line.strip())
 return '\n'.join(lines),images,drawing


DRAWING_TOKEN=re.compile(r'\[\[DRAWING(?:[^\[]|\[\[IMG:[^\]]+\]\])*?\]\]')
IMAGE_TOKEN=re.compile(r'\[\[IMG:([^\]]+)\]\]')


def answer_parts(text):
    matches=list(re.finditer(r'(?:^|\n|\t| {2,})\s*(?:\|\s*)?\(([a-f])\)\s*(?:\|\s*)?',text))
    if not matches:return []
    labels=[m[1] for m in matches]
    if len(labels)!=len(set(labels)):return []
    return [(m[1],text[m.end():matches[i+1].start() if i+1<len(matches) else len(text)].strip()) for i,m in enumerate(matches)]


def tail_answers(blocks):
    result={};active=False;number=None;lines=[]
    def flush():
        if number is not None:result[number]='\n'.join(lines).strip()
    for block in blocks:
        text=raw(block).strip()
        if re.fullmatch(r'Answers?',text,re.I):active=True;continue
        if not active:continue
        match=re.match(r'^(\d{1,3})\.\s*(.*)$',text,re.S) if block['type']=='p' else None
        if match:
            flush();number=int(match[1]);lines=[match[2]]
        elif number is not None:lines.append(text)
    flush()
    return result


def render_source(raw_text,mod,extents,seed):
 """Keep original bitmap positions inside the corresponding question/answer part."""
 raw_text='\n'.join(line for line in raw_text.splitlines()
                    if not re.match(r'^Refer to (?:HK|TSA|Book)',IMAGE_TOKEN.sub('',DRAWING_TOKEN.sub('',line)).strip(),re.I))
 raw_text=DRAWING_TOKEN.sub('',raw_text)
 result=[];cursor=0
 for i,match in enumerate(IMAGE_TOKEN.finditer(raw_text)):
  before=trim(raw_text[cursor:match.start()])[0]
  if before:result.extend(text_to_pt(before,f'{seed}_text{i}'))
  filename=match[1];source=DRAFT/'raw_media'/filename
  if source.is_file() and source.suffix.lower() in ('.png','.jpg','.jpeg','.gif'):
   short=hashlib.md5(filename.encode('utf-8')).hexdigest()[:12]+source.suffix.lower()
   target=WS/mod/'figures'/short
   if not target.exists() or source.stat().st_mtime>target.stat().st_mtime:shutil.copy2(source,target)
   figure={'file':short,'width':base.compute_logical_width(str(source),extents.get(filename))}
   result.extend(text_to_pt('',f'{seed}_image{i}',figure=figure,fig_url_prefix=f'/workspaces/{BOOK}/{mod}/figures'))
  cursor=match.end()
 after=trim(raw_text[cursor:])[0]
 if after:result.extend(text_to_pt(after,f'{seed}_tail'))
 return result


def apply_rich_parts(item,q,mod,extents):
 """Pair subquestion images with their own stems and answers, including image-only answers."""
 prefix,parts=split_parts(DRAWING_TOKEN.sub('',q['stem']))
 answers=answer_parts(DRAWING_TOKEN.sub('',q['answer']))
 analyses=answer_parts(DRAWING_TOKEN.sub('',q['analysis']))
 amap=dict(answers);smap=dict(analyses);subs=item['exercise']['item_list'];seed=item['id']
 if item['type'] in ('single_choice','multiple_choice'):
  subs[0]['text']=render_source(q['stem'],mod,extents,seed+'_stem')
  for opt,(letter,value) in zip(subs[0]['options'],q['opts'].items()):
   opt['text']=render_source(value,mod,extents,seed+'_opt'+letter)
   opt['text_json']=opt['text']
  subs[0]['analysis']=render_source(q['analysis'],mod,extents,seed+'_analysis')
 elif parts and len(parts)==len(subs):
  item['content']=render_source(prefix,mod,extents,seed+'_common')
  for i,((label,stem),sq) in enumerate(zip(parts,subs)):
   sq['text']=render_source(stem,mod,extents,f'{seed}_stem{i}')
   sq['answer']=render_source(amap.get(label,q['answer'] if i==0 and not answers else ''),mod,extents,f'{seed}_ans{i}')
   sq['analysis']=render_source(smap.get(label,q['analysis'] if i==0 and not analyses else ''),mod,extents,f'{seed}_ana{i}')
 else:
  subs[0]['text']=render_source(q['stem'],mod,extents,seed+'_stem')
  subs[0]['answer']=render_source(q['answer'],mod,extents,seed+'_answer')
  subs[0]['analysis']=render_source(q['analysis'],mod,extents,seed+'_analysis')


def portable_plain(obj):
 if isinstance(obj,list):return '\n'.join(portable_plain(v) for v in obj)
 if isinstance(obj,dict):return portable_plain(obj['children']) if 'children' in obj else obj.get('text',obj.get('latex',''))
 return ''

def normalize_option_rows(lines):
 result=[];index=0
 while index<len(lines):
  line=lines[index];labels=re.findall(r'(?<!\S)([A-D])\.(?=\s|$)',line)
  residue=re.sub(r'(?<!\S)[A-D]\.(?=\s|$)','',line).strip()
  following=lines[index+1] if index+1<len(lines) else ''
  pictures=IMAGE_TOKEN.findall(following)
  if labels and not residue and len(pictures)==len(labels) and not IMAGE_TOKEN.sub('',following).strip():
   result.extend(letter+'. [[IMG:'+filename+']]' for letter,filename in zip(labels,pictures));index+=2
  else:result.append(line);index+=1
 return result


def resolve_source_omissions(item,q,mod,extents):
 """Use an explicit proof target or the existing worked diagram instead of 'answer skipped'."""
 prefix,parts=split_parts(DRAWING_TOKEN.sub('',q['stem']))
 omitted_whole=bool(re.fullmatch(r'\s*\(The answer is skipped\.\)\s*',trim(q['answer'])[0],re.I))
 for i,sq in enumerate(item['exercise']['item_list']):
  if 'skipped' not in portable_plain(sq.get('answer',[])).lower() and not (omitted_whole and not sq.get('answer')):continue
  original_stem=parts[i][1] if parts and len(parts)==len(item['exercise']['item_list']) else q['stem']
  # Declarative "the data show ..." is not an instruction to prove anything.
  proof_pattern=r'(?:\bprove\s+(?:that\s+)?|\bshow\s+that\s+|(?:^|[.!?]\s+|\n)\s*(?:\([a-f]\)\s*)?show\s+)(.+)'
  proof=re.search(proof_pattern,original_stem,re.I|re.S)
  if not proof:proof=re.search(proof_pattern,prefix,re.I|re.S)
  if proof:
   target=re.split(r'\.\s|\n(?:Find|Calculate)',proof[1],1)[0].strip().rstrip('.')
   sq['answer']=render_source(target,mod,extents,f"{item['id']}_proof_target{i}")
   sq['answer_provenance']='explicit proof target in the original question; proof retained in analysis'
  else:
   figures=[b for b in sq.get('analysis',[]) if any(c.get('_type')=='image' for c in b.get('children',[]))]
   if figures:
    sq['answer']=json.loads(json.dumps(figures))
    sq['answer_provenance']='original worked-answer diagram'
def parse_marked(bs):
 texts=[raw(b).strip() for b in bs];answers=[i for i,t in enumerate(texts) if re.match(r'^Answer\s*:\s*$',t,re.I)]
 starts=[];prior=-1
 for a in answers:
  candidates=[i for i in range(prior+1,a) if qmatch(texts[i])]
  if not candidates:raise ValueError(f'No question before answer block {a}')
  starts.append(candidates[-1]);prior=a
 out=[]
 for n,(start,a) in enumerate(zip(starts,answers)):
  end=starts[n+1] if n+1<len(starts) else len(texts)
  sol=next((i for i in range(a+1,end) if re.match(r'^Solution\s*:\s*$',texts[i],re.I)),end)
  waf=next((i for i in range(sol+1,end) if re.match(r'^Wrong Answer Feedback',texts[i],re.I)),end)
  m=qmatch(texts[start])
  source_line=texts[start]
  original_anchor=re.search(r'(?<!\d)'+re.escape(m[1])+r'\.(?!\d)\s+(.*)$',source_line,re.S)
  if original_anchor is None:raise ValueError('Cannot preserve numbered source block '+str(start))
  floating_prefix=source_line[:original_anchor.start()].strip()
  stem=[original_anchor[1],floating_prefix,*texts[start+1:a]];opts={};ss=[]
  for line in normalize_option_rows(stem):
   chunks=re.split(r'(?:\t+| {2,})(?=[A-D]\.(?:\s|$))',line)
   for chunk in chunks:
    o=re.match(r'^((?:\[\[IMG:[^\]]+\]\]\s*)*)([A-D])(?:\.\s*|\t+)(.*)$',chunk,re.S)
    if o:opts[o[2]]=o[1]+o[3]
    else:ss.append(chunk)
  out.append({'qn':int(m[1]),'stem':'\n'.join(ss),'answer':'\n'.join(texts[a+1:sol]),'analysis':'\n'.join(texts[sol+1:waf]) if sol<end else '', 'opts':opts,'block':start})
 return out

def pairkey(s):
 name=Path(s['path']).stem.lower().replace('bridgingexercise_s2','bridgingexercises2')
 return s['module']+'::'+re.sub(r'_(?:solqas|sol|solutions?|answers|ans|s|e)(?=_|$)','',name)

def main():
 cfg=load(ROOT/'books/2A_TR/sources.json');cat=load(ROOT/'books/2A_TR/catalog.json');name=cfg['book_name']
 sources={s['key']:s for s in cfg['sources']};solutions={pairkey(s):s for s in cfg['sources'] if s['role']=='solution'}
 checks_path=ROOT/'books/2A_TR/visual_checks.json'
 visual=load(checks_path) if checks_path.exists() else {}
 visual_current=bool(visual) and all(sources.get(k,{}).get('md5')==v for k,v in visual.get('source_md5',{}).items())
 crops_path=ROOT/'books/2A_TR/figure_crops.json'
 manual_crops=load(crops_path) if crops_path.exists() else {}
 regenerate_verified_crops(manual_crops)
 corrections_path=ROOT/'books/2A_TR/source_corrections.json'
 corrections=load(corrections_path) if corrections_path.exists() else {'blocks':{},'items':{}}
 exceptions_path=ROOT/'books/2A_TR/figure_text_exceptions.json'
 figure_exceptions=load(exceptions_path) if exceptions_path.exists() else {}
 allitems=[];tree=[];datasets=[];issues=[];summary=[]
 for ti,t in enumerate(cat['catalog_tree'],1):
  mod=t['module'];cb=ChapterBuilder(ti,t['name'],mod,book_prefix=BOOK,book_name=name,source_pdf=str(WS/mod/'merged_source.pdf'))
  pi=base.build_mod_page_index(mod);cb.page_base=f'/workspaces/{BOOK}/{mod}/pages_3x';total=pi['total_pages'] if pi else 0
  pm_path=WS/mod/'page_map.json'
  source_pages=SourcePages(WS/mod,load(pm_path) if pm_path.exists() else None)
  children=[]
  for si,leaf in enumerate(t['children'],1):
   s=sources[leaf['source_key']];sol=solutions.get(pairkey(s));canonical=sol or s;d=load(DRAFT/(canonical['key']+'.json'))
   source_ready=source_pages.ready_for(s['key']) and source_pages.ready_for(canonical['key'])
   for change in corrections.get('blocks',{}).get(canonical['key'],[]):
    block=d['blocks'][change['index']]
    if block.get('text')!=change['before']:raise ValueError('Source correction no longer matches '+canonical['key'])
    block['text']=change['after']
   try:
    if sol or mod=='qb':qs=parse_marked(d['blocks'])
    else:
     structured_blocks=[{'type':'p','text':text} for text in normalize_option_rows([raw(block) for block in d['blocks']])]
     parsed,am,sm=base.parse_generic_blocks(structured_blocks)
     am=tail_answers(d['blocks']) or am
     qs=[{'qn':q['orig_qnum'],'stem':'\n'.join(q['stem_lines']),'answer':am.get(q['orig_qnum'],''),'analysis':sm.get(q['orig_qnum'],''),'opts':q['opts'],'block':None} for q in parsed]
   except Exception as e:issues.append({'source':s['key'],'error':str(e)});continue
   if not qs:issues.append({'source':s['key'],'error':'No questions extracted'})
   for qi,q in enumerate(qs,1):
    item_correction=corrections.get('items',{}).get(f'{mod}_s{si:03d}_{qi:02d}')
    if item_correction:
     q.update({k:v for k,v in item_correction.items() if k in ('stem','answer','analysis')})
    st,ims,dr=trim(q['stem']);ans,ai,adr=trim(q['answer']);ana,ani,andr=trim(q['analysis']);flags=[]
    if dr or adr or andr:flags.append('VECTOR_VISUAL_REVIEW_REQUIRED')
    if re.search(r'\[\[(?:CHECK|EQ_CHECK)',st+ans+ana):flags.append('FORMULA_VISUAL_REVIEW_REQUIRED')
    figs=[];af=[];extent=d.get('media_extents',{})
    for fn in dict.fromkeys(ims):
     f=base.copy_fig_to_mod(fn,str(WS/mod/'figures'),extent_px=extent.get(fn),overwrite=False)
     if f:figs.append(f)
    for fn in dict.fromkeys(ai+ani):
     f=base.copy_fig_to_mod(fn,str(WS/mod/'figures'),extent_px=extent.get(fn),overwrite=False)
     if f:af.append(f)
    opts=[];ofs=[]
    for letter,value in q['opts'].items():
     ot,oi,odr=trim(value);opts.append(ot);of=[]
     for fn in oi:
      f=base.copy_fig_to_mod(fn,str(WS/mod/'figures'),extent_px=extent.get(fn),overwrite=False)
      if f:of.append(f)
     ofs.append(of or None)
     if odr:flags.append('VECTOR_VISUAL_REVIEW_REQUIRED')
    choice_answer=ans.replace('$','').strip().rstrip('.')
    letters=re.findall(r'\b[A-D]\b',choice_answer) if re.fullmatch(r'[A-D\s,.;andor]+',choice_answer) else []
    choice=len(opts)==4 and len(q['opts'])==4 and letters
    typ=('single_choice' if len(set(letters))==1 else 'multiple_choice') if choice else 'short_answer'
    if opts and not choice:
     flags.append('CHOICE_ALIGNMENT_REQUIRED');st+='\n'+'\n'.join(k+'. '+v for k,v in q['opts'].items())
    if not ans and not choice:flags.append('MISSING_SOURCE_ANSWER')
    page=source_pages.locate(s['key'],q['qn'],st)
    canonical_record=source_pages.locate_record(canonical['key'],q['qn'],st)
    if canonical_record and (sol or mod=='qb'):
     ap=canonical_record['answer_page'];analysis_page=canonical_record['analysis_page']
    else:
     answer_record=source_pages.locate_record(canonical['key'],q['qn'],ans,answer_tail=True)
     ap=answer_record['page'] if answer_record else None;analysis_page=None
    if not source_ready:flags.append('SOURCE_EXPORT_PENDING')
    flags.append('PAGE_ALIGNMENT_REVIEW_REQUIRED')
    structure_stem=DRAWING_TOKEN.sub('',q['stem'])
    cb.add(f's{si:03d}',leaf['name'],qi,page,1,typ,structure_stem,ans,options=opts if choice else None,correct=[ord(x)-64 for x in set(letters)] if choice else None,figure=figs or None,option_figures=ofs if choice else None,answer_page=ap,analysis=ana,analysis_figure=af or None,flags=list(set(flags)))
    it=cb.items[-1];m=it['_meta'];m.update(chapter_name=t['name'],section_name=leaf['name'],source_qnum=q['qn'],source_key=s['key'],canonical_source_key=canonical['key'],canonical_block=q['block'],total_pages=total,source_ready=source_ready,analysis_page=analysis_page,chapter_answer_pages=[ap] if ap else [],chapter_path=f"{name} > {t['name']} > {leaf['name']}")
    exception=figure_exceptions.get(it['id'])
    if exception and exception.get('source_md5')==canonical.get('md5') and exception.get('visual_verified'):m['figure_not_required']=exception
    if item_correction:m['source_correction']=item_correction.get('provenance','checked against source')
    apply_rich_parts(it,q,mod,extent)
    resolve_source_omissions(it,q,mod,extent)
    if item_correction and item_correction.get('choice_parts'):
     it['type']='single_choice';it['content']=[]
     it['exercise'].update(type='single_choice',type_id=7)
     grouped=[]
     for part_index,part in enumerate(item_correction['choice_parts'],1):
      opts=[]
      for option_index,value in enumerate(part['options'],1):
       pt=render_source(value,mod,extent,f"{it['id']}_part{part_index}_opt{option_index}")
       opts.append({'id':0,'text':pt,'text_json':pt,'text_is_rich':True,'is_right':option_index==part['correct']})
      grouped.append({'id':0,'sort':part_index,'type_code':'single_choice','text':render_source(part['stem'],mod,extent,f"{it['id']}_part{part_index}"),'options':opts,'analysis':render_source(part.get('analysis',''),mod,extent,f"{it['id']}_part{part_index}_analysis"),'text_is_rich':True})
     it['exercise']['item_list']=grouped
     m['flags']=[flag for flag in m['flags'] if flag!='CHOICE_ALIGNMENT_REQUIRED']
    crop=manual_crops.get(it['id'])
    if crop and crop['source_key']==canonical['key'] and (WS/mod/'figures'/crop['file']).exists():
     # Replace only the shared illustration; preserve all subquestion/answer assets.
     if crop.get('placement')=='subquestion_panel':
      part=it['exercise']['item_list'][crop['sub_index']]
      part['text']=[block for block in part['text'] if not any(child.get('_type')=='image' for child in block.get('children',[]))]
      part['text'].extend(text_to_pt('',it['id']+'_verified_panel',figure={'file':crop['file'],'width':crop['width']},fig_url_prefix=f'/workspaces/{BOOK}/{mod}/figures'))
     elif crop.get('placement')=='subquestion_figures':
      for part in crop['parts']:
       it['exercise']['item_list'][part['sub_index']]['text'].extend(text_to_pt('',it['id']+'_verified_part'+str(part['sub_index']),figure={'file':part['file'],'width':part['width']},fig_url_prefix=f'/workspaces/{BOOK}/{mod}/figures'))
     elif crop.get('placement')=='replace_image':
      for part in crop.get('parts',[crop]):
       original=hashlib.md5(part['replaces'].encode('utf-8')).hexdigest()[:12]+Path(part['replaces']).suffix
       replacements=[0]
       def replace_image(node):
        if isinstance(node,dict):
         if node.get('_type')=='image' and node.get('src','').endswith('/'+original):
          node['src']=f'/workspaces/{BOOK}/{mod}/figures/'+part['file']
          node['_local_file']=part['file'];node['caption']=part['file']
          node['width']=part['width'];node.setdefault('styles',{})['width']=part['width'];replacements[0]+=1
         for value in node.values():replace_image(value)
        elif isinstance(node,list):
         for value in node:replace_image(value)
       replace_image(it)
       if not replacements[0]:raise ValueError('Verified replacement image was not found: '+it['id']+' / '+part['replaces'])
     elif crop.get('placement')=='stem':
      if len(it['exercise']['item_list'])!=1:raise ValueError('Whole-stem crop requires one subquestion: '+it['id'])
      it['content']=[]
      it['exercise']['item_list'][0]['text']=text_to_pt(crop['stem_text'],it['id']+'_verified_stem',figure={'file':crop['file'],'width':crop['width']},fig_url_prefix=f'/workspaces/{BOOK}/{mod}/figures')
     else:
      it['content']=[block for block in it['content'] if not any(c.get('_type')=='image' for c in block.get('children',[]))]
      it['content'].extend(text_to_pt('',it['id']+'_verified_crop',figure={'file':crop['file'],'width':crop['width']},fig_url_prefix=f'/workspaces/{BOOK}/{mod}/figures'))
     m['figure']={'file':crop['file'],'width':crop['width']}
     m['flags']=[f for f in m['flags'] if f not in ('VECTOR_VISUAL_REVIEW_REQUIRED','SPECIAL_SYMBOL_CHECK')]
     if 'HAS_FIGURE' not in m['flags']:m['flags'].append('HAS_FIGURE')
     m['figure_visual_review']=crop
    if all(sq.get('answer') for sq in it['exercise']['item_list']):
     m['flags']=[f for f in m['flags'] if f not in ('MISSING_ANSWER','MISSING_SOURCE_ANSWER')]
    reviewed=visual.get('items',{}).get(it['id']) if visual_current else None
    if reviewed and source_ready and [s['key'],canonical['key']]==visual['source_keys']:
     m.update(page=reviewed['question_page'],answer_page=reviewed['answer_page'],analysis_page=reviewed['analysis_page'],chapter_answer_pages=[reviewed['answer_page']],visual_review={'scope':reviewed['scope'],'evidence':visual['evidence']})
     m['flags']=[f for f in m['flags'] if f!='PAGE_ALIGNMENT_REVIEW_REQUIRED']
    for field,entry in [('question_doc',s),('answer_doc',canonical),('analysis_doc',canonical)]:
     if item_correction and item_correction.get('supplementary') and field!='question_doc':continue
     if field=='analysis_doc' and not ana:continue
     if field=='answer_doc' and not ans:continue
     e=pi['by_key'].get(entry['key']) if pi else None
     if e:m[field]={k:e[k] for k in ('label','start_page','end_page')}
    it['exercise']['title']=f"{t['name']} · {leaf['name']} #{qi:02d}"
    for sq in it['exercise']['item_list']:
     sq['relationTags']=[{'subject':{'id':9,'name':'必修数学'},'chapter':[{'name':name},{'name':t['name']},{'name':leaf['name']}],'subject_tag':[{'node_id':0,'node_name':f'第{qi}题'}]}]
     if sq.get('type_code')=='short_answer' and not sq.get('answer'):m['flags'].append('SUBANSWER_ALIGNMENT_REQUIRED')
    allitems.append(it)
   children.append({'name':leaf['name'],'count':len(qs)})
   summary.append({'source':s['key'],'canonical':canonical['key'],'questions':len(qs),'has_page_map':bool(pi)})
  cb.save(name+' · '+t['name'],update_manifest=False)
  tree.append({'name':t['name'],'count':len(cb.items),'children':children})
  datasets.append({'id':f'{BOOK}_{mod}','label':name+' · '+t['name'],'shortLabel':t['name'],'count':len(cb.items),'itemsUrl':f'/workspaces/{BOOK}/{mod}/items.json','pagesBaseUrl':cb.page_base,'totalPages':total,'storageKey':f'{BOOK}_{mod}_v1'})
 counts=Counter(f for it in allitems for f in set(it['_meta']['flags']))
 total_sub=sum(len(it['exercise']['item_list']) for it in allitems)
 quality={'ready_for_sync':False,'stage':'review_draft','visual_review_complete':False,'issue_counts':dict(counts),'parse_errors':issues}
 build=datetime.now().isoformat(timespec='seconds')
 full={'build_id':build,'pipeline':'docx','chapter_version':name,'subject':{'id':9,'name':'必修数学'},'chapter_tree':tree,'items':allitems,'quality_gate':quality,'total_pages':datasets[0]['totalPages'],'pages_base_url':datasets[0]['pagesBaseUrl'],'source_manifest':'books/2A_TR/sources.json','source_pdf':cfg['base_dir']}
 save(WS/'full_book_items.json',full)
 save(WS/'full_book_mcp_import.json',{'chapter_version':name,'subject':full['subject'],'chapter_tree':tree,'quality_gate':quality,'summary':{'total_items':len(allitems),'total_sub_questions':total_sub},'list':[{'type':it['type'],'content':it['content'],'exercise':{**it['exercise'],'item_list':[{k:v for k,v in sq.items() if k!='relationTags'} for sq in it['exercise']['item_list']]}} for it in allitems]})
 save(WS/'quality_report.json',{'build_id':build,**quality,'source_summary':summary})
 ds={**datasets[0],'id':BOOK+'_full','label':name+' · 全套草稿','itemsUrl':f'/workspaces/{BOOK}/full_book_items.json','count':len(allitems),'shortLabel':'全套草稿'}
 register_book_manifest(book_id=BOOK,title=name,source_pdf_rel=cfg['base_dir'],subject_name='必修数学',default_dataset=ds,chapter_datasets=datasets,total_pages=sum(x['totalPages'] for x in datasets),question_count=len(allitems),subquestion_count=total_sub,figure_count=len(list(WS.glob('*/figures/*'))),chapter_count=len(tree),build_id=build,series=cfg['series'],category='教师资源')
 print('Review draft:',len(allitems),'questions,',total_sub,'parts. Gates:',dict(counts),'Parse errors:',len(issues))
if __name__=='__main__':
 if '--crops-only' in sys.argv:regenerate_verified_crops(load(ROOT/'books/2A_TR/figure_crops.json'))
 else:main()

