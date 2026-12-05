"""K-Multi ONE upload: derive the portal and worker routing from original WP receipt.

This is an independent K-Multi component; it does NOT import or invoke Referenzsystem.
Portal and type hints are fixed ONCE on entry; actual editorial rulebooks are
loaded only AFTER independently proven shared fact research.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import re
from pathlib import Path

FIVE = ('title', 'target_keyword', 'category', 'article_type', 'plan_slot')
BATCH = {'contract', 'status', 'item_count', 'publish_allowed',
         'content_or_format_payload_present', 'items', 'batch_sha256'}
ENVELOPE = {'contract', 'publish_allowed', 'k0_intake', 'word_press_order_receipt'}
HEX64 = re.compile(r'[0-9a-f]{64}\Z')
ARTICLE_ID = re.compile(r'article:[0-9a-f]{24}\Z')

HOBBY_RULEBOOK_DIRECTORY = 'offline_rules/portal_bindings/hobby_depot/regelbuecher'
HOBBY_SHARED_RULES_PATH = HOBBY_RULEBOOK_DIRECTORY + '/05_GEMEINSAME_REGELN.json'

# ALL K-Multi portals: MINI TITLE alone owns the original title decisions.
# Retain the original catalog IDs for traceability; no semantic PASS is fabricated.
UPSTREAM_TITLE_RULE_IDS = frozenset((
    "title.colon_forbidden", "title.keyword_required", "type.question_mark_policy"))


def original_title_handoff_evidence(receipt, issuer):
    """Transport identity only, from the already validated original WP order.

    This is not a new title decision or a cryptographic issuer signature.
    No lexical, grammatical or punctuation rule is evaluated here.
    """
    return {"decision_owner": "MINI_TITLE",
            "authority": "ORIGINAL_WORDPRESS_ORDER_REGISTRY",
            "semantic_rechecked_here": False,
            "original_wp_manifest_sha256": receipt["manifest_sha256"],
            "article_id": issuer["article_id"],
            "original_five_fields": dict(issuer["metadata_binding"])}

def original_title_handoff_results(rules, receipt, issuer):
    """Single portal-neutral scope policy, applied only to already bound WP orders.

    No rule for article content is excluded. Historical catalogs which do not
    include these title-only obligations receive no extra rule or result.
    """
    return {r['id']: ('NOT_APPLICABLE', original_title_handoff_evidence(receipt, issuer))
            for r in rules if r['id'] in UPSTREAM_TITLE_RULE_IDS}


# Shared rule application, not an additional quality station.
import hashlib
import re
from html import unescape

TABLE_CONTENT_RULE_REVISION = 'ORIGINAL_TABLE_CONTENT_20261205'


def _table_text(value):
    return ' '.join(unescape(re.sub(r'<[^>]+>', ' ', str(value or ''))).split())


def original_table_value_observations(headers, rows, minimum_ratio):
    """Use actual values, not the mere existence of populated HTML cells."""
    norm = lambda s: _table_text(s).casefold().strip(' .;:–—-')
    empty = {'', 'k. a.', 'k.a.', 'k. a', 'k.a', 'n/a', 'unbekannt', 'nicht angegeben',
             'nicht bekannt', 'keine angabe', 'je nach modell', 'variiert'}
    filler = re.compile(r'(?:(?:angaben|ausführung|packliste|details|bedarf|daten|herstellerangaben|vertrag|unterlagen|informationen)\s+)?(?:prüfen|abgleichen|erfragen|klären|beachten|vergleichen|kontrollieren)\Z')
    def meaningful(s):
        x = norm(s)
        return x not in empty and not filler.fullmatch(x)
    cells = [[norm(c) for c in row] for row in rows]
    tokens = [w for row in cells for c in row for w in c.split()]
    ratio = len(set(tokens)) / len(tokens) if tokens else 0.0
    missing_rows = [i+1 for i, row in enumerate(rows)
                    if len(row) < 2 or not meaningful(row[0]) or
                    not any(meaningful(c) for c in row[1:])]
    missing_columns = [j+1 for j in range(1, len(headers))
                       if not any(j < len(row) and meaningful(row[j]) for row in rows)]
    labels = [r[0] for r in cells if r]
    duplicate_labels = len(labels) != len(set(labels))
    passed = bool(headers and rows and len(headers) >= 3 and
                  all(len(r) == len(headers) for r in rows) and
                  len({norm(h) for h in headers}) == len(headers) and
                  all(meaningful(h) for h in headers) and
                  not missing_rows and not missing_columns and not duplicate_labels and
                  ratio >= minimum_ratio)
    return {'table_content_rule_revision': TABLE_CONTENT_RULE_REVISION,
            'actual_pass': passed, 'rows_without_information': missing_rows,
            'columns_without_information': missing_columns,
            'duplicate_row_labels': duplicate_labels,
            'distinct_word_ratio': ratio}


def original_table_omission_observations(article, review, config, body, list_texts):
    """Bind the original editorial owner's concrete candidate assessment once.

    This is evidence validation, not a second semantic decision. The owner
    assesses the actual reader benefit using the already researched content.
    """
    decision = article.get('original_table_decision') or {}
    review = review if isinstance(review, dict) else {}
    cfg = config['omission_exception']
    code = decision.get('exception_code')
    candidate = review.get('candidate')
    candidate = candidate if isinstance(candidate, dict) else {}
    headers, rows = candidate.get('headers'), candidate.get('rows')
    candidate_valid = (isinstance(headers, list) and all(isinstance(h, str) and h.strip() for h in headers)
                       and isinstance(rows, list) and all(isinstance(r, list) and len(r) == len(headers)
                           and all(isinstance(c, str) for c in r) for r in rows))
    candidate_value = (original_table_value_observations(headers, rows, config['minimum_unique_content_token_ratio'])
                       if candidate_valid else {})
    candidate_limits = config['selection_guidance']['candidate_test']
    viable = bool(candidate_valid and len(headers) >= candidate_limits['minimum_meaningful_columns']
                  and len(rows) >= candidate_limits['minimum_meaningful_rows'] and candidate_value.get('actual_pass'))
    excerpt = _table_text(review.get('article_excerpt'))
    reason = review.get('reason')
    errors = []
    if (decision.get('decision') != 'OMIT_NO_ADDED_VALUE' or code not in cfg['allowed_codes'] or
        not isinstance(decision.get('rationale'), str) or len(decision['rationale'].strip()) < cfg['rationale_minimum_chars']):
        errors.append('ORIGINAL_AUTHOR_EXCEPTION_MISSING')
    if (review.get('status') != 'PASS' or review.get('article_id') != article.get('article_id') or
        review.get('article_html_sha256') != hashlib.sha256(article['html'].encode('utf-8')).hexdigest() or
        review.get('exception_code') != code or review.get('candidate_adds_reader_value') is not False):
        errors.append('EXISTING_EDITORIAL_TABLE_REVIEW_MISSING_OR_UNBOUND')
    if not candidate_valid:
        errors.append('CONCRETE_CANDIDATE_MISSING')
    elif not headers and rows:
        errors.append('INVALID_CANDIDATE')
    # A formally complete 4x3 candidate can still be useless. Its format
    # must not overturn the existing editorial owner's substantive decision.
    # A positive reader-value verdict already blocks this omission above.
    if not isinstance(reason, str) or len(reason.strip()) < cfg['rationale_minimum_chars'] or _table_text(reason) == _table_text(decision.get('rationale')):
        errors.append('CONCRETE_INDEPENDENT_REASON_MISSING')
    if len(excerpt) < 20 or excerpt not in body:
        errors.append('ACTUAL_ARTICLE_EVIDENCE_MISSING')
    if code == 'EXISTING_CHECKLIST_EQUIVALENT' and (not excerpt or not any(excerpt in item for item in list_texts)):
        errors.append('EQUIVALENT_CHECKLIST_NOT_IDENTIFIED')
    if code in ('EXISTING_CHECKLIST_EQUIVALENT', 'NUANCE_LOSS') and candidate_valid and (len(headers) < 2 or not rows):
        errors.append('ACTUAL_RELATION_CANDIDATE_MISSING')
    repair_owner = None
    if errors:
        repair_owner = ('KMULTI_HOBBY_AUTHOR'
                        if 'ORIGINAL_AUTHOR_EXCEPTION_MISSING' in errors or
                        review.get('status') == 'FAIL' or
                        review.get('candidate_adds_reader_value') is True
                        else 'KMULTI_HOBBY_SOURCE_OWNER')
    return {'table_content_rule_revision': TABLE_CONTENT_RULE_REVISION,
            'actual_pass': not errors, 'errors': errors, 'exception_code': code,
            'repair_owner': repair_owner,
            'candidate_formal_4_by_3': viable, 'original_editorial_table_review': review}


def original_table_inclusion_observations(article, review, actual_tables):
    """Reuse the existing editorial/source owner's ONE substantive decision.

    A populated matrix is not evidence of reader benefit. This function
    binds the decision to the exact article and matrix; it does not judge
    meaning again. No additional content checker or new rule ID.
    """
    review = review if isinstance(review, dict) else {}
    errors = []
    bound = (review.get('article_id') == article.get('article_id') and
             review.get('article_html_sha256') ==
             hashlib.sha256(article['html'].encode('utf-8')).hexdigest())
    if not bound:
        errors.append('EXISTING_EDITORIAL_TABLE_REVIEW_MISSING_OR_UNBOUND')
    rejected = bound and (review.get('status') == 'FAIL' or
                          review.get('candidate_adds_reader_value') is False)
    if rejected:
        errors.append('ORIGINAL_EDITORIAL_OWNER_FOUND_NO_READER_VALUE')
    elif (review.get('status') != 'PASS' or
          review.get('candidate_adds_reader_value') is not True):
        errors.append('EXISTING_EDITORIAL_TABLE_CONTENT_DECISION_MISSING')
    assessments = review.get('tables')
    def specific_text(v):
        return isinstance(v, str) and bool(v.strip())
    if not isinstance(assessments, list) or not actual_tables or len(assessments) != len(actual_tables):
        errors.append('EXACT_TABLE_ASSESSMENTS_MISSING')
    else:
        for i, (assessment, matrix) in enumerate(zip(assessments, actual_tables), 1):
            if not isinstance(assessment, dict) or assessment.get('candidate') != matrix:
                errors.append('ACTUAL_TABLE_MATRIX_NOT_BOUND:' + str(i))
                continue
            if not all(specific_text(assessment.get(k)) for k in ('reader_task', 'reason')):
                errors.append('CONCRETE_READER_BENEFIT_MISSING:' + str(i))
    return {
        'table_content_rule_revision': TABLE_CONTENT_RULE_REVISION,
        'actual_pass': not errors, 'errors': errors,
        'repair_owner': ('ORIGINAL_AUTHOR' if rejected else
                         'ORIGINAL_EDITORIAL_SOURCE_OWNER' if errors else None),
        'original_editorial_table_review': review,
    }


def original_table_receipt_current(proof):
    """Receipt identity only; no new content evaluation in final transport."""
    return isinstance(proof, dict) and any(
        isinstance(row, dict) and row.get('rule_id') == 'table.value_required_if_present' and
        (row.get('evidence') or {}).get('table_content_rule_revision') == TABLE_CONTENT_RULE_REVISION
        for row in (proof.get('rules') or {}).get('results', []))


class EntryBlocked(ValueError):
    pass


def stable_sha(x):
    return hashlib.sha256(json.dumps(x, ensure_ascii=False, sort_keys=True,
      separators=(',', ':')).encode('utf-8')).hexdigest()


def require(check, code):
    if not check:
        raise EntryBlocked(code)


def exact_dict(x, fields, code):
    require(isinstance(x, dict) and set(x) == set(fields), code)


def load_registry(path: Path):
    data = json.loads(path.read_text(encoding='utf-8'))
    require(data.get('contract') == 'KMULTI_PORTAL_REGISTRY_V1' and
      data.get('status') in ('OFFLINE_ONLY_NO_PRODUCTION_RELEASE',
          'LIVE_WORDPRESS_DRAFT_INTAKE_NO_PUBLICATION') and
       data.get('publication_allowed') is False, 'PORTAL_REGISTRY_INVALID')
    seen = set()
    for portal in data['portals']:
        require(isinstance(portal.get('id'), str) and portal['id'], 'PORTAL_ID_INVALID')
        hosts = portal.get('site_hosts')
        require(isinstance(hosts, list) and hosts and
          all(isinstance(v, str) and v and v == v.lower() and v == v.strip() for v in hosts),
          'PORTAL_HOST_REGISTRY_INVALID')
        require(not set(hosts).intersection(seen), 'PORTAL_HOST_REGISTRY_NOT_UNIQUE')
        seen.update(hosts)
        require(isinstance(portal.get('article_type_bindings'), dict), 'TYPE_BINDING_MISSING')
        for k, v in portal['article_type_bindings'].items():
            require(k and isinstance(v, str) and v.startswith(('HOBBY_', 'HAB_', 'PFERDEATELIER_')), 'TYPE_BINDING_INVALID')
    return data


def verify_source(package, registry):
    """Integrity, identities, site owner; never infers portal from file name or title.

    The existing WP receipt has an unkeyed checksum, not a digital WP signature.
    That boundary must not be represented as an authenticated WP issuer proof.
    """
    exact_dict(package, ENVELOPE, 'ENVELOPE_EXACT_FIELDS_REQUIRED')
    require(package['contract'] == 'WP_K0_UPLOAD_PACKAGE_V1' and
            package['publish_allowed'] is False, 'ENVELOPE_CONTRACT_OR_PUBLISH_BLOCKED')
    batch, receipt = package['k0_intake'], package['word_press_order_receipt']
    exact_dict(batch, BATCH, 'FIVE_FIELD_BATCH_SCHEMA_INVALID')
    require(batch['contract'] == 'PSERC_TEXTMACHINE_METADATA_BATCH_V2' and
            batch['status'] == 'READY_FOR_TEXTMACHINE_METADATA_INTAKE' and
            batch['publish_allowed'] is False and
            batch['content_or_format_payload_present'] is False,
            'BATCH_CONTRACT_OR_CONTENT_NOT_ALLOWED')
    rows = batch['items']
    require(isinstance(rows, list) and bool(rows) and
            batch['item_count'] == len(rows), 'BATCH_ITEM_COUNT_INVALID')
    require(isinstance(batch['batch_sha256'], str) and HEX64.fullmatch(batch['batch_sha256']) and
            stable_sha({k:v for k,v in batch.items() if k!='batch_sha256'}) == batch['batch_sha256'],
            'BATCH_INTEGRITY_FAILED')
    exact_dict(receipt, {'contract', 'source', 'site_host', 'publish_allowed',
       'next_textmachine_metadata_batch', 'items', 'manifest_sha256'}, 'WP_RECEIPT_SCHEMA_INVALID')
    require(receipt['contract'] == 'WP_K0_SOURCE_RECEIPT_V1' and
            receipt['source'] == 'CENTRAL_WORDPRESS_ORDER_REGISTRY' and
            receipt['publish_allowed'] is False and receipt['next_textmachine_metadata_batch'] == batch,
            'WP_RECEIPT_CONTRACT_OR_METADATA_MISMATCH')
    require(isinstance(receipt['manifest_sha256'], str) and
        HEX64.fullmatch(receipt['manifest_sha256']) and
        stable_sha({k:v for k,v in receipt.items() if k!='manifest_sha256'}) == receipt['manifest_sha256'],
        'WP_RECEIPT_MANIFEST_INTEGRITY_FAILED')
    host = receipt.get('site_host')
    require(isinstance(host, str) and host == host.strip().lower(), 'SITE_HOST_INVALID')
    matches = [p for p in registry['portals'] if host in p['site_hosts']]
    require(len(matches) == 1, 'PORTAL_FROM_FILE_NOT_UNIQUE_OR_NOT_REGISTERED')
    portal = matches[0]
    ritems = receipt['items']
    require(isinstance(ritems, list) and len(ritems) == len(rows), 'WP_RECEIPT_ITEM_COUNT_INVALID')
    articles, ids, slots = [], set(), set()
    for i, (row, r) in enumerate(zip(rows, ritems)):
        exact_dict(row, FIVE, 'FIVE_FIELD_ROW_INVALID')
        require(all(isinstance(v, str) and v.strip() == v and v for v in row.values()),
                'FIVE_FIELD_VALUE_INVALID')
        require(HEX64.fullmatch(row['plan_slot']) is not None, 'PLAN_SLOT_FORMAT_INVALID')
        require(isinstance(r, dict) and r.get('metadata_binding') == row, 'WP_ITEM_BINDING_MISMATCH')
        aid = r.get('article_id')
        require(isinstance(aid, str) and ARTICLE_ID.fullmatch(aid) is not None,
                'CANONICAL_ARTICLE_ID_INVALID')
        require(hashlib.sha256(('pserc-plan-slot-v2|' + aid).encode()).hexdigest() == row['plan_slot'],
                'CANONICAL_ID_SLOT_MISMATCH')
        require(aid not in ids and row['plan_slot'] not in slots, 'DUPLICATE_ARTICLE_OR_SLOT')
        ids.add(aid); slots.add(row['plan_slot'])
        kind = portal['article_type_bindings'].get(row['article_type'])
        require(kind is not None, 'PORTAL_OWN_ARTICLE_TYPE_NOT_BOUND:' + str(row['article_type']))
        articles.append({'position':i, 'article_id':aid, 'original_five_fields':dict(row),
            'portal_id':portal['id'], 'portal_site_host':host, 'article_type_id':kind,
            'existing_search_intent':r.get('search_intent'),
            'rulebook_application':'AFTER_SHARED_RESEARCH_ONLY',
            'writer_allowed':False, 'publish_allowed':False})
        if kind=='HAB_PRODUKTVERGLEICH':
            require(isinstance(r.get('product_package'),str) and 0<len(r['product_package'].encode('utf-8'))<=131072,
                    'ORIGINAL_PRODUCT_PACKAGE_MISSING_OR_TOO_LARGE')
            articles[-1]['product_package']=r['product_package']
        elif 'product_package' in r:
            raise EntryBlocked('ORIGINAL_PRODUCT_PACKAGE_WRONG_TYPE')
    return {'contract':'KMULTI_AUTO_PORTAL_INTAKE_V1',
            'status':'VALIDATED_WAITING_SHARED_RESEARCH',
            'original_envelope_contract':package['contract'],
            'site_host_from_wordpress_file':host, 'portal_id':portal['id'],
            'source_batch_sha256':batch['batch_sha256'],
            'source_receipt_manifest_sha256':receipt['manifest_sha256'],
            'original_item_count':len(rows), 'items':articles,
            'portal_assigned_once':True, 'article_type_decided_again':False,
            'portal_rulebooks_loaded':False, 'research_complete':False,
            'writer_allowed':False, 'publish_allowed':False,
            'source_authentication_note':'SOURCE_HAS_UNKEYED_CHECKSUM_ONLY_NOT_ISSUER_SIGNATURE',
            }


def main():
    ap = argparse.ArgumentParser(description='K-Multi one-file portal-auto ingress, never calls Referenzsystem')
    ap.add_argument('wordpress_file'); ap.add_argument('--registry',required=True)
    ap.add_argument('--output',required=True)
    args = ap.parse_args()
    try:
        result=verify_source(json.loads(Path(args.wordpress_file).read_text(encoding='utf-8')),
                             load_registry(Path(args.registry)))
    except (EntryBlocked, OSError, ValueError, KeyError) as ex:
        raise SystemExit('KMULTI_AUTO_PORTAL_BLOCKED:'+str(ex))
    Path(args.output).write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'status':result['status'],'portal_id':result['portal_id'],
                      'item_count':len(result['items']), 'output':args.output},ensure_ascii=False))

if __name__ == '__main__':
    main()


def _handoff_worker(item):
    """Provide exact future book path using the ONE type already chosen by MINI.

    Do not read or apply any book before the shared research owner approves it.
    This is only a technical path, not another article-type decision.
    """
    worker = {'article_id': item['article_id'],
              'portal_id': item['portal_id'],
              'portal_rulebook_id_after_research': item['article_type_id'],
              'original_five_fields': item['original_five_fields'],
              'research_worker': 'SHARED_FACTS_OWNER',
              'rulebook_load_allowed': False,
              'writer_allowed': False}
    if item['article_type_id']=='HAB_PRODUKTVERGLEICH':worker['product_package']=item['product_package']
    if item['portal_id'] == 'hobby_depot':
        kind = item['article_type_id']
        require(isinstance(kind, str) and
                re.fullmatch(r'HOBBY_[A-Z0-9_]+', kind) is not None,
                'HOBBY_RULEBOOK_ID_INVALID')
        worker['portal_rulebook_file_after_research'] = (
            HOBBY_RULEBOOK_DIRECTORY + '/' + kind + '.json')
        worker['shared_hobby_rules_file_after_research'] = HOBBY_SHARED_RULES_PATH
    return worker


def build_worker_handoff(validated):
    """One shared research intake; portal hints available now, no text-rule branch yet."""
    require(validated.get('contract') == 'KMULTI_AUTO_PORTAL_INTAKE_V1' and
        validated.get('status') == 'VALIDATED_WAITING_SHARED_RESEARCH' and
        validated.get('portal_rulebooks_loaded') is False, 'UNVERIFIED_AUTO_PORTAL_ROUTING')
    return {'contract':'KMULTI_SINGLE_UPLOAD_WORKER_HANDOFF_V1',
        'status':'WAITING_FOR_SHARED_RESEARCH_OWNER',
        'portal_id':validated['portal_id'],
        'site_host':validated['site_host_from_wordpress_file'],
        'source_batch_sha256':validated['source_batch_sha256'],
        'source_manifest_sha256':validated['source_receipt_manifest_sha256'],
        'item_count':validated['original_item_count'],
        'workers':[_handoff_worker(x) for x in validated['items']],
        'research_confirmed':False,'writer_allowed':False,
        'publish_allowed':False,}