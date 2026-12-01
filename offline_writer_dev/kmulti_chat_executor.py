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


def run(path, *, ask=ask_worker):
    package = get_json(path)
    batch, rows = identity(package)
    if package["word_press_order_receipt"].get("site_host") != "www.hobby-depot.de":
        fail("KMULTI_HOBBY_OWNER_WRONG_PORTAL")
    draft_path = Path("kmulti_author_drafts") / (batch + ".json")
    if draft_path.exists():
        existing = get_json(draft_path)
        if (existing.get("source_batch_sha256") != batch or
                len(existing.get("articles", [])) != len(rows)):
            fail("KMULTI_EXISTING_AUTHOR_INVALID")
        return {"status": "ORIGINAL_EXISTING_AUTHOR_REUSED", "batch": batch}
    articles = []
    research = []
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
                    len(str(proof.get("excerpt", ""))) < 30):
                fail("KMULTI_RESEARCH_UNVERIFIED_SOURCE")
        result = ask("AUTOR_WORKER",
                     {"original_metadata": item, "reader_question": original["search_intent"],
                      "researcher_source_quotes": proofs,
                      "source_contract": "KMULTI_HOBBY_AUTHOR_DRAFT_V1",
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
        articles.append({"article_id": original["article_id"], "original_five_fields": item,
                         "html": html, "sources": [s["url"] for s in proofs],
                         "type_meta": result["type_meta"],
                         "original_table_decision": result["original_table_decision"]})
        research.append({"article_id": original["article_id"], "original_metadata": item,
                         "researcher_source_quotes_not_yet_independently_certified": proofs})
    put_json(draft_path, {"contract": "KMULTI_HOBBY_AUTHOR_DRAFT_V1",
                          "source_batch_sha256": batch, "publish_allowed": False,
                          "articles": articles})
    # This is real research+writing, but NOT the original source-owner's
    # semantic approval. GitHub must refuse WordPress release until that
    # original owner and subsequent LanguageTool+QA work actually complete.
    audit = Path("kmulti_research_owner_work") / (batch + ".json")
    put_json(audit, {"contract": "KMULTI_AI_EXECUTOR_RESEARCH_WORK_NOT_APPROVED",
                     "source_batch_sha256": batch, "research_items": research,
                     "quality_approved": False, "publish_allowed": False})
    return {"status": "ORIGINAL_RESEARCH_AND_AUTHOR_EXECUTED_SOURCE_OWNER_PENDING",
            "batch": batch, "article_count": len(articles), "wordpress_import_created": False}


def main():
    if len(sys.argv) != 2:
        fail("USAGE: python kmulti_chat_executor.py ORIGINAL_WORDPRESS_FILE")
    if not os.environ.get("OPENAI_API_KEY", "").strip():
        fail("KMULTI_AI_EXECUTOR_CREDENTIAL_MISSING_NO_COST")
    print(json.dumps(run(sys.argv[1]), ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except Blocked as error:
        print("::error::" + str(error), file=sys.stderr)
        sys.exit(1)
