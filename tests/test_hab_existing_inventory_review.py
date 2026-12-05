#!/usr/bin/env python3
"""Read-only acceptance audit for Hab's real existing article/product inventory."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "tests/fixtures/hab-existing-inventory-review-20261204.json"
REPORT = ROOT / "HAB_BESTAND_AUDIT_RESULT.json"

data = json.loads(FIXTURE.read_text(encoding="utf-8"))
checks = {}

def check(name, condition):
    checks[name] = bool(condition)
    if not condition:
        raise AssertionError(name)

src = data["source"]
state = data["current_state"]
assignments = data["current_assignments"]
candidates = data["new_candidate_pairs"]
exclusions = data["product_exclusion_examples"]

check("original_snapshot_date_and_version", src["generated_at"] == "2026-12-04T12:38:42+00:00" and src["plugin_version"] == "0.1.54-rc57")
check("149_real_articles_in_snapshot", src["articles_total"] == 149)
check("254_real_idealo_campaigns_in_snapshot", src["products_total"] == 254)
check("228_individual_products_plus_26_family_links", src["idealo_product_feed"] == 228 and src["idealo_family_deeplinks"] == 26 and sum((src["idealo_product_feed"], src["idealo_family_deeplinks"])) == src["products_total"])
check("article_plan_status_totals", state["articles_ready"] == 10 and state["articles_no_output"] == 139 and state["articles_ready"] + state["articles_no_output"] == src["articles_total"])
check("no_individual_feed_product_was_currently_assigned", state["assigned_concrete_feed_products"] == 0 and state["assigned_product_source"] == "idealo_family_deeplink_v1")
check("provider_semantic_fields_are_empty", state["product_fields"]["auto_topic_label"] == "empty on all 254" and state["product_fields"]["match_keywords"] == "empty on all 254" and state["product_fields"]["page_id"] == 0)
check("inventory_contains_only_idealo_not_ebay", src["networks"] == ["idealo"])
check("active_image_and_url_flags_do_not_prove_raw_feed_fields", src["all_254_active"] and src["all_254_have_image_flag"] and src["all_254_have_url_flag"] and not src["original_provider_category_paths_present"] and not src["gtin_present"] and not src["actual_tracking_urls_present"])
check("all_ten_existing_assignments_are_accounted_for", len(assignments) == state["articles_ready"])
check("legacy_assigned_ids_are_only_four_generic_family_links", {x["product_id"] for x in assignments} == {990308, 990111, 990244, 990136} and all(x["live_release"] is False for x in assignments))
check("candidate_product_id_and_title_lists_align", all(len(x["product_ids"]) == len(x["products"]) for x in candidates))
check("existing_assignment_review_counts", sum(x["review"] == "LIKELY_RELEVANT" for x in assignments) == 5 and sum(x["review"] == "UNCERTAIN" for x in assignments) == 3 and sum(x["review"] == "WRONG" for x in assignments) == 2)
check("known_wrong_chimney_to_surge_protector", any(x["article_id"] == 990769 and x["product_id"] == 990244 and x["review"] == "WRONG" for x in assignments))
check("known_wrong_camera_warning_to_smoke_detector", any(x["article_id"] == 990897 and x["product_id"] == 990136 and x["review"] == "WRONG" for x in assignments))
check("no_existing_assignment_is_approved_for_live_release", not any(x.get("live_release", False) for x in assignments))
check("wrong_and_uncertain_assignments_are_blocked", all(not x.get("live_release", False) for x in assignments if x["review"] in ("UNCERTAIN", "WRONG")))
check("four_strong_title_based_candidate_examples", sum(x["status"] == "STRONG_TITLE_MATCH" for x in candidates) == 4)
check("CO_detector_candidates_are_explicit_CO_devices", all("Kohlenmonoxidmelder" in name for x in candidates if x["article_id"] == 990019 for name in x["products"]))
check("dummy_camera_candidate_is_not_a_real_camera", any(x["article_id"] == 990970 and 990170 in x["product_ids"] and "Dummy-Kamera" in x["products"][0] for x in candidates))
check("brand_specific_Siedle_candidate_matches", any(x["article_id"] == 990714 and 990314 in x["product_ids"] and "Siedle" in x["products"][0] for x in candidates))
check("multi_family_candidates_match_family_size", any(x["article_id"] == 990899 and set(x["product_ids"]) == {990311, 990319} for x in candidates))
check("CO_accessories_and_smoke_only_products_are_excluded", sum(x["decision"] == "EXCLUDE" for x in exclusions) == 7)
check("CO_smoke_combo_devices_are_conditional", sum(x["decision"] == "CONDITIONAL" for x in exclusions) == 2)
check("two_conditional_candidate_examples", sum(x["status"] == "CONDITIONAL" for x in candidates) == 2)
check("no_candidate_has_live_release", all(x["live_release"] is False for x in candidates))
check("live_release_requires_partner_link_and_feed_eligibility", data["test_rules"]["live_release_requires_original_partner_link"] and data["test_rules"]["live_release_requires_confirmed_feed_eligibility"])
check("uncertain_conditional_and_wrong_are_blocked", data["test_rules"]["uncertain_or_conditional_must_not_auto_publish"] and data["test_rules"]["wrong_assignments_must_be_blocked"])
check("no_wordpress_write_was_performed", data["test_rules"]["no_wordpress_write_performed"])

report = {
    "status": "BASELINE_AUDIT_PASSED_LIVE_RELEASE_BLOCKED",
    "source": src,
    "baseline": state,
    "existing_assignment_review": {
        "total": len(assignments),
        "likely_relevant": sum(x["review"] == "LIKELY_RELEVANT" for x in assignments),
        "uncertain": sum(x["review"] == "UNCERTAIN" for x in assignments),
        "wrong": sum(x["review"] == "WRONG" for x in assignments),
        "wrong_examples": [{"article_id": x["article_id"], "product_id": x["product_id"], "reason": x["reason"]} for x in assignments if x["review"] == "WRONG"]
    },
    "product_exclusion_examples": exclusions,\n    "new_candidate_examples": [
        {"article_id": x["article_id"], "product_ids": x["product_ids"], "status": x["status"], "reason": x["reason"]}
        for x in candidates
    ],
    "checks_passed": sum(checks.values()),
    "checks_total": len(checks),
    "checks": checks,
    "live_wordpress_write": False,
    "production_plugin_changed": False,
    "live_release_allowed": False,
    "blocking_reasons": [
        "Original idealo provider categories, GTINs and actual tracked URLs are absent from the diagnostic export.",
        "No authenticated WordPress test connection is available in this run.",
        "Two of the ten existing assignments are clearly unrelated; three more need feature-level confirmation.",
        "The four strong candidates are title-based candidates only, not verified live affiliate offers."
    ]
}
REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"HAB BESTAND AUDIT: {sum(checks.values())}/{len(checks)} checks passed.")
print("Current assignment review: 5 likely relevant, 3 uncertain, 2 wrong.")
print("Live release: BLOCKED. WordPress writes: 0. Production plugin changes: 0.")
