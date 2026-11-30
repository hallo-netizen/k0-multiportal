"""Read-only positive/negative replay of the unchanged ORIGINAL K-Multi final owner.

This is NOT a second quality checker, writer, K0 invocation or replacement
workflow. Only the original exact four-article PASS evidence is eligible.
"""
from __future__ import annotations

import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "offline_writer_dev" / "hobby_trial"))
from kmulti_safe_delivery import finalize_from_current_file
from kmulti_hobby_bridge import KMultiBlocked

POSITIVE_BATCH = "e09f504a6589c0828b24081e3707eba980ac11474bb7d1ac5ed8bf78ae52d031"
NEGATIVE_BATCH = "34ca8da50939829f2938f1115584b4f6baf601950cb1c10b28f30a488e317375"


def originals(batch):
    return (
        ROOT / "kmulti_author_drafts" / (batch + ".json"),
        ROOT / "kmulti_qa_evidence" / (batch + ".json"),
        ROOT / "kmulti_approved_rulebooks" / (batch + ".json"),
        ROOT / "kmulti_qa_certificates" / (batch + ".json"),
    )


class RealKMultiEndToEndRegression(unittest.TestCase):
    def setUp(self):
        self.positive = ROOT / "kmulti_inbox" / "20261130-hobbydepot-user-original-4-114142.json"
        self.negative = ROOT / "kmulti_inbox" / "20261130-hobbydepot-user-original-10-154818.json"
        self.assertTrue(self.positive.is_file())
        self.assertTrue(self.negative.is_file())

    def test_positive_real_four_article_qa_to_wp_json(self):
        draft, qa, book, cert = originals(POSITIVE_BATCH)
        self.assertTrue(all(p.is_file() for p in (draft, qa, book)))
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "KMULTI_WORDPRESS_IMPORT.json"
            result = finalize_from_current_file(
                str(self.positive), str(draft), str(qa), str(book), str(cert),
                str(out), env={})
            saved = json.loads(out.read_text(encoding="utf-8"))
            wp = json.loads(self.positive.read_text(encoding="utf-8"))
            self.assertEqual(result["article_count"], 4)
            self.assertEqual(saved["contract"], "PFERDE_ATELIER_WORDPRESS_IMPORT_V1")
            self.assertEqual(len(saved["articles"]), 4)
            self.assertIs(saved["publish_allowed"], False)
            self.assertEqual(result["publish_allowed"], False)
            self.assertEqual(result["status"],
                             "PRE_WORDPRESS_QUALITY_CHECKED_FILE_POST_IMPORT_VERIFY_PENDING")
            expected = [x["article_id"] for x in wp["word_press_order_receipt"]["items"]]
            self.assertEqual([x["article_id"] for x in saved["articles"]], expected)
        print("ORIGINAL_KMULTI_POSITIVE_4_ARTICLES_REAL_QA_TO_WORDPRESS_PASS")

    def test_negative_missing_original_ten_article_writer_is_not_release(self):
        _, _, book, cert = originals(NEGATIVE_BATCH)
        with tempfile.TemporaryDirectory() as td:
            # Deliberately omit the author's input in an isolated test folder.
            # The regression must remain valid even AFTER the real author
            # completes this live batch in the future.
            missing_draft = Path(td) / "missing-original-author.json"
            missing_qa = Path(td) / "missing-original-qa.json"
            out = Path(td) / "KMULTI_WORDPRESS_IMPORT.json"
            with self.assertRaises(KMultiBlocked) as caught:
                finalize_from_current_file(
                    str(self.negative), str(missing_draft), str(missing_qa),
                    str(book), str(cert), str(out), env={})
            self.assertIn("AUTHOR_DRAFT", str(caught.exception))
            self.assertFalse(out.exists())
        print("ORIGINAL_KMULTI_NEGATIVE_MISSING_AUTHOR_NO_WORDPRESS_PASS")

    def test_negative_tampered_article_cannot_reuse_old_qa_pass(self):
        draft, qa, book, cert = originals(POSITIVE_BATCH)
        original = json.loads(draft.read_text(encoding="utf-8"))
        tampered = copy.deepcopy(original)
        tampered["articles"][0]["html"] = tampered["articles"][0]["html"].replace(
            "<article ", "<article data-tampered='yes' ", 1)
        self.assertNotEqual(tampered, original)
        with tempfile.TemporaryDirectory() as td:
            bad = Path(td) / "tampered.json"
            bad.write_text(json.dumps(tampered, ensure_ascii=False) + "\n", encoding="utf-8")
            out = Path(td) / "KMULTI_WORDPRESS_IMPORT.json"
            with self.assertRaises(KMultiBlocked):
                finalize_from_current_file(
                    str(self.positive), str(bad), str(qa), str(book),
                    str(cert), str(out), env={})
            self.assertFalse(out.exists())
        print("ORIGINAL_KMULTI_NEGATIVE_STALE_QA_HASH_NO_WORDPRESS_PASS")

    def test_negative_identity_cannot_mix_original_wordpress_batches(self):
        draft, qa, book, cert = originals(POSITIVE_BATCH)
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "KMULTI_WORDPRESS_IMPORT.json"
            with self.assertRaises(KMultiBlocked):
                finalize_from_current_file(
                    str(self.negative), str(draft), str(qa), str(book),
                    str(cert), str(out), env={})
            self.assertFalse(out.exists())
        print("ORIGINAL_KMULTI_NEGATIVE_CROSS_BATCH_NO_WORDPRESS_PASS")


if __name__ == "__main__":
    unittest.main(verbosity=2)
