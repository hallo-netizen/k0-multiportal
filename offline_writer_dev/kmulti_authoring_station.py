"""K-Multi: getrennte, offline pruefbare Schreiber-Auftraege fuer Hab & Bewahr.

Ein Eingang; genau eine bestehende Beitragsartentscheidung; genau ein
vollstaendiges Hab-Regelbuch. Kein K0-Aufruf, keine Quelle aus dem
Pferdeatelier als Laufzeitregel, kein Web-/WordPress-/KI-Zugang.
Das Modul schreibt bewusst keinen Artikel ohne belegte Recherche und
einen nachweislich angebundenen, vollstaendigen Qualitaetsablauf.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys

BINDINGS = Path(__file__).resolve().parents[1] / "offline_rules" / "portal_bindings" / "hab_und_bewahr"
if str(BINDINGS) not in sys.path:
    sys.path.insert(0, str(BINDINGS))

from kmulti_common_research_entry import prepare_shared_research
from kmulti_existing_research_handoff import bind_existing_research


class AuthoringBlocked(ValueError):
    pass


def digest(obj):
    return hashlib.sha256(
        json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()


def _compile_post_research_hab_jobs_OFFLINE_PROTOTYPE(batch, *, root=None, research_fixture=None):
    """Ausschliesslich OFFLINE-PROTOTYP fuer die Zeit NACH gemeinsamer Recherche.

    Nicht aus dem Start-Eingang aufrufen; es fehlt die echte abgeschlossene
    Recherche-Uebergabe. Die vorhandene Bridge fuehrt erst NACH dieser Weiche
    die EINE Portal-/Typ-Bindung durch
    und gibt das genau einmal gepruefte Regelbuch direkt mit aus.
    """
    # Entwicklungs-Probe NACH dem gemeinsamen Recherchegleis, niemals Produktion.
    neutral = prepare_shared_research(batch)
    expected = {
        "contract": "KMULTI_SYNTHETIC_RESEARCH_TEST_FIXTURE_V1",
        "status": "SYNTHETIC_NOT_REALLY_RESEARCHED",
        "source_batch_sha256": neutral["source_batch_sha256"],
        "item_count": len(neutral["items"]),
    }
    if research_fixture != expected:
        raise AuthoringBlocked("SHARED_RESEARCH_FIRST_OR_FIXTURE_REQUIRED")
    # Portal-/Textregel-Bindung wird ERST an dieser Weiche importiert.
    from hab_five_field_bridge import bind_hab_batch
    actual_root = Path(root).resolve() if root is not None else BINDINGS
    before = digest(batch)
    handoff = bind_hab_batch(batch, root=actual_root, include_rulebooks=True)
    if digest(batch) != before:
        raise AuthoringBlocked("INTAKE_CHANGED")
    rows = batch["items"]
    if len(handoff["bindings"]) != len(rows):
        raise AuthoringBlocked("BINDING_COUNT_MISMATCH")
    jobs = []
    for row, bound in zip(rows, handoff["bindings"]):
        rulebook = bound["rulebook"]
        rule_id = bound["rulebook_id"]
        if rulebook.get("portal") != "hab_und_bewahr" or rulebook.get("typ_id") != rule_id:
            raise AuthoringBlocked("RULEBOOK_PORTAL_OR_TYPE_WRONG")
        if rulebook.get("status") != "FACHREGELN_FREIGEGEBEN_WRITER_NOCH_NICHT_GETESTET":
            raise AuthoringBlocked("RULEBOOK_FACHSTATUS_UNEXPECTED")
        orig = rulebook.get("grundregeln_original_unveraendert") or {}
        values = orig.get("allgemeine_regelwerte_vollkopie") or {}
        catalog = orig.get("regelkatalog_vollkopie") or {}
        rules = rulebook.get("hab_verbindliche_regeln") or []
        if (values.get("balance", {}).get("hard_total_words_min") != 750 or
            values.get("balance", {}).get("hard_total_words_max") != 900 or
            not isinstance(catalog.get("rules"), list) or len(catalog["rules"]) != 117 or
            {r.get("id") for r in rules} != {
                "HAB_SACHLICHE_SICHERHEIT", "HAB_OPTIONALE_AMTLICHE_FUSSNOTENLINKS"
            }):
            raise AuthoringBlocked("APPROVED_FORMAT_OR_HAB_RULES_MISSING")
        if not isinstance(rulebook.get("verbindliche_typregeln"), dict):
            raise AuthoringBlocked("ARTICLE_TYPE_RULES_MISSING")
        if bound["plan_slot"] != row["plan_slot"] or bound["category_slug"] != row["category"]:
            raise AuthoringBlocked("BOUND_IDENTITY_MISMATCH")
        job = {
            "contract": "KMULTI_HAB_AUTHORING_JOB_V1",
            "status": "OFFLINE_DEMO_ONLY_RESEARCH_NOT_VERIFIED",
            "publish_allowed": False,
            "writer_can_run": False,
            "portal_id": "hab_und_bewahr",
            "original_five_fields": {k: row[k] for k in ("title", "target_keyword", "category", "article_type", "plan_slot")},
            "rulebook_id": rule_id,
            "rulebook": rulebook,
            "source_batch_sha256": batch["batch_sha256"],
            "sources_from_verified_research": None,
            "external_footnote_selection": [],
            "output_kind_after_full_quality_test": "WORDPRESS_DRAFT_ONLY",
        }
        job["job_sha256"] = digest(job)
        jobs.append(job)
    return {
        "contract": "KMULTI_HAB_AUTHORING_BATCH_V1",
        "status": "SYNTHETIC_POST_RESEARCH_DEMO_NOT_PRODUCTION",
        "publish_allowed": False,
        "writer_can_run": False,
        "source_intake_unchanged": True,
        "jobs": jobs,
    }


def prepare_authoring_jobs(batch, *, root=None, research_documents_by_slot=None):
    """Einziger Eingang: vorhandene Recherche entgegennehmen, nicht wiederholen.

    Ohne Forschungsergebnis: unveraenderter portalneutraler Rechercheauftrag.
    Mit Original-Ergebnisdateien: nur Artikel-ID und technische Uebergabe binden.
    Quellenurteil und Recherchefreigabe verbleiben beim bisherigen Owner.
    Die Textregel-Weiche/der Writer bleiben bis zu echtem Upstream-Beleg gesperrt.
    """
    if research_documents_by_slot is None:
        return prepare_shared_research(batch)
    return bind_existing_research(batch, research_documents_by_slot)


def require_verified_writer_readiness(jobs):
    """Der echte Schreiber darf nicht durch blosses Laden von Regeln freigegeben werden."""
    if not isinstance(jobs, dict) or jobs.get("contract") != "KMULTI_HAB_AUTHORING_BATCH_V1":
        raise AuthoringBlocked("WRITER_BATCH_NOT_VERIFIED")
    raise AuthoringBlocked(
        "REAL_RESEARCH_FULL_WRITER_LANGUAGETOOL_AND_WP_DRAFT_QA_NOT_READY"
    )


def handoff_hobby_research_to_authoring(worker_handoff, research_handoff):
    """Join two EXISTING owner receipts after research, without deciding types.

    Only the original K-Multi portal entry sets the five Hobby book paths.
    Only the existing shared research owner can ultimately approve evidence.
    This is an identity-preserving, non-writing queue, NEVER a research PASS.
    """
    from copy import deepcopy

    if not isinstance(worker_handoff, dict) or (
            worker_handoff.get("contract") != "KMULTI_SINGLE_UPLOAD_WORKER_HANDOFF_V1"
            or worker_handoff.get("status") != "WAITING_FOR_SHARED_RESEARCH_OWNER"
            or worker_handoff.get("portal_id") != "hobby_depot"):
        raise AuthoringBlocked("HOBBY_ORIGINAL_WORKER_HANDOFF_REQUIRED")
    if not isinstance(research_handoff, dict) or (
            research_handoff.get("contract") != "KMULTI_EXISTING_RESEARCH_HANDOFF_V1"
            or research_handoff.get("status") !=
            "EXISTING_RESEARCH_BOUND_NEEDS_UPSTREAM_QA_AUTHORITY"):
        raise AuthoringBlocked("HOBBY_EXISTING_SHARED_RESEARCH_RECEIPT_REQUIRED")
    if (worker_handoff.get("source_batch_sha256") !=
            research_handoff.get("source_batch_sha256")):
        raise AuthoringBlocked("HOBBY_SOURCE_BATCH_CHANGED_BETWEEN_OWNERS")
    if (worker_handoff.get("research_confirmed") is not False or
            worker_handoff.get("writer_allowed") is not False or
            worker_handoff.get("publish_allowed") is not False or
            research_handoff.get("writer_can_run") is not False or
            research_handoff.get("publish_allowed") is not False or
            research_handoff.get("portal_text_rules_loaded") is not False or
            research_handoff.get("new_source_quality_decision") is not False):
        raise AuthoringBlocked("HOBBY_RESEARCH_OR_WRITER_PREMATURE_APPROVAL")
    workers = worker_handoff.get("workers")
    sources = research_handoff.get("items")
    if (not isinstance(workers, list) or not isinstance(sources, list) or
            len(workers) == 0 or len(workers) != len(sources) or
            worker_handoff.get("item_count") != len(workers)):
        raise AuthoringBlocked("HOBBY_RESEARCH_WORKER_COUNT_MISMATCH")
    result = []
    slots = set()
    for position, (worker, source) in enumerate(zip(workers, sources)):
        if not isinstance(worker, dict) or not isinstance(source, dict):
            raise AuthoringBlocked("HOBBY_RESEARCH_WORKER_ROW_INVALID")
        fields = worker.get("original_five_fields")
        original = source.get("original_five_fields")
        if (not isinstance(fields, dict) or len(fields) != 5 or
                fields != original or source.get("position") != position or
                source.get("status") != "EXISTING_RESEARCH_RECEIVED_NOT_REVALIDATED"):
            raise AuthoringBlocked("HOBBY_FROZEN_FIVE_FIELD_IDENTITY_MISMATCH")
        slot = fields.get("plan_slot")
        if not isinstance(slot, str) or slot in slots:
            raise AuthoringBlocked("HOBBY_DUPLICATE_OR_MISSING_SLOT")
        slots.add(slot)
        original_document = source.get("research_document")
        if (not isinstance(original_document, dict) or
                original_document.get("article_id") != slot):
            raise AuthoringBlocked("HOBBY_RESEARCH_RECEIPT_SLOT_MISMATCH")
        if (worker.get("portal_id") != "hobby_depot" or
                worker.get("research_worker") != "SHARED_FACTS_OWNER" or
                worker.get("rulebook_load_allowed") is not False or
                worker.get("writer_allowed") is not False):
            raise AuthoringBlocked("HOBBY_EDITORIAL_GATE_BYPASS")
        book_path = worker.get("portal_rulebook_file_after_research")
        shared_path = worker.get("shared_hobby_rules_file_after_research")
        rule_id = worker.get("portal_rulebook_id_after_research")
        # Never compute a new type by title, category or keyword; these paths
        # were already chosen exactly once at the original K-Multi entry.
        if (not isinstance(rule_id, str) or
                book_path != "offline_rules/portal_bindings/hobby_depot/regelbuecher/" + rule_id + ".json" or
                shared_path != "offline_rules/portal_bindings/hobby_depot/regelbuecher/05_GEMEINSAME_REGELN.json"):
            raise AuthoringBlocked("HOBBY_ORIGINAL_RULEBOOK_PATH_MISMATCH")
        result.append({
            "position": position,
            "article_id": worker["article_id"],
            "original_five_fields": deepcopy(fields),
            "research_document_digest": source["research_document_digest"],
            "research_owner_receipt_status": source["status"],
            "rulebook_id_after_research": rule_id,
            "rulebook_file_after_research": book_path,
            "shared_hobby_rules_file_after_research": shared_path,
            "rulebooks_loaded": False,
            "research_quality_certified": False,
            "writer_can_run": False,
            "publish_allowed": False,
        })
    return {
        "contract": "KMULTI_HOBBY_POST_RESEARCH_AUTHORING_QUEUE_V1",
        "status": "RESEARCH_DOCUMENTS_RECEIVED_WAITING_OWNER_FACT_QA_AND_RULEBOOK_APPROVAL",
        "portal_id": "hobby_depot",
        "source_batch_sha256": worker_handoff["source_batch_sha256"],
        "item_count": len(result),
        "source_quality_decided_again": False,
        "article_type_decided_again": False,
        "rulebooks_loaded": False,
        "writer_can_run": False,
        "publish_allowed": False,
        "legacy_k0_called": False,
        "jobs": result,
    }
