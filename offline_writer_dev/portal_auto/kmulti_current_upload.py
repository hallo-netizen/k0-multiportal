"""Choose ONLY an actually newly added JSON from the current GitHub push.
No old GitHub run, no fixture substitution, no default batch. No Referenzsystem call.
"""
from __future__ import annotations
import re
from pathlib import Path

FILENAME=re.compile(r"kmulti_inbox/[A-Za-z0-9][A-Za-z0-9_.-]{0,119}\.json\Z")
# Existing original source owner receipts for both active portals. Transport
# routing only; this never decides article facts or changes QA approval.
SOURCE_REVIEW_CONTRACTS = {
    "hobby_depot": "KMULTI_HOBBY_ORIGINAL_SOURCE_OWNER_FULL_ARTICLE_REVIEW_V1",
    "hab_und_bewahr": "KMULTI_HAB_ORIGINAL_SOURCE_OWNER_FULL_ARTICLE_REVIEW_V1",
}

class UploadBlocked(ValueError): pass


def select_current_upload(added_paths, repo_root):
    """Return None for code-only commits (no upload); forbid 2+ and unsafe names."""
    if not isinstance(added_paths,list):
        raise UploadBlocked('CURRENT_GITHUB_COMMIT_CHANGED_FILES_INVALID')
    matched=[str(x) for x in added_paths if str(x).startswith('kmulti_inbox/')]
    if not matched:
        return None
    if len(matched)!=1:
        raise UploadBlocked('REQUIRE_EXACTLY_ONE_FRESH_WORDPRESS_UPLOAD')
    rel=matched[0]
    if not FILENAME.fullmatch(rel):
        raise UploadBlocked('UNSAFE_WORDPRESS_UPLOAD_PATH')
    path=Path(repo_root)/rel
    if not path.is_file() or path.is_symlink():
        raise UploadBlocked('FRESH_WORDPRESS_UPLOAD_NOT_REGULAR_FILE')
    return rel


def guard_git_diff(before, after):
    import subprocess
    if not re.fullmatch('[0-9a-f]{40}',str(before)) or not re.fullmatch('[0-9a-f]{40}',str(after)):
        raise UploadBlocked('INVALID_CURRENT_GITHUB_COMMIT_BOUNDARY')
    run=subprocess.run(['git','diff','--name-only','--diff-filter=A',before,after,'--','kmulti_inbox/*.json'],
                       check=False,capture_output=True,text=True,timeout=15)
    if run.returncode!=0:
        raise UploadBlocked('CURRENT_GITHUB_DIFF_NOT_AVAILABLE')
    return run.stdout.splitlines()

def select_author_submission_original(before, after, repo_root):
    """Existing single-file intake also resumes on ONE actual new writer draft.

    Mirrors Referenzsystem's *handoff*, not its code: the draft points to a verified
    immutable original WordPress batch. Never fall back to a different batch.
    The subsequent original portal routing and author owner still run.
    """
    import json
    import subprocess
    if not re.fullmatch(r"[a-f0-9]{40}", str(before)) or not re.fullmatch(
            r"[a-f0-9]{40}", str(after)):
        raise UploadBlocked("CURRENT_AUTHOR_GIT_BOUNDARY_INVALID")
    run = subprocess.run(
        ["git", "diff", "--name-only", "--diff-filter=AM", before, after,
         "--", "kmulti_research_requests/*.json", "kmulti_author_drafts/*.json", "kmulti_qa_evidence/*.json", "kmulti_source_semantic_reviews/*.json",
         "kmulti_approved_rulebooks/*.json", "kmulti_qa_certificates/*.json"],
        check=False, capture_output=True, text=True, timeout=15)
    if run.returncode:
        raise UploadBlocked("CURRENT_AUTHOR_DIFF_UNAVAILABLE")
    changed = run.stdout.splitlines()
    if not changed:
        return None
    # One original WordPress batch may return a real research correction and
    # a real author manuscript together. They are two original owners of ONE
    # immutable batch, not two competing user orders. Both get validated below.
    if len(changed) == 2:
        paired={}
        for rel in changed:
            m=re.fullmatch(r"(kmulti_research_requests|kmulti_author_drafts)/([0-9a-f]{64})\\.json",rel)
            if m:
                paired[m.group(1)]=(m.group(2),rel)
        if set(paired)=={"kmulti_research_requests","kmulti_author_drafts"}:
            research_sha,research_rel=paired["kmulti_research_requests"]
            author_sha,author_rel=paired["kmulti_author_drafts"]
            if research_sha!=author_sha:
                raise UploadBlocked("CURRENT_RESEARCH_AUTHOR_DIFFERENT_BATCH")
            for rel in (research_rel,author_rel):
                path=Path(repo_root)/rel
                if not path.is_file() or path.is_symlink():
                    raise UploadBlocked("CURRENT_RESEARCH_AUTHOR_NOT_REGULAR_FILE")
            try:
                research=json.loads((Path(repo_root)/research_rel).read_text(encoding="utf-8"))
                author=json.loads((Path(repo_root)/author_rel).read_text(encoding="utf-8"))
            except (OSError,ValueError,UnicodeError) as exc:
                raise UploadBlocked("CURRENT_RESEARCH_AUTHOR_INVALID_JSON") from exc
            facts=research.get("evidence_by_position")
            articles=author.get("articles")
            if (research.get("contract")!="KMULTI_COMMON_ORIGINAL_CHAT_RESEARCH_SUBMISSION_V1"
                    or research.get("source_batch_sha256")!=research_sha
                    or research.get("research_owner")!="ONE_PORTAL_NEUTRAL_SOURCE_OWNER"
                    or research.get("portal_text_rules_loaded") is not False
                    or research.get("article_metadata_redecided") is not False
                    or research.get("publish_allowed") is not False
                    or author.get("contract")!="KMULTI_HOBBY_AUTHOR_DRAFT_V1"
                    or author.get("source_batch_sha256")!=research_sha
                    or author.get("publish_allowed") is not False
                    or not isinstance(facts,list) or not facts
                    or not isinstance(articles,list) or len(articles)!=len(facts)
                    or any(not isinstance(item,dict) or
                           item.get("position")!=i or not isinstance(item.get("facts"),list)
                           or not item["facts"] for i,item in enumerate(facts))
                    or any(not isinstance(item,dict) or
                           not isinstance(item.get("article_id"),str) or
                           not isinstance(item.get("html"),str) or not item["html"]
                           for item in articles)):
                raise UploadBlocked("CURRENT_RESEARCH_AUTHOR_SAME_BATCH_INVALID")
            # Leave source evidence for its one native real-source verifier and
            # author manuscript for the original author/LT/QA owner. No PASS.
            changed=[research_rel]
    # One original author correction may atomically update BOTH its
    # manuscript and its corresponding original source owner's proof. That is
    # ONE batch and ONE correction, not two different author submissions.
    if len(changed) == 2:
        import hashlib
        import subprocess as sp
        candidates = set(changed)
        ids = {
            re.fullmatch(r"kmulti_(?:author_drafts|source_semantic_reviews)/([0-9a-f]{64})\.json", p)
            for p in changed
        }
        if (None in ids or len({m.group(1) for m in ids}) != 1):
            raise UploadBlocked("EXACTLY_ONE_CURRENT_AUTHOR_SUBMISSION_REQUIRED")
        source_hash = next(iter(ids)).group(1)
        author_name = "kmulti_author_drafts/" + source_hash + ".json"
        source_name = "kmulti_source_semantic_reviews/" + source_hash + ".json"
        if candidates != {author_name, source_name}:
            raise UploadBlocked("EXACTLY_ONE_CURRENT_AUTHOR_SUBMISSION_REQUIRED")
        author_file = Path(repo_root) / author_name
        source_file = Path(repo_root) / source_name
        if (not author_file.is_file() or author_file.is_symlink()
                or not source_file.is_file() or source_file.is_symlink()):
            raise UploadBlocked("CURRENT_AUTHOR_SUBMISSION_NOT_REGULAR_FILE")
        try:
            author_obj = json.loads(author_file.read_text(encoding="utf-8"))
            source_obj = json.loads(source_file.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, ValueError) as exc:
            raise UploadBlocked("CURRENT_AUTHOR_SOURCE_PAIR_INVALID_JSON") from exc
        if (author_obj.get("source_batch_sha256") != source_hash
                or author_obj.get("publish_allowed") is not False
                or source_obj.get("source_batch_sha256") != source_hash
                or source_obj.get("original_portal_id") not in SOURCE_REVIEW_CONTRACTS
                or source_obj.get("contract") != SOURCE_REVIEW_CONTRACTS.get(
                    source_obj.get("original_portal_id"))):
            raise UploadBlocked("CURRENT_AUTHOR_SOURCE_PAIR_IDENTITY_INVALID")
        authors = author_obj.get("articles")
        evidence = source_obj.get("items")
        if (not isinstance(authors,list) or not authors
                or not isinstance(evidence,list) or len(authors) != len(evidence)):
            raise UploadBlocked("CURRENT_AUTHOR_SOURCE_PAIR_COUNT_INVALID")
        blob = sp.run(["git","hash-object","--",str(author_file)],capture_output=True,text=True,
                      timeout=15,check=False)
        if (blob.returncode or
                source_obj.get("original_author_manuscript_blob_sha") != blob.stdout.strip()):
            raise UploadBlocked("CURRENT_AUTHOR_SOURCE_PAIR_BLOB_MISMATCH")
        for authored, reviewed in zip(authors,evidence):
            if (authored.get("article_id") != reviewed.get("article_id")
                    or reviewed.get("html_sha256") != hashlib.sha256(
                        authored.get("html","").encode("utf-8")).hexdigest()):
                raise UploadBlocked("CURRENT_AUTHOR_SOURCE_PAIR_HTML_MISMATCH")
        changed = [source_name]
    if len(changed) != 1:
        raise UploadBlocked("EXACTLY_ONE_CURRENT_AUTHOR_SUBMISSION_REQUIRED")
    draft_name = changed[0]
    m = re.fullmatch(r"(kmulti_research_requests|kmulti_author_drafts|kmulti_qa_evidence|kmulti_source_semantic_reviews|kmulti_approved_rulebooks|kmulti_qa_certificates)/([0-9a-f]{64})\.json", draft_name)
    if not m:
        raise UploadBlocked("AUTHOR_SUBMISSION_FILENAME_INVALID")
    target = Path(repo_root) / draft_name
    if not target.is_file() or target.is_symlink():
        raise UploadBlocked("AUTHOR_SUBMISSION_NOT_REGULAR_FILE")
    try:
        draft = json.loads(target.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, ValueError) as exc:
        raise UploadBlocked("CURRENT_AUTHOR_SUBMISSION_INVALID_JSON") from exc
    owner_kind = m.group(1)
    source_hash = m.group(2)
    if not isinstance(draft, dict):
        raise UploadBlocked("CURRENT_OWNER_SUBMISSION_NOT_OBJECT")
    if owner_kind == "kmulti_author_drafts":
        if (draft.get("source_batch_sha256") != source_hash or
                draft.get("publish_allowed") is not False or
                not isinstance(draft.get("articles"), list) or
                not draft["articles"]):
            raise UploadBlocked("CURRENT_AUTHOR_SUBMISSION_IDENTITY_INVALID")
    elif owner_kind == "kmulti_source_semantic_reviews":
        # Original K-Multi SOURCE owner review for Hab or Hobby, unchanged
        # identity and original QA responsibility; never run K0 here.
        if (draft.get("original_portal_id") not in SOURCE_REVIEW_CONTRACTS
                or draft.get("contract") != SOURCE_REVIEW_CONTRACTS.get(
                    draft.get("original_portal_id"))
                or draft.get("source_batch_sha256") != source_hash
                or draft.get("publish_allowed") is not False
                or not isinstance(draft.get("items"),list)
                or not draft["items"]):
            raise UploadBlocked("CURRENT_HOBBY_ORIGINAL_SOURCE_OWNER_IDENTITY_INVALID")
    elif owner_kind == "kmulti_research_requests":
        # The SAME existing original intake accepts its two original research
        # handoff contracts. This routes the researcher's work; only the one
        # native source owner can independently verify the actual excerpts.
        if draft.get("contract") == "KMULTI_HAB_REAL_SOURCE_EVIDENCE_REQUEST_V1":
            valid = isinstance(draft.get("items"), list) and bool(draft["items"])
        elif draft.get("contract") == "KMULTI_COMMON_ORIGINAL_CHAT_RESEARCH_SUBMISSION_V1":
            evidence = draft.get("evidence_by_position")
            valid = (
                draft.get("research_owner") == "ONE_PORTAL_NEUTRAL_SOURCE_OWNER"
                and draft.get("publish_allowed") is False
                and draft.get("portal_text_rules_loaded") is False
                and draft.get("article_metadata_redecided") is False
                and isinstance(evidence, list) and bool(evidence)
                and all(isinstance(item, dict) and
                        item.get("position") == i and
                        isinstance(item.get("facts"), list) and item["facts"]
                        for i, item in enumerate(evidence)))
        else:
            valid = False
        if draft.get("source_batch_sha256") != source_hash or not valid:
            raise UploadBlocked("CURRENT_RESEARCH_SUBMISSION_IDENTITY_INVALID")
    elif owner_kind == "kmulti_qa_certificates":
        if (draft.get("contract") != "KMULTI_SIGNED_QA_RELEASE_CERTIFICATE_V1" or
                not isinstance(draft.get("signed_payload_sha256"), str) or
                not isinstance(draft.get("signature_base64"), str)):
            raise UploadBlocked("CURRENT_QA_CERTIFICATE_FORMAT_INVALID")
    elif owner_kind == "kmulti_qa_evidence":
        if (draft.get("source_batch_sha256") != source_hash or
                draft.get("publish_allowed") is not False):
            raise UploadBlocked("CURRENT_QA_EVIDENCE_NOT_BOUND_TO_ORIGINAL")
    else:
        # Book approval is not granted by the presence of a JSON file.
        # The original final release owner checks the exact bound books
        # and the independently signed payload once at output.
        if draft.get("portal_id") not in ("hab_und_bewahr", "hobby_depot"):
            raise UploadBlocked("CURRENT_QA_RULEBOOK_PORTAL_INVALID")
    # Several real-wordpress replay files may contain the exact same batch.
    # They are safe only if their original WordPress envelope is IDENTICAL.
    # Only the existing K-Multi ORIGINAL intake validator can identify
    # a real WordPress source. A deliberately falsified test JSON may copy
    # an authentic batch hash; it must not poison future author/QA returns.
    # No new portal/type/editorial decision or alternate validator.
    from kmulti_portal_entry import verify_source, load_registry, EntryBlocked
    registry = load_registry(Path(__file__).with_name("KMULTI_PORTAL_REGISTRY.json"))
    selected = None
    original_bytes = None
    for candidate in sorted((Path(repo_root) / "kmulti_inbox").glob("*.json")):
        if candidate.is_symlink() or not candidate.is_file():
            continue
        try:
            raw = candidate.read_bytes()
            obj = json.loads(raw)
        except (OSError, UnicodeError, ValueError):
            continue
        if (not isinstance(obj, dict) or
                not isinstance(obj.get("k0_intake"), dict) or
                obj["k0_intake"].get("batch_sha256") != source_hash):
            continue
        try:
            verified = verify_source(obj, registry)
        except (EntryBlocked, KeyError, TypeError, ValueError):
            # Invalid/replayed negative-test material cannot override the
            # immutable original source selected for a real author return.
            continue
        if verified["source_batch_sha256"] != source_hash:
            raise UploadBlocked("CURRENT_AUTHOR_ORIGINAL_SOURCE_IDENTITY_MISMATCH")
        if original_bytes is not None and raw != original_bytes:
            raise UploadBlocked("CURRENT_AUTHOR_BATCH_AMBIGUOUS_ORIGINAL")
        original_bytes = raw
        selected = candidate
    if selected is None:
        raise UploadBlocked("CURRENT_AUTHOR_ORIGINAL_WORDPRESS_FILE_MISSING")
    return selected.relative_to(repo_root).as_posix()
