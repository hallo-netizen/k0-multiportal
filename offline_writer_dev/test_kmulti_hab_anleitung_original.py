"""Regressions for Hab original Anleitung binding in the existing K-Multi author owner.

Real six-item WordPress input and persisted source receipt; never executes K0,
creates a draft, or asserts unperformed semantic/LanguageTool approval.
"""
from __future__ import annotations
import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "offline_writer_dev"))
sys.path.insert(0, str(ROOT / "offline_writer_dev" / "portal_auto"))
from kmulti_authoring_station import (prepare_authoring_jobs,
    inspect_hab_original_hard_subset, AuthoringBlocked)
from kmulti_portal_entry import verify_source, load_registry

HASH = "d8bc4fb7f96b7c39e68f3dc39ebba4b95d0c0f568481863fc539925c480a9d07"
PACKAGE = ROOT / "kmulti_inbox/20261128-hab-6-trgi-verbrennungsluft-original-wp.json"
SOURCES = ROOT / "kmulti_research_receipts" / (HASH + ".json")
REGISTRY = ROOT / "offline_writer_dev/portal_auto/KMULTI_PORTAL_REGISTRY.json"
BOOKS = ROOT / "offline_rules/portal_bindings/hab_und_bewahr/rulebooks"
READBACK = ROOT / "offline_rules/portal_bindings/hab_und_bewahr/HAB_FROZEN_WP_CATEGORY_READBACK.json"
BASELINE = ROOT / "offline_writer_dev/portal_auto/hab_current/hab_3_original_authored_drafts_NOT_RELEASED.json"

class TestHabAnleitungRealOriginal(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.package = json.loads(PACKAGE.read_text(encoding="utf-8"))
        cls.sources = json.loads(SOURCES.read_text(encoding="utf-8"))
        cls.book = json.loads((BOOKS / "40_ANLEITUNG_CHECKLISTE.json").read_text(encoding="utf-8"))
        cls.readback = json.loads(READBACK.read_text(encoding="utf-8"))
        cls.baseline = json.loads(BASELINE.read_text(encoding="utf-8"))["articles"][0]

    def test_real_six_original_type_and_book_stay_unchanged(self):
        route = verify_source(self.package, load_registry(REGISTRY))
        tasks = prepare_authoring_jobs(self.package["k0_intake"],
            research_documents_by_slot=self.sources, verified_current_route=route)
        self.assertEqual(tasks["item_count"], 6)
        self.assertEqual([x["original_five_fields"]["article_type"] for x in tasks["jobs"]],
                         ["Beratung"] * 4 + ["Anleitung", "Beratung"])
        self.assertEqual(tasks["jobs"][4]["rulebook_id"], "HAB_ANLEITUNG")
        self.assertEqual(tasks["jobs"][4]["original_five_fields"],
                         self.package["k0_intake"]["items"][4])
        self.assertFalse(tasks["writer_can_run"])
        self.assertFalse(tasks["publish_allowed"])

    def test_anleitung_original_six_metadata_fields_not_comparison(self):
        rules = self.book["typspezifische_originalregeln_vollkopie"]["Anleitung"]["rules"]
        self.assertEqual(set(rules["type_meta_schema"]["required"]), {
            "procedure_goal", "preparation_items", "procedure_steps",
            "safety_controls", "common_errors", "result_checks"})
        self.assertEqual(set(rules["required_lists"]), {"steps", "mistakes"})
        self.assertEqual(rules["conclusion_min_ratio"], 0.10)

    def test_anleitung_hard_owner_executes_without_wrong_type_stop(self):
        # The historical Beratung manuscript is deliberately NOT a valid
        # Anleitung manuscript: its failures must remain FAIL, never PASS.
        draft = copy.deepcopy(self.baseline)
        draft["original_five_fields"] = self.package["k0_intake"]["items"][4]
        draft["source_fact_ids"] = [x["fact_id"] for x in self.sources["items"][4]["fact_rows"]]
        result = inspect_hab_original_hard_subset(
            draft, self.sources["items"][4], rulebook=self.book,
            required_blocks={"intro", "preparation", "steps", "risks",
                             "verification", "conclusion", "further_information", "table"},
            required_lists={"steps", "mistakes"}, wp_category_readback=self.readback)
        self.assertEqual(result["original_hard_rule_catalog_total"], 110)
        self.assertGreater(result["failed"], 0)
        self.assertFalse(result["full_110_hard_rules_verified"])
        self.assertFalse(result["publish_allowed"])

    def test_unknown_original_type_is_still_blocked(self):
        draft = copy.deepcopy(self.baseline)
        draft["original_five_fields"] = copy.deepcopy(self.package["k0_intake"]["items"][4])
        draft["original_five_fields"]["article_type"] = "Unbekannt"
        with self.assertRaisesRegex(AuthoringBlocked, "HAB_HARD_SUBSET_UNEXPECTED_ORIGINAL_TYPE"):
            inspect_hab_original_hard_subset(
                draft, self.sources["items"][4], rulebook=self.book,
                required_blocks={"intro"}, required_lists={"steps"},
                wp_category_readback=self.readback)

if __name__ == "__main__":
    unittest.main()
