import importlib.util
import io
from pathlib import Path
import subprocess
import tarfile
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("extract_adguard", ROOT / "scripts/extract-adguard.py")
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)


class ServiceTests(unittest.TestCase):
    def plan(self, *args):
        return subprocess.run(["bash", str(ROOT / "scripts/install-service.sh"), *args],
                              capture_output=True, text=True, timeout=10)

    def test_plans(self):
        for service in ("torrserver", "adguardhome"):
            with self.subTest(service=service):
                r = self.plan(service, str(ROOT))
                self.assertEqual(r.returncode, 0)
                self.assertIn("Plan only", r.stdout)

    def test_unknown_service(self):
        self.assertEqual(self.plan("unknown", str(ROOT)).returncode, 2)

    def test_unknown_option(self):
        self.assertEqual(self.plan("torrserver", str(ROOT), "--wrong").returncode, 2)

    def test_extract_only_expected_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            archive = Path(tmp) / "asset.tar.gz"
            output = Path(tmp) / "binary"
            with tarfile.open(archive, "w:gz") as tar:
                for name, data in [("AdGuardHome/AdGuardHome", b"test"), ("../escape", b"no")]:
                    info = tarfile.TarInfo(name)
                    info.size = len(data)
                    tar.addfile(info, io.BytesIO(data))
            MOD.extract_binary(archive, output)
            self.assertEqual(output.read_bytes(), b"test")
            self.assertEqual(len(list(Path(tmp).iterdir())), 2)

    def test_reject_symlink(self):
        with tempfile.TemporaryDirectory() as tmp:
            archive = Path(tmp) / "asset.tar.gz"
            with tarfile.open(archive, "w:gz") as tar:
                info = tarfile.TarInfo("AdGuardHome/AdGuardHome")
                info.type = tarfile.SYMTYPE
                info.linkname = "/etc/passwd"
                tar.addfile(info)
            with self.assertRaises(ValueError):
                MOD.extract_binary(archive, Path(tmp) / "binary")

    def test_units_loopback_and_limits(self):
        for name in ("torrserver", "adguardhome"):
            unit = (ROOT / f"services/systemd/h96-{name}.service").read_text()
            self.assertIn("127.0.0.1", unit)
            self.assertIn("DynamicUser=yes", unit)
            self.assertIn("MemoryMax=", unit)
            self.assertIn("NoNewPrivileges=yes", unit)
