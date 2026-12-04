"""Release-contract tests only. Synthetic certificates do NOT certify real texts."""
import base64, copy, hashlib, json, os, unittest
from pathlib import Path
from unittest.mock import patch
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives import serialization
from kmulti_hobby_bridge import KMultiBlocked, sha, LINK_TEXT_RULE_REVISION
from kmulti_single_release import (
    quality_payload, verify_signed_cert, release, canonical, digest_bytes,
    CERT_CONTRACT, IMPORT_CONTRACT, LT68_JAR_SHA,
)

ROOT=Path(__file__).parent
ORIGINAL=json.loads((ROOT/'fixtures/original_wordpress_hobby_3.json').read_text())
DRAFT=json.loads((ROOT/'fixtures/kmulti_hobby_3_authored_faq.json').read_text())

class IndependentOneFileReleaseTests(unittest.TestCase):
    def setUp(self):
        self.original=copy.deepcopy(ORIGINAL)
        self.draft=copy.deepcopy(DRAFT)
        # Only a deliberately fabricated test-stage *simulated* approval.
        # NEVER store this as a production approved rulebook or deploy the key.
        book_candidates=list(ROOT.glob('fixtures/test_book_source.json'))
        if book_candidates:
            self.book=json.loads(book_candidates[0].read_text())
        else:
            self.book={'portal':'hobby_depot','article_type_id':'HOBBY_FAQ',
                'status':'KMULTI_HOBBY_RULEBOOK_APPROVED_AND_VERIFIED',
                'shared_quality_tools_canonical_complete_COPY_NOT_RUNNABLE':{
                   'full_rule_catalog_v2':{'rules':[
                       {'id':('links.bound_pairs_exact' if i==0 else f'hard.test_{i}'),'classification':'HARD'} for i in range(114)]
                       +[{'id':f'target.test_{i}','classification':'TARGET'} for i in range(7)]}}}
        self.key=Ed25519PrivateKey.generate()
        self.pub=self.key.public_key().public_bytes(encoding=serialization.Encoding.Raw,format=serialization.PublicFormat.Raw).hex()
        self.evidence=self.fake_evidence()
        self.cert=self.make_cert()

    def fake_evidence(self):
        # Simulated receipts only. This validates the format and defensive gate,
        # NOT that any actual rule / research / LT tool was run.
        items=[]
        for src,dr in zip(self.original['word_press_order_receipt']['items'],self.draft['articles']):
            html_digest=digest_bytes(dr['html'])
            items.append({'article_id':src['article_id'],'plan_slot':dr['original_five_fields']['plan_slot'],
              'html_sha256':html_digest,'research':{'status':'PASS','sources_verified':True,'claims_traced':True,'article_html_sha256':html_digest},
              'language':{'status':'PASS','engine':'LanguageTool 6.8','jar_sha256':LT68_JAR_SHA,'unresolved_findings':0,'article_html_sha256':html_digest},
              'rules':{'status':'PASS','article_html_sha256':html_digest,'results':[
                  {'rule_id':r['id'],'status':'PASS'} for r in self.book['shared_quality_tools_canonical_complete_COPY_NOT_RUNNABLE']['full_rule_catalog_v2']['rules']]},
              'authoring_approved':True})
            # Synthetic transport proof only, never persisted or used as real QA.
            link=next(r for r in items[-1]['rules']['results'] if r['rule_id']=='links.bound_pairs_exact')
            link['evidence']={'link_text_rule_revision':LINK_TEXT_RULE_REVISION}
            from kmulti_portal_entry import TABLE_CONTENT_RULE_REVISION
            for row in items[-1]['rules']['results']:
                if row['rule_id']=='table.value_required_if_present':
                    row['evidence']={'table_content_rule_revision':TABLE_CONTENT_RULE_REVISION}
        return {'contract':'KMULTI_HOBBY_FULL_QA_EVIDENCE_V1','source_batch_sha256':self.original['k0_intake']['batch_sha256'],
            'rulebook_sha256':sha(self.book),'items':items}

    def make_cert(self):
        p=quality_payload(self.original,self.draft,self.evidence,self.book)
        return {'contract':CERT_CONTRACT,'signed_payload_sha256':hashlib.sha256(canonical(p)).hexdigest(),
             'signature_base64':base64.b64encode(self.key.sign(canonical(p))).decode('ascii')}

    def assert_block(self,code,original=None,draft=None,evidence=None,book=None,cert=None,pub=None):
        with self.assertRaisesRegex(KMultiBlocked,code):
            release(self.original if original is None else original,
                    self.draft if draft is None else draft,
                    self.evidence if evidence is None else evidence,
                    self.book if book is None else book,
                    self.cert if cert is None else cert,
                    self.pub if pub is None else pub)

    def test_obsolete_link_receipt_refused_before_transport(self):
        e=copy.deepcopy(self.evidence)
        link=next(r for r in e['items'][0]['rules']['results'] if r['rule_id']=='links.bound_pairs_exact')
        link.pop('evidence')
        self.assert_block('ORIGINAL_LINK_TEXT_RULE_RECEIPT_STALE_RETURN_TO_ORIGINAL_QA',evidence=e)

    def test_hypothetical_fully_signed_fixture_one_file(self):
        value=release(self.original,self.draft,self.evidence,self.book,self.cert,self.pub)
        self.assertEqual(value['contract'],IMPORT_CONTRACT)
        self.assertEqual(len(value['articles']),3)
        self.assertIs(value['publish_allowed'],False)
        for row, source in zip(value['articles'], self.original['k0_intake']['items']):
            self.assertEqual([row[x] for x in ('title','category','article_type','plan_slot','target_keyword')],
                             [source[x] for x in ('title','category','article_type','plan_slot','target_keyword')])
            self.assertEqual(len(row),8)
            self.assertGreater(len(row['body']),2500)

    def test_current_wordpress_identity_examined_only_once_per_release(self):
        # Same source identity must NOT be parsed and independently judged twice.
        from kmulti_hobby_bridge import open_package as canonical_open
        with patch('kmulti_single_release.open_package', wraps=canonical_open) as checked:
            result=release(self.original,self.draft,self.evidence,self.book,self.cert,self.pub)
        checked.assert_called_once()
        self.assertEqual(len(result['articles']),3)

    def test_actual_book_is_not_authorized(self):
        copybook=copy.deepcopy(self.book);copybook['status']='NOT_APPROVED_OFFLINE_ONLY_NO_WRITER'
        self.assert_block('HOBBY_FORMAL_RULEBOOK_NOT_APPROVED',book=copybook)

    def test_wrong_portal_blocked(self):
        b=copy.deepcopy(self.book);b['portal']='pferdeatelier'
        self.assert_block('PORTAL_RULEBOOK_MISMATCH',book=b)

    def test_research_not_certified(self):
        e=copy.deepcopy(self.evidence);e['items'][0]['research']['status']='MISSING'
        self.assert_block('EXTERNAL_RESEARCH_OWNER_NOT_CERTIFIED',evidence=e)

    def test_research_reference_to_other_body(self):
        e=copy.deepcopy(self.evidence);e['items'][0]['research']['article_html_sha256']='0'*64
        self.assert_block('RESEARCH_PROOF_TEXT_CHANGED',evidence=e)

    def test_language_not_certified(self):
        e=copy.deepcopy(self.evidence);e['items'][0]['language']['status']='REPAIR_REQUIRED'
        self.assert_block('REAL_LANGUAGE_TOOL_6_8_QA_NOT_CERTIFIED',evidence=e)

    def test_language_wrong_jar(self):
        e=copy.deepcopy(self.evidence);e['items'][0]['language']['jar_sha256']='0'*64
        self.assert_block('REAL_LANGUAGE_TOOL_6_8_QA_NOT_CERTIFIED',evidence=e)

    def test_language_unresolved_one(self):
        e=copy.deepcopy(self.evidence);e['items'][0]['language']['unresolved_findings']=1
        self.assert_block('REAL_LANGUAGE_TOOL_6_8_QA_NOT_CERTIFIED',evidence=e)

    def test_hard_rule_failed(self):
        e=copy.deepcopy(self.evidence);e['items'][0]['rules']['results'][0]['status']='FAIL'
        self.assert_block('HARD_RULE_NOT_PASSED',evidence=e)

    def test_missing_hard_rule(self):
        e=copy.deepcopy(self.evidence);e['items'][0]['rules']['results'].pop()
        self.assert_block('ALL_121_RULES_NOT_RUN',evidence=e)

    def test_duplicate_hard_rule(self):
        e=copy.deepcopy(self.evidence);e['items'][0]['rules']['results'][-1]=e['items'][0]['rules']['results'][0]
        self.assert_block('ALL_121_RULES_NOT_RUN',evidence=e)

    def test_changed_article_body(self):
        d=copy.deepcopy(self.draft);d['articles'][0]['html']+='\n<p>NEW</p>'
        self.assert_block('QUALITY_PROOF_ON_DIFFERENT_ARTICLE_TEXT',draft=d)

    def test_changed_metadata(self):
        d=copy.deepcopy(self.draft);d['articles'][0]['original_five_fields']['category']='nicht-vorhanden'
        self.assert_block('QA_METADATA_BINDING_MISMATCH',draft=d)

    def test_foreign_batch(self):
        e=copy.deepcopy(self.evidence);e['source_batch_sha256']='a'*64
        self.assert_block('QA_EVIDENCE_NOT_BOUND_TO_CURRENT_BATCH_AND_RULEBOOK',evidence=e)

    def test_changed_rulebook(self):
        b=copy.deepcopy(self.book);b['unsafe_new_rule']=True
        self.assert_block('QA_EVIDENCE_NOT_BOUND_TO_CURRENT_BATCH_AND_RULEBOOK',book=b)

    def test_fake_signature(self):
        c=copy.deepcopy(self.cert);c['signature_base64']=base64.b64encode(b'\x00'*64).decode()
        self.assert_block('K_MULTI_QA_SIGNATURE_NOT_TRUSTED',cert=c)

    def test_wrong_public_key(self):
        k=Ed25519PrivateKey.generate()
        pub=k.public_key().public_bytes(encoding=serialization.Encoding.Raw,format=serialization.PublicFormat.Raw).hex()
        self.assert_block('K_MULTI_QA_SIGNATURE_NOT_TRUSTED',pub=pub)

    def test_missing_trusted_public_key(self):
        self.assert_block('TRUSTED_K_MULTI_QA_SIGNER_NOT_CONFIGURED',pub='')

    def test_recomputed_evidence_requires_new_signed_cert(self):
        e=copy.deepcopy(self.evidence);e['items'][0]['research']['additional_note']='check'
        self.assert_block('K_MULTI_SIGNED_RECEIPT_DOES_NOT_MATCH',evidence=e)

    def test_publish_source_banned(self):
        o=copy.deepcopy(self.original);o['publish_allowed']=True
        self.assert_block('ORIGINAL_WORDPRESS_ENVELOPE_INVALID',original=o)

    def test_self_authored_unsanctioned(self):
        e=copy.deepcopy(self.evidence);e['items'][0]['authoring_approved']=False
        self.assert_block('INDEPENDENT_KMULTI_AUTHOR_NOT_APPROVED',evidence=e)

    def test_source_without_article_body(self):
        d=copy.deepcopy(self.draft);d['articles'][0]['html']=''
        self.assert_block('QUALITY_PROOF_ON_DIFFERENT_ARTICLE_TEXT',draft=d)

    def test_receipt_other_article(self):
        e=copy.deepcopy(self.evidence);e['items'][0]['article_id']=e['items'][1]['article_id']
        self.assert_block('QA_ARTICLE_ID_MISMATCH',evidence=e)

    def test_wrong_article_count(self):
        e=copy.deepcopy(self.evidence);e['items'].pop()
        self.assert_block('QUALITY_ITEM_COUNT_MISMATCH',evidence=e)


class HabOriginalTwoPhaseQualityContractTests(unittest.TestCase):
    """HYPOTHETICAL receipts prove stage ordering; never certify real Hab text."""

    def setUp(self):
        root=ROOT.parents[1]
        h="7447dbb66cdf6634e71df9d135d3fef4b1c54770b8306deb576e41859decd024"
        self.source=json.loads((root/"kmulti_inbox"/
            "20261124-hab-kameras-drei-aktuelle-wordpress-datei.json").read_text())
        self.book=json.loads((root/"kmulti_approved_rulebooks"/(h+".json")).read_text())
        originals=json.loads((root/"kmulti_author_drafts"/(h+".json")).read_text())
        linked=self.source["word_press_order_receipt"]["items"]
        self.draft={"articles":[{
            "article_id":receipt["article_id"],
            "original_five_fields":raw["original_five_fields"],
            "html":raw["html_template_with_source_trace_placeholders"]
            } for raw,receipt in zip(originals["articles"],linked)]}
        # An explicitly simulated FUTURE full source/editorial approval is
        # needed to exercise only the original release contract; it does not
        # exist for these articles in production.
        items=[]
        for original,raw in zip(self.source["k0_intake"]["items"],
                                self.draft["articles"]):
            book_id=("HAB_VERGLEICH" if original["article_type"]=="Vergleich"
                     else "HAB_RATGEBER")
            catalog=self.book["books"][book_id][
                "grundregeln_original_unveraendert"]["regelkatalog_vollkopie"]["rules"]
            original_wordpress={rule["id"] for rule in catalog if
                      rule["owner"]=="wordpress_verify_adapter" or
                      rule["check_stage"]=="WORDPRESS_VERIFY"}
            self.assertEqual(len(original_wordpress),5)
            deferred=original_wordpress|{
                "endstempel.signature","integrity.internal_marker_bound"}
            self.assertEqual(len(deferred),7)
            digest=digest_bytes(raw["html"])
            items.append({
                "article_id":raw["article_id"],
                "plan_slot":original["plan_slot"],
                "html_sha256":digest,
                "research":{"status":"PASS","sources_verified":True,
                            "claims_traced":True,"article_html_sha256":digest},
                "language":{"status":"PASS","engine":"LanguageTool 6.8",
                            "jar_sha256":LT68_JAR_SHA,
                            "unresolved_findings":0,"article_html_sha256":digest},
                "rules":{
                    "status":"READY_FOR_WORDPRESS_DRAFT_VERIFY",
                    "article_html_sha256":digest,
                    "results":[{"rule_id":rule["id"],"status":
                          ("NOT_EXECUTED" if rule["id"] in deferred else "PASS")}
                          for rule in catalog]},
                "authoring_approved":True})
            from kmulti_portal_entry import TABLE_CONTENT_RULE_REVISION
            table=next(r for r in items[-1]["rules"]["results"] if r["rule_id"]=="table.value_required_if_present")
            table["evidence"]={"table_content_rule_revision":TABLE_CONTENT_RULE_REVISION}
            from test_kmulti_five_type_release import simulated_category_content_review
            category=next(r for r in items[-1]["rules"]["results"]
                          if r["rule_id"]=="wordpress.semantic_category_binding")
            category["category_content_review"]=simulated_category_content_review(
                original,linked[len(items)-1],raw,"hab_und_bewahr")
            # This is deliberately simulated identity evidence ONLY, never
            # a claim that the current articles have passed source QA.
            quality={
                "original_batch_sha256":self.source["k0_intake"]["batch_sha256"],
                "article_id":raw["article_id"],
                "original_five_fields":original,
                "article_html_sha256":digest}
            items[-1]["original_quality_binding"]=quality
            items[-1]["original_quality_binding_sha256"]=sha(quality)
        self.evidence={
            "contract":"KMULTI_HAB_FULL_QA_EVIDENCE_V1",
            "source_batch_sha256":self.source["k0_intake"]["batch_sha256"],
            "rulebook_sha256":sha(self.book),"items":items}

    def test_hab_category_pass_without_content_review_is_rejected(self):
        for mode in ("missing","wrong_slug","refused"):
            evidence=copy.deepcopy(self.evidence)
            rule=next(r for r in evidence["items"][0]["rules"]["results"]
                      if r["rule_id"]=="wordpress.semantic_category_binding")
            if mode=="missing": rule.pop("category_content_review")
            elif mode=="wrong_slug": rule["category_content_review"]["category_slug"]="vanilleeis"
            else: rule["category_content_review"]["status"]="FAIL"
            with self.assertRaisesRegex(KMultiBlocked,"ORIGINAL_CATEGORY_CONTENT_REVIEW"):
                quality_payload(self.source,self.draft,evidence,self.book)

    def test_real_owner_contract_defers_only_five_post_wordpress_rules(self):
        receipt=quality_payload(self.source,self.draft,self.evidence,self.book)
        self.assertEqual(receipt["status"],
           "PRE_WORDPRESS_QA_BOUND_POST_IMPORT_VERIFICATION_PENDING")
        self.assertEqual(len(receipt["deferred_wordpress_rule_ids"]),5)
        self.assertEqual(set(receipt["deferred_original_finalization_rule_ids"]),{
            "endstempel.signature","integrity.internal_marker_bound"})
        draft=release(self.source,self.draft,self.evidence,self.book,None,"")
        self.assertEqual(draft["contract"],IMPORT_CONTRACT)
        self.assertEqual(len(draft["articles"]),3)
        self.assertFalse(draft["publish_allowed"])
        for original,export in zip(self.source["k0_intake"]["items"],
                                   draft["articles"]):
            self.assertEqual(export["plan_slot"],original["plan_slot"])
            self.assertEqual(export["category"],original["category"])

    def test_transport_rejects_tampered_original_quality_binding(self):
        altered=copy.deepcopy(self.evidence)
        altered["items"][0]["original_quality_binding"]["article_html_sha256"]="0"*64
        with self.assertRaisesRegex(KMultiBlocked,
                                    "ORIGINAL_QA_QUALITY_BINDING_HASH_OR_IDENTITY_INVALID"):
            quality_payload(self.source,self.draft,altered,self.book)

    def test_original_quality_binding_hash_required(self):
        altered=copy.deepcopy(self.evidence)
        altered["items"][0].pop("original_quality_binding_sha256")
        with self.assertRaisesRegex(KMultiBlocked,
                                    "ORIGINAL_QA_QUALITY_BINDING_HASH_OR_IDENTITY_INVALID"):
            quality_payload(self.source,self.draft,altered,self.book)

    def test_draft_cannot_fake_original_end_signature(self):
        fake=copy.deepcopy(self.evidence)
        row=next(x for x in fake["items"][0]["rules"]["results"]
                 if x["rule_id"]=="endstempel.signature")
        row["status"]="PASS"
        with self.assertRaisesRegex(KMultiBlocked,
                                    "POST_WORDPRESS_CHECK_PREMATURELY_DECIDED"):
            quality_payload(self.source,self.draft,fake,self.book)

    def test_all_non_wordpress_hard_rules_still_mandatory(self):
        broken=copy.deepcopy(self.evidence)
        entry=next(x for x in broken["items"][0]["rules"]["results"]
                   if x["rule_id"]=="facts.trace_binding")
        entry["status"]="NOT_EXECUTED"
        with self.assertRaisesRegex(KMultiBlocked,
                                    "HARD_PRE_WORDPRESS_RULE_NOT_PASSED"):
            quality_payload(self.source,self.draft,broken,self.book)

    def test_post_wordpress_verification_never_faked_pre_import(self):
        broken=copy.deepcopy(self.evidence)
        entry=next(x for x in broken["items"][0]["rules"]["results"]
                   if x["rule_id"]=="wordpress.rendered_h1_integrity")
        entry["status"]="PASS"
        with self.assertRaisesRegex(KMultiBlocked,
                                    "POST_WORDPRESS_CHECK_PREMATURELY_DECIDED"):
            quality_payload(self.source,self.draft,broken,self.book)

    def test_approving_post_wordpress_does_not_approve_missing_research(self):
        broken=copy.deepcopy(self.evidence)
        broken["items"][0]["research"]["status"]="UNAPPROVED"
        with self.assertRaisesRegex(KMultiBlocked,
                                    "EXTERNAL_RESEARCH_OWNER_NOT_CERTIFIED"):
            quality_payload(self.source,self.draft,broken,self.book)

if __name__=='__main__':unittest.main()