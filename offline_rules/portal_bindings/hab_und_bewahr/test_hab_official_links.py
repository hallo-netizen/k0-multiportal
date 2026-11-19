"""Only isolated official-information output tests; article production untouched."""
import unittest
from hab_official_links import OfficialLinkBlocked, render_official_footer

class OfficialLinksTest(unittest.TestCase):
    def test_no_reference_is_valid_and_empty(self):
        self.assertEqual(render_official_footer(), "")
        self.assertEqual(render_official_footer([]), "")
    def test_one_state_link_with_nofollow(self):
        html = render_official_footer(["bundesrecht"])
        self.assertIn('rel="nofollow"', html)
        self.assertIn('https://www.gesetze-im-internet.de/', html)
        self.assertIn("Weiterführende amtliche Informationen",html)
    def test_two_state_links_one_section(self):
        html = render_official_footer(["polizei_praevention","bsi"])
        self.assertEqual(html.count('class="hab-official-information"'),1)
        self.assertEqual(html.count('rel="nofollow"'),2)
    def test_nonstate_rejected(self):
        for x in ["versicherer", "https://www.gdv.de/", "boeser_link", "bundesrecht@evil.com"]:
            with self.subTest(x=x), self.assertRaisesRegex(OfficialLinkBlocked,"UNKNOWN_OR_NONSTATE"):
                render_official_footer([x])
    def test_nonlist_rejected(self):
        with self.assertRaisesRegex(OfficialLinkBlocked,"SOURCE_SELECTION_NOT_LIST"):
            render_official_footer("bundesrecht")
    def test_duplicates_rejected(self):
        with self.assertRaisesRegex(OfficialLinkBlocked,"DUPLICATE_LINK"):
            render_official_footer(["bsi","bsi"])
    def test_only_root_urls_in_list(self):
        import json
        from pathlib import Path
        from urllib.parse import urlsplit
        r=Path(__file__).resolve().parent
        reg=json.loads((r/"HAB_APPROVED_STATE_LINKS.json").read_text(encoding="utf-8"))
        self.assertEqual(len(reg["sources"]),4)
        self.assertTrue(all(urlsplit(x["url"]).scheme=="https" and urlsplit(x["url"]).path=="/" for x in reg["sources"]))
    def test_modified_registry_denied(self):
        import tempfile,shutil
        from pathlib import Path
        with tempfile.TemporaryDirectory() as p:
            path=Path(p)/"HAB_APPROVED_STATE_LINKS.json"
            shutil.copy(Path(__file__).resolve().parent/"HAB_APPROVED_STATE_LINKS.json",path)
            path.write_text(path.read_text().replace("www.bsi.bund.de","evil.example"))
            with self.assertRaisesRegex(OfficialLinkBlocked, "GOVERNMENT_SOURCE_LIST_CHANGED"):
                render_official_footer(["bsi"],root=p)
    def test_malformed_selection_denied(self):
        with self.assertRaisesRegex(OfficialLinkBlocked,"UNKNOWN_OR_NONSTATE"):
            render_official_footer([{"id":"bsi"}])

if __name__ == "__main__":
    unittest.main()
