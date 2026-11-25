"""Audit the *current* original K-Multi stages against a genuine Hab WordPress source.

Runs existing original owners, never claims that a missing writer, real source QA,
full-rule checks or LanguageTool have passed. No legacy Referenzsystem, no production writes.
Every unexecuted stage is explicitly BLOCKED, never silently counted as PASS.
"""
from __future__ import annotations
import copy
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / 'offline_writer_dev'))
sys.path.insert(0, str(REPO / 'offline_writer_dev' / 'hobby_trial'))
sys.path.insert(0, str(REPO / 'offline_rules' / 'portal_bindings' / 'hab_und_bewahr'))

from kmulti_portal_entry import load_registry, verify_source, build_worker_handoff, EntryBlocked
from kmulti_common_research_entry import prepare_shared_research
from hab_five_field_bridge import bind_hab_batch, BindingBlocked
from offline_rule_selector import select_rulebook
from kmulti_authoring_station import require_verified_writer_readiness, validate_current_hab_author_draft_preflight, AuthoringBlocked
from kmulti_hab_real_research import bind_reviewed_claim_context
from kmulti_source_owner_policy import approved_source_url, SourceBlocked
from kmulti_lt68 import check_language, LanguageBlocked
from kmulti_single_release import release, KMultiBlocked


class AuditBlocked(ValueError):
    pass


def audit(source_file: Path, root: Path = REPO) -> dict:
    root = Path(root).resolve()
    incoming = json.loads(Path(source_file).read_text(encoding='utf-8'))
    before = copy.deepcopy(incoming)
    registry = load_registry(root / 'offline_writer_dev' / 'portal_auto' / 'KMULTI_PORTAL_REGISTRY.json')
    routing = verify_source(incoming, registry)
    if routing['portal_id'] != 'hab_und_bewahr':
        raise AuditBlocked('HAB_PORTAL_NOT_FROM_SOURCE')
    worker = build_worker_handoff(routing)
    common = prepare_shared_research(incoming['k0_intake'])
    fields = incoming['k0_intake']['items']
    if (routing['original_item_count'] != len(fields)
            or worker['item_count'] != len(fields)
            or routing['source_batch_sha256'] != common['source_batch_sha256']
            or worker['source_batch_sha256'] != common['source_batch_sha256']
            or [w['original_five_fields'] for w in worker['workers']] != fields
            or [t['input_metadata'] for t in common['items']] != fields
            or incoming != before):
        raise AuditBlocked('SOURCE_METADATA_RESEARCH_OR_WORKER_DRIFT')

    # The historical 285-category fixture is a separate OFFLINE test, NOT the
    # authority for this current, exact-source-receipted WordPress batch.
    history = json.loads((root / 'offline_rules' / 'portal_bindings' /
                          'hab_und_bewahr' / 'HAB_285_HISTORICAL_CATEGORIES_OFFLINE_ONLY.json')
                         .read_text(encoding='utf-8'))
    old = {x['slug'] for x in history['identities']}
    source_slugs = [row['category'] for row in fields]
    missing_from_old = [slug for slug in source_slugs if slug not in old]
    try:
        bind_hab_batch(incoming['k0_intake'])
    except BindingBlocked as exc:
        old_bridge_result = str(exc)
    else:
        old_bridge_result = 'HISTORICAL_FIXTURE_ONLY_NOT_CURRENT_AUTHORITY'

    # Prove that the SAME original Hab bridge can now accept the already
    # verified current WordPress route, without using the historic 285 terms.
    current_bridge = bind_hab_batch(incoming['k0_intake'],
                                    verified_current_route=routing, include_rulebooks=False)
    if (len(current_bridge['bindings']) != len(fields)
            or current_bridge['writer_ready'] is not False
            or current_bridge['historical_categories_only'] is not False
            or [b['category_slug'] for b in current_bridge['bindings']] != source_slugs
            or [b['rulebook_id'] for b in current_bridge['bindings']]
                != [x['portal_rulebook_id_after_research'] for x in worker['workers']]):
        raise AuditBlocked('CURRENT_HAB_ORIGINAL_ROUTING_PARITY_FAILED')

    # Verify the exact existing rulebook files *separately* for future readiness.
    # Do NOT apply portal text rules before a real shared research completion.
    manifest_dir = root / 'offline_rules' / 'portal_bindings' / 'hab_und_bewahr'
    book_info = []
    ids = [x['portal_rulebook_id_after_research'] for x in worker['workers']]
    for rule_id in dict.fromkeys(ids):
        book = select_rulebook('hab_und_bewahr', rule_id, root=manifest_dir, for_writer=False)
        rules = book['grundregeln_original_unveraendert']['regelkatalog_vollkopie']['rules']
        book_info.append({
            'id':rule_id, 'file_integrity':'PASS',
            'catalog_total':len(rules),
            'catalog_hard':sum(r.get('classification') == 'HARD' for r in rules),
            'catalog_rule_ids_unique':len({r['id'] for r in rules}) == len(rules),
            'original_book_status':book['status'],
            'executed_rule_checks':0,
            'production_writer_approved':False,
        })
    if any(x['catalog_total'] != 117 or x['catalog_hard'] != 110
           or not x['catalog_rule_ids_unique'] for x in book_info):
        raise AuditBlocked('HAB_117_RULEBOOK_CATALOG_MISMATCH')
    central_rules = json.loads((root/'offline_rules'/'shared'/'RULE_CATALOG.json')
                               .read_text(encoding='utf-8'))['rules']
    hab_rules = select_rulebook('hab_und_bewahr', ids[0], root=manifest_dir, for_writer=False)
    hab_ids = {r['id'] for r in hab_rules['grundregeln_original_unveraendert']['regelkatalog_vollkopie']['rules']}
    missing_shared_rules = sorted({r['id'] for r in central_rules} - hab_ids)
    if len(central_rules) != 121 or len(missing_shared_rules) != 4:
        raise AuditBlocked('CENTRAL_VERSUS_HAB_RULE_CATALOG_DIFF_CHANGED')

    # CURRENT source owner and author owner both already possess real,
    # unapproved documents. Bind exact existing frozen receipts without
    # a second source HTTP request or a second article/type decision.
    current_dir = root / 'offline_writer_dev' / 'portal_auto' / 'hab_current'
    source_receipt = json.loads((current_dir/'real_source_receipt_20261121.json').read_text(encoding='utf-8'))
    source_context = json.loads((current_dir/'HAB_12_CLAIMS_OFFICIAL_CONTEXT_REVIEW_PARTIAL_20261122.json').read_text(encoding='utf-8'))
    source_review = bind_reviewed_claim_context(source_receipt, source_context)
    candidate = json.loads((current_dir/'hab_3_editorial_safety_style_CANDIDATE_NOT_RELEASED.json').read_text(encoding='utf-8'))
    candidate_preflight = validate_current_hab_author_draft_preflight(
        incoming, candidate, source_receipt,
        registry_path=root / 'offline_writer_dev' / 'portal_auto' / 'KMULTI_PORTAL_REGISTRY.json',
        enforce_hab_hard_subset=False)
    hard_audits=[x['original_hab_110_partial'] for x in candidate_preflight['items']]
    # The existing historical candidates now expose actual failed HARD rules.
    # The audit must prove the repair gates rather than freeze a green count.
    if len(hard_audits)!=3 or any(a['original_hard_rule_catalog_total']!=110 or
            a['actually_executed']<71 or a['failed']<1 or
            a['actually_executed']+a['not_executed']!=110 or
            a['passed']+a['failed']!=a['actually_executed'] or
            a['full_110_hard_rules_verified'] is not False
            for a in hard_audits):
        raise AuditBlocked('HAB_ACTUAL_ORIGINAL_110_OWNER_RESULTS_INVALID')
    if (source_review['reviewed_claim_contexts'] != 12 or
            source_review['sources_present_in_frozen_receipt'] != 5 or
            candidate_preflight['article_count'] != 3 or
            any(i['editorial_safety_style_format_only']['merksatz_count'] != 1
                for i in candidate_preflight['items']) or
            source_review['full_article_semantic_approval'] is not False or
            candidate_preflight['publish_allowed'] is not False):
        raise AuditBlocked('HAB_CURRENT_SOURCE_OR_AUTHOR_CANDIDATE_NOT_FAIL_CLOSED')

    # Original owners reject premature continuation. This is an E2E stop test,
    # not synthetic evidence for claiming writing, LT or WordPress success.
    writer_gate = None
    try:
        require_verified_writer_readiness({
            'contract':'KMULTI_HAB_AUTHORING_BATCH_V1',
            'jobs':[], 'publish_allowed':False,
        })
    except AuthoringBlocked as exc:
        writer_gate = str(exc)
    if writer_gate != 'REAL_RESEARCH_FULL_WRITER_LANGUAGETOOL_AND_WP_DRAFT_QA_NOT_READY':
        raise AuditBlocked('UNEXPECTED_HAB_WRITER_PRODUCTION_APPROVAL')

    lt_gate = None
    try:
        check_language(root / 'NONEXISTENT_LANGUAGE_TOOL.jar', [])
    except LanguageBlocked as exc:
        lt_gate = str(exc)
    if lt_gate != 'LT68_JAR_NOT_AVAILABLE':
        raise AuditBlocked('UNEXPECTED_LANGUAGE_GATE_OPEN')

    # Existing one-file output owner is Hobby-specific and requires a real
    # signer. An empty dossier for Hab must fail, not quietly emit an import.
    release_gate = None
    try:
        release(incoming, {'articles':[]}, {}, {}, {}, '0'*64)
    except (KMultiBlocked, ValueError) as exc:
        release_gate = str(exc)
    if not release_gate:
        raise AuditBlocked('WORDPRESS_RELEASE_WITHOUT_REAL_QA')

    return {
        'contract':'KMULTI_HAB_ORIGINAL_FULLCHAIN_AUDIT_V1',
        'status':'INPUT_VERIFIED_FULL_CHAIN_FAIL_CLOSED_NOT_READY',
        'source_file':Path(source_file).name,
        'site_host':incoming['word_press_order_receipt']['site_host'],
        'source_batch_sha256':routing['source_batch_sha256'],
        'item_count':len(fields),
        'all_five_original_fields_unchanged':incoming == before,
        'article_rows':[
            {'article_id':r['article_id'], 'metadata':row,
             'one_original_portal_type':r['article_type_id']}
            for r,row in zip(routing['items'],fields)],
        'stages':[
            {'stage':'01_original_wordpress_input','result':'PASS','real_original_function':'verify_source'},
            {'stage':'02_portal_and_article_type_identity','result':'PASS','real_original_function':'build_worker_handoff'},
            {'stage':'03_shared_research_order','result':'PASS_CREATED_NOT_RESEARCHED','real_original_function':'prepare_shared_research'},
            {'stage':'04_shared_fact_source_owner','result':'PARTIAL_12_CONTEXTUAL_CLAIMS_NOT_FULL_ARTICLE_APPROVAL','real_original_owner':'kmulti_primary_source_capture / kmulti_hab_real_research','claims_reviewed':12,'sources_reviewed':5,'semantic_fact_approval':False},
            {'stage':'05_post_research_hab_rulebook_application','result':'BLOCKED_BEFORE_FACT_OWNER_APPROVAL',
             'books_integrity_audited_separately':True},
            {'stage':'06_hab_writer_and_repair','result':'THREE_MANUAL_EDITORIAL_DRAFTS_PASS_PREFLIGHT_WRITER_RELEASE_BLOCKED','original_guard':writer_gate,'drafts_present':3,'editorial_merksaetze':3,'full_qa_approved':False},
            {'stage':'07_real_language_tool_6_8','result':'NOT_RUN_IN_THIS_AUDIT_SEPARATE_ORIGINAL_LT68_GITHUB_JOB','fail_closed_guard':lt_gate},
            {'stage':'08_all_hab_hard_rules','result':'REAL_ORIGINAL_HARD_RESULTS_WITH_AUTHOR_REPAIR_REQUESTS',
             'required_hard_checks_per_article':110,
             'executed_checks':hard_audits[0]['actually_executed'],
             'executed_checks_per_article':[a['actually_executed'] for a in hard_audits],
             'passes_per_article':[a['passed'] for a in hard_audits],
             'remaining_checks_per_article':[a['not_executed'] for a in hard_audits],
             'failed_checks_per_article':[a['failed'] for a in hard_audits],
             'full_hab_110_approved':False},
            {'stage':'09_independent_signed_quality_release','result':'BLOCKED','original_guard':release_gate},
            {'stage':'10_wordpress_draft_json','result':'NOT_CREATED', 'publish_allowed':False},
        ],
        'historical_category_diagnostic':{
            'old_fixture_count':len(old),
            'current_source_categories_missing_from_old_fixture':missing_from_old,
            'old_offline_bridge_result':old_bridge_result,
            'historical_fixture_not_live_category_authority':True,
        },
        'current_source_hab_bridge': {
            'status':'PASS_ORIGINAL_ROUTING_ONLY_NOT_RESEARCH_WRITER_APPROVAL',
            'category_count':len(current_bridge['bindings']),
            'historical_fixture_used':False, 'writer_allowed':False,
            'rulebook_ids':[x['rulebook_id'] for x in current_bridge['bindings']],
            'metadata_unchanged':True},
        'original_source_claim_context_review':source_review,
        'real_three_editorial_author_preflight':candidate_preflight,
        'all_three_articles_written_as_drafts':True,
        'full_hab_110_hard_rules_verified':False,
        'rulebook_integrity_only':book_info,
        'central_vs_hab_catalog': {'central_rule_count':len(central_rules),
             'hab_rule_count':len(hab_ids),
             'central_rule_ids_not_in_hab_books':missing_shared_rules,
             'rule_execution_or_exclusion_approval_evidence':False},
        'portal_text_rules_loaded_in_production_order':False,
        'new_provider_queries':0,
        
        'verified_wordpress_import_exists':False,
        'next_required_original_owner':'SHARED_FACTS_OWNER_THEN_HAB_WRITER_AND_REAL_FULL_QA',
    }


def main():
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument('original_wordpress_package')
    p.add_argument('--output', required=True)
    a=p.parse_args()
    result=audit(Path(a.original_wordpress_package))
    out=Path(a.output)
    if out.name == 'KMULTI_WORDPRESS_IMPORT.json':
        raise SystemExit('AUDIT_NOT_WORDPRESS_IMPORT')
    out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'status':result['status'], 'original_items':result['item_count'],
        'evidence_file':str(out),'wordpress_file_created':False},ensure_ascii=False))

if __name__ == '__main__': main()
