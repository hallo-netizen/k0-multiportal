"""Read-only, original-owner Hobby rule profile preflight.

Compiles FIVE existing Hobby editorial source books against ONE immutable shared
121-rule catalog. It does NOT approve, execute or replace 121 actual QA owners.
No hard PASS, research owner signoff, writer, original K0 or WordPress call.
"""
from __future__ import annotations

import argparse
import ast
import copy
import hashlib
from html import unescape
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "portal_auto"))
from kmulti_portal_entry import load_registry, verify_source, EntryBlocked

CANDIDATE_CONTRACT = "KMULTI_HOBBY_FIVE_EDITORIAL_PROFILES_ONE_121_CATALOG_V1"
RULE_DIR = ROOT / "offline_rules" / "portal_bindings" / "hobby_depot" / "regelbuecher"
CATALOG = ROOT / "offline_rules" / "shared" / "RULE_CATALOG.json"
REGISTRY = HERE / "portal_auto" / "KMULTI_PORTAL_REGISTRY.json"
WP = HERE / "portal_auto" / "fixtures" / "original_wordpress_hobby_3.json"
DRAFT = HERE / "hobby_trial" / "fixtures" / "kmulti_hobby_3_authored_faq.json"
REVIEW = HERE / "hobby_trial" / "HOBBY_3_FACT_REVIEW_20261121.json"
LT_EVIDENCE = HERE / "hobby_trial" / "fixtures" / "KMULTI_REAL_LT68_RESULT_20261121.json"
LT_ORIGINAL_BYTES_SHA256 = "9aa0241a3c7b7627c77460342c4ea6d878e32b2b50ca22b3d0b238f6ebbb78c9"
LT_RUN = "https://github.com/hallo-netizen/k0-multiportal/actions/runs/44931783156"
LEGACY_HORSE_REFERENCE_ONLY = ROOT / "offline_rules" / "pferdeatelier" / "RULE_VALUES.json"
TYPES = ("Beratung", "FAQ", "Pflege", "Vergleich", "Anleitung")
TYPE_IDS = (
    "HOBBY_RATGEBER_WISSEN", "HOBBY_FAQ", "HOBBY_PFLEGE",
    "HOBBY_VERGLEICH", "HOBBY_ANLEITUNG",
)
COMMON = "05_GEMEINSAME_REGELN.json"

class ProfileBlocked(ValueError):
    pass

def require(test, message):
    if not test:
        raise ProfileBlocked(message)

def load(path):
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise ProfileBlocked("SOURCE_FILE_NOT_READABLE:" + str(path)) from exc
    require(isinstance(data, dict), "JSON_OBJECT_REQUIRED")
    return data

def digest(obj):
    return hashlib.sha256(json.dumps(
        obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")).hexdigest()

def compile_candidate(*, root=ROOT, registry=None, catalog=None, books=None):
    """ONE manifest-derived view: no new article-type or hard-rule decision."""
    root = Path(root)
    registry = copy.deepcopy(registry) if registry is not None else load(REGISTRY)
    catalog = copy.deepcopy(catalog) if catalog is not None else load(CATALOG)
    if books is None:
        books = {p.name: load(p) for p in (RULE_DIR / COMMON, *(
            RULE_DIR / (rule_id + ".json") for rule_id in TYPE_IDS
        ))}
    else:
        books = copy.deepcopy(books)
    require(catalog.get("contract") == "K10_CENTRAL_RULE_CATALOG_V2",
            "ONE_SHARED_CATALOG_CONTRACT_INVALID")
    rules = catalog.get("rules")
    require(isinstance(rules, list) and len(rules) == 121, "121_CATALOG_INCOMPLETE")
    ids = [r.get("id") for r in rules]
    require(len(set(ids)) == 121 and all(isinstance(i, str) and i for i in ids),
            "CATALOG_RULE_ID_DUPLICATE_OR_MISSING")
    require(all(r.get("classification") in ("HARD", "TARGET") and
                isinstance(r.get("owner"), str) and r.get("owner") and
                isinstance(r.get("scope"), str) for r in rules),
            "SINGLE_ORIGINAL_OWNER_REQUIRED")
    hard = [r["id"] for r in rules if r["classification"] == "HARD"]
    guidance = [r["id"] for r in rules if r["classification"] == "TARGET"]
    require(len(hard) == 114 and len(guidance) == 7,
            "114_HARD_7_TARGET_CATALOG_EXPECTED")
    portal = [p for p in registry.get("portals", []) if p.get("id") == "hobby_depot"]
    require(len(portal) == 1, "EXACTLY_ONE_ORIGINAL_HOBBY_PORTAL")
    mapping = portal[0].get("article_type_bindings")
    require(isinstance(mapping, dict) and set(mapping) == set(TYPES) and
            tuple(mapping[t] for t in TYPES) == TYPE_IDS,
            "FIVE_ORIGINAL_MINI_TYPES_ONE_TO_ONE_REQUIRED")
    shared = books.get(COMMON)
    require(isinstance(shared, dict) and
            shared.get("status") == "EDITORIAL_DRAFT_ONLY_NOT_RUNTIME_APPROVED",
            "UNAUTHORIZED_SHARED_BOOK_STATE")
    shared_rules = shared.get("shared_rules")
    require(isinstance(shared_rules, list) and len(shared_rules) == 12 and
            len({r.get("id") for r in shared_rules if isinstance(r, dict)}) == 12,
            "TWELVE_SHARED_RULES_ONE_OWNER")
    require(all(r.get("owner") and r.get("rule") for r in shared_rules),
            "SHARED_OWNER_REQUIRED")
    profiles = []
    own_ids = []
    for typ, rule_id in zip(TYPES, TYPE_IDS):
        file_name = rule_id + ".json"
        book = books.get(file_name)
        require(isinstance(book, dict), "TYPE_BOOK_MISSING:" + typ)
        require(book.get("portal_id") == "hobby_depot" and
                book.get("wordpress_article_type") == typ and
                book.get("hobby_rulebook_id") == rule_id and
                book.get("original_wordpress_type_is_authority") is True,
                "ORIGINAL_HOBBY_TYPE_OR_ID_CHANGED:" + typ)
        require(book.get("status") == "HOBBY_EDITORIAL_DRAFT_COMPLETE_NOT_ACTIVATED",
                "UNAUTHORIZED_TYPE_BOOK_STATE:" + typ)
        require(book.get("shared_hobby_policy_ref") == COMMON,
                "SHARED_RULES_NOT_SINGLE_REFERENCE:" + typ)
        own = book.get("additional_type_rules")
        require(isinstance(own, list) and own and all(
            isinstance(r, dict) and r.get("id") and r.get("owner") and r.get("rule")
            for r in own), "TYPE_SPECIFIC_RULES_MISSING:" + typ)
        own_ids.extend(r["id"] for r in own)
        fm = book.get("format_guidance")
        require(isinstance(fm, dict) and
                fm.get("values_are") ==
                   "HOBBY_EDITORIAL_TARGETS_NOT_AUTOMATIC_RUNTIME_HARD_LIMITS" and
                all(isinstance(fm.get(k), list) and len(fm[k]) == 2 and
                    all(type(x) is int for x in fm[k]) and
                    0 < fm[k][0] < fm[k][1] for k in ("words", "h2")),
                "UNAPPROVED_HARD_VALUES_OR_INVALID_TARGETS:" + typ)
        profiles.append({
            "original_wordpress_type": typ,
            "original_kmulti_rulebook_id": rule_id,
            "source_file": "offline_rules/portal_bindings/hobby_depot/regelbuecher/" + file_name,
            "source_sha256": digest(book),
            "shared_rulebook_file": "offline_rules/portal_bindings/hobby_depot/regelbuecher/" + COMMON,
            "editorial_targets_ONLY": copy.deepcopy(fm),
            "own_type_rule_ids": [r["id"] for r in own],
            "source_book_status": book["status"],
            "profile_state": "CANDIDATE_UNAPPROVED_NO_121_RULE_EXECUTION",
        })
    require(len(own_ids) == 25 and len(set(own_ids)) == 25,
            "TWENTYFIVE_UNIQUE_TYPE_RULES_REQUIRED")
    require(not (set(own_ids) & {r["id"] for r in shared_rules}),
            "SHARED_TYPE_RULE_ID_DUPLICATION")
    active = load(ROOT / "offline_rules" / "OFFLINE_RULE_BINDINGS.json")
    hobby = active.get("portals", {}).get("hobby_depot", {})
    require(active.get("production_enabled") is False and
            active.get("publish_allowed") is False and
            hobby.get("state") == "NO_VALUES_BLOCKED" and
            hobby.get("values_path") is None and
            hobby.get("article_types_approved") == [],
            "PRODUCTION_APPROVAL_UNEXPECTED")
    return {
        "contract": CANDIDATE_CONTRACT,
        "status": "FIVE_PROFILE_SOURCES_BOUND_ONE_CATALOG_QA_NOT_RUN",
        "portal_id": "hobby_depot",
        "authoritative_type_owner": "ORIGINAL_WORDPRESS_MINI_THROUGH_EXISTING_KMULTI_REGISTRY",
        "shared_catalog_file": "offline_rules/shared/RULE_CATALOG.json",
        "shared_catalog_sha256": digest(catalog),
        "original_121_rule_ids": ids,
        "original_121_rule_owners": {r["id"]: r["owner"] for r in rules},
        "rule_scopes": {
            scope: [r["id"] for r in rules if r["scope"] == scope]
            for scope in ("ARTICLE", "PACKAGE_INTEGRITY", "SYSTEM")
        },
        "hard_rule_ids_NOT_RUN": hard,
        "guidance_rule_ids_NOT_A_HARD_PASS": guidance,
        "hard_qa_passes_claimed": 0,
        "shared_rule_count_once": 12,
        "type_specific_rule_count_total": 25,
        "shared_hobby_rulebook_sha256": digest(shared),
        "profiles": profiles,
        "approved_hobby_values": False,
        "real_facts_owner_approved": False,
        "full_121_owner_QA_executed": False,
        "trusted_QA_signer_approved": False,
        "writer_allowed": False,
        "publish_allowed": False,
        "wordpress_import_created": False,
    }

def three_original_faq_preflight(candidate, *, original=None, draft=None, review=None, language_report=None):
    """Actual original 3 FAQ text *shape*; NEVER re-approve research/QA."""
    original = load(WP) if original is None else copy.deepcopy(original)
    draft = load(DRAFT) if draft is None else copy.deepcopy(draft)
    review = load(REVIEW) if review is None else copy.deepcopy(review)
    if language_report is None:
        require(hashlib.sha256(LT_EVIDENCE.read_bytes()).hexdigest() ==
                LT_ORIGINAL_BYTES_SHA256,
                "REAL_LANGUAGE_GITHUB_ARTIFACT_COPY_CHANGED")
        language_report = load(LT_EVIDENCE)
    else:
        language_report = copy.deepcopy(language_report)
    require(language_report.get("contract") == "KMULTI_INDEPENDENT_LT68_BATCH_V1" and
            language_report.get("engine") == "LanguageTool 6.8" and
            language_report.get("jar_sha256") ==
                "2122882e800d312a0543d895c56c0a84a9bb131c9b9846efd8fc033129353ae8" and
            language_report.get("status") == "PASS" and
            language_report.get("article_count") == 3 and
            language_report.get("java_process_count") == 1 and
            language_report.get("release_allowed") is False and
            language_report.get("run_kind") == "REAL_LANGUAGE_DIAGNOSTIC_NOT_RELEASE" and
            isinstance(language_report.get("items"), list) and
            len(language_report["items"]) == 3,
            "REAL_LANGUAGE_OWNER_EVIDENCE_INVALID")

    try:
        routing = verify_source(original, load(REGISTRY))
    except EntryBlocked as exc:
        raise ProfileBlocked("ORIGINAL_WORDPRESS_RECEIPT_NOT_ACCEPTED") from exc
    require(routing.get("portal_id") == "hobby_depot" and
            routing.get("original_item_count") == 3 and
            len(draft.get("articles", [])) == 3 and
            len(review.get("articles", [])) == 3,
            "ONLY_CURRENT_3_REAL_FAQ_SAMPLE_SUPPORTED")
    require(review.get("research_complete") is False,
            "ORIGINAL_RESEARCH_APPROVAL_STATUS_MUST_NOT_BE_FORGED")
    faq = next(x for x in candidate["profiles"]
               if x["original_wordpress_type"] == "FAQ")
    words_min, words_max = faq["editorial_targets_ONLY"]["words"]
    h2_min, h2_max = faq["editorial_targets_ONLY"]["h2"]
    horse = load(LEGACY_HORSE_REFERENCE_ONLY)
    require(horse.get("contract") == "K10_RULE_VALUES_V1" and
            horse.get("types", {}).get("FAQ") is not None,
            "ORIGINAL_REFERENCE_CONTEXT_CHANGED")
    rows = []
    all_sources = set()
    all_referenced_quotes = 0
    for i, (bound, art, proof) in enumerate(zip(
            routing["items"], draft["articles"], review["articles"])):
        original_row = original["k0_intake"]["items"][i]
        linked = original["word_press_order_receipt"]["items"][i]
        lt = language_report["items"][i]
        require(lt.get("article_id") == linked["article_id"] and
                lt.get("engine") == "LanguageTool 6.8" and
                lt.get("jar_sha256") == language_report["jar_sha256"] and
                lt.get("status") == "PASS" and
                lt.get("unresolved_findings") == 0 and
                lt.get("findings") == [],
                "REAL_LANGUAGE_PER_ARTICLE_PROOF_INVALID:" + str(i))
        require(bound["article_type_id"] == "HOBBY_FAQ" and
                original_row["article_type"] == "FAQ" and
                art.get("article_id") == linked["article_id"] and
                proof.get("article_id") == linked["article_id"] and
                art.get("original_five_fields") == original_row,
                "FAQ_ORIGINAL_ARTICLE_IDENTITY_CHANGED:" + str(i))
        html = art.get("html")
        require(isinstance(html, str) and html.startswith("<article") and
                html.rstrip().endswith("</article>"),
                "ORIGINAL_ARTICLE_BODY_MISSING:" + str(i))
        require(hashlib.sha256(html.encode("utf-8")).hexdigest() ==
                lt.get("article_html_sha256"),
                "REAL_LT68_ARTICLE_HTML_HASH_MISMATCH:" + str(i))
        plain = unescape(re.sub(r"<[^>]*>", " ", html))
        word_count = len(re.findall(r"\b[\wÄÖÜäöüß-]+\b", plain))
        h2_count = len(re.findall(r"<h2\b", html, re.I))
        paragraphs = re.findall(r"<p(?:\s[^>]*)?>(.*?)</p>", html, re.I | re.S)
        targets_match = words_min <= word_count <= words_max and h2_min <= h2_count <= h2_max
        require(targets_match, "ORIGINAL_FAQ_EDITORIAL_TARGET_DRIFT:" + str(i))
        # Read-only DIAGNOSTIC: these are HORSE K0 fields. They must never
        # silently become Hobby decisions or a second content quality gate.
        horse_legacy = horse["ppm_parity"]["content"]
        roles = {
            "words.hard_total_range":
              not (horse["balance"]["hard_total_words_min"] <= word_count
                   <= horse["balance"]["hard_total_words_max"]),
            "structure.h2_floor": h2_count < horse_legacy["minimum_h2"],
            "structure.paragraph_floor":
              len(paragraphs) < horse_legacy["minimum_paragraphs"],
            "links.visible_exact":
              len(re.findall(r"<a\\b", html, re.I)) !=
              horse["global"]["visible_links_exact"],
            "structure.required_blocks":
              not all(('data-block="' + name + '"') in html
                      for name in horse["types"]["FAQ"]["required_blocks"]),
            "facts.trace_required":
              len(re.findall(r'class=["\\\']ppm-source-trace\\b', html, re.I)) <
              horse["global"]["source_trace"]["minimum_count"],
        }
        # A conditional old "REQUIRED_UNLESS_EXCEPTION" table versus Hobby
        # "Keine Pflichttabelle" is a policy collision, NOT a proof the
        # particular FAQ needs a table.
        horse_table_policy = horse["table"]["presence_policy"]["FAQ"]
        hobby_table_policy = faq["editorial_targets_ONLY"]["tables"]
        require(horse_table_policy == "REQUIRED_UNLESS_EXCEPTION" and
                hobby_table_policy == "Keine Pflichttabelle.",
                "BASELINE_VS_HOBBY_POLICY_UNEXPECTED")
        roles["table.presence_policy"] = {
            "collision": True,
            "not_a_current_article_failure": True,
            "horse_only": horse_table_policy,
            "hobby_only": hobby_table_policy,
        }
        counted = [p for p in proof.get("paragraphs", [])
                   if p.get("kind") == "SOURCE_CONTEXT_REVIEWED"]
        require(len(paragraphs) == len(proof.get("paragraphs", [])) and
                len(counted) >= 1, "FAQ_SOURCE_PARAGRAPH_COUNT_CHANGED:" + str(i))
        sources = art.get("sources", [])
        require(isinstance(sources, list) and len(set(sources)) == len(sources) and
                all(isinstance(s, str) and s.startswith("https://") for s in sources),
                "ARTICLE_SOURCE_LIST_INVALID:" + str(i))
        require(all(x["source_url"] in sources for x in counted),
                "RESEARCH_QUOTE_NOT_IN_ORIGINAL_SOURCE_LIST:" + str(i))
        all_sources.update(sources)
        all_referenced_quotes += len(counted)
        rows.append({
            "article_id": linked["article_id"],
            "original_type": "FAQ",
            "title": original_row["title"],
            "unchanged_original_five_fields": copy.deepcopy(original_row),
            "article_html_sha256": hashlib.sha256(html.encode("utf-8")).hexdigest(),
            "actual_language_owner_status": "PASS_ON_CURRENT_EXACT_HTML",
            "actual_language_owner_rule_id": "lt68.language_zero_unresolved",
            "actual_language_owner_open_findings": 0,
            "visible_word_count": word_count,
            "h2_count": h2_count,
            "paragraph_count": len(paragraphs),
            "own_editorial_targets_match": True,
            "read_only_horse_K0_mismatch_diagnostic_NOT_HOBBY_QA": roles,
            "source_excerpts_cited_in_existing_review": len(counted),
            "source_retrieval_recheck_in_this_step": False,
            "real_semantic_facts_approved": False,
            "real_121_rule_QA_run": False,
            "article_authoring_approved": False,
        })
    require(len(all_sources) == 10 and all_referenced_quotes == 16,
            "EXISTING_SOURCE_REVIEW_COVERAGE_CHANGED")
    return {
        "status": "3_REAL_FAQ_METADATA_AND_EDITORIAL_TARGETS_CHECKED_NOT_APPROVED",
        "sample_count": 3,
        "source_list_unique_urls": len(all_sources),
        "earlier_evidenced_source_quotes": all_referenced_quotes,
        "research_complete": False,
        "legacy_horse_values_never_imported_or_enforced": True,
        "legacy_horse_reference_only": "offline_rules/pferdeatelier/RULE_VALUES.json",
        "cross_portal_policy_conflicts_per_article": 7,
        "legacy_diagnostics_approve_no_hobby_rule": True,
        "previous_actual_LT68_owner_evidence": {
            "verified_unchanged_byte_copy": True,
            "file_sha256": LT_ORIGINAL_BYTES_SHA256,
            "actual_source_run": LT_RUN,
            "owner_rule_id": "lt68.language_zero_unresolved",
            "article_count": 3,
            "all_current_html_hashes_match": True,
            "zero_open_findings": True,
            "proof_is_NOT_a_signed_final_QA_certificate": True,
        },
        "hard_rules_executed_as_121_QA": 0,
        "wordpress_release_allowed": False,
        "rows": rows,
    }

def qa_rule_owner_readiness(profile, *, legacy_engine_dir=None):
    """Read-only audit of actual 121 owner identities and verified legacy code.

    Code literals show only a historic implementation REFERENCE, never an
    executed Hobby rule. This DOES NOT run the horse K0 checker, reinterpret
    old hard limits, establish fact approval or certify any real QA PASS.
    """
    require(profile.get("contract") == CANDIDATE_CONTRACT and
            profile.get("status") == "FIVE_PROFILE_SOURCES_BOUND_ONE_CATALOG_QA_NOT_RUN",
            "HOBBY_PROFILE_CANDIDATE_REQUIRED")
    catalog = load(CATALOG)
    rules = catalog["rules"]
    require([r["id"] for r in rules] == profile["original_121_rule_ids"],
            "SINGLE_ORIGINAL_CATALOG_IDENTITY_CHANGED")
    d = legacy_engine_dir or (HERE / "original_engine_verified" / "engine")
    d = Path(d)
    require(d.is_dir(), "VERIFIED_K0_REFERENCE_DIRECTORY_MISSING")
    ids = {r["id"] for r in rules}
    old_reference_map = {r["id"]: [] for r in rules}
    files_scanned = 0
    for path in sorted(d.glob("*.py")):
        try:
            source = path.read_text(encoding="utf-8")
            parsed = ast.parse(source, filename=str(path))
        except (OSError, SyntaxError) as ex:
            raise ProfileBlocked("LEGACY_REFERENCE_UNREADABLE:" + path.name) from ex
        files_scanned += 1
        referenced = {node.value for node in ast.walk(parsed)
                      if isinstance(node, ast.Constant) and
                      isinstance(node.value, str) and node.value in ids}
        for rule_id in referenced:
            old_reference_map[rule_id].append(path.name)
    require(files_scanned >= 20, "OLD_K0_REFERENCE_INCOMPLETE")
    prior = profile.get("original_three_FAQ_preflight")
    require(isinstance(prior, dict) and prior.get("sample_count") == 3 and
            prior.get("research_complete") is False and
            prior["previous_actual_LT68_owner_evidence"]["zero_open_findings"] is True,
            "REAL_PRIOR_LANGUAGE_RECEIPT_REQUIRED")
    conflicts = []
    for row in prior["rows"]:
        details = row["read_only_horse_K0_mismatch_diagnostic_NOT_HOBBY_QA"]
        require(isinstance(details, dict) and len(details) == 7,
                "SEVEN_PROVEN_LEGACY_COLLISIONS_REQUIRED")
        require(all((bool(value) if isinstance(value, bool)
                     else value.get("collision") is True)
                    for value in details.values()), "LEGACY_CONFLICT_NOT_PROVEN_FOR_EACH_ARTICLE")
        conflicts.append(set(details))
    collision_set = set.intersection(*conflicts)
    require(len(collision_set) == 7 and collision_set <= ids,
            "SEVEN_CATALOG_CONFLICTS_INVALID")
    rows = []
    for rule in rules:
        rid = rule["id"]
        hard = rule["classification"] == "HARD"
        category = (
            "TARGET_GUIDANCE_NOT_A_PASS" if not hard else
            "CURRENT_REAL_LANGUAGE_EVIDENCE_ONLY_NOT_FINAL_QA" if
                  rid == "lt68.language_zero_unresolved" else
            "HOBBY_SPECIFIC_HARD_POLICY_VALUES_NOT_APPROVED" if
                  rid in collision_set else
            "ORIGINAL_HOBBY_OWNER_CHECK_NOT_EXECUTED"
        )
        rows.append({
            "rule_id": rid,
            "classification": rule["classification"],
            "scope": rule["scope"],
            "stage": rule["check_stage"],
            "one_original_owner": rule["owner"],
            "status": category,
            "original_K0_legacy_code_exact_id_literals_in": old_reference_map[rid],
            "legacy_reference_is_executable_Hobby_QA": False,
            "original_hobby_actual_121_qa_pass": False,
        })
    require(len(rows) == 121 and
            len([r for r in rows if r["classification"] == "HARD"]) == 114 and
            len([r for r in rows if r["status"] ==
                 "HOBBY_SPECIFIC_HARD_POLICY_VALUES_NOT_APPROVED"]) == 7,
            "QUALITY_AUDIT_COVERAGE_MISMATCH")
    result = {
        "contract": "KMULTI_HOBBY_OWNER_COVERAGE_AUDIT_NO_WRITER_RELEASE_V1",
        "source_121_rule_catalog_sha256": profile["shared_catalog_sha256"],
        "source_authority": "EXISTING_KMULTI_CATALOG_ONE_OWNER_PER_RULE",
        "rule_rows": rows,
        "total_rules": 121,
        "hard_rules": 114,
        "guidance_targets": 7,
        "seven_old_cross_portal_hard_value_conflicts": sorted(collision_set),
        "actual_LanguageTool_6_8_three_original_articles_PASS": True,
        "actual_LanguageTool_is_not_signed_full_QA": True,
        "legacy_K0_Python_files_read_only": files_scanned,
        "legacy_exact_id_literals_found_in_original_K0_reference": sum(
            bool(v) for v in old_reference_map.values()),
        "legacy_exact_id_literals_NOT_found_in_original_K0_reference": sum(
            not bool(v) for v in old_reference_map.values()),
        "absence_of_exact_literal_does_not_prove_rule_unimplemented": True,
        "actual_complete_Hobby_121_rule_QA_executed": False,
        "actual_114_hard_rule_owner_receipts_all_signed_and_PASSED": False,
        "writer_allowed": False,
        "publish_allowed": False,
        "wordpress_import_file_created": False,
    }
    return result


def produce():
    profile = compile_candidate()
    profile["original_three_FAQ_preflight"] = three_original_faq_preflight(profile)
    profile["actual_121_owner_readiness_audit"] = qa_rule_owner_readiness(profile)
    return profile

def main():
    p = argparse.ArgumentParser(description="Hobby QA source profile candidate only")
    p.add_argument("--output", required=True)
    a = p.parse_args()
    data = produce()
    out = Path(a.output)
    out.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": data["status"],
        "original_type_profiles": len(data["profiles"]),
        "shared_catalog_rules": len(data["original_121_rule_ids"]),
        "hard_rules_not_run": len(data["hard_rule_ids_NOT_RUN"]),
        "original_FAQ_articles_sampled": data["original_three_FAQ_preflight"]["sample_count"],
        "qa_approved": False,
        "output_is_wordpress_import": False,
    }, ensure_ascii=False))

if __name__ == "__main__":
    main()
