"""Chinese 5A teacher originals, including distinct remedial topics in 重复文件."""
from collections import Counter
from pathlib import Path
import hashlib
import json
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BOOK = HERE.name
WS = ROOT / 'workspaces' / BOOK
SERIES = '培生 高中數學與生活【教师资源 中文版】'
SRC = ROOT / 'docs' / SERIES / (SERIES + '5A')
MODULES = {
    '10': ('cross_mcq', '01 基礎 MCQ 特訓班'),
    '12': ('adv_mcq', '02 進階 MCQ 特訓班'),
    '21': ('remedial', '03 補底工作紙'),
    '22': ('add_rev', '04 額外重温練習'),
    '23': ('worksheets', '05 鞏固及強化工作紙'),
    '24': ('lesson_ws', '06 課堂工作紙'),
    '25': ('cont_kit', '07 持續評核試卷套'),
    '26': ('term_exam', '08 期中及期末考試卷'),
    '27': ('qb', '09 題目庫'),
}
TITLES = dict(MODULES.values())


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf8')


def inventory():
    docs = sorted(SRC.rglob('*.docx'))
    assert not {p.stem for p in SRC.rglob('*.pdf')} - {p.stem for p in docs}
    seen, sources, skipped = {}, [], []
    for path in docs:
        rel = path.relative_to(SRC)
        mod, _ = MODULES['21' if rel.parts[0] == '重复文件' else rel.parts[0][:2]]
        label = path.stem
        role = 'question'
        if re.search(r'_(Ans|Answers)_', label):
            role = 'answer'
        elif re.search(r'_(Sol|Solutions|SOL)_|_Marking$|_TE(?:_|$)', label):
            role = 'solution'
        digest = hashlib.md5(path.read_bytes()).hexdigest()
        ident = (mod, digest, role)
        if ident in seen:
            reason = '相同文件 ' + seen[ident]
        elif re.search(r'^(~\$|\.~)|Contents|Appendix|_S_B$', label):
            reason = '非习题'
        elif mod == 'qb' and '_Qs_SOL_' not in label:
            reason = '采用题解合一稿'
        elif mod in {'remedial', 'lesson_ws'} and role == 'question':
            reason = '采用教师稿'
        else:
            reason = None
        seen.setdefault(ident, label)
        if reason:
            skipped.append(dict(path=rel.as_posix(), reason=reason))
            continue
        ch = re.search(r'5A0(\d)', label)
        key = mod + '_' + re.sub('[^a-zA-Z0-9_&-]', '_', label)
        sources.append(dict(module=mod, key=key, label=label, role=role, md5=digest,
                            chapter=int(ch[1]) if ch else None,
                            sub_dir=rel.parent.as_posix(), path=rel.as_posix()))
    assert len(sources) == len({d['key'] for d in sources})
    cfg = dict(book_id=BOOK, book_name=SERIES+' 5A', category='教师资源 中文版', series=SERIES,
               subject_id=9, subject_name='必修数学', base_dir=SRC.relative_to(ROOT).as_posix(),
               meta=dict(module_order=list(TITLES), module_titles=TITLES))
    save(HERE/'sources.json', dict(cfg, sources=sources, skipped=skipped))
    print(Counter(d['module'] for d in sources), len(sources), len(skipped), flush=True)
    for mod in TITLES:
        selection = [s for s in sources if s['module'] == mod]
        save(WS/mod/'sources_mod.json', dict(cfg, workspace_dir=f'workspaces/{BOOK}/{mod}', sources=selection))


if __name__ == '__main__':
    if not sys.argv[1:]:
        inventory()
    for module in sys.argv[1:]:
        assert module in TITLES
        with (WS/module/'export.log').open('w', encoding='utf8') as log:
            subprocess.run([sys.executable, '-u', ROOT/'scripts/docx_to_pdf.py', '--manifest',
                            WS/module/'sources_mod.json', '--workers', '4'],
                           stdout=log, stderr=subprocess.STDOUT, check=True)
