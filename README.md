# H96 AI Home Server
[Русский](README.ru.md) | English

Experimental ARM64 home server for H96 Max M9 (RK3576, target 4/64 GB revision), based on an existing Armbian Debian 13 Minimal image with optional NPU acceleration. Hardware compatibility and inference are not yet validated.

## Documentation
| Topic | English | Русский |
|---|---|---|
| Installation and recovery | [Guide](docs/en/installation.md) | [Инструкция](docs/ru/installation.md) |
| NPU integration | [Guide](docs/en/npu.md) | [Инструкция](docs/ru/npu.md) |
| Roadmap | [Plan](docs/en/roadmap.md) | [План](docs/ru/roadmap.md) |

## Components
- [Firmware sources and checksums](firmware/README.md)
- [Read-only diagnostics](scripts/diagnose.sh): `bash scripts/diagnose.sh`
- [NPU patches](patches/npu/README.md)
- [Server services](docker/README.md)
- [AI API](ai-server/README.md)
- [Benchmarks](benchmarks/README.md)
- [Recovery](recovery/README.md)

Do not flash eMMC until board compatibility and recovery are established. Never commit credentials or private backups. Project-owned components use GPL-3.0; third-party components retain their original licenses. No production image is available yet.

## Management application
[English specification](docs/en/management.md) | [Русский](docs/ru/management.md)
