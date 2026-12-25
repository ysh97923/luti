"""Persist explicit human/AI visual decisions for the bitmap inspection queue."""
from pathlib import Path
from datetime import datetime
import argparse, hashlib, json

ROOT = Path(__file__).resolve().parents[2]
WS = ROOT / 'workspaces/2A_TR'

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--record', required=True, help='Already opened queue slice, start:end')
    parser.add_argument('--pending', nargs='*', default=[], help='Queue indices needing source comparison')
    args = parser.parse_args()
    queue = json.loads((WS / 'bitmap_visual_queue.json').read_text(encoding='utf-8'))
    target = WS / 'bitmap_visual_review.json'
    ledger = json.loads(target.read_text(encoding='utf-8')) if target.exists() else {}
    start, end = map(int, args.record.split(':'))
    for index in range(start, end):
        asset = queue[index]
        source = ROOT / asset['file'].lstrip('/')
        ledger[asset['file']] = {
            'queue_index': index,
            'visual_status': 'needs_source_comparison' if str(index) in args.pending else 'viewed_clean',
            'sha256': hashlib.sha256(source.read_bytes()).hexdigest(),
            'reviewed_at': datetime.now().isoformat(timespec='seconds'),
            'scope': 'AI opened the individual image; checked geometry, labels, clipping and stray text. Source association is a separate check.'
        }
    target.write_text(json.dumps(ledger, ensure_ascii=False, indent=2), encoding='utf-8')
    print('Opened', len(ledger), 'pending', sum(x['visual_status'] != 'viewed_clean' for x in ledger.values()))

if __name__ == '__main__':
    main()
