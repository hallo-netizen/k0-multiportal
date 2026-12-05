#!/usr/bin/env python3
"""Integrity checks for the RC58 correction record; does not claim a live test."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "tests/fixtures/hab-rc58-correction-20261205.json"
REPORT = ROOT / "HAB_RC58_CORRECTION_AUDIT_RESULT.json"
d = json.loads(FIXTURE.read_text(encoding="utf-8"))
checks = {}

def check(name, condition):
    checks[name] = bool(condition)
    if not condition:
        raise AssertionError(name)

s = d["source"]
o = d["original_rc58_manifest"]
m = d["php_feed_matcher_replay"]
c = d["correction"]
p = c["corrected_counts"]
a = d["article_plan_php_replay"]
live = d["live_status"]

check("original_rc58_source_fingerprints_present", s["plugin_version"] == "0.1.55-rc58" and len(s["plugin_zip_sha256"]) == 64 and len(s["original_decision_manifest_sha256"]) == 64 and len(s["original_wordpress_diagnosis_sha256"]) == 64)
check("original_wordpress_inventory_counts", s["wordpress_posts"] == 149 and s["stored_idealo_campaigns"] == 254 and s["idealo_product_feed_campaigns"] == 228 and s["idealo_family_deeplink_campaigns"] == 26)
check("all_149_original_article_titles_were_matched", o["articles"] == 149 and o["article_titles_exact_against_wordpress"] == 149)
check("all_27_original_product_choices_match_feed_rows", o["articles_with_choices"] == 16 and o["choice_rows"] == 27 and o["all_27_choice_ids_and_titles_match_existing_feed_campaigns"] is True)
check("original_61_family_baseline", o["families"] == 61 and o["family_article_links"] == 70)
check("original_php_matcher_replay_is_scoped_and_counted", m["method"] == "PPAR_Idealo_Trait::idealo_match_feed_row_to_concept" and m["cases"] == 29 and m["false_matches"] == 11 and m["misses"] == 0 and m["synthetic_provider_categories"] is True)
check("all_false_match_ids_are_recorded", set(m["false_match_ids"]) == {990132,990133,990165,990173,990169,990171,990172,990112,990117,990318,990087})
check("only_the_outdoor_unit_is_removed_from_the_six_full_system_articles", c["excluded_product_id"] == 990318 and set(c["removed_from_article_ids"]) == {990608,990710,990712,990822,990888,990950} and c["remaining_product_choices"]["990888"] == [])
check("five_articles_keep_the_existing_complete_product", all(c["remaining_product_choices"][str(i)] == [990313] for i in [990608,990710,990712,990822,990950]))
check("wlan_article_gap_reuses_existing_family", c["new_gap"]["article_id"] == 990888 and c["new_gap"]["status"] == "feed_gap" and c["new_gap"]["reuse_existing_family_id"] == "hab-ai-wlan-video-tuerklingel" and c["new_gap"]["no_new_family_created"] is True)
check("corrected_149_article_manifest_counts", p["articles"] == 149 and p["article_titles_exact"] == 149 and p["articles_with_choices"] == 15 and p["choice_rows"] == 21 and p["articles_with_wants"] == 65 and p["wants_rows"] == 71)
check("corrected_status_and_family_counts", p["statuses"] == {"prepared":15,"feed_gap":63,"not_commercial":71} and p["families"] == 61 and p["family_article_links"] == 71 and p["product_990318_remaining_in_choices"] == 0)
check("original_article_plan_php_replay_passed_8_of_8", a["method"] == "PPAR_Article_Plans_Trait::hab_semantic_candidates_for_article plus original idealo feed matcher" and a["passed"] == 8 and a["total"] == 8 and a["result"] == "PASS" and all(a["checks"].values()))
check("live_and_production_actions_remain_unperformed", live["real_ipn_feed_downloaded"] is False and live["wordpress_test_site_written"] is False and live["production_plugin_changed"] is False and live["k0_or_kmulti_changed"] is False and live["plugin_release_allowed"] is False)

report = {
    "status": "CORRECTION_RECORD_PASSED_LIVE_RELEASE_BLOCKED",
    "checks_passed": sum(checks.values()),
    "checks_total": len(checks),
    "checks": checks,
    "php_matcher_replay": {"cases":m["cases"],"false_matches":m["false_matches"],"misses":m["misses"],"false_match_ids":m["false_match_ids"]},
    "corrected_manifest": p,
    "article_plan_php_replay": {"passed":a["passed"],"total":a["total"],"result":a["result"]},
    "live_wordpress_write": False,
    "production_plugin_changed": False,
    "plugin_release_allowed": False,
    "important_limit": "This workflow validates the saved correction record. The original PHP replay is a local test with real product titles and a minimal catalog; it is not a full live WordPress or real iPN feed test."
}
REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"HAB RC58 CORRECTION AUDIT: {sum(checks.values())}/{len(checks)} checks passed.")
print("Original PHP matcher replay: 11 false matches / 29 cases.")
print("Corrected article selection replay: 8/8 passed.")
print("Live release: BLOCKED. WordPress writes: 0. Production plugin changes: 0.")
