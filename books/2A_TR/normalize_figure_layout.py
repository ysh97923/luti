"""Apply display bounds from final pixel dimensions, without cropping any ink."""
from pathlib import Path
from collections import Counter
import hashlib, json, math
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
WS = ROOT / 'workspaces/2A_TR'

def image_nodes(value):
    if isinstance(value, dict):
        if value.get('_type') == 'image':
            yield value
        for child in value.values():
            yield from image_nodes(child)
    elif isinstance(value, list):
        for child in value:
            yield from image_nodes(child)

def main():
    paths = [WS/'full_book_items.json', WS/'full_book_mcp_import.json']
    paths += sorted(WS.glob('*/items.json')) + sorted(WS.glob('*/mcp_import.json'))
    documents = {p: json.loads(p.read_text(encoding='utf-8')) for p in paths}
    urls = {node['src'] for doc in documents.values() for node in image_nodes(doc)}
    dimensions = {}
    padded = []
    for url in sorted(urls):
        path = ROOT/url.lstrip('/')
        with Image.open(path) as source:
            width, height = source.size
            minimum_width = math.ceil(height*84/250)
            if width < minimum_width:
                before = hashlib.sha256(path.read_bytes()).hexdigest()
                canvas = Image.new('RGB', (minimum_width, height), 'white')
                rgba = source.convert('RGBA')
                canvas.paste(rgba, ((minimum_width-width)//2, 0), rgba)
                canvas.save(path)
                padded.append({'url': url, 'before_sha256': before,
                               'original_size': [width, height],
                               'final_size': [minimum_width, height],
                               'operation': 'horizontal white canvas only; no crop or resampling'})
                width = minimum_width
            dimensions[url] = (width, height)
    counts = Counter()
    changes = []
    for path, doc in documents.items():
        for node in image_nodes(doc):
            width, height = dimensions[node['src']]
            old = float(str(node.get('width', '84px')).removesuffix('px'))
            logical = min(440, max(84, int(old)), math.floor(250*width/height))
            if not 84 <= logical <= 440 or logical*height/width > 250:
                raise ValueError(('Display bounds cannot be satisfied', node['src']))
            text = f'{logical}px'
            if node.get('width') != text or node.get('styles', {}).get('width') != text:
                changes.append({'dataset': str(path.relative_to(WS)), 'url': node['src'],
                                'old_width': node.get('width'), 'width': text,
                                'display_height': logical*height/width})
                counts[str(path.relative_to(WS))] += 1
                node['width'] = text
                node.setdefault('styles', {})['width'] = text
    canonical=documents[WS/'full_book_items.json']
    issues=dict(Counter(flag for item in canonical['items'] for flag in set(item['_meta']['flags'])))
    canonical['quality_gate']['issue_counts']=issues
    documents[WS/'full_book_mcp_import.json']['quality_gate']['issue_counts']=issues
    for path,doc in documents.items():
        path.write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding='utf-8')
    quality_path=WS/'quality_report.json'
    quality=json.loads(quality_path.read_text(encoding='utf-8'))
    quality['issue_counts']=issues
    quality_path.write_text(json.dumps(quality,ensure_ascii=False,indent=2),encoding='utf-8')
    report_path=WS/'figure_layout_report.json'
    previous=json.loads(report_path.read_text(encoding='utf-8')) if report_path.exists() else {}
    padding_by_url={row['url']:row for row in previous.get('padded_assets',[])}
    padding_by_url.update({row['url']:row for row in padded})
    report = {'changed_nodes_by_dataset': dict(counts), 'padded_assets': list(padding_by_url.values()),
              'changes': changes, 'purpose': 'mechanical display bounds, not visual acceptance'}
    (WS/'figure_layout_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({'changed_nodes_by_dataset':dict(counts), 'padded_assets':len(padded)}))

if __name__ == '__main__':
    main()
