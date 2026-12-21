#!/usr/bin/env bash
# Explicit opt-in installer; default is plan only.
set -euo pipefail
cd "$(dirname "$(realpath "$0")")"
apply=0
modules=()
for arg in "$@"; do
 case "$arg" in
 --apply) apply=1;;
 --base|--docker|--samba|--monitor|--cockpit) modules+=("${arg#--}");;
 --help) echo "Usage: bash install.sh [--base] [--docker] [--samba] [--monitor] [--cockpit] [--apply]"; exit 0;;
 *) echo "Unknown option: $arg" >&2; exit 2;;
 esac
done
if (( ${#modules[@]} == 0 )); then modules=(base); fi
packages=()
for module in "${modules[@]}"; do
 case "$module" in
 base) packages+=(ca-certificates curl git jq python3);;
 docker) packages+=(docker.io);;
 samba) packages+=(samba);;
 monitor) packages+=(htop lm-sensors);;
 cockpit) packages+=(cockpit);;
 esac
done
printf 'Selected modules: %s\n' "${modules[*]}"
printf 'Packages: %s\n' "${packages[*]}"
(( apply )) || { echo "Plan only. Use --apply to install."; exit 0; }
[[ $EUID == 0 && $(uname -m) == aarch64 ]] || { echo "Root and ARM64 required" >&2; exit 1; }
. /etc/os-release
[[ ${ID:-} == debian || ${ID_LIKE:-} == *debian* ]] || { echo "Debian-based OS required" >&2; exit 1; }
bash scripts/preflight.sh
apt-get update
apt-get install --no-install-recommends "${packages[@]}"
echo "Packages installed. Service configuration is separate."
