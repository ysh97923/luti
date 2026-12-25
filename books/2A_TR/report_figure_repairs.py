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
 native_ledger=read(WS/'native_visual_review.json') if (WS/'native_visual_review.json').exists() else {}
 bitmap_ledger=read(WS/'bitmap_visual_review.json') if (WS/'bitmap_visual_review.json').exists() else {}
 manual_ledger=read(WS/'manual_visual_review.json') if (WS/'manual_visual_review.json').exists() else {}
 for mapping in (WS/'vector_native').glob('*/assets.json'):
  for name,asset in read(mapping).items():
   short=hashlib.md5(asset['file'].encode()).hexdigest()[:12]+'.png'
   urls=[url for url in references if url.endswith('/'+short)]
   decision=native_ledger.get(asset['file'],{})
   raw=WS/'docx_draft/raw_media'/asset['file']
   unchanged=raw.is_file() and decision.get('sha256')==hashlib.sha256(raw.read_bytes()).hexdigest()
   assets[asset['file']]={'source':mapping.parent.name,'object':name,'extent':asset['extent'],'urls':urls,'references':[ref for url in urls for ref in references[url]],'visual_verified':decision.get('visual_status')=='viewed_clean' and unchanged,'visual_decision':decision,'raw_matches_inspected_hash':unchanged}
 decisions={}
 for asset in assets.values():
  for url in asset['urls']:
   if asset['visual_verified']:decisions[url]={'status':'individually_inspected_native','source':asset['object'],'scope':'Original exported PNG inspected; final file uses the documented deterministic white-background enhancement.'}
 for url,decision in bitmap_ledger.items():
  if url in references and decision['visual_status'] in ('viewed_clean','source_matches_tight_margin','viewed_clean_after_full_page_recrop'):
   decisions[url]={'status':decision['visual_status'],'inspection_sha256':decision['sha256'],'scope':decision['scope'],'source_evidence':decision.get('source_evidence',[])}
 for url,decision in manual_ledger.items():
  path=ROOT/url.lstrip('/')
  if url in references and path.is_file() and decision['sha256']==hashlib.sha256(path.read_bytes()).hexdigest():decisions[url]={'status':'final_image_individually_reopened',**decision}
 uninspected=sorted(set(references)-set(decisions))
 tight=[{'url':url,'references':references[url],'decision':decision} for url,decision in bitmap_ledger.items() if url in references and decision['visual_status']=='source_matches_tight_margin']
 report={'build_id':after['build_id'],'modules':dict(by_module),'repaired_questions':len(changes),'added_image_occurrences':sum(len(x['added']) for x in changes),'referenced_unique_images':len(references),'missing_files':missing,'unresolved_vector_items':unresolved,'changes':changes,'native_assets':assets,'image_references':dict(references),'visual_qa':{'image_decisions':decisions,'uninspected_current_urls':uninspected,'source_tight_margin_assets':tight,'scope':'Individual figure inspection only. Exact page alignment, symbols, and question-vs-solution unmatched anchors remain separate open gates.'}}
 (WS/'figure_repair_report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
 rows=['# 2A 教师资源配图批量修复记录','',f"构建：{after['build_id']}。共 {len(after['items'])} 题；{len(changes)} 题的图片引用发生增加或替换，涉及 {sum(len(x['added']) for x in changes)} 个引用，不将替换项全部计作原先缺失。",'',f"当前 {len(references)} 个图片地址；文件缺失 {len(missing)}；尚无逐图检查记录的当前地址 {len(uninspected)}。原图边距紧的 {len(tight)} 个素材已对照原页，图形与标签完整，保留原始画质限制。",'', '整书尚未通过：页码对齐和特殊符号标记保留；question / solution 的严格题号匹配仍有未匹配项。详见 STATUS.md 与最终核验记录。','','| 模块 | 图片变更题数 | 增加/替换引用 | 当前图片引用 |','|---|---:|---:|---:|']
 rows += [f"| {module} | {counts['repaired_questions']} | {counts['added_occurrences']} | {counts['image_occurrences']} |" for module,counts in by_module.items()]
 rows += ['','| 题目 | 章节 | 修复前图片数 | 修复后图片数 |','|---|---|---:|---:|']
 rows += [f"| {change['id']} | {change['chapter']} | {change['before_images']} | {change['after_images']} |" for change in changes]
 (WS/'FIGURE_REPAIR_REPORT.md').write_text('\n'.join(rows)+'\n',encoding='utf-8')
 crops=read(ROOT/'books/2A_TR/figure_crops.json')
 crop_rows=['# 逐项精修对照表','','坐标来自 AI 目视标尺网格；按完整 3x 原页裁取，不依赖可能遗漏水平线的 PDF clip 渲染。','','| 题目 / 文件 | 修复前 | 原页 / 0–1000 坐标 | 修复后 / 验收 |','|---|---|---|---|']
 for item_id,spec in crops.items():
  for part in spec.get('parts',[spec]):
   url=f"/workspaces/2A_TR/{spec['module']}/figures/{part['file']}"
   decision=decisions.get(url,{})
   crop_rows.append(f"| {item_id} / {part['file']} | {part.get('before',spec.get('before','缺边、标签或作答空间'))} | p.{part.get('page',spec.get('page'))} / {part['bbox_norm']} | {part.get('after',spec.get('after','完整原图'))}；{decision.get('status','待复验')} |")
 from repair_statistical_diagrams import SPECS,ID
 for spec in SPECS:
  url='/workspaces/2A_TR/bridging_ex/figures/'+spec['file']
  crop_rows.append(f"| {ID} / {spec['file']} | 双向茎叶图被普通表格转换压平；答案区误填题干文字 | p.{spec['page']} / {spec['bbox_norm']} | 保留原数据分组、茎叶行对齐与作答空间；{decisions.get(url,{}).get('status','待复验')} |")
 (WS/'MANUAL_FIGURE_REPAIRS.md').write_text('\n'.join(crop_rows)+'\n',encoding='utf-8')
 print(json.dumps({k:report[k] for k in ('modules','repaired_questions','added_image_occurrences','referenced_unique_images','missing_files')},ensure_ascii=False))
 print('Unresolved vector items:',len(unresolved),'exported assets:',len(assets))

if __name__=='__main__':main()
