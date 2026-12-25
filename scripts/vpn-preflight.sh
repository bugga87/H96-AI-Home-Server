#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-only
# Read-only inventory. No network requests, privileged actions or configuration dumps.
set -u
printf '%s\n' '=== VPN gateway preflight (read-only) ==='
printf 'Architecture: '; uname -m
printf 'Kernel: '; uname -r
if [ -r /etc/os-release ]; then
    grep -E '^(ID|VERSION_ID)=' /etc/os-release || true
fi
printf '\n=== Required and optional commands ===\n'
for cmd in ip nft iptables systemctl docker xray sing-box hiddify-core curl; do
    if command -v "$cmd" >/dev/null 2>&1; then
        printf '%s: available\n' "$cmd"
    else
        printf '%s: not on PATH\n' "$cmd"
    fi
done
printf '\n=== Kernel device and forwarding ===\n'
if [ -c /dev/net/tun ]; then echo 'TUN device: present'; else echo 'TUN device: absent'; fi
for name in net/ipv4/ip_forward net/ipv6/conf/all/forwarding; do
    file="/proc/sys/$name"
    if [ -r "$file" ]; then printf '%s: ' "$name"; cat "$file"; else printf '%s: unavailable\n' "$name"; fi
done
printf '\n=== Currently loaded modules (not a support test) ===\n'
for mod in nf_tables nft_tproxy nf_tproxy_ipv4 nf_tproxy_ipv6 nfnetlink_queue tun; do
    if [ ! -r /proc/modules ]; then state=unknown;
    elif grep -q "^$mod " /proc/modules; then state=loaded;
    else state='not listed (may be built in or unloaded)'; fi
    printf '%s: %s\n' "$mod" "$state"
done
printf '\n=== Kernel build options, if available ===\n'
pattern='^CONFIG_(TUN|NF_TABLES|NFT_TPROXY|NF_TPROXY_IPV4|NF_TPROXY_IPV6|NETFILTER_NETLINK_QUEUE|NFT_QUEUE|IP_MULTIPLE_TABLES|IPV6_MULTIPLE_TABLES)='
if [ -r /proc/config.gz ] && command -v zcat >/dev/null 2>&1; then
    zcat /proc/config.gz | grep -E "$pattern" || true
elif [ -r "/boot/config-$(uname -r)" ]; then
    grep -E "$pattern" "/boot/config-$(uname -r)" || true
else
    echo 'Kernel build configuration unavailable; capability status unknown.'
fi
printf '\n=== Service state (no configuration or logs) ===\n'
if command -v systemctl >/dev/null 2>&1; then
    for unit in xray h96-sshd-direct h96-tunnel ssh docker h96-torrserver h96-adguardhome; do
        state=$(systemctl is-active "$unit.service" 2>/dev/null || true)
        printf '%s: %s\n' "$unit" "${state:-unknown}"
    done
fi
printf '\n=== Memory (KiB) ===\n'
grep -E '^(MemTotal|MemAvailable|SwapTotal|SwapFree):' /proc/meminfo || true
printf '\n%s\n' 'Inventory only. No configuration changes made. Review kernel features and live network rules separately.'
