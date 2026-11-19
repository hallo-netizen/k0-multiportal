"""Offline QA for genuine 0.4.31.6 PHP-generated five-field batch and pinned Hab rulebooks.
No WordPress, paid API, LanguageTool or article writer is invoked.
"""
import copy
import json
import shutil
import tempfile
import unittest
from pathlib import Path
from hab_five_field_bridge import bind_hab_batch, stable_digest
from offline_rule_selector import BindingBlocked

ROOT = Path(__file__).resolve().parent
BATCH_FILE = ROOT / "HAB_04316_ORIGINAL_PHP_FIVE_FIELD_BATCH_TEST_FIXTURE.json"

class HabBatchBridgeTest(unittest.TestCase):
    def setUp(self):
        self.batch = json.loads(BATCH_FILE.read_text(encoding="utf-8"))

    def resign(self):
        self.batch["batch_sha256"] = stable_digest({k:v for k,v in self.batch.items() if k != "batch_sha256"})

    def test_all_five_genuine_php_metadata_rows(self):
        before = copy.deepcopy(self.batch)
        got = bind_hab_batch(self.batch, root=ROOT)
        self.assertEqual(before, self.batch)
        self.assertFalse(got["writer_ready"])
        self.assertEqual(
            [x["rulebook_id"] for x in got["bindings"]],
            ["HAB_RATGEBER", "HAB_FAQ", "HAB_ANLEITUNG", "HAB_VERGLEICH", "HAB_ANLEITUNG"]
        )

    def test_tampered_hash(self):
        self.batch["items"][0]["title"] = "MANIPULIERT"
        with self.assertRaisesRegex(BindingBlocked, "BATCH_HASH_MISMATCH"):
            bind_hab_batch(self.batch, root=ROOT)

    def test_foreign_portal_category_rejected(self):
        self.batch["items"][0]["category"] = "pferde-pferdeatelier"
        self.resign()
        with self.assertRaisesRegex(BindingBlocked, "CATEGORY_NOT_IN_HAB"):
            bind_hab_batch(self.batch, root=ROOT)

    def test_no_invented_report_alias(self):
        self.batch["items"][0]["article_type"] = "Bericht"
        self.resign()
        with self.assertRaisesRegex(BindingBlocked, "SOURCE_ARTICLE_TYPE_UNSUPPORTED"):
            bind_hab_batch(self.batch, root=ROOT)

    def test_no_sixth_field(self):
        self.batch["items"][0]["portal_id"] = "hab_und_bewahr"
        self.resign()
        with self.assertRaisesRegex(BindingBlocked, "ITEM_FIELDS_INVALID"):
            bind_hab_batch(self.batch, root=ROOT)

    def test_publish_forbidden(self):
        self.batch["publish_allowed"] = True
        self.resign()
        with self.assertRaisesRegex(BindingBlocked, "BATCH_CONTENT_OR_PUBLISH_FORBIDDEN"):
            bind_hab_batch(self.batch, root=ROOT)

    def test_no_production_use_of_historical_categories(self):
        historic = json.loads((ROOT/"HAB_285_HISTORICAL_CATEGORIES_OFFLINE_ONLY.json").read_text(encoding="utf-8"))
        self.assertEqual(historic["state"], "HISTORICAL_ONLY_DO_NOT_ACTIVATE")
        self.assertEqual(len(historic["identities"]), 285)

    def test_corrupt_rulebook_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            shutil.copy(ROOT/"BINDING_MANIFEST.json", folder)
            shutil.copy(ROOT/"HAB_285_HISTORICAL_CATEGORIES_OFFLINE_ONLY.json", folder)
            shutil.copytree(ROOT/"rulebooks", folder/"rulebooks")
            (folder/"rulebooks"/"10_FAQ.json").write_text("{}", encoding="utf-8")
            with self.assertRaisesRegex(BindingBlocked, "RULEBOOK_CHANGED"):
                bind_hab_batch(self.batch, root=folder)

if __name__ == "__main__":
    unittest.main()
