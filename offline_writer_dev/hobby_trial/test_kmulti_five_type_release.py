"""Five independent Hobby typebooks at the EXISTING single signed QA release.

All positive examples and signing keys in this test are fabricated. They are
NOT genuine research, 121-rule QA, author approval or WordPress import files.
No production public key is written and no file is exported by this test.
"""
import copy
import hashlib
import json
import sys
import unittest
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives import serialization

ROOT = Path(__file__).resolve().parents[2]
TRIAL = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/"offline_writer_dev"/"portal_auto"))
from test_hobby_all_five_typebooks import build_five_synthetic_orders, TYPES, IDS
from kmulti_hobby_bridge import KMultiBlocked, sha, LINK_TEXT_RULE_REVISION
from kmulti_single_release import (
    quality_payload, release, canonical, digest_bytes, LT68_JAR_SHA,
    CERT_CONTRACT, FIVE_TYPE_APPROVED_BUNDLE, IMPORT_CONTRACT
)

BOOK_DIR=ROOT/"offline_rules"/"portal_bindings"/"hobby_depot"/"regelbuecher"
CATALOG_PATH=ROOT/"offline_rules"/"shared"/"RULE_CATALOG.json"
CURRENT_BINDINGS_PATH=ROOT/"offline_rules"/"OFFLINE_RULE_BINDINGS.json"


def hypothetical_bundle(original):
    """Only a private synthetic QA fixture, NEVER an actual approved book."""
    catalog=json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    shared=json.loads((BOOK_DIR/"05_GEMEINSAME_REGELN.json").read_text(encoding="utf-8"))
    shared["status"]="KMULTI_HOBBY_SHARED_RULES_APPROVED_AND_VERIFIED"
    own={}
    ids=dict(zip(TYPES,IDS))
    for kind in TYPES:
        book=json.loads((BOOK_DIR/(ids[kind]+".json")).read_text(encoding="utf-8"))
        book["status"]="KMULTI_HOBBY_RULEBOOK_APPROVED_AND_VERIFIED"
        own[kind]=book
    return {
        "contract": FIVE_TYPE_APPROVED_BUNDLE,
        "portal_id":"hobby_depot",
        "status":"KMULTI_HOBBY_RULEBOOKS_APPROVED_AND_VERIFIED",
        "shared_catalog_sha256":sha(catalog),
        "shared_hobby_rules":shared,
        "books":own,
        "SYNTHETIC_NOT_APPROVED":True,
    }


def hypothetical_draft(original):
    articles=[]
    for linked,row in zip(original["word_press_order_receipt"]["items"],
                          original["k0_intake"]["items"]):
        articles.append({
            "article_id":linked["article_id"],
            "original_five_fields":copy.deepcopy(row),
            "html":"<article><p>SYNTHETIC TEST-ONLY TEXT. No real source or rule QA.</p></article>",
            "sources":[],
        })
    return {"contract":"KMULTI_HOBBY_AUTHOR_DRAFT_V1",
            "source_batch_sha256":original["k0_intake"]["batch_sha256"],
            "publish_allowed":False,
            "articles":articles}


def simulated_category_content_review(row, linked, article, portal):
    """Synthetic transport fixture only: never an actual semantic approval."""
    import re
    from html import unescape
    plain=" ".join(unescape(re.sub(r"<[^>]*>", " ", article["html"])).split())
    return {"status":"PASS","portal_id":portal,"article_id":linked["article_id"],
            "article_html_sha256":digest_bytes(article["html"]),
            "title":row["title"],"target_keyword":row["target_keyword"],
            "search_intent":linked.get("search_intent"),"category_slug":row["category"],
            "category_name":row["category"],"category_path":["TEST-ONLY",row["category"]],
            "category_parent_reference":"TEST-ONLY","taxonomy_source":"TEST-ONLY",
            "subject":row["title"],"reason":"Synthetic transport evidence only, not a content judgment.",
            "leaf":True,"best_fit":True,"article_excerpt":plain[:80].strip()}


def hypothetical_evidence(original,draft,book):
    rules=json.loads(CATALOG_PATH.read_text(encoding="utf-8"))["rules"]
    items=[]
    for row,linked,article in zip(original["k0_intake"]["items"],
                                  original["word_press_order_receipt"]["items"],
                                  draft["articles"]):
        h=digest_bytes(article["html"])
        items.append({
            "article_id":linked["article_id"],"plan_slot":row["plan_slot"],
            "html_sha256":h,
            "research":{"status":"PASS","sources_verified":True,"claims_traced":True,
                        "article_html_sha256":h},
            "language":{"status":"PASS","engine":"LanguageTool 6.8",
                        "jar_sha256":LT68_JAR_SHA,"unresolved_findings":0,
                        "article_html_sha256":h},
            "rules":{"status":"PASS","article_html_sha256":h,
                     "results":[{"rule_id":rule["id"],"status":"PASS"} for rule in rules]},
            "authoring_approved":True,
        })
        # Synthetic transport proof only, never a production receipt.
        link=next(r for r in items[-1]["rules"]["results"] if r["rule_id"]=="links.bound_pairs_exact")
        link["evidence"]={"link_text_rule_revision":LINK_TEXT_RULE_REVISION}
        # TEST ONLY: the final transport must bind the current table receipt.
        from kmulti_portal_entry import TABLE_CONTENT_RULE_REVISION
        table=next(r for r in items[-1]["rules"]["results"] if r["rule_id"]=="table.value_required_if_present")
        table["evidence"]={"table_content_rule_revision":TABLE_CONTENT_RULE_REVISION}
        category=next(r for r in items[-1]["rules"]["results"]
                      if r["rule_id"]=="wordpress.semantic_category_binding")
        category["category_content_review"]=simulated_category_content_review(
            row,linked,article,"hobby_depot")
    return {"contract":"KMULTI_HOBBY_FULL_QA_EVIDENCE_V1",
            "source_batch_sha256":original["k0_intake"]["batch_sha256"],
            "rulebook_sha256":sha(book),"items":items,
            "SYNTHETIC_NOT_ACTUAL_QA":True}


class FiveTypeFinalGateSafety(unittest.TestCase):
    def setUp(self):
        self.original=build_five_synthetic_orders()
        self.book=hypothetical_bundle(self.original)
        self.draft=hypothetical_draft(self.original)
        self.evidence=hypothetical_evidence(self.original,self.draft,self.book)
        self.key=Ed25519PrivateKey.generate()
        self.pub=self.key.public_key().public_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PublicFormat.Raw).hex()
        self.cert=self.sign()

    def sign(self):
        p=quality_payload(self.original,self.draft,self.evidence,self.book)
        return {"contract":CERT_CONTRACT,
                "signed_payload_sha256":hashlib.sha256(canonical(p)).hexdigest(),
                "signature_base64":__import__("base64").b64encode(
                    self.key.sign(canonical(p))).decode("ascii")}

    def blocked(self, code, *, original=None, draft=None, evidence=None,
                book=None, cert=None, pub=None):
        with self.assertRaisesRegex(KMultiBlocked,code):
            release(self.original if original is None else original,
                    self.draft if draft is None else draft,
                    self.evidence if evidence is None else evidence,
                    self.book if book is None else book,
                    self.cert if cert is None else cert,
                    self.pub if pub is None else pub)

    def test_category_existence_and_pass_without_content_review_are_not_approval(self):
        for mode in ("missing","wrong_slug","refused","not_leaf","not_best"):
            with self.subTest(mode=mode):
                evidence=copy.deepcopy(self.evidence)
                rule=next(r for r in evidence["items"][0]["rules"]["results"]
                          if r["rule_id"]=="wordpress.semantic_category_binding")
                proof=rule["category_content_review"]
                if mode=="missing": rule.pop("category_content_review")
                elif mode=="wrong_slug": proof["category_slug"]="vanilleeis"
                elif mode=="refused": proof["status"]="FAIL"
                elif mode=="not_leaf": proof["leaf"]=False
                else: proof["best_fit"]=False
                with self.assertRaisesRegex(KMultiBlocked,"ORIGINAL_CATEGORY_CONTENT_REVIEW"):
                    quality_payload(self.original,self.draft,evidence,self.book)

    def test_01_only_hypothetically_signed_bundle_preserves_all_5_types(self):
        """A pure transport fixture. This is NEVER proof of real approval."""
        out=release(self.original,self.draft,self.evidence,self.book,
                    self.cert,self.pub)
        self.assertEqual(out["contract"],IMPORT_CONTRACT)
        self.assertFalse(out["publish_allowed"])
        self.assertEqual(len(out["articles"]),5)
        self.assertEqual([a["article_type"] for a in out["articles"]],list(TYPES))
        for src,got in zip(self.original["k0_intake"]["items"],out["articles"]):
            for field in ("title","target_keyword","category","article_type","plan_slot"):
                self.assertEqual(src[field],got[field])

    def test_02_current_actual_hobby_books_are_drafts_not_approved(self):
        orig=json.loads((BOOK_DIR/"HOBBY_PFLEGE.json").read_text())
        self.assertEqual(orig["status"],"HOBBY_EDITORIAL_DRAFT_COMPLETE_NOT_ACTIVATED")
        current=json.loads(CURRENT_BINDINGS_PATH.read_text())
        self.assertEqual(current["portals"]["hobby_depot"]["state"],"LIVE_DRAFT_ENABLED")
        self.assertTrue(current["production_enabled"])
        self.assertEqual(current["mode"],"LIVE_HOBBY_WORDPRESS_DRAFT_ONLY")
        self.assertFalse(current["publish_allowed"])
        self.assertEqual(current["portals"]["hab_und_bewahr"]["article_types_approved"],[])
        self.assertEqual(current["portals"]["pferdeatelier"]["article_types_approved"],[])

    def test_03_no_five_type_approval_means_no_release(self):
        book=copy.deepcopy(self.book)
        book["status"]="HOBBY_EDITORIAL_DRAFT_COMPLETE_NOT_ACTIVATED"
        self.blocked("HOBBY_FORMAL_RULEBOOK_NOT_APPROVED",book=book)

    def test_04_wrong_book_type_rejected(self):
        book=copy.deepcopy(self.book)
        book["books"]["Pflege"]["wordpress_article_type"]="Anleitung"
        self.blocked("HOBBY_ORIGINAL_TYPE_IDENTITY_OR_BOOK_MISMATCH",book=book)

    def test_05_old_care_instruction_combination_never_returns(self):
        book=copy.deepcopy(self.book)
        book["books"]["Pflege"]["hobby_rulebook_id"]="HOBBY_ANLEITUNG_PFLEGE"
        self.blocked("HOBBY_ORIGINAL_TYPE_IDENTITY_OR_BOOK_MISMATCH",book=book)

    def test_06_missing_one_of_five_books_rejected(self):
        book=copy.deepcopy(self.book)
        del book["books"]["Anleitung"]
        self.blocked("HOBBY_APPROVED_TYPEBOOK_COVERAGE_MISMATCH",book=book)

    def test_07_extra_sixth_type_rejected(self):
        book=copy.deepcopy(self.book)
        book["books"]["Porträt & Bericht"]=copy.deepcopy(book["books"]["FAQ"])
        self.blocked("HOBBY_APPROVED_TYPEBOOK_COVERAGE_MISMATCH",book=book)

    def test_08_unapproved_specific_book_rejected(self):
        book=copy.deepcopy(self.book)
        book["books"]["Pflege"]["status"]="HOBBY_EDITORIAL_DRAFT_COMPLETE_NOT_ACTIVATED"
        self.blocked("HOBBY_FORMAL_RULEBOOK_NOT_APPROVED",book=book)

    def test_09_unapproved_shared_book_rejected(self):
        book=copy.deepcopy(self.book)
        book["shared_hobby_rules"]["status"]="EDITORIAL_DRAFT_ONLY_NOT_RUNTIME_APPROVED"
        self.blocked("HOBBY_SHARED_RULES_NOT_APPROVED",book=book)

    def test_10_missing_one_shared_rule_rejected(self):
        book=copy.deepcopy(self.book)
        book["shared_hobby_rules"]["shared_rules"].pop()
        self.blocked("HOBBY_SHARED_RULES_INCOMPLETE",book=book)

    def test_11_foreign_121_rule_catalog_sha_rejected(self):
        book=copy.deepcopy(self.book)
        book["shared_catalog_sha256"]="0"*64
        self.blocked("ONE_SHARED_121_RULE_CATALOG_CHANGED",book=book)

    def test_12_foreign_wordpress_host_rejected(self):
        orig=copy.deepcopy(self.original)
        orig["word_press_order_receipt"]["site_host"]="www.pferde-atelier.de"
        self.blocked("ORIGINAL_KMULTI_PORTAL_INPUT_NOT_VERIFIED",original=orig)

    def test_13_metadata_tamper_rejected(self):
        orig=copy.deepcopy(self.original)
        orig["k0_intake"]["items"][0]["title"]="Hacked!"
        self.blocked("ORIGINAL_KMULTI_PORTAL_INPUT_NOT_VERIFIED",original=orig)

    def test_14_article_body_changed_after_quality_receipt_rejected(self):
        draft=copy.deepcopy(self.draft)
        draft["articles"][1]["html"]+="<p>changed after checks</p>"
        self.blocked("QUALITY_PROOF_ON_DIFFERENT_ARTICLE_TEXT",draft=draft)

    def test_15_wrong_original_type_on_draft_rejected(self):
        draft=copy.deepcopy(self.draft)
        draft["articles"][2]["original_five_fields"]["article_type"]="FAQ"
        self.blocked("QA_METADATA_BINDING_MISMATCH",draft=draft)

    def test_16_missing_one_of_121_results_rejected(self):
        evidence=copy.deepcopy(self.evidence)
        evidence["items"][0]["rules"]["results"].pop()
        self.blocked("ALL_121_RULES_NOT_RUN",evidence=evidence)

    def test_17_hard_rule_failure_blocks(self):
        evidence=copy.deepcopy(self.evidence)
        evidence["items"][0]["rules"]["results"][0]["status"]="FAIL"
        self.blocked("HARD_RULE_NOT_PASSED",evidence=evidence)

    def test_18_unapproved_factual_research_blocks(self):
        evidence=copy.deepcopy(self.evidence)
        evidence["items"][0]["research"]["status"]="OPEN"
        self.blocked("EXTERNAL_RESEARCH_OWNER_NOT_CERTIFIED",evidence=evidence)

    def test_19_unapproved_author_blocks(self):
        evidence=copy.deepcopy(self.evidence)
        evidence["items"][1]["authoring_approved"]=False
        self.blocked("INDEPENDENT_KMULTI_AUTHOR_NOT_APPROVED",evidence=evidence)

    def test_20_language_tool_findings_block(self):
        evidence=copy.deepcopy(self.evidence)
        evidence["items"][3]["language"]["unresolved_findings"]=1
        self.blocked("REAL_LANGUAGE_TOOL_6_8_QA_NOT_CERTIFIED",evidence=evidence)

    def test_21_recomputed_evidence_without_new_signature_fails(self):
        evidence=copy.deepcopy(self.evidence)
        evidence["items"][0]["rules"]["added_note"]="NOT REAL QA"
        self.blocked("K_MULTI_SIGNED_RECEIPT_DOES_NOT_MATCH",evidence=evidence)

    def test_22_missing_trusted_signing_key_blocks(self):
        self.blocked("TRUSTED_K_MULTI_QA_SIGNER_NOT_CONFIGURED",pub="")

    def test_23_wrong_signing_key_blocks(self):
        other=Ed25519PrivateKey.generate()
        pub=other.public_key().public_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PublicFormat.Raw).hex()
        self.blocked("K_MULTI_QA_SIGNATURE_NOT_TRUSTED",pub=pub)

    def test_24_forged_signer_certificate_blocks(self):
        cert=copy.deepcopy(self.cert)
        cert["signature_base64"]=__import__("base64").b64encode(b"0"*64).decode()
        self.blocked("K_MULTI_QA_SIGNATURE_NOT_TRUSTED",cert=cert)

    def test_25_wrong_qa_batch_binding_blocks(self):
        evidence=copy.deepcopy(self.evidence)
        evidence["source_batch_sha256"]="a"*64
        self.blocked("QA_EVIDENCE_NOT_BOUND_TO_CURRENT_BATCH_AND_RULEBOOK",evidence=evidence)

    def test_26_publish_attempt_rejected(self):
        orig=copy.deepcopy(self.original)
        orig["publish_allowed"]=True
        self.blocked("ORIGINAL_KMULTI_PORTAL_INPUT_NOT_VERIFIED",original=orig)


    def hobby_pre_wordpress_fixture(self):
        """SYNTHETIC-only: verify original final gate stage ordering, not real article QA."""
        evidence=copy.deepcopy(self.evidence)
        catalog=json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
        rules=catalog["rules"]
        later={r["id"] for r in rules if
               r["owner"]=="wordpress_verify_adapter" or
               r["check_stage"]=="WORDPRESS_VERIFY"} | {
                   "endstempel.signature","integrity.internal_marker_bound"}
        self.assertEqual(len(later),7)
        self.assertEqual(sum(r["classification"]=="HARD" for r in rules),114)
        for row in evidence["items"]:
            row["rules"]["status"]="READY_FOR_WORDPRESS_DRAFT_VERIFY"
            for proof in row["rules"]["results"]:
                if proof["rule_id"] in later:
                    proof["status"]="NOT_EXECUTED"
        return evidence,later

    def test_27_hobby_original_five_wordpress_and_two_final_checks_deferred_not_waived(self):
        """Test-only positive transport: 107 hypothetical pre-pass and 7 unexecuted."""
        evidence,later=self.hobby_pre_wordpress_fixture()
        proof=quality_payload(self.original,self.draft,evidence,self.book)
        self.assertEqual(proof["status"],"PRE_WORDPRESS_QA_BOUND_POST_IMPORT_VERIFICATION_PENDING")
        self.assertEqual(set(proof["deferred_wordpress_rule_ids"]),later-{
            "endstempel.signature","integrity.internal_marker_bound"})
        self.assertEqual(len(proof["deferred_original_finalization_rule_ids"]),2)
        out=release(self.original,self.draft,evidence,self.book,None,"")
        self.assertEqual(len(out["articles"]),5)
        self.assertFalse(out["publish_allowed"])

    def test_28_hobby_pre_wordpress_missing_real_hard_qa_still_blocks(self):
        evidence,later=self.hobby_pre_wordpress_fixture()
        for row in evidence["items"]:
            for proof in row["rules"]["results"]:
                if proof["rule_id"] not in later:
                    proof["status"]="NOT_EXECUTED"
                    break
            break
        self.blocked("HARD_PRE_WORDPRESS_RULE_NOT_PASSED",evidence=evidence)

    def test_29_hobby_premature_wordpress_pass_is_rejected(self):
        evidence,later=self.hobby_pre_wordpress_fixture()
        wordpress_id=next(x for x in later if x.startswith("wordpress."))
        for proof in evidence["items"][0]["rules"]["results"]:
            if proof["rule_id"]==wordpress_id:
                proof["status"]="PASS"
                break
        self.blocked("POST_WORDPRESS_CHECK_PREMATURELY_DECIDED",evidence=evidence)

    def test_30_hobby_missing_all_121_owner_results_still_blocks_in_draft_mode(self):
        evidence,later=self.hobby_pre_wordpress_fixture()
        evidence["items"][0]["rules"]["results"].pop()
        self.blocked("ALL_121_RULES_NOT_RUN",evidence=evidence)


if __name__=="__main__":
    unittest.main(verbosity=2)
