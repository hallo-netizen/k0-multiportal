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

    def test_official_product_publishers_are_portal_neutral(self):
        for portal in ('hab_und_bewahr','hobby_depot','pferdeatelier'):
            for url in ('https://support.apple.com/de-de/guide/iphone/test',
                        'https://www.gira.de/produkte/tuersprechanlagen',
                        'https://help.axis.com/en-us/axis-m1135',
                        'https://www.tcsag.de/de/rechtliches/impressum/',
                        'https://www.bosch-smarthome.com/de/de/produkte/kameras/',
                        'https://keytronik.com/de/produkte/onyx',
                        'https://finexhome.com/de/products/test',
                        'https://edelstahl-tuerklingel.de/video-tuersprechanlagen',
                        'https://metzlergmbh.ch/test'):
                with self.subTest(portal=portal,url=url):
                    result=approved_source_url(url,portal)
                    self.assertEqual(result['source_kind'],'VERIFIED_OFFICIAL_PRODUCT_PUBLISHER')
                    self.assertEqual(result['status'],'URL_POLICY_APPROVED_NOT_FACT_CHECKED')
                    self.assertNotIn('facts_checked',result)

    def test_manufacturer_explicit_own_product_scope_allowed(self):
        result=approved_source_url('https://help.axis.com/en-us/axis-m1135',
                                   'hab_und_bewahr',factual_claim_scope='OWN_PRODUCT')
        self.assertEqual(result['source_kind'],'VERIFIED_OFFICIAL_PRODUCT_PUBLISHER')

    def test_manufacturer_cannot_be_authority_for_law_or_comparison(self):
        for scope in ('LAW','GENERAL_SAFETY','COMPARATIVE_SUPERIORITY'):
            self.reject('https://www.gira.de/produkte/test',
                        'MANUFACTURER_SOURCE_ONLY_FOR_OWN_PRODUCT_FACTS',
                        portal='hab_und_bewahr',scope=scope)

    def test_manufacturer_impersonation_and_community_are_rejected(self):
        for url in ('https://gira.de.evil.example/test','https://fakegira.de/test',
                    'https://community.bosch-smarthome.com/test',
                    'https://unknown.gira.de/test','https://amazon.de/test',
                    'https://unverified-manufacturer.example/test'):
            self.reject(url,'SOURCE_NOT_ON_APPROVED_ORIGINAL_PUBLISHERS',
                        portal='hab_und_bewahr')

    def test_manufacturer_https_and_credentials_guards_unchanged(self):
        for url in ('http://www.gira.de/test','https://user:pw@help.axis.com/test'):
            self.reject(url,'SOURCE_HTTPS_OR_IDENTITY_INVALID',
                        portal='hab_und_bewahr')


    def test_reviewed_test_publishers_both_portals(self):
        for portal in ('hab_und_bewahr','hobby_depot'):
            for url in ('https://www.test.de/Smarte-Tuerklingeln-im-Test-Guck-mal-wer-da-klingelt-6334627-0/',
                        'https://www.computerbild.de/bestenlisten/Tuerklingel-mit-Kamera-Test-26478139.html',
                        'https://www.faz.net/kaufkompass/test/die-beste-video-tuerklingel/'):
                with self.subTest(portal=portal,url=url):
                    x=approved_source_url(url,portal,factual_claim_scope='OWN_TEST')
                    self.assertEqual(x['source_kind'],'VERIFIED_REVIEWED_TEST_PUBLISHER')
                    self.assertEqual(x['status'],'URL_POLICY_APPROVED_NOT_FACT_CHECKED')
                    self.assertNotIn('facts_checked',x)
    def test_reviewed_publisher_does_not_whitelist_arbitrary_article(self):
        for portal in ('hab_und_bewahr','hobby_depot'):
            self.reject('https://www.test.de/unknown-test/','SOURCE_OWNER_REVIEW_REQUIRED',portal)
            self.reject('https://www.test.de.evil.example/Smarte-Tuerklingeln-im-Test-Guck-mal-wer-da-klingelt-6334627-0/','SOURCE_OWNER_REVIEW_REQUIRED',portal)
            self.reject('https://www.test.de/Smarte-Tuerklingeln-im-Test-Guck-mal-wer-da-klingelt-6334627-0/','SOURCE_OWNER_REVIEW_SCOPE_MISMATCH',portal,'LAW')
    def test_new_publisher_with_documented_review_not_fixed_host_list(self):
        from unittest.mock import patch
        from pathlib import Path
        import tempfile,json
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/'review.json'
            record={'publisher':'Fixture University','hosts':['science.example'],
              'decision':'ADMITTED','source_type':'SCIENCE','scopes':['OWN_RESEARCH'],
              'criteria':{k:{'finding':'Documented fixture observation for unit testing only.',
                             'evidence_url':'https://science.example/evidence'} for k in
                             ('origin','competence','traceability')}}
            f.write_text(json.dumps({'contract':'KMULTI_SHARED_SOURCE_OWNER_REVIEW_V1','decisions':[record]}))
            with patch('kmulti_source_owner_policy.SOURCE_REVIEW_REGISTRY',f):
                for portal in ('hab_und_bewahr','hobby_depot'):
                    self.assertEqual(approved_source_url('https://science.example/paper',portal,
                        factual_claim_scope='OWN_RESEARCH')['source_kind'],'VERIFIED_REVIEWED_SCIENCE')
                del record['criteria']['competence']
                f.write_text(json.dumps({'contract':'KMULTI_SHARED_SOURCE_OWNER_REVIEW_V1','decisions':[record]}))
                self.reject('https://science.example/paper','SOURCE_OWNER_REVIEW_EVIDENCE_INCOMPLETE')


    def test_real_hobby_original_manufacturer_and_documentation_host_identity(self):
        for url in (
            'https://neonail.de/manikure-pedikure/nail-art/airbrush/5609-baby-boomer-airbrush-5g-white.html',
            'https://help.procreate.com/procreate/handbook/brushes/brush-library',
            'https://acrylicosvallejo.com/wp-content/uploads/2019/02/model-air-vallejo-CC071-Rev20.pdf',
            'https://dspiae.com/productinfo/1519037.html'):
            with self.subTest(url=url):
                result=approved_source_url(url,'hobby_depot',factual_claim_scope='OWN_DOCUMENTATION')
                self.assertEqual(result['status'],'URL_POLICY_APPROVED_NOT_FACT_CHECKED')
                self.assertEqual(result['source_kind'],'VERIFIED_OFFICIAL_PRODUCT_PUBLISHER')
                self.assertNotIn('facts_checked',result)

    def test_dealer_sources_are_not_silently_trusted_as_first_party(self):
        for url in (
            'https://www.createx.de/en_GB/shop?category=77',
            'https://www.eltallerdelmodelista.com/en/tools-for-model-building/airbrush/airbruschs/60981-wash-free-airbrush-dspiae-pt-ab.html',
            'https://neonail.de.attacker.invalid/fake',
            'https://www.help.procreate.com/fake',
            'https://shop.dspiae.com/fake'):
            with self.subTest(url=url):
                self.reject(url,'SOURCE_NOT_ON_APPROVED_ORIGINAL_PUBLISHERS')

    def test_hobby_original_manufacturers_not_a_general_safety_authority(self):
        for url in ('https://neonail.de/','https://dspiae.com/','https://help.procreate.com/'):
            self.reject(url,'MANUFACTURER_SOURCE_ONLY_FOR_OWN_PRODUCT_FACTS',
                        portal='hobby_depot',scope='GENERAL_SAFETY')

if __name__=='__main__':unittest.main()
