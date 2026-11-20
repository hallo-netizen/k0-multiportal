"""Original Hab PHP metadata batch, research docs are SYNTHETIC fixtures only."""
import copy
import json
import unittest
from pathlib import Path

from kmulti_existing_research_handoff import bind_existing_research, ResearchHandoffBlocked

ROOT = Path(__file__).parent

class HabOriginalFiveFieldTransfer(unittest.TestCase):
    def setUp(self):
        self.batch = json.loads((ROOT / "HAB_04316_ORIGINAL_PHP_FIVE_FIELD_BATCH_TEST_FIXTURE.json").read_text(encoding="utf-8"))
        self.documents = {row['plan_slot']: {
            'contract': 'K10_REAL_RESEARCH_V1', 'article_id':row['plan_slot'],
            'topic': row['title'], 'retrieved_at':'SYNTHETIC_FIXTURE_NOT_ACTUAL_RESEARCH',
            'sources':[], 'claims':[], 'publish_allowed':False
        } for row in self.batch['items']}

    def test_all_five_original_php_rows_preserved(self):
        batch0 = copy.deepcopy(self.batch)
        docs0 = copy.deepcopy(self.documents)
        result = bind_existing_research(self.batch, self.documents)
        self.assertEqual(self.batch, batch0)
        self.assertEqual(self.documents, docs0)
        self.assertEqual([x['original_five_fields'] for x in result['items']],batch0['items'])
        self.assertEqual(result['source_batch_sha256'],batch0['batch_sha256'])
        self.assertFalse(result['writer_can_run'])
        self.assertFalse(result['portal_text_rules_loaded'])

    def test_partial_research_docs_fail_closed(self):
        self.documents.pop(self.batch['items'][0]['plan_slot'])
        with self.assertRaisesRegex(ResearchHandoffBlocked,'RESEARCH_IDENTITY_SET_MISMATCH'):
            bind_existing_research(self.batch,self.documents)

if __name__=='__main__':unittest.main()
