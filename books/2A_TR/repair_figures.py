"""Reproducible sequential image recovery and local dataset rebuild for 2A TR."""
from pathlib import Path
import json,subprocess,sys,shutil
ROOT=Path(__file__).resolve().parents[2];WS=ROOT/'workspaces/2A_TR'

def image_urls(value):
 if isinstance(value,dict):
  if value.get('_type')=='image' and value.get('src'):yield value['src']
  for child in value.values():yield from image_urls(child)
 elif isinstance(value,list):
  for child in value:yield from image_urls(child)

def run(label,*arguments,check=True):
 print(label,flush=True)
 with (WS/(label+'.log')).open('w',encoding='utf-8') as log:
  result=subprocess.run([sys.executable,*arguments],cwd=ROOT,stdout=log,stderr=subprocess.STDOUT)
 if check and result.returncode:raise RuntimeError(label+' failed; inspect its log')
 return result.returncode

def main():
 run('vector_recovery','books/2A_TR/export_vector_assets.py')
 run('extract_recovery','scripts/docx_extract.py','--manifest','books/2A_TR/sources.json')
 run('build_recovery','books/2A_TR/build_book.py')
 data=json.loads((WS/'full_book_items.json').read_text(encoding='utf-8'))
 references={str((ROOT/url.lstrip('/')).resolve()) for url in image_urls(data['items'])}
 moved=[]
 for path in WS.glob('*/figures/*'):
  source=path.resolve()
  if not source.is_file() or str(source) in references:continue
  if not source.is_relative_to(WS.resolve()):raise ValueError('Path escaped the book workspace')
  target=WS/'_unused_figures'/path.parent.parent.name/path.name
  target.parent.mkdir(parents=True,exist_ok=True)
  if target.exists():
   import hashlib
   target=target.with_name(target.stem+'_'+hashlib.sha256(source.read_bytes()).hexdigest()[:10]+target.suffix)
  shutil.move(str(source),str(target));moved.append(str(path.relative_to(WS)))
 (WS/'unused_figure_moves.json').write_text(json.dumps(moved,ensure_ascii=False,indent=2),encoding='utf-8')
 run('enhance_recovery','scripts/enhance_figures.py','--workspace',str(WS),'--target-min-edge','360','--max-scale','2.0','--force')
 run('figure_reconciliation','books/2A_TR/report_figure_repairs.py')
 code=run('audit_recovery','scripts/audit_dataset.py','--workspace',str(WS),check=False)
 print('Image rebuild finished. Static audit exit:',code,'; visual QA remains explicit.',flush=True)
if __name__=='__main__':main()
