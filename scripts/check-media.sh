#!/usr/bin/env bash
set -u
echo "Kernel: $(uname -r)"
for p in /dev/video* /dev/media* /dev/dri/renderD* /dev/rga; do
 [[ ! -e "$p" ]] || ls -l "$p"
done
if command -v v4l2-ctl >/dev/null; then v4l2-ctl --list-devices || true; fi
if command -v ffmpeg >/dev/null; then
 ffmpeg -hide_banner -hwaccels
 ffmpeg -hide_banner -decoders 2>/dev/null | grep -Ei 'h264|hevc|rkmpp|v4l2' || true
 ffmpeg -hide_banner -encoders 2>/dev/null | grep -Ei 'rkmpp|v4l2' || true
fi
echo "Enumeration only; actual hardware decode requires a verified runtime and sample."
