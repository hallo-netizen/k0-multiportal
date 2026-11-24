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

    def test_all_five_native_hab_types_use_existing_original_books(self):
        # Original 0.4.31.6 fixture still has obsolete "Pflege".
        # Only its type is projected to the EXISTING fifth Hab "Bericht";
        # no original fixture files, books, or production code are rewritten.
        self.batch["items"][2]["article_type"] = "Bericht"
        self.resign()
        before = copy.deepcopy(self.batch)
        got = bind_hab_batch(self.batch, root=ROOT)
        self.assertEqual(before, self.batch)
        self.assertFalse(got["writer_ready"])
        self.assertEqual(
            [x["rulebook_id"] for x in got["bindings"]],
            ["HAB_RATGEBER", "HAB_FAQ", "HAB_BERICHT", "HAB_VERGLEICH", "HAB_ANLEITUNG"]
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

    def test_no_legacy_care_as_hab_type(self):
        self.resign()
        with self.assertRaisesRegex(BindingBlocked, "SOURCE_ARTICLE_TYPE_UNSUPPORTED:Pflege"):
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

    def test_original_kmulti_entry_chooses_once_for_each_five_hab_types(self):
        """Five REAL original intake/bridge/manifest paths; no type redecision."""
        import sys
        repo_root=ROOT.parents[2]
        portal_dir=repo_root/"offline_writer_dev/portal_auto"
        if str(portal_dir) not in sys.path:
            sys.path.insert(0,str(portal_dir))
        from kmulti_portal_entry import verify_source, load_registry, stable_sha
        wp=json.loads((repo_root/"kmulti_inbox/20261121-hab-3-current-original-upload-1940.json").read_text())
        registry=load_registry(portal_dir/"KMULTI_PORTAL_REGISTRY.json")
        originals=[
            ("FAQ","HAB_FAQ"),
            ("Beratung","HAB_RATGEBER"),
            ("Vergleich","HAB_VERGLEICH"),
            ("Anleitung","HAB_ANLEITUNG"),
            ("Bericht","HAB_BERICHT"),
        ]
        for typ,bid in originals:
            with self.subTest(type=typ):
                current=copy.deepcopy(wp)
                b=current["k0_intake"]
                b["items"]=[copy.deepcopy(b["items"][0])]
                b["item_count"]=1
                b["items"][0]["article_type"]=typ
                b["batch_sha256"]=stable_sha({k:v for k,v in b.items() if k!="batch_sha256"})
                receipt=current["word_press_order_receipt"]
                receipt["items"]=[copy.deepcopy(receipt["items"][0])]
                receipt["items"][0]["metadata_binding"]=copy.deepcopy(b["items"][0])
                receipt["next_textmachine_metadata_batch"]=copy.deepcopy(b)
                receipt["manifest_sha256"]=stable_sha({k:v for k,v in receipt.items() if k!="manifest_sha256"})
                current_route=verify_source(current,registry)
                self.assertEqual(current_route["items"][0]["article_type_id"],bid)
                self.assertFalse(current_route["article_type_decided_again"])
                original_intake=copy.deepcopy(b)
                result=bind_hab_batch(b,root=ROOT,verified_current_route=current_route)
                self.assertEqual(result["bindings"][0]["rulebook_id"],bid)
                self.assertEqual(b,original_intake)
                self.assertFalse(result["writer_ready"])
                self.assertFalse(current_route["writer_allowed"])

    def test_wrong_legacy_care_blocked_at_original_kmulti_ingress(self):
        import sys
        repo_root=ROOT.parents[2]
        portal_dir=repo_root/"offline_writer_dev/portal_auto"
        if str(portal_dir) not in sys.path:sys.path.insert(0,str(portal_dir))
        from kmulti_portal_entry import verify_source, load_registry, stable_sha, EntryBlocked
        wp=json.loads((repo_root/"kmulti_inbox/20261121-hab-3-current-original-upload-1940.json").read_text())
        wp["k0_intake"]["items"][0]["article_type"]="Pflege"
        wp["k0_intake"]["batch_sha256"]=stable_sha({k:v for k,v in wp["k0_intake"].items() if k!="batch_sha256"})
        rec=wp["word_press_order_receipt"]
        rec["items"][0]["metadata_binding"]=copy.deepcopy(wp["k0_intake"]["items"][0])
        rec["next_textmachine_metadata_batch"]=copy.deepcopy(wp["k0_intake"])
        rec["manifest_sha256"]=stable_sha({k:v for k,v in rec.items() if k!="manifest_sha256"})
        with self.assertRaisesRegex(EntryBlocked,"PORTAL_OWN_ARTICLE_TYPE_NOT_BOUND:Pflege"):
            verify_source(wp,load_registry(portal_dir/"KMULTI_PORTAL_REGISTRY.json"))

if __name__ == "__main__":
    unittest.main()
