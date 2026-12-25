# VPN gateway alternatives: initial engineering review
[Русский](../ru/vpn-research.md) | 2026-12-25

Goal: adapt existing solutions to the running H96 Max M9 (RK3576, ARM64, Armbian/Debian), preserving existing Xray, SSH, Docker and media services. Public READMEs and selected source files were reviewed; no complete audit or runtime testing has been performed.

| Project | Evidence | Decision |
|---|---|---|
| [PiTun](https://github.com/DaveBugg/PiTun) | README, [Compose](https://github.com/DaveBugg/PiTun/blob/master/docker-compose.yml); BSD-3-Clause per repository | Closest functional match: single-port gateway, client policies, UI and diagnostics. Evaluate in isolation, not on live H96. |
| [Hiddify Core](https://github.com/hiddify/hiddify-core/blob/main/docs/router-mode.md) | Router mode and prerequisites | Alternative TUN candidate; verify nfqueue, nftables, TUN and interaction with existing Xray. Never enable both interception engines together. |
| [home-router/xray](https://github.com/home-router/xray) | README, [defaults/main.yml](https://github.com/home-router/xray/blob/main/defaults/main.yml); GPL-3.0 | Secondary gateway and Ansible reference. Reviewed YAML defaults to x86-64; README says IPv6 is unsupported. Do not execute unchanged. |
| [zydo/xray-router](https://github.com/zydo/xray-router/blob/main/README.en.md) | README | Rule lifecycle reference; OpenWrt-specific, not Debian. DNS remains separate. |
| [sergrych/xray-wifi-proxy-server](https://github.com/sergrych/xray-wifi-proxy-server/blob/main/setup.sh) | README, setup.sh | Defer: separate Wi-Fi AP, DHCP and DNS changes, default AP password. Not needed with existing TP-Link. |
| [XPowerSpirit-OpenWRT](https://github.com/kirilllavrov/XPowerSpirit-OpenWRT) | README | Update verification reference; do not install OpenWrt scripts on Debian. |
| [Xray documentation](https://github.com/XTLS/Xray-docs-next/blob/main/docs/en/document/level-2/transparent_proxy/transparent_proxy.md) | Official guide | Primary network architecture reference. |

## PiTun security note
The reviewed Compose gives the backend privileged mode, host PID/network, Docker socket access, host DNS and sysctl access. HTTP/HTTPS ports are published. This threatens isolation of existing Xray, SSH and containers; the optional restricted Docker API does not remove other privileges. Do not deploy the Compose wholesale. Consider the separation of UI and execution, diagnostics, policy model, configuration checks and rollback as design references.

## Selected strategy
1. Retain TP-Link for NAT/DHCP and existing Xray as the working relay. Inspect kernel capabilities without network changes.
2. Compare independent Xray gateway and Hiddify router mode in isolation. Do not intercept host traffic by default; test inbound connections and Docker separately.
3. Select minimum functionality; test one client, asymmetric routing and ICMP redirects with single Ethernet, DNS, IPv6, AirPlay/mDNS, direct and reverse SSH, and TorrServer.
4. Design least-privilege management UI without direct Docker socket access. Network changes require a restricted executor, confirmation and rollback.
5. Before reusing code, record commit/tag, license, dependencies and artifact SHA256. Remaining licenses and transitive dependencies are not yet verified. No third-party code has been copied.

## Diagnostic stage
Run `bash scripts/vpn-preflight.sh` on H96. It reads general facts without printing IP addresses, keys or configurations. An unloaded module does not prove lack of kernel support. Inspect live rules, occupied ports and router settings privately; do not publish them. Passing preflight does not authorize deployment.

## Integrated Wi-Fi: deferred option

Owner decision, 2026-12-25: do not use integrated Wi-Fi in the current phase. Connect H96 to TP-Link via Ethernet; retain TP-Link as the wireless access point, DHCP server and NAT router. Prioritize a wired secondary gateway, single-client testing and preservation of the existing Xray cascade, SSH and media services. Do not install or activate hostapd, wireless DHCP or AP mode during this phase.

A dedicated wireless network, mobile-hotspot fallback and other wireless modes remain future options. AP support and the exact radio chipset are unverified. If revisited, validate driver capabilities, interface combinations, DHCP isolation and local discovery. Keep xray-wifi-proxy-server deferred; do not run its installer.
