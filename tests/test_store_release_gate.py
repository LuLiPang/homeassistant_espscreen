"""Private source-only release gate, no runtime or publication authority."""
import importlib.util
from pathlib import Path
import unittest
ROOT = Path(__file__).resolve().parents[1]
class StoreGate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location('store_gate', ROOT/'tools/store_release_gate.py')
        assert spec is not None and spec.loader is not None
        cls.gate = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.gate)
    def test_distribution_policy_and_disabled_actions_are_checked(self):
        self.gate.check_distribution(ROOT)
    def test_policy_cannot_invent_a_ref(self):
        import tempfile
        from unittest.mock import patch
        real = Path.read_text
        def altered(path, *args, **kwargs):
            value = real(path, *args, **kwargs)
            if path.name == 'store_policy.py':
                return value.replace('FIRMWARE_POLICY = None', "FIRMWARE_POLICY = ('https://example.invalid/fork', 'main')")
            return value
        with patch.object(Path, 'read_text', altered):
            with self.assertRaisesRegex(ValueError, 'firmware policy'):
                self.gate.check_distribution(ROOT)
    def test_publication_is_always_refused(self):
        with self.assertRaisesRegex(ValueError, 'publication'):
            self.gate.publication_guard('publish')
    def test_local_only_action_is_admitted(self):
        self.gate.publication_guard('check')
    def test_wrong_commit_refused(self):
        with self.assertRaisesRegex(ValueError, 'commit'):
            self.gate.check(ROOT, '0'*40)
    def test_copy_profile_rejects_remote_or_wildcard(self):
        for value in ('COPY --from=x /app /app', 'COPY *.txt /app', 'ADD https://example.invalid/x /app'):
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.gate.copy_sources(value)
    def test_copy_profile_accepts_exact_packaging(self):
        self.assertEqual(self.gate.copy_sources('COPY app /app'), ['app'])
