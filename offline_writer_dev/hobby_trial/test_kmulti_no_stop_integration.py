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

    def test_historical_four_article_qa_requires_current_original_link_and_category_review(self):
        draft, qa, book, cert = originals(POSITIVE_BATCH)
        self.assertTrue(all(p.is_file() for p in (draft, qa, book)))
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "KMULTI_WORDPRESS_IMPORT.json"
            with self.assertRaisesRegex(KMultiBlocked,"ORIGINAL_LINK_TEXT_RULE_RECEIPT_STALE_RETURN_TO_ORIGINAL_QA"):
                finalize_from_current_file(
                    str(self.positive), str(draft), str(qa), str(book), str(cert),
                    str(out), env={})
            self.assertFalse(out.exists())
        print("ORIGINAL_KMULTI_HISTORICAL_4_ARTICLES_CURRENT_LINK_AND_CATEGORY_REVIEW_REQUIRED")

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


    def test_all_original_hobby_worker_quality_boundaries_negative(self):
        """One existing real four-article PASS package, tampered at each owner."""
        package = json.loads(self.positive.read_text(encoding="utf-8"))
        draft_file, qa_file, book_file, certificate = originals(POSITIVE_BATCH)
        originals_by_role = {
            "package": package,
            "author": json.loads(draft_file.read_text(encoding="utf-8")),
            "qa": json.loads(qa_file.read_text(encoding="utf-8")),
            "book": json.loads(book_file.read_text(encoding="utf-8")),
        }

        def remove_research(d): d["qa"]["items"][0].pop("research")
        def research_claims_not_checked(d): d["qa"]["items"][0]["research"]["claims_traced"] = False
        def researcher_wrong_article(d): d["qa"]["items"][0]["research"]["article_html_sha256"] = "0"*64
        def missing_language(d): d["qa"]["items"][0].pop("language")
        def fake_language_jar(d): d["qa"]["items"][0]["language"]["jar_sha256"] = "0"*64
        def uncorrected_language(d): d["qa"]["items"][0]["language"]["unresolved_findings"] = 1
        def failed_quality_rule(d):
            rows=d["qa"]["items"][0]["rules"]["results"]
            hard=next(x for x in rows if x["rule_id"]=="lt68.language_zero_unresolved")
            hard["status"] = "FAIL"
        def missing_quality_rule(d): d["qa"]["items"][0]["rules"]["results"].pop()
        def premature_wordpress_pass(d):
            rows=d["qa"]["items"][0]["rules"]["results"]
            row=next(x for x in rows if x["rule_id"]=="wordpress.final_verify")
            row["status"]="PASS"
        def author_not_approved(d): d["qa"]["items"][0]["authoring_approved"] = False
        def author_missing_item(d): d["author"]["articles"].pop()
        def wrong_original_order(d): d["package"]["k0_intake"]["items"][0]["title"]="Falscher unverbindlicher Titel"
        def wrong_rulebook(d): d["book"]["books"]["Beratung"]["status"]="NOT_APPROVED"

        scenarios=[
            ("shared_research_missing", remove_research, "EXTERNAL_RESEARCH_OWNER_NOT_CERTIFIED"),
            ("source_claims_not_verified",research_claims_not_checked, "EXTERNAL_RESEARCH_OWNER_NOT_CERTIFIED"),
            ("source_evidence_for_other_html", researcher_wrong_article, "RESEARCH_PROOF_TEXT_CHANGED"),
            ("language_owner_missing", missing_language, "REAL_LANGUAGE_TOOL_6_8_QA_NOT_CERTIFIED"),
            ("language_owner_wrong_jar",fake_language_jar,"REAL_LANGUAGE_TOOL_6_8_QA_NOT_CERTIFIED"),
            ("language_owner_unrepaired_finding",uncorrected_language,"REAL_LANGUAGE_TOOL_6_8_QA_NOT_CERTIFIED"),
            ("quality_owner_hard_fail",failed_quality_rule,"HARD_PRE_WORDPRESS_RULE_NOT_PASSED"),
            ("quality_owner_rule_missing",missing_quality_rule,"ALL_121_RULES_NOT_RUN"),
            ("wordpress_owner_premature_pass",premature_wordpress_pass,"POST_WORDPRESS_CHECK_PREMATURELY_DECIDED"),
            ("author_owner_approval_missing",author_not_approved,"INDEPENDENT_KMULTI_AUTHOR_NOT_APPROVED"),
            ("author_item_missing",author_missing_item,"AUTHOR_DRAFT_ITEM_COUNT_MISMATCH"),
            ("wrong_original_wordpress_order",wrong_original_order,"ORIGINAL_KMULTI_PORTAL_INPUT_NOT_VERIFIED"),
            ("wrong_original_rulebook",wrong_rulebook,"HOBBY_FORMAL_RULEBOOK_NOT_APPROVED"),
        ]
        for label, modify, expected in scenarios:
            with self.subTest(worker_negative=label):
                docs=copy.deepcopy(originals_by_role)
                modify(docs)
                if label=="author_owner_approval_missing":
                    # Test-only current link receipt identity isolates the
                    # original author-approval guard from an older link revision.
                    from kmulti_hobby_bridge import LINK_TEXT_RULE_REVISION
                    for item in docs["qa"]["items"]:
                        link=next(r for r in item["rules"]["results"] if r["rule_id"]=="links.bound_pairs_exact")
                        link.setdefault("evidence",{})["link_text_rule_revision"]=LINK_TEXT_RULE_REVISION
                with tempfile.TemporaryDirectory() as folder:
                    td=Path(folder)
                    paths={}
                    for key,obj in docs.items():
                        path=td/(key+".json")
                        path.write_text(json.dumps(obj,ensure_ascii=False),encoding="utf-8")
                        paths[key]=path
                    out=td/"KMULTI_WORDPRESS_IMPORT.json"
                    with self.assertRaises(KMultiBlocked) as caught:
                        finalize_from_current_file(
                            str(paths["package"]),str(paths["author"]),str(paths["qa"]),
                            str(paths["book"]),str(certificate),str(out),env={})
                    self.assertIn(expected,str(caught.exception),label)
                    self.assertFalse(out.exists(),label)
                print("ORIGINAL_KMULTI_NEGATIVE_OWNER_"+label.upper()+"_PASS")

    def test_original_hobby_all_ten_author_handoffs_durable_and_intact(self):
        """Do not confuse original K0 metadata preservation with article creation."""
        batch = NEGATIVE_BATCH
        job_file=ROOT/"kmulti_author_jobs"/(batch+".json")
        self.assertTrue(job_file.is_file(),"Existing original owner must persist the job")
        job=json.loads(job_file.read_text(encoding="utf-8"))
        original=json.loads(self.negative.read_text(encoding="utf-8"))
        self.assertEqual(job["source_batch_sha256"],batch)
        self.assertEqual(job["portal_id"],"hobby_depot")
        # Original author's legitimate QA repair replaces its INITIAL queue.
        # Neither state constitutes a fabricated QA pass or WordPress release.
        if job["contract"]=="KMULTI_HOBBY_ORIGINAL_CHAT_AUTHOR_JOB_V1":
            rows=job["items"]
            self.assertEqual(job["item_count"],len(rows))
            self.assertTrue(all(x["manuscript_ready"] is False for x in rows))
        else:
            self.assertEqual(job["contract"],"KMULTI_EXISTING_AUTHOR_REWRITE_REQUEST_V1")
            self.assertEqual(job["owner"],"KMULTI_HOBBY_AUTHOR")
            self.assertEqual(job["status"],"WAITING_ORIGINAL_CHAT_AUTHOR_REVISION")
            self.assertIs(job["quality_approved"],False)
            self.assertTrue(job["actual_qa_owner_failure_groups"])
            rows=job["current_original_wordpress_articles"]
            self.assertEqual(job["original_article_ids"],
                             [x["article_id"] for x in rows])
            self.assertTrue(all(x["current_html_sha256"] for x in rows))
        self.assertEqual(len(rows),len(original["k0_intake"]["items"]))
        self.assertEqual([x["original_five_fields"] for x in rows],
                         original["k0_intake"]["items"])
        self.assertEqual([x["article_id"] for x in rows],
                         [x["article_id"] for x in original["word_press_order_receipt"]["items"]])
        self.assertIs(job["publish_allowed"],False)
        print("ORIGINAL_KMULTI_TEN_ORIGINAL_AUTHOR_JOBS_PERSISTED_PASS")

    def test_original_all_owner_file_triggers_reenter_one_existing_workflow(self):
        """Wiring proof, not a claim that external ChatGPT writes on GitHub."""
        workflow=(ROOT/".github/workflows/kmulti-portal-auto-intake.yml").read_text(
            encoding="utf-8")
        for required in ("kmulti_inbox/*.json","kmulti_research_requests/*.json",
                         "kmulti_author_drafts/*.json",
                         "kmulti_source_semantic_reviews/*.json",
                         "kmulti_qa_evidence/*.json",
                         "kmulti_approved_rulebooks/*.json",
                         "kmulti_qa_certificates/*.json"):
            self.assertIn(required,workflow)
        self.assertIn("run-existing-hab-original-owners",workflow)
        self.assertIn("HARD RESULT Hobbydepot",workflow)
        self.assertIn("finalize_from_current_file",workflow)
        print("ORIGINAL_KMULTI_SAME_WORKFLOW_REENTRY_ALL_REGISTERED_OWNER_FILES_PASS")



if __name__ == "__main__":
    unittest.main(verbosity=2)
