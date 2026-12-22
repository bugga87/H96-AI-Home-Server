# SPDX-License-Identifier: GPL-3.0-only
"""Offline tests; no physical Android device required."""
import base64
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location(
    "backup_emmc", Path(__file__).resolve().parents[1] / "scripts" / "backup-emmc.py"
)
backup = importlib.util.module_from_spec(spec)
spec.loader.exec_module(backup)


class FakeProcess:
    def __init__(self, data):
        self.stdout = io.BytesIO(data)

    def poll(self):
        return 0

    def wait(self):
        return 0


class BackupTests(unittest.TestCase):
    def setUp(self):
        self.data = bytes(range(256)) * (backup.MIB // 256)
        self.sha = hashlib.sha256(self.data).hexdigest()

    def process(self, data):
        # Emulate the exact CR/LF transport problem seen on the TV box.
        return FakeProcess(base64.encodebytes(data).replace(b"\n", b"\r\n"))

    def test_base64_with_crlf_and_buffer_boundaries(self):
        out = io.BytesIO()
        with patch.object(backup, "READ_SIZE", 100003), patch.object(
            backup.subprocess, "Popen", return_value=self.process(self.data)
        ) as popen:
            result = backup.read_chunk("mmcblk5", out, 0, len(self.data), len(self.data))
        self.assertEqual(self.data, out.getvalue())
        self.assertEqual(self.sha, result)
        self.assertIn("if=/dev/block/mmcblk5", popen.call_args.args[0][-1])
        self.assertNotIn("of=/dev/", popen.call_args.args[0][-1])

    def test_sector_aligned_tail(self):
        tail = self.data[:1536]
        with patch.object(backup.subprocess, "Popen", return_value=self.process(tail)) as popen:
            result = backup.read_chunk("mmcblk0", io.BytesIO(), backup.MIB, len(tail),
                                       backup.MIB + len(tail))
        self.assertEqual(result, hashlib.sha256(tail).hexdigest())
        command = popen.call_args.args[0][-1]
        self.assertIn("bs=512 skip=2048 count=3", command)

    def test_short_read_fails(self):
        with patch.object(backup.subprocess, "Popen",
                          return_value=self.process(self.data[:512])):
            with self.assertRaises(RuntimeError):
                backup.read_chunk("mmcblk0", io.BytesIO(), 0, len(self.data), len(self.data))

    def test_checkpoint_resume_with_uncommitted_tail(self):
        data = self.data + self.data
        wanted = hashlib.sha256(data).hexdigest()
        with tempfile.TemporaryDirectory() as root:
            folder = Path(root)
            state = {"format": 1, "identity": "fake", "block": "mmcblk0",
                     "size": len(data), "chunk_size": backup.MIB,
                     "chunks": [{"offset": 0, "size": backup.MIB, "sha256": self.sha}]}
            (folder / "test.img.checkpoint.json").write_text(json.dumps(state), encoding="utf-8")
            (folder / "test.img.part").write_bytes(self.data + b"uncommitted")
            with patch.object(backup, "CHUNK", backup.MIB), patch.object(
                backup.subprocess, "Popen", return_value=self.process(self.data)
            ):
                result = backup.write_image(folder, "fake", "mmcblk0", "test.img", len(data),
                                            source_sha=wanted)
                self.assertEqual(result, wanted)
                self.assertEqual((folder / "test.img").read_bytes(), data)
                self.assertEqual(backup.write_image(folder, "fake", "mmcblk0", "test.img",
                                                    len(data)), wanted)

    def test_existing_untracked_file_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as root:
            folder = Path(root)
            target = folder / "existing.img"
            target.write_bytes(b"keep")
            with self.assertRaises(RuntimeError):
                backup.write_image(folder, "fake", "mmcblk0", target.name, backup.MIB)
            self.assertEqual(target.read_bytes(), b"keep")

    def test_mmc_inventory_does_not_confuse_sd_or_partitions(self):
        answers = {"ls /sys/class/block": "mmcblk0\nmmcblk0p1\nmmcblk0boot0\nmmcblk1\nsda",
                   "cat /sys/class/block/mmcblk0/device/type": "MMC",
                   "cat /sys/class/block/mmcblk0/size": "8192",
                   "cat /sys/class/block/mmcblk1/device/type": "SD",
                   "cat /sys/class/block/mmcblk1/size": "2048"}
        with patch.object(backup, "remote", side_effect=answers.__getitem__):
            self.assertEqual(backup.list_mmc(), [("mmcblk0", "MMC", 4194304),
                                                ("mmcblk1", "SD", 1048576)])


if __name__ == "__main__":
    unittest.main()
