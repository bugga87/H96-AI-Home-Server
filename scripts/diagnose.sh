#!/usr/bin/env bash
# Read-only hardware inventory / Диагностика без записи на накопители
set -u
section(){ printf '\n=== %s ===\n' "$1"; }
section Kernel; uname -a
section OS; cat /etc/os-release
section Board; for f in /proc/device-tree/model /proc/device-tree/compatible; do if [ -r "$f" ]; then tr '\000' '\n' < "$f"; fi; done
section Memory; free -h
section Storage; lsblk -o NAME,SIZE,TYPE,FSTYPE,MOUNTPOINTS
section Network; ip -br link
section Accelerators; ls -l /dev/accel /dev/dri /dev/rknpu* 2>/dev/null || true
section Kernel-config; if [ -r "/boot/config-$(uname -r)" ]; then grep -Ei 'ROCKET|RKNPU|DRM_ACCEL' "/boot/config-$(uname -r)" || true; elif [ -r /proc/config.gz ]; then zcat /proc/config.gz | grep -Ei 'ROCKET|RKNPU|DRM_ACCEL' || true; fi
section Device-tree; find /proc/device-tree -iname '*npu*' 2>/dev/null || true
section Temperature; for f in /sys/class/thermal/thermal_zone*/temp; do [ ! -r "$f" ] || printf '%s: %s mC\n' "$f" "$(cat "$f")"; done
section Driver-logs; dmesg 2>/dev/null | grep -Ei 'rocket|rknpu|npu|iommu' || true
