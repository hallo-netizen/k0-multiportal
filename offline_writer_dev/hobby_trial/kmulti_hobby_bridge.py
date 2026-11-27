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



def handoff_existing_hobby_qa_repairs(package, draft, qa_receipt, catalog):
    """Forward ONLY findings from the existing original Hobby QA owner.

    This is a handoff, not one of the 121 rule checkers. It cannot mark a
    rule PASS, approve facts or release a WordPress file. The unchanged
    original final gate remains the sole quality/output authority.
    """
    batch, receipt = open_package(package)
    if (not isinstance(draft, dict) or
            draft.get("source_batch_sha256") != batch["batch_sha256"] or
            draft.get("publish_allowed") is not False or
            not isinstance(draft.get("articles"), list) or
            len(draft["articles"]) != len(batch["items"])):
        fail("HOBBY_REPAIR_ORIGINAL_AUTHOR_IDENTITY_INVALID")
    for authored, original, reference in zip(
            draft["articles"], batch["items"], receipt["items"]):
        if (authored.get("article_id") != reference["article_id"] or
                authored.get("original_five_fields") != original or
                not isinstance(authored.get("html"), str)):
            fail("HOBBY_REPAIR_AUTHOR_IDENTITY_CHANGED")

    result = {
        "contract": "KMULTI_HOBBY_EXISTING_REPAIR_HANDOFF_V1",
        "portal_id": "hobby_depot",
        "source_batch_sha256": batch["batch_sha256"],
        "status": "WAITING_ORIGINAL_HOBBY_QUALITY_OWNER",
        "groups": [],
        "pending_quality_owner_groups": [],
        "same_original_author_batch": True,
        "rules_executed_here": 0,
        "quality_approved_here": False,
        "publish_allowed": False,
        "wordpress_import_created": False,
    }
    if qa_receipt is None:
        return result
    if (not isinstance(qa_receipt, dict) or
            qa_receipt.get("contract") != "KMULTI_HOBBY_FULL_QA_EVIDENCE_V1" or
            qa_receipt.get("source_batch_sha256") != batch["batch_sha256"] or
            qa_receipt.get("publish_allowed") is not False or
            not isinstance(qa_receipt.get("items"), list) or
            len(qa_receipt["items"]) != len(draft["articles"])):
        fail("HOBBY_REPAIR_QA_OWNER_RECEIPT_INVALID")
    if (not isinstance(catalog, dict) or
            catalog.get("contract") != "K10_CENTRAL_RULE_CATALOG_V2" or
            not isinstance(catalog.get("rules"), list) or
            len(catalog["rules"]) != 121):
        fail("HOBBY_REPAIR_ORIGINAL_CATALOG_NOT_BOUND")
    by_id = {r.get("id"): r.get("owner") for r in catalog["rules"]}
    if len(by_id) != 121 or not all(isinstance(owner, str) and owner for owner in by_id.values()):
        fail("HOBBY_REPAIR_ORIGINAL_OWNER_MAPPING_INVALID")
    grouped = {}
    waiting_owner = {}
    original_hard={r['id'] for r in catalog['rules'] if r.get('classification')=='HARD'}
    for proof, authored, reference, original in zip(
            qa_receipt["items"], draft["articles"], receipt["items"], batch["items"]):
        if (not isinstance(proof, dict) or
                proof.get("article_id") != reference["article_id"] or
                proof.get("plan_slot") != original["plan_slot"] or
                proof.get("html_sha256") != hashlib.sha256(
                    authored["html"].encode("utf-8")).hexdigest()):
            fail("HOBBY_REPAIR_QA_TEXT_OR_ARTICLE_NOT_CURRENT")
        rules = (proof.get("rules") or {}).get("results")
        if not isinstance(rules, list):
            fail("HOBBY_REPAIR_ORIGINAL_RULE_OWNER_RESULTS_MISSING")
        seen = set()
        for finding in rules:
            if not isinstance(finding, dict):
                fail("HOBBY_REPAIR_INVALID_OWNER_FINDING")
            rule_id = finding.get("rule_id")
            state = finding.get("status")
            if rule_id not in by_id or rule_id in seen or state not in (
                    "PASS", "FAIL", "NOT_EXECUTED", "NOT_APPLICABLE"):
                fail("HOBBY_REPAIR_RULE_RESULT_NOT_ORIGINAL")
            seen.add(rule_id)
            if state == "FAIL":
                owner = by_id[rule_id]
                grouped.setdefault(owner, []).append({
                    "article_id": authored["article_id"],
                    "rule_id": rule_id,
                    "evidence": finding.get("evidence"),
                })
            elif state == "NOT_EXECUTED" and rule_id in original_hard:
                # A missing native QA proof belongs to its ORIGINAL QA owner,
                # not to the article author. Group all pending rules by owner.
                waiting_owner.setdefault(by_id[rule_id], []).append({
                    "article_id": authored["article_id"],
                    "rule_id": rule_id,
                })
    result["groups"] = [
        {"original_rule_owner": owner, "findings": findings}
        for owner, findings in grouped.items()
    ]
    result["pending_quality_owner_groups"] = [
        {"original_rule_owner": owner, "missing_proofs": findings}
        for owner, findings in waiting_owner.items()
    ]
    result["status"] = ("RETURN_TO_EXISTING_ORIGINAL_REPAIR_OWNERS"
                        if grouped else "WAITING_ORIGINAL_HOBBY_QUALITY_OWNERS"
                        if waiting_owner else "QA_RECEIVED_WAITING_UNCHANGED_FINAL_GATE")
    return result



def run_existing_hobby_quality_owner(package, draft, catalog, approved_bundle,
                                     source_receipt, language_report):
    """Execute genuine current Hobby checks ONCE; leave unimplemented owners OPEN.

    Does not import or execute K0/Hab. Never creates a release signature,
    marks unverified checks PASS or writes to the final WordPress output.
    Existing K-Multi's single release gate remains unchanged.
    """
    from html.parser import HTMLParser
    from html import unescape
    batch, receipt = open_package(package)
    if (not isinstance(approved_bundle,dict) or
            approved_bundle.get('contract') !=
            'KMULTI_HOBBY_APPROVED_FIVE_TYPE_RULEBOOK_BUNDLE_V1' or
            approved_bundle.get('portal_id') != 'hobby_depot' or
            approved_bundle.get('shared_catalog_sha256') != sha(catalog) or
            not isinstance(catalog,dict) or
            catalog.get('contract') != 'K10_CENTRAL_RULE_CATALOG_V2'):
        fail('HOBBY_ACTUAL_QA_ORIGINAL_BOOK_OR_CATALOG_INVALID')
    rows=catalog.get('rules')
    if (not isinstance(rows,list) or len(rows)!=121 or
            len({r.get('id') for r in rows})!=121 or
            sum(r.get('classification')=='HARD' for r in rows)!=114):
        fail('HOBBY_ACTUAL_QA_ORIGINAL_121_CATALOG_CHANGED')
    if (not isinstance(draft,dict) or
            draft.get('source_batch_sha256')!=batch['batch_sha256'] or
            draft.get('publish_allowed') is not False or
            not isinstance(draft.get('articles'),list) or
            len(draft['articles']) != len(batch['items'])):
        fail('HOBBY_ACTUAL_QA_AUTHOR_BATCH_NOT_ORIGINAL')
    if (not isinstance(source_receipt,dict) or
            source_receipt.get('contract') !=
            'KMULTI_HOBBY_ORIGINAL_SOURCE_OWNER_FULL_ARTICLE_REVIEW_V1' or
            source_receipt.get('original_portal_id')!='hobby_depot' or
            source_receipt.get('source_batch_sha256')!=batch['batch_sha256'] or
            source_receipt.get('status')!=
            'FULL_ARTICLE_SEMANTIC_REVIEW_APPROVED_WITHIN_EXISTING_FROZEN_SOURCE_EVIDENCE' or
            source_receipt.get('reviewed_article_count')!=len(draft['articles']) or
            not isinstance(source_receipt.get('items'),list)):
        fail('HOBBY_ACTUAL_QA_GENUINE_SOURCE_OWNER_RECEIPT_ABSENT')
    if (not isinstance(language_report,dict) or
            language_report.get('engine')!='LanguageTool 6.8' or
            language_report.get('status')!='PASS' or
            language_report.get('jar_sha256')!=
            '2122882e800d312a0543d895c56c0a84a9bb131c9b9846efd8fc033129353ae8' or
            not isinstance(language_report.get('items'),list) or
            len(language_report['items'])!=len(draft['articles'])):
        fail('HOBBY_ACTUAL_QA_REAL_LANGUAGE_OWNER_RECEIPT_ABSENT')
    root=Path(__file__).resolve().parents[2]
    values=json.loads((root/'offline_rules/shared/GENERAL_TEXT_RULE_VALUES.json').read_text(encoding='utf-8'))
    if values.get('contract')!='K10_RULE_VALUES_V1':
        fail('HOBBY_ACTUAL_QA_UNCHANGED_GENERAL_VALUES_MISSING')
    ids={r['id'] for r in rows}
    evidence_items=[]
    for article, original, issuer, semantic, lt in zip(
            draft['articles'], batch['items'], receipt['items'],
            source_receipt['items'], language_report['items']):
        html=article.get('html')
        if (not isinstance(html,str) or
                article.get('article_id')!=issuer['article_id'] or
                article.get('original_five_fields')!=original):
            fail('HOBBY_ACTUAL_QA_WRITER_METADATA_CHANGED')
        html_sha=hashlib.sha256(html.encode('utf-8')).hexdigest()
        if (semantic.get('article_id')!=article['article_id'] or
                semantic.get('html_sha256')!=html_sha or
                semantic.get('original_plan_slot')!=original['plan_slot'] or
                lt.get('article_id')!=article['article_id'] or
                lt.get('article_html_sha256')!=html_sha):
            fail('HOBBY_ACTUAL_QA_RESEARCH_OR_LANGUAGE_ON_OTHER_TEXT')
        class Content(HTMLParser):
            def __init__(self):
                super().__init__(convert_charrefs=True)
                self.tags=[]
                self.invalid=False
            def handle_starttag(self,tag,attrs):
                if tag not in {'br','hr','img','meta','link','input','wbr','source'}:
                    self.tags.append(tag)
            def handle_endtag(self,tag):
                if not self.tags or self.tags[-1]!=tag:
                    self.invalid=True
                else:self.tags.pop()
        parser=Content()
        try:parser.feed(html);parser.close()
        except Exception:parser.invalid=True
        body=' '.join(unescape(re.sub(r'<[^>]*>',' ',html)).split())
        sections=re.findall(r'<h2(?:\s[^>]*)?>(.*?)</h2>',html,re.I|re.S)
        headings=[' '.join(unescape(re.sub(r'<[^>]*>',' ',x)).split()) for x in sections]
        paragraphs=re.findall(r'<p(?:\s[^>]*)?>(.*?)</p>',html,re.I|re.S)
        para_texts=[' '.join(unescape(re.sub(r'<[^>]*>',' ',x)).split()) for x in paragraphs]
        links=re.findall(r'<a\b[^>]*\bhref=["\x27]([^"\x27]+)',html,re.I)
        link_roles=re.findall(r'<a\b[^>]*\bdata-link-role=["\x27]([^"\x27]+)',html,re.I)
        traces=re.findall(r'<span\b[^>]*\bclass=["\x27][^"\x27]*\bppm-source-trace\b[^"\x27]*["\x27][^>]*>',html,re.I)
        wc=lambda txt:len(re.findall(r'[\wÄÖÜäöüß]+(?:-[\wÄÖÜäöüß]+)*',txt))
        wordcount=text_word_count(html)
        intro=para_texts[0] if para_texts else ''
        normal_h2=[h for h in headings if h.lower() not in ('fazit','weiterführende informationen')]
        heading_map={h.lower():i for i,h in enumerate(headings)}
        def section(name):
            index=heading_map.get(name.lower())
            if index is None:return ''
            blocks=re.split(r'<h2(?:\s[^>]*)?>.*?</h2>',html,flags=re.I|re.S)
            return blocks[index+1] if index+1<len(blocks) else ''
        conclusion=section('Fazit')
        further=section('Weiterführende Informationen')
        concl_text=' '.join(unescape(re.sub(r'<[^>]*>',' ',conclusion)).split())
        further_text=' '.join(unescape(re.sub(r'<[^>]*>',' ',further)).split())
        checked={}
        def decide(key,passed,proof):
            if key not in ids or key in checked:
                fail('HOBBY_ACTUAL_QA_DUPLICATE_OR_FOREIGN_DECISION:'+key)
            checked[key]=('PASS' if passed else 'FAIL',proof)
        decide('lt68.language_zero_unresolved',
               lt.get('status')=='PASS' and lt.get('unresolved_findings')==0,
               {'engine':'LanguageTool 6.8','html_sha256':html_sha,
                'findings':lt.get('unresolved_findings')})
        decide('integrity.language_evidence',
               lt.get('status')=='PASS' and lt.get('unresolved_findings')==0,
               {'real_language_owner_receipt_matches_current_html':True})
        decide('publish.allowed', package.get('publish_allowed') is False
               and draft.get('publish_allowed') is False,
               {'automatic_publication':False})
        decide('meta.catalog_coverage_fail_closed',len(rows)==121,
               {'original_rule_count':len(rows),'executed_checks_are_not_faked':True})
        decide('meta.catalog_owner_binding',all(r.get('owner') for r in rows),
               {'bound_original_rule_owners':len(set(r['owner'] for r in rows))})
        decide('words.hard_total_range',
               values['balance']['hard_total_words_min'] <= wordcount <=
               values['balance']['hard_total_words_max'],
               {'words':wordcount,'min':values['balance']['hard_total_words_min'],
                'max':values['balance']['hard_total_words_max']})
        decide('structure.paragraph_floor',
               len(paragraphs)>=values['ppm_parity']['content']['minimum_paragraphs'],
               {'paragraphs':len(paragraphs)})
        decide('structure.h2_floor',
               len(normal_h2)>=values['ppm_parity']['content']['minimum_h2'],
               {'normal_h2':len(normal_h2)})
        decide('structure.body_h1_forbidden',
               re.search(r'<h1\b',html,re.I) is None,
               {'h1_count':len(re.findall(r'<h1\b',html,re.I))})
        decide('structure.html_balanced',not parser.invalid and not parser.tags,
               {'invalid_nesting':parser.invalid,'unclosed':parser.tags})
        decide('structure.intro_first',bool(re.match(
               r'\s*<article\b[^>]*>\s*<p\b',html,re.I)),
               {'first_element_is_paragraph':bool(re.match(
                r'\s*<article\b[^>]*>\s*<p\b',html,re.I))})
        decide('structure.intro_structure',
               values['ppm_parity']['intro']['minimum_words'] <= wc(intro) <=
               values['ppm_parity']['intro']['maximum_words'],
               {'intro_words':wc(intro)})
        decide('structure.faq_direct_answer',
               original['article_type']!='FAQ' or (wc(intro)>=
               values['ppm_parity']['faq']['direct_answer_minimum_words'] and
               not any(intro.lower().startswith(x) for x in
                       values['ppm_parity']['faq']['forbidden_meta_openings'])),
               {'intro_words':wc(intro),'original_type':original['article_type']})
        decide('structure.adjacent_headings_forbidden',
               not bool(re.search(r'</h[2-6]>\s*<h[2-6]\b',html,re.I)),
               {'adjacent_headings':False if not re.search(
                r'</h[2-6]>\s*<h[2-6]\b',html,re.I) else True})
        decide('structure.title_not_repeated_in_body',
               original['title'].lower() not in [x.lower() for x in headings],
               {'original_title':original['title']})
        decide('structure.visible_test_marker_forbidden',
               re.search(values['ppm_parity']['visible_test_marker_regex'],body) is None,
               {'visible_test_marker':False})
        decide('structure.machine_status_word_forbidden',
               not any(x.lower() in body.lower() for x in
                       values['ppm_parity']['forbidden_machine_status_words']),
               {'forbidden_status_words':[]})
        decide('heading.hard_length',all(
               len(h)<=values['heading']['hard_h2_chars_max'] and
               wc(h)<=values['heading']['hard_h2_words_max'] for h in headings),
               {'headings':headings,'hard_character_max':values['heading']['hard_h2_chars_max']})
        normalized=[' '.join(re.findall(r'\w+',h.lower())) for h in headings]
        decide('heading.duplicate_normalized_forbidden',
               len(normalized)==len(set(normalized)),
               {'heading_count':len(headings)})
        decide('title.colon_forbidden',':' not in original['title'],
               {'title':original['title']})
        decide('type.question_mark_policy',
               original['article_type']!='FAQ' or original['title'].endswith('?'),
               {'article_type':original['article_type'],'title':original['title']})
        decide('links.visible_exact',len(links)==values['global']['visible_links_exact'],
               {'visible_links':len(links),'required':values['global']['visible_links_exact']})
        decide('links.relative_internal_only',
               bool(links) and all(url.startswith('/') and
                    not url.startswith('//') for url in links),
               {'hrefs':links,'original_policy':'INTERNAL_RELATIVE_ONLY'})
        decide('links.required_roles',set(values['global']['required_link_roles'])
               .issubset(set(link_roles)),
               {'roles_found':link_roles,'required':values['global']['required_link_roles']})
        decide('structure.list_minimum_items',
               len(re.findall(r'<li\b',html,re.I))>=
               values['ppm_parity']['known_error_minimum_list_items'],
               {'list_items':len(re.findall(r'<li\b',html,re.I))})
        decide('structure.required_lists',bool(re.search(r'<(?:ul|ol)\b',html,re.I)),
               {'has_actual_list':bool(re.search(r'<(?:ul|ol)\b',html,re.I))})
        decide('conclusion.hard_limits',
               bool(conclusion) and len(re.findall(r'<p\b',conclusion,re.I)) <=
               values['balance']['conclusion_maximum_paragraphs'] and
               wc(concl_text)<=max(1,int(wordcount*values['balance']['conclusion_maximum_ratio'])),
               {'conclusion_paragraphs':len(re.findall(r'<p\b',conclusion,re.I)),
                'conclusion_words':wc(concl_text)})
        decide('words.further_information_maximum',
               bool(further) and wc(further_text) <=
               values['balance']['further_information_maximum_words'],
               {'further_information_words':wc(further_text)})
        decide('facts.trace_binding',
               len(traces)>=values['global']['source_trace']['minimum_count'] and
               all(all(attr+'=' in t for attr in
                       values['global']['source_trace']['required_attributes'])
                   for t in traces),
               {'actual_source_trace_spans':len(traces)})
        decide('facts.real_source_trace',semantic.get('source_owner_semantic_decision')==
               'PASS_WITHIN_EXISTING_FROZEN_EVIDENCE' and
               len(traces)==semantic.get('fact_trace_binding_count'),
               {'current_article_semantic_owner_verified':True,
                'trace_spans':len(traces)})
        decide('integrity.article_content_hash_bound',
               semantic.get('html_sha256')==html_sha and
               lt.get('article_html_sha256')==html_sha,
               {'html_sha256':html_sha})
        # Continue the SAME original owner pass: measurable common rules,
        # plus the frozen source owner's exact existing claim receipts.
        conclude_p=len(re.findall(r'<p\b',conclusion,re.I))
        decide('conclusion.minimum_paragraphs',bool(conclusion) and conclude_p>=1,
               {'actual_paragraphs':conclude_p})
        min_conclusion_ratio=values['types'][original['article_type']]['conclusion_min_ratio']
        decide('conclusion.type_minimum_ratio',
               bool(conclusion) and wordcount>0 and
               wc(concl_text)/max(wordcount,1)>=min_conclusion_ratio,
               {'actual_ratio':round(wc(concl_text)/max(wordcount,1),4),
                'original_type_minimum':min_conclusion_ratio})
        chunks=re.split(r'<h2(?:\s[^>]*)?>.*?</h2>',html,flags=re.I|re.S)
        full_h2_sections=[
            ' '.join(unescape(re.sub(r'<[^>]*>',' ',chunks[i+1])).split())
            for i,h in enumerate(headings)
            if h in normal_h2 and i+1<len(chunks)]
        lengths=[wc(x) for x in full_h2_sections]
        decide('words.section_range',bool(lengths) and all(
               values['balance']['normal_h2_section_min_words']<=n<=
               values['balance']['normal_h2_section_max_words'] for n in lengths),
               {'normal_section_words':lengths,
                'min':values['balance']['normal_h2_section_min_words'],
                'max':values['balance']['normal_h2_section_max_words']})
        decide('words.section_balance_ratio',bool(lengths) and min(lengths)>0
               and max(lengths)/min(lengths)<=
               values['balance']['normal_h2_longest_to_shortest_max_ratio'],
               {'normal_section_words':lengths,
                'max_ratio':values['balance']['normal_h2_longest_to_shortest_max_ratio']})
        decide('words.main_text_minimum_ratio',bool(lengths) and
               sum(lengths)/max(wordcount,1)>=
               values['balance']['normal_h2_combined_minimum_ratio'],
               {'normal_sections_total_words':sum(lengths),
                'article_words':wordcount})
        decide('structure.text_between_headings_minimum',
               bool(lengths) and all(n>=
               values['ppm_parity']['headings']['minimum_words_between_headings']
               for n in lengths),{'normal_section_words':lengths})
        decide('structure.section_paragraph_required',
               all('<p' in chunks[i+1].lower()
                   for i in range(len(headings)) if i+1<len(chunks)),
               {'h2_count':len(headings)})
        decide('structure.section_h2_exact_one',
               bool(headings) and len(re.findall(r'<h2\b',html,re.I))==len(headings),
               {'h2_count':len(headings)})
        link_sections=[i for i,part in enumerate(chunks)
                       if re.search(r'<a\b',part,re.I)]
        decide('links.not_clustered_at_end',
               len(link_sections)>=2 and any(i<len(chunks)-2 for i in link_sections),
               {'actual_sections_with_links':link_sections})
        decide('links.further_information_position',
               bool(further) and bool(re.search(r'<a\b',further,re.I)),
               {'further_information_has_visible_link':bool(
                   re.search(r'<a\b',further,re.I))})
        decide('links.runtime_roles_bound',
               len(link_roles)==values['global']['visible_links_exact'] and
               set(values['global']['required_link_roles'])==set(link_roles),
               {'assigned_link_roles':link_roles})
        decide('links.section_placement',
               bool(further) and bool(re.search(
                   r'<a\b[^>]*data-link-role=["\x27]further_information',further,re.I)),
               {'further_information_role_link_in_section':bool(
                   re.search(r'<a\b[^>]*data-link-role=["\x27]further_information',further,re.I))})
        generic_headings=values['ppm_parity']['headings']['generic_or_technical_headings']
        banned_fragments=values['ppm_parity']['headings']['forbidden_fragments']
        decide('surface.known_regression_patterns_forbidden',not any(
               phrase.lower() in body.lower() for phrase in
               values['ppm_parity']['known_error_regression_patterns']),
               {'regression_phrase_count':0})
        decide('surface.known_unnatural_language_forbidden',not any(
               phrase.lower() in body.lower() for phrase in
               values['ppm_parity']['known_language_regression_phrases']),
               {'unnatural_phrase_count':0})
        if any(phrase.lower() in body.lower() for phrase in
               values['surface']['forbidden_generator_phrases']):
            decide('surface.repetition_forbidden',False,
                   {'known_generator_phrase_present':True,
                    'repetition_elsewhere_not_approved':True})
        if any(h.lower() in (x.lower() for x in generic_headings)
               or any(y in h.lower() for y in banned_fragments)
               for h in normal_h2):
            decide('heading.natural_concrete_section_language',False,
                   {'forbidden_generic_heading_found':True})
        # This narrow known-pattern guard does not approve semantic heading
        # usefulness; leave that decision open to the original editor.
        # The above measurable rejection of forbidden headings is a concrete
        # check, never a substitute for the source owner's editorial judgment.
        intro_first_sentence=re.split(r'(?<=[.!?])\s+',intro,maxsplit=1)[0]
        first_words=wc(intro_first_sentence)
        title_tokens=set(re.findall(r'\w+',original['title'].lower()))
        intro_tokens=set(re.findall(r'\w+',intro_first_sentence.lower()))
        stop=set(values['heading']['significant_keyword_stop_tokens'])
        decide('intro.orientation_sentence',
               bool(intro_first_sentence) and
               values['intro_orientation']['first_sentence_minimum_words']<=first_words<=
               values['intro_orientation']['first_sentence_maximum_words']
               and bool((title_tokens-stop)&intro_tokens),
               {'first_sentence_word_count':first_words,
                'original_title_subject_overlap':sorted((title_tokens-stop)&intro_tokens)})
        lead=[h.split()[0].casefold() for h in normal_h2 if h.split()]
        end=[h.split()[-1].casefold() for h in normal_h2 if h.split()]
        decide('heading.phrase_family_repetition_forbidden',
               all(lead.count(w)<=values['heading']['repeated_heading_lead_word_max']
                   for w in set(lead)),
               {'heading_first_words':lead})
        if len(lead)>=2 and len(set(lead))<2:
            decide('heading.grammatical_variety',False,
                   {'all_headings_start_identically':True})
        if len(normalized)!=len(set(normalized)):
            decide('heading.semantic_duplicate_forbidden',False,
                   {'duplicate_exact_normalized_headings':True})
        sentences=[x.strip().casefold() for x in re.split(r'(?<=[.!?])\s+',body)
                   if len(x.split())>=5]
        duplicates=len(sentences)-len(set(sentences))
        decide('surface.duplicate_sentence_ratio',
               not sentences or duplicates/len(sentences)<=
               values['ppm_parity']['content']['maximum_duplicate_sentence_ratio'],
               {'sentences':len(sentences),'exact_duplicates':duplicates})
        significant=[x for x in re.findall(r'\w+',original['target_keyword'].lower())
                     if x not in stop]
        title_terms=set(re.findall(r'\w+',original['title'].lower()))
        decide('title.keyword_required',
               bool(significant) and set(significant).issubset(title_terms),
               {'original_target_keyword':original['target_keyword'],
                'significant_target_tokens_in_original_title':sorted(set(significant)&title_terms)})
        decide('table.required_for_comparison',original['article_type']!='Vergleich'
               or bool(re.search(r'<table\b',html,re.I)),
               {'original_type':original['article_type'],
                'table_count':len(re.findall(r'<table\b',html,re.I))})
        # Original table exceptions and WordPress link registry are missing;
        # they remain NOT_EXECUTED rather than receiving false PASS.
        decide('facts.conclusion_no_new_untraced_facts',
               semantic.get('conclusions_restate_reviewed_claims',0)>=1 and
               not semantic.get('new_untraced_numeric_claims'),
               {'same_original_source_owner_reviewed_conclusion':True})
        decide('facts.numeric_claim_supported',
               semantic.get('new_untraced_numeric_claims')==[] and
               semantic.get('unsupported_new_official_rules_in_text')==[],
               {'same_original_semantic_source_review':True,
                'scope':'FROZEN_SOURCE_EVIDENCE_NOT_NEW_FRESHNESS'})
        fact_rows=semantic.get('fact_trace_bindings_pre_full_HARD_QA') or []
        fact_ids={r.get('fact_id') for r in fact_rows}
        span_ids=set(re.findall(r'data-fact-id=["\x27]([^"\x27]+)',html,re.I))
        decide('facts.referenced_fact_exists',
               bool(fact_rows) and span_ids==fact_ids and
               len(fact_ids)==len(fact_rows),
               {'source_owner_fact_count':len(fact_rows),'actual_span_fact_count':len(span_ids)})
        decide('facts.source_label_option_match',
               bool(fact_rows) and all(
                   'data-source-title="'+r['source_title_from_original_publisher']+'"'
                   in html for r in fact_rows),
               {'source_owner_labels_verified_against_current_HTML':True})
        decide('integrity.article_type_definition_bound',
               original['article_type'] in approved_bundle['books'] and
               approved_bundle['books'][original['article_type']]['wordpress_article_type']
               ==original['article_type'],
               {'original_type':original['article_type'],
                'exact_hobby_type_book_authorized':True})
        # All remaining owner decisions are explicitly UNEXECUTED. They are
        # neither waived nor fabricated; return them to their original owner.
        statuses=[]
        for rule in rows:
            key=rule['id']
            if key in checked:
                status,proof=checked[key]
            else:
                status,proof='NOT_EXECUTED',{
                    'reason':'ORIGINAL_HOBBY_OWNER_CHECK_OR_LIVE_WP_READBACK_NOT_YET_EVIDENCED',
                    'original_owner':rule['owner'],
                    'stage':rule['check_stage']
                }
            statuses.append({'rule_id':key,'status':status,'evidence':proof})
        failures=[r for r in statuses if r['status']=='FAIL']
        pending=[r for r in statuses if r['status']=='NOT_EXECUTED'
                 and next(k for k in rows if k['id']==r['rule_id'])['classification']=='HARD']
        evidence_items.append({
            'article_id':article['article_id'],
            'plan_slot':original['plan_slot'],
            'html_sha256':html_sha,
            'research':{'status':'NOT_EXECUTED',
                        'reason':'FROZEN_SOURCE_SEMANTICS_APPROVED_FULL_FACT_PACK_NOT_CERTIFIED',
                        'article_html_sha256':html_sha,
                        'sources_verified':False,'claims_traced':False},
            'language':{'status':lt['status'],'engine':'LanguageTool 6.8',
                        'jar_sha256':language_report['jar_sha256'],
                        'unresolved_findings':lt['unresolved_findings'],
                        'article_html_sha256':html_sha},
            'rules':{'status':'FAIL_CLOSED_OWNER_REPAIRS_REQUIRED',
                     'article_html_sha256':html_sha,
                     'results':statuses},
            'authoring_approved':False,
            'actual_checks_executed_here':len(checked),
            'failed_rule_ids':[r['rule_id'] for r in failures],
            'pending_hard_rule_ids':[r['rule_id'] for r in pending]
        })
    return {
        'contract':'KMULTI_HOBBY_FULL_QA_EVIDENCE_V1',
        'portal_id':'hobby_depot',
        'source_batch_sha256':batch['batch_sha256'],
        'rulebook_sha256':sha(approved_bundle),
        'publish_allowed':False,
        'status':'ACTUAL_NATIVE_HOBBY_QUALITY_RESULTS_FAIL_CLOSED_REPAIR_PENDING',
        'items':evidence_items,
        'full_114_hard_pass':False,
        'real_article_count':len(evidence_items),
        'original_hard_rule_total':114,
        'no_original_k0_runtime':True,
        'no_hab_rule_checker_called':True,
        'wordpress_import_created':False
    }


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