#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# Generalized from the H96 Max M9 backup utility, 2026-12-22.
"""Read-only, resumable Android TV box eMMC backup over ADB/Base64.

For authorized rooted Android devices with a confirmed MMC block device. Python 3.11+.
The eMMC user area is imaged with Android running: NOT a consistent offline snapshot.
Does not read RPMB or write/restore any device partitions.
"""
import argparse
import base64
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import time

MIB = 1024 * 1024
CHUNK = 256 * MIB
CID_PATH = ""
WS = b" \t\r\n"
ADB = []
READ_SIZE = MIB


def remote(command):
    return subprocess.check_output(
        ADB + ["shell", "-T", "su -c '" + command + "'"],
        stderr=subprocess.PIPE, timeout=60,
    ).decode("ascii", errors="replace").strip()


def remote_sha(command):
    result = remote(command)
    match = re.fullmatch(r"([0-9a-fA-F]{64})\s+\S+", result)
    if not match:
        raise RuntimeError("Unexpected device hash response: " + result)
    return match.group(1).lower()


def atom_json(path, value):
    tmp = path.with_name(path.name + ".tmp")
    with tmp.open("w", encoding="utf-8") as f:
        json.dump(value, f, indent=2)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def hash_file(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def read_chunk(block, out, start, length, full_size):
    # Most chunks use 1 MiB blocks; an MMC can have a sector-aligned tail.
    if start % 512 or length % 512 or length <= 0:
        raise ValueError("Unaligned read")
    unit = math.gcd(math.gcd(MIB, length), start)
    command = (
        f"dd if=/dev/block/{block} bs={unit} skip={start // unit} "
        f"count={length // unit} 2>/dev/null | base64"
    )
    count = 0
    digest = hashlib.sha256()
    tail = b""
    padded = False
    last_progress = 0.0
    with tempfile.TemporaryFile() as err:
        proc = subprocess.Popen(
            ADB + ["shell", "-T", "su -c '" + command + "'"],
            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=err,
        )
        try:
            assert proc.stdout is not None
            while raw := proc.stdout.read(READ_SIZE):
                data = tail + raw.translate(None, WS)
                if padded and data:
                    raise RuntimeError("Extra Base64 data after padding")
                boundary = len(data) // 4 * 4
                tail = data[boundary:]
                if boundary:
                    encoded = data[:boundary]
                    decoded = base64.b64decode(encoded, validate=True)
                    if b"=" in encoded:
                        padded = True
                    count += len(decoded)
                    if count > length:
                        raise RuntimeError("Source returned more bytes than requested")
                    out.write(decoded)
                    digest.update(decoded)
                    now = time.monotonic()
                    if now - last_progress >= 1:
                        print(
                            f"\r{block}: {(start + count) / MIB:,.1f} / "
                            f"{full_size / MIB:,.1f} MiB  "
                            f"({100 * (start + count) / full_size:5.1f}%)",
                            end="", flush=True,
                        )
                        last_progress = now
            code = proc.wait()
            if code or tail or count != length:
                err.seek(0)
                detail = err.read(2000).decode(errors="replace").strip()
                raise RuntimeError(
                    f"ADB exit={code}, got {count:,} / {length:,} bytes. {detail}"
                )
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait()
            if proc.stdout is not None:
                proc.stdout.close()
    return digest.hexdigest()


def check_completed(path, state, expected):
    if path.stat().st_size != expected:
        raise RuntimeError("Existing completed image has wrong size: " + str(path))
    wanted = state.get("final_sha256")
    if not wanted or hash_file(path) != wanted:
        raise RuntimeError("Existing completed image has no valid recorded SHA-256: " + str(path))
    print("Verified existing image:", path.name)
    return wanted


def write_image(folder, identity, block, name, size, source_sha=None, prefix_sha=None):
    target = folder / name
    partial = folder / (name + ".part")
    checkpoint = folder / (name + ".checkpoint.json")
    expected = {"format": 1, "identity": identity, "block": block, "size": size,
                "chunk_size": CHUNK, "chunks": []}
    if checkpoint.exists():
        state = json.loads(checkpoint.read_text(encoding="utf-8"))
        for key in ("format", "identity", "block", "size", "chunk_size"):
            if state.get(key) != expected[key]:
                raise RuntimeError("Checkpoint does not match this device: " + str(checkpoint))
    else:
        if target.exists() or partial.exists():
            raise RuntimeError("Existing file without checkpoint; refusing overwrite: " + name)
        state = expected
        # Reserve a fresh output and record its identity.
        with partial.open("xb"):
            pass
        atom_json(checkpoint, state)

    if target.exists():
        if partial.exists():
            raise RuntimeError("Both partial and completed image exist; refusing overwrite")
        digest = check_completed(target, state, size)
        if prefix_sha:
            with target.open("rb") as f:
                if hashlib.sha256(f.read(4096)).hexdigest() != prefix_sha:
                    raise RuntimeError("Completed image prefix differs from current source")
        return digest
    if not partial.exists():
        raise RuntimeError("The checkpoint exists but its partial file is missing")

    # Verify already committed chunks before resuming; discard only an uncommitted tail.
    offset = 0
    with partial.open("r+b") as f:
        for record in state["chunks"]:
            amount = min(CHUNK, size - offset)
            if amount <= 0 or record["offset"] != offset or record["size"] != amount:
                raise RuntimeError("Invalid checkpoint layout")
            digest = hashlib.sha256()
            left = amount
            while left:
                data = f.read(min(left, READ_SIZE))
                if not data:
                    raise RuntimeError("Incomplete committed chunk in partial file")
                digest.update(data)
                left -= len(data)
            if digest.hexdigest() != record["sha256"]:
                raise RuntimeError("Previously saved chunk failed SHA-256; refusing resume")
            offset += amount
        if offset:
            print(f"Resume {name} from {offset / MIB:,.1f} MiB")
        f.seek(offset)
        f.truncate()
        remaining = size - offset
        if shutil.disk_usage(folder).free < remaining + 512 * MIB:
            raise RuntimeError("Not enough free space for remaining image plus 512 MiB reserve")

        while offset < size:
            amount = min(CHUNK, size - offset)
            for attempt in range(1, 4):
                f.seek(offset)
                f.truncate()
                try:
                    if attempt > 1:
                        # Reconnect only to the same specified device; verify eMMC CID.
                        if re.fullmatch(r".+:\d+", ADB[2]):
                            subprocess.run(ADB[:1] + ["connect", ADB[2]], timeout=20,
                                           check=False, capture_output=True)
                        if device_identity() != identity:
                            raise RuntimeError("eMMC identity changed")
                    digest = read_chunk(block, f, offset, amount, size)
                    f.flush()
                    os.fsync(f.fileno())
                    break
                except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
                    print(f"\nChunk failed (attempt {attempt}/3): {exc}", flush=True)
                    f.seek(offset)
                    f.truncate()
                    if attempt == 3:
                        raise
                    time.sleep(2)
            state["chunks"].append({"offset": offset, "size": amount, "sha256": digest})
            offset += amount
            atom_json(checkpoint, state)
            print(f"\r{block}: {offset / MIB:,.1f} / {size / MIB:,.1f} MiB "
                  f"({offset / size * 100:5.1f}%)", end="", flush=True)
        print()

    if partial.stat().st_size != size:
        raise RuntimeError("Final size mismatch")
    if prefix_sha:
        with partial.open("rb") as f:
            if hashlib.sha256(f.read(4096)).hexdigest() != prefix_sha:
                raise RuntimeError("Initial 4096 bytes do not match device SHA-256")
    print("Calculating file SHA-256:", name, flush=True)
    final_hash = hash_file(partial)
    if source_sha and final_hash != source_sha:
        raise RuntimeError("Device / local SHA-256 mismatch; image not marked complete")
    state["final_sha256"] = final_hash
    atom_json(checkpoint, state)
    if target.exists():
        raise RuntimeError("Destination appeared; refusing overwrite")
    partial.rename(target)
    print(f"OK: {name} | {size:,} bytes | {final_hash}", flush=True)
    return final_hash


def list_mmc():
    """Only whole MMC/SD devices, with exact size; never infer eMMC from index."""
    result = []
    for block in remote("ls /sys/class/block").split():
        if not re.fullmatch(r"mmcblk[0-9]+", block):
            continue
        kind = remote(f"cat /sys/class/block/{block}/device/type")
        size = int(remote(f"cat /sys/class/block/{block}/size")) * 512
        result.append((block, kind, size))
    return result


def device_identity():
    cid = remote(f"cat {CID_PATH}")
    if not re.fullmatch(r"[a-fA-F0-9]{32}", cid):
        raise RuntimeError("Cannot confirm eMMC CID; no imaging started")
    # Keep a local fingerprint rather than the raw hardware identifier.
    return hashlib.sha256(cid.lower().encode("ascii")).hexdigest()


def main():
    global CID_PATH
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--device", required=True, help="exact serial from adb devices")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--list", action="store_true", help="show MMC/SD types and capacities only")
    mode.add_argument("--disk", help="confirmed whole eMMC name, e.g. mmcblk2 (not a partition)")
    parser.add_argument("--expect-bytes", type=int, help="exact capacity reported by --list")
    parser.add_argument("--out", type=Path, help="private output directory outside the Git checkout")
    args = parser.parse_args()
    adb = shutil.which("adb")
    if not adb:
        raise RuntimeError("ADB executable not found in PATH")
    ADB[:] = [adb, "-s", args.device]
    if "uid=0(root)" not in remote("id"):
        raise RuntimeError("Root access is required and has not been granted")
    disks = list_mmc()
    if args.list:
        for block, kind, size in disks:
            print(f"{block}  type={kind}  bytes={size}  GiB={size / 1024**3:.3f}")
        if not disks:
            print("No MMC/SD block devices reported")
        return 0
    if not re.fullmatch(r"mmcblk[0-9]+", args.disk):
        raise RuntimeError("Specify a whole mmcblkN device, not a path or partition")
    if args.out is None or args.expect_bytes is None:
        parser.error("--disk requires --out and --expect-bytes")
    if (args.disk, "MMC", args.expect_bytes) not in disks or args.expect_bytes < 4096 or args.expect_bytes % 512:
        raise RuntimeError("Selected device is not MMC or does not match the confirmed exact size")
    # Reject output inside this checkout, regardless of the current directory.
    folder = args.out.resolve()
    checkout = Path(__file__).resolve().parent.parent
    if (checkout / ".git").exists() and (folder == checkout or checkout in folder.parents):
        raise RuntimeError("Keep images outside the Git checkout")
    folder.mkdir(parents=True, exist_ok=True)
    CID_PATH = f"/sys/class/block/{args.disk}/device/cid"
    identity = device_identity()
    names = set(remote("ls /sys/class/block").split())
    parts = []
    for suffix in ("boot0", "boot1"):
        block = args.disk + suffix
        if block not in names:
            print(f"WARNING: {block} is not exposed; that area will not be backed up")
            continue
        size = int(remote(f"cat /sys/class/block/{block}/size")) * 512
        if size <= 0:
            raise RuntimeError("Invalid boot area size")
        parts.append((block, f"emmc_{suffix}.img", size))
    parts.append((args.disk, "emmc_full.img", args.expect_bytes))
    print("READ ONLY. Android is running; live userdata may be inconsistent.")
    print("Output:", folder)
    print("Do not start a second copy of this script, use the box, reboot it, or let the PC sleep.")
    prefix = remote_sha(f"head -c 4096 /dev/block/{args.disk} | sha256sum")
    hashes = []
    for block, name, size in parts:
        source_sha = remote_sha(f"sha256sum /dev/block/{block}") if "boot" in block else None
        digest = write_image(folder, identity, block, name, size,
                             source_sha=source_sha,
                             prefix_sha=prefix if block == args.disk else None)
        # Recheck source boot-area hashes even when an existing image was resumed.
        if source_sha and digest != source_sha:
            raise RuntimeError("Boot image differs from current source")
        hashes.append(f"{digest}  {name}\n")
    # Only update our derived manifest after every image is verified.
    manifest = folder / "emmc_SHA256SUMS.txt"
    tmp = folder / "emmc_SHA256SUMS.txt.tmp"
    tmp.write_text("".join(hashes), encoding="ascii")
    os.replace(tmp, manifest)
    print("\nAll selected images have expected lengths and recorded file checksums.")
    print("Exposed boot areas and the first 4096 bytes of eMMC match source hashes.")
    print("Main eMMC image is a live read, NOT an offline snapshot; restoration is not tested.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\nInterrupted. Re-run the same command to resume the committed chunks.",
              file=sys.stderr)
        sys.exit(130)
    except Exception as exc:
        print("\nSTOP:", exc, "\nDo not flash. Keep all existing files.", file=sys.stderr)
        sys.exit(1)
