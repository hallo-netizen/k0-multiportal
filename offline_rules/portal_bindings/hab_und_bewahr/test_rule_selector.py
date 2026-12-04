"""Offline-Selektortests (nicht Teil des Produktionsworkflows)."""
from pathlib import Path
import tempfile
import json
import unittest
from offline_rule_selector import select_rulebook, BindingBlocked

ROOT = Path(__file__).resolve().parent

class HabSelectTests(unittest.TestCase):
    def test_all_six_types_readable(self):
        manifest = json.loads((ROOT / "BINDING_MANIFEST.json").read_text(encoding="utf-8"))
        self.assertEqual(len(manifest["accepted_types"]), 6)
        self.assertEqual({entry["type_id"] for entry in manifest["accepted_types"]},
                         {"HAB_FAQ", "HAB_RATGEBER", "HAB_VERGLEICH", "HAB_ANLEITUNG",
                          "HAB_BERICHT", "HAB_PRODUKTVERGLEICH"})
        for entry in manifest["accepted_types"]:
            got = select_rulebook("hab_und_bewahr", entry["type_id"])
            self.assertEqual(got["typ_id"], entry["type_id"])
            self.assertEqual(got["portal"], "hab_und_bewahr")
            self.assertEqual(got["grundregeln_original_unveraendert"]["allgemeine_regelwerte_vollkopie"]["balance"]["hard_total_words_min"],750)
            self.assertEqual(got["grundregeln_original_unveraendert"]["allgemeine_regelwerte_vollkopie"]["balance"]["hard_total_words_max"],900)

    def test_cross_portal_blocked(self):
        with self.assertRaisesRegex(BindingBlocked, "WRONG_PORTAL"):
            select_rulebook("pferdeatelier", "HAB_FAQ")

    def test_unknown_type_blocked(self):
        with self.assertRaisesRegex(BindingBlocked, "UNKNOWN_TYPE"):
            select_rulebook("hab_und_bewahr", "UNKNOWN")

    def test_writer_not_ready(self):
        with self.assertRaisesRegex(BindingBlocked, "WRITER_NOT_READY"):
            select_rulebook("hab_und_bewahr", "HAB_FAQ", for_writer=True)

    def test_tampered_file_blocked(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            manifest=json.loads((ROOT/"BINDING_MANIFEST.json").read_text(encoding="utf-8"))
            (root/"BINDING_MANIFEST.json").write_text(json.dumps(manifest),encoding="utf-8")
            (root/"rulebooks").mkdir()
            entry=manifest["accepted_types"][0]
            (root/entry["file"]).write_text('{"portal":"hab_und_bewahr","typ_id":"HAB_FAQ"}',encoding="utf-8")
            with self.assertRaisesRegex(BindingBlocked, "RULEBOOK_CHANGED"):
                select_rulebook("hab_und_bewahr","HAB_FAQ",root=root)

if __name__ == "__main__":
    unittest.main()
