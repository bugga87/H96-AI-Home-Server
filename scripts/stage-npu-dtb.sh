#!/usr/bin/env bash
# Stage a board- and kernel-specific NPU DTB. Never install or activate it.
set -euo pipefail
umask 077

SRC=/boot/dtb/rockchip/rk3576-h96-max-m9.dtb
EXPECTED=4f9f0b69798c59381846f875dda239deffc40351a1abbee5a246b586c031add0

if [[ $# -ne 1 || ! -d "$1" ]]; then
    echo "Usage: bash $0 EXISTING_OUTPUT_DIRECTORY" >&2
    exit 2
fi
# Restrict staging to a user-selected directory outside /boot.
BASE=$(realpath -e -- "$1")
case "$BASE" in
    /boot|/boot/*) echo "Refusing to stage under /boot" >&2; exit 2;;
esac

test "$(uname -r)" = "7.3.5-edge-rockchip64"
for cmd in fdtget fdtput dtc sha256sum diff; do
    command -v "$cmd" >/dev/null
done
printf '%s  %s\n' "$EXPECTED" "$SRC" | sha256sum -c -
WORK=$(mktemp -d "$BASE/h96-npu.XXXXXXXX")
DST="$WORK/rk3576-h96-max-m9-npu.dtb"
cp -- "$SRC" "$WORK/original.dtb"
cp -- "$WORK/original.dtb" "$DST"

symbol() { fdtget -t s "$DST" /__symbols__ "$1"; }
CORE0=$(symbol rknn_core_0)
CORE1=$(symbol rknn_core_1)
MMU0=$(symbol rknn_mmu_0)
MMU1=$(symbol rknn_mmu_1)
DOMAIN=$(symbol pd_npu)
REGULATOR=$(symbol vdd_npu_s0)
SUPPLY=$(fdtget -t x "$DST" "$REGULATOR" phandle)

for node in "$CORE0" "$CORE1" "$MMU0" "$MMU1"; do
    test "$(fdtget -t s "$DST" "$node" status)" = disabled
done
test "$(fdtget -t s "$DST" "$CORE0" compatible)" = rockchip,rk3576-rknn-core
test "$(fdtget -t x "$DST" "$CORE0" assigned-clock-rates)" = 2367b880
test "$(fdtget -t s "$DST" "$REGULATOR" regulator-name)" = vdd_npu_s0

fdtput -t x "$DST" "$DOMAIN" domain-supply "$SUPPLY"
fdtput -t x "$DST" "$CORE0" npu-supply "$SUPPLY"
fdtput -t s "$DST" "$MMU0" status okay
fdtput -t s "$DST" "$CORE0" status okay

test "$(fdtget -t s "$DST" "$CORE0" status)" = okay
test "$(fdtget -t s "$DST" "$MMU0" status)" = okay
test "$(fdtget -t s "$DST" "$CORE1" status)" = disabled
test "$(fdtget -t s "$DST" "$MMU1" status)" = disabled
test "$(fdtget -t x "$DST" "$DOMAIN" domain-supply)" = "$SUPPLY"
test "$(fdtget -t x "$DST" "$CORE0" npu-supply)" = "$SUPPLY"

dtc -I dtb -O dts -o "$WORK/original.dts" "$WORK/original.dtb" 2>"$WORK/original-warnings.log"
dtc -I dtb -O dts -o "$WORK/modified.dts" "$DST" 2>"$WORK/modified-warnings.log"
diff -u "$WORK/original.dts" "$WORK/modified.dts" >"$WORK/npu.patch" || test "$?" -eq 1
(cd "$WORK" && sha256sum original.dtb rk3576-h96-max-m9-npu.dtb >SHA256SUMS && sha256sum -c SHA256SUMS)
printf '%s  %s\n' "$EXPECTED" "$SRC" | sha256sum -c -
echo "Staged at $WORK; inspect npu.patch and warnings. Boot configuration unchanged."
echo "Experimental only; do not activate without a verified recovery path."
