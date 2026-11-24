"""Author-owner-only repair test against existing genuine Hab drafts.

The repaired content is a previously authored candidate, not automatically
newly generated text. This proves the retry machinery, NOT full production.
No K0 code is imported and no article is released.
"""
import copy
import json
import unittest
from pathlib import Path

from kmulti_authoring_station import (
    author_preflight_with_repair, AuthoringBlocked
)

ROOT=Path(__file__).resolve().parents[1]
ORIGINAL=json.loads((ROOT/'kmulti_inbox/20261121-hab-3-current-original-upload-1940.json').read_text())
SOURCES=json.loads((ROOT/'offline_writer_dev/portal_auto/hab_current/real_source_receipt_20261121.json').read_text())
DRAFT=json.loads((ROOT/'offline_writer_dev/portal_auto/hab_current/hab_3_original_authored_drafts_NOT_RELEASED.json').read_text())
REPAIRED=json.loads((ROOT/'offline_writer_dev/portal_auto/hab_current/hab_3_editorial_safety_style_CANDIDATE_NOT_RELEASED.json').read_text())
REGISTRY=ROOT/'offline_writer_dev/portal_auto/KMULTI_PORTAL_REGISTRY.json'

class SameAuthorOwnerRepairLoop(unittest.TestCase):
    def run_loop(self, repair, max_retries=3, *, draft=None):
        return author_preflight_with_repair(
            copy.deepcopy(ORIGINAL),copy.deepcopy(DRAFT if draft is None else draft),
            copy.deepcopy(SOURCES),registry_path=REGISTRY,repair_author=repair,
            max_retries=max_retries)

    def test_real_three_drafts_fail_then_existing_three_corrected_drafts_pass(self):
        received=[]
        def author(current,error,attempt):
            received.append((error,attempt))
            return copy.deepcopy(REPAIRED)
        result=self.run_loop(author)
        self.assertEqual(result['repair_attempts'],1)
        self.assertEqual(result['checked_original_article_count'],3)
        self.assertEqual(received[0][1],1)
        self.assertIn('HAB_EDITORIAL_MERKSATZ_REQUIRED',received[0][0])
        self.assertEqual([a['original_five_fields'] for a in result['repaired_draft']['articles']],
                         ORIGINAL['k0_intake']['items'])
        self.assertFalse(result['full_quality_approval'])
        self.assertFalse(result['independent_fact_approval'])
        self.assertFalse(result['word_press_import_created'])
        self.assertFalse(result['publish_allowed'])

    def test_real_draft_cannot_approve_itself_without_author_repair(self):
        with self.assertRaisesRegex(AuthoringBlocked,'KMULTI_AUTHOR_REPAIR_NOT_PROVIDED'):
            self.run_loop(lambda draft,reason,attempt: draft)

    def test_retry_limit_on_persistently_invalid_merksatz(self):
        def bad_repair(draft,reason,attempt):
            draft['articles'][0]['html'] += '<!-- author retry %s -->'%attempt
            return draft
        with self.assertRaisesRegex(AuthoringBlocked,'KMULTI_AUTHOR_REPAIR_EXHAUSTED'):
            self.run_loop(bad_repair,max_retries=2)

    def test_writer_cannot_repair_wrong_source_identity(self):
        wrong=copy.deepcopy(DRAFT)
        wrong['articles'][0]['article_id']='article:'+'f'*24
        called=[]
        with self.assertRaises(AuthoringBlocked) as cm:
            self.run_loop(lambda draft,reason,attempt: called.append(reason) or copy.deepcopy(REPAIRED),
                          draft=wrong)
        self.assertEqual(called,[],'author repair must not override article identity')
        self.assertIn('IDENTITY_MISMATCH',str(cm.exception))

    def test_missing_author_is_not_pretended_pass(self):
        with self.assertRaisesRegex(AuthoringBlocked,'KMULTI_REPAIR_AUTHOR_CALLBACK_REQUIRED'):
            self.run_loop(None)

if __name__=='__main__':
    unittest.main()
