"""Preserve verified Word layout tables that are statistical diagrams, not flat tables."""
from pathlib import Path
import json, sys
ROOT=Path(__file__).resolve().parents[2]; WS=ROOT/'workspaces/2A_TR'
sys.path.insert(0,str(ROOT/'scripts'))
from weixue_builder import text_to_pt

ID='bridging_ex_s010_21'
TITLE='09 Exercises for Bridging to S2 · 09.10 Statistical Charts (1) #21'
SPECS=[
 {'page':250,'bbox_norm':[130,337,855,490],'file':ID+'_data.png','width':'440px','target':'content'},
 {'page':250,'bbox_norm':[130,515,910,815],'file':ID+'_blank_stem_leaf.png','width':'440px','target':'text'},
 {'page':251,'bbox_norm':[165,110,920,385],'file':ID+'_worked_stem_leaf.png','width':'440px','target':'answer_analysis'}
]

def apply(item):
    if item.get('id')!=ID and item.get('exercise',{}).get('title')!=TITLE:return False
    part=item['exercise']['item_list'][0]
    def remove_layout_tables(blocks):
        return [block for block in blocks if not any(child.get('_type')=='latexFormula' and r'\begin{array}' in child.get('latex','') for child in block.get('children',[]))]
    for spec in SPECS:
        figure=text_to_pt('',ID+'_'+spec['target'],figure=spec,fig_url_prefix='/workspaces/2A_TR/bridging_ex/figures')
        if spec['target']=='content':
            item['content']=remove_layout_tables(item['content'])
            if not any(spec['file'] in str(b) for b in item['content']):item['content'].extend(figure)
        elif spec['target']=='text':
            part['text']=remove_layout_tables(part['text'])
            if not any(spec['file'] in str(b) for b in part['text']):part['text'].extend(figure)
        else:
            part['answer']=json.loads(json.dumps(figure));part['analysis']=json.loads(json.dumps(figure))
            part['answer_provenance']='Original worked stem-and-leaf diagram, solution p.251; original short answer explicitly omitted.'
    if '_meta' in item:
        flags=item['_meta']['flags']
        if 'HAS_FIGURE' not in flags:flags.append('HAS_FIGURE')
        item['_meta']['statistical_diagram_review']={'source_key':'bridging_ex_021_BridgingExercise_S2_10_Sol_E','specs':SPECS,'scope':'Original pages 250 and 251 visually compared; keep all stems, blank work space and both restaurant data groups.'}
    return True

def main():
    from crop_3x_tool import set_source,smart_crop_3x
    directory=WS/'bridging_ex'
    set_source(str(directory/'merged_source.pdf'),str(directory/'pages_3x'))
    for spec in SPECS:
        target=directory/'figures'/spec['file']
        smart_crop_3x(spec['page'],spec['bbox_norm'],str(target),pad=18,auto_expand=False,use_lanczos_refine=False)
        from PIL import Image,ImageOps
        with Image.open(target) as source:ImageOps.expand(source,border=18,fill='white').save(target)
    paths=[WS/'full_book_items.json',WS/'full_book_mcp_import.json',directory/'items.json',directory/'mcp_import.json']
    for path in paths:
        data=json.loads(path.read_text(encoding='utf-8'))
        items=data.get('items',data.get('list',[]))
        count=sum(apply(item) for item in items)
        if count!=1:raise ValueError((str(path),count))
        path.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    print('Source-verified statistical diagram: 1 item, 3 original-page crops, four datasets updated.')

if __name__=='__main__':main()
