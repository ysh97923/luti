"""Record explicit AI inspection decisions; never infer visual quality."""
from pathlib import Path
from datetime import datetime
import argparse,hashlib,json
ROOT=Path(__file__).resolve().parents[2];WS=ROOT/'workspaces/2A_TR'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def main():
 p=argparse.ArgumentParser();p.add_argument('--record');p.add_argument('--pending',nargs='*',default=[]);a=p.parse_args()
 queue_path=WS/'native_visual_queue.json';ledger_path=WS/'native_visual_review.json'
 if not queue_path.exists():
  report=read(WS/'figure_repair_report.json')
  queue=[{'file':k,**v} for k,v in sorted(report['native_assets'].items()) if v['urls']]
  queue_path.write_text(json.dumps(queue,ensure_ascii=False,indent=2),encoding='utf-8')
 queue=read(queue_path);ledger=read(ledger_path) if ledger_path.exists() else {}
 if a.record:
  start,end=map(int,a.record.split(':'))
  for asset in queue[start:end]:
   filename=asset['file'];source=WS/'docx_draft/raw_media'/filename
   ledger[filename]={'visual_status':'needs_source_comparison' if filename in a.pending else 'viewed_clean','sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'reviewed_at':datetime.now().isoformat(timespec='seconds'),'scope':'AI opened original exported PNG: completeness, labels, margins, stray text; source association is recorded separately by XML object identity'}
  ledger_path.write_text(json.dumps(ledger,ensure_ascii=False,indent=2),encoding='utf-8')
 print('Queued',len(queue),'opened',len(ledger),'clean',sum(x['visual_status']=='viewed_clean' for x in ledger.values()))
if __name__=='__main__':main()
