# Modular installation
[Русский](../ru/services.md)

From the repository root, run `bash install.sh --base --docker --monitor` to preview the plan. To install packages on validated ARM64 Debian/Armbian: `sudo bash install.sh --base --docker --monitor --apply`. The --samba module installs Samba but does not create shares. Package installation may start services; use a trusted network and inspect listening ports. Install Docker Compose v2 separately if absent.

Optional monitoring: in docker/, copy .env.example to .env, set a verified ARM64 KUMA_TAG and retain LAN_IP=127.0.0.1 for SSH tunnel access. Run docker compose --profile monitor config, then docker compose --profile monitor up -d. Stop with docker compose --profile monitor down (without -v). Configure an account at first login. The container has not been tested on H96.

Before changes, save configuration: sudo bash scripts/backup-config.sh /path/to/existing/directory. The archive may contain secrets; keep it outside Git, preferably on separate encrypted storage. It is not an eMMC image or container data backup. Automatic package rollback is not implemented.
