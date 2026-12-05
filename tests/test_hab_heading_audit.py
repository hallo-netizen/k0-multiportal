#!/usr/bin/env python3
"""Read-only integrity audit for real Hab article/product pairs and editorial intent."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "tests/fixtures/hab-heading-audit-20261205.json"
D = json.loads(FIXTURE.read_text(encoding="utf-8"))
checks = {}

def check(name, ok):
    checks[name] = bool(ok)
    if not ok:
        raise AssertionError(name)

articles = D["articles"]
pairs = [p for a in articles for p in a["pairs"]]
by_article = {a["article_id"]: a for a in articles}
check("15_articles_reviewed", len(articles) == 15)
check("21_exact_campaign_pairs_reviewed", len(pairs) == 21)
check("all_21_product_ids_and_titles_exact", all(p["title_exact_against_campaign"] for p in pairs))
check("all_21_campaign_rows_active_and_have_url_image_flags", all(p["active_flag"] and p["has_url_flag"] and p["has_image_flag"] for p in pairs))
check("all_15_articles_have_real_headings", all(a["headings"] for a in articles))
check("body_and_content_fingerprint_are_not_claimed", all(a["article_body_present"] is False and a["content_fingerprint_present"] is False for a in articles))
check("10_candidates_and_11_holds", sum(p["review"] == "CANDIDATE" for p in pairs) == 10 and sum(p["review"] == "HOLD" for p in pairs) == 11)
check("no_pair_is_live_released", all(p["live_release"] is False for p in pairs))
check("Siedle_A180_21_is_held_as_indoor_station", all(p["review"] == "HOLD" for a in articles for p in a["pairs"] if p["product_id"] == 990314))
check("old_outdoor_unit_990318_is_not_in_corrected_manifest", all(p["product_id"] != 990318 for p in pairs))
check("multi_family_article_keeps_only_3_family_candidate", [(p["product_id"], p["review"]) for p in by_article[990899]["pairs"]] == [(990319, "HOLD"), (990311, "CANDIDATE")])
check("two_family_article_keeps_exact_2_family_candidate", [(p["product_id"], p["review"]) for p in by_article[991064]["pairs"]] == [(990319, "CANDIDATE")])
check("legal_informational_and_testwinner_articles_are_held", all(all(p["review"] == "HOLD" for p in by_article[i]["pairs"]) for i in [990886, 990902, 990966, 991135]))
check("comparison_article_with_only_one_valid_system_is_held", all(p["review"] == "HOLD" for p in by_article[990711]["pairs"]))
check("single_camera_doorbell_not_mixed_with_video_intercom_system", all(p["review"] == "HOLD" for p in by_article[990712]["pairs"]))
check("seven_editorial_intents_are_included", sum("editorial_intent" in a for a in articles) == 7)

report = {
    "status": "HEADING_AUDIT_PASSED_LIVE_RELEASE_BLOCKED",
    "checks_passed": sum(checks.values()),
    "checks_total": len(checks),
    "checks": checks,
    "review_counts": D["review_counts"],
    "inventory": D["inventory"],
    "live_wordpress_write": False,
    "production_plugin_changed": False,
    "live_release_allowed": False,
    "limits": D["limitations"]
}
(ROOT / "HAB_HEADING_AUDIT_RESULT.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"HAB HEADING AUDIT: {sum(checks.values())}/{len(checks)} checks passed.")
print("21 exact article/product pairs: 10 preliminary candidates, 11 held.")
print("Live release: BLOCKED. WordPress writes: 0. Production plugin changes: 0.")
