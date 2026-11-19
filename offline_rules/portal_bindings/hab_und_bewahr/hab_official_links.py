"""Hab: optional official-government informational footnote renderer.

This is a single output-only helper, NOT an additional post-hoc article checker.
It does not select whether a reference is useful; that remains the existing
single editorial decision. It never accepts unchecked URLs from an article.
It is not called by the writer yet.
"""
from __future__ import annotations
from html import escape
from pathlib import Path
import json
import hashlib

class OfficialLinkBlocked(ValueError):
    pass

def render_official_footer(source_ids=None, *, root=None):
    if source_ids is None or source_ids == []:
        return ""
    if not isinstance(source_ids, list):
        raise OfficialLinkBlocked("SOURCE_SELECTION_NOT_LIST")
    folder = Path(root).resolve() if root else Path(__file__).resolve().parent
    raw = (folder / "HAB_APPROVED_STATE_LINKS.json").read_bytes()
    digest = hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()
    if digest != "3cde7166aa2b8eb13699caa3fb70da2afed283ea":
        raise OfficialLinkBlocked("GOVERNMENT_SOURCE_LIST_CHANGED")
    state = json.loads(raw)
    if state.get("contract") != "HAB_STATE_ORIGINAL_SOURCES_V1":
        raise OfficialLinkBlocked("STATE_LINK_REGISTRY_NOT_APPROVED")
    known = {s["id"]: s for s in state["sources"]}
    if len(known) != len(state["sources"]):
        raise OfficialLinkBlocked("STATE_LINK_REGISTRY_DUPLICATE_ID")
    if any(not isinstance(x, str) for x in source_ids):
        raise OfficialLinkBlocked("UNKNOWN_OR_NONSTATE_SOURCE")
    if len(set(source_ids)) != len(source_ids):
        raise OfficialLinkBlocked("DUPLICATE_LINK")
    links = []
    for source_id in source_ids:
        if not isinstance(source_id, str) or source_id not in known:
            raise OfficialLinkBlocked("UNKNOWN_OR_NONSTATE_SOURCE")
        source = known[source_id]
        url = source["url"]
        # Canonical, publisher-owned full root URLs only (no arbitrary URL input).
        from urllib.parse import urlsplit
        parts = urlsplit(url)
        if parts.scheme != "https" or parts.username or parts.password or parts.query or parts.fragment or parts.path not in ("/","") or parts.hostname is None:
            raise OfficialLinkBlocked("UNSAFE_STATE_LINK_TARGET")
        links.append('<a href="' + escape(url,quote=True) +
                     '" rel="nofollow">' + escape(source["title"]) + '</a>')
    return ('<p class="hab-official-information">Weiterführende amtliche Informationen: '
            + "; ".join(links) + "</p>")
