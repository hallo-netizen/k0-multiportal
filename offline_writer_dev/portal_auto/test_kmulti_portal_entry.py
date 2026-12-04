import copy
import json
import unittest
from pathlib import Path
from kmulti_portal_entry import (verify_source,load_registry,stable_sha,EntryBlocked,build_worker_handoff,
    UPSTREAM_TITLE_RULE_IDS,original_title_handoff_results)
ROOT=Path(__file__).parent
BASE=json.loads((ROOT/'fixtures/original_wordpress_hobby_3.json').read_text())
REG=load_registry(ROOT/'KMULTI_PORTAL_REGISTRY.json')

def resign(p):
  b=p['k0_intake']; b['batch_sha256']=stable_sha({k:v for k,v in b.items() if k!='batch_sha256'})
  r=p['word_press_order_receipt'];r['next_textmachine_metadata_batch']=copy.deepcopy(b)
  r['manifest_sha256']=stable_sha({k:v for k,v in r.items() if k!='manifest_sha256'})

class TestAutoPortal(unittest.TestCase):
  def blocked(self,p,code):
    with self.assertRaises(EntryBlocked) as ctx: verify_source(p,REG)
    self.assertIn(code,str(ctx.exception))
  def test_worker_receipts_are_complete_and_do_not_preselect_rules(self):
    result=build_worker_handoff(verify_source(BASE,REG))
    self.assertEqual(result['portal_id'],'hobby_depot')
    self.assertEqual(result['item_count'],3)
    self.assertEqual(len(result['workers']),3)
    self.assertEqual([x['portal_rulebook_id_after_research'] for x in result['workers']],['HOBBY_FAQ']*3)
    self.assertTrue(all(not x['rulebook_load_allowed'] for x in result['workers']))
    self.assertTrue(all(x['portal_id']=='hobby_depot' for x in result['workers']))

  def test_no_worker_release_from_fake_proof(self):
    a=verify_source(BASE,REG)
    a['status']='RESEARCH_COMPLETE_BY_USER'
    self.blocked_handoff(a,'UNVERIFIED_AUTO_PORTAL_ROUTING')

  def blocked_handoff(self,value,code):
    with self.assertRaises(EntryBlocked) as ctx:build_worker_handoff(value)
    self.assertIn(code,str(ctx.exception))

  def test_real_hobby_batch(self):
    b=verify_source(BASE,REG);self.assertEqual(b['portal_id'],'hobby_depot');self.assertEqual(len(b['items']),3)
    self.assertTrue(all(x['article_type_id']=='HOBBY_FAQ' for x in b['items']))
    self.assertTrue(all(x['portal_id']=='hobby_depot' for x in b['items']))
    self.assertFalse(b['portal_rulebooks_loaded']);self.assertFalse(b['writer_allowed'])
    self.assertFalse(b['article_type_decided_again'])
  def test_domains_are_distinct(self):
    for host,portal,kind in [('www.hobby-depot.de','hobby_depot','HOBBY_FAQ'),('pferde-atelier.de','pferdeatelier','PFERDEATELIER_FAQ'),('www.hab-und-bewahr.de','hab_und_bewahr','HAB_FAQ')]:
      p=copy.deepcopy(BASE);p['word_press_order_receipt']['site_host']=host;resign(p)
      b=verify_source(p,REG);self.assertEqual((b['portal_id'],b['items'][0]['article_type_id']),(portal,kind))
  def test_fake_site(self):
    p=copy.deepcopy(BASE);p['word_press_order_receipt']['site_host']='attacker.hobby-depot.de';resign(p);self.blocked(p,'PORTAL_FROM_FILE_NOT_UNIQUE_OR_NOT_REGISTERED')
  def test_no_receipt(self):
    p=copy.deepcopy(BASE);p['word_press_order_receipt']=None;self.blocked(p,'WP_RECEIPT_SCHEMA_INVALID')
  def test_add_portal_field(self):
    p=copy.deepcopy(BASE);p['portal']='pferdeatelier';self.blocked(p,'ENVELOPE_EXACT_FIELDS_REQUIRED')
  def test_batch_change(self):
    p=copy.deepcopy(BASE);p['k0_intake']['items'][0]['title']='Hacked';self.blocked(p,'BATCH_INTEGRITY_FAILED')
  def test_receipt_changes(self):
    p=copy.deepcopy(BASE);p['word_press_order_receipt']['site_host']='www.hab-und-bewahr.de';self.blocked(p,'WP_RECEIPT_MANIFEST_INTEGRITY_FAILED')
  def test_item_metadata_mismatch_even_both_checksums_correct(self):
    p=copy.deepcopy(BASE);p['k0_intake']['items'][0]['title']='Hacked';resign(p);self.blocked(p,'WP_ITEM_BINDING_MISMATCH')
  def test_slot_forgery(self):
    p=copy.deepcopy(BASE);p['k0_intake']['items'][0]['plan_slot']='a'*64;p['word_press_order_receipt']['items'][0]['metadata_binding']['plan_slot']='a'*64;resign(p);self.blocked(p,'CANONICAL_ID_SLOT_MISMATCH')
  def test_swapped_receipt_items(self):
    p=copy.deepcopy(BASE);p['word_press_order_receipt']['items'][0],p['word_press_order_receipt']['items'][1]=p['word_press_order_receipt']['items'][1],p['word_press_order_receipt']['items'][0];resign(p);self.blocked(p,'WP_ITEM_BINDING_MISMATCH')
  def test_unknown_type(self):
    p=copy.deepcopy(BASE);p['k0_intake']['items'][0]['article_type']='News';p['word_press_order_receipt']['items'][0]['metadata_binding']['article_type']='News';resign(p);self.blocked(p,'PORTAL_OWN_ARTICLE_TYPE_NOT_BOUND')
  def test_duplicate_id(self):
    p=copy.deepcopy(BASE);p['word_press_order_receipt']['items'][1]['article_id']=p['word_press_order_receipt']['items'][0]['article_id'];resign(p);self.blocked(p,'CANONICAL_ID_SLOT_MISMATCH')
  def test_poison_host(self):
    p=copy.deepcopy(BASE);p['word_press_order_receipt']['site_host']='WWW.HOBBY-DEPOT.DE';resign(p);self.blocked(p,'SITE_HOST_INVALID')
  def test_publish_forbidden(self):
    p=copy.deepcopy(BASE);p['publish_allowed']=True;self.blocked(p,'ENVELOPE_CONTRACT_OR_PUBLISH_BLOCKED')
  def test_registry_host_collision(self):
    r=json.loads((ROOT/'KMULTI_PORTAL_REGISTRY.json').read_text());r['portals'][1]['site_hosts'].append('www.hobby-depot.de')
    p=ROOT/'test-bad-registry.json';p.write_text(json.dumps(r))
    try:
      with self.assertRaises(EntryBlocked) as ctx:load_registry(p)
      self.assertIn('PORTAL_HOST_REGISTRY_NOT_UNIQUE',str(ctx.exception))
    finally:p.unlink()
  def test_stale_filename_not_authority(self):
    a=verify_source(BASE,REG)
    self.assertNotIn('filename',json.dumps(a).lower())
  def test_unknown_host_not_assigned_by_category(self):
    p=copy.deepcopy(BASE);p['word_press_order_receipt']['site_host']='unknown.example';resign(p);self.blocked(p,'PORTAL_FROM_FILE_NOT_UNIQUE_OR_NOT_REGISTERED')
  def test_all_five_wp_fields_preserved(self):
    a=verify_source(BASE,REG)
    for i,x in enumerate(a['items']):self.assertEqual(x['original_five_fields'],BASE['k0_intake']['items'][i])
  def test_unkeyed_checksum_does_not_claim_signature(self):
    self.assertIn('NOT_ISSUER_SIGNATURE',verify_source(BASE,REG)['source_authentication_note'])
  def test_one_result_same_file_idempotent(self):
    self.assertEqual(verify_source(BASE,REG),verify_source(copy.deepcopy(BASE),REG))

  def test_shared_title_scope_does_not_depend_on_portal_or_article_type(self):
    # Real original metadata through existing verified ingress; use a test-only
    # prospective catalog to prove the same scope applies to any registered or
    # future portal. No content/LanguageTool/source approval asserted.
    catalog=[{'id':i} for i in sorted(UPSTREAM_TITLE_RULE_IDS)]+[
        {'id':'facts.trace_binding'},{'id':'lt68.language_zero_unresolved'}]
    for host in ('www.hobby-depot.de','www.hab-und-bewahr.de','pferde-atelier.de'):
      p=copy.deepcopy(BASE)
      p['word_press_order_receipt']['site_host']=host
      resign(p)
      verify_source(p,REG)
      receipt=p['word_press_order_receipt']
      for issuer in receipt['items']:
        scope=original_title_handoff_results(catalog,receipt,issuer)
        self.assertEqual(set(scope),UPSTREAM_TITLE_RULE_IDS)
        self.assertTrue(all(v[0]=='NOT_APPLICABLE' and
            v[1]['decision_owner']=='MINI_TITLE' and
            v[1]['semantic_rechecked_here'] is False for v in scope.values()))
        self.assertEqual(original_title_handoff_results(catalog[-2:],receipt,issuer),{})
        changed=copy.deepcopy(issuer);changed['metadata_binding']['title']+=' changed'
        self.assertNotEqual(scope,original_title_handoff_results(catalog,receipt,changed))
        changed=copy.deepcopy(receipt);changed['manifest_sha256']='bad'
        self.assertNotEqual(scope,original_title_handoff_results(catalog,changed,issuer))

  def test_all_five_real_hab_catalogs_already_omit_mini_title_rules(self):
    directory=ROOT.parents[1]/'offline_rules'/'portal_bindings'/'hab_und_bewahr'/'rulebooks'
    books=sorted(directory.glob('*.json'))
    self.assertEqual(len(books),5)
    receipt=BASE['word_press_order_receipt']
    for path in books:
      rules=json.loads(path.read_text(encoding='utf-8'))[
          'grundregeln_original_unveraendert']['regelkatalog_vollkopie']['rules']
      self.assertEqual(len(rules),117)
      self.assertEqual(original_title_handoff_results(rules,receipt,receipt['items'][0]),{})

if __name__=='__main__':unittest.main()