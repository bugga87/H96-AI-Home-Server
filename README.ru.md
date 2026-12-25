# H96 AI Home Server
[English](README.md) | Русский

[![Repository checks](https://github.com/bugga87/H96-AI-Home-Server/actions/workflows/check.yml/badge.svg?branch=main)](https://github.com/bugga87/H96-AI-Home-Server/actions/workflows/check.yml)

Экспериментальный домашний ARM64-сервер без постоянного подключения монитора на H96 Max M9 (RK3576, целевая ревизия 4/64 ГБ). Основа — готовая Armbian Debian 13 Minimal; NPU — опциональный модуль. На одном экземпляре подтверждены удалённое управление и работа Docker-медиасервисов; полная аппаратная приёмка, восстановление и нейросетевые вычисления ещё не подтверждены. Готового образа для эксплуатации пока нет.

## Начало работы
1. Изучите [установку и восстановление](docs/ru/installation.md) и [сведения об образах](firmware/README.md).
2. Создайте локальную [резервную копию eMMC](docs/ru/emmc-backup.md); загрузитесь с внешнего носителя, если это поддерживается, и обеспечьте проверенный путь восстановления до изменения eMMC.
3. Запустите [средства диагностики](docs/ru/tools.md) из корня репозитория.
4. Выполните [приёмочные испытания оборудования](docs/ru/acceptance.md) до развёртывания сервисов.
5. Просмотрите план модульной установки командой `bash install.sh --base --docker --monitor`. Без параметра `--apply` пакеты не устанавливаются. См. [инструкцию по сервисам](docs/ru/services.md).

## Документация
| Раздел | Русский | English |
|---|---|---|
| Установка и восстановление | [Инструкция](docs/ru/installation.md) | [Guide](docs/en/installation.md) |
| Резервное копирование eMMC Android | [Инструкция](docs/ru/emmc-backup.md) | [Guide](docs/en/emmc-backup.md) |
| Приёмочные испытания | [Проверка](docs/ru/acceptance.md) | [Checklist](docs/en/acceptance.md) |
| Средства диагностики | [Инструкция](docs/ru/tools.md) | [Guide](docs/en/tools.md) |
| Серверные сервисы | [Инструкция](docs/ru/services.md) | [Guide](docs/en/services.md) |
| Поддержка NPU | [Инструкция](docs/ru/npu.md) | [Guide](docs/en/npu.md) |
| Аппаратное ускорение | [Исследование](docs/ru/acceleration.md) | [Investigation](docs/en/acceleration.md) |
| Приложение управления | [Спецификация](docs/ru/management.md) | [Specification](docs/en/management.md) |
| План развития | [План](docs/ru/roadmap.md) | [Plan](docs/en/roadmap.md) |
| Внешние исследования | [Каталог](docs/ru/research.md) | [Register](docs/en/research.md) |
| Сторонние компоненты | [Каталог](docs/ru/components.md) | [Manifest](docs/en/components.md) |
| Натурные испытания 25.12.2026 | [Результаты](docs/ru/field-test-2026-12-25.md) | [Report](docs/en/field-test-2026-12-25.md) |

## Структура репозитория
- [firmware/](firmware/README.md) — источники образов и контрольные суммы.
- [scripts/](scripts/) — диагностика и резервное копирование конфигурации.
- [patches/npu/](patches/npu/README.md) — исследование патчей NPU.
- [docker/](docker/README.md) — конфигурация серверных сервисов.
- [ai-server/](ai-server/README.md) — опциональный API искусственного интеллекта.
- [apps/](apps/README.md) — проектирование приложения управления.
- [benchmarks/](benchmarks/README.md) — средства численного сравнения.
- [tests/](tests/) — автоматизированные модульные тесты.
- [recovery/](recovery/README.md) — восстановление.

## Безопасность и проверка
Не записывайте eMMC до подтверждения совместимости платы и возможности восстановления. Не публикуйте ключи, пароли и резервные копии. CI проверяет синтаксис Bash, совпадение состава двуязычной документации и модульные тесты Python; успешный CI не подтверждает совместимость оборудования. GPL-3.0 для собственных компонентов; сторонние компоненты сохраняют свои лицензии.

## Экспериментальный VPN-шлюз
[Архитектура и план испытаний](docs/ru/vpn-gateway.md) | [English](docs/en/vpn-gateway.md). Настройка всей локальной сети ещё не принята; рабочие конфигурации и секреты не публикуются.
