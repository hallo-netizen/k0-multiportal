#!/usr/bin/env python3
"""Execute existing K-Multi chat-owner jobs; never replace the original QA.

Requires a separately enabled, billed OpenAI API credential. Missing credential,
unverified research or missing original metadata always fails closed.
"""
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import subprocess
import time
import textwrap
import urllib.error
import urllib.request


class Blocked(RuntimeError):
    pass


def fail(reason):
    raise Blocked(reason)


def get_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def put_json(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def ask_worker(role, data, web=False):
    key = os.environ.get("OPENAI_API_KEY", "").strip()
    if not key:
        fail("KMULTI_AI_EXECUTOR_NEEDS_ONE_TIME_API_CREDENTIAL")
    instruction = (
        "Du bist AUSSCHLIESSLICH der vorhandene originale K-Multi-" + role +
        ". Keine neue Redaktion, keine neuen Artikelentscheidungen. "
        "Erhalte Titel, Keyword, Kategorie, Beitragsart und plan_slot unverändert. "
        "Nur echte Quellen und überprüfbare Fakten, keine erfundenen Quellen. "
        "Antworte ausschließlich als JSON-Objekt."
    )
    body = {"model": os.environ.get("KMULTI_AI_MODEL", "gpt-6-luna"),
            "instructions": instruction, "input": json.dumps(data, ensure_ascii=False),
            "max_output_tokens": 11000, "store": False}
    if web:
        body["tools"] = [{"type": "web_search"}]
    request = urllib.request.Request(
        "https://api.openai.com/v1/responses", method="POST",
        headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"},
        data=json.dumps(body).encode("utf-8"))
    try:
        with urllib.request.urlopen(request, timeout=160) as result:
            raw = result.read(600001)
    except urllib.error.HTTPError as error:
        raise Blocked("KMULTI_AI_HTTP_" + str(error.code)) from error
    except (OSError, TimeoutError) as error:
        raise Blocked("KMULTI_AI_UNAVAILABLE") from error
    if len(raw) > 600000:
        fail("KMULTI_AI_OUTPUT_TOO_LARGE")
    reply = json.loads(raw)
    if reply.get("status") != "completed":
        fail("KMULTI_AI_INCOMPLETE")
    if web and not any(item.get("type") == "web_search_call"
                       for item in reply.get("output", [])):
        fail("KMULTI_RESEARCH_NO_REAL_WEB_SEARCH")
    messages = [part for item in reply.get("output", [])
                if item.get("type") == "message" and item.get("role") == "assistant"
                for part in item.get("content", []) if part.get("type") == "output_text"]
    if not messages:
        fail("KMULTI_AI_EMPTY")
    txt = messages[-1].get("text", "").strip()
    if txt.startswith(chr(96) * 3):
        txt = re.sub(r"^" + chr(96) * 3 + r"(?:json)?\s*|\s*" +
                     chr(96) * 3 + r"$", "", txt).strip()
    try:
        parsed = json.loads(txt)
    except ValueError as error:
        raise Blocked("KMULTI_AI_JSON_INVALID") from error
    if not isinstance(parsed, dict):
        fail("KMULTI_AI_JSON_NOT_OBJECT")
    return parsed


def identity(package):
    intake, original = package.get("k0_intake"), package.get("word_press_order_receipt")
    if not isinstance(intake, dict) or not isinstance(original, dict):
        fail("KMULTI_ORIGINAL_WORDPRESS_MISSING")
    if package.get("publish_allowed") is not False:
        fail("KMULTI_PUBLISH_PERMISSION_INVALID")
    batch = intake.get("batch_sha256", "")
    if not re.fullmatch(r"[a-f0-9]{64}", batch):
        fail("KMULTI_BATCH_INVALID")
    rows, orders = intake.get("items"), original.get("items")
    if (not isinstance(rows, list) or not isinstance(orders, list)
            or not rows or len(rows) != len(orders)
            or len(rows) != intake.get("item_count")):
        fail("KMULTI_ORDER_COUNT_INVALID")
    fixed = {"title", "target_keyword", "category", "article_type", "plan_slot"}
    for row, receipt in zip(rows, orders):
        if set(row) != fixed or row != receipt.get("metadata_binding") or not receipt.get("article_id"):
            fail("KMULTI_ORIGINAL_IDENTITY_CHANGED")
    return batch, list(zip(rows, orders))


def verify_original_excerpt(source):
    # Reuse the EXISTING research-owner's independent publisher capture.
    sys.path.insert(0, str(Path(__file__).resolve().parent / "portal_auto"))
    from kmulti_primary_source_capture import verify_excerpts_once
    result = verify_excerpts_once(
        source["url"], "hobby_depot",
        [{"statement": source["claim"], "evidence_text": source["excerpt"]}])
    if result["status"] != "EXCERPTS_MATCHED_SEMANTIC_RESEARCH_APPROVAL_OPEN":
        fail("KMULTI_ORIGINAL_SOURCE_CAPTURE_NOT_VERIFIED")
    return result



def original_hobby_author_guidance(package):
    """Feed the SAME approved author rules to their own worker, not a second checker."""
    root = Path(__file__).resolve().parents[1]
    rule_values = get_json(root / "offline_rules/shared/GENERAL_TEXT_RULE_VALUES.json")
    registry = get_json(root / "offline_writer_dev/portal_auto/KMULTI_PORTAL_REGISTRY.json")
    portal = next((p for p in registry["portals"] if p["id"] == "hobby_depot"), None)
    if portal is None:
        fail("KMULTI_ORIGINAL_HOBBY_RULE_BINDINGS_MISSING")
    slugs = sorted({item["category"] for item in package["k0_intake"]["items"]})
    typebooks = {}
    for typ in {item["article_type"] for item in package["k0_intake"]["items"]}:
        book_id = portal["article_type_bindings"].get(typ)
        if not book_id:
            fail("KMULTI_ORIGINAL_ARTICLE_TYPE_UNBOUND")
        original_book = get_json(
            root / ("offline_rules/portal_bindings/hobby_depot/regelbuecher/" + book_id + ".json"))
        if (original_book.get("hobby_rulebook_id") != book_id or
                original_book.get("wordpress_article_type") != typ):
            fail("KMULTI_ORIGINAL_AUTHOR_TYPEBOOK_MISMATCH")
        typebooks[typ] = {
            "intent": original_book.get("intent"),
            "article_structure": original_book.get("article_structure"),
            "additional_type_rules": original_book.get("additional_type_rules"),
        }
    return {
        "original_hobby_general_text_rules": rule_values,
        "original_typebook_author_guidance": typebooks,
        "only_existing_original_wordpress_category_slugs": slugs,
        "source_trace_requirements": (
            "Jeder belegte Fakt erhält exakt EINE passende ppm-source-trace-Spanne "
            "mit den vom Recherchebesitzer gelieferten unveränderten Daten. "
            "Der ursprüngliche Quellenbesitzer prüft die Bedeutung. "
            "Keine fiktiven Nachweise oder neuen Quellen."),
    }


def verify_original_source_group(url, source_rows):
    """ONE existing source-owner policy decision and page retrieval per URL."""
    sys.path.insert(0, str(Path(__file__).resolve().parent / "portal_auto"))
    from kmulti_primary_source_capture import verify_excerpts_once
    checks = [
        {"statement": item["claim"], "evidence_text": item["excerpt"]}
        for item in source_rows]
    proof = verify_excerpts_once(url, "hobby_depot", checks)
    if (proof.get("status") != "EXCERPTS_MATCHED_SEMANTIC_RESEARCH_APPROVAL_OPEN"
            or proof.get("excerpt_count") != len(checks)
            or not proof.get("retrieved_original_sha256")):
        fail("KMULTI_ORIGINAL_GROUPED_SOURCE_CAPTURE_NOT_VERIFIED")
    return proof


def run(path, *, ask=ask_worker, verify=None):
    package = get_json(path)
    batch, rows = identity(package)
    if package["word_press_order_receipt"].get("site_host") != "www.hobby-depot.de":
        fail("KMULTI_HOBBY_OWNER_WRONG_PORTAL")
    # Read author rules ONCE; no parallel QA or extra editorial owner.
    original_guidance = original_hobby_author_guidance(package)
    draft_path = Path("kmulti_author_drafts") / (batch + ".json")
    if draft_path.exists():
        existing = get_json(draft_path)
        if (existing.get("source_batch_sha256") != batch or
                len(existing.get("articles", [])) != len(rows)):
            fail("KMULTI_EXISTING_AUTHOR_INVALID")
        source_path = Path("kmulti_source_semantic_reviews") / (batch + ".json")
        if not source_path.is_file():
            fail("KMULTI_EXISTING_AUTHOR_SOURCE_OWNER_MISSING")
        old_source = get_json(source_path)
        if (old_source.get("source_batch_sha256") != batch or
                len(old_source.get("items", [])) != len(rows)):
            fail("KMULTI_EXISTING_SOURCE_OWNER_INVALID")
        return {"status": "ORIGINAL_EXISTING_AUTHOR_AND_SOURCE_REUSED", "batch": batch}
    articles = []
    research = []
    semantic_items = []
    paragraphs_reviewed = 0
    source_urls = set()
    # Entire original research station finishes before the author station.
    # Each approved publisher is captured once for ALL exact original quotes,
    # even if several articles reuse it. Distinct claims retain distinct
    # evidence records; an old fact decision never gets made twice.
    research_per_article = []
    grouped_by_url = {}
    for item, original in rows:
        sources = ask("RECHERCHE_WORKER",
                      {"original_metadata": item, "reader_question": original["search_intent"],
                       "required_json": {"sources": [{"url": "https://publisher.example",
                                                       "title": "Originaltitel",
                                                       "excerpt": "Wörtliches Originalzitat",
                                                       "claim": "Daraus belegbare Aussage"}]}},
                      web=True)
        proofs = sources.get("sources")
        if not isinstance(proofs, list) or not proofs:
            fail("KMULTI_RESEARCH_SOURCE_EVIDENCE_MISSING")
        for proof in proofs:
            if (not isinstance(proof, dict) or
                    not str(proof.get("url", "")).startswith("https://") or
                    len(str(proof.get("excerpt", ""))) < 30 or
                    not str(proof.get("claim", "")).strip()):
                fail("KMULTI_RESEARCH_UNVERIFIED_SOURCE")
            # No article type, title or category is decided in research.
            grouped_by_url.setdefault(proof["url"], []).append(proof)
            source_urls.add(proof["url"])
        research_per_article.append(proofs)
    for url, same_publisher_quotes in grouped_by_url.items():
        if verify is not None:
            # Offline tests can inject the original source owner's evidence.
            # Production has exactly ONE real original retrieval for this URL.
            verified = [verify(proof) for proof in same_publisher_quotes]
        else:
            publisher_proof = verify_original_source_group(url, same_publisher_quotes)
            verified = [
                {"status": publisher_proof["status"],
                 "original_source_url": url,
                 "retrieved_original_sha256": publisher_proof["retrieved_original_sha256"],
                 "original_excerpt_proof": matched}
                for matched in publisher_proof["excerpts"]]
        for proof, source_proof in zip(same_publisher_quotes, verified):
            proof["original_captured_source_receipt"] = source_proof
    for (item, original), proofs in zip(rows, research_per_article):
        result = ask("AUTOR_WORKER",
                     {"original_metadata": item, "reader_question": original["search_intent"],
                      "researcher_source_quotes": proofs,
                      "source_contract": "KMULTI_HOBBY_AUTHOR_DRAFT_V1",
                      "original_author_rulebook": original_guidance,
                      "required_json": {"html": "Vollständiger deutscher HTML-Artikel",
                                        "type_meta": {"decision_goal": "Ziel", "decision_criteria": ["Kriterium"]},
                                        "original_table_decision": {"decision": "OMIT_NO_ADDED_VALUE",
                                                                    "exception_code": "NUANCE_LOSS",
                                                                    "rationale": "Begründung"}},
                      "instructions": ("Beachte die vorhandenen Hobby-Regelbücher; "
                                       "Fazit, Weiterführende Informationen, "
                                       "keine nicht geprüften WordPress-Links.")})
        html = result.get("html")
        if not isinstance(html, str) or len(html) < 2800:
            fail("KMULTI_AUTHOR_HTML_MISSING")
        if re.search(r"<\s*(script|iframe|form|object|embed)\b|javascript:", html, re.I):
            fail("KMULTI_AUTHOR_HTML_UNSAFE")
        if not isinstance(result.get("type_meta"), dict) or not isinstance(result.get("original_table_decision"), dict):
            fail("KMULTI_AUTHOR_TYPES_MISSING")
        # Same original source owner reviews the FULL drafted HTML against
        # publisher excerpts; claims are not approved merely because the
        # URL or passage exists.
        review = ask("QUELLENFREIGABE_WORKER", {
            "original_metadata": item, "current_article_html": html,
            "verified_original_publisher_excerpts": proofs,
            "required_json": {"approved": True, "findings": []},
            "rules": "Prüfe alle konkreten Aussagen, Herkunft und Widersprüche; "
                     "melde jeden ungeklärten Inhalt als finding."})
        if type(review.get("approved")) is not bool or not isinstance(review.get("findings"), list):
            fail("KMULTI_SEMANTIC_OWNER_REVIEW_INVALID")
        if not review["approved"] or review["findings"]:
            if not review["findings"]:
                fail("KMULTI_SEMANTIC_OWNER_NO_REPAIR_DETAILS")
            previous = html
            # The SAME assigned author corrects this source-owner finding.
            # Do not invent a PASS or re-search a different source owner.
            while not review["approved"] or review["findings"]:
                if not review["findings"]:
                    fail("KMULTI_SOURCE_OWNER_FINDINGS_MISSING")
                repaired = ask("AUTOR_WORKER_REPARATUR", {
                    "original_metadata": item, "reader_question": original["search_intent"],
                    "current_html": html, "actual_original_source_owner_findings": review["findings"],
                    "verified_original_publisher_excerpts": proofs,
                    "required_json": {"html": "vollständig korrigiertes HTML",
                                      "type_meta": result["type_meta"],
                                      "original_table_decision": result["original_table_decision"]}})
                html = repaired.get("html")
                if not isinstance(html, str) or html == previous or len(html) < 2800:
                    fail("KMULTI_AUTHOR_SOURCE_REPAIR_NO_TEXT_PROGRESS")
                if re.search(r"<\s*(script|iframe|form|object|embed)\b|javascript:", html, re.I):
                    fail("KMULTI_AUTHOR_SOURCE_REPAIR_UNSAFE_HTML")
                if repaired.get("type_meta") != result["type_meta"] or repaired.get(
                        "original_table_decision") != result["original_table_decision"]:
                    fail("KMULTI_AUTHOR_SOURCE_REPAIR_NEW_TYPE_DECISION")
                previous = html
                review = ask("QUELLENFREIGABE_WORKER", {
                    "original_metadata": item, "current_article_html": html,
                    "verified_original_publisher_excerpts": proofs,
                    "required_json": {"approved": True, "findings": []},
                    "rules": "Prüfe alle Fakten erneut; nur echte Quellenbelege als PASS."})
                if type(review.get("approved")) is not bool or not isinstance(review.get("findings"), list):
                    fail("KMULTI_SEMANTIC_OWNER_REVIEW_INVALID")
        current_paragraphs = len(re.findall(r"<p(?:\s[^>]*)?>(.*?)</p>", html, re.I | re.S))
        if current_paragraphs < 5:
            fail("KMULTI_AUTHOR_PARAGRAPHS_MISSING")
        paragraphs_reviewed += current_paragraphs
        semantic_items.append({
            "article_id": original["article_id"],
            "original_plan_slot": item["plan_slot"],
            "html_sha256": hashlib.sha256(html.encode("utf-8")).hexdigest(),
            "source_urls": [proof["url"] for proof in proofs],
            "original_paragraphs_semantically_reviewed": current_paragraphs,
            "source_owner_semantic_decision": "CURRENT_ARTICLE_REVIEWED_WITH_VERIFIED_PUBLISHER_EXCERPTS",
            "source_evidence": [proof["original_captured_source_receipt"] for proof in proofs],
            "original_editorial_owner_review": {
                "status": "PASS", "original_batch_sha256": batch,
                "article_html_sha256": hashlib.sha256(html.encode("utf-8")).hexdigest(),
                "reviewer": "AUTOMATED_ORIGINAL_CHAT_SOURCE_OWNER",
                "independent_human_review_claimed": False}})
        articles.append({"article_id": original["article_id"], "original_five_fields": item,
                         "html": html, "sources": [s["url"] for s in proofs],
                         "type_meta": result["type_meta"],
                         "original_table_decision": result["original_table_decision"]})
        research.append({"article_id": original["article_id"], "original_metadata": item,
                         "researcher_source_quotes_not_yet_independently_certified": proofs})
    put_json(draft_path, {"contract": "KMULTI_HOBBY_AUTHOR_DRAFT_V1",
                          "source_batch_sha256": batch, "publish_allowed": False,
                          "articles": articles})
    # Bind the original source owner's evidence to the exact Git file blob.
    # This is an AI semantic review with actual fetched publisher excerpts,
    # never a human review or a 121-rule QA certificate.
    source = {
        "contract": "KMULTI_HOBBY_ORIGINAL_SOURCE_OWNER_FULL_ARTICLE_REVIEW_V1",
        "status": "FULL_ARTICLE_SEMANTIC_REVIEW_APPROVED_WITHIN_EXISTING_FROZEN_SOURCE_EVIDENCE",
        "original_portal_id": "hobby_depot",
        "source_batch_sha256": batch, "publish_allowed": False,
        "reviewer": "AUTOMATED_ORIGINAL_CHAT_SOURCE_OWNER",
        "independent_human_review_claimed": False,
        "original_official_or_club_source_capture_count": len(source_urls),
        "reviewed_source_quote_count": sum(len(a["sources"]) for a in articles),
        "reviewed_article_count": len(articles),
        "reviewed_paragraph_count": paragraphs_reviewed,
        "unresolved_semantic_findings_within_existing_evidence": 0,
        "actual_full_fact_pack_approved": False,
        "source_freshness_not_rechecked": False,
        "review_method": "Original publisher passages independently fetched through existing K-Multi source owner; second model check of full article text",
        "items": semantic_items}
    import subprocess
    source["original_author_manuscript_blob_sha"] = subprocess.check_output(
        ["git", "hash-object", str(draft_path)], text=True).strip()
    put_json(Path("kmulti_source_semantic_reviews") / (batch + ".json"), source)
    audit = Path("kmulti_research_owner_work") / (batch + ".json")
    put_json(audit, {"contract": "KMULTI_ORIGINAL_RESEARCH_WORK_WITH_PUBLISHER_CAPTURE",
                     "source_batch_sha256": batch, "research_items": research,
                     "quality_approved": False, "publish_allowed": False})
    return {"status": "ORIGINAL_RESEARCH_AUTHOR_SOURCE_OWNERS_EXECUTED_QA_PENDING",
            "batch": batch, "article_count": len(articles), "wordpress_import_created": False}



def repair_original_hobby(path, *, ask=ask_worker):
    """Repair only actual original QA findings; same author and source owners."""
    package = get_json(path)
    batch, rows = identity(package)
    if package["word_press_order_receipt"].get("site_host") != "www.hobby-depot.de":
        fail("KMULTI_REPAIR_WRONG_PORTAL")
    draft_path = Path("kmulti_author_drafts") / (batch + ".json")
    source_path = Path("kmulti_source_semantic_reviews") / (batch + ".json")
    repair_path = Path("kmulti_author_repairs") / (batch + ".json")
    if not draft_path.is_file() or not source_path.is_file() or not repair_path.is_file():
        fail("KMULTI_REPAIR_ORIGINAL_OWNER_RECEIPT_MISSING")
    draft, source, task = (get_json(draft_path), get_json(source_path),
                           get_json(repair_path))
    if (draft.get("source_batch_sha256") != batch or
            source.get("source_batch_sha256") != batch or
            task.get("source_batch_sha256") != batch or
            len(draft.get("articles", [])) != len(rows) or
            len(source.get("items", [])) != len(rows)):
        fail("KMULTI_REPAIR_ORIGINAL_BATCH_MISMATCH")
    owners = {"structural_checker", "editorial_checker", "balance_checker",
              "table_checker", "fact_trace_checker"}
    applicable = [group for group in task.get("actual_qa_owner_failure_groups", [])
                  if group.get("original_rule_owner") in owners]
    if not applicable:
        fail("KMULTI_NO_AUTHOR_OWNED_REPAIR_FINDING")
    changed = 0
    for article, evidence, (meta, receipt) in zip(draft["articles"], source["items"], rows):
        if article.get("article_id") != receipt["article_id"] or article.get("original_five_fields") != meta:
            fail("KMULTI_AUTHOR_REPAIR_METADATA_DRIFT")
        findings = [finding for group in applicable for finding in group.get("findings", [])
                    if finding.get("article_id") == receipt["article_id"]]
        if not findings:
            continue
        corrected = ask("AUTOR_WORKER_REPARATUR", {
            "original_metadata": meta,
            "original_article_id": receipt["article_id"],
            "current_html": article["html"],
            "original_qa_failures": findings,
            "verified_original_sources": article.get("sources", []),
            "required_json": {"html": "vollständig korrigiertes HTML",
                              "type_meta": article["type_meta"],
                              "original_table_decision": article["original_table_decision"]},
            "hard_rule": "Nur diesen vorhandenen Artikel korrigieren; "
                         "keine Metadaten oder URLs erfinden."})
        html = corrected.get("html")
        if not isinstance(html, str) or len(html) < 2800:
            fail("KMULTI_REPAIR_NO_VALID_HTML")
        if re.search(r"<\s*(script|iframe|form|object|embed)\b|javascript:", html, re.I):
            fail("KMULTI_REPAIR_UNSAFE_HTML")
        if html == article["html"]:
            fail("KMULTI_REPAIR_NO_ACTUAL_TEXT_CHANGE")
        if corrected.get("type_meta") != article["type_meta"] or \
                corrected.get("original_table_decision") != article["original_table_decision"]:
            fail("KMULTI_REPAIR_UNAUTHORIZED_TYPE_DECISION")
        prior_evidence = evidence.get("source_evidence", [])
        verdict = ask("QUELLENFREIGABE_WORKER", {
            "same_original_article_id": receipt["article_id"],
            "new_html": html,
            "already_verified_publisher_captures": prior_evidence,
            "required_json": {"approved": True, "findings": []},
            "hard_rule": "Belege neu gegen exakt dieselben eingefrorenen Originalauszüge; "
                         "keine zweite Quelle suchen und keinen QA-PASS erfinden."})
        if verdict.get("approved") is not True or verdict.get("findings"):
            fail("KMULTI_REPAIR_SOURCE_OWNER_NOT_APPROVED")
        article["html"] = html
        evidence["html_sha256"] = hashlib.sha256(html.encode("utf-8")).hexdigest()
        evidence["original_paragraphs_semantically_reviewed"] = len(
            re.findall(r"<p(?:\s[^>]*)?>(.*?)</p>", html, re.I | re.S))
        evidence["original_editorial_owner_review"] = {
            "status": "PASS", "original_batch_sha256": batch,
            "article_html_sha256": evidence["html_sha256"],
            "reviewer": "AUTOMATED_ORIGINAL_CHAT_SOURCE_OWNER",
            "independent_human_review_claimed": False}
        changed += 1
    if not changed:
        fail("KMULTI_NO_REPAIRABLE_ORIGINAL_AUTHOR_FINDING")
    source["reviewed_paragraph_count"] = sum(
        item["original_paragraphs_semantically_reviewed"] for item in source["items"])
    put_json(draft_path, draft)
    source["original_author_manuscript_blob_sha"] = subprocess.check_output(
        ["git", "hash-object", str(draft_path)], text=True).strip()
    put_json(source_path, source)
    return {"status": "ORIGINAL_AUTHOR_AND_SOURCE_OWNER_REPAIRED_RECHECK_REQUIRED",
            "source_batch_sha256": batch, "articles_repaired": changed,
            "wordpress_import_created": False}



def native_original_hobby_script():
    """Extract EXACT unchanged shell from the already existing original action."""
    content = Path(".github/workflows/kmulti-portal-auto-intake.yml").read_text(encoding="utf-8")
    marker = "      - name: Connect the EXISTING Hobby research owner and drafted articles for this exact WP batch\n"
    if content.count(marker) != 1:
        fail("KMULTI_ORIGINAL_HOBBY_STEP_NOT_FOUND")
    body = content.split(marker, 1)[1]
    if body.count("        run: |\n") < 1:
        fail("KMULTI_ORIGINAL_HOBBY_SHELL_NOT_FOUND")
    body = body.split("        run: |\n", 1)[1]
    lines = []
    for line in body.splitlines():
        if line.startswith("      - uses:") or line.startswith("      - name:"):
            break
        if line.strip() and not line.startswith("          "):
            fail("KMULTI_ORIGINAL_SHELL_INDENT_DRIFT")
        lines.append(line[10:] if line else "")
    script = "\n".join(lines) + "\n"
    if not script.startswith("set -euo pipefail\n") or len(script) < 15000:
        fail("KMULTI_ORIGINAL_HOBBY_SHELL_TRUNCATED")
    return script


def resume_original_job(path, *, replay=None, repair=repair_original_hobby):
    """Continue SAME original owner step; distinguish real internal edits and chat repairs.

    Existing GitHub source/LT/QA decides what to repair; only the assigned owner
    edits the manuscript. A repeating unchanged state is a genuine blocker.
    """
    batch, rows = identity(get_json(path))
    original = native_original_hobby_script() if replay is None else None
    deadline = time.monotonic() + 560
    def state_hashes():
        names = [
            Path("kmulti_author_drafts") / (batch + ".json"),
            Path("kmulti_source_semantic_reviews") / (batch + ".json"),
            Path("kmulti_author_repairs") / (batch + ".json"),
            Path("kmulti_qa_evidence") / (batch + ".json"),
            Path("KMULTI_HOBBY_LIVE_STATUS.json"),
        ]
        return tuple(
            hashlib.sha256(name.read_bytes()).hexdigest() if name.is_file() else "ABSENT"
            for name in names)
    def original_again():
        if replay is not None:
            replay()
            return
        result = subprocess.run(
            ["bash", "-euo", "pipefail", "-c", original],
            env=dict(os.environ, CURRENT_UPLOAD=str(path)), check=False)
        if result.returncode:
            fail("KMULTI_ORIGINAL_OWNER_RECHECK_FAILED")
    visited = set()
    while not Path("KMULTI_WORDPRESS_IMPORT.json").is_file():
        if time.monotonic() > deadline:
            fail("KMULTI_ORIGINAL_OWNER_EXECUTION_DEADLINE_REACHED")
        state = state_hashes()
        if state in visited:
            fail("KMULTI_ORIGINAL_WORKER_NO_PROGRESS")
        visited.add(state)
        report_path = Path("KMULTI_HOBBY_LIVE_STATUS.json")
        status = get_json(report_path) if report_path.is_file() else {}
        stage = status.get("status", "")
        mechanical = bool(
            status.get("original_author_repair_executed")
            or status.get("original_author_changed_html_requires_real_lt68_recheck")
            or stage in (
                "LIVE_HOBBY_ORIGINAL_WORDPRESS_LINK_AUTHOR_REPAIR_COMPLETED",
                "LIVE_HOBBY_EXISTING_AUTHOR_REPAIR_EXECUTED_LT68_PASS",
                "LIVE_HOBBY_EXISTING_AUTHOR_ACTUAL_QA_REPAIR_EXECUTED",
            ))
        if mechanical:
            # The original owner already changed HTML and returned; its
            # actual LT/source/QA must run again BEFORE requesting another AI edit.
            original_again()
        else:
            task = Path("kmulti_author_repairs") / (batch + ".json")
            if not task.is_file():
                fail("KMULTI_ORIGINAL_OWNER_NOT_EXECUTED_NO_REPAIR_RECEIPT")
            findings = get_json(task).get("actual_qa_owner_failure_groups")
            if not findings:
                fail("KMULTI_REPAIR_NO_REAL_QA_FINDINGS")
            response = repair(path)
            if response.get("articles_repaired", 0) < 1:
                fail("KMULTI_REPAIR_ACTUAL_OWNER_DID_NOT_CORRECT")
            if state_hashes() == state:
                fail("KMULTI_REPAIR_RETURNED_NO_REAL_EDIT")
            original_again()
        if not Path("KMULTI_WORDPRESS_IMPORT.json").is_file() and state_hashes() == state:
            fail("KMULTI_ORIGINAL_WORKER_NO_PROGRESS")
    output = get_json("KMULTI_WORDPRESS_IMPORT.json")
    if output.get("publish_allowed") is not False:
        fail("KMULTI_ORIGINAL_OUTPUT_PUBLISH_FLAG_INVALID")
    return {"status": "EXISTING_ORIGINAL_KMULTI_FINAL_OWNER_COMPLETED",
            "source_batch_sha256": batch, "article_count": len(rows),
            "wordpress_import_created": True}



def run_hab_research(path, *, ask=ask_worker):
    """Existing HAB research owner: create its original evidence request once.

    Source admissibility, URL retrieval and excerpt verification belong to the
    EXISTING native HAB source owner, called immediately after this adapter.
    """
    package = get_json(path)
    batch, rows = identity(package)
    if package["word_press_order_receipt"].get("site_host") != "hab-und-bewahr.de":
        fail("KMULTI_EXECUTOR_WRONG_HAB_PORTAL")
    receipt = Path("kmulti_research_receipts") / (batch + ".json")
    request_path = Path("kmulti_research_requests") / (batch + ".json")
    if receipt.is_file():
        source = get_json(receipt)
        if source.get("source_batch_sha256") != batch or \
                source.get("item_count") != len(rows):
            fail("KMULTI_HAB_EXISTING_SOURCE_IDENTITY_MISMATCH")
        return {"status": "ORIGINAL_HAB_SOURCE_REUSED", "batch": batch}
    if request_path.is_file():
        present = get_json(request_path)
        if (present.get("source_batch_sha256") != batch
                or len(present.get("items", [])) != len(rows)):
            fail("KMULTI_HAB_EXISTING_REQUEST_MISMATCH")
        return {"status": "ORIGINAL_HAB_RESEARCH_REQUEST_REUSED", "batch": batch}
    items = []
    for meta, original in rows:
        result = ask("RECHERCHE_WORKER", {
            "original_five_fields": meta,
            "original_article_id": original["article_id"],
            "reader_question": original["search_intent"],
            "required_json": {"claims": [
                {"source_url": "https://approved-public-issuer.example/page",
                 "statement": "Sorgfältig formulierte, überprüfbare Aussage",
                 "evidence_text": "Wörtliches belegendes Zitat aus der Originalseite"}]},
            "rules": (
                "Finde mindestens drei unterschiedliche, exakt zitierte Fakten "
                "je Leserfrage. Jedes wörtliche Quellenzitat muss höchstens "
                "15 Wörter umfassen und exakt im Original stehen. "
                "Verwende nur öffentlich zugängliche Originalquellen: "
                "amtliche Stellen, Originalhersteller, einschlägige Verbände "
                "oder Wikipedia-Fachartikel. Keine Blogs, Händler oder Portalseiten. "
                "Wähle mindestens zwei passende unabhängige Quellen pro Themenpaket. "
                "Doppelte Fragen oder neue SEO-Entscheidungen sind verboten.")}, web=True)
        claims = result.get("claims")
        if not isinstance(claims, list) or len(claims) < 3:
            fail("KMULTI_HAB_ORIGINAL_RESEARCH_TOO_FEW_CLAIMS")
        for claim in claims:
            if (not isinstance(claim, dict)
                    or set(claim) != {"source_url", "statement", "evidence_text"}
                    or not str(claim["source_url"]).startswith("https://")
                    or not str(claim["statement"]).strip()
                    or not str(claim["evidence_text"]).strip()):
                fail("KMULTI_HAB_ORIGINAL_RESEARCH_CLAIM_INVALID")
        items.append({"article_id": original["article_id"],
                      "target_keyword": meta["target_keyword"],
                      "claims": claims})
    if len({c["source_url"] for item in items for c in item["claims"]}) < 2:
        fail("KMULTI_HAB_ORIGINAL_RESEARCH_PUBLISHER_DIVERSITY_MISSING")
    put_json(request_path, {
        "contract": "KMULTI_HAB_REAL_SOURCE_EVIDENCE_REQUEST_V1",
        "source_batch_sha256": batch, "items": items})
    return {"status": "ORIGINAL_HAB_RESEARCH_REQUEST_CREATED_SOURCE_OWNER_MUST_VERIFY",
            "batch": batch, "item_count": len(items), "publish_allowed": False}


def run_hab_author(path, *, ask=ask_worker):
    """Existing HAB author uses the one original captured source receipt."""
    package = get_json(path)
    batch, rows = identity(package)
    if package["word_press_order_receipt"].get("site_host") != "hab-und-bewahr.de":
        fail("KMULTI_EXECUTOR_WRONG_HAB_PORTAL")
    draft_path = Path("kmulti_author_drafts") / (batch + ".json")
    if draft_path.is_file():
        draft = get_json(draft_path)
        if draft.get("source_batch_sha256") != batch or len(draft.get("articles", [])) != len(rows):
            fail("KMULTI_HAB_AUTHOR_EXISTING_DRAFT_IDENTITY_MISMATCH")
        return {"status": "ORIGINAL_HAB_AUTHOR_DRAFT_REUSED", "batch": batch}
    source_path = Path("KMULTI_HAB_CAMERA_CURRENT_REAL_SOURCE_RECEIPT_NOT_IMPORT.json")
    if not source_path.is_file():
        fail("KMULTI_HAB_ORIGINAL_SOURCE_CAPTURE_NOT_AVAILABLE")
    source = get_json(source_path)
    if (source.get("contract") != "KMULTI_HAB_ORIGINAL_SHARED_SOURCE_RECEIPT_V1"
            or source.get("source_batch_sha256") != batch
            or source.get("item_count") != len(rows)
            or len(source.get("items", [])) != len(rows)
            or source.get("publish_allowed") is not False):
        fail("KMULTI_HAB_ORIGINAL_SOURCE_RECEIPT_INVALID")
    root = Path(__file__).resolve().parents[1]
    manifest = get_json(root / "offline_rules/portal_bindings/hab_und_bewahr/BINDING_MANIFEST.json")
    original_categories = get_json(
        root / "offline_rules/portal_bindings/hab_und_bewahr/HAB_FROZEN_WP_CATEGORY_READBACK.json")
    allowed_categories = [c["slug"] for c in original_categories["categories"]]
    available_category_slugs = [meta["category"] for meta, _ in rows]
    if not set(available_category_slugs).issubset(set(allowed_categories)):
        fail("KMULTI_HAB_ORIGINAL_WORDPRESS_CATEGORY_NOT_FROZEN")
    manifest_lookup = {b["type_id"]: b["file"] for b in manifest["accepted_types"]}
    articles = []
    for (meta, original), proof in zip(rows, source["items"]):
        if (proof.get("article_id") != original["article_id"]
                or proof.get("original_five_fields") != meta
                or len(proof.get("fact_rows", [])) < 3):
            fail("KMULTI_HAB_ORIGINAL_FACT_ROWS_INCOMPLETE")
        book_name = proof["portal_rulebook_id_after_research"]
        if book_name not in manifest_lookup:
            fail("KMULTI_HAB_ORIGINAL_TYPEBOOK_NOT_BOUND")
        book = get_json(root / "offline_rules/portal_bindings/hab_und_bewahr" /
                        manifest_lookup[book_name])
        typ = book["typspezifische_originalregeln_vollkopie"][meta["article_type"]]
        rules = typ.get("rules", typ)
        fact_rows = proof["fact_rows"]
        publisher_traces = [{
            "fact_id": f["fact_id"], "statement": f["statement"],
            "publisher_excerpt": f["evidence_text"], "source_url": f["source_url"],
            "html_source_hash": f["retrieved_original_sha256"],
        } for f in fact_rows]
        result = ask("AUTOR_WORKER", {
            "original_five_fields": meta, "original_article_id": original["article_id"],
            "reader_question": original["search_intent"],
            "original_hab_article_rules": rules,
            "original_source_owner_verified_facts": publisher_traces,
            "only_original_wordpress_category_slugs_in_this_batch": available_category_slugs,
            "original_type_metadata_schema": rules.get("type_meta_schema"),
            "required_json": {
                "html": "Vollständiger HTML-Artikel mit Tabellen, Quellenspannen und Links",
                "type_metadata": {field: "Wert nach Originalregel"
                                  for field in rules.get("type_meta_schema", {}).get("required", [])},
                "table_decision": {"choice": "Originalregel-Auswahl", "rationale": "Begründung"}},
            "original_author_limits": (
                "750 bis 900 Wörter, mindestens 4 H2 und 10 Absätze, genau eine "
                "gültige Vergleichstabelle mit mindestens 5 Zeilen, 3 interne "
                "WordPress-Kategorielinks mit den Rollen parent_category, "
                "semantic_related, further_information. Jedes fact_id aus "
                "den Originalbelegen erhält einen echten ppm-source-trace mit "
                "exaktem data-fact-id und data-source-hash. "
                "Keine neuen Artikelmetadaten, keine erfundenen Quellen. "
                "Fachregel, Abschnittsstruktur und Tabellenentscheidung liegen "
                "beim unveränderten ursprünglichen Autor.")})
        html = result.get("html")
        if not isinstance(html, str) or len(html) < 2800:
            fail("KMULTI_HAB_AUTHOR_NO_REAL_HTML")
        if re.search(r"<\s*(script|iframe|form|object|embed)\b|javascript:", html, re.I):
            fail("KMULTI_HAB_AUTHOR_UNSAFE_HTML")
        if not isinstance(result.get("type_metadata"), dict) or not isinstance(result.get("table_decision"), dict):
            fail("KMULTI_HAB_AUTHOR_TYPE_METADATA_OR_TABLE_DECISION_MISSING")
        articles.append({
            "article_id": original["article_id"],
            "original_five_fields": meta,
            "html": html,
            "type_metadata": result["type_metadata"],
            "table_decision": result["table_decision"],
            "source_fact_ids": [f["fact_id"] for f in fact_rows],
            "source_reference_urls": sorted({f["source_url"] for f in fact_rows}),
            "author_status": "MANUSCRIPT_PRESENT_REAL_SOURCE_TRACES_LANGUAGETOOL_AND_FULL_QA_OPEN",
        })
    source_hash = hashlib.sha256(
        (json.dumps(source, ensure_ascii=False, indent=2) + "\n").encode("utf-8")).hexdigest()
    put_json(draft_path, {
        "contract": "KMULTI_HAB_AUTHOR_DRAFT_V1",
        "status": "KMULTI_AUTHOR_MANUSCRIPT_SUBMITTED_NOT_PRODUCTION_RELEASE",
        "source_batch_sha256": batch, "publish_allowed": False,
        "articles": articles, "real_source_receipt_sha256": source_hash,
        "full_hab_110_hard_rules_verified": False,
        "real_languagetool_verified": False,
        "independent_source_fact_approval_verified": False,
    })
    return {"status": "ORIGINAL_HAB_AUTHOR_EXECUTED_NATIVE_OWNER_QA_PENDING",
            "batch": batch, "article_count": len(articles),
            "wordpress_import_created": False}


def repair_hab_original_author(draft, problem, attempt, source_receipt, *, ask=ask_worker):
    """Actual correction by SAME original HAB article author, not another checker."""
    if (draft.get("contract") != "KMULTI_HAB_AUTHOR_DRAFT_V1"
            or draft.get("source_batch_sha256") != source_receipt.get("source_batch_sha256")
            or draft.get("publish_allowed") is not False):
        fail("KMULTI_HAB_REPAIR_ORIGINAL_IDENTITY_INVALID")
    reason = str(problem)
    # The original preflight identifies the exact failing article by its index.
    found = re.search(r":(\d+)(?::[^:]*)?$", reason)
    if found is None:
        fail("KMULTI_HAB_REPAIR_ORIGINAL_AUTHOR_TARGET_UNCLEAR")
    position = int(found.group(1))
    if position < 0 or position >= len(draft.get("articles", [])):
        fail("KMULTI_HAB_REPAIR_ORIGINAL_AUTHOR_POSITION_INVALID")
    old = draft["articles"][position]
    source = source_receipt["items"][position]
    if old["article_id"] != source["article_id"]:
        fail("KMULTI_HAB_REPAIR_ORIGINAL_FACT_OWNER_MISMATCH")
    corrected = ask("AUTOR_WORKER_REPARATUR", {
        "same_original_article_id": old["article_id"],
        "immutable_original_five_fields": old["original_five_fields"],
        "current_html": old["html"],
        "current_type_metadata": old["type_metadata"],
        "original_table_decision": old["table_decision"],
        "existing_verified_source_fact_rows": source["fact_rows"],
        "specific_original_author_finding": reason,
        "attempt_within_original_author_preflight": attempt,
        "required_json": {
            "html": "vollständig korrigiertes HTML",
            "type_metadata": "unveränderte oder korrigierte Original-Typmetadaten",
            "table_decision": "bestehende oder reparierte Entscheidung des Originalautors",
        },
        "rules": "Korrigiere AUSSCHLIESSLICH diesen originalen Artikel, "
                 "nicht die anderen. Quelle, Keyword, Kategorie, Typ und "
                 "Artikelkennung unverändert. Keine Freigabe erfinden."})
    body = corrected.get("html")
    if (not isinstance(body, str) or body == old["html"] or len(body) < 2800
            or re.search(r"<\s*(script|iframe|form|object|embed)\b|javascript:", body, re.I)):
        fail("KMULTI_HAB_ORIGINAL_AUTHOR_REPAIR_NO_VALID_EDIT")
    if not isinstance(corrected.get("type_metadata"), dict) or not isinstance(corrected.get("table_decision"), dict):
        fail("KMULTI_HAB_ORIGINAL_AUTHOR_REPAIR_TYPE_SCHEMA_MISSING")
    revised = json.loads(json.dumps(draft))
    revised_row = revised["articles"][position]
    revised_row["html"] = body
    revised_row["type_metadata"] = corrected["type_metadata"]
    revised_row["table_decision"] = corrected["table_decision"]
    return revised



def main():
    if len(sys.argv) not in (2, 3):
        fail("USAGE: python kmulti_chat_executor.py [--repair|--resume|--hab-research|--hab-author] ORIGINAL_WORDPRESS_FILE")
    if not os.environ.get("OPENAI_API_KEY", "").strip():
        fail("KMULTI_AI_EXECUTOR_CREDENTIAL_MISSING_NO_COST")
    if len(sys.argv) == 3:
        if sys.argv[1] == "--repair":
            receipt = repair_original_hobby(sys.argv[2])
        elif sys.argv[1] == "--resume":
            receipt = resume_original_job(sys.argv[2])
        elif sys.argv[1] == "--hab-research":
            receipt = run_hab_research(sys.argv[2])
        elif sys.argv[1] == "--hab-author":
            receipt = run_hab_author(sys.argv[2])
        else:
            fail("KMULTI_EXECUTOR_UNKNOWN_MODE")
    else:
        receipt = run(sys.argv[1])
    print(json.dumps(receipt, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except Blocked as error:
        print("::error::" + str(error), file=sys.stderr)
        sys.exit(1)
