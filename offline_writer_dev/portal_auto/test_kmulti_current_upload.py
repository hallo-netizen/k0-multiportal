import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from kmulti_current_upload import select_current_upload,guard_git_diff,select_author_submission_original,UploadBlocked

class CurrentUploadProofTests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup)
        self.root=Path(t.name)
        (self.root/'kmulti_inbox').mkdir()
        (self.root/'kmulti_inbox'/'real-upload.json').write_text('{}')

    def test_single_current_upload(self):
        self.assertEqual(select_current_upload(['kmulti_inbox/real-upload.json'],self.root),
             'kmulti_inbox/real-upload.json')
    def test_none_means_no_work_not_old_fixture(self):
        self.assertIsNone(select_current_upload([],self.root))
        self.assertIsNone(select_current_upload(['offline_writer_dev/portal_auto/test.py'],self.root))
    def test_two_uploads_rejected(self):
        (self.root/'kmulti_inbox'/'other.json').write_text('{}')
        with self.assertRaisesRegex(UploadBlocked,'REQUIRE_EXACTLY_ONE_FRESH'):
            select_current_upload(['kmulti_inbox/real-upload.json','kmulti_inbox/other.json'],self.root)
    def test_missing_new_upload_rejected(self):
        with self.assertRaisesRegex(UploadBlocked,'NOT_REGULAR_FILE'):
            select_current_upload(['kmulti_inbox/not-here.json'],self.root)
    def test_malicious_parent_not_accepted(self):
        with self.assertRaisesRegex(UploadBlocked,'UNSAFE_WORDPRESS_UPLOAD_PATH'):
            select_current_upload(['kmulti_inbox/../private.json'],self.root)
    def test_malformed_filename_rejected(self):
        with self.assertRaisesRegex(UploadBlocked,'UNSAFE_WORDPRESS_UPLOAD_PATH'):
            select_current_upload(['kmulti_inbox/s p a c e.json'],self.root)
    def test_symlink_rejected(self):
        (self.root/'kmulti_inbox'/'sym.json').symlink_to(self.root/'kmulti_inbox'/'real-upload.json')
        with self.assertRaisesRegex(UploadBlocked,'NOT_REGULAR_FILE'):
            select_current_upload(['kmulti_inbox/sym.json'],self.root)
    def test_modified_code_does_not_become_upload(self):
        self.assertIsNone(select_current_upload(['kmulti_inbox-old/real-upload.json'],self.root))
    def test_invalid_diff_commit_boundary_rejected(self):
        with self.assertRaisesRegex(UploadBlocked,'INVALID_CURRENT_GITHUB_COMMIT_BOUNDARY'):
            guard_git_diff('bad','bad')
    def test_no_synthetic_upload_from_failed_git_diff(self):
        class Result:
            returncode=128;stdout='';stderr='fatal'
        with patch('subprocess.run',return_value=Result()):
            with self.assertRaisesRegex(UploadBlocked,'CURRENT_GITHUB_DIFF_NOT_AVAILABLE'):
                guard_git_diff('a'*40,'b'*40)
    def test_actual_six_article_research_and_author_same_batch_pair(self):
        import json
        root=Path(__file__).resolve().parents[2]
        batch="d5a29c664207ad95bf34b978a10d0cc795414db4a896f80b7765db1e6c9acf07"
        real=root/"kmulti_inbox/Hobby-K0-Export-261202-113010.json"
        (self.root/"kmulti_inbox/current.json").write_bytes(real.read_bytes())
        rels=[f"kmulti_author_drafts/{batch}.json",
              f"kmulti_research_requests/{batch}.json"]
        for rel in rels:
            dest=self.root/rel
            dest.parent.mkdir(exist_ok=True)
            dest.write_bytes((root/rel).read_bytes())
        class GitResult:
            returncode=0
            stdout="\\n".join(rels)+"\\n"
        with patch("subprocess.run",return_value=GitResult()):
            self.assertEqual(select_author_submission_original("a"*40,"b"*40,self.root),
                             "kmulti_inbox/current.json")
            author=self.root/rels[0]
            modified=json.loads(author.read_text(encoding="utf-8"))
            modified["source_batch_sha256"]="f"*64
            author.write_text(json.dumps(modified),encoding="utf-8")
            with self.assertRaisesRegex(UploadBlocked,"SAME_BATCH_INVALID"):
                select_author_submission_original("a"*40,"b"*40,self.root)
        author.write_bytes((root/rels[0]).read_bytes())
        fake=self.root/rels[1]
        modified=json.loads(fake.read_text(encoding="utf-8"))
        modified["evidence_by_position"][2]["position"]=99
        fake.write_text(json.dumps(modified),encoding="utf-8")
        with patch("subprocess.run",return_value=GitResult()):
            with self.assertRaisesRegex(UploadBlocked,"SAME_BATCH_INVALID"):
                select_author_submission_original("a"*40,"b"*40,self.root)

    def test_atomic_original_author_and_source_pair_reenters_same_batch(self):
        import json,hashlib
        from unittest.mock import patch
        root=Path(__file__).resolve().parents[2]
        batch="c6d9773481f0652f10db4711c0d882d88ffc73d6d65ed5437bf09914cefed9de"
        original=(root/"offline_writer_dev/portal_auto/fixtures/original_wordpress_hobby_3.json").read_bytes()
        draft=(root/"kmulti_author_drafts"/(batch+".json")).read_bytes()
        review=json.loads((root/"kmulti_source_semantic_reviews"/(batch+".json")).read_text())
        (self.root/"kmulti_inbox"/"original.json").write_bytes(original)
        (self.root/"kmulti_author_drafts").mkdir()
        (self.root/"kmulti_source_semantic_reviews").mkdir()
        author_path=self.root/"kmulti_author_drafts"/(batch+".json")
        source_path=self.root/"kmulti_source_semantic_reviews"/(batch+".json")
        author_path.write_bytes(draft)
        review["original_author_manuscript_blob_sha"]=hashlib.sha1(
            b"blob "+str(len(draft)).encode()+b"\0"+draft).hexdigest()
        source_path.write_text(json.dumps(review))
        changed=("kmulti_author_drafts/"+batch+".json\n"+
                 "kmulti_source_semantic_reviews/"+batch+".json\n")
        def git_stub(args,**kwargs):
            class Result:
                returncode=0
                stdout=changed if args[1]=="diff" else review["original_author_manuscript_blob_sha"]+"\n"
            return Result()
        with patch("subprocess.run",side_effect=git_stub):
            selected=select_author_submission_original("a"*40,"b"*40,self.root)
        self.assertEqual(selected,"kmulti_inbox/original.json")
        review["items"][0]["html_sha256"]="0"*64
        source_path.write_text(json.dumps(review))
        with patch("subprocess.run",side_effect=git_stub):
            with self.assertRaisesRegex(UploadBlocked,"PAIR_HTML_MISMATCH"):
                select_author_submission_original("a"*40,"b"*40,self.root)

    def test_different_noninbox_files_do_not_override_current(self):
        self.assertEqual(select_current_upload(['kmulti_inbox/real-upload.json','README.md'],self.root),
                         'kmulti_inbox/real-upload.json')

    def test_real_original_hab_source_review_resumes_same_six_article_batch(self):
        import json
        from unittest.mock import patch
        root=Path(__file__).resolve().parents[2]
        batch="d8bc4fb7f96b7c39e68f3dc39ebba4b95d0c0f568481863fc539925c480a9d07"
        inbox=(root/"kmulti_inbox/20261128-hab-6-trgi-verbrennungsluft-original-wp.json")
        review=(root/"kmulti_source_semantic_reviews"/(batch+".json"))
        (self.root/"kmulti_inbox/original-hab.json").write_bytes(inbox.read_bytes())
        (self.root/"kmulti_source_semantic_reviews").mkdir()
        target=self.root/"kmulti_source_semantic_reviews"/(batch+".json")
        target.write_bytes(review.read_bytes())
        changed="kmulti_source_semantic_reviews/"+batch+".json\n"
        class GitResult:
            returncode=0
            stdout=changed
            stderr=""
        with patch("subprocess.run",return_value=GitResult()):
            chosen=select_author_submission_original("a"*40,"b"*40,self.root)
        self.assertEqual(chosen,"kmulti_inbox/original-hab.json")
        invalid=json.loads(target.read_text(encoding="utf-8"))
        invalid["original_portal_id"]="hobby_depot"
        target.write_text(json.dumps(invalid),encoding="utf-8")
        with patch("subprocess.run",return_value=GitResult()):
            with self.assertRaisesRegex(UploadBlocked,"ORIGINAL_SOURCE_OWNER_IDENTITY_INVALID"):
                select_author_submission_original("a"*40,"b"*40,self.root)


    def test_all_hobby_original_owner_file_resumptions(self):
        """Actual original files from the same existing batch. No QA is forged."""
        import json
        root=Path(__file__).resolve().parents[2]
        batch="e09f504a6589c0828b24081e3707eba980ac11474bb7d1ac5ed8bf78ae52d031"
        original=root/"kmulti_inbox"/"20261130-hobbydepot-user-original-4-114142.json"
        (self.root/"kmulti_inbox"/"current.json").write_bytes(original.read_bytes())
        for owner in ("kmulti_author_drafts","kmulti_source_semantic_reviews",
                      "kmulti_qa_evidence","kmulti_approved_rulebooks"):
            with self.subTest(owner=owner):
                rel=owner+"/"+batch+".json"
                target=self.root/rel
                target.parent.mkdir(exist_ok=True)
                target.write_bytes((root/rel).read_bytes())
                class GitResult:
                    returncode=0
                    stdout=rel+"\n"
                with patch("subprocess.run",return_value=GitResult()):
                    actual=select_author_submission_original("a"*40,"b"*40,self.root)
                self.assertEqual(actual,"kmulti_inbox/current.json")
                print("KMULTI_ORIGINAL_HANDOFF_"+owner.upper()+"_PASS")

    def test_hab_real_research_owner_file_resumes_same_wordpress_batch(self):
        """A real Hab research submission, not a fictional signed owner."""
        import json
        root=Path(__file__).resolve().parents[2]
        existing=[]
        for p in (root/"kmulti_inbox").glob("*.json"):
            try:
                o=json.loads(p.read_text(encoding="utf-8"))
                existing.append((o.get("k0_intake",{}).get("batch_sha256"),p))
            except (ValueError,OSError,AttributeError):
                continue
        selected=None
        for request in sorted((root/"kmulti_research_requests").glob("*.json")):
            original=next((p for sha,p in existing if sha==request.stem),None)
            if original is not None:
                selected=(request,original)
                break
        self.assertIsNotNone(selected,"Real Hab research request with original WordPress source is required")
        request,original=selected
        (self.root/"kmulti_inbox"/"current.json").write_bytes(original.read_bytes())
        rel="kmulti_research_requests/"+request.name
        target=self.root/rel
        target.parent.mkdir(exist_ok=True)
        target.write_bytes(request.read_bytes())
        class GitResult:
            returncode=0
            stdout=rel+"\n"
        with patch("subprocess.run",return_value=GitResult()):
            actual=select_author_submission_original("a"*40,"b"*40,self.root)
        self.assertEqual(actual,"kmulti_inbox/current.json")
        print("KMULTI_ORIGINAL_HANDOFF_HAB_RESEARCH_PASS")

    def test_unsigned_certificate_routes_to_existing_final_owner_not_fake_pass(self):
        """Transport acceptance is not approval; final signature remains HARD."""
        import json
        root=Path(__file__).resolve().parents[2]
        batch="e09f504a6589c0828b24081e3707eba980ac11474bb7d1ac5ed8bf78ae52d031"
        original=root/"kmulti_inbox"/"20261130-hobbydepot-user-original-4-114142.json"
        (self.root/"kmulti_inbox"/"current.json").write_bytes(original.read_bytes())
        rel="kmulti_qa_certificates/"+batch+".json"
        target=self.root/rel
        target.parent.mkdir(exist_ok=True)
        target.write_text(json.dumps({
            "contract":"KMULTI_SIGNED_QA_RELEASE_CERTIFICATE_V1",
            "signed_payload_sha256":"0"*64,
            "signature_base64":"NOT_A_VALID_SIGNATURE"}),encoding="utf-8")
        class GitResult:
            returncode=0
            stdout=rel+"\n"
        with patch("subprocess.run",return_value=GitResult()):
            actual=select_author_submission_original("a"*40,"b"*40,self.root)
        self.assertEqual(actual,"kmulti_inbox/current.json")
        print("KMULTI_ORIGINAL_HANDOFF_CERTIFICATE_TRANSPORT_ONLY_PASS")

    def test_real_hobby_author_return_ignores_invalid_negative_replay(self):
        """Real 02 Dec originals: a forged test cannot block the good batch."""
        import json
        root=Path(__file__).resolve().parents[2]
        batch="d4aa08dcd21f2b9fb387de8ed6c4aff8ba919ef6ce6d064baf176b82bdbcf23c"
        real=root/"kmulti_inbox/20261202-kmulti-e2e-positive-existing-six-realproof.json"
        tampered=root/"kmulti_inbox/20261202-kmulti-e2e-negative-tampered-metadata.json"
        valid=json.loads(real.read_text(encoding="utf-8"))
        invalid=json.loads(tampered.read_text(encoding="utf-8"))
        self.assertEqual(valid["k0_intake"]["batch_sha256"],batch)
        self.assertEqual(invalid["k0_intake"]["batch_sha256"],batch)
        self.assertNotEqual(real.read_bytes(),tampered.read_bytes())
        (self.root/"kmulti_inbox/real.json").write_bytes(real.read_bytes())
        (self.root/"kmulti_inbox/falsified.json").write_bytes(tampered.read_bytes())
        (self.root/"kmulti_author_drafts").mkdir()
        rel="kmulti_author_drafts/"+batch+".json"
        (self.root/rel).write_bytes((root/rel).read_bytes())
        class GitResult:
            returncode=0
            stdout=rel+"\n"
        with patch("subprocess.run",return_value=GitResult()):
            chosen=select_author_submission_original("a"*40,"b"*40,self.root)
        self.assertEqual(chosen,"kmulti_inbox/real.json")

    def test_only_falsified_original_is_never_authorized(self):
        """The correction must not turn a negative fixture into a source."""
        root=Path(__file__).resolve().parents[2]
        batch="d4aa08dcd21f2b9fb387de8ed6c4aff8ba919ef6ce6d064baf176b82bdbcf23c"
        tampered=root/"kmulti_inbox/20261202-kmulti-e2e-negative-tampered-metadata.json"
        (self.root/"kmulti_inbox/falsified.json").write_bytes(tampered.read_bytes())
        (self.root/"kmulti_author_drafts").mkdir()
        rel="kmulti_author_drafts/"+batch+".json"
        (self.root/rel).write_bytes((root/rel).read_bytes())
        class GitResult:
            returncode=0
            stdout=rel+"\n"
        with patch("subprocess.run",return_value=GitResult()):
            with self.assertRaisesRegex(UploadBlocked,"CURRENT_AUTHOR_ORIGINAL_WORDPRESS_FILE_MISSING"):
                select_author_submission_original("a"*40,"b"*40,self.root)

    def test_two_valid_but_differently_serialized_originals_remain_ambiguous(self):
        """Keep the original fail-closed ambiguity protection."""
        import json
        root=Path(__file__).resolve().parents[2]
        batch="d4aa08dcd21f2b9fb387de8ed6c4aff8ba919ef6ce6d064baf176b82bdbcf23c"
        real=root/"kmulti_inbox/20261202-kmulti-e2e-positive-existing-six-realproof.json"
        (self.root/"kmulti_inbox/original-a.json").write_bytes(real.read_bytes())
        obj=json.loads(real.read_text(encoding="utf-8"))
        (self.root/"kmulti_inbox/original-b.json").write_text(
            json.dumps(obj,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
        self.assertNotEqual((self.root/"kmulti_inbox/original-a.json").read_bytes(),
                            (self.root/"kmulti_inbox/original-b.json").read_bytes())
        (self.root/"kmulti_author_drafts").mkdir()
        rel="kmulti_author_drafts/"+batch+".json"
        (self.root/rel).write_bytes((root/rel).read_bytes())
        class GitResult:
            returncode=0
            stdout=rel+"\n"
        with patch("subprocess.run",return_value=GitResult()):
            with self.assertRaisesRegex(UploadBlocked,"CURRENT_AUTHOR_BATCH_AMBIGUOUS_ORIGINAL"):
                select_author_submission_original("a"*40,"b"*40,self.root)

    def test_existing_workflow_dispatch_selects_real_current_hobby_without_reupload(self):
        """Execute the production workflow's actual manual-selection Python."""
        import os
        import re
        import subprocess
        import sys
        import textwrap
        root=Path(__file__).resolve().parents[2]
        workflow=(root/'.github/workflows/kmulti-portal-auto-intake.yml').read_text(encoding='utf-8')
        match=re.search(
            r"python - <<'PY' > /tmp/kmulti-current-file\.txt\n(.*?)\n          PY\n",
            workflow,re.S)
        self.assertIsNotNone(match,"The original workflow input selector must still exist")
        script=textwrap.dedent(match.group(1))
        actual='kmulti_inbox/Hobby-K0-Export-261202-113010.json'
        env=dict(os.environ,EVENT='workflow_dispatch',DISPATCH_CURRENT_UPLOAD=actual)
        good=subprocess.run([sys.executable,'-c',script],cwd=root,env=env,
                            capture_output=True,text=True,timeout=20)
        self.assertEqual(good.returncode,0,good.stderr)
        self.assertEqual(good.stdout.strip(),actual)
        for rejected in ('','kmulti_inbox/../unsafe.json','kmulti_inbox/does-not-exist.json'):
            env['DISPATCH_CURRENT_UPLOAD']=rejected
            bad=subprocess.run([sys.executable,'-c',script],cwd=root,env=env,
                               capture_output=True,text=True,timeout=20)
            self.assertNotEqual(bad.returncode,0,rejected)
            self.assertEqual(bad.stdout.strip(),'')

    def test_existing_hobby_source_capture_returns_real_owner_repair_without_fake_pass(self):
        """Run actual original workflow capture block with offline source owner stubs."""
        import os
        import re
        import shutil
        import subprocess
        import sys
        import textwrap
        root=Path(__file__).resolve().parents[2]
        workflow=(root/'.github/workflows/kmulti-portal-auto-intake.yml').read_text(encoding='utf-8')
        match=re.search(
            r"python - <<'PY_ORIGINAL_SHARED_SOURCE_OWNER'\n(.*?)\n          PY_ORIGINAL_SHARED_SOURCE_OWNER",
            workflow,re.S)
        self.assertIsNotNone(match)
        script=textwrap.dedent(match.group(1))
        batch='d5a29c664207ad95bf34b978a10d0cc795414db4a896f80b7765db1e6c9acf07'
        with tempfile.TemporaryDirectory() as work:
            temp=Path(work)
            files=[
                'kmulti_inbox/Hobby-K0-Export-261202-113010.json',
                'kmulti_research_orders/'+batch+'.json',
                'kmulti_research_requests/'+batch+'.json']
            for rel in files:
                (temp/rel).parent.mkdir(parents=True,exist_ok=True)
                shutil.copyfile(root/rel,temp/rel)
            (temp/'offline_writer_dev/portal_auto').mkdir(parents=True)
            source=temp/'offline_writer_dev/kmulti_shared_research_evidence.py'
            source.write_text(
                "class ResearchBlocked(ValueError): pass\n"
                "def document_evidence(*args, **kwargs):\n"
                "    raise ResearchBlocked('SOURCE_OWNER_RESEARCH_EXCERPT_MISMATCH')\n",
                encoding='utf-8')
            (temp/'offline_writer_dev/portal_auto/kmulti_primary_source_capture.py').write_text(
                "class CaptureBlocked(ValueError): pass\n"
                "def _retrieve_once(*args, **kwargs): return ''\n",encoding='utf-8')
            (temp/'offline_writer_dev/portal_auto/kmulti_source_owner_policy.py').write_text(
                "class SourceBlocked(ValueError): pass\n"
                "def approved_source_url(*args, **kwargs): return {}\n",encoding='utf-8')
            env=dict(os.environ,CURRENT_UPLOAD=files[0])
            blocked=subprocess.run([sys.executable,'-c',script],cwd=temp,env=env,
                                   capture_output=True,text=True,timeout=20)
            self.assertEqual(blocked.returncode,0,blocked.stderr)
            self.assertIn('KMULTI_ORIGINAL_SOURCE_OWNER_REPAIR_QUEUED_NO_AUTHOR_OR_QA_PASS',blocked.stdout)
            proof=temp/'kmulti_author_repairs'/(batch+'.json')
            self.assertTrue(proof.is_file())
            data=__import__('json').loads(proof.read_text(encoding='utf-8'))
            self.assertEqual(data['owner'],'KMULTI_HOBBY_SOURCE_OWNER')
            self.assertFalse(data['quality_approved'])
            self.assertFalse(data['publish_allowed'])
            self.assertFalse((temp/'kmulti_research_receipts'/(batch+'.json')).exists())
            self.assertFalse((temp/'kmulti_author_drafts'/(batch+'.json')).exists())
            # Positive owner handoff creates only a source excerpt receipt, not
            # an approved writer, QA or WordPress release.
            proof.unlink()
            source.write_text(
                "class ResearchBlocked(ValueError): pass\n"
                "def document_evidence(order, facts, **kwargs):\n"
                "    return {'status':'SOURCE_EXCERPTS_MATCHED_OFFLINE_NO_WRITER_RELEASE',"
                "'writer_can_run':False,'publish_allowed':False,'items':[{} for _ in facts]}\n",
                encoding='utf-8')
            success=subprocess.run([sys.executable,'-c',script],cwd=temp,env=env,
                                   capture_output=True,text=True,timeout=20)
            self.assertEqual(success.returncode,0,success.stderr)
            self.assertIn('KMULTI_ORIGINAL_SOURCE_OWNER_ACTUAL_EXCERPTS_MATCHED_SINGLE_CAPTURE',success.stdout)
            self.assertTrue((temp/'kmulti_research_receipts'/(batch+'.json')).is_file())
            self.assertFalse(proof.exists())
            self.assertFalse((temp/'kmulti_author_drafts'/(batch+'.json')).exists())

    def test_existing_hobby_author_repair_auto_reenters_exact_same_workflow(self):
        """Actual original GitHub handback shell, with mocked GitHub dispatch."""
        import json
        import os
        import shutil
        import subprocess
        import textwrap
        root=Path(__file__).resolve().parents[2]
        workflow=(root/'.github/workflows/kmulti-portal-auto-intake.yml').read_text(encoding='utf-8')
        start=workflow.index('          ORIGINAL_AUTHOR_RETURN="kmulti_author_drafts/')
        end=workflow.index('          if [ -s KMULTI_WORDPRESS_IMPORT.json ]; then',start)
        script=textwrap.dedent(workflow[start:end])
        syntax=subprocess.run(['/bin/bash','-n'],input=script,text=True,capture_output=True)
        self.assertEqual(syntax.returncode,0,syntax.stderr)
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp)
            bare=base/'remote.git'
            work=base/'work'
            binpath=base/'bin'
            work.mkdir()
            binpath.mkdir()
            def git(*args,cwd=work):
                done=subprocess.run(['git',*args],cwd=cwd,
                                    capture_output=True,text=True,timeout=15)
                self.assertEqual(done.returncode,0,done.stderr)
                return done.stdout.strip()
            git('init','--bare',str(bare),cwd=base)
            git('init','-b','k0-offline-rule-bindings-20261027')
            git('config','user.name','Existing owner test')
            git('config','user.email','existing-owner@example.invalid')
            git('remote','add','origin',str(bare))
            batch='d5a29c664207ad95bf34b978a10d0cc795414db4a896f80b7765db1e6c9acf07'
            original='kmulti_inbox/Hobby-K0-Export-261202-113010.json'
            source=work/original
            source.parent.mkdir()
            shutil.copyfile(root/original,source)
            manuscript=work/'kmulti_author_drafts'/(batch+'.json')
            manuscript.parent.mkdir()
            manuscript.write_text('{"same_original_author":"before"}')
            git('add','.')
            git('commit','-m','Original existing owner receipt')
            first=git('rev-parse','HEAD')
            git('push','-u','origin','HEAD')
            manuscript.write_text('{"same_original_author":"corrected real HTML"}')
            git('add','.')
            git('commit','-m','Original author actually repaired manuscript')
            git('push','origin','HEAD')
            curl=binpath/'curl'
            curl.write_text(
                "#!/usr/bin/env python3\nimport json,os,sys\n"
                "open(os.environ['FAKE_GITHUB_DISPATCH_FILE'],'w').write(json.dumps(sys.argv[1:]))\n",
                encoding='utf-8')
            curl.chmod(0o755)
            dispatch=base/'dispatch.json'
            env=dict(os.environ,
                     GITHUB_SHA=first,
                     GITHUB_REF_NAME='k0-offline-rule-bindings-20261027',
                     GITHUB_REPOSITORY='hallo-netizen/k0-multiportal',
                     ORIGINAL_GITHUB_TOKEN='local-test-only',
                     ORIGINAL_RESUME_ATTEMPT='0',
                     CURRENT_UPLOAD=original,
                     CURRENT_HOBBY_BATCH=batch,
                     FAKE_GITHUB_DISPATCH_FILE=str(dispatch),
                     GITHUB_STEP_SUMMARY=str(base / "step_summary"),
                     PATH=str(binpath)+os.pathsep+os.environ.get('PATH',''))
            def invoke():
                return subprocess.run(['/bin/bash','-e','-o','pipefail','-c',script],
                                      cwd=work,env=env,capture_output=True,
                                      text=True,timeout=20)
            positive=invoke()
            self.assertEqual(positive.returncode,0,positive.stderr)
            self.assertTrue(dispatch.is_file())
            args=json.loads(dispatch.read_text())
            self.assertIn('https://api.github.com/repos/hallo-netizen/k0-multiportal/actions/workflows/kmulti-portal-auto-intake.yml/dispatches',args)
            body=json.loads(args[args.index('-d')+1])
            self.assertEqual(body['inputs'],{'current_upload':original,'resume_attempt':'1'})
            self.assertEqual(body['ref'],env['GITHUB_REF_NAME'])
            # No author change: no new dispatch.
            dispatch.unlink()
            env['GITHUB_SHA']=git('rev-parse','HEAD')
            no_change=invoke()
            self.assertEqual(no_change.returncode,0,no_change.stderr)
            self.assertFalse(dispatch.exists())
            # Bounded recursion: a real author modification at attempt 3
            # never creates another workflow run.
            env['GITHUB_SHA']=first
            env['ORIGINAL_RESUME_ATTEMPT']='3'
            bounded=invoke()
            self.assertEqual(bounded.returncode,0,bounded.stderr)
            self.assertFalse(dispatch.exists())
            # A local update that was not successfully pushed is stale,
            # and must never dispatch over a newer owner.
            env['ORIGINAL_RESUME_ATTEMPT']='0'
            manuscript.write_text('{"same_original_author":"not pushed"}')
            git('add','.')
            git('commit','-m','Unpushed correction')
            stale=invoke()
            self.assertEqual(stale.returncode,0,stale.stderr)
            self.assertFalse(dispatch.exists())
            # A forged attempt counter fails closed.
            env['ORIGINAL_RESUME_ATTEMPT']='bad'
            malformed=invoke()
            self.assertNotEqual(malformed.returncode,0)
            self.assertFalse(dispatch.exists())

if __name__ == '__main__':unittest.main()