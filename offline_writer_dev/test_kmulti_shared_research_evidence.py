import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from kmulti_shared_research_evidence import document_evidence, ResearchBlocked

ORDER = {"contract": "KMULTI_PORTAL_NEUTRAL_RESEARCH_ORDER_V1", "status": "WAITING_SHARED_RESEARCH",
         "portal_rules_loaded": False, "research_completed": False, "publish_allowed": False,
         "source_batch_sha256": "a"*64,
         "items": [{"position": 0, "research_status": "NOT_STARTED", "input_metadata": {"target_keyword": "einbruchschutz"}},
                   {"position": 1, "research_status": "NOT_STARTED", "input_metadata": {"target_keyword": "gartenpumpe"}}]}
URL = "https://www.example.gov/technical-guide"
DOC = "Eine Dokumentation beschreibt das Thema. Amtliche Angaben sind datiert und nachprüfbar."
GOOD = {i: [{"statement": "Die Quelle nennt nachprüfbare amtliche Angaben.",
              "source_url": URL, "evidence_text": "Amtliche Angaben sind datiert und nachprüfbar."}] for i in (0,1)}

class Tests(unittest.TestCase):
    def test_common_rail_for_different_topics(self):
        calls = []
        result = document_evidence(ORDER, GOOD, retrieve_original=lambda u: (calls.append(u), DOC)[1])
        self.assertFalse(result['writer_can_run'])
        self.assertFalse(result['portal_text_rules_loaded'])
        self.assertEqual(len(result['items']), 2)
        self.assertEqual(calls, [URL])  # only one retrieval decision for repeated source

    def test_no_retriever_no_claimed_success(self):
        with self.assertRaisesRegex(ResearchBlocked, 'TRUSTED_SOURCE_RETRIEVAL_NOT_CONNECTED'):
            document_evidence(ORDER, GOOD)

    def test_no_research_facts(self):
        with self.assertRaisesRegex(ResearchBlocked, 'RESEARCH_FACTS_MISSING'):
            document_evidence(ORDER, {0:[],1:GOOD[1]}, retrieve_original=lambda _: DOC)

    def test_quote_not_in_source(self):
        with self.assertRaisesRegex(ResearchBlocked, 'EXCERPT_NOT_FOUND'):
            document_evidence(ORDER, GOOD, retrieve_original=lambda _: 'Ein ganz anderer Inhalt.')

    def test_self_citation_blocked(self):
        bad = {k: [dict(v[0])] for k,v in GOOD.items()}
        bad[0][0]['statement'] = bad[0][0]['evidence_text']
        with self.assertRaisesRegex(ResearchBlocked, 'STATEMENT_IS_NOT_INDEPENDENT'):
            document_evidence(ORDER, bad, retrieve_original=lambda _: DOC)

    def test_http_blocked(self):
        bad = {k: [dict(v[0])] for k,v in GOOD.items()}
        bad[0][0]['source_url'] = 'http://invalid.example'
        with self.assertRaisesRegex(ResearchBlocked, 'SOURCE_URL_UNSAFE'):
            document_evidence(ORDER, bad, retrieve_original=lambda _: DOC)

    def test_no_writer_when_wrong_research_stage(self):
        bad = dict(ORDER, research_completed=True)
        with self.assertRaisesRegex(ResearchBlocked, 'RESEARCH_NOT_IN_PREWRITER_STATE'):
            document_evidence(bad, GOOD, retrieve_original=lambda _: DOC)

    def test_missing_item_blocked(self):
        with self.assertRaisesRegex(ResearchBlocked, 'EVIDENCE_POSITIONS_INCOMPLETE'):
            document_evidence(ORDER, {0:GOOD[0]}, retrieve_original=lambda _: DOC)

if __name__ == '__main__':
    unittest.main()
