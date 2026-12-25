# NPU patches / Патчи NPU

## Русский — подготовка экспериментального DTB, 25.12.2026

На одном H96 Max M9 (RK3576, Armbian v26.11 rolling, ядро 7.3.5-edge-rockchip64) подтверждено наличие rocket.ko с OF alias rockchip,rk3576-rknn-core. В рабочем Device Tree оба NPU и оба IOMMU отключены; /dev/accel отсутствует. Привязка драйвера и инференс ещё не проверены. Charsiu 0.1.0 доступен по локальному apt-cache, но не установлен; совместимость ABI не подтверждена.

Сравнение с установленным DTB ROCK 4D из того же пакета ядра показало наличие npu-supply и domain-supply у ROCK 4D. Для H96 экспериментально подготовлена копия штатного DTB с четырьмя изменениями:
- domain-supply у pd_npu с локальным phandle vdd_npu_s0;
- npu-supply у rknn_core_0 с тем же phandle;
- status = "okay" для rknn_core_0 и rknn_mmu_0.

Второе ядро и его IOMMU оставлены disabled. Частота 594 МГц и параметры напряжения не менялись. Phandle не переносится с другой платы. Подход сопоставлен с описанием [boot2deb H96](https://gregordinary.github.io/boot2deb/boards/h96-max-m9.html); точный upstream commit для заимствования патчей не зафиксирован, чужие патчи не копировались.

| Артефакт | SHA-256 |
|---|---|
| Штатный DTB | `4f9f0b69798c59381846f875dda239deffc40351a1abbee5a246b586c031add0` |
| Экспериментальный DTB (натурный результат) | `14061ddb86ee95e8b3812a96c48e55d31c6d5b54473f64aabb67f21f0d1e25ca` |

Обе контрольные суммы повторно проверены. Сравнение предупреждений dtc не выявило различий (не означает отсутствие предупреждений). Текстовый diff содержит только четыре запланированных изменения. /boot находится на корневой ext4 ФС eMMC, свободно около 53 ГиБ. fdtfile в armbianEnv.txt остался rockchip/rk3576-h96-max-m9.dtb; оба SSH-канала активны.

Для повторения подготовлен [скрипт staging](../../scripts/stage-npu-dtb.sh), который ограничен конкретным ядром и хешем исходного DTB. Сам скрипт является адаптацией выполненной вручную процедуры и ещё не запускался на приставке:
```bash
mkdir -p "$HOME/npu-staging"
bash scripts/stage-npu-dtb.sh "$HOME/npu-staging"
```
Он не изменяет /boot и не перезагружает устройство. Сверить diff, предупреждения и контрольные суммы; двоичный результат может зависеть от версии инструментария.

**Не активировать DTB удалённо.** Оригинальный файл и boot-конфигурацию сохранить на независимом носителе. Прежде чем менять fdtfile, необходимо проверить возможность загрузки с внешнего носителя или другой реальный способ доступа к корневой ext4 ФС при неудачной загрузке. SSH не обеспечивает откат, если ядро не загрузилось. После локального запуска проверить журналы Rocket/IOMMU, /dev/accel, питание и температуру; затем корректность вычислений INT8 относительно CPU и только после этого совместимость Charsiu. Второе ядро — отдельный этап. Полная аппаратная приёмка не завершена.

## English — experimental DTB staging, 2026-12-25

On one H96 Max M9 (RK3576, Armbian v26.11 rolling, kernel 7.3.5-edge-rockchip64), rocket.ko declares OF alias rockchip,rk3576-rknn-core. Both NPU cores and both IOMMUs are disabled in the active DT; no /dev/accel node exists. Driver binding and inference remain untested. Local apt-cache offers Charsiu 0.1.0; it is not installed and ABI compatibility is unverified.

Comparison against the installed ROCK 4D DTB from the same kernel package revealed npu-supply and domain-supply properties. An experimental copy of the stock H96 DTB was prepared with four changes:
- domain-supply on pd_npu, referencing the local vdd_npu_s0 phandle;
- npu-supply on rknn_core_0, referencing the same phandle;
- status = "okay" on rknn_core_0 and rknn_mmu_0.

Core 1 and its IOMMU remain disabled. The existing 594 MHz clock and voltage parameters are unchanged. No foreign-board phandle is copied. See the [boot2deb H96 notes](https://gregordinary.github.io/boot2deb/boards/h96-max-m9.html) for context; no external patch was copied and no exact upstream patch commit is pinned.

| Artifact | SHA-256 |
|---|---|
| Stock DTB | `4f9f0b69798c59381846f875dda239deffc40351a1abbee5a246b586c031add0` |
| Experimental DTB (observed field result) | `14061ddb86ee95e8b3812a96c48e55d31c6d5b54473f64aabb67f21f0d1e25ca` |

Both hashes were reverified. dtc warning logs showed no differences (not necessarily no warnings); DTS diff contained exactly the four intended changes. /boot is on the eMMC root ext4 filesystem with about 53 GiB free. fdtfile still points to rockchip/rk3576-h96-max-m9.dtb; both SSH services active.

The [staging helper](../../scripts/stage-npu-dtb.sh) is restricted to the observed kernel and source DTB hash. It adapts the executed manual procedure but has not itself been run on the box:
```bash
mkdir -p "$HOME/npu-staging"
bash scripts/stage-npu-dtb.sh "$HOME/npu-staging"
```
It does not modify /boot or reboot. Review the diff, warnings and hashes; binary output may vary with tool versions.

**Do not activate remotely.** Back up original files and boot configuration on independent storage. Verify external boot or another actual recovery method for accessing the root ext4 filesystem if boot fails. SSH cannot provide rollback if the kernel does not boot. After local activation, inspect Rocket/IOMMU logs, /dev/accel, power and temperature, then validate INT8 against a CPU reference before testing Charsiu. Core 1 is a separate stage. Full hardware acceptance is incomplete.
