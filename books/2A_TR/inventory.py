"""Build a reproducible, deduplicated inventory of the English 2A teacher pack."""
from pathlib import Path
from collections import Counter
import hashlib
import json
import re
import zipfile

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / 'docs/教图 创新数学【教师资源 英文版】/教图 创新数学【教师资源 英文版】2A'
MODULES = [
    ('wb', 'Workbook'), ('qb', 'Question Bank S2'),
    ('lesson_ws', 'Lesson Worksheets'), ('further_practice', 'Further Practice'),
    ('prep_ws', 'Preparation Worksheets'), ('test_paper', 'Test paper-S2'),
    ('exam', 'First Term Exam'), ('dse_ws', 'DSE Preparation Worksheets'),
    ('supp_kit', 'Supplementary Learning Kit'),
    ('bridging_ex', 'Exercises for Bridging to S2'),
]
TITLES = ['Workbook', 'Question Bank', 'Lesson Worksheets', 'Further Practice',
          'Preparation Worksheets', 'Test Paper', 'First Term Exam',
          'DSE Preparation Worksheets', 'Supplementary Learning Kit',
          'Exercises for Bridging to S2']


def main():
    skipped, archives, sources = [], [], []
    # The pack is already extracted. Record archive disposition, without re-extracting.
    for p in sorted(BASE.rglob('*.zip')):
        if not p.with_suffix('').is_dir():
            raise RuntimeError(f'Archive needs extraction: {p}')
        archives.append({'path': p.relative_to(BASE).as_posix(), 'reason': 'already_extracted'})
    module_dirs = {p.name: p for p in BASE.glob('*/*') if p.is_dir()}
    for order, ((mod, folder), title) in enumerate(zip(MODULES, TITLES), 1):
        directory = module_dirs[folder]
        seen = {}
        for p in sorted(directory.rglob('*')):
            if not p.is_file() or p.suffix.lower() not in ('.docx', '.pdf'):
                continue
            rel = p.relative_to(BASE).as_posix()
            reason = None
            if p.name.startswith(('~$', '.~')): reason = 'temp_lock'
            elif re.search(r'_S_B(?=\.|_)', p.name, re.I): reason = 'bilingual_duplicate'
            elif re.search(r'Contents|Appendix', p.stem, re.I): reason = 'non_exercise'
            elif p.suffix.lower() == '.pdf' and p.with_suffix('.docx').exists(): reason = 'docx_counterpart'
            elif p.suffix.lower() == '.pdf': raise RuntimeError(f'Unique PDF requires PDF branch: {p}')
            if reason:
                skipped.append({'path': rel, 'reason': reason})
                continue
            role = 'solution' if re.search(r'SolQAS|_Sol|Solution', p.stem, re.I) else 'answer' if re.search(r'Answers|_Ans', p.stem, re.I) else 'question'
            md5 = hashlib.md5(p.read_bytes()).hexdigest()
            signature = (role, md5)
            if signature in seen:
                skipped.append({'path': rel, 'reason': 'identical_content', 'duplicate_of': seen[signature]})
                continue
            seen[signature] = rel
            index = 1 + sum(s['module'] == mod for s in sources)
            safe = re.sub('[^A-Za-z0-9_]+', '_', p.stem)
            sources.append({'key': f'{mod}_{index:03d}_{safe}', 'module': mod,
                            'module_title': f'{order:02d} {title}',
                            'sub_dir': p.parent.relative_to(directory).as_posix(),
                            'role': role, 'chapter': mod, 'label': p.stem,
                            'path': rel, 'md5': md5,
                            **({'reference_only': True} if mod == 'supp_kit' else {})})
    # Teaching plans/examples are teacher appendix material, outside the exercise catalog.
    for p in module_dirs['Suggested Teaching Plan and Teacher’s Example'].rglob('*.docx'):
        skipped.append({'path': p.relative_to(BASE).as_posix(), 'reason': 'teacher_appendix'})
    cfg = {'book_id': '2A_TR', 'book_name': '教图 创新数学【教师资源 英文版】 2A',
           'series': '教图 创新数学【教师资源 英文版】', 'category': '教师资源',
           'subject_id': 9, 'subject_name': '必修数学', 'base_dir': BASE.relative_to(ROOT).as_posix(),
           'meta': {'module_order': [m for m, _ in MODULES],
                    'module_titles': {m: f'{i:02d} {t}' for i, ((m, _), t) in enumerate(zip(MODULES, TITLES), 1)}},
           'archives': archives, 'skipped': skipped, 'sources': sources}
    (ROOT / 'books/2A_TR/sources.json').write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding='utf-8')
    for mod, _ in MODULES:
        ws = ROOT / f'workspaces/2A_TR/{mod}'
        ws.mkdir(parents=True, exist_ok=True)
        sub = {**cfg, 'workspace_dir': ws.relative_to(ROOT).as_posix(),
               'sources': [s for s in sources if s['module'] == mod]}
        (ws / 'sources_mod.json').write_text(json.dumps(sub, ensure_ascii=False, indent=2), encoding='utf-8')
    print('Sources:', len(sources), 'Roles:', dict(Counter(s['role'] for s in sources)))
    print('Modules:', dict(Counter(s['module'] for s in sources)))
    print('Skipped:', dict(Counter(s['reason'] for s in skipped)))


if __name__ == '__main__':
    main()
