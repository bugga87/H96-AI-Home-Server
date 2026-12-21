# Modular service deployment
[Русский](../ru/services.md)

Experimental profiles for the 4 GB ARM64 H96. Complete [hardware acceptance](acceptance.md) before applying changes. Native binaries are preferred for the initial media and DNS tests; Docker remains optional. No service is enabled by the native installer.

## Initial resources (planning limits, not measurements)

| Service | Method | Initial memory ceiling | Access |
|---|---|---:|---|
| TorrServer | Native systemd | 768 MiB | TCP 8090, loopback initially |
| AdGuard Home | Native systemd | 384 MiB | TCP 3000 admin loopback; DNS 53 TCP/UDP after setup |
| Uptime Kuma | Optional Compose | 512 MiB | TCP 3001 loopback |
| Samba | Debian package, manual share setup | Measure | TCP 445 trusted LAN only |
| Cockpit | Debian package, optional | Measure | TCP 9090; restrict to trusted administration network |

The ceilings are cgroup limits, not reserved RAM. Start one service at a time; measure MemAvailable, swap, temperature and service consumption. Keep at least 1 GiB available as a provisional workload target. OOM events require reducing the workload/cache, not assuming all services can run simultaneously.

## Base packages
From the repository root, preview with `bash install.sh --base --monitor`. After acceptance, use `sudo bash install.sh --base --monitor --apply`. Optional --docker, --samba and --cockpit install their packages; packages can start services. Review listening ports before and after; use an isolated or trusted LAN. Do not expose administration to the internet. Install Compose v2 separately if absent.

## Native services (offline installation)

Download the two pinned ARM64 assets listed in [components](components.md) if not already present. Keep the original archive. Replace /path/to/downloads with the actual directory. Preview both commands before applying:
```bash
bash scripts/install-service.sh torrserver /path/to/downloads
bash scripts/install-service.sh adguardhome /path/to/downloads
```
After acceptance run the selected command with sudo and --apply. It verifies a private staged copy against the recorded SHA-256, installs a binary and unit, and reloads systemd. It does not start, enable, overwrite an existing installation or change router/DNS configuration. If installation stops halfway, inspect the paths before retrying.

Start just one unit manually and check status:
```bash
sudo systemctl start h96-torrserver
systemctl status h96-torrserver --no-pager
sudo journalctl -u h96-torrserver -n 50 --no-pager
```
Use h96-adguardhome for the DNS service. Both run as dynamic unprivileged users; AdGuard Home receives only the capability for low ports. State directories are /var/lib/h96-torrserver and /var/lib/h96-adguardhome (systemd may store them under /var/lib/private).

### Access and setup

From a PC, use SSH local forwarding (replace USER and HOST with your actual SSH login and H96 address):
```bash
ssh -N -L 8090:127.0.0.1:8090 -L 3000:127.0.0.1:3000 USER@HOST
```
Open http://127.0.0.1:8090 or http://127.0.0.1:3000 on the PC. Start only the service being tested.

TorrServer: configure authentication, choose a small cache (initial trial 64–128 MiB), and use legally accessible media. The initial HTTP endpoint is loopback-only. For TV access, after checking authentication and firewall, create /etc/h96-server/torrserver.env with H96_TORR_BIND set to the H96's reserved LAN address, then restart. Do not use 0.0.0.0 or public forwarding. Check all listeners including torrent/DLNA ports; the web bind flag does not restrict every protocol. Disable unnecessary discovery/UPnP. HTTP credentials are not encrypted; use only a trusted LAN or secure tunnel.

AdGuard Home: finish setup through the SSH tunnel. Select the reserved LAN address for DNS and keep the admin UI loopback. Keep DHCP on the router. Check for port 53 conflicts with `sudo ss -lntup`; do not disable the system resolver blindly. Test DNS with a single client (e.g. nslookup example.org H96_LAN_IP) before changing router DNS. Retain the original DNS configuration for rollback. Native unit does not support DHCP provisioning.

Enable startup only after individual service acceptance: `sudo systemctl enable h96-torrserver` or `sudo systemctl enable h96-adguardhome`.

## Optional monitoring and file services

Uptime Kuma: in docker/, copy .env.example to .env, set a verified ARM64 KUMA_TAG and retain LAN_IP=127.0.0.1. Run `docker compose --profile monitor config`, then `docker compose --profile monitor up -d`. Use SSH forwarding for port 3001. Stop with `docker compose --profile monitor stop`; do not delete data volumes. The tag is not immutable; pin an OCI digest after verification. Configure a login on first use.

Samba: install with --samba, then configure a dedicated authenticated share on a verified mounted data disk; no guest access, no SMB1, no public forwarding. Validate the configuration using testparm before starting/reloading smbd. The installer does not create shares or change permissions. Avoid filling eMMC with media.

Cockpit: optional --cockpit package for browser administration while the custom application is pending. Inspect cockpit.socket and restrict port 9090 before enabling; use existing authenticated system users and HTTPS. Do not install if memory or attack surface is a concern.

## Stop, backup and rollback

```bash
sudo systemctl disable --now h96-torrserver
sudo systemctl disable --now h96-adguardhome
```
Restore client/router DNS first if stopping DNS. Back up the stopped services' state directories to separate protected storage, including container volumes where used. `sudo bash scripts/backup-config.sh /path/to/existing/directory` backs up selected system configuration, not eMMC or service data. Keep secrets outside Git. To uninstall the native modules, after stopping remove only their corresponding unit and binary, run systemctl daemon-reload, and retain state until separately reviewed. No automatic package rollback is provided.

Upstream CLI references: [TorrServer MatriX.152](https://github.com/YouROK/TorrServer/blob/MatriX.152/README.md), [AdGuard Home v1.0.2 options](https://github.com/AdguardTeam/AdGuardHome/blob/v1.0.2/internal/home/options.go). The units, limits and install flow require physical ARM64 testing; they are not production-ready.
