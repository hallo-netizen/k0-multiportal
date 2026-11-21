import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from kmulti_current_upload import select_current_upload,guard_git_diff,UploadBlocked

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
    def test_different_noninbox_files_do_not_override_current(self):
        self.assertEqual(select_current_upload(['kmulti_inbox/real-upload.json','README.md'],self.root),
                         'kmulti_inbox/real-upload.json')

if __name__ == '__main__':unittest.main()