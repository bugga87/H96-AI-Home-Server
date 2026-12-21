# External research and integration register
[Русский](../ru/research.md)

Review: 2026-12-21. Target: H96 Max M9 RK3576, project unit 4/64 GB (revision to be verified). This register contains original summaries and links, not copies of third-party posts or binaries. A report from another board or kernel is not an acceptance result for our unit.

## Sources and decisions

| ID | Source | Evidence / applicability | Integration decision |
|---|---|---|---|
| R01 | [4PDA H96 Max M9](https://4pda.to/forum/index.php?showtopic=1095643), [identity discussion](https://4pda.to/forum/index.php?showtopic=1095643&st=900) | Community reports of serial/MAC changes after firmware operations; not a proven cause of our Ethernet problem. | High: record existing LAN MAC privately before any flashing. Compare after reboot; never generate or overwrite factory identifiers casually. |
| R02 | [Armbian development discussion, p. 5](https://forum.armbian.com/topic/40483-efforts-to-develop-firmware-for-h96-max-m9-rk3576-tv-box-8g128g/page/5/) | User reports a working Debian Bookworm installation with vendor 6.1.75, SSH and containerized Home Assistant on 8/128 GB. | High: use as fallback reference, not as verified instructions for our revision. Prefer separate service containers. |
| R03 | [Armbian hardware report](https://forum.armbian.com/topic/49181-h96-max-m9-rk3576-tv-box-2gb16gb-4gb32gb-8g128g/) | Unofficial vendor-kernel system reports gigabit Ethernet; external boot may be unavailable. | High: test link speed independently, do not assume SD/USB boot. |
| R04 | [boot2deb board documentation](https://gregordinary.github.io/boot2deb/boards/h96-max-m9.html) | Reference unit has 8/128 GB. Recovery and accelerated media are described; RockUSB read limitation of 32 MiB is reported for that implementation; deep sleep cannot resume. | High: prefer verified UMS or booted-system readback, test without HDMI and avoid automatic suspend. Do not copy board-specific DTB blindly. |
| R05 | [Linux Rocket v18 patch series](https://patchew.org/linux/cover.1795478392.git.gahing%40gahingwoo.com/) | Eight-patch submission, based on next-20261120, tested on ROCK 4D with 7.4-rc4 plus patches. An IOMMU timeout-recovery problem has a separate proposed fix. Full upstream merge not established. | Medium: pin source revision and dependencies; use a separate experimental kernel and compare CPU/NPU results. |
| R06 | [Mesa MR 43804](https://gitlab.freedesktop.org/mesa/mesa/-/merge_requests/43804) | Referenced by R05 for register definitions. Merge status not independently confirmed. | Medium: track matching userspace and kernel ABI, do not assume ready-to-use runtime. |
| R07 | [Reddit: Rocket userspace and llama/whisper](https://www.reddit.com/r/RockchipNPU/comments/1x0rvay/running_llamacpp_whispercpp_and_more_on_mainline/) | Developer reports preliminary testing on H96 Max M9; stronger evidence for RK3588. | Medium: evaluate only after basic system is stable. |
| R08 | [DietPi community RK3576](https://dietpi.com/forum/t/seeed-studio-recomputer-rk3576/25306/) | Related Seeed board, not H96. Community discussion of retaining Armbian kernel during conversion. | Low: borrow resource-saving principles, not the board image or installer. |
| R09 | [LibreELEC H96 discussion](https://forum.libreelec.tv/thread/30147-rk3576-le-for-h96-max-m9-tv-box/) | Support question, not proof of working H96 build. | Low: monitor decoding support; retain Debian as server base. |
| R10 | [Radxa ROCK 4D UEFI discussion](https://forum.radxa.com/t/uefi-firmware-support-for-rock-4d-rk3576/30790/), [Radxa UEFI docs](https://docs.radxa.com/en/rock4/rock4d/other-os/windows) | UEFI work for a different RK3576 board. | Low: architectural reference only; never flash its firmware on H96. |

## Adapted action items (local validation pending)

- [ ] Compare old and known-good Ethernet cables on the same LAN port, check link and DHCP in Android, privately record MAC and compare after a normal reboot.
- [ ] Verify exact board revision and image checksums; confirm recovery path before any write to internal storage.
- [ ] Save and verify full eMMC user-area backup via a supported readback method; record what is not covered (boot partitions, RPMB, OTP). Do not treat a truncated RockUSB dump as recovery-ready.
- [ ] Verify headless SSH and normal reboot, avoid automatic suspend. Test temperatures with passive cooling before enabling sustained workloads.
- [ ] Deploy one optional service at a time; measure memory and CPU overhead. Home Assistant/MQTT and management dashboards are optional, not default services.
- [ ] Test media direct play and decoder independently before transcoding.
- [ ] Compare CPU and accelerator outputs with identical input, record kernel/DTS/runtime revisions, errors, memory and temperature. Review timeout recovery before sustained NPU use.

## Imported material policy

Public links and original technical summaries only in this commit. No third-party firmware, forum attachment, private backup, source code or patch series has been redistributed. Before importing code or a patch, record upstream URL, exact commit or release, SPDX/license, original notices, checksum and changes; confirm redistribution and compatibility. Unlicensed or access-restricted artifacts remain link-only until rights and access are verified. No credentials, device IDs or private logs in public Git.

See [installation](installation.md), [tools](tools.md), [acceptance](acceptance.md), [acceleration](acceleration.md) and [services](services.md).
