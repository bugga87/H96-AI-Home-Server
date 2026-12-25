# H96 Max M9 home VPN gateway

[Русский](../ru/vpn-gateway.md) | Status: experimental design, 2026-12-25.

## Scope
Use a Linux-based RK3576 ARM64 TV box as a standalone network node combining a relay proxy, a prospective LAN gateway and independent media services. Retain the existing router and avoid changes to working configurations before testing.

## Architecture
```mermaid
flowchart LR
 M[Mobile client] --> H[H96: Xray]
 M -. alternative profile .-> V[VPS]
 L[LAN client] --> R[Home router]
 R -. proposed gateway .-> H
 H --> V
 H --> I[Internet: direct path]
 V --> I
```

Keep direct-to-VPS and cascaded H96-to-VPS client profiles. A cascade adds a trust and failure point; it does not provide end-to-end anonymity. Clientless LAN routing is a separate work item. Local service access should remain outside the proxy.

## Status
Earlier field observations describe direct and cascaded profiles in use and Linux, SSH and containerized media services running. Full LAN routing, independent DNS/IPv6/UDP validation, automatic recovery and performance measurements remain unfinished. This document does not verify the current hardware state or constitute a ready deployment guide.

## Alternatives
| Option | Benefit | Limitation |
|---|---|---|
| Client to VPS | Fewer nodes | Per-device client |
| Client to H96 to VPS | Alternative path, existing hardware | Home power, connection and H96 dependency |
| H96 LAN gateway | Centralized control | DNS, IPv6 and routing complexity |
| Two VPS nodes | Independent of home | Additional cost |

## Implementation plan
- [ ] Record OS, Xray and Docker versions and retain a private configuration backup.
- [ ] Measure baseline direct and cascaded paths.
- [ ] Test the LAN gateway on one client, retaining the original gateway and rollback method.
- [ ] Verify LAN access, DNS, IPv4/IPv6, TCP and UDP and unintended traffic paths.
- [ ] Define failure policy per traffic class: direct access or blocking.
- [ ] Add reachability and restart monitoring; test failover separately.
- [ ] Test simultaneous VPN and TorrServer workloads.
- [ ] Test recovery after power, link and VPS failures.
- [ ] After acceptance, design a modular installer with preview and rollback.

## Security
Separate public proxy ingress, administration and local services. Never publish real endpoints, UUIDs, keys, passwords, forwarding rules, logs or backups. Prefer restricted secure administration. Do not expose DNS, Docker API, administrative interfaces or file services publicly. Review firewall rules and automatic port mappings. Retain independent recovery access; limit logs and media-service resources. Do not enable network-wide transparent proxying before testing and agreeing on failure policy.

## Acceptance
For each mode repeat latency (median and p95), bidirectional throughput, request success rate, CPU/RAM, temperature and recovery-time measurements. Record conditions, software versions, repetitions and workload; compare against the direct path. Define thresholds after baseline measurements rather than presenting targets as results.

## Upstream references
- [Xray-core](https://github.com/XTLS/Xray-core) — proxy core.
- [Xray documentation](https://xtls.github.io/) — routing, DNS and transparent proxying.
- [Armbian](https://github.com/armbian/build) — ARM Linux; board revision compatibility requires validation.
- [TorrServer](https://github.com/YouROK/TorrServer) — concurrent media workload.
- [AdGuard Home](https://github.com/AdguardTeam/AdGuardHome) — DNS filtering.

References are research starting points, not proof of compatibility. Add further projects and discussions only after reviewing original sources, licenses and ARM64 applicability.

[Technical comparison and preflight stage](vpn-research.md).
