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
SOURCE_AUDIT = HERE / "hobby_trial" / "fixtures" / "KMULTI_REAL_ORIGINAL_SOURCE_AUDIT_20261121.json"
SOURCE_AUDIT_BYTES_SHA256 = "301cac754dc9c510c1eed29b5ad995752e46ad1f60d582143aae7b4da3732d72"
SOURCE_AUDIT_RUN = "https://github.com/hallo-netizen/k0-multiportal/actions/runs/44931906892"

LT_RUN = "https://github.com/hallo-netizen/k0-multiportal/actions/runs/44931783156"
SHARED_GENERAL_TEXT_VALUES = ROOT / "offline_rules" / "shared" / "GENERAL_TEXT_RULE_VALUES.json"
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
    inheritance=shared.get("general_text_rule_inheritance")
    require(isinstance(inheritance,dict) and inheritance == {
        "contract":"KMULTI_UNCHANGED_GENERAL_TEXT_RULES_INHERIT_V1",
        "values_path":"offline_rules/shared/GENERAL_TEXT_RULE_VALUES.json",
        "values_git_blob_sha":"ed5e058ffd76571b94c739dd1d85b482d24e4a65",
        "catalog_path":"offline_rules/shared/RULE_CATALOG.json",
        "catalog_git_blob_sha":"0c66a8589eac6081bbcb54bb0a1eb34e2de0d6ee",
        "scope":"COMMON_TEXT_FORMAT_AND_QUALITY_VALUES_NOT_FOREIGN_PORTAL_FACHREGELN",
        "k0_runtime_called":False,
        "portal_specific_format_override_allowed":False,
    }, "UNCHANGED_GENERAL_TEXT_RULE_INHERITANCE_REQUIRED")
    raw=SHARED_GENERAL_TEXT_VALUES.read_bytes()
    orig_sha=hashlib.sha1(b"blob "+str(len(raw)).encode("ascii")+bytes([0])+raw).hexdigest()
    require(orig_sha==inheritance["values_git_blob_sha"],
            "ORIGINAL_GENERAL_TEXT_VALUES_CHANGED")
    general=json.loads(raw)
    require(general.get("contract")=="K10_RULE_VALUES_V1" and
            isinstance(general.get("balance"),dict) and
            isinstance(general.get("ppm_parity"),dict) and
            isinstance(general.get("table"),dict),
            "COMPLETE_GENERAL_TEXT_RULE_VALUES_REQUIRED")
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
        require(fm == {
            "values_are":"SHARED_GENERAL_HARD_TEXT_RULES_INHERITED_UNCHANGED",
            "general_text_rule_inheritance":"05_GEMEINSAME_REGELN.json#general_text_rule_inheritance",
            "no_hobby_word_heading_link_list_table_or_conclusion_override":True,
        }, "HOBBY_FORMAL_OVERRIDE_FORBIDDEN:" + typ)
        profiles.append({
            "original_wordpress_type": typ,
            "original_kmulti_rulebook_id": rule_id,
            "source_file": "offline_rules/portal_bindings/hobby_depot/regelbuecher/" + file_name,
            "source_sha256": digest(book),
            "shared_rulebook_file": "offline_rules/portal_bindings/hobby_depot/regelbuecher/" + COMMON,
            "general_text_rule_reference": copy.deepcopy(fm),
            "own_type_rule_ids": [r["id"] for r in own],
            "source_book_status": book["status"],
            "profile_state": "CANDIDATE_UNAPPROVED_NO_121_RULE_EXECUTION",
        })
    require(len(own_ids) == 31 and len(set(own_ids)) == 31,
            "THIRTYONE_UNIQUE_TYPE_RULES_REQUIRED")
    require(not (set(own_ids) & {r["id"] for r in shared_rules}),
            "SHARED_TYPE_RULE_ID_DUPLICATION")
    active = load(ROOT / "offline_rules" / "OFFLINE_RULE_BINDINGS.json")
    hobby = active.get("portals", {}).get("hobby_depot", {})
    # The source profile is an editorial candidate even when genuine
    # draft-only live intake is active. Neither mode is a final QA PASS.
    offline=(active.get("production_enabled") is False and
             hobby.get("state") == "NO_VALUES_BLOCKED" and
             hobby.get("values_path") is None and
             hobby.get("article_types_approved") == [])
    live=(active.get("production_enabled") is True and
          active.get("mode") == "LIVE_HOBBY_WORDPRESS_DRAFT_ONLY" and
          hobby.get("state") == "LIVE_DRAFT_ENABLED" and
          set(hobby.get("article_types_approved",[])) == set(TYPES))
    require(active.get("publish_allowed") is False and (offline or live),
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
        "type_specific_rule_count_total": 31,
        "shared_hobby_rulebook_sha256": digest(shared),
        "general_text_values_source": "offline_rules/shared/GENERAL_TEXT_RULE_VALUES.json",
        "general_text_values_git_blob_sha": inheritance["values_git_blob_sha"],
        "unmodified_general_text_rule_values": general,
        "profiles": profiles,
        "approved_hobby_values": False,
        "real_facts_owner_approved": False,
        "full_121_owner_QA_executed": False,
        "trusted_QA_signer_approved": False,
        "writer_allowed": False,
        "publish_allowed": False,
        "wordpress_import_created": False,
    }

def three_original_faq_preflight(candidate, *, original=None, draft=None, review=None, language_report=None, source_owner_report=None):
    """Actual original 3 FAQ text *shape*; NEVER re-approve research/QA."""
    original = load(WP) if original is None else copy.deepcopy(original)
    draft = load(DRAFT) if draft is None else copy.deepcopy(draft)
    review = load(REVIEW) if review is None else copy.deepcopy(review)
    if source_owner_report is None:
        require(hashlib.sha256(SOURCE_AUDIT.read_bytes()).hexdigest() ==
                SOURCE_AUDIT_BYTES_SHA256, "EXISTING_SOURCE_OWNER_ARTIFACT_CHANGED")
        source_owner_report = load(SOURCE_AUDIT)
    else:
        source_owner_report = copy.deepcopy(source_owner_report)
    require(
        source_owner_report.get("contract") ==
            "KMULTI_HOBBY_SOURCE_EVIDENCE_PARAGRAPH_AUDIT_V1" and
        source_owner_report.get("status") ==
            "THIRTY_PARAGRAPHS_REVIEWED_ORIGINAL_QUOTES_MATCHED_NO_FINAL_RESEARCH_SIGNOFF" and
        source_owner_report.get("paragraphs_reviewed") == 30 and
        source_owner_report.get("distinct_original_sources_checked_once") == 10 and
        source_owner_report.get("real_source_excerpt_count") == 16 and
        source_owner_report.get("paragraph_kinds") == {
            "SOURCE_CONTEXT_REVIEWED":16,
            "PRACTICAL_GUIDANCE_NOT_EMPIRICAL_STATISTIC":11,
            "CONCLUSION_RESTATING_REVIEWED_POINTS":3,
        } and
        source_owner_report.get("research_complete") is False and
        source_owner_report.get("writer_allowed") is False and
        source_owner_report.get("publish_allowed") is False and
        source_owner_report.get("old_k0_called") is False and
        isinstance(source_owner_report.get("sources"), list) and
        len(source_owner_report["sources"]) == 10,
        "REAL_SOURCE_OWNER_RECEIPT_MISSING_OR_UNTRUSTWORTHY")
    validated_sources = {}
    for source in source_owner_report["sources"]:
        require(isinstance(source,dict) and
                isinstance(source.get("url"),str) and
                source["url"].startswith("https://") and
                isinstance(source.get("excerpt_count"),int) and
                source["excerpt_count"] >= 0 and
                isinstance(source.get("source_sha256"),str) and
                re.fullmatch("[0-9a-f]{64}",source["source_sha256"]) is not None and
                source.get("status") in (
                    "EXCERPTS_MATCHED_SEMANTIC_RESEARCH_APPROVAL_OPEN",
                    "SOURCE_RETRIEVED_NOT_FACT_CHECKED"),
                "REAL_SOURCE_OWNER_SITE_PROOF_INVALID")
        require(source["url"] not in validated_sources,
                "REAL_SOURCE_OWNER_DUPLICATE_ORIGIN")
        validated_sources[source["url"]] = source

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
    # Keep the general original quality values; do not accept Hobby overrides.
    horse = candidate["unmodified_general_text_rule_values"]
    require(horse.get("contract") == "K10_RULE_VALUES_V1" and
            horse.get("types", {}).get("FAQ") is not None,
            "UNCHANGED_GENERAL_SOURCE_INVALID")
    words_min = horse["balance"]["hard_total_words_min"]
    words_max = horse["balance"]["hard_total_words_max"]
    h2_min = horse["ppm_parity"]["content"]["minimum_h2"]
    rows = []
    all_sources = set()
    all_referenced_quotes = 0
    source_actual_counts = {url: 0 for url in validated_sources}
    review_kind_actual_counts = {
        "SOURCE_CONTEXT_REVIEWED":0,
        "PRACTICAL_GUIDANCE_NOT_EMPIRICAL_STATISTIC":0,
        "CONCLUSION_RESTATING_REVIEWED_POINTS":0,
    }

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
        targets_match = words_min <= word_count <= words_max and h2_count >= h2_min
        # Identify one grouped original author repair, never weaken general values.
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
            # Rule ID is shared, but the block VALUES belong to Hobby FAQ.
            "structure.required_blocks":{
                "type_owner":"HOBBY_FAQ",
                "hobby_type_structure_must_be_used":True,
                "not_a_proven_original_general_rule_failure":True,
            },
            "facts.trace_required":
              len(re.findall(r'class=["\\\']ppm-source-trace\\b', html, re.I)) <
              horse["global"]["source_trace"]["minimum_count"],
        }
        # Conditional original table rule requires the existing table owner;
        # no table in a draft alone does NOT establish a failed exception.
        original_table_policy=horse["table"]["presence_policy"]["FAQ"]
        require(original_table_policy=="REQUIRED_UNLESS_EXCEPTION",
                "ORIGINAL_GENERAL_TABLE_POLICY_DRIFT")
        roles["table.presence_policy"]={
            "original_policy":original_table_policy,
            "not_a_proven_individual_article_failure":True,
            "requires_original_exception_or_table_evidence":True,
        }

        for j,(actual_paragraph,review_paragraph) in enumerate(zip(
                paragraphs,proof.get("paragraphs", []))):
            require(isinstance(review_paragraph,dict) and
                    review_paragraph.get("paragraph_number") == j + 1,
                    "EXISTING_FACT_REVIEW_PARAGRAPH_ORDER_CHANGED:" + str(i))
            kind = review_paragraph.get("kind")
            require(kind in review_kind_actual_counts,
                    "EXISTING_FACT_REVIEW_UNKNOWN_PARAGRAPH_KIND:" + str(i))
            review_kind_actual_counts[kind] += 1
            excerpt_in_article = re.sub(r"\\s+", " ", unescape(
                re.sub(r"<[^>]*>", " ",actual_paragraph))).strip()
            quoted = re.sub(r"\\s+", " ", str(review_paragraph.get("article_quote") or "")).strip()
            require(quoted and quoted in excerpt_in_article,
                    "EXISTING_FACT_REVIEW_QUOTE_CHANGED_IN_ARTICLE:" + str(i)+":"+str(j+1))
            require(isinstance(review_paragraph.get("review_note"),str) and
                    bool(review_paragraph["review_note"].strip()),
                    "EXISTING_FACT_REVIEW_REASON_MISSING:" + str(i)+":"+str(j+1))
            if kind == "SOURCE_CONTEXT_REVIEWED":
                url = review_paragraph.get("source_url")
                require(url in validated_sources and
                        isinstance(review_paragraph.get("source_excerpt"),str) and
                        review_paragraph["source_excerpt"].strip(),
                        "EXISTING_FACT_REVIEW_SOURCE_PROOF_MISMATCH:" + str(i)+":"+str(j+1))
                source_actual_counts[url] += 1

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
            "own_editorial_targets_match": targets_match,
            "general_text_rules_author_repair_required": not targets_match or
                any(v for v in roles.values() if isinstance(v,bool)),
            "inherited_general_rule_deviations_REPAIR_OWNER_ONLY": roles,
            "source_excerpts_cited_in_existing_review": len(counted),
            "all_reviewed_paragraph_quotes_match_exact_current_html": True,
            "source_owner_receipt_real_original_sites_referenced": True,
            "source_retrieval_recheck_in_this_step": False,
            "real_semantic_facts_approved": False,
            "real_121_rule_QA_run": False,
            "article_authoring_approved": False,
        })
    require(all_referenced_quotes == 16,
            "EXISTING_SOURCE_REVIEW_COVERAGE_CHANGED")
    require(set(all_sources) == set(validated_sources),
            "EXISTING_ARTICLE_SOURCES_NOT_IDENTICAL_TO_REAL_OWNER_RECEIPT")
    require(all(source_actual_counts[url] == proof["excerpt_count"]
                for url,proof in validated_sources.items()),
            "REAL_OWNER_SOURCE_EXCERPT_COUNTS_DIFFER_FROM_ARTICLE_REVIEW")
    require(review_kind_actual_counts == source_owner_report["paragraph_kinds"],
            "REAL_OWNER_PARAGRAPH_TYPES_DIFFER_FROM_ARTICLE_REVIEW")

    return {
        "status": "3_REAL_FAQ_METADATA_AND_SOURCES_PASS_GENERAL_TEXT_AUTHOR_REPAIR_REQUIRED",
        "sample_count": 3,
        "source_list_unique_urls": len(all_sources),
        "earlier_evidenced_source_quotes": all_referenced_quotes,
        "research_complete": False,
        "actual_original_source_owner_receipt": {
            "original_real_github_run": SOURCE_AUDIT_RUN,
            "verified_byteidentical_source_audit": True,
            "source_report_sha256": SOURCE_AUDIT_BYTES_SHA256,
            "source_count": len(validated_sources),
            "reviewed_paragraphs": sum(review_kind_actual_counts.values()),
            "reviewed_source_quote_count": sum(source_actual_counts.values()),
            "all_quotes_in_same_article_and_paragraph": True,
            "all_original_source_excerpt_counts_match": True,
            "source_semantics_approved": False,
            "receipt_not_a_research_signoff": True,
        },
        "general_text_rules_inherited_unchanged": True,
        "general_text_source": "offline_rules/shared/GENERAL_TEXT_RULE_VALUES.json",
        "general_formal_deviations_not_individual_error_fixes": True,
        "one_original_author_repair_required": True,
        "general_rules_no_hobby_override": True,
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
    """Audit the native K-Multi 121-rule owner list, without K0 code access.

    K-Multi does not import, execute or inspect the legacy engine.
    This still does not claim a completed full QA or article release.
    """
    require(profile.get("contract") == CANDIDATE_CONTRACT and
            profile.get("status") == "FIVE_PROFILE_SOURCES_BOUND_ONE_CATALOG_QA_NOT_RUN",
            "HOBBY_PROFILE_CANDIDATE_REQUIRED")
    catalog = load(CATALOG)
    rules = catalog["rules"]
    require([r["id"] for r in rules] == profile["original_121_rule_ids"],
            "SINGLE_ORIGINAL_CATALOG_IDENTITY_CHANGED")
    # K0 code is not consulted, copied, imported, scanned or called by K-Multi.
    # Historic literal source-code comparisons are disabled intentionally.
    # The ONE native 121-rule catalog remains the only quality source.
    ids = {r["id"] for r in rules}
    old_reference_map = {rid: [] for rid in ids}
    files_scanned = 0
    prior = profile.get("original_three_FAQ_preflight")
    require(isinstance(prior, dict) and prior.get("sample_count") == 3 and
            prior.get("research_complete") is False and
            prior["previous_actual_LT68_owner_evidence"]["zero_open_findings"] is True,
            "REAL_PRIOR_LANGUAGE_RECEIPT_REQUIRED")
    deviations=[]
    for row in prior["rows"]:
        details=row["inherited_general_rule_deviations_REPAIR_OWNER_ONLY"]
        require(isinstance(details,dict) and len(details)==7 and
                row["general_text_rules_author_repair_required"] is True,
                "GENERAL_TEXT_AUTHOR_REPAIR_EVIDENCE_REQUIRED")
        actual={rid for rid,v in details.items() if isinstance(v,bool) and v is True}
        require(len(actual)==5 and actual<=ids and
                details["structure.required_blocks"]["type_owner"]=="HOBBY_FAQ" and
                details["structure.required_blocks"]["hobby_type_structure_must_be_used"] is True and
                details["table.presence_policy"]["original_policy"]==
                    "REQUIRED_UNLESS_EXCEPTION",
                "INHERITED_COMMON_RULES_NOT_CORRECTLY_BOUND")
        deviations.append(actual)
    deviation_set=set.intersection(*deviations)
    require(len(deviation_set)==5,"COMMON_GENERAL_AUTHOR_REPAIR_SCOPE_CHANGED")
    rows = []
    for rule in rules:
        rid = rule["id"]
        hard = rule["classification"] == "HARD"
        category = (
            "TARGET_GUIDANCE_NOT_A_PASS" if not hard else
            "CURRENT_REAL_LANGUAGE_EVIDENCE_ONLY_NOT_FINAL_QA" if
                  rid == "lt68.language_zero_unresolved" else
            "AUTHOR_REPAIR_REQUIRED_UNCHANGED_GENERAL_RULE_VALUES" if
                  rid in deviation_set else
            "HOBBY_ARTICLE_TYPE_STRUCTURE_OWNER_NOT_EXECUTED" if
                  rid == "structure.required_blocks" else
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
                 "AUTHOR_REPAIR_REQUIRED_UNCHANGED_GENERAL_RULE_VALUES"]) == 5,
            "QUALITY_AUDIT_COVERAGE_MISMATCH")
    result = {
        "contract": "KMULTI_HOBBY_OWNER_COVERAGE_AUDIT_NO_WRITER_RELEASE_V1",
        "source_121_rule_catalog_sha256": profile["shared_catalog_sha256"],
        "source_authority": "EXISTING_KMULTI_CATALOG_ONE_OWNER_PER_RULE",
        "rule_rows": rows,
        "total_rules": 121,
        "hard_rules": 114,
        "guidance_targets": 7,
        "inherited_general_formal_deviation_rule_ids": sorted(deviation_set),
        "hobby_FAQ_structure_rule_waits_for_existing_type_owner":True,
        "foreign_FAQ_required_blocks_never_inherited":True,
        "single_batch_author_repair_required": True,
        "all_general_rule_values_preserved": True,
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
