"""Regression for the original link owner, not a second production checker.
The historical recorded LT fields are reused only as a regression fixture.
No WordPress write, real article release, new source or new LT approval.
"""
import copy
import hashlib
import json
from pathlib import Path
import re
import sys
import unittest

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'offline_writer_dev/hobby_trial'))
import kmulti_hobby_bridge as k

BATCH='d4aa08dcd21f2b9fb387de8ed6c4aff8ba919ef6ce6d064baf176b82bdbcf23c'
ARTICLE='article:6b334a6ca7e278660b8b3615'
def load(path):
    return json.loads((ROOT/path).read_text(encoding='utf-8'))
def rule(item,key):
    return next(x for x in item['rules']['results'] if x['rule_id']==key)

class OriginalLinkOwnerRegression(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.package=load('kmulti_inbox/20261202-hobbydepot-user-original-6-airbrush-100131.json')
        cls.draft=load('kmulti_author_drafts/'+BATCH+'.json')
        cls.source=load('kmulti_source_semantic_reviews/'+BATCH+'.json')
        cls.before=load('kmulti_qa_evidence/'+BATCH+'.json')
        cls.book=load('kmulti_approved_rulebooks/'+BATCH+'.json')
        cls.catalog=load('offline_rules/shared/RULE_CATALOG.json')
        cls.idx=next(i for i,a in enumerate(cls.draft['articles']) if a['article_id']==ARTICLE)
        cls.lt={'status':'PASS','engine':'LanguageTool 6.8',
                'jar_sha256':cls.before['items'][0]['language']['jar_sha256'],
                'items':[dict(a['language'],article_id=a['article_id'])
                         for a in cls.before['items']]}
        cls.after=k.run_existing_hobby_quality_owner(cls.package,cls.draft,
            cls.catalog,cls.book,cls.source,cls.lt)
    def test_exact_published_incident_fails_same_original_rule(self):
        old=self.before['items'][self.idx];new=self.after['items'][self.idx]
        text=self.draft['articles'][self.idx]['html']
        self.assertIn('Eine Übersicht bietet <a ',text)
        self.assertEqual(hashlib.sha256(text.encode()).hexdigest(),old['html_sha256'])
        self.assertEqual(new['html_sha256'],old['html_sha256'])
        self.assertEqual(rule(old,'links.bound_pairs_exact')['status'],'PASS')
        self.assertEqual(rule(new,'links.bound_pairs_exact')['status'],'FAIL')
        pairs=rule(new,'links.bound_pairs_exact')['evidence']['actual_link_text_pairs']
        self.assertEqual([(x['actual_link_text'],x['expected_wordpress_category_name'])
                          for x in pairs],[
             ('den passenden Themenbereich','Anschaffung Airbrush'),
             ('Airbrush-Grundlagen','Einstieg Airbrush'),
             ('Airbrush-Farben und Medien','Farben Airbrush')])
        self.assertEqual(rule(old,'links.section_placement')['status'],'PASS')
        self.assertEqual(rule(new,'links.section_placement')['status'],'FAIL')
        self.assertEqual(rule(new,'links.registry_active')['status'],'PASS')
        self.assertFalse(self.after['all_107_pre_wordpress_hard_pass'])
        self.assertFalse(self.after['wordpress_import_created'])
        self.assertEqual(new['actual_checks_executed_here']+len(new['upstream_title_rule_ids']),old['actual_checks_executed_here'])
        self.assertEqual(len(new['rules']['results']),len(old['rules']['results']))
        print('ORIGINAL AIRBRUSH RECEIPT BEFORE PASS; CURRENT ORIGINAL QA FAILS EXACT 3 LABELS AND PLACEMENT; NO NEW RULE')
    def test_positive_and_negative_real_category_pairs(self):
        registry=self.source['items'][self.idx]['original_wp_link_registry']
        def anchor(label,href,role='parent_category'):
            return '<p>Wenn du deine Ausrüstung auswählst, findest du in der Rubrik <a href="'+href+'" data-kmulti-link-role="'+role+'">'+label+'</a> weitere konkrete Hinweise.</p>'
        url='/category/airbrush-ausruestung/'
        good=anchor('Anschaffung Airbrush',url)
        self.assertTrue(k._original_link_label_pairs(good,registry)[0]['exact'])
        for bad in ('den passenden Themenbereich','hier','Anschaffung Modellbau','Einstieg Airbrush','Anschaffung',''):
            self.assertFalse(k._original_link_label_pairs(anchor(bad,url),registry)[0]['exact'],bad)
        self.assertFalse(k._original_link_label_pairs(good,{})[0]['exact'])
        self.assertFalse(k._original_link_label_pairs(anchor('Anschaffung Airbrush','/category/airbrush-farben-medien/'),registry)[0]['exact'])
        self.assertFalse(k._original_link_label_pairs(anchor('Anschaffung Airbrush','/category/unbekannt/'),registry)[0]['exact'])
        entity_registry={'word_press_category_names':{'technik':'Techniken &amp; Gestaltung'},'word_press_category_ids':{'technik':42}}
        self.assertTrue(k._original_link_label_pairs(anchor('Techniken &amp; Gestaltung','/category/technik/'),entity_registry)[0]['exact'])
        self.assertTrue(k._original_link_label_pairs(anchor('Anschaffung  <strong>Airbrush</strong>',url),registry)[0]['exact'])
    def test_positive_corrected_context_fixture_through_same_full_quality_owner(self):
        # Test fixture only, NOT a new editorial or LanguageTool approval:
        # replace three erroneous paragraphs with natural topic-related text,
        # rebind synthetic receipt fields only within this simulation.
        d=copy.deepcopy(self.draft);s=copy.deepcopy(self.source);lt=copy.deepcopy(self.lt)
        i=self.idx;old=d['articles'][i]['html']
        new=old.replace('Eine Übersicht bietet <a ','Wenn du deine Ausrüstung zusammenstellst, findest du in der Rubrik <a ',1).replace('>den passenden Themenbereich</a>.</p>','>Anschaffung Airbrush</a> Hinweise zur Auswahl passender Geräte.</p>',1)
        new=new.replace('Weitere Übungen stehen bei <a ','Wenn du die Luftzufuhr und Farbdosierung üben möchtest, findest du unter <a ',1).replace('>Airbrush-Grundlagen</a>.</p>','>Einstieg Airbrush</a> Informationen für die ersten Versuche.</p>',1)
        new=new.replace('Ergänzende Hinweise stehen unter <a ','Wenn du die Filter auf die verwendeten Lacke abstimmen willst, helfen dir unter <a ',1).replace('>Airbrush-Farben und Medien</a>.</p>','>Farben Airbrush</a> die Hinweise zu verschiedenen Farbtypen.</p>',1)
        self.assertNotEqual(old,new)
        self.assertNotIn('den passenden Themenbereich',new)
        d['articles'][i]['html']=new
        h=hashlib.sha256(new.encode()).hexdigest()
        s['items'][i]['html_sha256']=h
        s['items'][i]['original_editorial_owner_review']['article_html_sha256']=h
        lt['items'][i]['article_html_sha256']=h
        # The existing category review is intentionally NOT re-certified.
        # We assert only the two actual link rules, never a full release.
        qa=k.run_existing_hobby_quality_owner(self.package,d,self.catalog,self.book,s,lt)
        item=qa['items'][i]
        self.assertEqual(rule(item,'links.bound_pairs_exact')['status'],'PASS')
        self.assertEqual(rule(item,'links.section_placement')['status'],'PASS')
        self.assertEqual(rule(item,'links.registry_active')['status'],'PASS')
        self.assertFalse(qa['wordpress_import_created'])
        print('POSITIVE SAME ORIGINAL LINK OWNER: corrected context / labels PASS (test fixture, no real new language or source approval)')
    def test_receipt_freshness_and_existing_repair_owner(self):
        i=self.idx
        self.assertFalse(k.original_link_text_receipt_current(self.before['items'][i]))
        self.assertTrue(k.original_link_text_receipt_current(self.after['items'][i]))
        repair=k.handoff_existing_hobby_qa_repairs(self.package,self.draft,self.after,self.catalog)
        self.assertEqual(repair['rules_executed_here'],0)
        findings=[x for g in repair['groups'] for x in g['findings'] if x['article_id']==ARTICLE]
        self.assertTrue(any(x['rule_id']=='links.bound_pairs_exact' for x in findings))
        self.assertTrue(any(x['rule_id']=='links.section_placement' for x in findings))

if __name__=='__main__': unittest.main(verbosity=2)
