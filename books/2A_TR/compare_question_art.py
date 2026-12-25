"""List source/canonical illustration-count differences for manual reconciliation.

Counts and source anchors are mechanical inventory only, never a visual verdict.
"""
import json,re,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import build_book as b

def normalize(text):
 text=b.DRAWING_TOKEN.sub('',b.IMAGE_TOKEN.sub('',text))
 return re.sub(r'[^a-z0-9]','',text.lower())
def art(text):
 text=text.replace('[[DRAWING]]','')
 return len(b.IMAGE_TOKEN.findall(text))+len(b.DRAWING_TOKEN.findall(text))

def question_span(lines):
 result=[]
 for line in lines:
  visible=b.DRAWING_TOKEN.sub('',b.IMAGE_TOKEN.sub('',line)).strip()
  if re.match(r'^(?:\d+\.\d+\s|What Did I Learn|What Can I Do|☑|Integrated Questions|Multiple.choice Questions|►|Example\b|Answers?\s*:|Solutions?\s*:|Reflection\b|END\b)',visible,re.I):break
  if re.match(r'^(?:\[\[DRAWING\]\])?Refer to (?:TSA|HK|Book)',line,re.I):continue
  result.append(line)
 return '\n'.join(result)

def main():
 data=b.load(b.WS/'full_book_items.json');cache={};out=[];unmatched=[]
 for it in data['items']:
  m=it['_meta'];key=m['source_key'];canonical=m['canonical_source_key']
  if key==canonical:continue
  if key not in cache:
   texts=[b.raw(x).strip() for x in b.load(b.DRAFT/(key+'.json'))['blocks']]
   anchors=[(i,b.qmatch(t)) for i,t in enumerate(texts) if b.qmatch(t)]
   cache[key]=[(int(match[1]),normalize(match[2]),question_span(texts[i:anchors[j+1][0] if j+1<len(anchors) else len(texts)]),i) for j,(i,match) in enumerate(anchors)]
  cb=b.load(b.DRAFT/(canonical+'.json'))['blocks'] if canonical not in cache else None
  if cb is not None:cache[canonical]=cb
  cb=cache[canonical]
  anchor=m['canonical_block']
  if anchor is None:continue
  opening=b.qmatch(b.raw(cb[anchor]));needle=normalize(opening[2])
  candidates=[r for r in cache[key] if r[0]==m['source_qnum'] and r[1]==needle]
  if len(candidates)!=1:
   unmatched.append({'id':it['id'],'matching_anchors':len(candidates)});continue
  qn,_,question,block=candidates[0]
  end=next((i for i in range(anchor+1,len(cb)) if re.match(r'^Answer\s*:',b.raw(cb[i]).strip(),re.I)),len(cb))
  stem='\n'.join(b.raw(x) for x in cb[anchor:end])
  if art(question)>art(stem):out.append({'id':it['id'],'source':key,'canonical':canonical,'source_block':block,'canonical_block':anchor,'source_art_count':art(question),'canonical_stem_art_count':art(stem),'question':question,'canonical_stem':stem,'page':m['page']})
 result={'potential_differences':out,'unmatched_anchors':unmatched,'note':'Count differences require source-page visual review; not all are missing figures.'}
 b.save(b.WS/'question_art_comparison.json',result)
 print(json.dumps({'potential':len(out),'unmatched':len(unmatched),'ids':[x['id'] for x in out]},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
