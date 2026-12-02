"""Full-chain original-owner regression tests for CURRENT Hab 3-item WordPress file.

No test creates a fake article, signs fake QA as production, starts K0, or
alters the frozen WordPress metadata. PASS means proper fail-closed behavior.
"""
from __future__ import annotations
import copy
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest

HERE=Path(__file__).resolve().parent
REPO=HERE.parents[1]
sys.path.insert(0,str(HERE))
sys.path.insert(0,str(REPO/'offline_writer_dev'))
sys.path.insert(0,str(REPO/'offline_rules'/'portal_bindings'/'hab_und_bewahr'))
from kmulti_hab_fullchain_audit import audit, AuditBlocked
from kmulti_portal_entry import verify_source, load_registry, EntryBlocked, stable_sha
from hab_five_field_bridge import bind_hab_batch, BindingBlocked
from kmulti_common_research_entry import document_shared_source_evidence
from kmulti_shared_research_evidence import ResearchBlocked
from kmulti_source_owner_policy import approved_source_url, SourceBlocked
from kmulti_authoring_station import require_verified_writer_readiness, AuthoringBlocked
from offline_rule_selector import select_rulebook, BindingBlocked

ORIGINAL=REPO/'kmulti_inbox'/'20261121-hab-3-current-original-upload-1940.json'
REG=load_registry(HERE/'KMULTI_PORTAL_REGISTRY.json')


def resign(package):
    b=package['k0_intake']
    b['batch_sha256']=stable_sha({k:v for k,v in b.items() if k!='batch_sha256'})
    r=package['word_press_order_receipt']
    r['next_textmachine_metadata_batch']=copy.deepcopy(b)
    r['manifest_sha256']=stable_sha({k:v for k,v in r.items() if k!='manifest_sha256'})


class OriginalHabFullChainTests(unittest.TestCase):
    def setUp(self):
        self.p=json.loads(ORIGINAL.read_text(encoding='utf-8'))

    def fail_input(self, error):
        with self.assertRaisesRegex(EntryBlocked,error):
            verify_source(self.p,REG)

    def test_audit_real_exact_three_no_wordpress_fiction(self):
        r=audit(ORIGINAL)
        self.assertEqual(r['item_count'],3)
        self.assertEqual(r['site_host'],'hab-und-bewahr.de')
        self.assertFalse(r['verified_wordpress_import_exists'])
        self.assertEqual([x['one_original_portal_type'] for x in r['article_rows']],
                         ['HAB_RATGEBER','HAB_VERGLEICH','HAB_RATGEBER'])
        self.assertTrue(r['all_five_original_fields_unchanged'])
        self.assertEqual([x['result'] for x in r['stages'][:3]],
                         ['PASS','PASS','PASS_CREATED_NOT_RESEARCHED'])
        self.assertEqual(r['stages'][-1]['result'],'NOT_CREATED')
        self.assertGreaterEqual(r['stages'][7]['executed_checks'],70)
        self.assertTrue(all(n>0 for n in
                            r['stages'][7]['failed_checks_per_article']))
        self.assertTrue(all(done+left==110 for done,left in zip(
            r['stages'][7]['executed_checks_per_article'],
            r['stages'][7]['remaining_checks_per_article'])))

    def test_actual_three_articles_and_twelve_claims_visible_without_false_release(self):
        r=audit(ORIGINAL)
        self.assertTrue(r['all_three_articles_written_as_drafts'])
        self.assertEqual(r['original_source_claim_context_review']['reviewed_claim_contexts'],12)
        self.assertEqual(r['original_source_claim_context_review']['sources_present_in_frozen_receipt'],5)
        self.assertEqual(r['real_three_editorial_author_preflight']['article_count'],3)
        self.assertTrue(all(x['editorial_safety_style_format_only']['merksatz_count']==1
                            for x in r['real_three_editorial_author_preflight']['items']))
        self.assertEqual(r['stages'][5]['result'],
                         'THREE_MANUAL_EDITORIAL_DRAFTS_PASS_PREFLIGHT_WRITER_RELEASE_BLOCKED')
        self.assertEqual(r['stages'][7]['result'],
                         'REAL_ORIGINAL_HARD_RESULTS_WITH_AUTHOR_REPAIR_REQUESTS')
        self.assertFalse(r['full_hab_110_hard_rules_verified'])
        self.assertFalse(r['original_source_claim_context_review']['full_article_semantic_approval'])
        self.assertFalse(r['verified_wordpress_import_exists'])

    def test_audit_reproducible_no_hidden_state(self):
        self.assertEqual(audit(ORIGINAL),audit(ORIGINAL))

    def test_corrected_original_bridge_accepts_all_three_current_categories(self):
        route=verify_source(self.p,REG)
        h=bind_hab_batch(self.p['k0_intake'],verified_current_route=route)
        self.assertEqual(len(h['bindings']),3)
        self.assertFalse(h['historical_categories_only'])
        self.assertFalse(h['writer_ready'])
        self.assertEqual([x['category_slug'] for x in h['bindings']],
                         [x['category'] for x in self.p['k0_intake']['items']])
        self.assertEqual(audit(ORIGINAL)['current_source_hab_bridge']['status'],
                         'PASS_ORIGINAL_ROUTING_ONLY_NOT_RESEARCH_WRITER_APPROVAL')

    def test_forged_current_route_cannot_substitute_category(self):
        route=verify_source(self.p,REG)
        route['items'][0]['original_five_fields']['category']='fake-value'
        with self.assertRaisesRegex(BindingBlocked,'CURRENT_WORDPRESS_ORIGINAL_ROW_MISMATCH'):
            bind_hab_batch(self.p['k0_intake'], verified_current_route=route)

    def test_wrong_portal_route_cannot_be_used(self):
        route=verify_source(self.p,REG)
        route['portal_id']='pferdeatelier'
        with self.assertRaisesRegex(BindingBlocked,'CURRENT_WORDPRESS_ORIGINAL_ROUTE_NOT_VERIFIED'):
            bind_hab_batch(self.p['k0_intake'], verified_current_route=route)

    def test_reordered_current_route_items_blocked(self):
        route=verify_source(self.p,REG)
        route['items'][0],route['items'][1]=route['items'][1],route['items'][0]
        with self.assertRaisesRegex(BindingBlocked,'CURRENT_WORDPRESS_ORIGINAL_ROW_MISMATCH'):
            bind_hab_batch(self.p['k0_intake'], verified_current_route=route)

    def test_real_three_categories_not_in_historical_285(self):
        r=audit(ORIGINAL)
        self.assertEqual(len(r['historical_category_diagnostic']['current_source_categories_missing_from_old_fixture']),3)
        self.assertIn('CATEGORY_NOT_IN_HAB_OFFLINE_REGISTRY',r['historical_category_diagnostic']['old_offline_bridge_result'])
        self.assertTrue(r['historical_category_diagnostic']['historical_fixture_not_live_category_authority'])

    def test_original_category_remains_byte_accurate(self):
        r=audit(ORIGINAL)
        self.assertEqual([x['metadata'] for x in r['article_rows']],self.p['k0_intake']['items'])

    def test_hab_books_117_rule_integrity_but_zero_execution(self):
        r=audit(ORIGINAL)
        self.assertEqual(len(r['rulebook_integrity_only']),2)
        for book in r['rulebook_integrity_only']:
            self.assertEqual((book['catalog_total'],book['catalog_hard']), (117,110))
            self.assertTrue(book['catalog_rule_ids_unique'])
            self.assertEqual(book['executed_rule_checks'],0)
            self.assertFalse(book['production_writer_approved'])

    def test_source_altered_without_checksum_blocked(self):
        self.p['k0_intake']['items'][0]['title']='Neuer Titel, verboten'
        self.fail_input('BATCH_INTEGRITY_FAILED')

    def test_receipt_site_forged_without_checksum_blocked(self):
        self.p['word_press_order_receipt']['site_host']='www.hobby-depot.de'
        self.fail_input('WP_RECEIPT_MANIFEST_INTEGRITY_FAILED')

    def test_cross_portal_self_resigned_rejected(self):
        self.p['word_press_order_receipt']['site_host']='fake.example'
        resign(self.p)
        self.fail_input('PORTAL_FROM_FILE_NOT_UNIQUE_OR_NOT_REGISTERED')

    def test_metadata_binding_changed_even_with_resigned_manifest(self):
        self.p['k0_intake']['items'][1]['category']='fake-category'
        resign(self.p)
        self.fail_input('WP_ITEM_BINDING_MISMATCH')

    def test_receipt_article_id_tampered_even_with_updated_checksum(self):
        self.p['word_press_order_receipt']['items'][1]['article_id']='article:'+'0'*24
        resign(self.p)
        self.fail_input('CANONICAL_ID_SLOT_MISMATCH')

    def test_type_forgery_with_matching_receipt_must_block(self):
        self.p['k0_intake']['items'][0]['article_type']='Politik'
        self.p['word_press_order_receipt']['items'][0]['metadata_binding']['article_type']='Politik'
        resign(self.p)
        self.fail_input('PORTAL_OWN_ARTICLE_TYPE_NOT_BOUND')

    def test_duplicated_slot_blocks_without_appeasing_checksum(self):
        self.p['k0_intake']['items'][1]['plan_slot']=self.p['k0_intake']['items'][0]['plan_slot']
        self.p['word_press_order_receipt']['items'][1]['metadata_binding']['plan_slot']=self.p['k0_intake']['items'][0]['plan_slot']
        resign(self.p)
        self.fail_input('CANONICAL_ID_SLOT_MISMATCH')

    def test_publication_not_allowed(self):
        self.p['publish_allowed']=True
        self.fail_input('ENVELOPE_CONTRACT_OR_PUBLISH_BLOCKED')

    def test_original_shared_research_without_retrieval_blocks(self):
        facts={i:[{'statement':'Keine reale Freigabe behaupten',
                   'source_url':'https://www.bfdi.bund.de/',
                   'evidence_text':'Dieser Satz steht nicht in einer geprüften Originalquelle.'}]
               for i in range(3)}
        with self.assertRaisesRegex(ResearchBlocked,'TRUSTED_SOURCE_RETRIEVAL_NOT_CONNECTED'):
            document_shared_source_evidence(self.p['k0_intake'],facts)

    def test_synthetic_quote_never_marks_research_or_writer_complete(self):
        facts={i:[{'statement':'Ein reiner Test zur Zitatbindung',
                   'source_url':'https://www.bfdi.bund.de/',
                   'evidence_text':'Dokumentierte Stelle im Test.'}] for i in range(3)}
        def provider(url):return 'Originaldokument nur synthetisch für Regression: Dokumentierte Stelle im Test. Keine echte Recherchefreigabe.'
        r=document_shared_source_evidence(self.p['k0_intake'],facts,retrieve_original=provider)
        self.assertEqual(r['status'],'SOURCE_EXCERPTS_MATCHED_OFFLINE_NO_WRITER_RELEASE')
        self.assertFalse(r['writer_can_run'])
        self.assertFalse(r['publish_allowed'])
        self.assertEqual(len(r['items']),3)

    def test_foreign_source_owner_rejected(self):
        with self.assertRaisesRegex(SourceBlocked,'SOURCE_OWN_PORTAL_FORBIDDEN'):
            approved_source_url('https://hab-und-bewahr.de/','hab_und_bewahr')

    def test_unknown_private_source_rejected(self):
        with self.assertRaisesRegex(SourceBlocked,'SOURCE_NOT_ON_APPROVED_ORIGINAL_PUBLISHERS'):
            approved_source_url('https://example.com/','hab_und_bewahr')

    def test_hab_book_cannot_be_writer_freigegeben_by_reading(self):
        with self.assertRaisesRegex(BindingBlocked,'WRITER_NOT_READY'):
            select_rulebook('hab_und_bewahr','HAB_RATGEBER',for_writer=True)
        with self.assertRaisesRegex(BindingBlocked,'WRITER_NOT_READY'):
            select_rulebook('hab_und_bewahr','HAB_VERGLEICH',for_writer=True)

    def test_premature_writer_always_fail_closed(self):
        with self.assertRaisesRegex(AuthoringBlocked,'REAL_RESEARCH_FULL_WRITER_LANGUAGETOOL'):
            require_verified_writer_readiness({'contract':'KMULTI_HAB_AUTHORING_BATCH_V1','jobs':[]})

    def test_runtime_wordpress_file_never_appears_from_audit(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'KMULTI_WORDPRESS_IMPORT.json'
            import subprocess
            result=subprocess.run([sys.executable,str(HERE/'kmulti_hab_fullchain_audit.py'),str(ORIGINAL),'--output',str(p)],
                                  capture_output=True,text=True)
            self.assertNotEqual(result.returncode,0)
            self.assertFalse(p.exists())
            self.assertIn('AUDIT_NOT_WORDPRESS_IMPORT', result.stderr+result.stdout)

    def test_real_input_integrity_no_external_api(self):
        r=audit(ORIGINAL)
        self.assertEqual(r['new_provider_queries'],0)
        self.assertFalse(r['portal_text_rules_loaded_in_production_order'])


if __name__=='__main__': unittest.main()
