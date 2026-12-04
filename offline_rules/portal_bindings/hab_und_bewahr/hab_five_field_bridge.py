"""Hab 0.4.31.6 -> K-Multi: offline intake rulebook routing only.
No writing, publication, network access, or new editorial decisions.
"""
from __future__ import annotations
import hashlib
import json
import re
from pathlib import Path
from offline_rule_selector import BindingBlocked, select_rulebook

EXPECTED_BATCH = {"contract", "status", "item_count", "publish_allowed",
                  "content_or_format_payload_present", "items", "batch_sha256"}
EXPECTED_ITEM = {"title", "target_keyword", "category", "article_type", "plan_slot"}
TYPE_MAP = {
    "FAQ": "HAB_FAQ",
    "Beratung": "HAB_RATGEBER",
    "Vergleich": "HAB_VERGLEICH",
    "Anleitung": "HAB_ANLEITUNG",
    "Bericht": "HAB_BERICHT",
}


def stable_digest(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False,
        separators=(",", ":"), sort_keys=True).encode("utf-8")).hexdigest()


def bind_hab_batch(batch, *, root=None, include_rulebooks=False, verified_current_route=None):
    """Route unmodified existing five-field batch; return OFFLINE binding receipts.

    The historical category snapshot is an offline test gate, NEVER live authority.
    """
    folder = Path(root).resolve() if root is not None else Path(__file__).resolve().parent
    if not isinstance(batch, dict) or set(batch) != EXPECTED_BATCH:
        raise BindingBlocked("BATCH_FIELDS_INVALID")
    if batch.get("contract") != "PSERC_TEXTMACHINE_METADATA_BATCH_V2":
        raise BindingBlocked("BATCH_CONTRACT_INVALID")
    if batch.get("publish_allowed") is not False or batch.get("content_or_format_payload_present") is not False:
        raise BindingBlocked("BATCH_CONTENT_OR_PUBLISH_FORBIDDEN")
    items = batch.get("items")
    if not isinstance(items, list) or not items or batch.get("item_count") != len(items) or batch.get("status") != "READY_FOR_TEXTMACHINE_METADATA_INTAKE":
        raise BindingBlocked("BATCH_STATUS_OR_COUNT_INVALID")
    supplied_hash = batch.get("batch_sha256")
    if not isinstance(supplied_hash, str) or not re.fullmatch(r"[a-f0-9]{64}", supplied_hash):
        raise BindingBlocked("BATCH_HASH_FORMAT_INVALID")
    if stable_digest({k: v for k, v in batch.items() if k != "batch_sha256"}) != supplied_hash:
        raise BindingBlocked("BATCH_HASH_MISMATCH")
    # Backward-compatible OFFLINE historical fixture path. For a CURRENT
    # original WordPress upload, the one original K-Multi entrance has already
    # confirmed the original WP receipt and its exact category slugs. Do not
    # reject the live categories against this explicitly historical 285 test set.
    # This is routing only, NOT fact research, writer approval or publication.
    if verified_current_route is not None:
        route = verified_current_route
        if (not isinstance(route, dict)
                or route.get("contract") != "KMULTI_AUTO_PORTAL_INTAKE_V1"
                or route.get("status") != "VALIDATED_WAITING_SHARED_RESEARCH"
                or route.get("portal_id") != "hab_und_bewahr"
                or route.get("source_batch_sha256") != supplied_hash
                or route.get("original_item_count") != len(items)
                or route.get("writer_allowed") is not False
                or route.get("publish_allowed") is not False
                or route.get("portal_rulebooks_loaded") is not False
                or route.get("article_type_decided_again") is not False):
            raise BindingBlocked("CURRENT_WORDPRESS_ORIGINAL_ROUTE_NOT_VERIFIED")
        identity_items = route.get("items")
        if (not isinstance(identity_items, list) or len(identity_items) != len(items)):
            raise BindingBlocked("CURRENT_WORDPRESS_ORIGINAL_ITEM_COUNT_MISMATCH")
        for position, (row, linked) in enumerate(zip(items, identity_items)):
            if (not isinstance(linked, dict)
                    or linked.get("position") != position
                    or linked.get("original_five_fields") != row
                    or linked.get("portal_id") != "hab_und_bewahr"
                    or linked.get("article_type_id") not in (*TYPE_MAP.values(), "HAB_PRODUKTVERGLEICH")):
                raise BindingBlocked("CURRENT_WORDPRESS_ORIGINAL_ROW_MISMATCH:" + str(position))
            # The original intake alone assigns the new type. Bind only its
            # already accepted pointer; do not choose a product or check facts.
            if ((row.get("article_type") == "Produktvergleich") !=
                    (linked.get("article_type_id") == "HAB_PRODUKTVERGLEICH")
                    or (linked.get("article_type_id") == "HAB_PRODUKTVERGLEICH"
                        and not linked.get("product_package"))):
                raise BindingBlocked("CURRENT_WORDPRESS_ORIGINAL_ROW_MISMATCH:" + str(position))
        categories = {row["category"] for row in items}
        historical_categories_only = False
    else:
        historic = json.loads((folder / "HAB_285_HISTORICAL_CATEGORIES_OFFLINE_ONLY.json").read_text(encoding="utf-8"))
        if historic.get("state") != "HISTORICAL_ONLY_DO_NOT_ACTIVATE" or historic.get("contract") != "HAB_KMULTI_PRE_REGISTRY_FROZEN_HISTORY_V1":
            raise BindingBlocked("CATEGORY_REGISTRY_NOT_HISTORICAL_FIXTURE")
        identities = historic.get("identities") or []
        categories = {x["slug"] for x in identities}
        if len(categories) != 285 or len(identities) != 285:
            raise BindingBlocked("HISTORIC_CATEGORY_FIXTURE_INCOMPLETE")
        historical_categories_only = True
    receipts = []
    titles, slots = set(), set()
    for i, item in enumerate(items):
        if not isinstance(item, dict) or set(item) != EXPECTED_ITEM:
            raise BindingBlocked("ITEM_FIELDS_INVALID:" + str(i))
        if any(not isinstance(item[k], str) or not item[k].strip() or "<" in item[k] or ">" in item[k] for k in EXPECTED_ITEM):
            raise BindingBlocked("ITEM_SCALAR_INVALID:" + str(i))
        if not re.fullmatch(r"[a-f0-9]{64}", item["plan_slot"]):
            raise BindingBlocked("PLAN_SLOT_INVALID")
        title = " ".join(item["title"].lower().split())
        if title in titles or item["plan_slot"] in slots:
            raise BindingBlocked("DUPLICATE_TITLE_OR_SLOT")
        titles.add(title)
        slots.add(item["plan_slot"])
        if item["category"] not in categories:
            raise BindingBlocked("CATEGORY_NOT_IN_HAB_OFFLINE_REGISTRY:" + str(i))
        input_type = item["article_type"]
        if input_type not in TYPE_MAP and not (verified_current_route is not None
                                                and input_type == "Produktvergleich"):
            raise BindingBlocked("SOURCE_ARTICLE_TYPE_UNSUPPORTED:" + input_type)
        # CURRENT route: the original K-Multi entrance has decided exactly once.
        # Only reuse its type ID; do not make or repeat a later editorial decision.
        # Historical offline fixture (no current route): retain its old standalone
        # test-only selector, with the same five valid Hab IDs.
        chosen_type = (identity_items[i]["article_type_id"]
                       if verified_current_route is not None else TYPE_MAP[input_type])
        book = select_rulebook("hab_und_bewahr", chosen_type, root=folder, for_writer=False)
        receipts.append({
            "position": i,
            "portal_id": "hab_und_bewahr",
            "rulebook_id": book["typ_id"],
            "original_article_type": input_type,
            "category_slug": item["category"],
            "plan_slot": item["plan_slot"],
            "source_batch_sha256": supplied_hash,
            "status": "OFFLINE_RULEBOOK_RESOLVED_NOT_WRITER_READY",
        })
        if include_rulebooks:
            receipts[-1]["rulebook"] = book  # Already selected and integrity-checked above; no second decision.
    return {"contract": "KMULTI_HAB_OFFLINE_RULEBOOK_HANDOFF_V1",
            "status": "OFFLINE_ONLY_NO_WORDPRESS_WRITES", "bindings": receipts,
            "input_unchanged": True, "writer_ready": False,
            "historical_categories_only": historical_categories_only}
