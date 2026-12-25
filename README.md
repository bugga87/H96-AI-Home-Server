# H96 AI Home Server
[Русский](README.ru.md) | English

[![Repository checks](https://github.com/bugga87/H96-AI-Home-Server/actions/workflows/check.yml/badge.svg?branch=main)](https://github.com/bugga87/H96-AI-Home-Server/actions/workflows/check.yml)

Experimental headless ARM64 home server for H96 Max M9 (RK3576, target 4/64 GB revision), based on an existing Armbian Debian 13 Minimal image with optional NPU acceleration. Remote administration and Docker media services have been tested on one device; full hardware acceptance, recovery and inference remain unvalidated. No production image is available yet.

## Start here
1. Read the [installation and recovery guide](docs/en/installation.md) and [firmware source notes](firmware/README.md).
2. Make a private [read-only eMMC backup](docs/en/emmc-backup.md); boot from external media if supported and retain a verified recovery path before changing eMMC.
3. Run the [diagnostic tools](docs/en/tools.md) from the repository root.
4. Complete the [hardware acceptance checklist](docs/en/acceptance.md) before deploying services.
5. Preview the modular installer with `bash install.sh --base --docker --monitor`. This does not install packages without `--apply`. See the [service guide](docs/en/services.md).

## Documentation
| Topic | English | Русский |
|---|---|---|
| Installation and recovery | [Guide](docs/en/installation.md) | [Инструкция](docs/ru/installation.md) |
| Android eMMC backup | [Guide](docs/en/emmc-backup.md) | [Инструкция](docs/ru/emmc-backup.md) |
| Hardware acceptance | [Checklist](docs/en/acceptance.md) | [Проверка](docs/ru/acceptance.md) |
| Diagnostic tools | [Guide](docs/en/tools.md) | [Инструкция](docs/ru/tools.md) |
| Server services | [Guide](docs/en/services.md) | [Инструкция](docs/ru/services.md) |
| NPU integration | [Guide](docs/en/npu.md) | [Инструкция](docs/ru/npu.md) |
| Hardware acceleration | [Investigation](docs/en/acceleration.md) | [Исследование](docs/ru/acceleration.md) |
| Management application | [Specification](docs/en/management.md) | [Спецификация](docs/ru/management.md) |
| Roadmap | [Plan](docs/en/roadmap.md) | [План](docs/ru/roadmap.md) |
| External research | [Register](docs/en/research.md) | [Каталог](docs/ru/research.md) |
| Third-party components | [Manifest](docs/en/components.md) | [Каталог](docs/ru/components.md) |
| Field tests 2026-12-25 | [Report](docs/en/field-test-2026-12-25.md) | [Результаты](docs/ru/field-test-2026-12-25.md) |

## Repository layout
- [firmware/](firmware/README.md) — firmware sources and checksums.
- [scripts/](scripts/) — diagnostics and configuration backup.
- [patches/npu/](patches/npu/README.md) — NPU patch investigation.
- [docker/](docker/README.md) — server service configuration.
- [ai-server/](ai-server/README.md) — optional AI API.
- [apps/](apps/README.md) — management application planning.
- [benchmarks/](benchmarks/README.md) — numerical comparison tools.
- [tests/](tests/) — automated unit tests.
- [recovery/](recovery/README.md) — recovery notes.

## Safety and verification
Do not flash eMMC until board compatibility and recovery are established. Never commit credentials or private backups. CI checks Bash syntax, documentation file parity and Python unit tests; green CI does not establish hardware compatibility. Project-owned components use GPL-3.0; third-party components retain their original licenses.

## Experimental VPN gateway
[Architecture and acceptance plan](docs/en/vpn-gateway.md) | [Русский](docs/ru/vpn-gateway.md). Network-wide routing remains unvalidated; live configurations and secrets are not published.
