# Read-only eMMC backup of Android TV boxes
[Русский](../ru/emmc-backup.md) | [Script](../../scripts/backup-emmc.py)

Use this guide on a device you own or administer, before replacing Android with Linux. The script reads the selected eMMC through authorized ADB and an existing root shell. It does not root, unlock, flash or erase the device, or restore images.

**Status:** the model-specific predecessor was exercised on an H96 Max M9 (RK3576, 4 GB/64 GB): a 4 KiB test transfer matched SHA-256, and the two 4 MiB boot areas matched their source hashes. The main-area transfer was still in progress at the last observation on 2026-12-22. The generalized script has offline tests; it has not yet been validated on another physical box, and recovery has not been tested.

## Requirements

- Python 3.11+ on the host; no additional Python packages.
- [Official Android SDK Platform-Tools](https://developer.android.com/tools/releases/platform-tools) in PATH.
- Authorized USB ADB (preferred) or authenticated ADB on a trusted isolated LAN, with already available root access for the ADB shell. No Internet-facing ADB ports, rooting or unlocking instructions are required by this tool.
- A readable MMC block device, `su`, `dd`, `base64`, `head` and `sha256sum` on Android.
- An output folder **outside the Git checkout** on a filesystem that supports large files (e.g. NTFS, exFAT, ext4; not FAT32). Allow at least the exact user-area size plus exposed boot areas plus 512 MiB reserve, and extra space for independent copies.

## 1. Identify and authorize the device

Inspect the device's actual board and firmware before choosing a storage device. Enable debugging only for the backup, following [Android's ADB documentation](https://developer.android.com/tools/adb); some TV-box firmware has its own network-debugging toggle. Authorize your own host on the box. Never connect two powered USB host ports.

In CMD on Windows or a terminal on Linux/macOS:
```text
adb devices -l
adb -s DEVICE_SERIAL shell getprop ro.product.vendor.model
adb -s DEVICE_SERIAL shell cat /proc/partitions
adb -s DEVICE_SERIAL shell "su -c id"
```
Replace `DEVICE_SERIAL` everywhere with the exact ID returned by ADB, for example a USB serial or the authorized LAN endpoint. Require `uid=0(root)`. If denied, check the device's existing root manager for shell authorization; do not bypass protections or modify firmware just to run this script.

## 2. Identify eMMC without guessing

From the repository root, run:
```text
python scripts/backup-emmc.py --device DEVICE_SERIAL --list
```
Use `python3` on hosts where that is the interpreter name.

The output lists whole `mmcblkN` devices, storage type and exact capacity in bytes. `MMC` is the required type; `SD` is rejected. Compare the capacity with the actual board specifications and the partition table. **Never infer eMMC solely from the block number** (e.g. `mmcblk0` may be an SD card or may be different on another board). A name like `mmcblk2p7` is a partition, not a whole device.

H96 Max M9 example from the tested revision:
```text
mmcblk2  type=MMC  bytes=62537072640  GiB=58.242
```
For this specific configuration (replace the device ID with the real ID), on Windows:
```text
python scripts/backup-emmc.py --device DEVICE_SERIAL --disk mmcblk2 --expect-bytes 62537072640 --out C:\TVBoxBackups\H96-M9
```
For any other TV box substitute the **confirmed** disk name, exact number of bytes and output directory. Example syntax for Linux (the disk and size here still describe the H96 example):
```text
python3 scripts/backup-emmc.py --device DEVICE_SERIAL --disk mmcblk2 --expect-bytes 62537072640 --out ~/private-backups/h96-m9
```

This version supports eMMC only. UFS, raw NAND, NVMe and other storage layouts need a different, reviewed method. The tool refuses mismatched sizes, non-MMC devices and partition names.

## 3. Copy and verify

- Do not use the box during imaging; prevent host sleep, do not reboot/disconnect either device, and do not run two instances in one output folder.
- The script reads chunks of up to 256 MiB, encodes them as Base64 on the device and decodes them on the host without storing a large intermediate text file. This worked around a reproducible one-byte change in a raw 4 KiB transfer on the prototype. Older Windows PowerShell native-command redirection can also alter binary streams.
- Each chunk is strictly decoded and checked for expected length, with up to three attempts. A local SHA-256 checkpoint permits resuming after interruption. Restart the same command with the same device, disk, size and output directory. Committed chunks are verified before resuming; an incomplete tail is discarded. Do not mix checkpoint files between devices or between script versions.
- The expected output is `emmc_full.img` plus `emmc_boot0.img` and `emmc_boot1.img` **when each area is exposed by the kernel**. A missing boot area is explicitly reported; the tool never assumes that all eMMC hardware areas were captured.
- `emmc_SHA256SUMS.txt` records file hashes; the exposed boot areas are also compared with on-device SHA-256, and the first 4096 bytes of the main image with the source prefix. The remaining live main-area data is not compared with a single source hash.

Check the final size and compare the stored hashes independently. Windows PowerShell:
```powershell
Get-Item C:\TVBoxBackups\H96-M9\*.img | Select-Object Name,Length
Get-FileHash C:\TVBoxBackups\H96-M9\*.img -Algorithm SHA256
```
Linux:
```bash
cd ~/private-backups/h96-m9
sha256sum -c emmc_SHA256SUMS.txt
```
Copy the images and checksums to separate private storage and repeat the check. Disable network debugging and revoke temporary root access after the backup.

## Limitations and recovery

A live image is not an atomic snapshot: mounted filesystems and userdata may change during capture; a resumed capture can span different points in time. Matching host hashes demonstrate file integrity, not a consistent or fully bootable image. RPMB, OTP/eFuses, externally located data, license keys and hardware-bound encryption may not be recoverable. Prefer an offline image with Android unmounted when a device-specific recovery method is established. Obtain the correct stock image and prove a compatible recovery path **before any write**. The project does not automate restoration. See [installation and recovery](installation.md).

Do not upload dumps, checkpoints, raw diagnostic logs, hashes of private data, device identifiers, credentials or proprietary firmware to GitHub. Images can contain personal data and secrets; keep copies private and appropriately protected.

References: [ADB](https://developer.android.com/tools/adb), [Platform-Tools](https://developer.android.com/tools/releases/platform-tools), [PowerShell binary redirection behavior](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.core/about/about_redirection).
