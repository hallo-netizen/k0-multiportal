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


# Product comparison: attachment tests only, no real source/QA approval.
class ProductAttachmentTests(unittest.TestCase):
    def fixture(self, with_proof=False, approved=True):
        import hashlib
        from kmulti_portal_entry import stable_sha
        p=copy.deepcopy(SOURCE)
        b=p['k0_intake'];r=p['word_press_order_receipt']
        b['items']=b['items'][1:2];b['item_count']=1
        r['items']=r['items'][1:2]
        row=b['items'][0];row['article_type']='Produktvergleich'
        r['items'][0]['metadata_binding']=copy.deepcopy(row)
        packet={'portal':'hab_und_bewahr','editorial':{'requested_article_type':'Produktvergleich',
            'target_keyword':row['target_keyword'],'handoff_allowed':approved,
            'blocking_reasons':[] if approved else ['TEST_NOT_APPROVED']},
            'products':[],'criteria':{'test_a':{},'test_b':{}},'recommendations':[]}
        for name in ('Fixture A','Fixture B'):
            url='https://example.invalid/'+name[-1];facts={}
            for k in packet['criteria']:
                f={'value':k,'source':'test'}
                if with_proof:
                    f['source_evidence']={'source_url':url,'source_kind':'SIMULATED_TEST_ONLY',
                        'statement':name+' '+k,'evidence_text':name+' simulated '+k,
                        'retrieved_original_sha256':hashlib.sha256(name.encode()).hexdigest(),
                        'source_retrieval_confirmed':True}
                facts[k]=f
            packet['products'].append({'name':name,'sources':{'test':url},'facts':facts})
        r['items'][0]['product_package']=json.dumps(packet,ensure_ascii=False)
        b['batch_sha256']=stable_sha({k:v for k,v in b.items() if k!='batch_sha256'})
        r['next_textmachine_metadata_batch']=copy.deepcopy(b)
        r['manifest_sha256']=stable_sha({k:v for k,v in r.items() if k!='manifest_sha256'})
        req={'contract':REQUEST['contract'],'source_batch_sha256':b['batch_sha256'],
             'items':[{'article_id':r['items'][0]['article_id'],'target_keyword':row['target_keyword']}]}
        return p,req,packet

    def nofetch(self,*args,**kwargs):
        self.fail('The already provided product package must not cause another fetch')

    def test_product_source_attachment_missing_original_proof(self):
        p,req,_=self.fixture()
        with self.assertRaisesRegex(ResearchBlocked,'ORIGINAL_PRODUCT_SOURCE_EVIDENCE_MISSING'):
            run(p,req,registry_path=REG,retrieve_original=self.nofetch)

    def test_product_source_attachment_held(self):
        p,req,_=self.fixture(with_proof=True,approved=False)
        with self.assertRaisesRegex(ResearchBlocked,'ORIGINAL_PRODUCT_PACKAGE_NOT_RELEASED_OR_BOUND'):
            run(p,req,registry_path=REG,retrieve_original=self.nofetch)

    def test_product_attachment_existing_author_and_final_type(self):
        import sys
        sys.path.insert(0,str(ROOT/'offline_writer_dev'))
        sys.path.insert(0,str(ROOT/'offline_writer_dev/hobby_trial'))
        from kmulti_portal_entry import verify_source,load_registry
        from kmulti_authoring_station import prepare_authoring_jobs
        from kmulti_single_release import _hab_final_rulebook_binding
        p,req,packet=self.fixture(with_proof=True)
        original=copy.deepcopy(p)
        route=verify_source(p,load_registry(REG))
        self.assertEqual(route['items'][0]['article_type_id'],'HAB_PRODUKTVERGLEICH')
        self.assertFalse(route['portal_rulebooks_loaded'])
        receipt=run(p,req,registry_path=REG,retrieve_original=self.nofetch)
        self.assertEqual(receipt['items'][0]['product_package'],packet)
        self.assertEqual(receipt['total_claims'],4)
        jobs=prepare_authoring_jobs(p['k0_intake'],research_documents_by_slot=receipt,verified_current_route=route)
        self.assertEqual(jobs['jobs'][0]['product_package'],packet)
        self.assertEqual(jobs['jobs'][0]['source_fact_rows'],receipt['items'][0]['fact_rows'])
        self.assertFalse(jobs['writer_can_run']);self.assertFalse(jobs['publish_allowed'])
        book=jobs['jobs'][0]['rulebook']
        bundle={'contract':'KMULTI_HAB_APPROVED_RULEBOOK_BUNDLE_V1','portal_id':'hab_und_bewahr',
            'status':'KMULTI_HAB_RULEBOOKS_APPROVED_AND_VERIFIED','books':{'HAB_PRODUKTVERGLEICH':book}}
        # Only the existing final type binding, NOT a real QA or WordPress release.
        batch,details,catalogs=_hab_final_rulebook_binding(p,bundle)
        self.assertEqual(batch,p['k0_intake']);self.assertEqual(details,p['word_press_order_receipt'])
        self.assertEqual(len(catalogs[0]['rules']),117)
        self.assertEqual(p,original)


# One bounded real product-knowledge evidence collection on this PRIVATE test branch.
# This is a test-data acquisition only. No producer decision, no QA/release or WP operation.
class ProductKnowledgeOriginalEvidence(unittest.TestCase):
    def test_collect_missing_product_originals_once(self):
        from concurrent.futures import ThreadPoolExecutor
        from hashlib import sha256
        from urllib.parse import urldefrag
        from kmulti_primary_source_capture import _retrieve_once
        # These are the existing manufacturer-owned product sources already bound
        # in the saved product facts. Do not expand or modify K-Multi publisher policy.
        # Each entry: model, criterion, exact original source, short required excerpts.
        ei='https://www.eielectronics.de/produkte/ei650'
        ab='https://www.abus.com/de/Privat/Brandschutz-Gefahrenmelder/Brandschutz/Rauchwarnmelder/Rauchmelder/RWM150'
        abm='https://c1.abus.com/akg-pim-assets-01/WEB%20PDF%20Dateien/Bedienungsanleitungen/Haussicherheit/Warnmelder/RWM150_Smoke_alarm_device_Manual_V4.pdf#page=3'
        he='https://www.hekatron-brandschutz.de/produkte/rauchmelder/produkte/genius-plus'
        hec='https://www.hekatron-brandschutz.de/fileadmin/hekatron_elo/eloid/Katalog_CO-_und_Rauchwarnmelder_2026__7050795-0126_.pdf#page=23'
        tp='https://www.tp-link.com/de/smart-home/smart-sensor/tapo-t300/'
        aq='https://www.aqara.com/de/product/water-sensor/'
        facts=[
          ('ei650_standard','battery',ei,['Fest eingebaute Markenbatterie','mind. 10 Jahre']),
          ('ei650_standard','night_status_led',ei,['Ohne LED-Blinken']),
          ('ei650_standard','height_mm',ei,['Tiefe 50 mm']),
          ('ei650_standard','standard',ei,['EN 14604:2005 / AC:2008','Q-Label']),
          ('abus_rwm150','battery',ab,['Festverbaute 3 Volt Lithiumbatterie, bis zu 10 Jahre Lebensdauer']),
          ('abus_rwm150','height_mm',ab,['Höhe 36 mm']),
          ('abus_rwm150','standard',ab,['DIN EN 14604 und Richtlinie VdS 3131']),
          ('abus_rwm150','night_status_led',abm,['LED blinkt ca. alle 6 Minuten']),
          ('hekatron_genius_plus_edition','app_readout',he,['Auswertungsmöglichkeiten dank der Home Safety App']),
          ('hekatron_genius_plus_edition','battery',hec,['fest eingebaute Lithiumbatterien','typisch 10 Jahre']),
          ('hekatron_genius_plus_edition','night_status_led',hec,['kein nächtliches LED-Blinken','21–7 Uhr MEZ']),
          ('hekatron_genius_plus_edition','height_mm',hec,['48 mm','104 mm']),
          ('hekatron_genius_plus_edition','standard',hec,['DIN EN 14604/G 215026','VdS/Q-Label']),
          ('tapo_t300','alarm_location',tp,['seinem 90 dB lauten Alarm']),
          ('tapo_t300','protection',tp,['nach IP67 wasser- und staubdicht']),
          ('tapo_t300','app_hub',tp,['Tapo H100 oder Tapo H200 Hub verwendet werden']),
          ('tapo_t300','battery',tp,['bis zu 1,5 Jahre','mehr als 2 Jahre']),
          ('aqara_water_family','alarm_location',aq,['Löst Aqara Hub-Alarm']),
          ('aqara_water_family','protection',aq,['Staub- und Wasserschutzklasse IP67']),
          ('aqara_water_family','app_hub',aq,['Ein Aqara-Hub ist erforderlich']),
          ('aqara_water_family','battery',aq,['bei normaler Nutzung über 2 Jahre']),
        ]
        urls=list(dict.fromkeys(x[2] for x in facts))
        self.assertEqual(len(facts),21)
        self.assertEqual(len(urls),7)
        def collect(url):
            try:
                # The product knowledge owner selected these exact original URLs.
                # Reuse the existing bounded network/extraction function, not an
                # artificial capture callback. This is not a K-Multi source-policy PASS.
                content=_retrieve_once({'url':urldefrag(url)[0]},'hab_und_bewahr','OWN_PRODUCT_SPECIFICATION')
                return url,{'retrieved':True,'text_sha256':sha256(content.encode('utf-8')).hexdigest(),
                            'text':content}
            except Exception as exc:
                return url,{'retrieved':False,'reason':str(exc)}
        with ThreadPoolExecutor(max_workers=3) as executor:
            captured=dict(executor.map(collect,urls))
        result=[]
        for model,criterion,url,quotes in facts:
            row={'model_id':model,'criterion':criterion,'source_url':url,
                 'source_owner':'PRODUCT_KNOWLEDGE','source_retrieval_confirmed':False}
            record=captured[url]
            if record['retrieved']:
                normalized=' '.join(record['text'].split())
                matches=[]
                for quote in quotes:
                    pos=normalized.casefold().find(quote.casefold())
                    if pos>=0:
                        matches.append(normalized[pos:pos+len(quote)])
                row.update({'original_text_sha256':record['text_sha256'],
                            'matched_excerpts':matches,'required_excerpt_count':len(quotes)})
                if len(matches)==len(quotes):
                    row.update({'source_retrieval_confirmed':True,'status':'ORIGINAL_EXCERPTS_MATCHED_PRODUCT_OWNER_REVIEW_OPEN'})
                else:row['status']='REQUIRED_EXCERPT_MISSING'
            else:row.update({'status':'ORIGINAL_NOT_RETRIEVED','reason':record['reason']})
            result.append(row)
        evidence={'contract':'PRODUCT_KNOWLEDGE_REAL_CAPTURE_NOT_RELEASED',
            'requested_sources':len(urls),'retrieved_sources':sum(r['retrieved'] for r in captured.values()),
            'matched_fact_rows':sum(r['source_retrieval_confirmed'] for r in result),
            'fact_rows':result,'handoff_allowed':False,'publish_allowed':False}
        # Only the small exact excerpts and actual text fingerprints; no whole
        # manufacturer page retained. Existing private source snapshot archives this.
        out=Path(__file__).parent/'PRODUCT_KNOWLEDGE_REAL_CAPTURE_NOT_RELEASED.json'
        out.write_text(json.dumps(evidence,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        print('PRODUCT_KNOWLEDGE_REAL_CAPTURE '+json.dumps({k:v for k,v in evidence.items() if k!='fact_rows'},ensure_ascii=False))
        self.assertEqual(len(evidence['fact_rows']),21)
        self.assertFalse(evidence['handoff_allowed'])

if __name__=='__main__':unittest.main()
