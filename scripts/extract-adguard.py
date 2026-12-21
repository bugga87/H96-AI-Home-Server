"""Extract only the expected regular AdGuard Home binary from a verified archive."""
from pathlib import Path
import shutil
import sys
import tarfile


def extract_binary(archive, output):
    with tarfile.open(archive, "r:gz") as tar:
        matches = [m for m in tar.getmembers()
                   if m.name in ("AdGuardHome/AdGuardHome", "./AdGuardHome/AdGuardHome")]
        if len(matches) != 1 or not matches[0].isfile():
            raise ValueError("Expected exactly one regular AdGuardHome binary")
        if not 0 < matches[0].size <= 256 * 1024 * 1024:
            raise ValueError("Unexpected binary size")
        with tar.extractfile(matches[0]) as src, Path(output).open("xb") as dst:
            shutil.copyfileobj(src, dst)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Usage: extract-adguard.py ARCHIVE OUTPUT")
    extract_binary(sys.argv[1], sys.argv[2])
