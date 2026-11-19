"""Nur offline: wählt genau ein eigenständiges Hab-Regelbuch; kein Schreibworkflow."""
from __future__ import annotations
import hashlib
import json
from pathlib import Path

class BindingBlocked(ValueError):
    pass

def select_rulebook(portal_id: str, article_type_id: str, *, root=None, for_writer=False):
    folder = Path(root).resolve() if root is not None else Path(__file__).resolve().parent
    manifest = json.loads((folder / "BINDING_MANIFEST.json").read_text(encoding="utf-8"))
    if portal_id != "hab_und_bewahr" or manifest.get("portal_id") != "hab_und_bewahr":
        raise BindingBlocked("WRONG_PORTAL")
    approved = {entry["type_id"]: entry for entry in manifest["accepted_types"]}
    if article_type_id not in approved:
        raise BindingBlocked("UNKNOWN_TYPE_NO_FALLBACK")
    if for_writer and not manifest.get("writer_ready", False):
        raise BindingBlocked("WRITER_NOT_READY")
    entry = approved[article_type_id]
    path = (folder / entry["file"]).resolve()
    if folder not in path.parents or path.suffix != ".json":
        raise BindingBlocked("RULEBOOK_PATH_INVALID")
    raw = path.read_bytes()
    git_sha = hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()
    if git_sha != entry["source_blob_sha"]:
        raise BindingBlocked("RULEBOOK_CHANGED_OR_CORRUPTED")
    book = json.loads(raw)
    if book.get("portal") != portal_id or book.get("typ_id") != article_type_id:
        raise BindingBlocked("RULEBOOK_IDENTITY_MISMATCH")
    if for_writer and book.get("status") != "FACHLICH_UND_TECHNISCH_FREIGEGEBEN":
        raise BindingBlocked("ARTICLE_TYPE_NOT_APPROVED")
    if "grundregeln_original_unveraendert" not in book:
        raise BindingBlocked("RULEBOOK_INCOMPLETE")
    return book
