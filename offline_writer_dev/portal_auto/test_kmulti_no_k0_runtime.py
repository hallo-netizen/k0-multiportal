"""Prove active K-Multi workflows and Python sources never import K0 code.

Historical archived source is excluded from executable K-Multi scope.
This is a regression test for code isolation, NOT article quality approval.
"""
from pathlib import Path
import ast
import unittest

ROOT=Path(__file__).resolve().parents[2]
WORKFLOWS=ROOT/'.github/workflows'
SOURCE_ROOTS=(ROOT/'offline_writer_dev',ROOT/'offline_rules')
FORBIDDEN=('original_engine_verified','k0_wp_upload','k0_full_rules',
           'k0_production_gate','k0_writer_station','k0_portal_resolver')

class NoK0Runtime(unittest.TestCase):
    def test_all_active_kmulti_workflows_avoid_old_code(self):
        scripts=sorted(WORKFLOWS.glob('kmulti-*.yml'))
        self.assertGreaterEqual(len(scripts),6)
        for script in scripts:
            text=script.read_text(encoding='utf-8')
            for term in FORBIDDEN:
                self.assertNotIn(term,text,
                    'Forbidden old implementation named in active workflow: '+script.name)

    def test_all_native_kmulti_python_imports_exclude_k0(self):
        inspected=0
        for root in SOURCE_ROOTS:
            for file in root.rglob('*.py'):
                if 'original_engine_verified' in file.parts or file.name==Path(__file__).name:
                    continue
                inspected+=1
                tree=ast.parse(file.read_text(encoding='utf-8'),filename=str(file))
                for node in ast.walk(tree):
                    if isinstance(node,ast.Import):
                        names=[a.name for a in node.names]
                    elif isinstance(node,ast.ImportFrom):
                        names=[node.module or '']
                    else:continue
                    for name in names:
                        if any(term in name.split('.') for term in FORBIDDEN):
                            self.fail('Native K-Multi imported old code in '+str(file)+': '+name)
        self.assertGreaterEqual(inspected,40)

    def test_hobby_quality_owner_no_longer_reads_legacy_engine(self):
        from pathlib import Path
        source=(ROOT/'offline_writer_dev/hobby_rule_profile_preflight.py').read_text(encoding='utf-8')
        self.assertNotIn('HERE / "original_engine_verified"',source)
        self.assertNotIn('VERIFIED_K0_REFERENCE_DIRECTORY_MISSING',source)
        self.assertNotIn('OLD_K0_REFERENCE_INCOMPLETE',source)

if __name__=='__main__':
    unittest.main()
