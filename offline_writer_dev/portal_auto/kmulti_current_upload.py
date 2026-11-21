"""Choose ONLY an actually newly added JSON from the current GitHub push.
No old GitHub run, no fixture substitution, no default batch. No K0 call.
"""
from __future__ import annotations
import re
from pathlib import Path

FILENAME=re.compile(r"kmulti_inbox/[A-Za-z0-9][A-Za-z0-9_.-]{0,119}\.json\Z")

class UploadBlocked(ValueError): pass


def select_current_upload(added_paths, repo_root):
    """Return None for code-only commits (no upload); forbid 2+ and unsafe names."""
    if not isinstance(added_paths,list):
        raise UploadBlocked('CURRENT_GITHUB_COMMIT_CHANGED_FILES_INVALID')
    matched=[str(x) for x in added_paths if str(x).startswith('kmulti_inbox/')]
    if not matched:
        return None
    if len(matched)!=1:
        raise UploadBlocked('REQUIRE_EXACTLY_ONE_FRESH_WORDPRESS_UPLOAD')
    rel=matched[0]
    if not FILENAME.fullmatch(rel):
        raise UploadBlocked('UNSAFE_WORDPRESS_UPLOAD_PATH')
    path=Path(repo_root)/rel
    if not path.is_file() or path.is_symlink():
        raise UploadBlocked('FRESH_WORDPRESS_UPLOAD_NOT_REGULAR_FILE')
    return rel


def guard_git_diff(before, after):
    import subprocess
    if not re.fullmatch('[0-9a-f]{40}',str(before)) or not re.fullmatch('[0-9a-f]{40}',str(after)):
        raise UploadBlocked('INVALID_CURRENT_GITHUB_COMMIT_BOUNDARY')
    run=subprocess.run(['git','diff','--name-only','--diff-filter=A',before,after,'--','kmulti_inbox/*.json'],
                       check=False,capture_output=True,text=True,timeout=15)
    if run.returncode!=0:
        raise UploadBlocked('CURRENT_GITHUB_DIFF_NOT_AVAILABLE')
    return run.stdout.splitlines()