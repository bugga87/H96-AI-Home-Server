#!/usr/bin/env python3
"""Verify local files against recorded upstream SHA-256; no downloads or writes."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

DEFAULT_MANIFEST = Path(__file__).resolve().parents[1] / "third_party" / "manifest.json"


def load_assets(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    if data["schema_version"] != 1:
        raise ValueError("Unsupported manifest schema")
    assets = data["assets"]
    names, ids = set(), set()
    for asset in assets:
        name, identifier = asset["filename"], asset["id"]
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", name):
            raise ValueError("Unsafe filename")
        if not re.fullmatch(r"[0-9a-f]{64}", asset["sha256"]):
            raise ValueError("Invalid SHA-256")
        if name in names or identifier in ids:
            raise ValueError("Duplicate manifest entry")
        names.add(name)
        ids.add(identifier)
    return assets


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def verify(directory, assets, allow_missing=False):
    failed = False
    checked = 0
    for asset in assets:
        path = directory / asset["filename"]
        if not path.is_file():
            print(f"MISSING  {path.name}")
            failed |= not allow_missing
            continue
        checked += 1
        try:
            ok = digest(path) == asset["sha256"]
        except OSError as exc:
            print(f"ERROR    {path.name}: {exc}")
            failed = True
            continue
        print(f"{'OK' if ok else 'MISMATCH'}  {path.name}")
        failed |= not ok
    if not checked:
        print("No files verified.")
        failed = True
    return 1 if failed else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    parser.add_argument("--id", action="append", help="Verify selected asset ID (repeatable)")
    parser.add_argument("--allow-missing", action="store_true", help="Allow incomplete local set; mismatches still fail")
    args = parser.parse_args()
    try:
        assets = load_assets(args.manifest)
        if args.id:
            known = {a["id"] for a in assets}
            if set(args.id) - known:
                raise ValueError("Unknown asset ID")
            assets = [a for a in assets if a["id"] in args.id]
        if not args.directory.is_dir():
            raise ValueError("Directory does not exist")
        return verify(args.directory, assets, args.allow_missing)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
