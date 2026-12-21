#!/usr/bin/env bash
set -euo pipefail
umask 077
[[ $# == 1 && -d "$1" ]] || { echo "Usage: sudo bash $0 existing-backup-directory" >&2; exit 2; }
[[ $EUID == 0 ]] || { echo "Root required" >&2; exit 2; }
dest=$(realpath -- "$1")
out=$(mktemp "$dest/h96-config-XXXXXXXX.tar.gz")
trap 'rm -f -- "$out"' EXIT
paths=()
for p in etc/armbian-release etc/os-release etc/hostname etc/fstab etc/systemd/system etc/samba etc/docker; do
 [[ ! -e "/$p" ]] || paths+=("$p")
done
tar -C / -czf "$out" "${paths[@]}"
sha256sum "$out" > "$out.sha256"
trap - EXIT
printf 'Private configuration archive: %s\n' "$out"
echo "Not a full disk or application-data backup. May contain secrets."
