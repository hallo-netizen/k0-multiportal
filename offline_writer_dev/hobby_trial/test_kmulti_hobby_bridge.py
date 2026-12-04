"""Executable, independent gate tests; no Referenzsystem runtime, no WordPress writes."""
import copy
import json
import unittest
from pathlib import Path
import kmulti_hobby_bridge as k

BASE=Path(__file__).resolve().parent/'fixtures'
PKG=json.loads((BASE/'original_wordpress_hobby_3.json').read_text())
DRAFT=json.loads((BASE/'kmulti_hobby_3_authored_faq.json').read_text())

class OriginalIntakeTests(unittest.TestCase):
    def setUp(self):
        self.p=copy.deepcopy(PKG)
    def test_real_three_articles(self):
        v=k.prepare(self.p);self.assertEqual(len(v['items']),3);self.assertFalse(v['writer_can_run']);self.assertFalse(v['publish_allowed'])
        self.assertTrue(all(x['own_rulebook']=='HOBBY_FAQ' for x in v['items']))
    def test_original_seven_mini_title_assignments_are_frozen(self):
        root=Path(__file__).resolve().parents[2]
        package=json.loads((root/'kmulti_inbox/Hobby-K0-Export-261204-100429.json').read_text())
        result=k.prepare(package)
        self.assertEqual([x['original_five_fields'] for x in result['items']],
                         package['k0_intake']['items'])
        self.assertEqual(len(result['items']),7)
        self.assertFalse(hasattr(k,'_hobby_title_matches_keyword_intent'))
        for field in ('title','target_keyword','article_type','category'):
            bad=copy.deepcopy(package)
            bad['k0_intake']['items'][0][field]+=' changed'
            with self.assertRaises(k.KMultiBlocked):
                k.prepare(bad)

    def test_signed_metadata_immutable(self):
        self.p['k0_intake']['items'][0]['title']='Falscher Titel'
        with self.assertRaises(k.KMultiBlocked):k.prepare(self.p)
    def test_manifest_detects_even_recomputed_batch(self):
        self.p['word_press_order_receipt']['site_host']='pferde-atelier.de'
        with self.assertRaises(k.KMultiBlocked):k.prepare(self.p)
    def test_batch_checksum(self):
        self.p['k0_intake']['batch_sha256']='0'*64
        with self.assertRaises(k.KMultiBlocked):k.prepare(self.p)
    def test_recipient_receipt_immutable(self):
        self.p['word_press_order_receipt']['items'][0]['metadata_binding']['category']='wrong'
        with self.assertRaises(k.KMultiBlocked):k.prepare(self.p)
    def test_top_envelope(self):
        self.p['contract']='OTHER'
        with self.assertRaises(k.KMultiBlocked):k.prepare(self.p)
    def test_no_extra_fields(self):
        self.p['k0_intake']['items'][0]['new_decision']='should not exist'
        with self.assertRaises(k.KMultiBlocked):k.prepare(self.p)
    def test_duplicate_original_id(self):
        self.p['word_press_order_receipt']['items'][1]['article_id']=self.p['word_press_order_receipt']['items'][0]['article_id']
        with self.assertRaises(k.KMultiBlocked):k.prepare(self.p)
    def test_tampered_article_type_without_valid_receipt_is_blocked(self):
        self.p['k0_intake']['items'][0]['article_type']='Beratung'
        with self.assertRaises(k.KMultiBlocked):k.prepare(self.p)
    def test_shared_original_kmulti_router_accepts_all_five_hobby_types(self):
        # One existing portal/type authority, no article writer or synthetic QA pass.
        import sys
        entry_path=Path(__file__).resolve().parents[1]/'portal_auto'
        if str(entry_path) not in sys.path:
            sys.path.insert(0,str(entry_path))
        from test_hobby_all_five_typebooks import build_five_synthetic_orders, TYPES
        original=build_five_synthetic_orders()
        batch,receipt=k.open_package(original)
        self.assertEqual([x['article_type'] for x in batch['items']],list(TYPES))
        self.assertEqual(len(receipt['items']),5)
        self.assertEqual([x['metadata_binding'] for x in receipt['items']],batch['items'])
        prepared=k.prepare(original)
        self.assertEqual(
            [x['own_rulebook'] for x in prepared['items']],
            ['HOBBY_RATGEBER_WISSEN','HOBBY_FAQ','HOBBY_PFLEGE',
             'HOBBY_VERGLEICH','HOBBY_ANLEITUNG'])
        self.assertFalse(prepared['writer_can_run'])
        self.assertFalse(prepared['publish_allowed'])
        # Reject another portal even if its original WordPress receipt is valid.
        from kmulti_portal_entry import stable_sha
        other=copy.deepcopy(self.p)  # FAQ is also a real permitted Hab type
        other['word_press_order_receipt']['site_host']='www.hab-und-bewahr.de'
        other['word_press_order_receipt']['manifest_sha256']=stable_sha({
            key:value for key,value in other['word_press_order_receipt'].items()
            if key!='manifest_sha256'})
        with self.assertRaisesRegex(k.KMultiBlocked,'PORTAL_IDENTITY_INVALID_NO_FALLBACK'):
            k.open_package(other)
    def test_no_incoming_article_content(self):
        self.p['k0_intake']['content_or_format_payload_present']=True
        with self.assertRaises(k.KMultiBlocked):k.prepare(self.p)
    def test_no_publishing(self):
        self.p['publish_allowed']=True
        with self.assertRaises(k.KMultiBlocked):k.prepare(self.p)
    def test_reorder_does_not_silently_reconcile(self):
        self.p['k0_intake']['items'].reverse()
        with self.assertRaises(k.KMultiBlocked):k.prepare(self.p)

class IndependentlyAuthoredTrialTests(unittest.TestCase):
    def setUp(self):
        self.d=copy.deepcopy(DRAFT)
    def test_one_live_preview_for_all_five_types_defers_domain_approval_to_existing_source_owner(self):
        # Five synthetic metadata rows only. This does NOT certify source facts
        # or simulate a real author/QA PASS.
        import sys
        shared=Path(__file__).resolve().parents[1]/'portal_auto'
        if str(shared) not in sys.path:
            sys.path.insert(0,str(shared))
        from test_hobby_all_five_typebooks import build_five_synthetic_orders
        original=build_five_synthetic_orders()
        articles=[]
        for row,receipt in zip(original['k0_intake']['items'],original['word_press_order_receipt']['items']):
            a=copy.deepcopy(DRAFT['articles'][0])
            a['article_id']=receipt['article_id']
            a['original_five_fields']=copy.deepcopy(row)
            a['sources']=['https://www.example.org/synthetic-one','https://www.example.org/synthetic-two']
            articles.append(a)
        draft={'contract':DRAFT['contract'],
               'source_batch_sha256':original['k0_intake']['batch_sha256'],
               'publish_allowed':False,'articles':articles}
        result=k.verify_draft_and_make_preview(
            original,draft,source_owner_verification_pending=True)
        self.assertEqual(result['article_count'],5)
        self.assertFalse(result['ready_for_wordpress_import'])
        self.assertFalse(result['publish_allowed'])
        draft['articles'][0]['sources'][0]='http://unsafe.example.org'
        with self.assertRaisesRegex(k.KMultiBlocked,'DRAFT_SOURCES_MISSING'):
            k.verify_draft_and_make_preview(
                original,draft,source_owner_verification_pending=True)

    def test_all_three_true_authored_texts(self):
        result=k.verify_draft_and_make_preview(PKG,self.d)
        self.assertEqual(result['article_count'],3)
        self.assertEqual(result['status'],'STRUCTURAL_TRIAL_METADATA_ONLY_GENERAL_FORMAL_OWNER_PENDING')
        self.assertFalse(result['ready_for_wordpress_import'])
        for article in result['articles']:
            self.assertGreater(article['word_count'],0)
            self.assertGreater(article['h2_count'],0)
            self.assertFalse(result['ready_for_wordpress_import'])
            self.assertTrue(article['body'].startswith('<article'))
    def test_stable_idempotent_preview(self):
        self.assertEqual(k.verify_draft_and_make_preview(PKG,self.d),k.verify_draft_and_make_preview(PKG,self.d))
    def test_title_rewrite_blocked(self):
        self.d['articles'][0]['original_five_fields']['title']='Changed Title'
        with self.assertRaises(k.KMultiBlocked):k.verify_draft_and_make_preview(PKG,self.d)
    def test_plan_slot_rewrite_blocked(self):
        self.d['articles'][0]['original_five_fields']['plan_slot']='0'*64
        with self.assertRaises(k.KMultiBlocked):k.verify_draft_and_make_preview(PKG,self.d)
    def test_articles_out_of_order_blocked(self):
        self.d['articles'].reverse()
        with self.assertRaises(k.KMultiBlocked):k.verify_draft_and_make_preview(PKG,self.d)
    def test_missing_article_blocked(self):
        self.d['articles'].pop()
        with self.assertRaises(k.KMultiBlocked):k.verify_draft_and_make_preview(PKG,self.d)
    def test_other_batch_blocked(self):
        self.d['source_batch_sha256']='0'*64
        with self.assertRaises(k.KMultiBlocked):k.verify_draft_and_make_preview(PKG,self.d)
    def test_no_unsafe_html(self):
        self.d['articles'][0]['html']+='<script>alert(1)</script>'
        with self.assertRaises(k.KMultiBlocked):k.verify_draft_and_make_preview(PKG,self.d)
    def test_no_iframe(self):
        self.d['articles'][0]['html']+='<iframe src="...">'
        with self.assertRaises(k.KMultiBlocked):k.verify_draft_and_make_preview(PKG,self.d)
    def test_min_words_are_checked_only_by_single_general_quality_owner(self):
        self.d['articles'][0]['html']='<article><p>Zu kurz.</p></article>'
        result=k.verify_draft_and_make_preview(PKG,self.d)
        self.assertFalse(result["ready_for_wordpress_import"])
        self.assertEqual(result["status"],"STRUCTURAL_TRIAL_METADATA_ONLY_GENERAL_FORMAL_OWNER_PENDING")
    def test_h2_limits_are_checked_only_by_single_general_quality_owner(self):
        self.d['articles'][0]['html']=self.d['articles'][0]['html'].replace('<h2>','<h3>')
        result=k.verify_draft_and_make_preview(PKG,self.d)
        self.assertFalse(result["ready_for_wordpress_import"])
        self.assertEqual(result["articles"][0]["h2_count"],0)
    def test_missing_sources(self):
        self.d['articles'][0]['sources']=[]
        with self.assertRaises(k.KMultiBlocked):k.verify_draft_and_make_preview(PKG,self.d)
    def test_untrusted_sources(self):
        self.d['articles'][0]['sources'][0]='https://some-random-blog.example/fake'
        with self.assertRaises(k.KMultiBlocked):k.verify_draft_and_make_preview(PKG,self.d)
    def test_domain_suffix_escape_blocked(self):
        self.d['articles'][0]['sources'][0]='https://dsb.de.attacker.com/evil'
        with self.assertRaises(k.KMultiBlocked):k.verify_draft_and_make_preview(PKG,self.d)
    def test_duplicate_source_blocked(self):
        self.d['articles'][0]['sources'][1]=self.d['articles'][0]['sources'][0]
        with self.assertRaises(k.KMultiBlocked):k.verify_draft_and_make_preview(PKG,self.d)
    def test_publish_allowed_mutation_blocked(self):
        self.d['publish_allowed']=True
        with self.assertRaises(k.KMultiBlocked):k.verify_draft_and_make_preview(PKG,self.d)
    def test_rulebook_required_profile_when_given(self):
        with self.assertRaises(FileNotFoundError):
            k.prepare(PKG,rulebook_path='/nonexistent/KMULTI_HOBBY_FAQ.json')
    def test_original_hobby_type_metadata_is_allowed_but_never_qa_approved(self):
        draft=copy.deepcopy(DRAFT)
        draft['articles'][0]['type_meta']={
            'primary_question':draft['articles'][0]['original_five_fields']['title']}
        draft['articles'][0]['original_table_decision']={
            'decision':'OMIT_NO_ADDED_VALUE','exception_code':'NUANCE_LOSS',
            'rationale':'Die Antwort lässt sich als lineare Liste genauer darstellen.'}
        preview=k.verify_draft_and_make_preview(PKG,draft)
        self.assertEqual(preview['article_count'],3)
        self.assertFalse(preview['ready_for_wordpress_import'])
        draft['articles'][0]['verified_wp_link_registry']={
            'verified':True,'site_host':'www.hobby-depot.de'}
        with self.assertRaisesRegex(k.KMultiBlocked,'AUTHOR_RECORD_FIELDS_INVALID'):
            k.verify_draft_and_make_preview(PKG,draft)

    def test_no_claim_full_qa(self):
        res=k.verify_draft_and_make_preview(PKG,self.d)
        self.assertIn('LANGUAGETOOL_6_8',res['missing_full_quality_proof'])
        self.assertFalse(res['ready_for_wordpress_import'])


class HobbyOriginalOwnerRepairHandoffTests(unittest.TestCase):
    """Test ONLY the existing owner's return path; no 114-rule QA execution."""
    def setUp(self):
        self.catalog=json.loads((Path(__file__).resolve().parents[2] /
            'offline_rules/shared/RULE_CATALOG.json').read_text(encoding='utf-8'))
        self.draft=copy.deepcopy(DRAFT)
        self.qa={
            'contract':'KMULTI_HOBBY_FULL_QA_EVIDENCE_V1',
            'source_batch_sha256':PKG['k0_intake']['batch_sha256'],
            'publish_allowed':False,
            'items':[{
                'article_id':x['article_id'],
                'plan_slot':x['original_five_fields']['plan_slot'],
                'html_sha256':__import__('hashlib').sha256(x['html'].encode('utf-8')).hexdigest(),
                'rules':{'results':[]},
            } for x in self.draft['articles']]
        }

    def test_no_QA_receipt_stays_waiting_not_approved(self):
        handoff=k.handoff_existing_hobby_qa_repairs(PKG,self.draft,None,self.catalog)
        self.assertEqual(handoff['status'],'WAITING_ORIGINAL_HOBBY_QUALITY_OWNER')
        self.assertEqual(handoff['rules_executed_here'],0)
        self.assertFalse(handoff['quality_approved_here'])
        self.assertFalse(handoff['wordpress_import_created'])

    def test_two_existing_failed_owner_results_return_in_one_group(self):
        ids=[r['id'] for r in self.catalog['rules']
             if r.get('classification')=='HARD' and r.get('owner')=='balance_checker']
        self.assertGreaterEqual(len(ids),2)
        self.qa['items'][0]['rules']['results']=[
            {'rule_id':ids[0],'status':'FAIL','evidence':'TEST_ONLY_OWNER_FINDING'},
            {'rule_id':ids[1],'status':'FAIL','evidence':'TEST_ONLY_OWNER_FINDING'}]
        handoff=k.handoff_existing_hobby_qa_repairs(PKG,self.draft,self.qa,self.catalog)
        self.assertEqual(handoff['status'],'RETURN_TO_EXISTING_ORIGINAL_REPAIR_OWNERS')
        self.assertEqual(len(handoff['groups']),1)
        self.assertEqual(handoff['groups'][0]['original_rule_owner'],'balance_checker')
        self.assertEqual(len(handoff['groups'][0]['findings']),2)
        self.assertEqual(handoff['rules_executed_here'],0)
        self.assertFalse(handoff['publish_allowed'])

    def test_stale_or_wrong_portal_QA_cannot_trigger_repair(self):
        wrong=copy.deepcopy(self.qa)
        wrong['source_batch_sha256']='0'*64
        with self.assertRaises(k.KMultiBlocked):
            k.handoff_existing_hobby_qa_repairs(PKG,self.draft,wrong,self.catalog)
        wrong=copy.deepcopy(self.qa)
        wrong['items'][0]['html_sha256']='0'*64
        with self.assertRaises(k.KMultiBlocked):
            k.handoff_existing_hobby_qa_repairs(PKG,self.draft,wrong,self.catalog)


class HobbyNativeQualityOwnerLiveTests(unittest.TestCase):
    """REAL article checks; synthetic LT receipt here is TEST ONLY, not a release."""
    @classmethod
    def setUpClass(cls):
        root=Path(__file__).resolve().parents[2]
        batch='c6d9773481f0652f10db4711c0d882d88ffc73d6d65ed5437bf09914cefed9de'
        cls.package=json.loads((root/'kmulti_inbox/20261126-hobbydepot-user-original-3faq-1042.json').read_text(encoding='utf-8'))
        cls.author=json.loads((root/'kmulti_author_drafts'/(batch+'.json')).read_text(encoding='utf-8'))
        cls.catalog=json.loads((root/'offline_rules/shared/RULE_CATALOG.json').read_text(encoding='utf-8'))
        cls.book=json.loads((root/'kmulti_approved_rulebooks'/(batch+'.json')).read_text(encoding='utf-8'))
        cls.semantic=json.loads((root/'kmulti_source_semantic_reviews'/(batch+'.json')).read_text(encoding='utf-8'))
        cls.synthetic_language_test_only={
            'status':'PASS','engine':'LanguageTool 6.8',
            'jar_sha256':'2122882e800d312a0543d895c56c0a84a9bb131c9b9846efd8fc033129353ae8',
            'items':[{
                'article_id':a['article_id'],
                'article_html_sha256':__import__('hashlib').sha256(
                    a['html'].encode('utf-8')).hexdigest(),
                'status':'PASS','unresolved_findings':0,
            } for a in cls.author['articles']]
        }

    def test_exact_original_hobby_typebook_rules_are_bound_and_mutation_blocks(self):
        original=k.run_existing_hobby_quality_owner(
            self.package,self.author,self.catalog,self.book,
            self.semantic,self.synthetic_language_test_only)
        for item in original['items']:
            rule=next(x for x in item['rules']['results']
                      if x['rule_id']=='integrity.article_type_definition_bound')
            self.assertEqual(rule['status'],'PASS')
            self.assertEqual(rule['evidence']['original_wordpress_typebook_id'],'HOBBY_FAQ')
            self.assertEqual(rule['evidence']['original_hobby_specific_rule_ids'],
                             ['F01_ANTWORT_DIREKT','F02_EINE_FRAGE',
                              'F03_REGELN_STAND','F04_KEINE_FAKE_WERTE',
                              'F05_KURZE_HANDLUNG'])
        wrong=copy.deepcopy(self.book)
        wrong['books']['FAQ']['hobby_rulebook_id']='HOBBY_ANLEITUNG'
        invalid=k.run_existing_hobby_quality_owner(
            self.package,self.author,self.catalog,wrong,
            self.semantic,self.synthetic_language_test_only)
        for item in invalid['items']:
            proof=next(x for x in item['rules']['results']
                       if x['rule_id']=='integrity.article_type_definition_bound')
            self.assertEqual(proof['status'],'FAIL')
            self.assertIn('integrity.article_type_definition_bound',
                          item['failed_rule_ids'])
        self.assertFalse(invalid['all_107_pre_wordpress_hard_pass'])
        self.assertFalse(invalid['wordpress_import_created'])

    def test_current_three_hobby_articles_duplicate_links_return_to_original_repair(self):
        result=k.run_existing_hobby_quality_owner(
            self.package,self.author,self.catalog,self.book,
            self.semantic,self.synthetic_language_test_only)
        self.assertEqual(result['real_article_count'],3)
        self.assertFalse(result['full_114_hard_pass'])
        self.assertFalse(result['wordpress_import_created'])
        for item in result['items']:
            self.assertGreater(item['actual_checks_executed_here'],15)
            results=item['rules']['results']
            self.assertEqual(len(results),121)
            self.assertEqual({r['rule_id'] for r in results},
                             {r['id'] for r in self.catalog['rules']})
            self.assertNotIn('links.relative_internal_only',item['failed_rule_ids'])
            self.assertNotIn('links.required_roles',item['failed_rule_ids'])
            self.assertNotIn('links.registry_active',item['failed_rule_ids'])
            # ONE actual all-owner QA pass: the entire original pre-WP
            # requirement has a PASS/FAIL result, never a fabricated PASS.
            hard={r['id'] for r in self.catalog['rules']
                  if r['classification']=='HARD'}
            later={r['id'] for r in self.catalog['rules'] if
                   r['owner']=='wordpress_verify_adapter' or
                   r['check_stage']=='WORDPRESS_VERIFY'}|{
                   'endstempel.signature','integrity.internal_marker_bound'}
            decisions={r['rule_id']:r['status'] for r in results}
            self.assertEqual(len(hard),114)
            self.assertEqual(len(later),7)
            self.assertEqual(set(item['pending_hard_rule_ids']),later)
            self.assertEqual({decisions[i] for i in hard-later}
                             <= {'PASS','FAIL','NOT_APPLICABLE'},True)
            self.assertEqual({i for i in hard-later if decisions[i]=='NOT_APPLICABLE'},
                             k.UPSTREAM_TITLE_RULE_IDS)
            self.assertEqual(item['actual_checks_executed_here'],104)
            # THIS test reads the CURRENT real authors, not 21 Nov fixtures.
            # Required structures and the three previously self-contradictory
            # owner controls must pass; unavailable independent proof must fail.
            for proven in ('structure.required_blocks',
                           'structure.intro_first',
                           'meta.ppm104_parity',
                           'isolation.no_legacy_runtime_dependency'):
                self.assertEqual(decisions[proven],'PASS',proven)
            self.assertEqual(decisions['facts.referenced_fact_verified'],'PASS')
            self.assertEqual(decisions['links.registry_active'],'PASS')
            self.assertNotIn('links.registry_active',item['failed_rule_ids'])
            self.assertNotIn('facts.referenced_fact_verified',item['failed_rule_ids'])
            # The actual current manuscripts each use one category twice.
            # They MUST be rejected by the same original link checker.
            self.assertFalse(item['authoring_approved'])
            self.assertEqual(item['rules']['status'],
                             'FAIL_CLOSED_OWNER_REPAIRS_REQUIRED')
            self.assertEqual(set(item['failed_rule_ids']),{'links.bound_pairs_exact','wordpress.semantic_category_binding','table.presence_policy','table.optional_decision_documented'})
            checked=next(x for x in results
                if x['rule_id']=='links.bound_pairs_exact')
            self.assertEqual(checked['status'],'FAIL')
            self.assertEqual(len(
                checked['evidence']['duplicate_internal_link_destinations']),1)
            self.assertEqual(
                checked['evidence']['actual_distinct_destination_count'],2)
            self.assertEqual(
                checked['evidence']['expected_distinct_destination_count'],3)
        grouped=k.handoff_existing_hobby_qa_repairs(
            self.package,self.author,result,self.catalog)
        self.assertEqual(grouped['status'],'RETURN_TO_EXISTING_ORIGINAL_REPAIR_OWNERS')
        by_owner={x['original_rule_owner']:x for x in grouped['groups']}
        self.assertEqual(set(by_owner),{'structural_checker','original_category_content_owner','original_table_content_owner'})
        self.assertEqual(grouped['next_original_owner'],'KMULTI_HOBBY_SOURCE_OWNER')
        self.assertEqual(len(by_owner['structural_checker']['findings']),3)
        self.assertEqual(len(by_owner['original_table_content_owner']['findings']),6)
        self.assertEqual(len(grouped['pending_quality_owner_groups']),0)
        self.assertEqual(len(grouped['deferred_post_wordpress_rule_ids']),7)
        self.assertTrue(all(g['original_rule_owner'] for g in grouped['pending_quality_owner_groups']))
        self.assertEqual(grouped['rules_executed_here'],0)

    def test_missing_link_rejected_by_existing_quality_owner(self):
        import hashlib,re
        author=copy.deepcopy(self.author)
        semantic=copy.deepcopy(self.semantic)
        language=copy.deepcopy(self.synthetic_language_test_only)
        article=author['articles'][0]
        article['html']=re.sub(r'<a\b[^>]*>(.*?)</a>',r'\1',article['html'],count=1,flags=re.I|re.S)
        html_sha=hashlib.sha256(article['html'].encode('utf-8')).hexdigest()
        semantic['items'][0]['html_sha256']=html_sha
        language['items'][0]['article_html_sha256']=html_sha
        result=k.run_existing_hobby_quality_owner(
            self.package,author,self.catalog,self.book,semantic,language)
        row=result['items'][0]
        rules=[x for x in row['rules']['results'] if x['rule_id']=='links.visible_exact']
        self.assertEqual(len(rules),1)
        self.assertEqual(rules[0]['status'],'FAIL')
        self.assertFalse(result['all_107_pre_wordpress_hard_pass'])
        self.assertFalse(result['wordpress_import_created'])

    def test_canonical_duplicate_links_and_distinct_internal_targets(self):
        canonical=k._canonical_internal_link_target
        self.assertEqual(canonical('/category/Bogen/'),
                         canonical('/category/bogen'))
        self.assertEqual(canonical('/category/bogenschie%C3%9Fen/'),
                         canonical('/category/bogenschießen'))
        self.assertIsNone(canonical('https://example.org/category/bogen/'))
        self.assertIsNone(canonical('//example.org/category/bogen/'))
        self.assertIsNone(canonical('/category/bogen/?utm_source=x'))
        distinct=['/category/bogen/','/category/3d-bogen/',
                  '/category/ausruestung/']
        self.assertEqual(len({canonical(url) for url in distinct}),3)
        # This is an identity-only positive; the real WordPress source
        # owner must still verify that every page actually exists.

    def test_negative_hobby_system_contract_fails_if_original_catalog_is_modified(self):
        original=k.run_existing_hobby_quality_owner(
            self.package,self.author,self.catalog,self.book,
            self.semantic,self.synthetic_language_test_only)
        self.assertEqual([x['actual_checks_executed_here']
                          for x in original['items']],[104,104,104])
        # Fail closed if the frozen original 121/114 authority changes;
        # this is a negative QA guard, not a new checking stage.
        damaged=copy.deepcopy(self.catalog)
        damaged['rules'].pop()
        with self.assertRaisesRegex(
                k.KMultiBlocked,'HOBBY_ACTUAL_QA_ORIGINAL_BOOK_OR_CATALOG_INVALID|HOBBY_ACTUAL_QA_ORIGINAL_121_CATALOG_CHANGED'):
            k.run_existing_hobby_quality_owner(
                self.package,self.author,damaged,self.book,
                self.semantic,self.synthetic_language_test_only)

    def test_original_single_qa_receipt_bindings_invalidate_both_stale_owners(self):
        """One holistic QA proof for ORIGINAL source and LT, no new checker."""
        data=HobbyNativeQualityOwnerLiveTests
        data.setUpClass()
        proof=k.run_existing_hobby_quality_owner(
            data.package,data.author,data.catalog,data.book,
            data.semantic,data.synthetic_language_test_only)
        self.assertEqual(proof['source_owner_receipt_sha256'],
                         k.sha(data.semantic))
        self.assertEqual(proof['language_owner_receipt_sha256'],
                         k.sha(data.synthetic_language_test_only))
        revised=copy.deepcopy(data.semantic)
        revised['scope_and_freshness_caveat']+=' Original source correction.'
        self.assertNotEqual(proof['source_owner_receipt_sha256'],
                            k.sha(revised))
        lt_new=copy.deepcopy(data.synthetic_language_test_only)
        lt_new['items'][0]['status']='FAIL'
        self.assertNotEqual(proof['language_owner_receipt_sha256'],
                            k.sha(lt_new))
        self.assertFalse(proof['all_107_pre_wordpress_hard_pass'])
        self.assertFalse(proof['wordpress_import_created'])
        # A changed HTML identity cannot borrow the original source approval.
        stale=copy.deepcopy(data.semantic)
        stale['items'][0]['html_sha256']='0'*64
        with self.assertRaises(k.KMultiBlocked):
            k.run_existing_hobby_quality_owner(
                data.package,data.author,data.catalog,data.book,
                stale,data.synthetic_language_test_only)
        rejected=k.run_existing_hobby_quality_owner(
            data.package,data.author,data.catalog,data.book,
            data.semantic,lt_new)
        self.assertFalse(rejected['all_107_pre_wordpress_hard_pass'])
        self.assertIn('lt68.language_zero_unresolved',
                      rejected['items'][0]['failed_rule_ids'])

    def test_hobby_whole_quality_reports_explicit_real_source_block_not_fake_release(self):
        uncertified=copy.deepcopy(self.semantic)
        uncertified['actual_full_fact_pack_approved']=False
        result=k.run_existing_hobby_quality_owner(
            self.package,self.author,self.catalog,self.book,
            uncertified,self.synthetic_language_test_only)
        self.assertFalse(result['all_107_pre_wordpress_hard_pass'])
        self.assertTrue(result['seven_original_post_wordpress_hard_deferred'])
        self.assertFalse(result['full_114_hard_pass'])
        for item in result['items']:
            self.assertFalse(item['research']['sources_verified'])
            self.assertEqual(item['research']['status'],'NOT_EXECUTED')
            self.assertFalse(item['authoring_approved'])

    def test_no_unknown_hard_owner_can_be_silently_claimed_done(self):
        result=k.run_existing_hobby_quality_owner(
            self.package,self.author,self.catalog,self.book,
            self.semantic,self.synthetic_language_test_only)
        for item in result['items']:
            self.assertEqual(len(item['rules']['results']),121)
            self.assertEqual(set(item['failed_rule_ids']) &
                set(item['pending_hard_rule_ids']),set())
            self.assertTrue(item['research']['sources_verified'])
            self.assertTrue(item['research']['claims_traced'])
            self.assertEqual(item['rules']['status'],
                             'FAIL_CLOSED_OWNER_REPAIRS_REQUIRED')
            self.assertFalse(item['authoring_approved'])
            self.assertEqual(set(item['failed_rule_ids']),{'links.bound_pairs_exact','wordpress.semantic_category_binding','table.presence_policy','table.optional_decision_documented'})
            self.assertEqual(len(item['pending_hard_rule_ids']),7)

    def test_one_original_full_batch_owner_then_unchanged_final_gate_denies_unsupported_approval(self):
        from kmulti_single_release import quality_payload
        uncertified=copy.deepcopy(self.semantic)
        uncertified['actual_full_fact_pack_approved']=False
        result=k.run_existing_hobby_quality_owner(
            self.package,self.author,self.catalog,self.book,
            uncertified,self.synthetic_language_test_only)
        routed=k.handoff_existing_hobby_qa_repairs(
            self.package,self.author,result,self.catalog)
        self.assertEqual(len(result['items']),3)
        self.assertGreater(len(routed['groups']),0)
        self.assertEqual(len(routed['pending_quality_owner_groups']),0)
        self.assertEqual(len(routed['deferred_post_wordpress_rule_ids']),7)
        self.assertEqual(routed['rules_executed_here'],0)
        # This is a REAL negative final-owner test with a TEST-ONLY LT
        # fixture; no fabricated full-QA PASS or importer output.
        with self.assertRaisesRegex(k.KMultiBlocked,
                                    'EXTERNAL_RESEARCH_OWNER_NOT_CERTIFIED|ALL_121_RULES_NOT_RUN'):
            quality_payload(self.package,self.author,result,self.book)

    def test_wrong_original_article_html_cannot_use_frozen_source_receipt(self):
        mutated=copy.deepcopy(self.author)
        mutated['articles'][0]['html'] += 'AUFTRAG_GEAENDERT'
        with self.assertRaises(k.KMultiBlocked):
            k.run_existing_hobby_quality_owner(
                self.package,mutated,self.catalog,self.book,self.semantic,
                self.synthetic_language_test_only)

    def test_false_full_QA_catalog_is_blocked(self):
        wrong=copy.deepcopy(self.catalog)
        wrong['rules'].pop()
        with self.assertRaises(k.KMultiBlocked):
            k.run_existing_hobby_quality_owner(
                self.package,self.author,wrong,self.book,self.semantic,
                self.synthetic_language_test_only)


class HobbyExistingOwnerResumeContractTests(unittest.TestCase):
    """Simulate the EXISTING GitHub event resuming a ChatGPT author revision.

    No article QA or invented quality PASS. Original five fields and source
    remain the only authority. Other portals use their unchanged path.
    """
    def test_changed_original_hobby_author_file_resumes_same_wordpress_batch(self):
        import tempfile
        from unittest.mock import patch
        from types import SimpleNamespace
        import sys
        portal=Path(__file__).resolve().parents[1]/'portal_auto'
        sys.path.insert(0,str(portal))
        from kmulti_current_upload import select_author_submission_original
        root=Path(__file__).resolve().parents[2]
        batch=PKG['k0_intake']['batch_sha256']
        name='kmulti_author_drafts/'+batch+'.json'
        with tempfile.TemporaryDirectory() as td:
            base=Path(td)
            (base/'kmulti_author_drafts').mkdir()
            (base/'kmulti_inbox').mkdir()
            (base/name).write_text(json.dumps(DRAFT,ensure_ascii=False),encoding='utf-8')
            original=json.loads((root/'kmulti_inbox/20261126-hobbydepot-user-original-3faq-1042.json').read_text(encoding='utf-8'))
            (base/'kmulti_inbox/one-original.json').write_text(
                json.dumps(original,ensure_ascii=False),encoding='utf-8')
            fake_diff=SimpleNamespace(returncode=0,stdout=name+'\n')
            with patch('subprocess.run',return_value=fake_diff) as proc:
                resumed=select_author_submission_original('a'*40,'b'*40,base)
            self.assertEqual(resumed,'kmulti_inbox/one-original.json')
            self.assertIn('--diff-filter=AM',proc.call_args.args[0])
            self.assertEqual(original['k0_intake']['items'],
                             PKG['k0_intake']['items'])
            # The same previous source identity is mandatory on re-entry.
            original['k0_intake']['batch_sha256']='0'*64
            self.assertNotEqual(original['k0_intake']['batch_sha256'],batch)

    def test_negative_whole_chain_real_owner_groups_one_original_author_return(self):
        """Real 3-FAQ, actual owner errors -> ONE author handoff, no WordPress."""
        from kmulti_single_release import quality_payload
        data=HobbyNativeQualityOwnerLiveTests
        data.setUpClass()
        # Genuine negative: editorial owner refuses a current manuscript.
        # This must go to the SAME author; normal real batch remains PASS.
        editorial_failed=copy.deepcopy(data.semantic)
        editorial_failed['items'][0]['original_editorial_owner_review']['status']='REPAIR_REQUIRED'
        actual=k.run_existing_hobby_quality_owner(
            data.package,data.author,data.catalog,data.book,
            editorial_failed,data.synthetic_language_test_only)
        grouped=k.handoff_existing_hobby_qa_repairs(
            data.package,data.author,actual,data.catalog)
        self.assertEqual(actual['real_article_count'],3)
        self.assertEqual(
            [x['actual_checks_executed_here'] for x in actual['items']],
            [104,104,104])
        self.assertEqual(
            [len(x['pending_hard_rule_ids']) for x in actual['items']],
            [7,7,7])
        self.assertGreater(sum(len(g['findings']) for g in grouped['groups']),0)
        self.assertEqual(grouped['pending_quality_owner_groups'],[])
        self.assertEqual(grouped['status'],
                         'RETURN_TO_EXISTING_ORIGINAL_REPAIR_OWNERS')
        self.assertEqual(grouped['rules_executed_here'],0)
        self.assertFalse(grouped['wordpress_import_created'])
        # Actual final gate must deny remaining genuine full-QA findings,
        # not treat a positive GitHub job status as a release.
        with self.assertRaisesRegex(
                k.KMultiBlocked,'EXTERNAL_RESEARCH_OWNER_NOT_CERTIFIED|ALL_121_RULES_NOT_RUN'):
            quality_payload(data.package,data.author,actual,data.book)

    def test_original_hobby_source_owner_repair_resumes_same_batch_with_real_git_commit(self):
        """Positive: changed real source owner resumes SAME WP batch.

        Negative: a forged/wrong-portal or wrong-source receipt is denied;
        original uncertified facts remain FAIL, never a fake QA PASS.
        """
        import subprocess
        import tempfile
        import os
        import sys
        from kmulti_hobby_bridge import run_existing_hobby_quality_owner
        data=HobbyNativeQualityOwnerLiveTests
        data.setUpClass()
        uncertified=copy.deepcopy(data.semantic)
        uncertified['actual_full_fact_pack_approved']=False
        actual=run_existing_hobby_quality_owner(
            data.package,data.author,data.catalog,data.book,
            uncertified,data.synthetic_language_test_only)
        routed=k.handoff_existing_hobby_qa_repairs(
            data.package,data.author,actual,data.catalog)
        batch=data.package['k0_intake']['batch_sha256']
        name='kmulti_source_semantic_reviews/'+batch+'.json'
        self.assertEqual(routed['next_original_owner'],
                         'KMULTI_HOBBY_SOURCE_OWNER')
        self.assertEqual(routed['next_original_owner_receipt'],name)
        self.assertEqual([x['actual_checks_executed_here']
                          for x in actual['items']],[104,104,104])
        self.assertFalse(actual['all_107_pre_wordpress_hard_pass'])
        portal=Path(__file__).resolve().parents[1]/'portal_auto'
        sys.path.insert(0,str(portal))
        from kmulti_current_upload import (
            select_author_submission_original,UploadBlocked)
        with tempfile.TemporaryDirectory(prefix='kmulti-source-original-resume-') as td:
            root=Path(td)
            (root/'kmulti_inbox').mkdir()
            (root/'kmulti_source_semantic_reviews').mkdir()
            (root/'kmulti_inbox'/'original.json').write_text(
                json.dumps(data.package,ensure_ascii=False),encoding='utf-8')
            source_path=root/name
            source_path.write_text(
                json.dumps(uncertified,ensure_ascii=False),encoding='utf-8')
            def git(*args):
                return subprocess.run(
                    ['git',*args],cwd=root,check=True,capture_output=True,
                    text=True).stdout.strip()
            git('init','-q')
            git('config','user.name','KMulti-Source-Test')
            git('config','user.email','kmulti-test@example.invalid')
            git('add','kmulti_inbox','kmulti_source_semantic_reviews')
            git('commit','-qm','real-original-source-receipt')
            before=git('rev-parse','HEAD')
            changed=copy.deepcopy(uncertified)
            changed['scope_and_freshness_caveat'] += (
                ' Rechecked original source owner handoff, still NOT certified.')
            self.assertIs(changed['actual_full_fact_pack_approved'],False)
            source_path.write_text(
                json.dumps(changed,ensure_ascii=False),encoding='utf-8')
            git('add','kmulti_source_semantic_reviews')
            git('commit','-qm','real-same-source-owner-review-return')
            after=git('rev-parse','HEAD')
            cwd=Path.cwd()
            try:
                os.chdir(root)
                found=select_author_submission_original(before,after,root)
                self.assertEqual(found,'kmulti_inbox/original.json')
                # Same exact on-disk return. Corrupting the portal makes
                # this submission invalid; no broader Hab/K0 owner accepted.
                invalid=copy.deepcopy(changed)
                invalid['original_portal_id']='hab_und_bewahr'
                source_path.write_text(
                    json.dumps(invalid,ensure_ascii=False),encoding='utf-8')
                with self.assertRaisesRegex(
                        UploadBlocked,
                        'CURRENT_HOBBY_ORIGINAL_SOURCE_OWNER_IDENTITY_INVALID'):
                    select_author_submission_original(before,after,root)
            finally:
                os.chdir(cwd)

    def test_source_then_original_author_then_final_gate_are_original_owners(self):
        """No loop may assign independent source certification to author."""
        data=HobbyNativeQualityOwnerLiveTests
        data.setUpClass()
        uncertified=copy.deepcopy(data.semantic)
        uncertified['actual_full_fact_pack_approved']=False
        native=k.run_existing_hobby_quality_owner(
            data.package,data.author,data.catalog,data.book,
            uncertified,data.synthetic_language_test_only)
        source=k.handoff_existing_hobby_qa_repairs(
            data.package,data.author,native,data.catalog)
        self.assertEqual(source['next_original_owner'],
                         'KMULTI_HOBBY_SOURCE_OWNER')
        # An already approved source with author-text failures returns the
        # WHOLE report to the ChatGPT author first. No link owner PASS is
        # manufactured; link-only findings still belong to source owner.
        simulated=copy.deepcopy(native)
        for item in simulated['items']:
            item['research']['status']='PASS'
        missing_links=k.handoff_existing_hobby_qa_repairs(
            data.package,data.author,simulated,data.catalog)
        self.assertEqual(missing_links['next_original_owner'],
                         'KMULTI_HOBBY_SOURCE_OWNER')
        # Test-only category approval routing: only then may text repair proceed.
        for item in simulated['items']:
            for finding in item['rules']['results']:
                if finding['rule_id']=='wordpress.semantic_category_binding':
                    finding['status']='PASS'
        # TEST-ONLY: when only the original verified link proof is supplied,
        # remaining genuine author-owned content issues route back to author.
        for item in simulated['items']:
            for finding in item['rules']['results']:
                if finding['rule_id'] in ('links.registry_active',
                        'links.bound_pairs_exact','integrity.link_registry_hash'):
                    finding['status']='PASS'
        still_table=k.handoff_existing_hobby_qa_repairs(
            data.package,data.author,simulated,data.catalog)
        self.assertEqual(still_table['next_original_owner'],'KMULTI_HOBBY_SOURCE_OWNER')
        # TEST ONLY: route after the already existing editorial table proof
        # has been supplied; no production proof or manuscript is altered.
        for item in simulated['items']:
            for finding in item['rules']['results']:
                if finding['rule_id'] in ('table.presence_policy','table.optional_decision_documented'):
                    finding['status']='PASS'
        author=k.handoff_existing_hobby_qa_repairs(
            data.package,data.author,simulated,data.catalog)
        self.assertEqual(author['next_original_owner'],
                         'KMULTI_HOBBY_AUTHOR')
        self.assertEqual(author['next_original_owner_receipt'],
            'kmulti_author_drafts/'+data.package['k0_intake']['batch_sha256']+'.json')
        # With no PRE-WP negative findings, the original final release gate
        # is next. No fake PASS/WordPress output is created by this handoff.
        clean=copy.deepcopy(simulated)
        for item in clean['items']:
            for result in item['rules']['results']:
                if result['status']=='FAIL':
                    result['status']='PASS'  # test-only routing model
        end=k.handoff_existing_hobby_qa_repairs(
            data.package,data.author,clean,data.catalog)
        self.assertEqual(end['next_original_owner'],
                         'ORIGINAL_UNCHANGED_FINAL_GATE')
        self.assertFalse(end['quality_approved_here'])
        self.assertFalse(end['wordpress_import_created'])

    def test_positive_actual_git_author_revision_resumes_original_batch_and_no_stale_qa(self):
        """Real local Git commits: negative QA -> edited SAME author -> reentry.

        'positive' is the successful original EVENT/re-entry. It is NOT a
        simulated full quality pass or automatic AI article revision.
        """
        import subprocess
        import tempfile
        import sys
        portal=Path(__file__).resolve().parents[1]/'portal_auto'
        sys.path.insert(0,str(portal))
        from kmulti_current_upload import select_author_submission_original
        root=Path(__file__).resolve().parents[2]
        original=json.loads((root/'kmulti_inbox/20261126-hobbydepot-user-original-3faq-1042.json').read_text(encoding='utf-8'))
        native=HobbyNativeQualityOwnerLiveTests
        native.setUpClass()
        batch=original['k0_intake']['batch_sha256']
        name='kmulti_author_drafts/'+batch+'.json'
        with tempfile.TemporaryDirectory(prefix='kmulti-hobby-real-git-repair-') as tmp:
            p=Path(tmp)
            (p/'kmulti_inbox').mkdir()
            (p/'kmulti_author_drafts').mkdir()
            (p/'kmulti_inbox'/'original-wordpress.json').write_text(
                json.dumps(original,ensure_ascii=False),encoding='utf-8')
            (p/name).write_text(
                json.dumps(native.author,ensure_ascii=False),encoding='utf-8')
            def git(*args):
                return subprocess.run(
                    ['git',*args],cwd=p,text=True,check=True,
                    capture_output=True).stdout.strip()
            git('init','-q')
            git('config','user.name','KMulti-Routing-Test')
            git('config','user.email','kmulti-test@example.invalid')
            git('add','kmulti_inbox','kmulti_author_drafts')
            git('commit','-qm','original-author-submitted')
            before=git('rev-parse','HEAD')
            revised=copy.deepcopy(native.author)
            revised['articles'][0]['html']=revised['articles'][0]['html'].replace(
                '<h2>Fazit</h2>','<h2>Fazit</h2>\n',1)
            self.assertNotEqual(
                revised['articles'][0]['html'],native.author['articles'][0]['html'])
            self.assertEqual(
                [x['original_five_fields'] for x in revised['articles']],
                [x['original_five_fields'] for x in native.author['articles']])
            (p/name).write_text(
                json.dumps(revised,ensure_ascii=False),encoding='utf-8')
            git('add','kmulti_author_drafts')
            git('commit','-qm','same-original-author-repair')
            after=git('rev-parse','HEAD')
            # The ORIGINAL selector executes git in the current checkout.
            # Change only the test working directory; NEVER edit shared
            # Hab/K-Multi selector code just to accommodate a test harness.
            import os
            old_cwd=Path.cwd()
            try:
                os.chdir(p)
                resumed=select_author_submission_original(before,after,p)
            finally:
                os.chdir(old_cwd)
            self.assertEqual(resumed,'kmulti_inbox/original-wordpress.json')
            accepted=k.verify_draft_and_make_preview(original,revised)
            self.assertEqual(accepted['article_count'],3)
            self.assertFalse(accepted['ready_for_wordpress_import'])
            # A text revision invalidates old original research/LT;
            # the next original owner MUST rerun. No stale approval.
            with self.assertRaises(k.KMultiBlocked):
                k.run_existing_hobby_quality_owner(
                    original,revised,native.catalog,native.book,
                    native.semantic,native.synthetic_language_test_only)
            # POSITIVE repair-cycle simulation: explicit TEST-ONLY current
            # source/LT receipt binding (never an actual LT rerun or a
            # signed fact approval). The SAME native QA owner must now
            # really rerun all 107 pre-WP controls on the revised text and
            # hand the remaining real failures to the SAME author.
            import hashlib
            new_html_sha=hashlib.sha256(
                revised['articles'][0]['html'].encode('utf-8')).hexdigest()
            simulated_source=copy.deepcopy(native.semantic)
            simulated_language=copy.deepcopy(native.synthetic_language_test_only)
            simulated_source['items'][0]['html_sha256']=new_html_sha
            simulated_language['items'][0]['article_html_sha256']=new_html_sha
            rerun=k.run_existing_hobby_quality_owner(
                original,revised,native.catalog,native.book,
                simulated_source,simulated_language)
            self.assertEqual(rerun['items'][0]['html_sha256'],new_html_sha)
            self.assertEqual(
                [x['actual_checks_executed_here'] for x in rerun['items']],
                [104,104,104])
            self.assertEqual(
                [len(x['pending_hard_rule_ids']) for x in rerun['items']],
                [7,7,7])
            self.assertFalse(rerun['all_107_pre_wordpress_hard_pass'])
            routed=k.handoff_existing_hobby_qa_repairs(
                original,revised,rerun,native.catalog)
            self.assertEqual(routed['status'],
                             'RETURN_TO_EXISTING_ORIGINAL_REPAIR_OWNERS')
            self.assertEqual(routed['pending_quality_owner_groups'],[])
            self.assertGreater(len(routed['groups']),0)
            self.assertFalse(routed['wordpress_import_created'])

    def test_positive_test_only_complete_quality_handoff_reaches_original_final_gate(self):
        """Transport-only positive at same existing owner; original gate safe."""
        from kmulti_single_release import quality_payload
        native=HobbyNativeQualityOwnerLiveTests
        native.setUpClass()
        failed=k.run_existing_hobby_quality_owner(
            native.package,native.author,native.catalog,native.book,
            native.semantic,native.synthetic_language_test_only)
        test_only=copy.deepcopy(failed)
        post={r['id'] for r in native.catalog['rules']
              if r['owner']=='wordpress_verify_adapter' or
                 r['check_stage']=='WORDPRESS_VERIFY'}|{
                 'endstempel.signature','integrity.internal_marker_bound'}
        # Explicitly imaginary test data, never saved or used to claim
        # any actual HARD check has passed.
        for item in test_only['items']:
            for proof in item['rules']['results']:
                proof['status']=('NOT_EXECUTED'
                                 if proof['rule_id'] in post else 'PASS')
        routed=k.handoff_existing_hobby_qa_repairs(
            native.package,native.author,test_only,native.catalog)
        self.assertEqual(routed['groups'],[])
        self.assertEqual(routed['pending_quality_owner_groups'],[])
        self.assertEqual(routed['status'],
                         'QA_RECEIVED_WAITING_UNCHANGED_FINAL_GATE')
        self.assertEqual(len(routed['deferred_post_wordpress_rule_ids']),7)
        self.assertFalse(routed['quality_approved_here'])
        # Even a TEST-ONLY passing QA receipt cannot hide missing source
        # certification. Prove that the existing final gate fails closed.
        test_only['items'][0]['research']['status']='NOT_EXECUTED'
        test_only['items'][0]['research']['sources_verified']=False
        with self.assertRaisesRegex(
                k.KMultiBlocked,'EXTERNAL_RESEARCH_OWNER_NOT_CERTIFIED'):
            quality_payload(native.package,native.author,test_only,native.book)

    def test_hobby_articles_keep_internal_links_only_and_no_old_validator(self):
        # Keep the original content policy: NO external URLs embedded in HTML.
        articles=HobbyNativeQualityOwnerLiveTests
        articles.setUpClass()
        for art in articles.author['articles']:
            hrefs=__import__('re').findall(r'<a\b[^>]*href="([^"]+)"',
                                            art['html'])
            self.assertEqual(len(hrefs),3)
            self.assertTrue(all(href.startswith('/') and
                                not href.startswith('//') for href in hrefs))
        root=Path(__file__).resolve().parents[2]
        workflow=(root/'.github/workflows/kmulti-portal-auto-intake.yml').read_text(encoding='utf-8')
        bridge=(root/'offline_writer_dev/hobby_trial/kmulti_hobby_bridge.py').read_text(encoding='utf-8')
        for src in (workflow,bridge):
            self.assertNotIn('PPM679_Content_Validator',src)
            self.assertNotIn('KMULTI_ORIGINAL_PPM679_ACTUAL_NOT_IMPORT',src)
            self.assertNotIn('original_ppm679_actual_engine_receipt',src)

    def test_current_workflow_queues_author_or_quality_without_early_rule_run(self):
        root=Path(__file__).resolve().parents[2]
        flow=(root/'.github/workflows/kmulti-portal-auto-intake.yml').read_text(encoding='utf-8')
        hobby=flow.split('id: hobby_live',1)[1].split('run-existing-hab-original-owners:',1)[0]
        self.assertIn('WAITING_ORIGINAL_CHAT_AUTHOR_REVISION',hobby)
        self.assertIn('kmulti_author_repairs',hobby)
        # Both existing owner return paths write the SAME bytes to the
        # already present shared author-job queue; no new author/QA worker.
        self.assertIn("if owner=='KMULTI_HOBBY_AUTHOR':",hobby)
        self.assertIn("shared_author_job.write_text(payload,encoding='utf-8')",hobby)
        self.assertIn("if next_owner=='KMULTI_HOBBY_AUTHOR':",hobby)
        self.assertIn("Path('kmulti_author_jobs',batch+'.json').write_text(",hobby)
        self.assertNotIn("if owner=='KMULTI_HOBBY_SOURCE_OWNER':\n                      shared_author_job",hobby)
        self.assertIn('"kmulti_author_jobs/${CURRENT_HOBBY_BATCH}.json"; do',hobby)
        self.assertIn("batch+'-hobby-workflow.json'",hobby)
        self.assertIn('reentry_on_original_author_or_qa_file_change',hobby)
        self.assertIn("def return_to_original_hobby_owner(",hobby)
        self.assertIn("'ORIGINAL_LT68_AUTHOR_REPAIR_REQUIRED'",hobby)
        self.assertNotIn("'ORIGINAL_HOBBY_LANGUAGE_REPAIR_REQUIRED_NOT_WORDPRESS_RELEASE'",hobby)
        self.assertIn("'ORIGINAL_SOURCE_OWNER_RECEIPT_NOT_SUBMITTED'",hobby)
        self.assertIn("'REVISED_AUTHOR_HTML_REQUIRES_ORIGINAL_SOURCE_OWNER_REBIND'",hobby)
        self.assertIn("'ORIGINAL_PARAGRAPH_REVIEW_NOT_BOUND_TO_CURRENT_AUTHOR'",hobby)
        self.assertIn("status['old_full_QA_receipt_stale_not_reused']=True",hobby)
        self.assertIn("if owner_receipt is None and status.get('semantic_research_approved') is True:",hobby)
        self.assertIn('CURRENT_HOBBY_BATCH=$(python',hobby)
        self.assertIn('"kmulti_qa_evidence/${CURRENT_HOBBY_BATCH}.json"',hobby)
        self.assertIn('if [ -f "$original_path" ]; then git add -- "$original_path"; fi',hobby)
        self.assertNotIn("git add -- kmulti_approved_rulebooks kmulti_research_orders",hobby)
        self.assertIn("submitted.get('source_owner_receipt_sha256')==sha(source_owner)",hobby)
        self.assertIn("submitted.get('language_owner_receipt_sha256')==sha(lt)",hobby)
        self.assertIn("sys.exit(0)",hobby)
        self.assertIn("'kmulti_source_semantic_reviews/*.json'",flow)
        self.assertIn("next_owner=repair['next_original_owner']",hobby)
        self.assertIn("next_path=repair['next_original_owner_receipt']",hobby)
        self.assertIn("task_status='WAITING_EXISTING_ORIGINAL_HOBBY_SOURCE_OWNER'",hobby)
        # Exactly one ORIGINAL Hobby QA owner, AFTER source and LT68, never
        # an earlier sample preflight or a separate per-rule workflow.
        self.assertIn('run_existing_hobby_quality_owner(',hobby)
        self.assertEqual(hobby.count('run_existing_hobby_quality_owner(\n'),1)
        self.assertLess(hobby.index("status['original_language_owner']='PASS'"),
                        hobby.index('run_existing_hobby_quality_owner('))
        self.assertLess(hobby.index("status['semantic_research_approved']=True"),
                        hobby.index('run_existing_hobby_quality_owner('))
        self.assertNotIn('native=produce()',hobby)
        self.assertIn("status['hobby_quality_owner_invocations_in_this_run']",hobby)
        self.assertIn("batch+'-live-hobby-quality.json'",hobby)
        self.assertIn("submitted=json.loads(qa_file.read_text",hobby)
        self.assertIn("owner_receipt=submitted",hobby)
        self.assertIn('actual_qa_owner_failure_groups',hobby)
        self.assertIn("if actual_hobby_qa['all_107_pre_wordpress_hard_pass'] is True:",hobby)
        self.assertIn("status['original_pre_wordpress_qa_approved']=True",hobby)
        self.assertIn("qa_file.write_text(json.dumps(actual_hobby_qa",hobby)
        self.assertIn("assert json.loads(qa_file.read_text",hobby)
        self.assertIn("actual_hobby_qa['all_107_pre_wordpress_hard_pass'] is not True",hobby)
        self.assertIn("if (qa_file.is_file() and status.get('semantic_research_approved') is True",hobby)
        self.assertIn('from hobby_trial.kmulti_safe_delivery import finalize_from_current_file, KMultiBlocked',hobby)
        self.assertNotIn('from hobby_trial.kmulti_hobby_bridge import KMultiBlocked',hobby)
        self.assertIn("status['real_original_final_owner_called_after_native_QA']=True",hobby)
        self.assertIn('UNAPPROVED_HOBBY_QA_REACHED_WORDPRESS_RELEASE',hobby)
        self.assertIn('real_original_final_owner_synthetic_pass_used',hobby)
        self.assertIn('finalize_from_current_file(',hobby)
        self.assertLess(hobby.index('run_existing_hobby_quality_owner('),
                        hobby.index("status['real_original_final_owner_called_after_native_QA']=True"))
        self.assertIn('finalize_from_current_file(',hobby)
        self.assertIn("not repair['pending_quality_owner_groups']",hobby)
        # All previous green checks are partial. The single existing real
        # Hobby action itself must FAIL without the actual WP output.
        self.assertIn("HARD RESULT Hobbydepot - finish only with genuine WordPress import",hobby)
        self.assertIn("steps.route.outputs.portal_id == 'hobby_depot'",hobby)
        self.assertIn("KMULTI_HOBBY_ZIELVERTRAG_NICHT_ERFUELLT",hobby)
        self.assertIn('if [ "$HOBBY_RELEASE_READY" != "true" ] || [ ! -s KMULTI_WORDPRESS_IMPORT.json ]; then',hobby)
        self.assertLess(hobby.index("name: KMulti-VERIFIED-REAL-WordPress-ONEFILE"),
                        hobby.index("HARD RESULT Hobbydepot"))
        self.assertNotIn("if: steps.route.outputs.portal_id == 'hab_und_bewahr'",hobby)

class OriginalCommonAuthorRealTextRepairTests(unittest.TestCase):
    """Test an actual change of the EXISTING Hobby HTML, no invented QA PASS."""

    def setUp(self):
        import sys, hashlib
        root=Path(__file__).resolve().parents[2]
        writer=root/'offline_writer_dev'
        if str(writer) not in sys.path:
            sys.path.insert(0,str(writer))
        from kmulti_authoring_station import (
            repair_hobby_author_from_existing_language_owner,AuthoringBlocked)
        from kmulti_lt68 import visible_text,JAR_SHA256
        self.repair=repair_hobby_author_from_existing_language_owner
        self.block=AuthoringBlocked
        self.visible_text=visible_text
        self.jar_sha=JAR_SHA256
        self.original=json.loads((root/'kmulti_author_drafts'/
            'c6d9773481f0652f10db4711c0d882d88ffc73d6d65ed5437bf09914cefed9de.json').read_text(encoding='utf-8'))
        self.mutated=copy.deepcopy(self.original)
        before=self.mutated['articles'][0]['html']
        self.assertEqual(before.count('bezahlbares'),1)
        self.mutated['articles'][0]['html']=before.replace('bezahlbares','bezahlbahres',1)

    def report(self):
        import hashlib
        rows=[]
        for i,a in enumerate(self.mutated['articles']):
            finding=[]
            if i==0:
                shown=self.visible_text(a['html'])
                word='bezahlbahres'
                self.assertEqual(shown.count(word),1)
                finding=[{'rule_id':'GERMAN_SPELLER_RULE','message':'Unbekanntes Wort',
                          'offset':shown.index(word),'length':len(word),
                          'replacements':['bezahlbares']}]
            rows.append({'article_id':a['article_id'],
                'article_html_sha256':hashlib.sha256(a['html'].encode('utf-8')).hexdigest(),
                'status':'REPAIR_REQUIRED' if finding else 'PASS',
                'unresolved_findings':len(finding),'findings':finding})
        return {'contract':'KMULTI_INDEPENDENT_LT68_BATCH_V1',
                'engine':'LanguageTool 6.8','jar_sha256':self.jar_sha,
                'status':'REPAIR_REQUIRED','java_process_count':1,
                'article_count':len(rows),'items':rows}

    def test_author_actually_fixes_html_and_preserves_original_order(self):
        source=copy.deepcopy(self.mutated)
        result=self.repair(self.mutated,self.report())
        repaired=result['repaired_draft']
        self.assertEqual(result['owner'],'KMULTI_HOBBY_AUTHOR')
        self.assertEqual(len(result['actual_text_edits']),1)
        self.assertEqual(repaired['articles'][0]['html'],self.original['articles'][0]['html'])
        self.assertEqual(self.mutated,source,'Author must not mutate input before returning')
        self.assertEqual([x['original_five_fields'] for x in repaired['articles']],
                         [x['original_five_fields'] for x in source['articles']])
        self.assertEqual([x['article_id'] for x in repaired['articles']],
                         [x['article_id'] for x in source['articles']])
        self.assertEqual(repaired['articles'][1:],source['articles'][1:])
        self.assertFalse(result['quality_approved'])
        self.assertTrue(result['original_language_owner_must_recheck'])

    def test_same_author_refuses_ambiguous_or_missing_proposals(self):
        for options in ([],['bezahlbares','bezahlbahre'],['<script>']):
            with self.subTest(options=options):
                report=self.report()
                report['items'][0]['findings'][0]['replacements']=options
                with self.assertRaisesRegex(self.block,'NO_UNAMBIGUOUS_CORRECTION'):
                    self.repair(self.mutated,report)

    def test_original_real_lt_two_proposals_selects_unique_nearest_word(self):
        proof=self.report()
        proof['items'][0]['findings'][0]['replacements']=[
            'bezahlbares','bezähmbares']
        fixed=self.repair(self.mutated,proof)['repaired_draft']
        self.assertEqual(fixed,self.original)

    def test_same_author_refuses_stale_language_hash(self):
        proof=self.report()
        proof['items'][0]['article_html_sha256']='0'*64
        with self.assertRaisesRegex(self.block,'STALE_OR_FOREIGN_TEXT'):
            self.repair(self.mutated,proof)

    def test_same_author_refuses_false_language_success(self):
        proof=self.report()
        proof['status']='PASS'
        with self.assertRaisesRegex(self.block,'ORIGINAL_LT_OWNER_REQUIRED'):
            self.repair(self.mutated,proof)

    def test_author_does_not_edit_attributes_or_duplicate_words(self):
        copy_with_ambiguous=copy.deepcopy(self.mutated)
        copy_with_ambiguous['articles'][0]['html']=(
            copy_with_ambiguous['articles'][0]['html'].replace(
                '<p>Bogenschießen','<p data-note="bezahlbahres">Bogenschießen',1))
        self.mutated=copy_with_ambiguous
        with self.assertRaisesRegex(self.block,'NO_UNAMBIGUOUS_CORRECTION'):
            self.repair(self.mutated,self.report())

    def test_original_quality_owner_actual_table_repair_returns_changed_html(self):
        from kmulti_authoring_station import repair_hobby_author_from_original_quality_owner
        draft=copy.deepcopy(self.original)
        art=draft['articles'][0]
        html=art['html']
        self.assertNotIn('<table',html)
        table=('<table class="custom-table"><thead><tr><th>Frage</th><th>Antwort</th>'
               '</tr></thead><tbody><tr><td>Verein</td><td>Fragen</td></tr>'
               '</tbody></table>')
        art['html']=html.replace('</article>',table+'</article>')
        handoff={'contract':'KMULTI_HOBBY_EXISTING_REPAIR_HANDOFF_V1',
                 'source_batch_sha256':draft['source_batch_sha256'],
                 'same_original_author_batch':True,
                 'next_original_owner':'KMULTI_HOBBY_AUTHOR',
                 'groups':[{'original_rule_owner':'table_checker',
                            'findings':[{'article_id':art['article_id'],
                                         'rule_id':'table.canonical_classes',
                                         'evidence':'noncanonical original table'}]}]}
        before=copy.deepcopy(draft)
        corrected=repair_hobby_author_from_original_quality_owner(draft,handoff)
        new=corrected['repaired_draft']
        self.assertIn('class="custom-table system-129-table"',new['articles'][0]['html'])
        self.assertEqual(draft,before,'No hidden mutation of author input')
        self.assertEqual(corrected['owner'],'KMULTI_HOBBY_AUTHOR')
        self.assertEqual(corrected['actual_text_edits'][0]['rule_id'],'table.canonical_classes')
        self.assertEqual([a['original_five_fields'] for a in new['articles']],
                         [a['original_five_fields'] for a in draft['articles']])
        self.assertFalse(corrected['quality_approved'])
        with self.assertRaisesRegex(self.block,'NO_SAFE_ORIGINAL_QA_TEXT_REPAIR'):
            repair_hobby_author_from_original_quality_owner(new,handoff)
        bad=copy.deepcopy(handoff)
        bad['next_original_owner']='KMULTI_HOBBY_SOURCE_OWNER'
        with self.assertRaisesRegex(self.block,'ORIGINAL_QA_HANDOFF_REQUIRED'):
            repair_hobby_author_from_original_quality_owner(draft,bad)

    def test_original_quality_repair_without_real_table_remains_blocked(self):
        from kmulti_authoring_station import repair_hobby_author_from_original_quality_owner
        handoff={'contract':'KMULTI_HOBBY_EXISTING_REPAIR_HANDOFF_V1',
                 'source_batch_sha256':self.original['source_batch_sha256'],
                 'same_original_author_batch':True,
                 'next_original_owner':'KMULTI_HOBBY_AUTHOR',
                 'groups':[{'original_rule_owner':'table_checker',
                            'findings':[{'article_id':self.original['articles'][0]['article_id'],
                                         'rule_id':'table.canonical_classes'}]}]}
        with self.assertRaisesRegex(self.block,'NO_SAFE_ORIGINAL_QA_TEXT_REPAIR'):
            repair_hobby_author_from_original_quality_owner(self.original,handoff)

    def test_original_hobby_workflow_runs_and_persists_actual_author_repair(self):
        root=Path(__file__).resolve().parents[2]
        code=(root/'.github/workflows/kmulti-portal-auto-intake.yml').read_text(encoding='utf-8')
        self.assertIn('repair_hobby_author_from_existing_language_owner(author,lt)',code)
        self.assertIn('repair_hobby_author_from_original_quality_owner(',code)
        self.assertIn("verified_lt=check_language(",code)
        self.assertIn("author_file.write_text(",code)
        self.assertIn('"kmulti_author_drafts/${CURRENT_HOBBY_BATCH}.json"',code)
        self.assertIn("'original_author_repair_executed']=True",code)



class OriginalMiniTitleOwnerRegressionTests(unittest.TestCase):
    """Use the exact seven real texts and their existing GitHub LT receipt.

    No new source HTTP, no LanguageTool rerun, no synthetic production PASS.
    The actual native K-Multi quality and final transport functions run here.
    """
    @classmethod
    def setUpClass(cls):
        import hashlib
        root=Path(__file__).resolve().parents[2]
        batch='805b71fc36bd12f1c68fb363213e67e90afb469b281039010b392c80ad8d0ee4'
        def load(path):
            return json.loads((root/path).read_text(encoding='utf-8'))
        cls.package=load('kmulti_inbox/Hobby-K0-Export-261204-100429.json')
        cls.draft=load('kmulti_author_drafts/'+batch+'.json')
        cls.semantic=load('kmulti_source_semantic_reviews/'+batch+'.json')
        cls.book=load('kmulti_approved_rulebooks/'+batch+'.json')
        cls.catalog=load('offline_rules/shared/RULE_CATALOG.json')
        path=root/'kmulti_review/HOBBY_7_ORIGINAL_LT68_RUN_47307312981.json'
        # Exact byte hash from the downloaded original Actions artifact.
        assert hashlib.sha256(path.read_bytes()).hexdigest()=='2d19080f6dd1e577a262a272294159c39fbdaf704829437820bb6c7df6d56ac7'
        cls.lt=json.loads(path.read_text(encoding='utf-8'))
        cls.qa=k.run_existing_hobby_quality_owner(
            cls.package,cls.draft,cls.catalog,cls.book,cls.semantic,cls.lt)

    def test_real_seven_original_articles_no_second_title_decision(self):
        from kmulti_single_release import release
        self.assertEqual(len(self.qa['items']),7)
        for item in self.qa['items']:
            self.assertEqual(set(item['failed_rule_ids']),{'table.presence_policy','table.optional_decision_documented'})
            self.assertEqual(item['actual_checks_executed_here'],104)
            self.assertEqual(item['title_semantic_rechecks_here'],0)
            self.assertEqual(set(item['upstream_title_rule_ids']),k.UPSTREAM_TITLE_RULE_IDS)
            self.assertEqual(len(item['pending_hard_rule_ids']),7)
            self.assertFalse(item['authoring_approved'])
        # Real historical author/LT/source data remain unchanged. The new
        # table proof is absent, so a new release must be refused.
        handoff=k.handoff_existing_hobby_qa_repairs(self.package,self.draft,self.qa,self.catalog)
        self.assertEqual(handoff['next_original_owner'],'KMULTI_HOBBY_SOURCE_OWNER')
        with self.assertRaises(k.KMultiBlocked):
            release(self.package,self.draft,self.qa,self.book,None,'')
        for original,article in zip(self.package['k0_intake']['items'],self.draft['articles']):
            self.assertEqual(original,article['original_five_fields'])
        print('REAL_SEVEN_TITLE_NO_SECOND_DECISION_AND_HISTORICAL_TABLE_PROOF_MISSING')

    def test_changed_title_or_keyword_and_missing_proof_still_block(self):
        from kmulti_single_release import release
        for field in ('title','target_keyword','category','article_type'):
            bad=copy.deepcopy(self.draft)
            bad['articles'][0]['original_five_fields'][field]+=' changed'
            with self.assertRaises(k.KMultiBlocked):
                release(self.package,bad,self.qa,self.book,None,'')
        for rule_id in ('title.keyword_required','facts.trace_binding',
                        'lt68.language_zero_unresolved'):
            bad=copy.deepcopy(self.qa)
            proof=next(x for x in bad['items'][0]['rules']['results'] if x['rule_id']==rule_id)
            if rule_id=='title.keyword_required':
                proof['evidence']['original_wp_manifest_sha256']='wrong'
            elif rule_id=='facts.trace_binding':
                proof['status']='NOT_APPLICABLE'
            else:
                proof['status']='FAIL'
            with self.assertRaises(k.KMultiBlocked):
                release(self.package,self.draft,bad,self.book,None,'')
        print('NEGATIVE_TAMPER_AND_NON_TITLE_HARD_FAILURES_STILL_BLOCK')

if __name__=='__main__':unittest.main(verbosity=2)