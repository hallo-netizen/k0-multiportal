"""K-Multi: one common fact-research owner before any portal writing-rule switch.

Offline replay of independently retrieved source captures. No network, no article
writing, no portal-specific content policy. A caller must provide a trusted
retrieval callback. No verification is claimed if one is unavailable.
"""
from __future__ import annotations

import hashlib
import json
from urllib.parse import urlsplit


class ResearchBlocked(ValueError):
    pass


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")).hexdigest()


def _source_url(url):
    if not isinstance(url, str) or not url or url.strip() != url:
        raise ResearchBlocked("SOURCE_URL_INVALID")
    u = urlsplit(url)
    if (u.scheme != "https" or not u.hostname or u.username or u.password
            or u.fragment or u.port not in (None, 443)):
        raise ResearchBlocked("SOURCE_URL_UNSAFE")
    return url


def document_evidence(research_order, evidence_by_position, *, retrieve_original=None):
    """Check source excerpts against an independently retrieved source document.

    This function is the sole evidence owner. It never chooses article types,
    portal rules or target categories. The search/retrieval owner must supply
    a trusted retrieve_original(url) function returning full actual source text
    and independently ensure that source is approved under the common research-source
    policy. No callback means no claimed facts and no research completion.
    """
    if not isinstance(research_order, dict) or research_order.get("contract") != "KMULTI_PORTAL_NEUTRAL_RESEARCH_ORDER_V1":
        raise ResearchBlocked("RESEARCH_ORDER_CONTRACT_INVALID")
    if research_order.get("status") != "WAITING_SHARED_RESEARCH" or research_order.get("portal_rules_loaded") is not False:
        raise ResearchBlocked("RESEARCH_ORDER_NOT_COMMON")
    if research_order.get("research_completed") is not False or research_order.get("publish_allowed") is not False:
        raise ResearchBlocked("RESEARCH_NOT_IN_PREWRITER_STATE")
    items = research_order.get("items")
    if not isinstance(items, list) or not items:
        raise ResearchBlocked("RESEARCH_ORDER_ITEMS_INVALID")
    if not isinstance(evidence_by_position, dict) or set(evidence_by_position) != set(range(len(items))):
        raise ResearchBlocked("EVIDENCE_POSITIONS_INCOMPLETE")
    if retrieve_original is None or not callable(retrieve_original):
        raise ResearchBlocked("TRUSTED_SOURCE_RETRIEVAL_NOT_CONNECTED")
    checked = []
    cache = {}
    for position, item in enumerate(items):
        if item.get("position") != position or item.get("research_status") != "NOT_STARTED":
            raise ResearchBlocked("RESEARCH_ITEM_ORDER_OR_STATE_INVALID")
        facts = evidence_by_position[position]
        if not isinstance(facts, list) or not facts:
            raise ResearchBlocked("RESEARCH_FACTS_MISSING")
        findings = []
        for fact in facts:
            if not isinstance(fact, dict) or set(fact) != {"statement", "source_url", "evidence_text"}:
                raise ResearchBlocked("EVIDENCE_FIELDS_INVALID")
            statement, url, quote = fact["statement"], fact["source_url"], fact["evidence_text"]
            if not isinstance(statement, str) or not statement.strip() or not isinstance(quote, str) or not quote.strip():
                raise ResearchBlocked("EVIDENCE_TEXT_MISSING")
            if " ".join(statement.casefold().split()) == " ".join(quote.casefold().split()):
                raise ResearchBlocked("STATEMENT_IS_NOT_INDEPENDENT_SOURCE_EXCERPT")
            _source_url(url)
            if url not in cache:
                original = retrieve_original(url)
                if not isinstance(original, str) or not original.strip():
                    raise ResearchBlocked("SOURCE_NOT_RETRIEVED")
                cache[url] = original
            if " ".join(quote.split()) not in " ".join(cache[url].split()):
                raise ResearchBlocked("EXCERPT_NOT_FOUND_IN_INDEPENDENT_SOURCE")
            findings.append({"statement": statement, "source_url": url, "evidence_text": quote,
                             "source_text_sha256": hashlib.sha256(cache[url].encode("utf-8")).hexdigest()})
        checked.append({"position": position, "keyword": item["input_metadata"]["target_keyword"],
                        "source_checked_facts": findings})
    return {
        "contract": "KMULTI_COMMON_RESEARCH_EVIDENCE_V1",
        "status": "SOURCE_EXCERPTS_MATCHED_OFFLINE_NO_WRITER_RELEASE",
        "source_batch_sha256": research_order["source_batch_sha256"],
        "research_owner": "ONE_PORTAL_NEUTRAL_SOURCE_OWNER",
        "portal_text_rules_loaded": False,
        "writer_can_run": False,
        "publish_allowed": False,
        "items": checked,
    }
