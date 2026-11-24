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
from offline_writer_dev.original_engine_verified.engine.k0_wp_upload import write_runs
from offline_writer_dev.original_engine_verified.engine.wp_order_identity_receipt import Blocked as IdentityBlocked

REG=load_registry(HERE/'KMULTI_PORTAL_REGISTRY.json')
HOBBY=HERE/'fixtures/original_wordpress_hobby_3.json'
HAB=ROOT/'kmulti_inbox/20261121-hab-3-current-original-upload-1940.json'

class OneStartThreePortalProof(unittest.TestCase):
    def check_real_file(self,path,expected_portal,allow_wordpress_order_copy=True):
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
        self.assertFalse(route['legacy_k0_called'])
        self.assertFalse(handoff['legacy_k0_called'])
        self.assertFalse(research['portal_rules_loaded'])
        if allow_wordpress_order_copy:
            with tempfile.TemporaryDirectory() as directory:
                runs=write_runs(path,Path(directory)/'KMULTI_OWN_RUNS')
                self.assertEqual(len(runs),len(original['k0_intake']['items']))
                for source_row,run in zip(original['k0_intake']['items'],runs):
                    original_single=json.loads((run/'WORDPRESS_INTAKE.json').read_text())
                    original_receipt=json.loads((run/'PSERC_SOURCE_MANIFEST.json').read_text())
                    self.assertEqual(original_single['items'],[source_row])
                    self.assertEqual(original_receipt,original['word_press_order_receipt'])
                    self.assertFalse(original_single['publish_allowed'])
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
            route,handoff=self.check_real_file(path,'pferdeatelier',allow_wordpress_order_copy=False)
            # A rewritten hostname is NOT genuine WordPress provenance: the
            # original identity gate must reject it, not be weakened for tests.
            with self.assertRaisesRegex(IdentityBlocked,'WP_RECEIPT_ORDER_IDENTITY_MISMATCH'):
                write_runs(path,Path(directory)/'MUST_NOT_CREATE_RUNS')
        self.assertEqual({w['portal_rulebook_id_after_research'] for w in handoff['workers']},
                         {'PFERDEATELIER_FAQ'})
        self.assertNotIn('HOBBY_FAQ',str(handoff))

    def test_production_still_fail_closed_no_fake_qa(self):
        rule_binding=json.loads((ROOT/'offline_rules/OFFLINE_RULE_BINDINGS.json').read_text())
        self.assertIs(rule_binding['production_enabled'],False)
        self.assertIs(rule_binding['publish_allowed'],False)
        self.assertEqual(set(rule_binding['portals']),{'hab_und_bewahr','hobby_depot','pferdeatelier'})
        for portal in rule_binding['portals'].values():
            self.assertEqual(portal['article_types_approved'],[])
            self.assertIsNone(portal['wordpress_endpoint'])

if __name__=='__main__':
    unittest.main()
