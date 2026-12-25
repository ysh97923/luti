"""Regression checks against the exported original documents, when available."""
import json
from pathlib import Path
import unittest
from page_index import SourcePages

ROOT = Path(__file__).resolve().parents[2]
SOURCE_KEY = 'further_practice_007_FurtherPractice_Basic_2A_Ch01_1_2_Sol_E'


class PageLinkTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        directory = ROOT / 'workspaces/2A_TR/further_practice'
        path = directory / 'page_map.json'
        if not path.exists():
            raise unittest.SkipTest('Exported original documents are required')
        cls.pages = SourcePages(directory, json.loads(path.read_text(encoding='utf-8')))

    def test_answer_on_next_page(self):
        r = self.pages.locate_record(SOURCE_KEY, 8, 'Factorize pq-pr-mq+mr')
        self.assertEqual((r['page'], r['answer_page'], r['analysis_page']), (55, 56, 56))

    def test_analysis_on_next_page(self):
        r = self.pages.locate_record(SOURCE_KEY, 12, 'Factorize 12h+4ah-3ak-9k')
        self.assertEqual((r['page'], r['answer_page'], r['analysis_page']), (56, 56, 57))

    def test_second_answer_page_break(self):
        r = self.pages.locate_record(SOURCE_KEY, 24, 'Factorize 3mx+4ny-2my-6nx')
        self.assertEqual((r['page'], r['answer_page'], r['analysis_page']), (59, 60, 60))

    def test_missing_anchor_never_becomes_page_one(self):
        self.assertIsNone(self.pages.locate(SOURCE_KEY, 199, 'Nonexistent question'))
        self.assertIsNone(self.pages.locate('missing-document', 1, 'Factorize'))


if __name__ == '__main__':
    unittest.main()
