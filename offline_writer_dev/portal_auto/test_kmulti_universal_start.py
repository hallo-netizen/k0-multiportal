"""Test the ONE original K-Multi start on three portals; no article production.

Hobby and Hab use frozen genuine uploads. Pferdeatelier uses an explicitly
SYNTHETIC host-only switch of the genuine Hobby fixture for routing safety.
Never count that synthetic file as a real Pferdeatelier WordPress user upload.
"""
from __future__ import annotations
import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT))
sys.path.insert(0,str(ROOT/'offline_writer_dev'))
from offline_writer_dev.portal_auto.kmulti_portal_entry import (
    verify_source,load_registry,build_worker_handoff,stable_sha)
from offline_writer_dev.kmulti_common_research_entry import prepare_shared_research

REG=load_registry(HERE/'KMULTI_PORTAL_REGISTRY.json')
HOBBY=HERE/'fixtures/original_wordpress_hobby_3.json'
HAB=ROOT/'kmulti_inbox/20261121-hab-3-current-original-upload-1940.json'

class OneStartThreePortalProof(unittest.TestCase):
    def check_real_file(self,path,expected_portal):
        before=path.read_bytes()
        original=json.loads(before.decode('utf-8'))
        route=verify_source(original,REG)
        handoff=build_worker_handoff(route)
        research=prepare_shared_research(original['k0_intake'])
        self.assertEqual(route['portal_id'],expected_portal)
        self.assertEqual(handoff['portal_id'],expected_portal)
        self.assertEqual(len(handoff['workers']),len(original['k0_intake']['items']))
        self.assertEqual([w['original_five_fields'] for w in handoff['workers']],
                         original['k0_intake']['items'])
        self.assertEqual([i['input_metadata'] for i in research['items']],
                         original['k0_intake']['items'])
        self.assertEqual(research['source_batch_sha256'],route['source_batch_sha256'])
        self.assertEqual(research['status'],'WAITING_SHARED_RESEARCH')
        self.assertFalse(route['writer_allowed'])
        self.assertFalse(handoff['writer_allowed'])
        self.assertFalse(research['writer_can_run'])
        self.assertFalse(research['portal_rules_loaded'])
        # K-Multi must use its OWN already verified routing and original input.
        # No K0 copy, no K0-powered WordPress run folder and no second router.
        self.assertEqual(route['source_batch_sha256'],original['k0_intake']['batch_sha256'])
        self.assertEqual(route['source_receipt_manifest_sha256'],
                         original['word_press_order_receipt']['manifest_sha256'])
        self.assertEqual([item['article_id'] for item in route['items']],
                         [item['article_id'] for item in
                          original['word_press_order_receipt']['items']])
        self.assertEqual(path.read_bytes(),before)
        return route, handoff

    def test_actual_hobby_wordpress_file_uses_one_start(self):
        route,handoff=self.check_real_file(HOBBY,'hobby_depot')
        self.assertEqual({w['portal_rulebook_id_after_research'] for w in handoff['workers']},
                         {'HOBBY_FAQ'})

    def test_actual_hab_wordpress_file_uses_identical_start(self):
        route,handoff=self.check_real_file(HAB,'hab_und_bewahr')
        self.assertEqual({w['portal_rulebook_id_after_research'] for w in handoff['workers']},
                         {'HAB_RATGEBER','HAB_VERGLEICH'})

    def test_synthetic_pferdeatelier_host_switch_routes_without_hobby_rules(self):
        p=copy.deepcopy(json.loads(HOBBY.read_text(encoding='utf-8')))
        r=p['word_press_order_receipt']
        r['site_host']='pferde-atelier.de'
        r['manifest_sha256']=stable_sha({k:v for k,v in r.items() if k!='manifest_sha256'})
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'SYNTHETIC_ROUTER_TEST_ONLY_NOT_USER_UPLOAD.json'
            path.write_text(json.dumps(p,ensure_ascii=False),encoding='utf-8')
            route,handoff=self.check_real_file(path,'pferdeatelier')
            # A host-rewritten fixture is ONLY a router test; unsigned fields
            # cannot prove the WordPress issuer. No writer/release is allowed.
            self.assertEqual(route['source_authentication_note'],
                             'SOURCE_HAS_UNKEYED_CHECKSUM_ONLY_NOT_ISSUER_SIGNATURE')
            self.assertFalse(route['writer_allowed'])
            self.assertFalse(route['publish_allowed'])
        self.assertEqual({w['portal_rulebook_id_after_research'] for w in handoff['workers']},
                         {'PFERDEATELIER_FAQ'})
        self.assertNotIn('HOBBY_FAQ',str(handoff))

    def test_production_still_fail_closed_no_fake_qa(self):
        rule_binding=json.loads((ROOT/'offline_rules/OFFLINE_RULE_BINDINGS.json').read_text())
        self.assertIs(rule_binding['production_enabled'],True)
        self.assertEqual(rule_binding['mode'],'LIVE_HOBBY_WORDPRESS_DRAFT_ONLY')
        self.assertIs(rule_binding['publish_allowed'],False)
        self.assertEqual(set(rule_binding['portals']),{'hab_und_bewahr','hobby_depot','pferdeatelier'})
        for name,portal in rule_binding['portals'].items():
            if name=='hobby_depot':
                self.assertEqual(set(portal['article_types_approved']),{'FAQ','Beratung','Pflege','Anleitung','Vergleich'})
                self.assertEqual(portal['state'],'LIVE_DRAFT_ENABLED')
            else:
                self.assertEqual(portal['article_types_approved'],[])
            self.assertIsNone(portal['wordpress_endpoint'])

if __name__=='__main__':
    unittest.main()
