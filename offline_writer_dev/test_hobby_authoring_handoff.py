"""Existing 5-type Hobby workers + existing research handoff -> pending author queue.

No research performed, no rulebooks loaded, no text generated, no release.
Test research documents are EXPLICITLY SYNTHETIC and do not prove facts.
"""
import copy
import json
import sys
import unittest
from pathlib import Path

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
sys.path.insert(0,str(HERE/"portal_auto"))
from kmulti_authoring_station import handoff_hobby_research_to_authoring, AuthoringBlocked
from kmulti_existing_research_handoff import bind_existing_research
from kmulti_portal_entry import verify_source,build_worker_handoff,load_registry
from test_hobby_all_five_typebooks import build_five_synthetic_orders, TYPES, IDS

REG=load_registry(HERE/"portal_auto/KMULTI_PORTAL_REGISTRY.json")
EXISTING=json.loads((HERE/"portal_auto/fixtures/original_wordpress_hobby_3.json").read_text())


def synthetic_research_docs(package):
    """Only a shape/identity fixture, NEVER genuine source research or approval."""
    return {
        row["plan_slot"]:{
            "contract":"K10_REAL_RESEARCH_V1",
            "article_id":row["plan_slot"],
            "topic":"SYNTHETIC_RESEARCH_NOT_APPROVED",
            "sources":[],
            "claims":[],
            "publish_allowed":False,
        }
        for row in package["k0_intake"]["items"]
    }


def old_owner_receipts(package):
    worker=build_worker_handoff(verify_source(package,REG))
    shared=bind_existing_research(package["k0_intake"],synthetic_research_docs(package))
    return worker,shared


def build_existing_review_documents_for_TEST_ONLY():
    """Repackage EXISTING real-source review as a test-only K10-shaped transport.

    The real earlier review has no research signoff. These envelopes are NOT
    genuine approved K10 receipts, and this test MUST NEVER unlock writing.
    No claim/quote/source is newly judged here.
    """
    review=json.loads((HERE/"hobby_trial/HOBBY_3_FACT_REVIEW_20261121.json").read_text())
    authored=json.loads((HERE/"hobby_trial/fixtures/kmulti_hobby_3_authored_faq.json").read_text())
    if review["research_complete"] is not False or len(review["articles"])!=3:
        raise ValueError("ORIGINAL_FACT_REVIEW_IS_NOT_THE_EXPECTED_UNAPPROVED_SOURCE")
    docs={}
    for pos,(source_row,proof,draft) in enumerate(zip(
            EXISTING["k0_intake"]["items"],review["articles"],authored["articles"])):
        expected_article=EXISTING["word_press_order_receipt"]["items"][pos]["article_id"]
        if (proof["article_id"]!=expected_article or
                draft["article_id"]!=expected_article or
                draft["original_five_fields"]!=source_row):
            raise ValueError("EXISTING_REVIEW_ARTICLE_IDENTITY_MISMATCH")
        quoted=[p for p in proof["paragraphs"] if p["kind"]=="SOURCE_CONTEXT_REVIEWED"]
        docs[source_row["plan_slot"]]={
            "contract":"K10_REAL_RESEARCH_V1",
            "article_id":source_row["plan_slot"],
            "topic":source_row["target_keyword"],
            "sources":[{"source_id":"S"+str(i+1),"url":url} for i,url in enumerate(draft["sources"])],
            "claims":[{
                "fact_id":"REVIEW_QUOTE_"+str(p["paragraph_number"]),
                "statement":p["article_quote"],
                "source_url":p["source_url"],
                "evidence_text":p["source_excerpt"],
                "review_note":p["review_note"],
            } for p in quoted],
            "test_only_repackaged_unapproved_review":True,
            "original_review_research_complete":False,
            "real_source_audit_reference":"https://github.com/hallo-netizen/k0-multiportal/actions/runs/44889232903",
            "publish_allowed":False,
        }
    return docs



class FiveTypeHobbyAuthorQueue(unittest.TestCase):
    def setUp(self):
        self.package=build_five_synthetic_orders()
        self.worker,self.source=old_owner_receipts(self.package)

    def test_01_all_five_exact_existing_types_join_in_order(self):
        result=handoff_hobby_research_to_authoring(self.worker,self.source)
        self.assertEqual(result["item_count"],5)
        self.assertEqual([x["rulebook_id_after_research"] for x in result["jobs"]],list(IDS))
        self.assertEqual([x["original_five_fields"]["article_type"] for x in result["jobs"]],list(TYPES))
        self.assertTrue(result["rulebook_sources_attached_only"])
        self.assertEqual(len(result["existing_shared_hobby_rulebook_source_once"]["shared_rules"]),12)
        self.assertEqual([job["existing_type_rulebook_source"]["wordpress_article_type"]
                          for job in result["jobs"]],list(TYPES))
        self.assertEqual([job["existing_type_rulebook_source"]["hobby_rulebook_id"]
                          for job in result["jobs"]],list(IDS))

    def test_02_original_three_FAQ_identity_unchanged(self):
        worker,source=old_owner_receipts(EXISTING)
        result=handoff_hobby_research_to_authoring(worker,source)
        self.assertEqual(result["item_count"],3)
        self.assertEqual([x["article_id"] for x in result["jobs"]],
                         [x["article_id"] for x in worker["workers"]])
        self.assertEqual([x["original_five_fields"] for x in result["jobs"]],
                         EXISTING["k0_intake"]["items"])

    def test_03_research_source_owner_does_not_make_second_decisions(self):
        result=handoff_hobby_research_to_authoring(self.worker,self.source)
        self.assertFalse(result["source_quality_decided_again"])
        self.assertFalse(result["article_type_decided_again"])
        self.assertFalse(result["writer_can_run"])
        self.assertFalse(result["legacy_k0_called"])

    def test_04_never_prematurely_load_hobby_draft_books(self):
        result=handoff_hobby_research_to_authoring(self.worker,self.source)
        self.assertFalse(result["rulebooks_loaded"])
        self.assertTrue(result["rulebook_sources_attached_only"])
        self.assertTrue(all(x["rulebook_source_attached_only"]
                            and x["existing_type_rulebook_source"]["status"]
                                  == "HOBBY_EDITORIAL_DRAFT_COMPLETE_NOT_ACTIVATED"
                            for x in result["jobs"]))
        self.assertTrue(all(not x["rulebooks_loaded"] and
                            not x["research_quality_certified"] and
                            not x["writer_can_run"] and not x["publish_allowed"]
                            for x in result["jobs"]))

    def test_05_research_owner_document_is_not_changed_or_rejudged(self):
        before=copy.deepcopy((self.worker,self.source))
        result=handoff_hobby_research_to_authoring(self.worker,self.source)
        self.assertEqual(before,(self.worker,self.source))
        self.assertEqual(result["jobs"][0]["research_document_digest"],
                         self.source["items"][0]["research_document_digest"])
        self.assertNotIn("sources",json.dumps(result["jobs"]))

    def test_06_source_batch_change_blocked(self):
        altered=copy.deepcopy(self.source)
        altered["source_batch_sha256"]="0"*64
        with self.assertRaisesRegex(AuthoringBlocked,"HOBBY_SOURCE_BATCH_CHANGED"):
            handoff_hobby_research_to_authoring(self.worker,altered)

    def test_07_research_status_claiming_approval_blocked(self):
        altered=copy.deepcopy(self.source)
        altered["status"]="RESEARCH_COMPLETE_VERIFIED_BY_USER"
        with self.assertRaisesRegex(AuthoringBlocked,"HOBBY_EXISTING_SHARED_RESEARCH_RECEIPT_REQUIRED"):
            handoff_hobby_research_to_authoring(self.worker,altered)

    def test_08_research_untrusted_quality_decision_blocked(self):
        altered=copy.deepcopy(self.source)
        altered["new_source_quality_decision"]=True
        with self.assertRaisesRegex(AuthoringBlocked,"HOBBY_RESEARCH_OR_WRITER_PREMATURE_APPROVAL"):
            handoff_hobby_research_to_authoring(self.worker,altered)

    def test_09_wrong_portal_worker_blocked(self):
        altered=copy.deepcopy(self.worker)
        altered["portal_id"]="hab_und_bewahr"
        with self.assertRaisesRegex(AuthoringBlocked,"HOBBY_ORIGINAL_WORKER_HANDOFF_REQUIRED"):
            handoff_hobby_research_to_authoring(altered,self.source)

    def test_10_changed_original_article_type_blocked(self):
        altered=copy.deepcopy(self.source)
        altered["items"][0]["original_five_fields"]["article_type"]="FAQ"
        with self.assertRaisesRegex(AuthoringBlocked,"HOBBY_FROZEN_FIVE_FIELD_IDENTITY_MISMATCH"):
            handoff_hobby_research_to_authoring(self.worker,altered)

    def test_11_swapped_research_rows_blocked(self):
        altered=copy.deepcopy(self.source)
        altered["items"][0],altered["items"][1]=altered["items"][1],altered["items"][0]
        with self.assertRaisesRegex(AuthoringBlocked,"HOBBY_FROZEN_FIVE_FIELD_IDENTITY_MISMATCH"):
            handoff_hobby_research_to_authoring(self.worker,altered)

    def test_12_missing_research_row_blocked(self):
        altered=copy.deepcopy(self.source)
        altered["items"].pop()
        with self.assertRaisesRegex(AuthoringBlocked,"HOBBY_RESEARCH_WORKER_COUNT_MISMATCH"):
            handoff_hobby_research_to_authoring(self.worker,altered)

    def test_13_forged_rulebook_path_blocked(self):
        altered=copy.deepcopy(self.worker)
        altered["workers"][2]["portal_rulebook_file_after_research"]="../../pferdeatelier.json"
        with self.assertRaisesRegex(AuthoringBlocked,"HOBBY_ORIGINAL_RULEBOOK_PATH_MISMATCH"):
            handoff_hobby_research_to_authoring(altered,self.source)

    def test_14_manually_opened_writer_gate_blocked(self):
        altered=copy.deepcopy(self.worker)
        altered["workers"][0]["writer_allowed"]=True
        with self.assertRaisesRegex(AuthoringBlocked,"HOBBY_EDITORIAL_GATE_BYPASS"):
            handoff_hobby_research_to_authoring(altered,self.source)

    def test_15_missing_shared_hobby_book_blocked(self):
        altered=copy.deepcopy(self.worker)
        altered["workers"][0].pop("shared_hobby_rules_file_after_research")
        with self.assertRaisesRegex(AuthoringBlocked,"HOBBY_ORIGINAL_RULEBOOK_PATH_MISMATCH"):
            handoff_hobby_research_to_authoring(altered,self.source)

    def test_16_duplicate_slots_blocked_by_existing_research_owner(self):
        p=copy.deepcopy(self.package)
        p["k0_intake"]["items"][1]["plan_slot"]=p["k0_intake"]["items"][0]["plan_slot"]
        from kmulti_portal_entry import stable_sha
        b=p["k0_intake"]
        b["batch_sha256"]=stable_sha({k:v for k,v in b.items() if k!="batch_sha256"})
        with self.assertRaises(ValueError):
            bind_existing_research(b,synthetic_research_docs(p))


    def test_17_original_real_three_FAQ_source_review_documents_reach_author_queue(self):
        """16 real excerpts/10 sources are transported but NOT declared QA PASS."""
        worker=build_worker_handoff(verify_source(EXISTING,REG))
        docs=build_existing_review_documents_for_TEST_ONLY()
        shared=bind_existing_research(EXISTING["k0_intake"],docs)
        queued=handoff_hobby_research_to_authoring(worker,shared)
        self.assertEqual(queued["item_count"],3)
        self.assertEqual(sum(len(d["claims"]) for d in docs.values()),16)
        self.assertEqual(len({s["url"] for d in docs.values() for s in d["sources"]}),10)
        self.assertEqual([j["rulebook_id_after_research"] for j in queued["jobs"]],
                         ["HOBBY_FAQ"]*3)
        self.assertTrue(all(j["original_five_fields"]==EXISTING["k0_intake"]["items"][i]
                            for i,j in enumerate(queued["jobs"])))
        self.assertFalse(queued["writer_can_run"])
        self.assertFalse(queued["rulebooks_loaded"])

    def test_18_repackaged_original_review_never_authorizes_writing(self):
        docs=build_existing_review_documents_for_TEST_ONLY()
        self.assertTrue(all(d["test_only_repackaged_unapproved_review"] and
                            d["original_review_research_complete"] is False and
                            d["publish_allowed"] is False
                            for d in docs.values()))
        worker=build_worker_handoff(verify_source(EXISTING,REG))
        receipt=bind_existing_research(EXISTING["k0_intake"],docs)
        queued=handoff_hobby_research_to_authoring(worker,receipt)
        self.assertEqual(queued["status"],
                         "RESEARCH_DOCUMENTS_RECEIVED_WAITING_OWNER_FACT_QA_AND_RULEBOOK_APPROVAL")
        self.assertTrue(all(not x["research_quality_certified"] and not x["writer_can_run"]
                            for x in queued["jobs"]))


if __name__=="__main__":
    unittest.main(verbosity=2)
