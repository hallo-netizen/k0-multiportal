"""Read-only positive/negative replay of the unchanged ORIGINAL K-Multi final owner.

This is NOT a second quality checker, writer, K0 invocation or replacement
workflow. Only the original exact four-article PASS evidence is eligible.
"""
from __future__ import annotations

import copy
import json
import os
import subprocess
import sys
import tempfile
import textwrap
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
        # The SAME original author job can legitimately advance from initial
        # handoff to a real QA-generated correction task. Never require old
        # queue fields after the original owner has returned a repair order.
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



    def test_same_original_workflow_dispatch_selects_only_existing_wordpress_input(self):
        """Actual original selection source, positive + wrong path negative."""
        workflow=(ROOT/".github/workflows/kmulti-portal-auto-intake.yml").read_text(
            encoding="utf-8")
        runner=workflow.split("python - <<'PY' > /tmp/kmulti-current-file.txt\n",1)[1]
        runner=textwrap.dedent(runner.split("\n          PY\n",1)[0])
        env=dict(os.environ,EVENT="workflow_dispatch",BEFORE="",
                 GITHUB_SHA="0"*40)
        actual=self.positive.relative_to(ROOT).as_posix()
        env["RESUME_ORIGINAL"]=actual
        valid=subprocess.run([sys.executable,"-c",runner],cwd=ROOT,
                             env=env,capture_output=True,text=True)
        self.assertEqual(valid.returncode,0,valid.stderr)
        self.assertEqual(valid.stdout.strip(),actual)
        for invalid in ("../.github/workflows/kmulti-portal-auto-intake.yml",
                        "kmulti_inbox/nonexistent-original.json",
                        "kmulti_author_drafts/not-original.json"):
            with self.subTest(invalid=invalid):
                env["RESUME_ORIGINAL"]=invalid
                rejected=subprocess.run([sys.executable,"-c",runner],cwd=ROOT,
                                        env=env,capture_output=True,text=True)
                self.assertNotEqual(rejected.returncode,0)
                self.assertIn("KMULTI_REENTRY_ORIGINAL_INBOX_PATH_INVALID",
                              rejected.stderr)
        env["RESUME_ORIGINAL"]=""
        idle=subprocess.run([sys.executable,"-c",runner],cwd=ROOT,
                            env=env,capture_output=True,text=True)
        self.assertEqual(idle.returncode,0,idle.stderr)
        self.assertEqual(idle.stdout.strip(),"")
        print("ORIGINAL_KMULTI_REENTRY_EXISTING_WP_VALID_AND_INVALID_INPUTS_PASS")

    def test_internal_author_repair_auto_resumes_only_on_real_change_and_is_bounded(self):
        """Run actual original workflow reentry shell; stub ONLY external gh/git."""
        workflow=(ROOT/".github/workflows/kmulti-portal-auto-intake.yml").read_text(
            encoding="utf-8")
        runner=workflow.split(
            "          AFTER_AUTHOR_BLOB=$(git rev-parse ",1)[1]
        runner="AFTER_AUTHOR_BLOB=$(git rev-parse "+runner.split(
            "\n      - uses: actions/upload-artifact@v4",1)[0]
        runner=textwrap.dedent(runner)
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d)
            git=folder/"git"
            gh=folder/"gh"
            git.write_text("#!/bin/sh\nprintf '%s\\n' \"$GIT_AFTER_SHA\"\n",
                           encoding="utf-8")
            gh.write_text("#!/bin/sh\nprintf '%s\\n' \"$*\" >> \"$DISPATCH_LOG\"\n",
                          encoding="utf-8")
            git.chmod(0o700)
            gh.chmod(0o700)
            log=folder/"dispatch.log"
            env=dict(os.environ,PATH=str(folder)+os.pathsep+os.environ.get("PATH",""),
                     BEFORE_AUTHOR_BLOB="ORIGINAL",GIT_AFTER_SHA="EDITED",
                     CURRENT_HOBBY_BATCH="a"*64,CURRENT_UPLOAD=self.positive.relative_to(ROOT).as_posix(),
                     GITHUB_REPOSITORY="hallo-netizen/k0-multiportal",
                     GITHUB_REF_NAME="k0-offline-rule-bindings-20261027",
                     GITHUB_STEP_SUMMARY=str(folder/"summary.txt"),
                     DISPATCH_LOG=str(log),AUTO_REPAIR_PASS="0")
            def run():
                return subprocess.run(["bash","-euo","pipefail","-c",runner],
                                      cwd=ROOT,env=env,capture_output=True,text=True)
            actual=run()
            self.assertEqual(actual.returncode,0,actual.stderr)
            dispatched=log.read_text(encoding="utf-8")
            self.assertIn("kmulti-portal-auto-intake.yml/dispatches",dispatched)
            self.assertIn("inputs[auto_repair_pass]=1",dispatched)
            self.assertIn("inputs[resume_original_wordpress]="+env["CURRENT_UPLOAD"],
                          dispatched)
            log.unlink()
            env["GIT_AFTER_SHA"]="ORIGINAL"
            idle=run()
            self.assertEqual(idle.returncode,0,idle.stderr)
            self.assertFalse(log.exists(),"no real text change must not retry")
            env["GIT_AFTER_SHA"]="EDITED"
            env["AUTO_REPAIR_PASS"]="3"
            bounded=run()
            self.assertNotEqual(bounded.returncode,0)
            self.assertIn("KMULTI_ORIGINAL_REPAIR_REENTRY_LIMIT_REACHED",
                          bounded.stdout+bounded.stderr)
            self.assertFalse(log.exists(),"third repair limit must not dispatch")
            print("ORIGINAL_KMULTI_SAME_WORKER_REAL_EDIT_DISPATCH_PASS")
            print("ORIGINAL_KMULTI_NO_EDIT_NO_RETRY_PASS")
            print("ORIGINAL_KMULTI_BOUNDED_REPAIR_NO_INFINITE_LOOP_PASS")


if __name__ == "__main__":
    unittest.main(verbosity=2)
