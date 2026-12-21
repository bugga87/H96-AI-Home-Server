import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "verify-assets.py"
SPEC = importlib.util.spec_from_file_location("verify_assets", SCRIPT)
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)


class AssetTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name)
        self.entry = {"id": "test", "filename": "test.bin",
                      "sha256": hashlib.sha256(b"test").hexdigest()}

    def test_correct_hash(self):
        (self.directory / "test.bin").write_bytes(b"test")
        self.assertEqual(MOD.verify(self.directory, [self.entry]), 0)

    def test_mismatch(self):
        (self.directory / "test.bin").write_bytes(b"wrong")
        self.assertEqual(MOD.verify(self.directory, [self.entry], True), 1)

    def test_no_files(self):
        self.assertEqual(MOD.verify(self.directory, [self.entry], True), 1)

    def test_incomplete(self):
        (self.directory / "test.bin").write_bytes(b"test")
        other = dict(self.entry, filename="other.bin", id="other")
        self.assertEqual(MOD.verify(self.directory, [self.entry, other]), 1)
        self.assertEqual(MOD.verify(self.directory, [self.entry, other], True), 0)

    def test_unsafe_filename(self):
        path = self.directory / "manifest.json"
        path.write_text(json.dumps({"schema_version": 1,
                                    "assets": [dict(self.entry, filename="../test.bin")]}))
        with self.assertRaises(ValueError):
            MOD.load_assets(path)

    def test_repository_manifest(self):
        self.assertGreaterEqual(len(MOD.load_assets(MOD.DEFAULT_MANIFEST)), 8)
