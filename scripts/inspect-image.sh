#!/usr/bin/env bash
# Read-only inspection of an uncompressed raw image.
set -euo pipefail
[[ $# == 1 && -f "$1" ]] || { echo "Usage: sudo bash $0 image.img" >&2; exit 2; }
[[ $EUID == 0 ]] || { echo "Root required for loop device" >&2; exit 2; }
image=$(realpath -- "$1")
sha256sum -- "$image"
loop=$(losetup --find --show --read-only --partscan "$image")
trap 'losetup -d "$loop"' EXIT
lsblk -o NAME,SIZE,TYPE,FSTYPE,PARTLABEL,RO "$loop"
fdisk -l "$loop"
