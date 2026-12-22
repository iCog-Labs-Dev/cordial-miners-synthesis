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

    def test_literal_boundaries(self):
        p = self.root / 'CordialMiners/Foundation/Basic.lean'
        for source in ("def ch := '\"'\ntheorem bad : False := by sorry\n", 'def s := s!"literal {by sorry}"\n', 'def s := s!"literal {let x := { a := 1 }; by sorry}"\n'):
            p.write_text(source)
            self.assertNotEqual(self.check('scripts/ci/check_placeholders.py'), 0, source)
        p.write_text('def s := s!"sorry {42}"\n')
        self.assertEqual(self.check('scripts/ci/check_placeholders.py'), 0)

    def test_axiom_exception_is_exact_and_root_qualified(self):
        p = self.root / 'CordialMiners/Foundation/Basic.lean'
        (self.root / 'artifacts/reports/theorem_status.toml').write_text(
            '[[trusted_boundary]]\npath = "CordialMiners/Foundation/Basic.lean"\ndeclaration = "Good.allowed"\nreason = "reviewed"\n')
        p.write_text('axiom _root_.Good.allowed : True\n')
        self.assertEqual(self.check('scripts/ci/check_placeholders.py'), 0)
        for source in ('namespace Bad\naxiom allowed : True\nend Bad\n', 'axiom _root_.Bad.allowed : True\n', 'namespace Bad\naxiom Good.allowed : True\nend Bad\n'):
            p.write_text(source)
            self.assertNotEqual(self.check('scripts/ci/check_placeholders.py'), 0, source)

    def test_provenance_empty_value_does_not_consume_next_line(self):
        p = self.root / 'targets/metta-il/generated.metta'
        keys = ('source-artifact', 'source-digest', 'generator', 'proof-status', 'trusted-boundary')
        for empty in keys:
            p.write_text(''.join(f'; {key}: {"" if key == empty else "value"}\n' for key in keys))
            self.assertNotEqual(self.check('scripts/audit/check-provenance.py'), 0, empty)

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
