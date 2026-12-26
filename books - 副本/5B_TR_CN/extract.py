"""Extract teacher sources, keeping the student copies separate for stem comparison."""
import sys,json
from build_sources import ROOT, HERE, BOOK
sys.path.insert(0,str(ROOT/'scripts'))
import docx_extract as dx

class PearsonParser(dx.MTEF5Parser):
    def _format_template(self,sel,var,slots):
        if sel==28 and len(slots)>1 and not slots[0]:
            slots=slots[1:]
        return super()._format_template(sel,var,slots)

    def read_slot_list(self):
        # Size records precede separate LINE records in 5B's P/C templates.
        while self.pos<self.n and 10<=self.buf[self.pos]<=14:
            self.pos+=1
        return super().read_slot_list()

def run():
    dx.MTEF5Parser=PearsonParser
    cfg=json.loads((HERE/'sources.json').read_text('utf8'))
    compare=[]
    for s in cfg['sources']:
        if s['module'] in ('remedial','lesson_ws') and s['role']=='question':
            label=s['label'].replace('_TE_', '_SE_').removesuffix('_TE')
            path=next(i['path'] for i in cfg['skipped'] if i['path'].endswith('/'+label+'.docx'))
            compare.append(dict(s,label=label,path=path))
    cfg.update(book_id=BOOK+'/compare',sources=compare)
    file=ROOT/'workspaces'/BOOK/'tools/compare.json'
    file.parent.mkdir(parents=True,exist_ok=True)
    file.write_text(json.dumps(cfg,ensure_ascii=False),'utf8')
    dx.extract_from_manifest(str(file))
    dx.extract_from_manifest(str(HERE/'sources.json'))

if __name__=='__main__':
    run()
