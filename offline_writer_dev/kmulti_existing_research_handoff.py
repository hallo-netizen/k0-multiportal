"""K-Multi: read-only transfer of the existing research owner's output.

This module does NOT research, judge sources, or load portal writing rules.
It binds the existing research document's ARTICLE ID to the existing five-field
article order. Source trust/quality remains exclusively with the upstream owner.
"""
from __future__ import annotations

from copy import deepcopy
from kmulti_common_research_entry import prepare_shared_research, _sha


class ResearchHandoffBlocked(ValueError):
    pass


def bind_existing_research(batch, research_documents_by_slot):
    """Attach unchanged K10_REAL_RESEARCH_V1 data to the current intake.

    Only the transport/identity boundary is checked. Evidence and source content
    are not assessed twice. This is NOT a research completion certificate and
    does not release the article writer.
    """
    order = prepare_shared_research(batch)
    rows = order["items"]
    slots = [x["input_metadata"]["plan_slot"] for x in rows]
    if len(slots) != len(set(slots)):
        raise ResearchHandoffBlocked("DUPLICATE_PLAN_SLOT")
    if not isinstance(research_documents_by_slot, dict) or set(research_documents_by_slot) != set(slots):
        raise ResearchHandoffBlocked("RESEARCH_IDENTITY_SET_MISMATCH")
    result = []
    for item in rows:
        identity = item["input_metadata"]
        slot = identity["plan_slot"]
        document = research_documents_by_slot[slot]
        if not isinstance(document, dict) or document.get("contract") != "K10_REAL_RESEARCH_V1":
            raise ResearchHandoffBlocked("EXISTING_RESEARCH_CONTRACT_INVALID")
        if document.get("article_id") != slot:
            raise ResearchHandoffBlocked("EXISTING_RESEARCH_PLAN_SLOT_MISMATCH")
        if document.get("publish_allowed") is not False:
            raise ResearchHandoffBlocked("PUBLISH_MUST_REMAIN_FALSE")
        if not isinstance(document.get("sources"), list) or not isinstance(document.get("claims"), list):
            raise ResearchHandoffBlocked("EXISTING_RESEARCH_DOCUMENT_SHAPE_INVALID")
        result.append({
            "position": item["position"],
            "original_five_fields": dict(identity),
            "research_document": deepcopy(document),
            "research_document_digest": _sha(document),
            "status": "EXISTING_RESEARCH_RECEIVED_NOT_REVALIDATED",
        })
    return {
        "contract": "KMULTI_EXISTING_RESEARCH_HANDOFF_V1",
        "status": "EXISTING_RESEARCH_BOUND_NEEDS_UPSTREAM_QA_AUTHORITY",
        "source_batch_sha256": order["source_batch_sha256"],
        "items": result,
        "portal_text_rules_loaded": False,
        "new_research_performed": False,
        "new_source_quality_decision": False,
        "writer_can_run": False,
        "publish_allowed": False,
    }
