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