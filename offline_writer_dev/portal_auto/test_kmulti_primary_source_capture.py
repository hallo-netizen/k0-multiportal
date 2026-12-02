from __future__ import annotations
import unittest
from unittest.mock import patch
from kmulti_primary_source_capture import capture_one,CaptureBlocked
class SourceCaptureTests(unittest.TestCase):
 def example(self):return 'Dieses ist ein längerer Originaltext des jeweiligen offiziellen Herausgebers. '*5
 def test_real_original_source_capture_mocked_transport_not_real_claim(self):
  z=capture_one('https://www.dsb.de/bogensport/sport/wettkampfformate/modus-3d','hobby_depot',retrieve_original=lambda url:self.example())
  self.assertEqual(z['status'],'SOURCE_RETRIEVED_NOT_FACT_CHECKED')
  self.assertFalse(z['article_authoring_approved'])
  self.assertFalse(z['publish_allowed'])
  self.assertEqual(len(z['content_sha256']),64)
 def test_unapproved_publisher_rejected_before_network(self):
  with self.assertRaisesRegex(CaptureBlocked,'SOURCE_NOT_ON_APPROVED_ORIGINAL_PUBLISHERS'):
   capture_one('https://random-hobby-blog.de/test','hobby_depot',retrieve_original=lambda _:self.example())
 def test_own_domain_rejected(self):
  with self.assertRaisesRegex(CaptureBlocked,'SOURCE_OWN_PORTAL_FORBIDDEN'):
   capture_one('https://hobby-depot.de','hobby_depot',retrieve_original=lambda _:self.example())
 def test_hobby_club_facts_restricted_to_first_hand(self):
  with self.assertRaisesRegex(CaptureBlocked,'CLUB_SITE_ONLY_FOR_OWN_FIRST_HAND_FACTS'):
   capture_one('https://bsc-heidelberg.de/','hobby_depot',retrieve_original=lambda _:self.example())
 def test_hobby_club_own_facility_can_be_checked(self):
  x=capture_one('https://bsc-heidelberg.de/','hobby_depot',factual_claim_scope='OWN_FACILITY',retrieve_original=lambda _:self.example())
  self.assertEqual(x['status'],'SOURCE_RETRIEVED_NOT_FACT_CHECKED')
 def test_same_official_www_redirect_is_not_a_new_publisher(self):
  from kmulti_primary_source_capture import _same_official_publisher
  self.assertTrue(_same_official_publisher('www.tsv-jahn-freising.de','tsv-jahn-freising.de'))
  self.assertTrue(_same_official_publisher('dsb.de','www.dsb.de'))
  self.assertFalse(_same_official_publisher('www.dsb.de','dfbv.de'))
  self.assertFalse(_same_official_publisher('www.dsb.de','club.dsb.de'))
  self.assertFalse(_same_official_publisher('dsb.de','www.dsb.de.evil.org'))
 def test_no_original_text_is_blocked(self):
  with self.assertRaisesRegex(CaptureBlocked,'SOURCE_TEXT_NOT_SUBSTANTIVE'):
   capture_one('https://www.dsb.de/','hobby_depot',retrieve_original=lambda _: '')
 def test_not_claimed_facts_with_good_document(self):
  x=capture_one('https://www.dsb.de/','hobby_depot',retrieve_original=lambda _:self.example())
  self.assertNotIn('facts_pass',x)
  self.assertNotIn('qa_approved',x)
 def test_url_suitability_only_once(self):
  with patch('kmulti_primary_source_capture.approved_source_url',wraps=__import__('kmulti_source_owner_policy').approved_source_url) as fn:
   capture_one('https://www.dsb.de/','hobby_depot',retrieve_original=lambda _:self.example())
  fn.assert_called_once()
if __name__=='__main__':unittest.main()

class RealQuoteOwnerTests(unittest.TestCase):
 def facts(self):return [{'statement':'Eine 3D-Runde umfasst eine bestimmte Anzahl Ziele.',
                          'evidence_text':'24 Ziele'},
                         {'statement':'Es gibt Vorgaben zur Pfeilzahl.',
                          'evidence_text':'2 Pfeile pro Ziel in 120 Sekunden'}]
 def document(self):return ('Originaltexte des Verbandes und weitere Angaben. '+' '*3+'24 Ziele und 2 Pfeile pro Ziel in 120 Sekunden; insgesamt mehrere Fakten. ')*4
 def test_original_document_evidence_once(self):
  from kmulti_primary_source_capture import verify_excerpts_once
  with patch('kmulti_primary_source_capture.approved_source_url',wraps=__import__('kmulti_source_owner_policy').approved_source_url) as source:
   with patch('kmulti_primary_source_capture._retrieve_once',return_value=self.document()) as retrieval:
    x=verify_excerpts_once('https://dsb.de/test','hobby_depot',self.facts())
  source.assert_called_once();retrieval.assert_called_once()
  self.assertEqual(x['excerpt_count'],2)
  self.assertFalse(x['research_complete'])
  self.assertFalse(x['writer_allowed'])
 def test_false_quote_must_fail_in_same_research_owner(self):
  from kmulti_primary_source_capture import verify_excerpts_once
  bad=self.facts();bad[0]['evidence_text']='Niemals vorhandenes Beweiszitat'
  with self.assertRaisesRegex(CaptureBlocked,'EXCERPT_NOT_IN_RETRIEVED_ORIGINAL'):
   verify_excerpts_once('https://dsb.de/test','hobby_depot',bad,retrieve_original=lambda _:self.document())
 def test_cannot_claim_source_quote_as_statement(self):
  from kmulti_primary_source_capture import verify_excerpts_once
  bad=self.facts();bad[0]['statement']='24 Ziele'
  with self.assertRaisesRegex(CaptureBlocked,'CLAIM_MUST_NOT_REPEAT_QUOTE_AS_PROOF'):
   verify_excerpts_once('https://dsb.de/test','hobby_depot',bad,retrieve_original=lambda _:self.document())

class OriginalManufacturerPDFTests(unittest.TestCase):
 def test_original_pdf_text_extraction_positive_and_negative(self):
  from kmulti_primary_source_capture import _extract_approved_pdf_text
  from unittest.mock import patch,Mock
  good=Mock(returncode=0,stdout=b'Model Air is a range of water-based, matte acrylic colors, developed especially for airbrushing. ' * 3)
  with patch('kmulti_primary_source_capture.shutil.which',return_value='/usr/bin/pdftotext'):
   with patch('kmulti_primary_source_capture.subprocess.run',return_value=good) as cmd:
    result=_extract_approved_pdf_text(b'%PDF-1.6 original publisher')
    self.assertIn('Model Air is a range of water-based',result)
    self.assertEqual(cmd.call_count,1)
    self.assertEqual(cmd.call_args.kwargs['input'],b'%PDF-1.6 original publisher')
   with self.assertRaisesRegex(CaptureBlocked,'SOURCE_PDF_MAGIC_INVALID'):
    _extract_approved_pdf_text(b'<!DOCTYPE html><html></html>')
   with patch('kmulti_primary_source_capture.subprocess.run',return_value=Mock(returncode=2,stdout=b'')):
    with self.assertRaisesRegex(CaptureBlocked,'SOURCE_PDF_EXTRACTION_FAILED'):
     _extract_approved_pdf_text(b'%PDF-1.6 damaged')
  with patch('kmulti_primary_source_capture.shutil.which',return_value=None):
   import sys,types
   fake=types.ModuleType('pypdf')
   class FakeReader:
    def __init__(self,body,strict=True):
     self.pages=[type('Page',(),{'extract_text':lambda self:'Manufacturer verified independent fact excerpt. '+ 'Vallejo Model Air is matte acrylic. '*3})()]
   fake.PdfReader=FakeReader
   with patch.dict(sys.modules,{'pypdf':fake}):
    out=_extract_approved_pdf_text(b'%PDF-1.6 valid manufacturer')
    self.assertIn('Manufacturer verified independent fact excerpt.',out)
   with self.assertRaisesRegex(CaptureBlocked,'SOURCE_PDF_EXTRACTION_FAILED'):
    _extract_approved_pdf_text(b'%PDF-1.6 genuine but tool missing')



class OriginalDSPIAEBrowserEvidenceTests(unittest.TestCase):
 def test_original_dspiae_render_verified_owner_only_positive(self):
  from kmulti_primary_source_capture import _render_original_dspiae_article
  from unittest.mock import patch,Mock
  url='https://dspiae.com/newsinfo/1073364.html'
  html='<html><main><h1>Official DSPIAE article</h1><p>'+('压缩空气仅通过独立气道传输，杜绝漆料污染笔身。'*5)+'</p></main></html>'
  with patch('kmulti_primary_source_capture.shutil.which',return_value='/usr/bin/google-chrome'):
   with patch('kmulti_primary_source_capture.subprocess.run',return_value=Mock(returncode=0,stdout=html.encode())) as run:
    x=_render_original_dspiae_article({'url':url},'hobby_depot',None)
    self.assertIn('压缩空气仅通过独立气道传输',x)
    self.assertEqual(run.call_count,1)
    self.assertEqual(run.call_args.args[0][-1],url)
 def test_original_dspiae_browser_not_general_qa_bypass(self):
  from kmulti_primary_source_capture import _render_original_dspiae_article
  from unittest.mock import patch,Mock
  good={'url':'https://dspiae.com/newsinfo/1073364.html'}
  for candidate,portal in (
   ({'url':'https://dspiae.com.attacker.invalid/newsinfo/1073364.html'},'hobby_depot'),
   ({'url':'https://dspiae.com/productinfo/1519037.html'},'hobby_depot'),
   (good,'hab_und_bewahr')):
   with self.assertRaisesRegex(CaptureBlocked,'SOURCE_BROWSER_RENDER_NOT_APPROVED_FOR_URL'):
    _render_original_dspiae_article(candidate,portal,None)
  with patch('kmulti_primary_source_capture.shutil.which',return_value=None):
   with self.assertRaisesRegex(CaptureBlocked,'SOURCE_ORIGINAL_BROWSER_NOT_AVAILABLE'):
    _render_original_dspiae_article(good,'hobby_depot',None)
  with patch('kmulti_primary_source_capture.shutil.which',return_value='/usr/bin/google-chrome'):
   with patch('kmulti_primary_source_capture.subprocess.run',return_value=Mock(returncode=0,stdout=b'<html>none</html>')):
    with self.assertRaisesRegex(CaptureBlocked,'SOURCE_ORIGINAL_BROWSER_TEXT_NOT_SUBSTANTIVE'):
     _render_original_dspiae_article(good,'hobby_depot',None)
