#!/usr/bin/env bash
set -euo pipefail
[[ $(uname -m) == aarch64 ]] || { echo "Expected ARM64 target"; exit 1; }
. /etc/os-release
printf 'OS: %s\n' "${PRETTY_NAME:-unknown}"
awk '/MemTotal/ {printf "RAM: %.0f MiB\n",$2/1024}' /proc/meminfo
df -h /
command -v docker >/dev/null && docker --version || echo "Docker not installed"
command -v docker >/dev/null && docker compose version || echo "Compose unavailable"
echo "Preflight only; no changes made."
