"""Isolierte QA fuer den neuen K-Multi-Autorenauftrag, kein Produktions-Test."""
import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BRIDGE_ROOT = ROOT.parent / "offline_rules" / "portal_bindings" / "hab_und_bewahr"
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(BRIDGE_ROOT))
from kmulti_authoring_station import (_compile_post_research_hab_jobs_OFFLINE_PROTOTYPE as offline_demo_compile,
    prepare_authoring_jobs, require_verified_writer_readiness, AuthoringBlocked)
from hab_five_field_bridge import BindingBlocked, stable_digest

BATCH = BRIDGE_ROOT / "HAB_04316_ORIGINAL_PHP_FIVE_FIELD_BATCH_TEST_FIXTURE.json"

class AuthoringStationTests(unittest.TestCase):
    def setUp(self):
        self.batch = json.loads(BATCH.read_text(encoding="utf-8"))

    def resign(self):
        self.batch["batch_sha256"] = stable_digest({
            k: v for k, v in self.batch.items() if k != "batch_sha256"
        })

    def test_railroad_order_blocked_before_common_research(self):
        untouched = copy.deepcopy(self.batch)
        with self.assertRaisesRegex(AuthoringBlocked, "SHARED_PORTAL_NEUTRAL_RESEARCH_FIRST_NOT_CONNECTED"):
            prepare_authoring_jobs(self.batch, root=BRIDGE_ROOT)
        self.assertEqual(self.batch, untouched)

    # The following cases exercise only the isolated post-research *prototype*.
    # No test claims that the shared research station has already run.
    def test_all_five_original_plugin_rows_get_only_approved_hab_books(self):
        saved = copy.deepcopy(self.batch)
        result = offline_demo_compile(self.batch, root=BRIDGE_ROOT)
        self.assertEqual(saved, self.batch, "Original 5-field intake must remain unchanged")
        self.assertEqual(result["contract"], "KMULTI_HAB_AUTHORING_BATCH_V1")
        self.assertFalse(result["writer_can_run"])
        self.assertEqual(len(result["jobs"]), 5)
        self.assertEqual(
            [j["rulebook_id"] for j in result["jobs"]],
            ["HAB_RATGEBER", "HAB_FAQ", "HAB_ANLEITUNG", "HAB_VERGLEICH", "HAB_ANLEITUNG"]
        )
        for index, job in enumerate(result["jobs"]):
            self.assertEqual(job["rulebook"]["portal"], "hab_und_bewahr")
            self.assertEqual(len(job["rulebook"]["grundregeln_original_unveraendert"]["regelkatalog_vollkopie"]["rules"]), 117)
            self.assertEqual(job["rulebook"]["grundregeln_original_unveraendert"]["allgemeine_regelwerte_vollkopie"]["balance"]["hard_total_words_min"], 750)
            self.assertEqual(job["rulebook"]["grundregeln_original_unveraendert"]["allgemeine_regelwerte_vollkopie"]["balance"]["hard_total_words_max"], 900)
            self.assertEqual(job["original_five_fields"], saved["items"][index])
            self.assertIsNone(job["sources_from_verified_research"])
            self.assertFalse(job["publish_allowed"])
            self.assertEqual(job["external_footnote_selection"], [])

    def test_no_original_fields_added(self):
        self.batch["items"][0]["portal_id"] = "hab_und_bewahr"
        self.resign()
        with self.assertRaisesRegex(BindingBlocked, "ITEM_FIELDS_INVALID"):
            offline_demo_compile(self.batch, root=BRIDGE_ROOT)

    def test_wrong_portal_category_no_fallback(self):
        self.batch["items"][0]["category"] = "pferdeartikel"
        self.resign()
        with self.assertRaisesRegex(BindingBlocked, "CATEGORY_NOT_IN_HAB"):
            offline_demo_compile(self.batch, root=BRIDGE_ROOT)

    def test_unknown_report_is_not_secretly_renamed(self):
        self.batch["items"][0]["article_type"] = "Bericht"
        self.resign()
        with self.assertRaisesRegex(BindingBlocked, "SOURCE_ARTICLE_TYPE_UNSUPPORTED"):
            offline_demo_compile(self.batch, root=BRIDGE_ROOT)

    def test_mutation_after_signing_rejected(self):
        self.batch["items"][0]["title"] = "Manipulierter Inhalt"
        with self.assertRaisesRegex(BindingBlocked, "BATCH_HASH_MISMATCH"):
            offline_demo_compile(self.batch, root=BRIDGE_ROOT)

    def test_no_article_writer_without_research_and_real_qa(self):
        packet = offline_demo_compile(self.batch, root=BRIDGE_ROOT)
        with self.assertRaisesRegex(AuthoringBlocked, "REAL_RESEARCH_FULL_WRITER_LANGUAGETOOL"):
            require_verified_writer_readiness(packet)

    def test_invalid_writer_batch_blocked(self):
        with self.assertRaisesRegex(AuthoringBlocked, "WRITER_BATCH_NOT_VERIFIED"):
            require_verified_writer_readiness({"contract": "arbitrary"})

    def test_no_publish_ever_in_job(self):
        result = offline_demo_compile(self.batch, root=BRIDGE_ROOT)
        for job in result["jobs"]:
            self.assertFalse(job["publish_allowed"])
            self.assertFalse(job["writer_can_run"])

if __name__ == "__main__":
    unittest.main()
