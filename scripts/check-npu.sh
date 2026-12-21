#!/usr/bin/env bash
set -u
echo "Kernel: $(uname -r)"
for p in /dev/accel/accel* /dev/rknpu*; do
  [[ -e "$p" ]] || continue
  ls -l "$p"
done
for p in /sys/class/accel/accel*/device/driver /sys/class/misc/rknpu/device/driver; do
  [[ -e "$p" ]] && readlink -f "$p"
done
if [[ -r /boot/config-$(uname -r) ]]; then
  grep -Ei 'ROCKET|RKNPU|DRM_ACCEL' "/boot/config-$(uname -r)" || true
fi
find /proc/device-tree -iname '*npu*' 2>/dev/null || true
echo "Device presence is not proof of working inference."
