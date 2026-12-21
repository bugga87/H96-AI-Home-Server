#!/usr/bin/env bash
# Install a single pinned, locally downloaded service. Never start or enable it.
set -euo pipefail
cd "$(dirname "$(realpath "$0")")/.."
usage() { echo "Usage: bash scripts/install-service.sh {torrserver|adguardhome} DOWNLOAD_DIR [--apply]"; }
if [[ ${1:-} == --help ]]; then usage; exit 0; fi
if (( $# < 2 || $# > 3 )); then usage >&2; exit 2; fi
service=$1
downloads=$(realpath -e -- "$2")
apply=${3:-}
[[ -z $apply || $apply == --apply ]] || { usage >&2; exit 2; }
[[ -d $downloads ]] || { echo "Download directory required" >&2; exit 2; }
case "$service" in
 torrserver) asset=TorrServer-linux-arm64; binary=TorrServer;;
 adguardhome) asset=AdGuardHome_linux_arm64.tar.gz; binary=AdGuardHome;;
 *) usage >&2; exit 2;;
esac
dest=/usr/local/lib/h96-server/$binary
unit=/etc/systemd/system/h96-$service.service
printf 'Service: %s\nAsset: %s\nBinary: %s\nUnit: %s\n' "$service" "$asset" "$dest" "$unit"
if [[ -z $apply ]]; then
    echo "Plan only; no installation. Use --apply after hardware acceptance."
    exit 0
fi
[[ $EUID == 0 && $(uname -m) == aarch64 ]] || { echo "Root and ARM64 required" >&2; exit 1; }
[[ -d /run/systemd/system ]] || { echo "Running systemd required" >&2; exit 1; }
[[ ! -e $dest && ! -L $dest && ! -e $unit && ! -L $unit ]] || { echo "Existing installation; refusing overwrite" >&2; exit 1; }
umask 077
stage=$(mktemp -d)
trap 'rm -rf -- "$stage"' EXIT
cp -- "$downloads/$asset" "$stage/$asset"
python3 scripts/verify-assets.py "$stage" --id "$service"
if [[ $service == adguardhome ]]; then
    # Extract only the expected regular file, never archive paths or links.
    python3 scripts/extract-adguard.py "$stage/$asset" "$stage/$binary"
else
    cp -- "$stage/$asset" "$stage/$binary"
fi
install -d -m 0755 /usr/local/lib/h96-server /etc/h96-server
install -m 0755 "$stage/$binary" "$dest"
install -m 0644 "services/systemd/h96-$service.service" "$unit"
systemctl daemon-reload
printf 'Installed but NOT started or enabled. Review: systemctl cat h96-%s.service\n' "$service"
