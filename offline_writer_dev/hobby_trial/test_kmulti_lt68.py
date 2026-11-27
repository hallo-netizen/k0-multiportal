"""Adapter-only tests: mocking LanguageTool MUST NOT be labelled a real run."""
from pathlib import Path
import tempfile,unittest,json
from unittest.mock import patch
from kmulti_lt68 import check_language,visible_text,LanguageBlocked,sha_bytes,JAR_SHA256

class LanguageAdapterTests(unittest.TestCase):
    def setUp(self):
        self.articles=[{'article_id':'article:001','html':'<article><h2>Titel</h2><p>Eine richtige Aussage.</p></article>'},
          {'article_id':'article:002','html':'<article><h2>Überschrift</h2><p>Zweiter Absatz.</p></article>'}]
        self.tmp=tempfile.TemporaryDirectory();self.jar=Path(self.tmp.name)/'lt68.jar';self.jar.write_bytes(b'not an actual jar')
    def tearDown(self):self.tmp.cleanup()
    def test_real_absent_jar_hard_blocks(self):
        with self.assertRaisesRegex(LanguageBlocked,'LT68_JAR_NOT_AVAILABLE'):
            check_language(Path(self.tmp.name)/'missing.jar',self.articles)
    def test_wrong_jar_checksum_hard_blocks(self):
        with self.assertRaisesRegex(LanguageBlocked,'LT68_JAR_HASH_MISMATCH'):
            check_language(self.jar,self.articles)
    def test_visible_text_excludes_scripts(self):
        self.assertEqual(visible_text('<p>A &amp; B</p><script>alert(1)</script><h2>C</h2>'),'A & B\n\nC')
    def mock_call(self,stdout,matches=None):
        class P:pass
        p=P();p.returncode=0;p.stdout=stdout;p.stderr='';return p
    def test_mocked_zero_findings_adapter_pass_only(self):
        with patch('kmulti_lt68.sha_bytes',side_effect=lambda x: JAR_SHA256 if x==b'not an actual jar' else __import__('hashlib').sha256(x).hexdigest()):
          with patch('kmulti_lt68.subprocess.run',return_value=self.mock_call('{"matches":[]}')):
            result=check_language(self.jar,self.articles)
        self.assertEqual(result['article_count'],2)
        self.assertEqual(result['java_process_count'],1)
        self.assertEqual(result['status'],'PASS')
    def test_mocked_spelling_finding_for_first_article(self):
        with patch('kmulti_lt68.sha_bytes',side_effect=lambda x: JAR_SHA256 if x==b'not an actual jar' else __import__('hashlib').sha256(x).hexdigest()):
          with patch('kmulti_lt68.subprocess.run',return_value=self.mock_call(json.dumps({'matches':[{'offset':0,'length':1,'rule':{'id':'TEST_RULE'}}]}))):
            result=check_language(self.jar,self.articles)
        self.assertEqual(result['status'],'REPAIR_REQUIRED')
        self.assertEqual(result['items'][0]['unresolved_findings'],1)
        self.assertEqual(result['items'][1]['unresolved_findings'],0)
    def test_mocked_cross_article_finding_blocks(self):
        crossing= len(visible_text(self.articles[0]['html']))+1
        with patch('kmulti_lt68.sha_bytes',side_effect=lambda x: JAR_SHA256 if x==b'not an actual jar' else __import__('hashlib').sha256(x).hexdigest()):
          with patch('kmulti_lt68.subprocess.run',return_value=self.mock_call(json.dumps({'matches':[{'offset':crossing,'length':1}]}))):
            with self.assertRaisesRegex(LanguageBlocked,'LT68_FINDING_CROSSES_ARTICLE_BOUNDARY'):
              check_language(self.jar,self.articles)
    def test_mocked_missing_findings_blocks(self):
        with patch('kmulti_lt68.sha_bytes',side_effect=lambda x: JAR_SHA256 if x==b'not an actual jar' else __import__('hashlib').sha256(x).hexdigest()):
          with patch('kmulti_lt68.subprocess.run',return_value=self.mock_call('{}')):
            with self.assertRaisesRegex(LanguageBlocked,'LT68_MATCH_LIST_MISSING'):
              check_language(self.jar,self.articles)
    def test_official_blankbogen_term_ignored_exactly_by_language_owner(self):
        self.articles[0]['html']='<p>Ein Blankbogen ist eine Bogenart.</p>'
        text=visible_text(self.articles[0]['html'])
        off=text.index('Blankbogen')
        match={'offset':off,'length':len('Blankbogen'),'rule':{'id':'GERMAN_SPELLER_RULE'}}
        with patch('kmulti_lt68.sha_bytes',side_effect=lambda x: JAR_SHA256 if x==b'not an actual jar' else __import__('hashlib').sha256(x).hexdigest()):
          with patch('kmulti_lt68.subprocess.run',return_value=self.mock_call(json.dumps({'matches':[match]}))):
            result=check_language(self.jar,self.articles)
        self.assertEqual(result['status'],'PASS')
        self.assertEqual(result['items'][0]['unresolved_findings'],0)
        self.assertEqual(result['items'][0]['recognized_official_terms'][0]['term'],'Blankbogen')

    def test_official_instinktivbogen_exactly_recognized(self):
        self.articles[0]['html']='<p>Ein Instinktivbogen ist eine Bogenart.</p>'
        phrase='Instinktivbogen'
        off=visible_text(self.articles[0]['html']).index(phrase)
        match={'offset':off,'length':len(phrase),'rule':{'id':'GERMAN_SPELLER_RULE'}}
        with patch('kmulti_lt68.sha_bytes',side_effect=lambda x: JAR_SHA256 if x==b'not an actual jar' else __import__('hashlib').sha256(x).hexdigest()):
          with patch('kmulti_lt68.subprocess.run',return_value=self.mock_call(json.dumps({'matches':[match]}))):
            result=check_language(self.jar,self.articles)
        self.assertEqual(result['status'],'PASS')
        self.assertEqual(result['items'][0]['recognized_official_terms'][0]['term'],phrase)
    def test_instinktivbogen_typo_still_blocks(self):
        self.articles[0]['html']='<p>Ein Instinktivboegn ist eine Bogenart.</p>'
        phrase='Instinktivboegn'
        off=visible_text(self.articles[0]['html']).index(phrase)
        match={'offset':off,'length':len(phrase),'rule':{'id':'GERMAN_SPELLER_RULE'}}
        with patch('kmulti_lt68.sha_bytes',side_effect=lambda x: JAR_SHA256 if x==b'not an actual jar' else __import__('hashlib').sha256(x).hexdigest()):
          with patch('kmulti_lt68.subprocess.run',return_value=self.mock_call(json.dumps({'matches':[match]}))):
            result=check_language(self.jar,self.articles)
        self.assertEqual(result['status'],'REPAIR_REQUIRED')
        self.assertEqual(result['items'][0]['unresolved_findings'],1)

    def test_unapproved_spelling_word_still_blocks(self):
        self.articles[0]['html']='<p>Ein Blankbogenn ist eine Bogenart.</p>'
        text=visible_text(self.articles[0]['html'])
        off=text.index('Blankbogenn')
        match={'offset':off,'length':len('Blankbogenn'),'rule':{'id':'GERMAN_SPELLER_RULE'}}
        with patch('kmulti_lt68.sha_bytes',side_effect=lambda x: JAR_SHA256 if x==b'not an actual jar' else __import__('hashlib').sha256(x).hexdigest()):
          with patch('kmulti_lt68.subprocess.run',return_value=self.mock_call(json.dumps({'matches':[match]}))):
            result=check_language(self.jar,self.articles)
        self.assertEqual(result['status'],'REPAIR_REQUIRED')
        self.assertEqual(result['items'][0]['unresolved_findings'],1)

    def test_official_term_not_a_blanket_exception_to_other_rules(self):
        self.articles[0]['html']='<p>Ein Blankbogen ist eine Bogenart.</p>'
        off=visible_text(self.articles[0]['html']).index('Blankbogen')
        match={'offset':off,'length':len('Blankbogen'),'rule':{'id':'SOME_OTHER_RULE'}}
        with patch('kmulti_lt68.sha_bytes',side_effect=lambda x: JAR_SHA256 if x==b'not an actual jar' else __import__('hashlib').sha256(x).hexdigest()):
          with patch('kmulti_lt68.subprocess.run',return_value=self.mock_call(json.dumps({'matches':[match]}))):
            result=check_language(self.jar,self.articles)
        self.assertEqual(result['status'],'REPAIR_REQUIRED')


    def test_frozen_wp_category_title_only_one_exact_case_false_positive(self):
        canonical = 'Privathaftpflichtversicherung: Familien &amp; Mitversicherte'
        self.articles[0]['html'] = (
            '<p>Weitere Hinweise im Bereich „<a data-kmulti-link-role="further_information" '
            'href="/category/vs-privathaftpflichtversicherung-familien-und-mitversicherte/">'
            + canonical + '</a>“ helfen beim Vergleich.</p>')
        off = visible_text(self.articles[0]['html']).index('Mitversicherte')
        match = {'offset':off,'length':len('Mitversicherte'),'rule':{'id':'DE_CASE'}}
        with patch('kmulti_lt68.sha_bytes',side_effect=lambda x: JAR_SHA256 if x==b'not an actual jar' else __import__('hashlib').sha256(x).hexdigest()):
          with patch('kmulti_lt68.subprocess.run',return_value=self.mock_call(json.dumps({'matches':[match]}))):
            result = check_language(self.jar,self.articles)
        self.assertEqual(result['status'],'PASS')
        self.assertEqual(result['items'][0]['unresolved_findings'],0)
        recognized = result['items'][0]['recognized_official_terms']
        self.assertEqual(len(recognized),1)
        self.assertEqual(recognized[0]['recognized_rule'],'DE_CASE')
        self.assertEqual(recognized[0]['category_slug'],
                         'vs-privathaftpflichtversicherung-familien-und-mitversicherte')

    def test_frozen_wp_category_title_exception_never_covers_prose_or_other_rules(self):
        base = ('<p>Weitere Hinweise im Bereich „<a data-kmulti-link-role="further_information" '
                'href="/category/vs-privathaftpflichtversicherung-familien-und-mitversicherte/">'
                'Privathaftpflichtversicherung: Familien &amp; Mitversicherte</a>“ helfen.</p>')
        variants = [
            (base.replace('vs-privathaftpflichtversicherung-familien-und-mitversicherte',
                          'vs-eine-nicht-existente-kategorie'),'DE_CASE'),
            ('<p>Andere Mitversicherte werden in diesem Text erwähnt.</p>','DE_CASE'),
            (base,'GERMAN_SPELLER_RULE'),
        ]
        for html_value,rule in variants:
            with self.subTest(rule=rule,html=html_value[:60]):
                self.articles[0]['html']=html_value
                offset=visible_text(html_value).index('Mitversicherte')
                finding={'offset':offset,'length':len('Mitversicherte'),'rule':{'id':rule}}
                with patch('kmulti_lt68.sha_bytes',side_effect=lambda x: JAR_SHA256 if x==b'not an actual jar' else __import__('hashlib').sha256(x).hexdigest()):
                  with patch('kmulti_lt68.subprocess.run',return_value=self.mock_call(json.dumps({'matches':[finding]}))):
                    out=check_language(self.jar,self.articles)
                self.assertEqual(out['status'],'REPAIR_REQUIRED')
                self.assertEqual(out['items'][0]['unresolved_findings'],1)


# Contract-only negative tests. These fixture reports are NOT real LanguageTool
# runs. The real separate owner must supply a pinned JAR result in GitHub Actions.
from copy import deepcopy
import sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'offline_writer_dev'))
from kmulti_authoring_station import validate_current_hab_author_draft_preflight
from kmulti_lt68 import bind_hab_original_hard_language_receipt,ENGINE

class OriginalHabLanguageHardBindingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.candidate=json.loads((ROOT/'offline_writer_dev/portal_auto/hab_current/hab_3_editorial_safety_style_CANDIDATE_NOT_RELEASED.json').read_text())
        pkg=json.loads((ROOT/'kmulti_inbox/20261121-hab-3-current-original-upload-1940.json').read_text())
        source=json.loads((ROOT/'offline_writer_dev/portal_auto/hab_current/real_source_receipt_20261121.json').read_text())
        cls.author=validate_current_hab_author_draft_preflight(
            pkg,cls.candidate,source,
            registry_path=ROOT/'offline_writer_dev/portal_auto/KMULTI_PORTAL_REGISTRY.json',
            enforce_hab_hard_subset=False)
        cls.fake_lt={
            'contract':'KMULTI_INDEPENDENT_LT68_BATCH_V1',
            'engine':ENGINE,'jar_sha256':JAR_SHA256,'status':'PASS',
            'java_process_count':1,'article_count':3,
            'run_kind':'REAL_LT68_ON_THREE_HAB_EDITORIAL_STYLE_CANDIDATES_NOT_RELEASED',
            'source_batch_sha256':cls.candidate['source_batch_sha256'],
            'items':[{'article_id':r['article_id'],
                      'article_html_sha256':sha_bytes(r['html'].encode()),
                      'engine':ENGINE,'jar_sha256':JAR_SHA256,
                      'status':'PASS','unresolved_findings':0,'findings':[]}
                     for r in cls.candidate['articles']]}

    def call(self,c=None,a=None,l=None):
        return bind_hab_original_hard_language_receipt(
            self.candidate if c is None else c,
            self.author if a is None else a,
            self.fake_lt if l is None else l)

    def test_mock_only_proves_binding_contract_never_real_language_pass(self):
        result=self.call()
        self.assertEqual(result['article_count'],3)
        for before,row in zip(self.author['items'],result['items']):
            original=before['original_hab_110_partial']
            ledger=row['original_hab_110_partial']
            self.assertEqual(ledger['passed'],original['passed']+1)
            self.assertEqual(ledger['not_executed'],original['not_executed']-1)
            self.assertEqual(ledger['failed'],original['failed'])
            self.assertEqual(ledger['passed']+ledger['failed']+
                             ledger['not_executed'],110)
            self.assertFalse(ledger['full_110_hard_rules_verified'])
            self.assertFalse(ledger['publish_allowed'])
        self.assertFalse(result['writer_release_ready'])
        self.assertFalse(result['word_press_import_file_created'])
        self.assertFalse(result['full_hab_quality_approved'])

    def test_wrong_html_hash_fails(self):
        l=deepcopy(self.fake_lt);l['items'][0]['article_html_sha256']='0'*64
        with self.assertRaisesRegex(LanguageBlocked,'HASH_OR_LANGUAGE_FINDINGS'):self.call(l=l)

    def test_one_language_finding_blocks(self):
        l=deepcopy(self.fake_lt);l['items'][1]['unresolved_findings']=1
        with self.assertRaisesRegex(LanguageBlocked,'HASH_OR_LANGUAGE_FINDINGS'):self.call(l=l)

    def test_wrong_batch_blocks(self):
        l=deepcopy(self.fake_lt);l['source_batch_sha256']='0'*64
        with self.assertRaisesRegex(LanguageBlocked,'REAL_BATCH_OR_OWNER'):self.call(l=l)

    def test_fake_report_status_blocks(self):
        l=deepcopy(self.fake_lt);l['status']='REPAIR_REQUIRED'
        with self.assertRaisesRegex(LanguageBlocked,'REAL_BATCH_OR_OWNER'):self.call(l=l)

    def test_other_jar_blocks(self):
        l=deepcopy(self.fake_lt);l['jar_sha256']='0'*64
        with self.assertRaisesRegex(LanguageBlocked,'REAL_BATCH_OR_OWNER'):self.call(l=l)

    def test_existing_false_language_pass_blocks_second_decision(self):
        a=deepcopy(self.author)
        for r in a['items'][0]['original_hab_110_partial']['rules']:
            if r['id']=='lt68.language_zero_unresolved':r['status']='PASS'
        with self.assertRaisesRegex(LanguageBlocked,'ALREADY_DECIDED_OR_MISSING'):self.call(a=a)

    def test_mutated_article_body_blocks(self):
        c=deepcopy(self.candidate);c['articles'][2]['html']+='Zusatzsatz.'
        with self.assertRaisesRegex(LanguageBlocked,'HASH_OR_LANGUAGE_FINDINGS'):self.call(c=c)

if __name__=='__main__':unittest.main()