import unittest
from kmulti_source_owner_policy import approved_source_url,SourceBlocked

class SourcePolicy(unittest.TestCase):
    def reject(self,url,code,portal='hobby_depot',scope=None):
        with self.assertRaises(SourceBlocked) as e:approved_source_url(url,portal,factual_claim_scope=scope)
        self.assertIn(code,str(e.exception))
    def test_hobby_federation(self):self.assertEqual(approved_source_url('https://www.dsb.de/bogensport','hobby_depot')['source_kind'],'VERIFIED_PRIMARY_ASSOCIATION_OR_CLUB_DOMAIN')
    def test_wiki_article(self):self.assertEqual(approved_source_url('https://de.wikipedia.org/wiki/Bogenschie%C3%9Fen','hobby_depot')['source_kind'],'WIKIPEDIA_ENCYCLOPEDIA_ARTICLE')
    def test_gov(self):self.assertEqual(approved_source_url('https://www.bund.de/test','hab_und_bewahr')['source_kind'],'OFFICIAL_AUTHORITY')
    def test_own_portal_banned(self):self.reject('https://hobby-depot.de/faq','SOURCE_OWN_PORTAL_FORBIDDEN')
    def test_pferde_own_banned(self):self.reject('https://www.pferde-atelier.de/ratgeber','SOURCE_OWN_PORTAL_FORBIDDEN','pferdeatelier')
    def test_random_org_banned(self):self.reject('https://something.org/wiki/Bogenschießen','SOURCE_NOT_ON_APPROVED_ORIGINAL_PUBLISHERS')
    def test_blog_banned(self):self.reject('https://pfeil-und-bogen-blog.de/post','SOURCE_NOT_ON_APPROVED_ORIGINAL_PUBLISHERS')
    def test_local_ip_banned(self):self.reject('https://127.0.0.1/','SOURCE_IP_LITERAL_FORBIDDEN')
    def test_localhost_banned(self):self.reject('https://localhost/source','SOURCE_LOCAL_HOST_FORBIDDEN')
    def test_http_banned(self):self.reject('http://dsb.de/','SOURCE_HTTPS_OR_IDENTITY_INVALID')
    def test_userinfo_banned(self):self.reject('https://user:password@dsb.de/','SOURCE_HTTPS_OR_IDENTITY_INVALID')
    def test_no_bad_wiki(self):self.reject('https://de.wikipedia.org/wiki/Benutzer:Test','WIKIPEDIA_ARTICLE_REQUIRED')
    def test_wiki_search_banned(self):self.reject('https://de.wikipedia.org/w/index.php?search=test','WIKIPEDIA_ARTICLE_REQUIRED')
    def test_club_own_event_scope(self):self.assertEqual(approved_source_url('https://bsc-heidelberg.de/parcours','hobby_depot',factual_claim_scope='OWN_FACILITY')['status'],'URL_POLICY_APPROVED_NOT_FACT_CHECKED')
    def test_club_general_law_banned(self):self.reject('https://bsc-heidelberg.de/parcours','CLUB_SITE_ONLY_FOR_OWN_FIRST_HAND_FACTS')
    def test_unknown_portal_banned(self):self.reject('https://dsb.de/','UNREGISTERED_SOURCE_PORTAL',portal='other')
    def test_punycode_not_granted(self):self.reject('https://xn--dsb-abc.de/test','SOURCE_NOT_ON_APPROVED_ORIGINAL_PUBLISHERS')
    def test_facts_not_claimed(self):
        x=approved_source_url('https://dsb.de/','hobby_depot');self.assertEqual(x['status'],'URL_POLICY_APPROVED_NOT_FACT_CHECKED')

    def test_real_hab_official_police_publisher_allowed_once(self):
        x=approved_source_url('https://www.polizei-beratung.de/themen-und-tipps/einbruch/technische-sicherheit/','hab_und_bewahr')
        self.assertEqual(x['status'],'URL_POLICY_APPROVED_NOT_FACT_CHECKED')
        self.assertEqual(x['source_kind'],'VERIFIED_OFFICIAL_GERMAN_POLICE_PUBLISHER')
    def test_police_source_not_open_for_hobby_without_owner_authority(self):
        self.reject('https://www.polizei-beratung.de/themen-und-tipps/einbruch/','SOURCE_NOT_ON_APPROVED_ORIGINAL_PUBLISHERS',portal='hobby_depot')
    def test_fake_police_similar_domain_rejected(self):
        self.reject('https://notpolizei-beratung.de/','SOURCE_NOT_ON_APPROVED_ORIGINAL_PUBLISHERS',portal='hab_und_bewahr')
    def test_other_official_police_domain_not_blindly_whitelisted(self):
        self.reject('https://polizei-info.example/','SOURCE_NOT_ON_APPROVED_ORIGINAL_PUBLISHERS',portal='hab_und_bewahr')
    def test_hab_official_police_issuer_is_not_fact_verification(self):
        x=approved_source_url('https://polizei-beratung.de/themen-und-tipps/einbruch/','hab_und_bewahr')
        self.assertNotIn('facts_checked',x)
        self.assertEqual(x['status'],'URL_POLICY_APPROVED_NOT_FACT_CHECKED')

    def test_real_hab_lda_is_official_and_not_fact_approval(self):
        result=approved_source_url('https://www.lda.bayern.de/de/thema_videoueberwachung.html','hab_und_bewahr')
        self.assertEqual(result['source_kind'],'VERIFIED_OFFICIAL_BAVARIAN_DATA_PROTECTION_AUTHORITY')
        self.assertEqual(result['status'],'URL_POLICY_APPROVED_NOT_FACT_CHECKED')
    def test_lda_not_open_to_hobby_by_hab_exception(self):
        self.reject('https://www.lda.bayern.de/de/thema_videoueberwachung.html','SOURCE_NOT_ON_APPROVED_ORIGINAL_PUBLISHERS')
    def test_fake_lda_prefix_banned(self):
        self.reject('https://notlda.bayern.de/de/thema_videoueberwachung.html','SOURCE_NOT_ON_APPROVED_ORIGINAL_PUBLISHERS','hab_und_bewahr')
    def test_unknown_lda_subdomain_banned(self):
        self.reject('https://evil.lda.bayern.de/de/thema_videoueberwachung.html','SOURCE_NOT_ON_APPROVED_ORIGINAL_PUBLISHERS','hab_und_bewahr')

if __name__=='__main__':unittest.main()
