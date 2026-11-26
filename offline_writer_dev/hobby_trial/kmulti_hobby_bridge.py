"""Independent K-Multi Hobbydepot test entry/exit (NO legacy Referenzsystem calls).

The signed WordPress five-field decision remains its only authority.
All outputs from this script remain OFFLINE_TEST_ONLY until the independent
K-Multi research/writer/LanguageTool quality gates are connected and passed.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import re
from pathlib import Path
from urllib.parse import urlparse

ORIGINAL_ITEMS = ("title", "target_keyword", "category", "article_type", "plan_slot")
BATCH_KEYS = {"contract", "status", "item_count", "publish_allowed", "content_or_format_payload_present", "items", "batch_sha256"}
TRIAL_CONTRACT = "KMULTI_HOBBY_INDEPENDENT_TRIAL_V1"
WRITER_CONTRACT = "KMULTI_HOBBY_AUTHOR_DRAFT_V1"
HOST = "www.hobby-depot.de"
ARTICLE_TYPES = {"FAQ": "HOBBY_FAQ"}  # only proven three current trial items; no generic fallback
ALLOWED_DOMAIN_ENDINGS = ("dsb.de", "dfbv.de", "bssb.de", "bsc-heidelberg.de", "bsv-erlangen.de", "bsc-karlsruhe.de", "tsv-jahn-freising.de")

class KMultiBlocked(ValueError):
    pass


def fail(reason):
    raise KMultiBlocked(reason)


def sha(value):
    raw = json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def exact_object(v, names, code):
    if not isinstance(v, dict) or set(v) != set(names):
        fail(code)


def open_package(package):
    """One actual WP Referenzsystem-export envelope; *never* call the Referenzsystem writer/runtime."""
    if not isinstance(package, dict) or set(package) != {"contract", "publish_allowed", "k0_intake", "word_press_order_receipt"}:
        fail("PACKAGE_FIELDS_CHANGED")
    if package["contract"] != "WP_K0_UPLOAD_PACKAGE_V1" or package["publish_allowed"] is not False:
        fail("ORIGINAL_WORDPRESS_ENVELOPE_INVALID")
    batch, receipt = package["k0_intake"], package["word_press_order_receipt"]
    exact_object(batch, BATCH_KEYS, "BATCH_FIELDS_INVALID")
    if batch["contract"] != "PSERC_TEXTMACHINE_METADATA_BATCH_V2" or batch["status"] != "READY_FOR_TEXTMACHINE_METADATA_INTAKE":
        fail("BATCH_CONTRACT_INVALID")
    if batch["publish_allowed"] is not False or batch["content_or_format_payload_present"] is not False:
        fail("ARTICLE_CONTENT_OR_PUBLISH_IN_INTAKE")
    if sha({k: v for k, v in batch.items() if k != "batch_sha256"}) != batch.get("batch_sha256"):
        fail("BATCH_IDENTITY_TAMPERED")
    rows = batch["items"]
    if not isinstance(rows, list) or not rows or len(rows) != batch["item_count"]:
        fail("BATCH_COUNT_INVALID")
    if not isinstance(receipt, dict) or receipt.get("contract") != "WP_K0_SOURCE_RECEIPT_V1" or receipt.get("source") != "CENTRAL_WORDPRESS_ORDER_REGISTRY":
        fail("WORDPRESS_RECEIPT_INVALID")
    if receipt.get("site_host") != HOST or receipt.get("publish_allowed") is not False:
        fail("PORTAL_IDENTITY_INVALID_NO_FALLBACK")
    if sha({k: v for k, v in receipt.items() if k != "manifest_sha256"}) != receipt.get("manifest_sha256"):
        fail("WORDPRESS_MANIFEST_CHANGED")
    if receipt.get("next_textmachine_metadata_batch") != batch:
        fail("RECEIPT_BATCH_NOT_IDENTICAL")
    ritems = receipt.get("items")
    if not isinstance(ritems, list) or len(ritems) != len(rows):
        fail("WORDPRESS_ORDER_COUNT_INVALID")
    seen = set()
    for i, (row, ri) in enumerate(zip(rows, ritems)):
        exact_object(row, ORIGINAL_ITEMS, "ORIGINAL_FIVE_FIELDS_CHANGED")
        if not all(isinstance(v, str) and v.strip() for v in row.values()):
            fail("EMPTY_ARTICLE_FIELD")
        if not re.fullmatch(r"[0-9a-f]{64}", row["plan_slot"]):
            fail("INVALID_FROZEN_SLOT")
        if row["article_type"] not in ARTICLE_TYPES:
            fail("ARTICLE_TYPE_NOT_BOUND_FOR_TEST")
        if not isinstance(ri, dict) or ri.get("metadata_binding") != row:
            fail("RECEIPT_ARTICLE_FIELDS_CHANGED")
        aid = ri.get("article_id", "")
        if not isinstance(aid, str) or not re.fullmatch(r"article:[0-9a-f]{24}", aid):
            fail("WRONG_CANONICAL_ARTICLE_ID")
        expected = hashlib.sha256(("pserc-plan-slot-v2|" + aid).encode("utf-8")).hexdigest()
        if expected != row["plan_slot"]:
            fail("ARTICLE_ID_PLAN_SLOT_DIFFER")
        if aid in seen or row["plan_slot"] in seen:
            fail("DUPLICATE_ARTICLE")
        seen.update((aid, row["plan_slot"]))
    return batch, receipt


def verify_own_rulebook(path):
    """Read the actual independent K-Multi Hobby FAQ candidate, not another portal."""
    book=json.loads(Path(path).read_text(encoding="utf-8"))
    if book.get("portal")!="hobby_depot" or book.get("article_type_id")!="HOBBY_FAQ":
        fail("OTHER_PORTAL_OR_TYPE_RULEBOOK")
    if book.get("status")!="NOT_APPROVED_OFFLINE_ONLY_NO_WRITER":
        fail("UNEXPECTED_RULEBOOK_APPROVAL_STATE")
    catalog=(book.get("shared_quality_tools_canonical_complete_COPY_NOT_RUNNABLE") or {}).get("full_rule_catalog_v2") or {}
    rules=catalog.get("rules")
    if not isinstance(rules,list) or len(rules)!=121 or sum(x.get("classification")=="HARD" for x in rules)!=114:
        fail("FULL_CURRENT_RULE_CATALOG_MISSING")
    if (book.get("technical_gate") or {}).get("writer_can_run") is not False:
        fail("UNPROVEN_WRITER_RULEBOOK_NOT_BLOCKED")
    return {"portal":book["portal"],"type":book["article_type_id"],"full_rules":121,"hard_rules":114,"status":book["status"]}


def prepare(package, *, rulebook_path=None):
    batch, receipt = open_package(package)
    own_book=verify_own_rulebook(rulebook_path) if rulebook_path else None
    items=[]
    for row, signed in zip(batch["items"], receipt["items"]):
        items.append({"article_id":signed["article_id"],"original_five_fields":dict(row),
             "existing_search_intent":signed.get("search_intent", ""),
             "portal_id":"hobby_depot","own_rulebook":"HOBBY_FAQ",
             "research_status":"SOURCES_NOT_YET_AUTHORIZED","writer_status":"WAITING_FOR_VERIFIED_FACTS"})
    return {"contract":TRIAL_CONTRACT,"status":"KMULTI_RESEARCH_FIRST_OFFLINE_TEST_ONLY",
      "source_batch_sha256":batch["batch_sha256"],"portal_id":"hobby_depot","publish_allowed":False,
      "writer_can_run":False,"original_metadata_changed":False,
      "own_rulebook_verified":own_book,"items":items}


def text_word_count(body):
    plain=re.sub(r"<[^>]*>"," ",body)
    return len(re.findall(r"\b[\wÄÖÜäöüß-]+\b",plain))


def _valid_official_url(url):
    if not isinstance(url, str):return False
    u=urlparse(url)
    host=(u.hostname or "").lower()
    return u.scheme=="https" and any(host==x or host.endswith("."+x) for x in ALLOWED_DOMAIN_ENDINGS)


def verify_draft_and_make_preview(package, draft, *, rulebook_path=None):
    """One structural QA owner; never claim LT68/full 121-rule certification.

    This independent check is NOT a second category/subject/type decision.
    It compares frozen signed metadata and records visible-content trial findings.
    """
    batch, receipt = open_package(package)
    own_book=verify_own_rulebook(rulebook_path) if rulebook_path else None
    exact_object(draft, {"contract","source_batch_sha256","publish_allowed","articles"}, "DRAFT_FIELDS_INVALID")
    if draft["contract"] != WRITER_CONTRACT or draft["source_batch_sha256"] != batch["batch_sha256"] or draft["publish_allowed"] is not False:
        fail("DRAFT_UNTRUSTED_OR_OTHER_BATCH")
    drs = draft["articles"]
    if not isinstance(drs, list) or len(drs) != len(batch["items"]):
        fail("WRITTEN_ARTICLE_COUNT_MISMATCH")
    out=[]
    for i,(row,record,dr) in enumerate(zip(batch["items"],receipt["items"],drs)):
        exact_object(dr, {"article_id","original_five_fields","html","sources"}, "AUTHOR_RECORD_FIELDS_INVALID")
        if dr["article_id"]!=record["article_id"] or dr["original_five_fields"]!=row:
            fail("FROZEN_METADATA_OR_ARTICLE_ID_CHANGED")
        body=dr["html"]
        if not isinstance(body,str) or not body.startswith("<article") or "<script" in body.lower() or "<iframe" in body.lower():
            fail("WRITTEN_BODY_INVALID")
        # This trial preview may record counts, but cannot make a SECOND
        # general text-length/heading/paragraph decision. The existing ONE
        # Hobby quality owner inherits the unchanged shared rules and
        # returns one collective author-repair report for the original batch.
        num=text_word_count(body)
        sections=len(re.findall(r"<h2(?:\\s[^>]*)?>",body,re.I))
        if not isinstance(dr["sources"],list) or len(dr["sources"])<2 or not all(_valid_official_url(s) for s in dr["sources"]):
            fail("DRAFT_SOURCES_MISSING_OR_UNAPPROVED_DOMAINS")
        if len(set(dr["sources"]))!=len(dr["sources"]):fail("DRAFT_SOURCES_DUPLICATE")
        spelled=row["title"].lower().translate(str.maketrans({"ä":"ae","ö":"oe","ü":"ue","ß":"ss"}))
        slug="kmulti-" + re.sub(r"[^a-z0-9-]","",__import__("unicodedata").normalize("NFKD",spelled).encode("ascii","ignore").decode("ascii").replace(" ","-"))
        slug=re.sub("-+","-",slug).strip("-")[:70]
        out.append({"article_id":dr["article_id"],"plan_slot":row["plan_slot"],"title":row["title"],
          "target_keyword":row["target_keyword"],"category":row["category"],"article_type":row["article_type"],
          "slug":slug,"body":body,"sources":dr["sources"],"word_count":num,"h2_count":sections})
    return {"contract":"KMULTI_HOBBY_WORDPRESS_PREVIEW_V1", "source_intake_sha256":batch["batch_sha256"],
       "status":"STRUCTURAL_TRIAL_METADATA_ONLY_GENERAL_FORMAL_OWNER_PENDING",
       "authoring_system":"KMULTI_INDEPENDENT_TRIAL", "article_count":len(out),
       "publish_allowed":False,"ready_for_wordpress_import":False,
       "own_rulebook_verified":own_book,
       "missing_full_quality_proof":["INDEPENDENT_KMULTI_FULL_121_RULE_QA","LANGUAGETOOL_6_8","SIGNED_AUTHORING_RESEARCH_RECEIPTS"],
       "articles":out}


def main():
    ap=argparse.ArgumentParser(description="Independent K-Multi Hobby trial; NEVER touches Referenzsystem")
    ap.add_argument("mode",choices=("prepare","preview"))
    ap.add_argument("original_package")
    ap.add_argument("draft",nargs="?",help="K-Multi-authored article drafts, preview mode only")
    ap.add_argument("--output",required=True)
    ap.add_argument("--rulebook",default=None,help="independent Hobby FAQ book for actual repo check")
    args=ap.parse_args()
    src=json.loads(Path(args.original_package).read_text(encoding="utf-8"))
    if args.mode=="prepare":res=prepare(src,rulebook_path=args.rulebook)
    else:
        if not args.draft:ap.error("preview needs a K-Multi draft file")
        res=verify_draft_and_make_preview(src,json.loads(Path(args.draft).read_text(encoding="utf-8")),rulebook_path=args.rulebook)
    Path(args.output).write_text(json.dumps(res,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"status":res["status"],"item_count":len(res["items"] if "items" in res else res["articles"]),"output":args.output},ensure_ascii=False))

if __name__=="__main__":main()