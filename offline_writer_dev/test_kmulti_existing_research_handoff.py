import copy
import unittest
from kmulti_existing_research_handoff import bind_existing_research, ResearchHandoffBlocked
from kmulti_common_research_entry import _sha, CommonResearchBlocked

SLOT='a'*64

def batch(slots=(SLOT,)):
    rows=[{'title':'Hab Thema '+str(i),'target_keyword':'sicheres wohnen '+str(i),'category':'hab-fachkategorie','article_type':'FAQ','plan_slot':s} for i,s in enumerate(slots)]
    x={'contract':'PSERC_TEXTMACHINE_METADATA_BATCH_V2','status':'READY_FOR_TEXTMACHINE_METADATA_INTAKE','item_count':len(rows),'publish_allowed':False,'content_or_format_payload_present':False,'items':rows}
    x['batch_sha256']=_sha(x)
    return x

def research(slot=SLOT):
    return {'contract':'K10_REAL_RESEARCH_V1','article_id':slot,'topic':'einbruchschutz','retrieved_at':'2026-11-20','sources':[{'source_id':'S1','title':'Beispielquelle','url':'https://example.org/'}],'claims':[{'fact_id':'F1','statement':'unverified fixture','evidence_text':'fake not checked'}],'publish_allowed':False}

class TestExistingHandoff(unittest.TestCase):
    def test_identical_input_and_output_preserved(self):
        b=batch(); r=research(); b0=copy.deepcopy(b); r0=copy.deepcopy(r)
        a=bind_existing_research(b,{SLOT:r})
        self.assertEqual(b,b0); self.assertEqual(r,r0)
        self.assertEqual(a['items'][0]['research_document'],r)
        self.assertEqual(a['items'][0]['original_five_fields'],b['items'][0])
        self.assertFalse(a['portal_text_rules_loaded']);self.assertFalse(a['writer_can_run'])
        self.assertFalse(a['new_source_quality_decision'])
    def test_research_facts_are_not_rechecked(self):
        r=research();r['claims'][0]['evidence_text']='synthetic unverified on purpose'
        a=bind_existing_research(batch(),{SLOT:r})
        self.assertEqual(a['items'][0]['research_document'],r)
        self.assertNotIn('FULLY_SUPPORTED',str(a))
    def test_wrong_plan_slot_blocked(self):
        with self.assertRaisesRegex(ResearchHandoffBlocked,'PLAN_SLOT_MISMATCH'):
            bind_existing_research(batch(),{SLOT:research('b'*64)})
    def test_missing_document_blocked(self):
        with self.assertRaisesRegex(ResearchHandoffBlocked,'RESEARCH_IDENTITY_SET_MISMATCH'):
            bind_existing_research(batch(),{})
    def test_extra_document_blocked(self):
        with self.assertRaisesRegex(ResearchHandoffBlocked,'RESEARCH_IDENTITY_SET_MISMATCH'):
            bind_existing_research(batch(),{SLOT:research(),'b'*64:research('b'*64)})
    def test_wrong_contract_blocked(self):
        r=research();r['contract']='ARBITRARY'
        with self.assertRaisesRegex(ResearchHandoffBlocked,'CONTRACT_INVALID'):
            bind_existing_research(batch(),{SLOT:r})
    def test_publish_blocked(self):
        r=research();r['publish_allowed']=True
        with self.assertRaisesRegex(ResearchHandoffBlocked,'PUBLISH_MUST_REMAIN_FALSE'):
            bind_existing_research(batch(),{SLOT:r})
    def test_duplicate_slots_blocked(self):
        with self.assertRaisesRegex(ResearchHandoffBlocked,'DUPLICATE_PLAN_SLOT'):
            bind_existing_research(batch([SLOT,SLOT]),{SLOT:research()})
    def test_original_type_unchanged_even_unknown(self):
        b=batch();b['items'][0]['article_type']='Noch_nicht_genehmigt';b['batch_sha256']=_sha({k:v for k,v in b.items() if k!='batch_sha256'})
        a=bind_existing_research(b,{SLOT:research()})
        self.assertEqual(a['items'][0]['original_five_fields']['article_type'],'Noch_nicht_genehmigt')
    def test_order_preserved_for_multi(self):
        second='b'*64
        b=batch([SLOT,second]); a=bind_existing_research(b,{second:research(second),SLOT:research()})
        self.assertEqual([x['original_five_fields']['plan_slot'] for x in a['items']],[SLOT,second])
    def test_tampered_metadata_blocked_upstream(self):
        b=batch();b['items'][0]['title']='anderer Titel'
        with self.assertRaisesRegex(CommonResearchBlocked,'INTAKE_TAMPERED'):
            bind_existing_research(b,{SLOT:research()})
    def test_claims_missing_shape_blocked_without_evaluating_claims(self):
        r=research();r.pop('claims')
        with self.assertRaisesRegex(ResearchHandoffBlocked,'SHAPE_INVALID'):
            bind_existing_research(batch(),{SLOT:r})
    def test_no_fake_owner_receipt(self):
        a=bind_existing_research(batch(),{SLOT:research()})
        self.assertEqual(a['status'],'EXISTING_RESEARCH_BOUND_NEEDS_UPSTREAM_QA_AUTHORITY')
        self.assertFalse(a['writer_can_run'])

if __name__=='__main__':unittest.main()
