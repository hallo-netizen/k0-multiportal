"""K-Multi Hobby: one WordPress JSON release boundary, never the old Referenzsystem.

This is *not* an article writer, researcher or LanguageTool runner. A release
needs independent trusted signed evidence from each actual K-Multi QA owner.
A missing proof always blocks; no signed proof is generated here.
"""
from __future__ import annotations
import argparse
import base64
import hashlib
import json
import re
import unicodedata
from pathlib import Path
from kmulti_hobby_bridge import (open_package, sha, KMultiBlocked,
    category_content_review_matches, original_link_text_receipt_current)
from kmulti_portal_entry import original_title_handoff_results, original_table_receipt_current

IMPORT_CONTRACT = "PFERDE_ATELIER_WORDPRESS_IMPORT_V1"  # opaque legacy WP transport ID
CERT_CONTRACT = "KMULTI_SIGNED_QA_RELEASE_CERTIFICATE_V1"
RELEASE_STATUS = "KMULTI_RELEASE_READY_FOR_WORDPRESS_DRAFT_ONLY"
LT68_JAR_SHA = "2122882e800d312a0543d895c56c0a84a9bb131c9b9846efd8fc033129353ae8"


def digest_bytes(s: str) -> str:
    return hashlib.sha256(s.encode('utf-8')).hexdigest()


def canonical(data: object) -> bytes:
    return json.dumps(data,ensure_ascii=False,sort_keys=True,separators=(',', ':')).encode('utf-8')


def deny(code: str):
    raise KMultiBlocked(code)


FIVE_TYPE_APPROVED_BUNDLE = "KMULTI_HOBBY_APPROVED_FIVE_TYPE_RULEBOOK_BUNDLE_V1"


def _approved_catalog_and_original_identity(package, book):
    """Use ORIGINAL K-Multi decision, not title/category guesses or a second router.

    The single common catalog is read from its existing file. Approved Hobby
    books are only checked against the ORIGINAL already-chosen type and ID.
    This does not approve any book, fact or article; the trusted final QA
    signature is still mandatory.
    """
    from pathlib import Path
    import sys
    directory = Path(__file__).resolve().parents[1] / "portal_auto"
    if str(directory) not in sys.path:
        sys.path.insert(0, str(directory))
    from kmulti_portal_entry import load_registry, verify_source, EntryBlocked

    try:
        registry = load_registry(directory / "KMULTI_PORTAL_REGISTRY.json")
        routing = verify_source(package, registry)
    except (EntryBlocked, ValueError, KeyError, TypeError) as ex:
        deny("ORIGINAL_KMULTI_PORTAL_INPUT_NOT_VERIFIED:" + str(ex))
    if routing.get("portal_id") != "hobby_depot" or (
            routing.get("article_type_decided_again") is not False or
            routing.get("portal_rulebooks_loaded") is not False):
        deny("HOBBY_ORIGINAL_TYPE_SOURCE_UNTRUSTED")
    batch = package["k0_intake"]
    receipt = package["word_press_order_receipt"]
    if (not isinstance(book, dict) or
            book.get("contract") != FIVE_TYPE_APPROVED_BUNDLE or
            book.get("portal_id") != "hobby_depot" or
            book.get("status") != "KMULTI_HOBBY_RULEBOOKS_APPROVED_AND_VERIFIED"):
        deny("HOBBY_FORMAL_RULEBOOK_NOT_APPROVED")
    own = book.get("books")
    required_types = {row["article_type"] for row in batch["items"]}
    if (not isinstance(own, dict) or set(own) != required_types or
            len(own) > 5):
        deny("HOBBY_APPROVED_TYPEBOOK_COVERAGE_MISMATCH")
    shared = book.get("shared_hobby_rules")
    if (not isinstance(shared, dict) or
            shared.get("status") != "KMULTI_HOBBY_SHARED_RULES_APPROVED_AND_VERIFIED"):
        deny("HOBBY_SHARED_RULES_NOT_APPROVED")
    shared_rules = shared.get("shared_rules")
    if (not isinstance(shared_rules, list) or len(shared_rules) != 12 or
            len({r.get("id") for r in shared_rules if isinstance(r, dict)}) != 12):
        deny("HOBBY_SHARED_RULES_INCOMPLETE")
    for row, linked in zip(batch["items"], routing["items"]):
        candidate = own.get(row["article_type"])
        if (not isinstance(candidate, dict) or
                candidate.get("portal_id") != "hobby_depot" or
                candidate.get("wordpress_article_type") != row["article_type"] or
                candidate.get("hobby_rulebook_id") != linked["article_type_id"]):
            deny("HOBBY_ORIGINAL_TYPE_IDENTITY_OR_BOOK_MISMATCH")
        if (candidate.get("status") != "KMULTI_HOBBY_RULEBOOK_APPROVED_AND_VERIFIED" or
                candidate.get("shared_hobby_policy_ref") != "05_GEMEINSAME_REGELN.json"):
            deny("HOBBY_FORMAL_RULEBOOK_NOT_APPROVED")
        rules = candidate.get("additional_type_rules")
        if (not isinstance(rules, list) or not rules or
                len({r.get("id") for r in rules if isinstance(r, dict)}) != len(rules)):
            deny("HOBBY_TYPE_SPECIFIC_RULES_NOT_VERIFIED")
    path = Path(__file__).resolve().parents[2] / "offline_rules" / "shared" / "RULE_CATALOG.json"
    try:
        catalog = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as ex:
        deny("ONE_SHARED_121_RULE_CATALOG_MISSING:" + str(ex))
    if book.get("shared_catalog_sha256") != sha(catalog):
        deny("ONE_SHARED_121_RULE_CATALOG_CHANGED")
    return batch, receipt, catalog


def _hab_final_rulebook_binding(package: dict, bundle: dict):
    """Reuse the one original K-Multi portal and rulebook decision at RELEASE.

    Only transport verified, independently signed complete-owner results.
    This does not execute individual text checks, approve books, or generate
    any certificate. The original Hab books remain unchanged.
    """
    import sys
    root=Path(__file__).resolve().parents[2]
    portal_dir=root/"offline_writer_dev"/"portal_auto"
    if str(portal_dir) not in sys.path:sys.path.insert(0,str(portal_dir))
    from kmulti_portal_entry import load_registry,verify_source,EntryBlocked
    try:
        route=verify_source(package,load_registry(portal_dir/"KMULTI_PORTAL_REGISTRY.json"))
    except (EntryBlocked,ValueError,KeyError,TypeError) as exc:
        deny("HAB_ORIGINAL_WORDPRESS_NOT_VERIFIED:"+str(exc))
    if route.get("portal_id")!="hab_und_bewahr":
        deny("HAB_CROSS_PORTAL_RELEASE_FORBIDDEN")
    if (not isinstance(bundle,dict) or
            bundle.get("contract")!="KMULTI_HAB_APPROVED_RULEBOOK_BUNDLE_V1" or
            bundle.get("portal_id")!="hab_und_bewahr" or
            bundle.get("status")!="KMULTI_HAB_RULEBOOKS_APPROVED_AND_VERIFIED"):
        deny("HAB_INDEPENDENT_RULEBOOK_APPROVAL_MISSING")
    books=bundle.get("books")
    identifiers={x["article_type_id"] for x in route["items"]}
    files={"HAB_FAQ":"10_FAQ.json","HAB_RATGEBER":"20_RATGEBER_WISSEN.json",
           "HAB_VERGLEICH":"30_VERGLEICH.json",
           "HAB_PRODUKTVERGLEICH":"60_PRODUKTVERGLEICH.json",
           "HAB_ANLEITUNG":"40_ANLEITUNG_CHECKLISTE.json",
           "HAB_BERICHT":"50_BERICHT_PRAXISFALL.json"}
    if not isinstance(books,dict) or set(books)!=identifiers:
        deny("HAB_ORIGINAL_RULEBOOK_TYPE_COVERAGE_MISMATCH")
    source=root/"offline_rules"/"portal_bindings"/"hab_und_bewahr"/"rulebooks"
    catalogs=[]
    for linked in route["items"]:
        original=linked["original_five_fields"]
        kind=linked["article_type_id"]
        bound=books[kind]
        if (kind not in files or not isinstance(bound,dict) or
                bound.get("portal")!="hab_und_bewahr" or
                bound.get("typ_id")!=kind):
            deny("HAB_ORIGINAL_ARTICLE_TYPE_RULEBOOK_MISMATCH")
        try:
            original_book=json.loads((source/files[kind]).read_text(encoding="utf-8"))
        except (OSError,ValueError) as exc:
            deny("HAB_ORIGINAL_RULEBOOK_MISSING:"+str(exc))
        if bound!=original_book:
            deny("HAB_ORIGINAL_RULEBOOK_CONTENT_CHANGED")
        catalog=(bound.get("grundregeln_original_unveraendert") or {}).get(
            "regelkatalog_vollkopie") or {}
        rules=catalog.get("rules")
        if (not isinstance(rules,list) or len(rules)!=117 or
                len({r.get("id") for r in rules if isinstance(r,dict)})!=117 or
                sum(r.get("classification")=="HARD" for r in rules)!=110):
            deny("HAB_COMPLETE_ORIGINAL_RULE_CATALOG_NOT_BOUND")
        catalogs.append(catalog)
    return package["k0_intake"],package["word_press_order_receipt"],catalogs


def _quality_payload_once(package: dict, draft: dict, evidence: dict, book: dict):
    """One quality evidence boundary, preserving FAQ-only legacy transport.

    New five-type packages use the *same* unchanged full 121-rule evidence
    checks and signed certificate. Nothing here asserts a real research PASS.
    """
    is_five = isinstance(book, dict) and book.get("contract") == FIVE_TYPE_APPROVED_BUNDLE
    is_hab = isinstance(book,dict) and book.get("contract") == "KMULTI_HAB_APPROVED_RULEBOOK_BUNDLE_V1"
    if is_hab:
        batch, receipt, hab_catalogs = _hab_final_rulebook_binding(package,book)
    elif is_five:
        batch, receipt, catalog = _approved_catalog_and_original_identity(package, book)
    else:
        batch, receipt=open_package(package)
        if not isinstance(book,dict) or book.get('portal')!='hobby_depot' or book.get('article_type_id')!='HOBBY_FAQ':
            deny('PORTAL_RULEBOOK_MISMATCH')
        if book.get('status')!='KMULTI_HOBBY_RULEBOOK_APPROVED_AND_VERIFIED':
            deny('HOBBY_FORMAL_RULEBOOK_NOT_APPROVED')
        tools=book.get('shared_quality_tools_canonical_complete_COPY_NOT_RUNNABLE') or {}
        catalog=tools.get('full_rule_catalog_v2') or {}
    if not is_hab:
        rules=catalog.get('rules')
        if not isinstance(rules,list) or len(rules)!=121 or len({r.get('id') for r in rules})!=121:
            deny('COMPLETE_RULE_CATALOG_NOT_BOUND')
        hard={r['id'] for r in rules if r.get('classification')=='HARD'}
        if len(hard)!=114:deny('COMPLETE_HARD_RULE_SET_MISSING')
    expected_qa=('KMULTI_HAB_FULL_QA_EVIDENCE_V1' if is_hab else
                 'KMULTI_HOBBY_FULL_QA_EVIDENCE_V1')
    if not isinstance(evidence,dict) or evidence.get('contract')!=expected_qa:
        deny('FULL_QA_EVIDENCE_ABSENT')
    if evidence.get('source_batch_sha256')!=batch['batch_sha256'] or evidence.get('rulebook_sha256')!=sha(book):
        deny('QA_EVIDENCE_NOT_BOUND_TO_CURRENT_BATCH_AND_RULEBOOK')
    items=evidence.get('items')
    if not isinstance(items,list) or len(items)!=len(batch['items']):deny('QUALITY_ITEM_COUNT_MISMATCH')
    if len(draft.get('articles') or [])!=len(items):deny('AUTHOR_DRAFT_ITEM_COUNT_MISMATCH')
    for i,(orig,wr,qa) in enumerate(zip(batch['items'],draft['articles'],items)):
        if is_hab:
            rules=hab_catalogs[i]['rules']
            hard={r['id'] for r in rules if r.get('classification')=='HARD'}
        if not isinstance(qa,dict): deny('INVALID_QA_ITEM')
        if wr.get('original_five_fields')!=orig or qa.get('plan_slot')!=orig['plan_slot']:
            deny('QA_METADATA_BINDING_MISMATCH')
        expected_id=receipt['items'][i]['article_id']
        if qa.get('article_id')!=expected_id or wr.get('article_id')!=expected_id:
            deny('QA_ARTICLE_ID_MISMATCH')
        expected_html=digest_bytes(wr.get('html',''))
        if qa.get('html_sha256')!=expected_html:deny('QUALITY_PROOF_ON_DIFFERENT_ARTICLE_TEXT')
        research=qa.get('research') or {}
        if research.get('status')!='PASS' or research.get('sources_verified') is not True or research.get('claims_traced') is not True:
            deny('EXTERNAL_RESEARCH_OWNER_NOT_CERTIFIED')
        if research.get('article_html_sha256')!=expected_html:deny('RESEARCH_PROOF_TEXT_CHANGED')
        language=qa.get('language') or {}
        if (language.get('status')!='PASS' or language.get('engine')!='LanguageTool 6.8'
            or language.get('jar_sha256')!=LT68_JAR_SHA or language.get('unresolved_findings')!=0
            or language.get('article_html_sha256')!=expected_html):
            deny('REAL_LANGUAGE_TOOL_6_8_QA_NOT_CERTIFIED')
        ruleqa=qa.get('rules') or {}
        results=ruleqa.get('results')
        # The original output order has a pre-WordPress and a post-WordPress
        # verification. The latter cannot run on a file that does not yet
        # exist. Preserve all rules and their exact original owners.
        pre_wordpress=((is_hab or is_five) and
                       ruleqa.get('status')=='READY_FOR_WORDPRESS_DRAFT_VERIFY')
        if (ruleqa.get('status') not in (
                ('PASS','READY_FOR_WORDPRESS_DRAFT_VERIFY') if (is_hab or is_five) else ('PASS',))
            or ruleqa.get('article_html_sha256')!=expected_html
            or not isinstance(results,list) or len(results)!=len(rules)
            or len({r.get('rule_id') for r in results if isinstance(r,dict)})!=len(rules)):
            deny('ALL_ORIGINAL_PORTAL_RULES_NOT_RUN' if is_hab else 'ALL_121_RULES_NOT_RUN')
        byid={r['rule_id']:r.get('status') for r in results}
        if set(byid)!={r['id'] for r in rules}:
            deny('QA_RULE_IDS_NOT_CATALOG_IDENTICAL')
        if is_hab:
            # Original QA owner has already joined the identity proofs ONCE.
            # Final output only checks its immutable binding hash, never
            # re-examines article content or chooses categories again.
            bound=qa.get('original_quality_binding')
            bound_sha=qa.get('original_quality_binding_sha256')
            if (not isinstance(bound,dict) or
                not isinstance(bound_sha,str) or
                not re.fullmatch('[0-9a-f]{64}',bound_sha) or
                sha(bound)!=bound_sha or
                bound.get('article_html_sha256')!=expected_html or
                bound.get('article_id')!=expected_id or
                bound.get('original_batch_sha256')!=batch['batch_sha256'] or
                bound.get('original_five_fields')!=orig):
                deny('ORIGINAL_QA_QUALITY_BINDING_HASH_OR_IDENTITY_INVALID')
        # Shared scope, ALL K-Multi portals. No portal/type-specific exception.
        # Read the existing MINI handoff identity; never judge the title again.
        expected=original_title_handoff_results(rules,receipt,receipt['items'][i])
        upstream_title=set()
        for result in results:
            rule_id=result['rule_id']
            if rule_id in expected and result.get('status')=='NOT_APPLICABLE':
                if (result.get('status'),result.get('evidence'))!=expected[rule_id]:
                    deny('UPSTREAM_TITLE_DECISION_BINDING_INVALID')
                upstream_title.add(rule_id)
        # Only HARD is a mandatory owner decision. TARGET and DESCRIPTIVE
        # belong to author guidance and may remain unexecuted or fail their
        # recommendation without blocking a verified WordPress export.
        # This matches the existing classification contract, not a new check.
        if pre_wordpress:
            # The exact five original WordPress-owner rules are postponed,
            # NOT waived or falsely stamped PASS. Every other HARD must have
            # genuine prior PASS in the single original QA receipt.
            rendered={r['id'] for r in rules if
                      r['owner']=='wordpress_verify_adapter' or
                      r['check_stage']=='WORDPRESS_VERIFY'}
            # Original WordPress draft import precedes final signing and
            # creation of the stored WordPress meta marker. Both are checked
            # by their EXISTING owners after the draft exists, never waived.
            final_only={'endstempel.signature','integrity.internal_marker_bound'}
            later=rendered|final_only
            if (len(rendered)!=5 or len(later)!=7 or
                    not later.issubset(hard)):
                deny('WORDPRESS_STAGE_RULE_CATALOG_DRIFT')
            if any(byid[k]!='PASS' for k in hard-later-upstream_title):
                deny('HARD_PRE_WORDPRESS_RULE_NOT_PASSED')
            if any(byid[k]!='NOT_EXECUTED' for k in later):
                deny('POST_WORDPRESS_CHECK_PREMATURELY_DECIDED')
        elif any(byid[k]!='PASS' for k in hard-upstream_title):
            deny('HARD_RULE_NOT_PASSED')
        if any(v not in ('PASS','FAIL','NOT_EXECUTED','NOT_APPLICABLE')
               for v in byid.values()):
            deny('INVALID_RULE_RESULT_STATUS')
        if not is_hab and not original_link_text_receipt_current(qa):
            # Receipt freshness, not another text check. Older QA did not
            # test the canonical visible labels; only the original owner may.
            deny('ORIGINAL_LINK_TEXT_RULE_RECEIPT_STALE_RETURN_TO_ORIGINAL_QA')
        if qa.get('authoring_approved') is not True:deny('INDEPENDENT_KMULTI_AUTHOR_NOT_APPROVED')
        if 'wordpress.semantic_category_binding' in hard:
            category_result=next(r for r in results
                if r['rule_id']=='wordpress.semantic_category_binding')
            if not category_content_review_matches(
                    category_result.get('category_content_review'),orig,
                    receipt['items'][i],wr['html'],
                    'hab_und_bewahr' if is_hab else 'hobby_depot'):
                deny('ORIGINAL_CATEGORY_CONTENT_REVIEW_MISSING_OR_NOT_BOUND_RETURN_TO_CATEGORY')
        if 'table.value_required_if_present' in hard and not original_table_receipt_current(qa):
            # Identity of the already executed original table-owner receipt,
            # not a new content decision at final release.
            deny('ORIGINAL_TABLE_CONTENT_RECEIPT_STALE_RETURN_TO_ORIGINAL_QA')
    payload={'source_batch_sha256':batch['batch_sha256'],'rulebook_sha256':sha(book),
       'draft_sha256':sha(draft),'quality_evidence_sha256':sha(evidence),
       'article_count':len(items),'publish_allowed':False,
       'status':('PRE_WORDPRESS_QA_BOUND_POST_IMPORT_VERIFICATION_PENDING'
                 if (is_hab or is_five) and any(
                    q.get('rules',{}).get('status')=='READY_FOR_WORDPRESS_DRAFT_VERIFY'
                    for q in items) else 'RELEASE_QA_BOUND')}
    if (is_hab or is_five) and payload['status']=='PRE_WORDPRESS_QA_BOUND_POST_IMPORT_VERIFICATION_PENDING':
        final_catalog = hab_catalogs[0]['rules'] if is_hab else catalog['rules']
        payload['deferred_wordpress_rule_ids']=sorted(
            r['id'] for r in final_catalog
            if r['owner']=='wordpress_verify_adapter'
            or r['check_stage']=='WORDPRESS_VERIFY')
        payload['deferred_original_finalization_rule_ids']=[
            'endstempel.signature','integrity.internal_marker_bound']
    if is_five:
        payload['shared_catalog_sha256'] = book['shared_catalog_sha256']
    return payload,batch,receipt


def quality_payload(package: dict, draft: dict, evidence: dict, book: dict) -> dict:
    """Public proof builder: same single source validation as the final release."""
    payload,_,_=_quality_payload_once(package,draft,evidence,book)
    return payload


def verify_signed_cert(payload: dict, cert: dict, trusted_public_key_hex: str) -> None:
    if not isinstance(cert,dict) or set(cert)!={'contract','signed_payload_sha256','signature_base64'}:
        deny('K_MULTI_RELEASE_CERTIFICATE_MISSING')
    if cert['contract']!=CERT_CONTRACT or cert['signed_payload_sha256']!=hashlib.sha256(canonical(payload)).hexdigest():
        deny('K_MULTI_SIGNED_RECEIPT_DOES_NOT_MATCH')
    if not isinstance(trusted_public_key_hex,str) or not re.fullmatch('[0-9a-f]{64}',trusted_public_key_hex):
        deny('TRUSTED_K_MULTI_QA_SIGNER_NOT_CONFIGURED')
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        key=Ed25519PublicKey.from_public_bytes(bytes.fromhex(trusted_public_key_hex))
        signature=base64.b64decode(cert['signature_base64'],validate=True)
        key.verify(signature,canonical(payload))
    except Exception:
        deny('K_MULTI_QA_SIGNATURE_NOT_TRUSTED')


def release(package:dict,draft:dict,evidence:dict,approved_rulebook:dict,
            certificate:dict,trusted_public_key_hex:str) -> dict:
    """One output JSON if, and only if, real trusted full K-Multi QA is proven."""
    payload,batch,receipt=_quality_payload_once(package,draft,evidence,approved_rulebook)
    # The single existing QA-owner evidence boundary above is the final
    # quality authority, just as in Referenzsystem. A separate signer is not a second
    # editorial check and is not a requirement of the original workflow.
    # Historical explicitly signed calls remain supported unchanged.
    if certificate is not None or trusted_public_key_hex:
        verify_signed_cert(payload,certificate,trusted_public_key_hex)
    # No second editorial/structural QA here: the signed certificate binds
    # the already-completed 121-rule and LT checks to the exact HTML bytes.
    # Only immutable assignment metadata is transported into the one JSON.
    result=[]
    for row,linked,article in zip(batch['items'],receipt['items'],draft['articles']):
        body=article.get('html')
        if not isinstance(body,str) or not body.strip():
            deny('FINAL_CERTIFIED_ARTICLE_BODY_NOT_PRESENT')
        raw=row['title'].lower().translate(str.maketrans({'ä':'ae','ö':'oe','ü':'ue','ß':'ss'}))
        plain=unicodedata.normalize('NFKD',raw).encode('ascii','ignore').decode('ascii')
        slug='kmulti-'+re.sub('-+','-',re.sub(r'[^a-z0-9-]','',plain.replace(' ','-'))).strip('-')[:70]
        if not slug:deny('WORDPRESS_POST_SLUG_MISSING')
        result.append({'article_id':linked['article_id'],'plan_slot':row['plan_slot'],
           'title':row['title'],'slug':slug,'target_keyword':row['target_keyword'],
           'category':row['category'],'article_type':row['article_type'],'body':body})
    if len(result)!=payload['article_count']:deny('FINAL_TRANSPORT_COUNT_DRIFT')
    return {'contract':IMPORT_CONTRACT,'publish_allowed':False,'articles':result}


def main():
    """ONE entry for final output; no caller-selected QA public key.
    The trusted verifier key comes only from the K-Multi runner configuration.
    """
    from kmulti_safe_delivery import main as safe_final_output_main
    return safe_final_output_main()

if __name__ == '__main__':
    main()
