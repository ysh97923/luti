"""Locate only numbered source anchors; abstain when a page is ambiguous."""
from pathlib import Path
from collections import defaultdict
from difflib import SequenceMatcher
import re
import fitz

QUESTION = re.compile(r'(?m)^[ \t]*(\d{1,3})\.(?!\d)[ \t\r\n]+')


def normalized(text):
    text = re.sub(r'\[\[.*?\]\]', ' ', text)
    text = re.sub(r'\\[A-Za-z]+', ' ', text)
    return re.sub(r'[^a-z0-9]+', '', text.lower())


class SourcePages:
    def __init__(self, directory, page_map):
        self.directory = directory
        self._ready_by_key = {}
        self.entries = {e['key']: e for e in (page_map or {}).get('entries', [])}
        self.anchors = {}
        self.ready = False
        pdf = Path(directory) / 'merged_source.pdf'
        if not pdf.exists() or not page_map:
            return
        total = page_map['total_pages']
        self.ready = all((Path(directory) / 'pages_3x' / f'p{i:03d}.png').is_file()
                         for i in range(1, total + 1))
        with fitz.open(pdf) as doc:
            for key, entry in self.entries.items():
                offsets, pieces, cursor = [], [], 0
                for page in range(entry['start_page'], entry['end_page'] + 1):
                    txt = doc[page - 1].get_text('text', sort=True) + '\n'
                    offsets.append((cursor, page))
                    pieces.append(txt)
                    cursor += len(txt)
                text = ''.join(pieces)
                starts = list(QUESTION.finditer(text))
                numbered = defaultdict(list)
                def page_at(offset):
                    return max(p for start, p in offsets if start <= offset)
                tail = re.search(r'(?m)^\s*Answers\s*$', text)
                for i, match in enumerate(starts):
                    end = starts[i + 1].start() if i + 1 < len(starts) else len(text)
                    context = text[match.end():end]
                    answer = re.search(r'(?m)^\s*Answer\s*:\s*$', context)
                    analysis = re.search(r'(?m)^\s*Solution\s*:\s*$', context)
                    numbered[int(match[1])].append({
                        'page': page_at(match.start()),
                        'context': normalized(context),
                        'answer_page': page_at(match.end() + answer.start()) if answer else None,
                        'analysis_page': page_at(match.end() + analysis.start()) if analysis else None,
                        'in_answer_tail': bool(tail and match.start() > tail.start()),
                    })
                self.anchors[key] = numbered

    def locate_record(self, key, qnum, stem, answer_tail=False):
        if not self.ready_for(key):
            return None
        candidates = self.anchors.get(key, {}).get(qnum, [])
        probe = normalized(stem)
        scored = []
        for record in candidates:
            if answer_tail and not record['in_answer_tail']:
                continue
            page, context = record['page'], record['context']
            if not probe or not context:
                continue
            if len(probe) >= 12 and probe[:min(70, len(probe))] in context:
                score = 1.0
            else:
                score = SequenceMatcher(None, probe[:180], context[:max(30, min(220, len(probe) + 20))]).ratio()
            scored.append((score, page, record))
        scored.sort(key=lambda r: r[0], reverse=True)
        if not scored or scored[0][0] < .58:
            return None
        # Two plausible anchors on different pages require visual disambiguation.
        if any(page != scored[0][1] and score >= scored[0][0] - .12 for score, page, _ in scored[1:]):
            return None
        return scored[0][2]

    def locate(self, key, qnum, stem):
        record = self.locate_record(key, qnum, stem)
        return record['page'] if record else None

    def ready_for(self, key):
        if key in self._ready_by_key:
            return self._ready_by_key[key]
        entry = self.entries.get(key)
        if not entry:
            return False
        pages = Path(self.directory) / 'pages_3x'
        ready = all((pages / f'p{i:03d}.png').is_file()
                    for i in range(entry['start_page'], entry['end_page'] + 1))
        self._ready_by_key[key] = ready
        return ready
