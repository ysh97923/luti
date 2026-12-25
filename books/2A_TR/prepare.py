"""Export and render the inventoried source pack one module at a time (resumable)."""
from pathlib import Path
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[2]


def main():
    cfg = json.loads((ROOT / 'books/2A_TR/sources.json').read_text(encoding='utf-8'))
    mods = sys.argv[1:] or cfg['meta']['module_order']
    failed = []
    for mod in mods:
        started = time.monotonic()
        ws = ROOT / 'workspaces/2A_TR' / mod
        print(f'START {mod}', flush=True)
        for attempt in range(1, 4):
            with (ws / 'export.log').open('a', encoding='utf-8') as log:
                log.write(f'\nRESUME ATTEMPT {attempt}\n');log.flush()
                result = subprocess.run([sys.executable, '-u', 'scripts/docx_to_pdf.py', '--manifest',
                                         str(ws / 'sources_mod.json'), '--workers', '4'],
                                        cwd=ROOT, stdout=log, stderr=subprocess.STDOUT)
            if result.returncode == 0:
                print(f'DONE {mod} ({time.monotonic()-started:.0f}s)', flush=True)
                break
            print(f'FAILED {mod} attempt {attempt}: see {ws / "export.log"}', flush=True)
        else:
            failed.append(mod)
    if failed:
        raise SystemExit(f'Export failures requiring attention: {failed}')


if __name__ == '__main__':
    main()
