"""K-Multi – EIN gemeinsames, portalneutrales Recherchegleis.

Nimmt ausschliesslich den unveraenderten, einmal redaktionell festgelegten
Fuenffelderauftrag entgegen. KEINE Textregeln, KEIN Portaltyp-Schreiber,
keine Content-QA, kein WordPress und keine externe Recherche-Ausfuehrung.
Diese Station erstellt nur einen Forschungsauftrag; sie behauptet
ausdruecklich KEINE bereits durchgefuehrte Recherche.
"""
from __future__ import annotations

import hashlib
import json
import re

FIVE_FIELDS = frozenset(("title", "target_keyword", "category", "article_type", "plan_slot"))
BATCH_FIELDS = frozenset(("contract", "status", "item_count", "items",
                          "publish_allowed", "content_or_format_payload_present",
                          "batch_sha256"))
BATCH_CONTRACT = "PSERC_TEXTMACHINE_METADATA_BATCH_V2"
BATCH_STATUS = "READY_FOR_TEXTMACHINE_METADATA_INTAKE"


class CommonResearchBlocked(ValueError):
    pass


def _sha(value):
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True,
                     separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def prepare_shared_research(batch):
    """Eingang NUR für die gemeinsame Recherche – erste Textregel-Weiche spaeter.

    Die vom Textplugin vorher festgelegten Metadaten bleiben unveraendert.
    Ohne echte unabhaengige Recherche ist der Status WAITING_SHARED_RESEARCH.
    """
    if not isinstance(batch, dict) or frozenset(batch) != BATCH_FIELDS:
        raise CommonResearchBlocked("BATCH_FIELDS_INVALID")
    if batch.get("contract") != BATCH_CONTRACT or batch.get("status") != BATCH_STATUS:
        raise CommonResearchBlocked("ORIGINAL_INTAKE_CONTRACT_INVALID")
    if batch.get("publish_allowed") is not False or batch.get("content_or_format_payload_present") is not False:
        raise CommonResearchBlocked("ARTICLE_PAYLOAD_OR_PUBLICATION_FORBIDDEN")
    rows = batch.get("items")
    if not isinstance(rows, list) or not rows or batch.get("item_count") != len(rows):
        raise CommonResearchBlocked("EMPTY_OR_INVALID_ITEM_COUNT")
    digest = batch.get("batch_sha256")
    if not isinstance(digest, str) or not re.fullmatch("[0-9a-f]{64}", digest):
        raise CommonResearchBlocked("INTAKE_HASH_INVALID")
    if _sha({k: v for k, v in batch.items() if k != "batch_sha256"}) != digest:
        raise CommonResearchBlocked("INTAKE_TAMPERED")
    ordered = []
    for index, row in enumerate(rows):
        if not isinstance(row, dict) or frozenset(row) != FIVE_FIELDS:
            raise CommonResearchBlocked("NOT_EXACT_FIVE_FIELDS:" + str(index))
        if any(not isinstance(v, str) or not v.strip() for v in row.values()):
            raise CommonResearchBlocked("EMPTY_METADATA_VALUE:" + str(index))
        ordered.append({
            "position": index,
            "input_metadata": {name: row[name] for name in
                               ("title", "target_keyword", "category", "article_type", "plan_slot")},
            "research_status": "NOT_STARTED",
            "research_evidence": None,
        })
    return {
        "contract": "KMULTI_PORTAL_NEUTRAL_RESEARCH_ORDER_V1",
        "status": "WAITING_SHARED_RESEARCH",
        "source_batch_sha256": digest,
        "portal_rules_loaded": False,
        "portal_text_type_selected_again": False,
        "research_completed": False,
        "writer_can_run": False,
        "publish_allowed": False,
        "items": ordered,
    }


def document_shared_source_evidence(batch, fact_candidates, *, retrieve_original=None):
    """One common evidence owner after the original five-field intake.

    Does not load or route any portal's writing rulebook. The caller's source
    retrieval must be independently trusted and must check source authority.
    No retrieved sources => blocked, not a fake research completion.
    """
    research_order = prepare_shared_research(batch)
    from kmulti_shared_research_evidence import document_evidence
    return document_evidence(
        research_order, fact_candidates, retrieve_original=retrieve_original
    )
