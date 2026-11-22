"""Workflow/file-output protection only. Positive tests mock the already existing
QA release function and MUST NOT be represented as real article approval."""
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from kmulti_safe_delivery import (FINAL_NAME,TRUST_ENV,clean_output_target,
    finalize_from_current_file,load_one)
from kmulti_hobby_bridge import KMultiBlocked

class OneFileOutputSafetyTests(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory()
        self.addCleanup(self.t.cleanup)
        self.root=Path(self.t.name)
        self.files=[]
        for i in range(5):
            x=self.root/(f"input{i}.json")
            x.write_text(json.dumps({"original":i}),encoding="utf-8")
            self.files.append(x)
        self.target=self.root/FINAL_NAME
        self.key="a"*64

    def call(self,env=None):
        return finalize_from_current_file(*self.files,self.target,
            env={TRUST_ENV:self.key} if env is None else env)

    def test_one_exact_output_on_verified_release(self):
        with patch('kmulti_safe_delivery.release',return_value={
            'contract':'PFERDE_ATELIER_WORDPRESS_IMPORT_V1','publish_allowed':False,
            'articles':[{'id':1},{'id':2},{'id':3}]}):
            report=self.call()
        self.assertEqual(report['article_count'],3)
        self.assertEqual(report['status'],'VERIFIED_SINGLE_WORDPRESS_FILE_CREATED')
        self.assertEqual(len(list(self.root.glob(FINAL_NAME))),1)
        self.assertEqual(len(json.loads(self.target.read_text())['articles']),3)
        self.assertFalse(report['publish_allowed'])
        self.assertFalse(report['old_k0_called'])

    def test_missing_public_key_blocks_even_with_drafts(self):
        self.target.write_text('STALE-OLD-SUCCESS')
        with self.assertRaisesRegex(KMultiBlocked,'TRUSTED_QA_PUBLIC_KEY_NOT_CONFIGURED'):
            self.call({})
        self.assertFalse(self.target.exists())

    def test_wrong_key_format(self):
        with self.assertRaisesRegex(KMultiBlocked,'TRUSTED_QA_PUBLIC_KEY_NOT_CONFIGURED'):
            self.call({TRUST_ENV:'NOT_A_TRUSTED_KEY'})
        self.assertFalse(self.target.exists())

    def test_current_file_missing(self):
        self.files[0].unlink()
        with self.assertRaisesRegex(KMultiBlocked,'CURRENT_INPUT_FILE_NOT_FOUND'):
            self.call()
        self.assertFalse(self.target.exists())

    def test_missing_receipt_not_implicitly_success(self):
        self.files[4].unlink()
        with self.assertRaisesRegex(KMultiBlocked,'CURRENT_INPUT_FILE_NOT_FOUND'):
            self.call()
        self.assertFalse(self.target.exists())

    def test_invalid_json(self):
        self.files[0].write_text('{not-json')
        with self.assertRaisesRegex(KMultiBlocked,'CURRENT_INPUT_NOT_VALID_JSON'):
            self.call()
        self.assertFalse(self.target.exists())

    def test_array_instead_of_object(self):
        self.files[1].write_text('[]')
        with self.assertRaisesRegex(KMultiBlocked,'CURRENT_INPUT_OBJECT_REQUIRED'):
            self.call()

    def test_failed_real_release_clears_stale_output(self):
        self.target.write_text('OLD-INCOMPLETE-FILE')
        with patch('kmulti_safe_delivery.release',side_effect=KMultiBlocked('FULL_QA_NOT_PASS')):
            with self.assertRaisesRegex(KMultiBlocked,'FULL_QA_NOT_PASS'):self.call()
        self.assertFalse(self.target.exists())

    def test_malicious_publish_true_rejected(self):
        with patch('kmulti_safe_delivery.release',return_value={
            'contract':'PFERDE_ATELIER_WORDPRESS_IMPORT_V1',
            'publish_allowed':True,'articles':[{'id':1}]}):
            with self.assertRaisesRegex(KMultiBlocked,'FINAL_WORDPRESS_TRANSPORT_CONTRACT_INVALID'):self.call()
        self.assertFalse(self.target.exists())

    def test_zero_articles_blocked(self):
        with patch('kmulti_safe_delivery.release',return_value={
            'contract':'PFERDE_ATELIER_WORDPRESS_IMPORT_V1',
            'publish_allowed':False,'articles':[]}):
            with self.assertRaisesRegex(KMultiBlocked,'FINAL_WORDPRESS_TRANSPORT_CONTRACT_INVALID'):self.call()
        self.assertFalse(self.target.exists())

    def test_wrong_transport_contract_blocked(self):
        with patch('kmulti_safe_delivery.release',return_value={
            'contract':'SOME_OTHER_IMPORT','publish_allowed':False,
            'articles':[{'id':1}]}):
            with self.assertRaisesRegex(KMultiBlocked,'FINAL_WORDPRESS_TRANSPORT_CONTRACT_INVALID'):self.call()

    def test_wrong_output_file_name_never_deletes_existing(self):
        p=self.root/'private-other-file.json'
        p.write_text('USER-DATA')
        with self.assertRaisesRegex(KMultiBlocked,'ONE_CANONICAL_OUTPUT_FILE_PATH_REQUIRED'):
            finalize_from_current_file(*self.files,p,env={TRUST_ENV:self.key})
        self.assertEqual(p.read_text(),'USER-DATA')

    def test_missing_output_parent_is_blocked(self):
        with self.assertRaisesRegex(KMultiBlocked,'ONE_CANONICAL_OUTPUT_FILE_PATH_REQUIRED'):
            clean_output_target(self.root/'missing'/FINAL_NAME)

    def test_output_symlink_blocked(self):
        p=self.root/'private'
        p.write_text('PRIVATE-DATA')
        self.target.symlink_to(p)
        with self.assertRaisesRegex(KMultiBlocked,'ONE_CANONICAL_OUTPUT_FILE_PATH_REQUIRED'):
            self.call()
        self.assertEqual(p.read_text(),'PRIVATE-DATA')

    def test_untrusted_key_not_read_from_uploaded_file(self):
        self.files[0].write_text(json.dumps({'trusted_public_key_hex':'a'*64}))
        with self.assertRaisesRegex(KMultiBlocked,'TRUSTED_QA_PUBLIC_KEY_NOT_CONFIGURED'):
            self.call({})

    def test_real_hab_source_and_partial_qa_cannot_be_released_as_hobby(self):
        """REAL Hab input, not mocked: no Hobby fallback and no stale file."""
        repo_root=Path(__file__).resolve().parents[2]
        sources=[
            repo_root/'kmulti_inbox/20261121-hab-3-current-original-upload-1940.json',
            repo_root/'offline_writer_dev/portal_auto/hab_current/hab_3_editorial_safety_style_CANDIDATE_NOT_RELEASED.json',
            repo_root/'offline_writer_dev/portal_auto/hab_current/HAB_12_CLAIMS_OFFICIAL_CONTEXT_REVIEW_PARTIAL_20261122.json',
            repo_root/'offline_rules/portal_bindings/hab_und_bewahr/BINDING_MANIFEST.json',
        ]
        self.assertTrue(all(p.is_file() for p in sources))
        for target,source in zip(self.files[:4],sources):
            target.write_bytes(source.read_bytes())
        # Deliberately forged certificate cannot authorize another portal.
        self.files[4].write_text(json.dumps({
            'contract':'KMULTI_SIGNED_QA_RELEASE_CERTIFICATE_V1',
            'signed_payload_sha256':'0'*64,'signature_base64':'YQ=='
        }))
        self.target.write_text('OLD_WORDPRESS_SUCCESS')
        with self.assertRaises(KMultiBlocked):
            self.call()
        self.assertFalse(self.target.exists())
        for target,source in zip(self.files[:4],sources):
            self.assertEqual(target.read_bytes(),source.read_bytes())

    def test_final_gate_called_exactly_once(self):
        result={'contract':'PFERDE_ATELIER_WORDPRESS_IMPORT_V1',
                'publish_allowed':False,'articles':[{'id':1}]}
        with patch('kmulti_safe_delivery.release',return_value=result) as fn:
            self.call()
        fn.assert_called_once()
        self.assertEqual(fn.call_args.args[-1],self.key)

if __name__ == '__main__':unittest.main()