"""Mechanical source-to-dataset image reconciliation; no visual quality scoring."""
from pathlib import Path
from collections import Counter,defaultdict
import hashlib,json,re

ROOT=Path(__file__).resolve().parents[2]
WS=ROOT/'workspaces/2A_TR'

def read(path):return json.loads(path.read_text(encoding='utf-8'))

def images(value,path=''):
 if isinstance(value,dict):
  if value.get('_type')=='image':yield path,value.get('src','')
  for key,child in value.items():
   if key!='_meta':yield from images(child,path+'/'+key)
 elif isinstance(value,list):
  for i,child in enumerate(value):yield from images(child,path+'/'+str(i))

def main():
 after=read(WS/'full_book_items.json');before=read(WS/'pre_figure_repair_items.json')
 old={it['id']:it for it in before['items']};by_module=defaultdict(Counter)
 changes=[];references=defaultdict(list);missing=[]
 for item in after['items']:
  item_id=item['id'];module=item['_meta']['page_base'].split('/')[-2]
  current=list(images(item));prior=list(images(old.get(item_id,{})))
  old_urls={url for _,url in prior};added=[(loc,url) for loc,url in current if url not in old_urls]
  by_module[module]['questions']+=1
  by_module[module]['image_occurrences']+=len(current)
  if added:
   by_module[module]['repaired_questions']+=1
   by_module[module]['added_occurrences']+=len(added)
   changes.append({'id':item_id,'chapter':item['_meta']['section_name'],'before_images':len(prior),'after_images':len(current),'added':[{'location':loc,'file':url} for loc,url in added]})
  for location,url in current:
   p=ROOT/url.lstrip('/')
   references[url].append({'id':item_id,'location':location,'source':item['_meta']['canonical_source_key']})
   if not p.is_file():missing.append({'id':item_id,'location':location,'url':url})
 unresolved=[{'id':i['id'],'source':i['_meta']['canonical_source_key'],'chapter':i['_meta']['section_name']} for i in after['items'] if 'VECTOR_VISUAL_REVIEW_REQUIRED' in i['_meta']['flags']]
 assets={}
 for mapping in (WS/'vector_native').glob('*/assets.json'):
  for name,asset in read(mapping).items():
   short=hashlib.md5(asset['file'].encode()).hexdigest()[:12]+'.png'
   urls=[url for url in references if url.endswith('/'+short)]
   assets[asset['file']]={'source':mapping.parent.name,'object':name,'extent':asset['extent'],'urls':urls,'references':[ref for url in urls for ref in references[url]],'visual_verified':False}
 report={'build_id':after['build_id'],'modules':dict(by_module),'repaired_questions':len(changes),'added_image_occurrences':sum(len(x['added']) for x in changes),'referenced_unique_images':len(references),'missing_files':missing,'unresolved_vector_items':unresolved,'changes':changes,'native_assets':assets,'image_references':dict(references),'visual_qa':'pending individual image inspection; mechanical recovery is not a visual pass'}
 (WS/'figure_repair_report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
 rows=['# 2A 教师资源配图批量修复记录','','本表记录原图恢复和图片引用变化；目视验收状态另行保留，不将文件存在等同于验收通过。','','| 模块 | 修复题数 | 新增图片引用 | 当前图片引用 |','|---|---:|---:|---:|']
 rows += [f"| {module} | {counts['repaired_questions']} | {counts['added_occurrences']} | {counts['image_occurrences']} |" for module,counts in by_module.items()]
 rows += ['','| 题目 | 章节 | 修复前图片数 | 修复后图片数 |','|---|---|---:|---:|']
 rows += [f"| {change['id']} | {change['chapter']} | {change['before_images']} | {change['after_images']} |" for change in changes]
 (WS/'FIGURE_REPAIR_REPORT.md').write_text('\n'.join(rows)+'\n',encoding='utf-8')
 print(json.dumps({k:report[k] for k in ('modules','repaired_questions','added_image_occurrences','referenced_unique_images','missing_files')},ensure_ascii=False))
 print('Unresolved vector items:',len(unresolved),'exported assets:',len(assets))

if __name__=='__main__':main()
