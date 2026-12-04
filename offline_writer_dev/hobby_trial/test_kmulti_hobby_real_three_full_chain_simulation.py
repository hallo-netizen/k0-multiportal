"""ONE real-original-FAQ, complete K-Multi DRY RUN with truthful proof boundaries.

Execution of original WP intake, common research order, existing research
transfer, author handoff, existing three authored FAQ, actual original-source
and LT 6.8 receipts, original 121-owner readiness audit, real final release
gate and safe one-file delivery. It never calls the old K0.

Only the isolated *hypothetical* success case for the final transport creates
simulated positive QA, an ephemeral signing key and a draft WordPress JSON
inside a temporary directory, destroyed before exit. NEVER a real QA PASS.
"""
from __future__ import annotations

import base64
import copy
import hashlib
import json
import re
from pathlib import Path
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WRITER = ROOT / "offline_writer_dev"
PORTAL = WRITER / "portal_auto"
for base in (str(HERE),str(WRITER),str(PORTAL)):
    if base not in sys.path:
        sys.path.insert(0,base)

from kmulti_portal_entry import load_registry,verify_source,build_worker_handoff
from kmulti_common_research_entry import prepare_shared_research
from kmulti_existing_research_handoff import bind_existing_research
from kmulti_authoring_station import handoff_hobby_research_to_authoring
from test_hobby_authoring_handoff import build_existing_review_documents_for_TEST_ONLY
from hobby_rule_profile_preflight import produce
from kmulti_hobby_bridge import verify_draft_and_make_preview, KMultiBlocked, sha
from kmulti_single_release import (
    release,quality_payload,canonical,CERT_CONTRACT,FIVE_TYPE_APPROVED_BUNDLE
)
from kmulti_safe_delivery import finalize_from_current_file,FINAL_NAME,TRUST_ENV
from test_kmulti_five_type_release import hypothetical_bundle,hypothetical_evidence

WP_PATH = PORTAL / "fixtures" / "original_wordpress_hobby_3.json"
DRAFT_PATH = HERE / "fixtures" / "kmulti_hobby_3_authored_faq.json"
CURRENT_BATCH = "c6d9773481f0652f10db4711c0d882d88ffc73d6d65ed5437bf09914cefed9de"
CURRENT_DRAFT_PATH = ROOT / "kmulti_author_drafts" / (CURRENT_BATCH + ".json")
CURRENT_SOURCE_PATH = ROOT / "kmulti_source_semantic_reviews" / (CURRENT_BATCH + ".json")
CURRENT_BOOK_PATH = ROOT / "kmulti_approved_rulebooks" / (CURRENT_BATCH + ".json")
CURRENT_REVIEW_PATH = ROOT / "kmulti_review" / "HOBBYDEPOT_3_FAQ_PRUEFBERICHT_20261127.json"
CURRENT_PARAGRAPHS_PATH = HERE / "HOBBY_3_FACT_REVIEW_REVISED_20261126.json"
CURRENT_QA_PATH = ROOT / "kmulti_qa_evidence" / (CURRENT_BATCH + ".json")
RULES = ROOT / "offline_rules" / "portal_bindings" / "hobby_depot" / "regelbuecher"
CATALOG = ROOT / "offline_rules" / "shared" / "RULE_CATALOG.json"
VALUES = ROOT / "offline_rules" / "OFFLINE_RULE_BINDINGS.json"
FIVE = ("title","target_keyword","category","article_type","plan_slot")
EXPECTED_TYPES = ("Beratung","FAQ","Pflege","Vergleich","Anleitung")
EXPECTED_IDS = ("HOBBY_RATGEBER_WISSEN","HOBBY_FAQ","HOBBY_PFLEGE",
                "HOBBY_VERGLEICH","HOBBY_ANLEITUNG")

def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))

def confirm(condition,message):
    if not condition:
        raise AssertionError(message)

def blocked(fn,expected):
    try:
        fn()
    except KMultiBlocked as ex:
        confirm(expected in str(ex),"WRONG_GATE_BLOCK:"+str(ex))
        return str(ex)
    raise AssertionError("RELEASE_GUARD_BYPASSED:"+expected)

def actual_unapproved_bundle():
    """Read the real, UNAPPROVED books; no copied/fake permission bits."""
    book = load(RULES / "HOBBY_FAQ.json")
    shared = load(RULES / "05_GEMEINSAME_REGELN.json")
    catalog = load(CATALOG)
    return {
        "contract":FIVE_TYPE_APPROVED_BUNDLE,
        "portal_id":"hobby_depot",
        "status":"HOBBY_EDITORIAL_DRAFT_COMPLETE_NOT_ACTIVATED",
        "books":{"FAQ":book},
        "shared_hobby_rules":shared,
        "shared_catalog_sha256":sha(catalog),
    }

def run_real_hobby_three_chain_simulation():
    """The one integrated dry run. The real result MUST remain blocked."""
    original = load(WP_PATH)
    drafts = load(DRAFT_PATH)
    registry = load_registry(PORTAL / "KMULTI_PORTAL_REGISTRY.json")

    routed = verify_source(original,registry)
    worker = build_worker_handoff(routed)
    batch = original["k0_intake"]
    research = prepare_shared_research(batch)
    confirm(routed["portal_id"]=="hobby_depot","PORTAL_NOT_HOBBY")
    confirm([x["article_type_id"] for x in routed["items"]]==["HOBBY_FAQ"]*3,
            "THREE_REAL_FAQ_EXPECTED")
    confirm(worker["source_batch_sha256"]==research["source_batch_sha256"]==
            batch["batch_sha256"],"RESEARCH_IDENTITY_DRIFT")
    confirm([x["input_metadata"] for x in research["items"]]==batch["items"],
            "RESEARCH_CHANGED_ORIGINAL_METADATA")
    confirm(not worker["writer_allowed"] and not research["writer_can_run"],
            "SHARED_RESEARCH_GATE_BYPASS")

    # This is a transport shape repackaging of *existing source quotes*.
    # It is NOT genuine K10 owner approval; the corresponding flags stay false.
    test_only_docs = build_existing_review_documents_for_TEST_ONLY()
    confirm(len(test_only_docs)==3 and all(
        d["test_only_repackaged_unapproved_review"] is True and
        d["original_review_research_complete"] is False
        for d in test_only_docs.values()),"UPSTREAM_FACT_APPROVAL_WAS_FORGED")
    research_transfer = bind_existing_research(batch,test_only_docs)
    handoff = handoff_hobby_research_to_authoring(worker,research_transfer)
    confirm(handoff["item_count"]==3 and not handoff["writer_can_run"] and
            not handoff["rulebooks_loaded"] and
            all(not x["research_quality_certified"] for x in handoff["jobs"]),
            "WRITER_GATE_BYPASS")
    confirm([x["original_five_fields"] for x in handoff["jobs"]]==batch["items"],
            "HANDOFF_REDECIDED_ORIGINAL_FIVE_FIELDS")

    # Existing real previously written text: DO NOT pretend this call wrote it.
    preview=verify_draft_and_make_preview(original,drafts)
    confirm(preview["article_count"]==3 and
            not preview["ready_for_wordpress_import"] and
            not preview["publish_allowed"],"FAQ_PREVIEW_GATE_BYPASS")
    confirm(all(
        article["original_five_fields"]==row
        for article,row in zip(drafts["articles"],batch["items"])),
        "ORIGINAL_ARTICLE_METADATA_REWRITTEN")
    original_html_sha256=[
        hashlib.sha256(x["html"].encode("utf-8")).hexdigest()
        for x in drafts["articles"]
    ]
    profile=produce()
    proof=profile["original_three_FAQ_preflight"]
    readiness=profile["actual_121_owner_readiness_audit"]
    confirm(proof["sample_count"]==3 and
            proof["actual_original_source_owner_receipt"]["reviewed_paragraphs"]==30 and
            proof["actual_original_source_owner_receipt"]["reviewed_source_quote_count"]==16 and
            proof["actual_original_source_owner_receipt"]["source_count"]==10,
            "REAL_OFFICIAL_SOURCE_RECEIPT_NOT_BOUND")
    confirm(proof["previous_actual_LT68_owner_evidence"]["all_current_html_hashes_match"] is True and
            proof["previous_actual_LT68_owner_evidence"]["zero_open_findings"] is True,
            "REAL_LT68_RECEIPT_NOT_BOUND")
    confirm([x["article_html_sha256"] for x in proof["rows"]]==original_html_sha256,
            "REAL_AUTHOR_ARTICLE_HTML_HASH_CHANGED")
    confirm(readiness["hard_rules"]==114 and len(readiness["rule_rows"])==121 and
            not readiness["actual_complete_Hobby_121_rule_QA_executed"],
            "FORGED_121_HARD_QA_PASS")
    binding=load(VALUES)
    confirm(binding["portals"]["hobby_depot"]["state"]=="LIVE_DRAFT_ENABLED" and
            binding["production_enabled"] is True and
            binding["mode"]=="LIVE_HOBBY_WORDPRESS_DRAFT_ONLY" and
            not binding["publish_allowed"] and
            all(binding["portals"][p]["article_types_approved"]==[]
                for p in ("hab_und_bewahr","pferdeatelier")),
            "LIVE_DRAFT_GATE_OR_OTHER_PORTAL_ISOLATION_INVALID")
    unapproved=actual_unapproved_bundle()

    # Deliberately invoke real final WordPress release with REAL inputs and
    # REAL unapproved books. It MUST block before any fake QA can matter.
    release_block=blocked(
        lambda: release(original,drafts,{},unapproved,{},""),
        "HOBBY_FORMAL_RULEBOOK_NOT_APPROVED"
    )

    # Also actually run the existing protected file writer against missing
    # production signer. Even a stale output must be destroyed, never offered.
    with tempfile.TemporaryDirectory(prefix="kmulti-hobby-real-blocked-") as td:
        target=Path(td)/FINAL_NAME
        target.write_text("STALE_OUTPUT_MUST_BE_DELETED",encoding="utf-8")
        blocker=blocked(
            lambda: finalize_from_current_file(WP_PATH,DRAFT_PATH,WP_PATH,
                      RULES/"HOBBY_FAQ.json",DRAFT_PATH,target,env={}),
            "TRUSTED_QA_PUBLIC_KEY_NOT_CONFIGURED_IN_RUNNER"
        )
        confirm(not target.exists(),"STALE_WORDPRESS_FILE_WAS_NOT_DESTROYED")

    # Do a separate all-five routing/queue rehearsal with explicitly
    # synthetic original-format identities: 4 other *real* WP orders absent.
    from test_hobby_all_five_typebooks import build_five_synthetic_orders
    from test_hobby_authoring_handoff import synthetic_research_docs
    five=build_five_synthetic_orders()
    five_route=verify_source(five,registry)
    five_worker=build_worker_handoff(five_route)
    five_common=prepare_shared_research(five["k0_intake"])
    five_sources=bind_existing_research(
        five["k0_intake"],synthetic_research_docs(five))
    five_queue=handoff_hobby_research_to_authoring(five_worker,five_sources)
    confirm([x["article_type_id"] for x in five_route["items"]]==list(EXPECTED_IDS) and
            [x["original_five_fields"]["article_type"] for x in five_queue["jobs"]]==
                list(EXPECTED_TYPES),
            "FIVE_SYNTHETIC_TYPE_HANDOFF_INCORRECT")
    confirm(not five_common["writer_can_run"] and not five_queue["writer_can_run"],
            "FIVE_SYNTHETIC_WORKERS_WRONGFULLY_RELEASED")

    return {
        "contract":"KMULTI_HOBBY_ACTUAL_THREE_FAQ_END_TO_END_DRY_RUN_V1",
        "status":"REAL_ORIGINAL_INPUT_TO_PROVEN_FINAL_RELEASE_BLOCK_AND_SYNTHETIC_5_TYPE_ROUTING",
        "generated_at_runtime_only":True,
        "original_three_wordpress_orders":3,
        "original_article_ids":[x["article_id"] for x in
                                original["word_press_order_receipt"]["items"]],
        "original_wp_five_fields_unmodified":True,
        "original_source_batch_sha256":batch["batch_sha256"],
        "three_actual_original_article_body_sha256":original_html_sha256,
        "real_stages":[
            {"stage":"WORDPRESS_ORIGINAL_MINI_INPUT","status":"ORIGINAL_ACCEPTED"},
            {"stage":"ONE_KMULTI_PORTAL_AND_ARTICLE_TYPE_ROUTER",
             "status":"ORIGINAL_THREE_FAQ_IDENTITIES_VERIFIED"},
            {"stage":"ONE_COMMON_RESEARCH_ORDER","status":"ORIGINAL_METADATA_INTACT_WAITING_OWNER"},
            {"stage":"RESEARCH_HANDOFF_TO_WRITER",
             "status":"SOURCE_QUOTE_TEST_ONLY_REPACKAGING_OWNER_QA_OPEN"},
            {"stage":"HOBBY_WRITER",
             "status":"EXISTING_DRAFTS_REUSED_NOT_NEWLY_AUTHORED_WRITER_GATE_CLOSED"},
            {"stage":"ORIGINAL_3_FAQ_STRUCTURAL_PREVIEW",
             "status":"PREVIEW_ONLY_NOT_WORDPRESS_IMPORT"},
            {"stage":"REUSED_REAL_10_OFFICIAL_SOURCES",
             "status":"30_PARAGRAPHS_16_MATCHED_EXCERPTS_NO_SEMANTIC_APPROVAL"},
            {"stage":"REUSED_REAL_LANGUAGETOOL_6_8",
             "status":"3_OF_3_EXACT_ORIGINAL_HTML_PASS_ZERO_FINDINGS"},
            {"stage":"ONE_121_RULE_OWNER_REGISTRY",
             "status":"121_IDS_PRESENT_114_HARD_OWNER_QA_NOT_COMPLETED"},
            {"stage":"EXISTING_SIGNED_FINAL_RELEASE",
             "status":"REAL_UNAPPROVED_HOBBY_RULEBOOK_BLOCKED"},
            {"stage":"EXISTING_SAFE_WORDPRESS_ONE_FILE_DELIVERY",
             "status":"MISSING_TRUSTED_SIGNER_BLOCKED_STALE_FILE_DELETED"},
        ],
        "actual_source_audit_reference":proof["actual_original_source_owner_receipt"]["original_real_github_run"],
        "actual_source_count":10,
        "actual_source_excerpt_count":16,
        "actual_reviewed_paragraph_count":30,
        "actual_independent_language_proof_reference":
            proof["previous_actual_LT68_owner_evidence"]["actual_source_run"],
        "actual_LT68_passed_count":3,
        "actual_121_rule_catalog_count":121,
        "actual_114_hard_owner_QA_all_passed":False,
        "inherited_general_rule_deviations":readiness["inherited_general_formal_deviation_rule_ids"],
        "missing_research_owner_semantic_approval":True,
        "missing_final_author_121_QA_and_signer":True,
        "actual_release_rejection":release_block,
        "safe_writer_rejection":blocker,
        "stale_prior_import_destroyed":True,
        "other_four_types_are_synthetic_original_format_ONLY":True,
        "five_original_type_ids_technically_routed":list(EXPECTED_IDS),
        "actual_wordpress_import_created":False,
        "publish_allowed":False,
        "K0_legacy_writer_called":False,
        "word_press_plugin_changed":False,
    }

def simulated_happy_path_transport_ONLY(draft_path=DRAFT_PATH):
    """Ephemeral fake-signature happy path tests the final bytes, NOT actual QA.

    The temporary 'approved' book, paper 121 PASS and signing key are
    fabricated *inside this method*. No signer public/private bytes, proof
    or positive WordPress output survive the temporary directory.
    """
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from cryptography.hazmat.primitives import serialization

    original=load(WP_PATH)
    draft=load(draft_path)
    pretend=hypothetical_bundle(original)
    pretend["books"]={"FAQ":pretend["books"]["FAQ"]}
    confirm(pretend["SYNTHETIC_NOT_APPROVED"] is True,"NOT_TEST_BOOK")
    evidence=hypothetical_evidence(original,draft,pretend)
    confirm(evidence["SYNTHETIC_NOT_ACTUAL_QA"] is True,"NOT_TEST_QA")
    # Only for a throwaway test: the seven ORIGINAL post-WordPress owners
    # are NOT stamped PASS before the real WordPress import exists.
    catalog=load(CATALOG)
    after_import={r["id"] for r in catalog["rules"] if
                  r["owner"]=="wordpress_verify_adapter" or
                  r["check_stage"]=="WORDPRESS_VERIFY"} | {
                     "endstempel.signature","integrity.internal_marker_bound"}
    confirm(len(after_import)==7,"ORIGINAL_SEVEN_POST_WORDPRESS_RULES_CHANGED")
    for row in evidence["items"]:
        row["rules"]["status"]="READY_FOR_WORDPRESS_DRAFT_VERIFY"
        for result in row["rules"]["results"]:
            if result["rule_id"] in after_import:
                result["status"]="NOT_EXECUTED"
    key=Ed25519PrivateKey.generate()
    pub=key.public_key().public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw).hex()
    payload=quality_payload(original,draft,evidence,pretend)
    certificate={
        "contract":CERT_CONTRACT,
        "signed_payload_sha256":hashlib.sha256(canonical(payload)).hexdigest(),
        "signature_base64":base64.b64encode(
            key.sign(canonical(payload))).decode("ascii"),
    }
    # Test the EXACT existing final WordPress writer, not a recreated mapper.
    with tempfile.TemporaryDirectory(prefix="kmulti-FAKE-SIGNED-NEVER-PUBLISH-") as td:
        directory=Path(td)
        inputs=[]
        for i,obj in enumerate((original,draft,evidence,pretend,certificate)):
            path=directory/("input-%d.json"%i)
            path.write_text(json.dumps(obj,ensure_ascii=False),encoding="utf-8")
            inputs.append(path)
        target=directory/FINAL_NAME
        delivered=finalize_from_current_file(*inputs,target,
                                             env={TRUST_ENV:pub})
        serialized=load(target)
        confirm(delivered["status"]=="PRE_WORDPRESS_QUALITY_CHECKED_FILE_POST_IMPORT_VERIFY_PENDING" and
                serialized["publish_allowed"] is False and
                len(serialized["articles"])==3,
                "EXISTING_SAFE_DELIVERY_SIMULATED_BYTES_FAILURE")
        for row,source,author in zip(serialized["articles"],
                                     original["k0_intake"]["items"],
                                     draft["articles"]):
            confirm(all(row[k]==source[k] for k in FIVE),
                    "SIMULATED_OUTPUT_CHANGED_ORIGINAL_WORDPRESS_METADATA")
            confirm(row["article_id"]==author["article_id"] and
                    row["body"]==author["html"],
                    "SIMULATED_OUTPUT_CHANGED_ORIGINAL_HTML")
        result={
            "status":"SIMULATED_E2E_FINAL_TRANSPORT_SUCCEEDED_TEST_DATA_ONLY",
            "disclaimer":"ARTIFICIAL_121_PASS_ARTIFICIAL_FACT_APPROVAL_ARTIFICIAL_AUTHOR_APPROVAL_ARTIFICIAL_SIGNING_KEY",
            "fake_rulebook":True,"fake_QA_evidence":True,
            "original_seven_checks_deferred_not_falsely_passed":True,
            "fake_trusted_signing_key_ephemeral":True,
            "original_3_FAQ_HTML_and_five_fields_equal":True,
            "existing_safe_writer_used":True,
            "draft_wordpress_article_count_in_temp":3,
            "import_contract":serialized["contract"],
            "test_output_bytes_sha256":delivered["sha256"],
            "temporary_output_is_deleted_after_simulation":True,
            "real_wordpress_import_created":False,
            "publish_allowed":False,
        }
    confirm(not target.exists() and not directory.exists(),
            "FAKE_SIGNED_TEMPORARY_WORDPRESS_ARTIFACT_ESCAPED")
    return result

class OriginalThreeHobbyFullChainSimulation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.real=run_real_hobby_three_chain_simulation()
        cls.hypothetical=simulated_happy_path_transport_ONLY()

    def test_01_real_original_three_faq_handoff(self):
        self.assertEqual(self.real["original_three_wordpress_orders"],3)
        self.assertTrue(self.real["original_wp_five_fields_unmodified"])
        self.assertEqual(len(self.real["original_article_ids"]),3)

    def test_02_research_sources_reused_not_falsely_approved(self):
        self.assertEqual(self.real["actual_source_count"],10)
        self.assertEqual(self.real["actual_source_excerpt_count"],16)
        self.assertEqual(self.real["actual_reviewed_paragraph_count"],30)
        self.assertTrue(self.real["missing_research_owner_semantic_approval"])

    def test_03_real_language_proof_bound_to_exact_three_html(self):
        self.assertEqual(self.real["actual_LT68_passed_count"],3)
        self.assertEqual(len(self.real["three_actual_original_article_body_sha256"]),3)

    def test_04_full_121_and_114_hard_is_not_claimed(self):
        self.assertEqual(self.real["actual_121_rule_catalog_count"],121)
        self.assertFalse(self.real["actual_114_hard_owner_QA_all_passed"])
        self.assertEqual(len(self.real["inherited_general_rule_deviations"]),5)

    def test_05_actual_release_rulebook_not_approved(self):
        self.assertIn("HOBBY_FORMAL_RULEBOOK_NOT_APPROVED",
                      self.real["actual_release_rejection"])
        self.assertFalse(self.real["actual_wordpress_import_created"])

    def test_06_missing_signer_clears_stale_wordpress_json(self):
        self.assertIn("TRUSTED_QA_PUBLIC_KEY_NOT_CONFIGURED",
                      self.real["safe_writer_rejection"])
        self.assertTrue(self.real["stale_prior_import_destroyed"])

    def test_07_other_four_types_are_only_synthetic_entries(self):
        self.assertTrue(self.real["other_four_types_are_synthetic_original_format_ONLY"])
        self.assertEqual(self.real["five_original_type_ids_technically_routed"],
                         list(EXPECTED_IDS))

    def test_08_simulated_signer_only_tests_bytes_not_quality(self):
        self.assertTrue(self.hypothetical["fake_rulebook"])
        self.assertTrue(self.hypothetical["fake_QA_evidence"])
        self.assertTrue(self.hypothetical["fake_trusted_signing_key_ephemeral"])
        self.assertTrue(self.hypothetical["original_3_FAQ_HTML_and_five_fields_equal"])
        self.assertTrue(self.hypothetical["original_seven_checks_deferred_not_falsely_passed"])
        self.assertFalse(self.hypothetical["real_wordpress_import_created"])

    def test_09_original_k0_never_called(self):
        self.assertFalse(self.real["K0_legacy_writer_called"])
        self.assertFalse(self.real["word_press_plugin_changed"])
        self.assertFalse(self.real["publish_allowed"])

    def test_10_no_test_only_success_leaks_as_an_approved_result(self):
        self.assertEqual(self.hypothetical["status"],
                         "SIMULATED_E2E_FINAL_TRANSPORT_SUCCEEDED_TEST_DATA_ONLY")
        self.assertTrue(self.hypothetical["temporary_output_is_deleted_after_simulation"])
        self.assertFalse(self.real["actual_wordpress_import_created"])


def simulate_current_three_original_batch():
    """Current three REAL manuscripts end-to-end, without spoofing real QA."""
    original=load(WP_PATH)
    draft=load(CURRENT_DRAFT_PATH)
    source=load(CURRENT_SOURCE_PATH)
    book=load(CURRENT_BOOK_PATH)
    prior=load(CURRENT_REVIEW_PATH)
    reviewed=load(CURRENT_PARAGRAPHS_PATH)
    catalog=load(CATALOG)
    registry=load_registry(PORTAL/"KMULTI_PORTAL_REGISTRY.json")
    route=verify_source(original,registry)
    handoff=build_worker_handoff(route)
    common=prepare_shared_research(original["k0_intake"])
    confirm(original["k0_intake"]["batch_sha256"]==CURRENT_BATCH==
            draft["source_batch_sha256"]==source["source_batch_sha256"]==
            common["source_batch_sha256"]==handoff["source_batch_sha256"],
            "CURRENT_BATCH_NOT_ONE_ORIGINAL_WORDPRESS_ORDER")
    confirm(route["portal_id"]=="hobby_depot" and
            [x["article_type_id"] for x in route["items"]]==["HOBBY_FAQ"]*3,
            "CURRENT_HOBBY_TYPE_ROUTING_FAILED")
    confirm(len(draft["articles"])==len(source["items"])==
            len(reviewed["articles"])==3,
            "CURRENT_AUTHOR_SOURCE_ITEMS_NOT_THREE")
    original_bytes=CURRENT_DRAFT_PATH.read_bytes()
    original_git_blob=hashlib.sha1(
        b"blob "+str(len(original_bytes)).encode("ascii")+b"\0"+original_bytes
    ).hexdigest()
    confirm(source["original_author_manuscript_blob_sha"]==original_git_blob,
            "CURRENT_SOURCE_OWNER_ON_DIFFERENT_MANUSCRIPT")
    confirm(book["status"]=="KMULTI_HOBBY_RULEBOOKS_APPROVED_AND_VERIFIED" and
            book["contract"]==FIVE_TYPE_APPROVED_BUNDLE and
            book["shared_catalog_sha256"]==sha(catalog) and
            set(book["books"])=={"FAQ"},
            "CURRENT_ORIGINAL_APPROVED_BOOK_CHANGED")
    confirm(len(catalog["rules"])==121 and
            sum(x["classification"]=="HARD" for x in catalog["rules"])==114,
            "CURRENT_CATALOG_121_OR_114_CHANGED")
    current_hashes=[]
    for article,src,annot,original_row,signed_row in zip(
            draft["articles"],source["items"],reviewed["articles"],
            original["k0_intake"]["items"],
            original["word_press_order_receipt"]["items"]):
        actual=hashlib.sha256(article["html"].encode("utf-8")).hexdigest()
        current_hashes.append(actual)
        ps=re.findall(r"<p(?:\s[^>]*)?>(.*?)</p>",
                      article["html"],re.I|re.S)
        confirm(src["html_sha256"]==actual and
                article["original_five_fields"]==original_row and
                article["article_id"]==src["article_id"]==
                    annot["article_id"]==signed_row["article_id"] and
                len(ps)==len(annot["paragraphs"])==17,
                "CURRENT_MANUSCRIPT_METADATA_OR_SOURCE_CHANGED")
        for p,note in zip(ps,annot["paragraphs"]):
            text=" ".join(re.sub("<[^>]*>","",p).split())
            confirm(note["article_quote"] in text,
                    "CURRENT_SOURCE_OWNER_QUOTE_NO_LONGER_MATCHES")
        confirm(src["fact_trace_binding_count"]==
                len(src["fact_trace_bindings_pre_full_HARD_QA"]) and
                src["fact_trace_binding_count"]>=4,
                "CURRENT_REAL_FACT_TRACE_COUNT_CHANGED")
    # Original verified facts remain exactly sixteen. Added citation markers
    # are bound to those facts and may increase during an ORIGINAL repair.
    current_trace_total=sum(x["fact_trace_binding_count"] for x in source["items"])
    html_trace_total=sum(len(re.findall(
        r'<span\b[^>]*\bppm-source-trace\b[^>]*>', a["html"], re.I))
        for a in draft["articles"])
    confirm(current_trace_total==html_trace_total and current_trace_total>=16 and
            source["original_verified_source_facts_reused"]==16 and
            source["reviewed_paragraph_count"]==51 and
            source["original_official_or_club_source_capture_count"]==10 and
            source["original_source_http_requests_this_review"]==0,
            "CURRENT_REAL_RESEARCH_OWNER_FACT_COUNT_DRIFT")
    evidence=prior.get("original_full_GitHub_run") or {}
    # The prior review belongs to an OLDER author revision. The previous
    # simulation incorrectly required its HTML hashes to equal the current
    # manuscript hashes and consequently broke whenever the REAL original
    # repair loop made progress. A stale LT receipt MUST NOT be reused.
    # The production intake separately reruns real LT68 on each changed
    # author file; this test never impersonates a LanguageTool run.
    prior_lt_is_stale=(evidence.get("exact_html_sha256")!=current_hashes)
    confirm(evidence.get("original_language_owner")=="PASS" and
            evidence.get("language_reused_from_old_html") is False and
            evidence.get("full_121_QA_executed") is False and
            evidence.get("wordPress_import_created") is False and
            isinstance(evidence.get("exact_html_sha256"),list) and
            len(evidence["exact_html_sha256"])==len(current_hashes),
            "ORIGINAL_PRIOR_REAL_LT68_PROOF_CONTRACT_CHANGED")
    # CURRENT owner receipt is approved for 107 original pre-WordPress
    # checks. Seven further WordPress stage checks are explicitly pending.
    confirm(CURRENT_QA_PATH.is_file(),"CURRENT_GENUINE_QA_OWNER_RECEIPT_MISSING")
    real_qa=load(CURRENT_QA_PATH)
    confirm(real_qa.get('status')=='ORIGINAL_KMULTI_PRE_WORDPRESS_QA_APPROVED' and
            real_qa.get('all_107_pre_wordpress_hard_pass') is True and
            len(real_qa.get('items') or [])==3 and
            all(item.get('authoring_approved') is True and
                item.get('actual_checks_executed_here')==107 and
                item.get('failed_rule_ids')==[] and
                len(item.get('pending_hard_rule_ids') or [])==7 and
                item.get('rules',{}).get('status')==
                    'READY_FOR_WORDPRESS_DRAFT_VERIFY'
                for item in real_qa['items']),
            "CURRENT_GENUINE_121_OWNER_RECEIPT_NOT_PRE_WORDPRESS_APPROVED")
    # The historical owner receipt reported PASS before semantic category
    # review was required. It must not be silently upgraded to real approval.
    old_link_gate=blocked(lambda: quality_payload(original,draft,real_qa,book),
        "ORIGINAL_LINK_TEXT_RULE_RECEIPT_STALE_RETURN_TO_ORIGINAL_QA")
    # TEST ONLY: isolate the category guard behind the already known stale
    # historical link proof. Never change the actual archived receipt.
    from kmulti_hobby_bridge import LINK_TEXT_RULE_REVISION
    isolated=copy.deepcopy(real_qa)
    for item in isolated['items']:
        link=next(r for r in item['rules']['results'] if r['rule_id']=='links.bound_pairs_exact')
        link.setdefault('evidence',{})['link_text_rule_revision']=LINK_TEXT_RULE_REVISION
    old_category_gate=blocked(lambda: quality_payload(original,draft,isolated,book),
        "ORIGINAL_CATEGORY_CONTENT_REVIEW_MISSING_OR_NOT_BOUND_RETURN_TO_CATEGORY")
    # Negative test: withhold real QA deliberately; final owner must fail closed.
    gate=blocked(lambda: quality_payload(original,draft,{},book),
                 "FULL_QA_EVIDENCE_ABSENT")
    with tempfile.TemporaryDirectory(prefix="kmulti-real-current-negative-") as td:
        target=Path(td)/FINAL_NAME
        target.write_text("OLD_STALE_WORDPRESS_IMPORT",encoding="utf-8")
        stale=blocked(lambda: finalize_from_current_file(
            WP_PATH,CURRENT_DRAFT_PATH,Path(td)/"missing-quality.json",
            CURRENT_BOOK_PATH,Path(td)/"missing-certificate.json",
            target,env={}),
            "KMULTI_FINAL_OWNER_INPUTS_MISSING:FULL_QA_EVIDENCE")
        confirm(not target.exists(),
                "CURRENT_MISSING_QA_LEFT_STALE_IMPORT_FILE")
    # The EXISTING final delivery is then run with explicit FAKE QA,
    # inside the established ephemeral simulation, never a real release.
    fake=simulated_happy_path_transport_ONLY(CURRENT_DRAFT_PATH)
    confirm(fake["fake_QA_evidence"] is True and
            fake["temporary_output_is_deleted_after_simulation"] is True and
            fake["draft_wordpress_article_count_in_temp"]==3 and
            fake["original_3_FAQ_HTML_and_five_fields_equal"] is True,
            "CURRENT_THREE_REAL_HTML_NOT_TRANSFERRED_BY_EXISTING_SIMULATOR")
    return {
        "status":"CURRENT_REAL_3_ARTICLE_CHAIN_AND_FAKE_ONLY_OUTPUT_SIMULATION_COMPLETE",
        "exact_real_original_articles":3,
        "current_real_author_file_git_blob_sha":original_git_blob,
        "current_real_article_html_sha256":current_hashes,
        "current_research_source_count":10,
        "current_fact_source_trace_count":current_trace_total,
        "current_source_review_paragraphs":51,
        "current_original_wordpress_five_fields_preserved":True,
        "current_real_previous_LT68_run":evidence.get("url"),
        "prior_LT68_receipt_stale_for_repaired_manuscripts":prior_lt_is_stale,
        "old_LT68_PASS_never_reused_for_changed_HTML":True,
        "LT68_rerun_in_this_simulation":False,
        "real_121_rule_ids":121,
        "real_pre_wordpress_107_hard_pass":False,
        "historical_107_reported_pass":True,
        "historical_missing_link_review_blocks":old_link_gate,
        "historical_missing_category_review_blocks":old_category_gate,
        "real_full_114_hard_done":False,
        "real_pending_post_wordpress_rules":7,
        "real_production_release_block":gate,
        "original_safe_output_missing_QA_and_stale_deleted":stale,
        "current_existing_onefile_positive_transport_SIMULATED_ONLY":fake,
        "current_positive_test_wordpress_file_deleted":True,
        "real_import_file_created":False,
        "published":False,
    }

def main():
    import argparse
    ap=argparse.ArgumentParser()
    ap.add_argument("--report",required=True)
    p=ap.parse_args()
    out=Path(p.report)
    confirm(out.name=="KMULTI_HOBBY_FULL_CHAIN_SIMULATION_NOT_IMPORT.json",
            "SIMULATION_REPORT_MUST_NOT_RESEMBLE_WORDPRESS_IMPORT")
    # Execute ONE complete simulation via unittest; write the report from
    # the same results, not a second research/writer/release execution.
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(
        OriginalThreeHobbyFullChainSimulation)
    result=unittest.TextTestRunner(verbosity=2).run(suite)
    confirm(result.wasSuccessful() and result.testsRun==10,
            "TEN_END_TO_END_INTEGRATION_TESTS_REQUIRED")
    actual=OriginalThreeHobbyFullChainSimulation.real
    fake=OriginalThreeHobbyFullChainSimulation.hypothetical
    current=simulate_current_three_original_batch()
    report={
        "contract":"KMULTI_HOBBY_FULL_CHAIN_SIMULATION_EVIDENCE_NOT_IMPORT_V1",
        "status":"CURRENT_REAL_THREE_FAQ_HISTORICAL_QA_CATEGORY_REVIEW_REQUIRED",
        "real_original_path":actual,
        "synthetic_positive_transport_test":fake,
        "current_three_real_wordpress_articles_full_chain_simulation":current,
        "current_real_quality_gate_not_paper_overridden":True,
        "current_positive_wordpress_transport_simulated_not_published":True,
        "real_approved_article_count_pre_wordpress":0,
        "real_remaining_post_wordpress_rules_per_article":7,
        "real_wordpress_output_file":None,
        "safe_to_publish":False,
        "no_plugin_installation":True,
    }
    out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",
                   encoding="utf-8")
    print(json.dumps({
        "status":report["status"],
        "real_Faq":3,
        "original_sources":10,
        "matched_quotes":16,
        "existing_LT68_passed":3,
        "107_real_pre_wordpress_QA_owner_passed":False,
        "7_real_post_wordpress_checks_pending":True,
        "actual_WordPress_import_created":False,
        "fake_signed_positive_in_temporary_directory_deleted":True,
        "current_real_three_articles_tested":current["exact_real_original_articles"],
        "current_simulation_used_exact_51_paragraph_16_source_binding":True,
        "current_real_quality_blocked":not current["real_full_114_hard_done"],
        "current_real_pre_wordpress_quality_approved":
            current["real_pre_wordpress_107_hard_pass"],
        "current_simulated_positive_onefile_output_tested":True,
        "current_real_import_created":False,
        "report":str(out)
    },ensure_ascii=False))

if __name__=="__main__":
    main()
