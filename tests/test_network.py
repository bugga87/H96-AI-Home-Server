"""Safe CLI tests; no physical Ethernet hardware required."""
import pathlib
import subprocess
import unittest

SCRIPT = pathlib.Path(__file__).resolve().parents[1] / "scripts" / "check-network.sh"


class NetworkCliTests(unittest.TestCase):
    def run_script(self, *args):
        return subprocess.run(
            ["bash", str(SCRIPT), *args],
            text=True,
            capture_output=True,
            timeout=10,
        )

    def test_help(self):
        result = self.run_script("--help")
        self.assertEqual(result.returncode, 0)
        self.assertIn("Usage:", result.stdout)

    def test_invalid_interface(self):
        result = self.run_script("../invalid")
        self.assertEqual(result.returncode, 2)
        self.assertIn("Unknown interface", result.stderr)

    def test_multiple_arguments(self):
        self.assertEqual(self.run_script("eth0", "eth1").returncode, 2)

    def test_loopback_rejected(self):
        result = self.run_script("lo")
        self.assertEqual(result.returncode, 2)
        self.assertIn("Not a wired Ethernet", result.stderr)


if __name__ == "__main__":
    unittest.main()
