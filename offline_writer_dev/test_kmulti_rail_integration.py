import sys,unittest,copy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from kmulti_common_research_entry import prepare_shared_research,document_shared_source_evidence,CommonResearchBlocked,_sha
from kmulti_shared_research_evidence import ResearchBlocked

class OneRail(unittest.TestCase):
    def setUp(self):
        self.batch={"contract":"PSERC_TEXTMACHINE_METADATA_BATCH_V2","status":"READY_FOR_TEXTMACHINE_METADATA_INTAKE","item_count":2,"publish_allowed":False,"content_or_format_payload_present":False,
            "items":[{"title":"Einbruchschutz","target_keyword":"schutz fenster","category":"tueren-und-fenster","article_type":"FAQ","plan_slot":"1"*64},
                     {"title":"Pumpen","target_keyword":"gartenpumpe","category":"pumpe","article_type":"Vergleich","plan_slot":"2"*64}]}
        self.batch['batch_sha256']=_sha(self.batch)
        self.url='https://www.example.gov/example'
        self.doc='Offizielle Angaben zu haeufigen Fragen: Dokumente erlauben die Ueberpruefung.'
        self.facts={i:[{"statement":"Die recherchierte Quelle enthaelt pruefbare Angaben.","source_url":self.url,"evidence_text":"Dokumente erlauben die Ueberpruefung."}]for i in (0,1)}

    def test_two_topics_identical_rail_no_text_rule_type_switch(self):
        saved=copy.deepcopy(self.batch)
        fetched=[]
        res=document_shared_source_evidence(self.batch,self.facts,retrieve_original=lambda url:(fetched.append(url),self.doc)[1])
        self.assertEqual(self.batch,saved)
        self.assertEqual([x['position'] for x in res['items']],[0,1])
        self.assertEqual(fetched,[self.url])
        self.assertEqual(res['status'],'SOURCE_EXCERPTS_MATCHED_OFFLINE_NO_WRITER_RELEASE')
        self.assertFalse(res['portal_text_rules_loaded'])
        self.assertFalse(res['writer_can_run'])

    def test_no_source_loader_must_block(self):
        with self.assertRaisesRegex(ResearchBlocked,'TRUSTED_SOURCE_RETRIEVAL_NOT_CONNECTED'):
            document_shared_source_evidence(self.batch,self.facts)

    def test_no_research_acceptance_on_forged_digest(self):
        self.batch['items'][0]['target_keyword']='manipuliert'
        with self.assertRaisesRegex(CommonResearchBlocked,'INTAKE_TAMPERED'):
            document_shared_source_evidence(self.batch,self.facts,retrieve_original=lambda _:self.doc)

    def test_article_type_is_not_used_for_research_policy(self):
        self.batch['items'][0]['article_type']='BERICHT_NICHT_FREIGEGEBEN'
        self.batch['batch_sha256']=_sha({k:v for k,v in self.batch.items() if k!='batch_sha256'})
        first=prepare_shared_research(self.batch)
        self.assertEqual(first['status'],'WAITING_SHARED_RESEARCH')
        self.assertEqual(first['items'][0]['input_metadata']['article_type'],'BERICHT_NICHT_FREIGEGEBEN')
        self.assertFalse(first['portal_rules_loaded'])

if __name__=='__main__':unittest.main()
