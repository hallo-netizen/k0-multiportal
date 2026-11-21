"""Audit the *current* original K-Multi stages against a genuine Hab WordPress source.

Runs existing original owners, never claims that a missing writer, real source QA,
full-rule checks or LanguageTool have passed. No legacy K0, no production writes.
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
from kmulti_authoring_station import require_verified_writer_readiness, AuthoringBlocked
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
            {'stage':'04_shared_fact_source_owner','result':'BLOCKED_NOT_REAL_RESEARCH_COMPLETE','real_original_owner':'kmulti_primary_source_capture / kmulti_shared_research_evidence'},
            {'stage':'05_post_research_hab_rulebook_application','result':'BLOCKED_BEFORE_FACT_OWNER_APPROVAL',
             'books_integrity_audited_separately':True},
            {'stage':'06_hab_writer_and_repair','result':'BLOCKED','original_guard':writer_gate},
            {'stage':'07_real_language_tool_6_8','result':'NOT_RUN_NO_ARTICLES','fail_closed_guard':lt_gate},
            {'stage':'08_all_hab_hard_rules','result':'NOT_RUN_NO_ARTICLES',
             'required_hard_checks_per_article':110,'executed_checks':0},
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
        'rulebook_integrity_only':book_info,
        'central_vs_hab_catalog': {'central_rule_count':len(central_rules),
             'hab_rule_count':len(hab_ids),
             'central_rule_ids_not_in_hab_books':missing_shared_rules,
             'rule_execution_or_exclusion_approval_evidence':False},
        'portal_text_rules_loaded_in_production_order':False,
        'new_provider_queries':0,
        'legacy_K0_invoked':False,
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
