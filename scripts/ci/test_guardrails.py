import pathlib
import shutil
import subprocess
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]

class Guardrails(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.tmp.name)
        for path in ('scripts/ci', 'scripts/audit', 'artifacts/reports', 'CordialMiners/Spec', 'CordialMiners/Foundation', 'targets/metta-il'):
            (self.root / path).mkdir(parents=True, exist_ok=True)
        for name in ('check_placeholders.py', 'check-import-order.py', 'check-policy.py'):
            shutil.copy(ROOT / 'scripts/ci' / name, self.root / 'scripts/ci' / name)
        shutil.copy(ROOT / 'scripts/audit/check-provenance.py', self.root / 'scripts/audit/check-provenance.py')
        (self.root / 'artifacts/reports/theorem_status.toml').write_text('schema_version = 1\n')
    def tearDown(self):
        self.tmp.cleanup()
    def check(self, script):
        return subprocess.run(['python3', str(self.root / script)], capture_output=True, text=True).returncode
    def test_placeholders_and_comments(self):
        p = self.root / 'CordialMiners/Foundation/Basic.lean'
        p.write_text('-- sorry\n/- axiom x : False -/\n')
        self.assertEqual(self.check('scripts/ci/check_placeholders.py'), 0)
        p.write_text('theorem bad : False := by sorry\n')
        self.assertNotEqual(self.check('scripts/ci/check_placeholders.py'), 0)
        p.write_text('axiom bad : False\n')
        self.assertNotEqual(self.check('scripts/ci/check_placeholders.py'), 0)
    def test_import_order(self):
        p = self.root / 'CordialMiners/Foundation/Basic.lean'
        p.write_text('import CordialMiners.Spec.Contract\n')
        self.assertNotEqual(self.check('scripts/ci/check-import-order.py'), 0)
        p.write_text('-- import CordialMiners.Spec.Contract\n')
        self.assertEqual(self.check('scripts/ci/check-import-order.py'), 0)
    def test_import_root_and_prelude(self):
        p = self.root / 'CordialMiners/Foundation/Basic.lean'
        for source in ('import CordialMiners\n', 'prelude import CordialMiners.Spec.Contract\n'):
            p.write_text(source)
            self.assertNotEqual(self.check('scripts/ci/check-import-order.py'), 0)

    def test_spec_policy(self):
        p = self.root / 'CordialMiners/Spec/Contract.lean'
        p.write_text('def run := 1\n')
        self.assertNotEqual(self.check('scripts/ci/check-policy.py'), 0)
        p.write_text('-- def run := 1\n')
        self.assertEqual(self.check('scripts/ci/check-policy.py'), 0)
    def test_provenance(self):
        p = self.root / 'targets/metta-il/generated.metta'
        p.write_text('; source-artifact: test\n')
        self.assertNotEqual(self.check('scripts/audit/check-provenance.py'), 0)
        p.write_text(''.join(f'; {key}: value\n' for key in ('source-artifact', 'source-digest', 'generator', 'proof-status', 'trusted-boundary')))
        self.assertEqual(self.check('scripts/audit/check-provenance.py'), 0)

if __name__ == '__main__':
    unittest.main()
