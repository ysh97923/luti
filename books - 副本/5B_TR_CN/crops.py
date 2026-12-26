"""Manual grid readings for graphical options and worksheet diagrams."""
from build_sources import ROOT,BOOK
from crop_3x_tool import set_source,smart_crop_3x
W=ROOT/'workspaces'/BOOK
SPECS={
 'qb':{
  '5B07E044':(251,[[193,431,330,527],[519,418,703,528],[191,556,416,662],[516,563,750,664]]),
  '5B08E008':(468,[[221,158,341,242],[183,266,371,357],[182,380,369,436],[204,479,323,563]])},
 'remedial':{
   '181a':(12,[[121,558,321,688],[540,558,742,688]]),
   '181b':(13,[[124,78,320,211],[536,76,754,211],[125,505,326,641],[534,505,780,640]])}
}
def build():
    for mod,entries in SPECS.items():
        ws=W/mod
        set_source(str(ws/'merged_source.pdf'),str(ws/'pages_3x'))
        for code,(page,boxes) in entries.items():
            for i,box in enumerate(boxes):
                fn=f'opt_{code}_{chr(65+i)}.png' if mod=='qb' else f'circle181_{i+(1 if page==12 else 3)}.png'
                smart_crop_3x(page,box,str(W/'docx_draft/raw_media'/fn),pad=22,auto_expand=False)
