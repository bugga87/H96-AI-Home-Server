# Headless hardware acceptance
[Русский](../ru/acceptance.md)

Status: proposed test protocol; no physical results yet. Target: H96 Max M9 RK3576, 4/64 GB. Follow the [installation guide](installation.md) first. Use an isolated or trusted LAN, wired Ethernet and temporary HDMI only if necessary. Retain the original system and recovery method.

## Stage A — read-only baseline
From the repository root on the target:
```bash
bash scripts/preflight.sh
bash scripts/diagnose.sh
bash scripts/check-network.sh
bash scripts/check-media.sh
bash scripts/check-npu.sh
```
Record board revision, image source and SHA-256, kernel release, available RAM/storage, Ethernet interface, temperature sensor readings and whether devices are detected. Detection alone does not demonstrate acceleration. Review output before publishing: remove addresses, serial numbers and other private identifiers.

## Stage B — headless operation
See [wired Ethernet troubleshooting](tools.md#wired-ethernet-troubleshooting) for cable, router port and DHCP checks.

| Test | Acceptance criterion |
|---|---|
| Network | Wired connection obtains a valid LAN configuration; address can be located in the router's DHCP leases. |
| SSH | Authorized key login works from another LAN device; default credentials changed; no public port forwarding. |
| Boot without HDMI | Disconnect HDMI with the device shut down; boot and verify SSH access. |
| Reboot | After a normal reboot, LAN and SSH return without manual intervention. |
| Storage | Expected boot medium and filesystems are identified; no unexpected I/O errors. |
| Cooling | Sensors are available or limitations documented; no observed thermal shutdown or sustained throttling during the test. |

Do not perform a forced power-loss test on an unverified storage setup.

## Stage C — optional services and acceleration
Only after Stage B: follow [services](services.md), then verify the enabled service from another LAN device. Record baseline and loaded temperature, memory consumption, load duration and any failures. Use a staged workload and stop on overheating, instability or I/O errors; limits must come from verified hardware documentation. Test media direct play before transcoding. Treat CPU, NPU and GPU validation separately; see [acceleration](acceleration.md).

## Results record
For each test record date, board revision, image hash, kernel version, command/method, expected and actual result, pass/fail/not tested, and sanitized evidence. Keep private raw logs off Git. Missing results are not passes. Do not mark the image suitable for internal installation until recovery and the relevant acceptance stages are confirmed.
