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

if __name__=='__main__':unittest.main()