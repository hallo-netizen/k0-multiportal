"""Actual K-Multi five-type original routing to five independent Hobby books.

This tests ORIGINAL verify_source / build_worker_handoff. Every type except
existing FAQ is a deliberately SYNTHETIC original-format order. Not a new
article writer, research approval, nor WordPress production run.
"""
import copy
import hashlib
import json
import re
import unittest
from pathlib import Path

from kmulti_portal_entry import (
    verify_source, build_worker_handoff, load_registry, stable_sha, EntryBlocked,
    HOBBY_RULEBOOK_DIRECTORY, HOBBY_SHARED_RULES_PATH,
)

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]
REG = load_registry(ROOT / "KMULTI_PORTAL_REGISTRY.json")
SOURCE = json.loads((ROOT / "fixtures" / "original_wordpress_hobby_3.json").read_text())
TYPES = ("Beratung", "FAQ", "Pflege", "Vergleich", "Anleitung")
IDS = ("HOBBY_RATGEBER_WISSEN", "HOBBY_FAQ", "HOBBY_PFLEGE",
       "HOBBY_VERGLEICH", "HOBBY_ANLEITUNG")
RULE_DIR = REPO / HOBBY_RULEBOOK_DIRECTORY

# Reuse the EXISTING portal-neutral research station; never add a second one.
import sys
sys.path.insert(0,str(REPO / 'offline_writer_dev'))
from kmulti_common_research_entry import prepare_shared_research, document_shared_source_evidence, CommonResearchBlocked
from kmulti_shared_research_evidence import ResearchBlocked


def build_five_synthetic_orders():
    """5 synthetic records with valid ORIGINAL identity+metadata receipt structure."""
    original = copy.deepcopy(SOURCE)
    batch = original["k0_intake"]
    receipt = original["word_press_order_receipt"]
    rows = []
    linked = []
    for i, kind in enumerate(TYPES):
        # Synthetic identities must never be confused with real WP orders.
        aid = "article:" + format(0xA1B2C3D4E5F60000 + i, "024x")
        row = copy.deepcopy(batch["items"][i % len(batch["items"])])
        row["article_type"] = kind
        row["plan_slot"] = hashlib.sha256(("pserc-plan-slot-v2|" + aid).encode()).hexdigest()
        ritem = copy.deepcopy(receipt["items"][i % len(receipt["items"])])
        ritem["article_id"] = aid
        ritem["metadata_binding"] = copy.deepcopy(row)
        ritem["order_id"] = "SYNTHETIC-NOT-WORDPRESS-ORDER-" + str(i)
        rows.append(row)
        linked.append(ritem)
    batch["items"] = rows
    batch["item_count"] = len(rows)
    batch["batch_sha256"] = stable_sha({k: v for k, v in batch.items() if k != "batch_sha256"})
    receipt["items"] = linked
    receipt["next_textmachine_metadata_batch"] = copy.deepcopy(batch)
    receipt["manifest_sha256"] = stable_sha({k: v for k, v in receipt.items() if k != "manifest_sha256"})
    return original


class HobbyFiveTypesRealRouting(unittest.TestCase):
    def setUp(self):
        self.sample = build_five_synthetic_orders()

    def test_01_original_three_faq_still_work(self):
        result = verify_source(SOURCE, REG)
        self.assertEqual(result["portal_id"], "hobby_depot")
        self.assertEqual([a["article_type_id"] for a in result["items"]], ["HOBBY_FAQ"] * 3)
        self.assertEqual(build_worker_handoff(result)["status"], "WAITING_FOR_SHARED_RESEARCH_OWNER")

    def test_02_all_five_distinct_original_wp_types_now_route_to_own_book(self):
        result = verify_source(self.sample, REG)
        self.assertEqual(result["portal_id"], "hobby_depot")
        self.assertEqual([a["article_type_id"] for a in result["items"]], list(IDS))
        self.assertFalse(result["article_type_decided_again"])
        self.assertFalse(result["portal_rulebooks_loaded"])

    def test_03_all_five_handoff_rulebook_files_exist_by_the_same_id(self):
        result = build_worker_handoff(verify_source(self.sample, REG))
        paths = [a["portal_rulebook_file_after_research"] for a in result["workers"]]
        self.assertEqual(paths, [HOBBY_RULEBOOK_DIRECTORY + "/" + x + ".json" for x in IDS])
        for i, article in enumerate(result["workers"]):
            with self.subTest(type=TYPES[i]):
                path = REPO / article["portal_rulebook_file_after_research"]
                self.assertTrue(path.is_file(), str(path))
                book = json.loads(path.read_text(encoding="utf-8"))
                self.assertEqual(book["portal_id"], "hobby_depot")
                self.assertEqual(book["wordpress_article_type"], TYPES[i])
                self.assertEqual(book["hobby_rulebook_id"], IDS[i])
                self.assertEqual(book["shared_hobby_policy_ref"], "05_GEMEINSAME_REGELN.json")
                self.assertEqual(book["status"], "HOBBY_EDITORIAL_DRAFT_COMPLETE_NOT_ACTIVATED")
                self.assertFalse(article["rulebook_load_allowed"])
                self.assertFalse(article["writer_allowed"])

    def test_04_only_one_shared_rule_file_used_by_all(self):
        routed = build_worker_handoff(verify_source(self.sample, REG))
        shared_paths = {x["shared_hobby_rules_file_after_research"] for x in routed["workers"]}
        self.assertEqual(shared_paths, {HOBBY_SHARED_RULES_PATH})
        shared = json.loads((REPO / HOBBY_SHARED_RULES_PATH).read_text(encoding="utf-8"))
        self.assertEqual(shared["status"], "EDITORIAL_DRAFT_ONLY_NOT_RUNTIME_APPROVED")
        self.assertEqual(len(shared["shared_rules"]), 12)
        self.assertEqual(len({x["id"] for x in shared["shared_rules"]}), 12)

    def test_05_all_five_type_specific_rules_maintained(self):
        expected = [6, 5, 6, 7, 7]
        counts = []
        for id in IDS:
            book = json.loads((RULE_DIR / (id + ".json")).read_text(encoding="utf-8"))
            counts.append(len(book["additional_type_rules"]))
        self.assertEqual(counts, expected)
        self.assertEqual(sum(counts), 31)

    def test_06_real_receipt_original_five_fields_unchanged(self):
        routed = verify_source(SOURCE, REG)
        for i, a in enumerate(routed["items"]):
            self.assertEqual(a["original_five_fields"], SOURCE["k0_intake"]["items"][i])

    def test_07_valid_five_sample_original_five_fields_unchanged(self):
        handoff = build_worker_handoff(verify_source(self.sample, REG))
        for i, article in enumerate(handoff["workers"]):
            self.assertEqual(article["original_five_fields"], self.sample["k0_intake"]["items"][i])

    def test_08_unknown_type_even_with_recomputed_hashes_blocked(self):
        p = copy.deepcopy(self.sample)
        p["k0_intake"]["items"][2]["article_type"] = "Porträt & Bericht"
        p["word_press_order_receipt"]["items"][2]["metadata_binding"]["article_type"] = "Porträt & Bericht"
        p["k0_intake"]["batch_sha256"] = stable_sha({k:v for k,v in p["k0_intake"].items() if k!="batch_sha256"})
        p["word_press_order_receipt"]["next_textmachine_metadata_batch"] = copy.deepcopy(p["k0_intake"])
        p["word_press_order_receipt"]["manifest_sha256"] = stable_sha({k:v for k,v in p["word_press_order_receipt"].items() if k!="manifest_sha256"})
        with self.assertRaisesRegex(EntryBlocked, "PORTAL_OWN_ARTICLE_TYPE_NOT_BOUND"):
            verify_source(p, REG)

    def test_09_unmodified_other_portals(self):
        for portal_id, host, expected in (
           ("pferdeatelier", "www.pferde-atelier.de", "PFERDEATELIER_FAQ"),
           ("hab_und_bewahr", "www.hab-und-bewahr.de", "HAB_FAQ")):
            with self.subTest(portal=portal_id):
                p = copy.deepcopy(SOURCE)
                p["word_press_order_receipt"]["site_host"] = host
                p["word_press_order_receipt"]["manifest_sha256"] = stable_sha(
                    {k:v for k,v in p["word_press_order_receipt"].items() if k!="manifest_sha256"})
                got = verify_source(p, REG)
                self.assertEqual(got["portal_id"], portal_id)
                self.assertEqual(got["items"][0]["article_type_id"], expected)
                w = build_worker_handoff(got)["workers"][0]
                self.assertNotIn("shared_hobby_rules_file_after_research", w)

    def test_10_no_writer_k0_or_publication(self):
        response = build_worker_handoff(verify_source(self.sample, REG))
        self.assertFalse(response["writer_allowed"])
        self.assertFalse(response["publish_allowed"])
        self.assertFalse(response["research_confirmed"])
        self.assertTrue(all(not x["writer_allowed"] and not x["rulebook_load_allowed"]
                            for x in response["workers"]))

    def test_11_global_production_values_still_blocked(self):
        values = json.loads((REPO / "offline_rules" / "OFFLINE_RULE_BINDINGS.json").read_text())
        self.assertTrue(values["production_enabled"])
        self.assertFalse(values["publish_allowed"])
        self.assertEqual(values["mode"],"LIVE_HOBBY_WORDPRESS_DRAFT_ONLY")
        self.assertEqual(values["portals"]["hobby_depot"]["state"], "LIVE_DRAFT_ENABLED")
        self.assertEqual(set(values["portals"]["hobby_depot"]["article_types_approved"]),set(TYPES))
        self.assertTrue(all(values["portals"][name]["article_types_approved"]==[]
                            for name in ("pferdeatelier","hab_und_bewahr")))

    def test_12_original_hobby_type_bindings_are_exact_five(self):
        portal = [p for p in REG["portals"] if p["id"] == "hobby_depot"][0]
        self.assertEqual(set(portal["article_type_bindings"]), set(TYPES))
        self.assertEqual([portal["article_type_bindings"][t] for t in TYPES], list(IDS))

    def test_13_never_fallback_to_combined_old_care_instruction_book(self):
        portal = [p for p in REG["portals"] if p["id"] == "hobby_depot"][0]
        self.assertNotIn("HOBBY_ANLEITUNG_PFLEGE", portal["article_type_bindings"].values())
        self.assertNotEqual(portal["article_type_bindings"]["Pflege"],
                            portal["article_type_bindings"]["Anleitung"])

    def test_14_mutated_article_metadata_still_rejected(self):
        p = copy.deepcopy(self.sample)
        p["k0_intake"]["items"][0]["title"] += " manipuliert"
        with self.assertRaisesRegex(EntryBlocked, "BATCH_INTEGRITY_FAILED"):
            verify_source(p, REG)

    def test_15_untrusted_approval_flag_cannot_enable_rulebooks(self):
        validated = verify_source(self.sample, REG)
        validated["status"] = "RESEARCH_COMPLETE_BY_CALLER"
        with self.assertRaisesRegex(EntryBlocked, "UNVERIFIED_AUTO_PORTAL_ROUTING"):
            build_worker_handoff(validated)

    def test_16_no_fictitious_magazine_type(self):
        portal = [p for p in REG["portals"] if p["id"] == "hobby_depot"][0]
        self.assertNotIn("Porträt & Bericht", portal["article_type_bindings"])
        self.assertNotIn("Inspiration", portal["article_type_bindings"])


    def test_17_real_three_faq_reaches_original_shared_research_input(self):
        routing = build_worker_handoff(verify_source(SOURCE, REG))
        shared = prepare_shared_research(SOURCE["k0_intake"])
        self.assertEqual(shared["source_batch_sha256"], routing["source_batch_sha256"])
        self.assertEqual([item["input_metadata"] for item in shared["items"]],
                         [worker["original_five_fields"] for worker in routing["workers"]])
        self.assertEqual(shared["status"], "WAITING_SHARED_RESEARCH")
        self.assertFalse(shared["portal_rules_loaded"])
        self.assertFalse(shared["writer_can_run"])
        self.assertFalse(routing["writer_allowed"])

    def test_18_all_five_go_through_one_research_station_without_type_decision(self):
        routing = build_worker_handoff(verify_source(self.sample, REG))
        shared = prepare_shared_research(self.sample["k0_intake"])
        self.assertEqual(shared["source_batch_sha256"], routing["source_batch_sha256"])
        self.assertEqual([x["input_metadata"]["article_type"] for x in shared["items"]], list(TYPES))
        self.assertEqual([x["input_metadata"] for x in shared["items"]],
                         [x["original_five_fields"] for x in routing["workers"]])
        self.assertFalse(shared["portal_text_type_selected_again"])
        self.assertFalse(shared["portal_rules_loaded"])
        self.assertTrue(all(x["research_status"]=="NOT_STARTED" for x in shared["items"]))
        self.assertTrue(all(not x["rulebook_load_allowed"] for x in routing["workers"]))

    def test_19_shared_owner_retrieves_same_synthetic_source_once_never_approves(self):
        url = "https://www.example.org/synthetic-research-only"
        quote = "Diese Quelle ist ein künstlicher Testtext, keine reale Quellenfreigabe."
        statements = {i: [{"statement": "Testpflicht: künstlicher Beleg, kein echter Artikel.",
                           "source_url":url, "evidence_text":quote}] for i in range(5)}
        retrieved = []
        original = "Hier steht eine Testnotiz. " + quote
        result = document_shared_source_evidence(
            self.sample["k0_intake"], statements,
            retrieve_original=lambda u: (retrieved.append(u), original)[1])
        self.assertEqual(retrieved, [url])
        self.assertEqual(len(result["items"]), 5)
        self.assertEqual(result["status"], "SOURCE_EXCERPTS_MATCHED_OFFLINE_NO_WRITER_RELEASE")
        self.assertFalse(result["portal_text_rules_loaded"])
        self.assertFalse(result["writer_can_run"])
        self.assertFalse(result["publish_allowed"])

    def test_20_without_source_retriever_research_is_blocked(self):
        src = "https://www.example.org/synthetic-only"
        facts = {i: [{"statement":"Nur synthetischer Test",
                      "source_url":src,"evidence_text":"Vollständige künstliche Belegstelle"}]
                 for i in range(5)}
        with self.assertRaisesRegex(ResearchBlocked,
                                    "TRUSTED_SOURCE_RETRIEVAL_NOT_CONNECTED"):
            document_shared_source_evidence(self.sample["k0_intake"], facts)

    def test_21_modified_wordpress_five_fields_cannot_enter_research(self):
        changed = copy.deepcopy(self.sample["k0_intake"])
        changed["items"][0]["article_type"] = "FAQ" if TYPES[0]!="FAQ" else "Pflege"
        with self.assertRaisesRegex(CommonResearchBlocked, "INTAKE_TAMPERED"):
            prepare_shared_research(changed)



    def test_22_original_kite_article_model_rules_are_selective_not_global(self):
        from pathlib import Path
        data={x:json.loads((RULE_DIR/(y+".json")).read_text(encoding="utf-8"))
              for x,y in zip(TYPES,IDS)}
        h=json.loads((RULE_DIR/"05_GEMEINSAME_REGELN.json").read_text(encoding="utf-8"))
        merksatz=h["single_owner_nonrule_context"]["optional_reader_elements"]
        self.assertIn("Optional",merksatz["merksatz"])
        self.assertTrue(merksatz["old_design_plugin_not_modified"])
        self.assertEqual(len(h["shared_rules"]),12)
        self.assertEqual([len(data[t]["additional_type_rules"]) for t in TYPES],
                         [6,5,6,7,7])
        self.assertIn("Für wen",next(r["rule"] for r in data["Beratung"]["additional_type_rules"]
                            if r["id"]=="B02_EIGNUNG"))
        self.assertIn("Für wen",next(r["rule"] for r in data["Vergleich"]["additional_type_rules"]
                            if r["id"]=="V04_FAIRE_EINORDNUNG"))

    def test_23_FAQ_stays_one_question_and_safety_has_single_owner(self):
        faq=json.loads((RULE_DIR/"HOBBY_FAQ.json").read_text(encoding="utf-8"))
        common=json.loads((RULE_DIR/"05_GEMEINSAME_REGELN.json").read_text(encoding="utf-8"))
        self.assertEqual(len(faq["additional_type_rules"]),5)
        self.assertIn("Keine zusätzlichen",next(r["rule"] for r in faq["additional_type_rules"]
                         if r["id"]=="F02_EINE_FRAGE"))
        self.assertEqual(sum(r["id"]=="H06_SICHERHEIT" for r in common["shared_rules"]),1)
        self.assertTrue(all(x["status"]=="HOBBY_EDITORIAL_DRAFT_COMPLETE_NOT_ACTIVATED"
                            for x in [faq]))


    def test_24_original_hobby_live_handoff_supports_new_batches_without_faq_evidence(self):
        # Technical syntax + routing contract test; not a new article/QA checker.
        workflow = (REPO / ".github/workflows/kmulti-portal-auto-intake.yml").read_text(encoding="utf-8")
        import textwrap
        lines = workflow.splitlines()
        start = next(i for i,line in enumerate(lines)
                     if line.strip() == "import hashlib, json, os, sys, re")
        end = next(i for i in range(start+1,len(lines))
                   if lines[i].strip() == "PY")
        source = textwrap.dedent("\n".join(lines[start:end]))
        compile(source, "original_kmulti_hobby_live_stage", "exec")
        self.assertIn("if current==existing:", source)
        self.assertIn("CURRENT_HOBBY_ORIGINAL_SOURCE_OWNER_PROOF_INCOMPLETE", source)
        self.assertIn("CURRENT_HOBBY_ORIGINAL_SOURCE_OWNER_HTML_OR_SOURCES_MISMATCH", source)
        self.assertIn("source_owner_verification_pending=True", source)
        self.assertIn("run_existing_hobby_quality_owner(", source)
        self.assertIn("handoff_existing_hobby_qa_repairs(", source)
        self.assertIn("finalize_from_current_file(", source)
        self.assertIn("original_five_fields", source)
        self.assertNotIn("def new_hobby_writer", source)


if __name__ == "__main__":
    unittest.main(verbosity=2)
