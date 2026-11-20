"""K-Multi Hobby: one WordPress JSON release boundary, never the old K0.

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
from kmulti_hobby_bridge import open_package, sha, KMultiBlocked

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


def quality_payload(package: dict, draft: dict, evidence: dict, book: dict) -> dict:
    """Verify the *contents* referenced by a signing key; no new source/type decisions.

    This only checks the receipt binding and coverage. Genuine QA needs to have
    run elsewhere. Caller must independently trust the certifying QA owner.
    """
    batch, receipt=open_package(package)
    if not isinstance(book,dict) or book.get('portal')!='hobby_depot' or book.get('article_type_id')!='HOBBY_FAQ':
        deny('PORTAL_RULEBOOK_MISMATCH')
    if book.get('status')!='KMULTI_HOBBY_RULEBOOK_APPROVED_AND_VERIFIED':
        deny('HOBBY_FORMAL_RULEBOOK_NOT_APPROVED')
    tools=book.get('shared_quality_tools_canonical_complete_COPY_NOT_RUNNABLE') or {}
    catalog=tools.get('full_rule_catalog_v2') or {}
    rules=catalog.get('rules')
    if not isinstance(rules,list) or len(rules)!=121 or len({r.get('id') for r in rules})!=121:
        deny('COMPLETE_RULE_CATALOG_NOT_BOUND')
    hard={r['id'] for r in rules if r.get('classification')=='HARD'}
    if len(hard)!=114:deny('COMPLETE_HARD_RULE_SET_MISSING')
    if not isinstance(evidence,dict) or evidence.get('contract')!='KMULTI_HOBBY_FULL_QA_EVIDENCE_V1':
        deny('FULL_QA_EVIDENCE_ABSENT')
    if evidence.get('source_batch_sha256')!=batch['batch_sha256'] or evidence.get('rulebook_sha256')!=sha(book):
        deny('QA_EVIDENCE_NOT_BOUND_TO_CURRENT_BATCH_AND_RULEBOOK')
    items=evidence.get('items')
    if not isinstance(items,list) or len(items)!=len(batch['items']):deny('QUALITY_ITEM_COUNT_MISMATCH')
    if len(draft.get('articles') or [])!=len(items):deny('AUTHOR_DRAFT_ITEM_COUNT_MISMATCH')
    for i,(orig,wr,qa) in enumerate(zip(batch['items'],draft['articles'],items)):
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
        if (ruleqa.get('status')!='PASS' or ruleqa.get('article_html_sha256')!=expected_html
            or not isinstance(results,list) or len(results)!=121
            or len({r.get('rule_id') for r in results if isinstance(r,dict)})!=121):
            deny('ALL_121_RULES_NOT_RUN')
        byid={r['rule_id']:r.get('status') for r in results}
        if set(byid)!={r['id'] for r in rules}:
            deny('QA_RULE_IDS_NOT_CATALOG_IDENTICAL')
        if any(byid[k]!='PASS' for k in hard):
            deny('HARD_RULE_NOT_PASSED')
        if any(v not in ('PASS','NOT_APPLICABLE') for v in byid.values()):
            deny('INVALID_RULE_RESULT_STATUS')
        if qa.get('authoring_approved') is not True:deny('INDEPENDENT_KMULTI_AUTHOR_NOT_APPROVED')
    return {'source_batch_sha256':batch['batch_sha256'],'rulebook_sha256':sha(book),
       'draft_sha256':sha(draft),'quality_evidence_sha256':sha(evidence),
       'article_count':len(items),'publish_allowed':False,'status':'RELEASE_QA_BOUND'}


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
    payload=quality_payload(package,draft,evidence,approved_rulebook)
    verify_signed_cert(payload,certificate,trusted_public_key_hex)
    # No second editorial/structural QA here: the signed certificate binds
    # the already-completed 121-rule and LT checks to the exact HTML bytes.
    # Only immutable assignment metadata is transported into the one JSON.
    batch,receipt=open_package(package)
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
    ap=argparse.ArgumentParser(description='One final K-Multi WordPress JSON. Full signed QA is required, no fallback.')
    ap.add_argument('package');ap.add_argument('draft');ap.add_argument('evidence');ap.add_argument('approved_rulebook');ap.add_argument('certificate')
    ap.add_argument('--trusted-public-key-hex',required=True)
    ap.add_argument('--output',required=True)
    args=ap.parse_args()
    def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
    try:
        output=release(read(args.package),read(args.draft),read(args.evidence),read(args.approved_rulebook),read(args.certificate),args.trusted_public_key_hex)
    except (KMultiBlocked,ValueError,KeyError) as e:
        print(json.dumps({'status':'BLOCKED_NO_WORDPRESS_FILE','reason':str(e),'publish_allowed':False},ensure_ascii=False))
        raise SystemExit(2)
    Path(args.output).write_text(json.dumps(output,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(json.dumps({'status':RELEASE_STATUS,'article_count':len(output['articles']),'output':args.output,'publish_allowed':False},ensure_ascii=False))
if __name__=='__main__':main()