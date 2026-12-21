#!/usr/bin/env bash
# Read-only wired network diagnostics; no package installation or config changes.
set -u
usage() { printf '%s\n' 'Usage: bash scripts/check-network.sh [INTERFACE]' 'Reports physical Ethernet link, negotiated speed, addresses, routes and counters.'; }
if (( $# > 1 )); then usage >&2; exit 2; fi
if [[ ${1:-} == --help || ${1:-} == -h ]]; then usage; exit 0; fi

read_value() {
    local value
    if value=$(cat "$1" 2>/dev/null) && [[ -n $value ]]; then
        printf '%s' "$value"
    else
        printf 'unavailable'
    fi
}
interfaces=()
if (( $# == 1 )); then
    iface=$1
    if [[ ! $iface =~ ^[[:alnum:]_.:-]+$ || $iface == . || $iface == .. || ! -d /sys/class/net/$iface ]]; then
        printf 'Unknown interface: %s\n' "$iface" >&2
        exit 2
    fi
    if [[ $(read_value "/sys/class/net/$iface/type") != 1 || -d /sys/class/net/$iface/wireless || -e /sys/class/net/$iface/phy80211 ]]; then
        printf 'Not a wired Ethernet interface: %s\n' "$iface" >&2
        exit 2
    fi
    interfaces+=("$iface")
else
    for path in /sys/class/net/*; do
        [[ -e $path/device && ! -d $path/wireless && ! -e $path/phy80211 ]] || continue
        [[ $(read_value "$path/type") == 1 ]] || continue
        interfaces+=("${path##*/}")
    done
fi
if (( ${#interfaces[@]} == 0 )); then
    echo 'No physical wired Ethernet interface detected; inspect driver and hardware.'
    if command -v ip >/dev/null 2>&1; then ip -br link; fi
    exit 1
fi

for iface in "${interfaces[@]}"; do
    path=/sys/class/net/$iface
    printf '\n=== %s ===\n' "$iface"
    for field in operstate carrier speed duplex; do
        printf '%s: %s\n' "$field" "$(read_value "$path/$field")"
    done
    for field in rx_packets tx_packets rx_errors tx_errors rx_crc_errors rx_dropped tx_dropped carrier_changes; do
        case "$field" in
            carrier_changes) file=$path/$field ;;
            *) file=$path/statistics/$field ;;
        esac
        printf '%s: %s\n' "$field" "$(read_value "$file")"
    done
    if command -v ip >/dev/null 2>&1; then
        ip -br address show dev "$iface"
        ip -4 route show dev "$iface"
        ip -6 route show dev "$iface"
    else
        echo 'ip unavailable; address/route checks skipped.'
    fi
    if command -v ethtool >/dev/null 2>&1; then
        ethtool "$iface" 2>&1 || echo 'ethtool query unavailable.'
    fi
done
echo 'Read-only report; no active connectivity test or configuration changes performed.'
