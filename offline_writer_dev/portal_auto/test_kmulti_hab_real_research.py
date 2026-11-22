"""Exact real frozen three-order Hab research transport tests, no mocked PASS as live sources."""
import copy
import json
from pathlib import Path
import unittest
from kmulti_hab_real_research import run,ResearchBlocked
from kmulti_primary_source_capture import CaptureBlocked
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
SOURCE=json.loads((ROOT/'kmulti_inbox/20261121-hab-3-current-original-upload-1940.json').read_text())
REQUEST=json.loads((HERE/'hab_current/official_research_requests.json').read_text())
REG=HERE/'KMULTI_PORTAL_REGISTRY.json'

class ResearchTests(unittest.TestCase):
    def get(self,package=None,request=None):
        # This fake source is ONLY for technical unit tests and clearly
        # different from the real GitHub network fetch in production.
        request=request or REQUEST
        chunks={}
        for item in REQUEST['items']:
            for claim in item['claims']:
                chunks.setdefault(claim['source_url'],[]).append(claim['evidence_text'])
        self.fetched=[]
        def mock(url):
            self.fetched.append(url)
            return (' Original site excerpt context. ' + ' '.join(chunks[url]) + ' Extra contextual official text.' )
        return run(package if package is not None else SOURCE, request,
                   registry_path=REG,retrieve_original=mock)

    def test_actual_original_three_article_identity_and_12_quotes(self):
        report=self.get()
        self.assertEqual(report['item_count'],3)
        self.assertEqual(report['total_claims'],12)
        self.assertEqual(report['distinct_official_sources'],5)
        self.assertEqual(len(self.fetched),5)
        self.assertEqual(set(self.fetched),set(report['sources']))
        self.assertTrue(report['original_3_article_metadata_unchanged'])
        self.assertFalse(report['research_complete'])
        self.assertFalse(report['writer_allowed'])
        self.assertFalse(report['publish_allowed'])
        self.assertFalse(report['wordpress_import_created'])
        self.assertEqual([i['original_five_fields'] for i in report['items']],SOURCE['k0_intake']['items'])
        self.assertEqual([i['portal_rulebook_id_after_research'] for i in report['items']],
                         ['HAB_RATGEBER','HAB_VERGLEICH','HAB_RATGEBER'])
        self.assertTrue(all(row['retrieved_original_sha256'] for a in report['items'] for row in a['fact_rows']))

    def blocked(self,manipulate,expected,source=False):
        original=copy.deepcopy(SOURCE if source else REQUEST)
        manipulate(original)
        with self.assertRaises(Exception) as cm:
            self.get(package=original if source else None,request=None if source else original)
        self.assertIn(expected,str(cm.exception))

    def test_batch_tamper(self):
        self.blocked(lambda x:x.update(source_batch_sha256='a'*64),'RESEARCH_BATCH_IDENTITY_DRIFT')
    def test_forged_article_id(self):
        self.blocked(lambda x:x['items'][0].update(article_id='article:'+'a'*24),'RESEARCH_ARTICLE_ID_DRIFT')
    def test_changed_keyword(self):
        self.blocked(lambda x:x['items'][0].update(target_keyword='abholbox'),'RESEARCH_KEYWORD_DRIFT')
    def test_swapped_items(self):
        self.blocked(lambda x:x['items'].reverse(),'RESEARCH_ARTICLE_ID_DRIFT')
    def test_incomplete_articles(self):
        self.blocked(lambda x:x['items'].pop(),'RESEARCH_ARTICLE_COUNT_DRIFT')
    def test_incomplete_facts(self):
        self.blocked(lambda x:(x['items'][0]['claims'].pop(),x['items'][0]['claims'].pop()),'RESEARCH_FACT_COUNT_INCOMPLETE')
    def test_duplicate_fact(self):
        self.blocked(lambda x:x['items'][0]['claims'][1].update(x['items'][0]['claims'][0]),'RESEARCH_FACT_DUPLICATE')
    def test_unsupported_source(self):
        self.blocked(lambda x:x['items'][0]['claims'][0].update(source_url='https://random-blog.example/'),
                     'SOURCE_NOT_ON_APPROVED_ORIGINAL_PUBLISHERS')
    def test_tampered_wordpress_title(self):
        self.blocked(lambda x:x['k0_intake']['items'][0].update(title='Anderes Thema'),
                     'BATCH_INTEGRITY_FAILED',source=True)
    def test_unexpected_field(self):
        self.blocked(lambda x:x.update(allow_release=True),'EXTRA_RESEARCH_FIELDS')
    def test_claim_same_as_quote(self):
        self.blocked(lambda x:x['items'][0]['claims'][0].update(statement=x['items'][0]['claims'][0]['evidence_text']),
                     'RESEARCH_STATEMENT_MUST_NOT_REPEAT_EXCERPT')
    def test_quote_too_long(self):
        self.blocked(lambda x:x['items'][0]['claims'][0].update(evidence_text='word '*17),
                     'RESEARCH_CLAIM_EMPTY')
    def test_no_fake_source_verification(self):
        req=copy.deepcopy(REQUEST)
        req['items'][0]['claims'][0]['evidence_text']='exakt NICHT auf der Website vorhanden'
        with self.assertRaises(CaptureBlocked) as cm:self.get(request=req)
        self.assertIn('EXCERPT_NOT_IN_RETRIEVED_ORIGINAL',str(cm.exception))
    def test_forced_wordpress_import_never_created(self):
        report=self.get()
        self.assertNotIn('articles',report)
        self.assertNotIn('body',json.dumps(report,ensure_ascii=False))
        self.assertFalse(report['semantic_fact_approval'])
    def test_all_source_urls_are_approved_official(self):
        from kmulti_source_owner_policy import approved_source_url
        self.assertEqual({approved_source_url(url,'hab_und_bewahr')['source_kind']
                          for url in self.get()['sources']},
                         {'VERIFIED_OFFICIAL_GERMAN_POLICE_PUBLISHER',
                          'VERIFIED_OFFICIAL_BAVARIAN_DATA_PROTECTION_AUTHORITY'})


from kmulti_hab_real_research import bind_reviewed_claim_context
REAL_SOURCE_RECEIPT=json.loads(
    (HERE/'hab_current/real_source_receipt_20261121.json').read_text())
PARTIAL_REVIEW=json.loads(
    (HERE/'hab_current/HAB_12_CLAIMS_OFFICIAL_CONTEXT_REVIEW_PARTIAL_20261122.json').read_text())


class PartialSourceReviewTests(unittest.TestCase):
    def call(self,review=None):
        return bind_reviewed_claim_context(REAL_SOURCE_RECEIPT,
                                           PARTIAL_REVIEW if review is None else review)

    def blocked(self,alter,code):
        r=copy.deepcopy(PARTIAL_REVIEW)
        alter(r)
        with self.assertRaises(ResearchBlocked) as e:self.call(r)
        self.assertIn(code,str(e.exception))

    def test_exact_12_claims_from_real_receipt_pass_partial_only(self):
        report=self.call()
        self.assertEqual(report['claims_present_in_frozen_receipt'],12)
        self.assertEqual(report['reviewed_claim_contexts'],12)
        self.assertEqual(report['sources_present_in_frozen_receipt'],5)
        self.assertFalse(report['original_source_fetch_repeated'])
        self.assertFalse(report['full_article_semantic_approval'])
        self.assertFalse(report['all_110_hab_rules_verified'])
        self.assertFalse(report['writer_allowed'])
        self.assertFalse(report['publish_allowed'])

    def test_wrong_article_id_fails(self):
        self.blocked(lambda r:r['claims'][0].update(article_id='article:wrong'),
                     'SOURCE_TEXT_OR_ARTICLE_DRIFT')

    def test_forged_statement_fails(self):
        self.blocked(lambda r:r['claims'][0].update(statement='Original anders'),
                     'SOURCE_TEXT_OR_ARTICLE_DRIFT')

    def test_missing_claim_fails(self):
        self.blocked(lambda r:r['claims'].pop(),'CLAIM_COUNT_MISMATCH')

    def test_duplicate_claim_fails(self):
        self.blocked(lambda r:r['claims'][1].update(r['claims'][0]),
                     'ID_MISSING_OR_DUPLICATE')

    def test_fake_full_fact_approval_fails(self):
        self.blocked(lambda r:r.update(semantic_fact_approval=True),
                     'NOT_PARTIAL_OR_ORIGINAL_BATCH')

    def test_fake_publish_fails(self):
        self.blocked(lambda r:r.update(publish_allowed=True),
                     'NOT_PARTIAL_OR_ORIGINAL_BATCH')

    def test_wrong_original_batch_fails(self):
        self.blocked(lambda r:r.update(source_batch_sha256='f'*64),
                     'NOT_PARTIAL_OR_ORIGINAL_BATCH')

    def test_wrong_official_source_fails(self):
        self.blocked(lambda r:r['official_sources'].pop(),
                     'SOURCE_COVERAGE_DRIFT')

    def test_unsupported_claim_context_is_refused(self):
        self.blocked(lambda r:r['claims'][0].update(scope_comment='n'),
                     'QUALIFICATION_MISSING')

if __name__=='__main__':unittest.main()
