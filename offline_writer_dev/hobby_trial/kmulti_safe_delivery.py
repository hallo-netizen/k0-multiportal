"""K-Multi final chat-download boundary, not a writer and NEVER Referenzsystem.

Only already-completed QA-owner receipts for the exact current article may
produce the single WordPress JSON, as in Referenzsystem. A failed run cannot leave an old
file behind. Historical signed deliveries remain supported, not required.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile

from kmulti_single_release import release
from kmulti_hobby_bridge import KMultiBlocked

FINAL_NAME = "KMULTI_WORDPRESS_IMPORT.json"
TRUST_ENV = "KMULTI_TRUSTED_QA_PUBLIC_KEY_HEX"
HEX_64 = re.compile(r"[0-9a-f]{64}\Z")


def clean_output_target(path):
    p = Path(path)
    if p.name != FINAL_NAME or not p.parent.exists() or not p.parent.is_dir() or p.is_symlink():
        raise KMultiBlocked("ONE_CANONICAL_OUTPUT_FILE_PATH_REQUIRED")
    return p


def load_one(path):
    p=Path(path)
    if not p.is_file() or p.is_symlink():
        raise KMultiBlocked("CURRENT_INPUT_FILE_NOT_FOUND")
    try:
        d=json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError, UnicodeError) as ex:
        raise KMultiBlocked("CURRENT_INPUT_NOT_VALID_JSON") from ex
    if not isinstance(d,dict):
        raise KMultiBlocked("CURRENT_INPUT_OBJECT_REQUIRED")
    return d


def finalize_from_current_file(input_file, draft_file, evidence_file,
                               approved_rulebook_file, certificate_file,
                               output_file, *, env=None):
    """Atomic transport only. Never manufacture evidence, approve text or call Referenzsystem."""
    output=clean_output_target(output_file)
    # Explicitly destroy a stale artifact before every attempt. A failed run
    # must not allow an older import file to be offered as this run's success.
    if output.exists():
        output.unlink()
    env=os.environ if env is None else env
    trusted=str(env.get(TRUST_ENV) or "")
    # Referenzsystem principle: the existing owner has already checked content. This
    # transport boundary consumes those exact receipts once, without asking
    # for an extra independently signed approval that Referenzsystem does not require.
    # Legacy signed deliveries stay valid, but are never required by the
    # original K-Multi workflow when no signer was configured.
    certificate_path=Path(certificate_file)
    signed_delivery=bool(trusted) or certificate_path.exists() or certificate_path.is_symlink()
    required={"ORIGINAL_WORDPRESS":input_file,"AUTHOR_DRAFT":draft_file,
              "FULL_QA_EVIDENCE":evidence_file,
              "APPROVED_RULEBOOK":approved_rulebook_file}
    if signed_delivery:
        required["TRUSTED_QA_CERTIFICATE"]=certificate_file
    absent=[name for name,path in required.items()
            if not Path(path).is_file() or Path(path).is_symlink()]
    if absent:
        if signed_delivery and HEX_64.fullmatch(trusted) is not None and len(absent)==1:
            raise KMultiBlocked("CURRENT_INPUT_FILE_NOT_FOUND")
        if signed_delivery and HEX_64.fullmatch(trusted) is None:
            absent.append("TRUSTED_QA_PUBLIC_KEY_NOT_CONFIGURED_IN_RUNNER")
        raise KMultiBlocked("KMULTI_FINAL_OWNER_INPUTS_MISSING:"+",".join(absent))
    if signed_delivery and HEX_64.fullmatch(trusted) is None:
        raise KMultiBlocked("TRUSTED_QA_PUBLIC_KEY_NOT_CONFIGURED_IN_RUNNER")
    package=load_one(input_file)
    draft=load_one(draft_file)
    evidence=load_one(evidence_file)
    book=load_one(approved_rulebook_file)
    certificate=load_one(certificate_file) if signed_delivery else None
    result=release(package,draft,evidence,book,certificate,trusted)
    if (result.get("publish_allowed") is not False or
        result.get("contract") != "PFERDE_ATELIER_WORDPRESS_IMPORT_V1" or
        not isinstance(result.get("articles"),list) or not result["articles"]):
        raise KMultiBlocked("FINAL_WORDPRESS_TRANSPORT_CONTRACT_INVALID")
    # Do not repeat editorial checks. One final *transport integrity* check.
    encoded=(json.dumps(result,ensure_ascii=False,indent=2)+"\n").encode("utf-8")
    tmp=None
    try:
        with tempfile.NamedTemporaryFile(dir=output.parent, prefix=".kmulti-verified-",
                                          suffix=".json.part",delete=False) as fp:
            tmp=Path(fp.name)
            fp.write(encoded)
            fp.flush()
            os.fsync(fp.fileno())
        if hashlib.sha256(tmp.read_bytes()).digest()!=hashlib.sha256(encoded).digest():
            raise KMultiBlocked("FINAL_TRANSPORT_BYTES_NOT_EQUAL")
        os.replace(tmp,output)
        tmp=None
    except Exception:
        if output.exists():
            output.unlink()
        raise
    finally:
        if tmp is not None and tmp.exists():
            tmp.unlink()
    # Status is already decided by the ORIGINAL QA owner. Reading its stage
    # here is transport metadata, NOT another substantive quality check.
    post_verification_pending=any(
        x.get('rules',{}).get('status')=='READY_FOR_WORDPRESS_DRAFT_VERIFY'
        for x in evidence.get('items',[]))
    return {"status":("PRE_WORDPRESS_QUALITY_CHECKED_FILE_POST_IMPORT_VERIFY_PENDING"
                      if post_verification_pending else
                      "VERIFIED_SINGLE_WORDPRESS_FILE_CREATED"),
            "article_count":len(result["articles"]),
            "path":str(output),"sha256":hashlib.sha256(encoded).hexdigest(),
            "publish_allowed":False}


def main():
    p=argparse.ArgumentParser(description="K-Multi single verified WordPress file; never Referenzsystem")
    p.add_argument("current_wordpress_upload")
    p.add_argument("author_drafts")
    p.add_argument("real_qa_evidence")
    p.add_argument("approved_portal_rulebook")
    p.add_argument("trusted_qa_certificate")
    p.add_argument("--output",required=True)
    opts=p.parse_args()
    try:
        report=finalize_from_current_file(opts.current_wordpress_upload,
          opts.author_drafts,opts.real_qa_evidence,opts.approved_portal_rulebook,
          opts.trusted_qa_certificate,opts.output)
    except (KMultiBlocked,ValueError,OSError,KeyError,TypeError) as ex:
        # Never return a success-shaped report when there is no actual file.
        print(json.dumps({"status":"BLOCKED_NO_FINAL_WORDPRESS_FILE",
                          "reason":str(ex),"publish_allowed":False},ensure_ascii=False))
        raise SystemExit(2)
    print(json.dumps(report,ensure_ascii=False))

if __name__=="__main__":
    main()