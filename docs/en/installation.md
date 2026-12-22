# Installation (experimental)
[Русский](../ru/installation.md)

1. Keep original images and compare SHA-256 with published digests.
2. Identify board revision, SoC, RAM and storage. Confirm USB OTG wiring for this exact revision.
3. Verify Loader/MaskROM recovery. Never short unidentified pads or connect two powered USB host ports.
4. Back up the entire eMMC user area to separate storage; verify size and SHA-256. Boot partitions, RPMB and OTP may not be included. Do not erase Android before recovery is established.
5. Test Linux from external media if supported. Avoid duplicate partition identifiers on simultaneously attached copies.
6. After boot, run `bash scripts/diagnose.sh` from the repository root. Check Ethernet, USB, temperature, memory and reboot.
7. Change published passwords before joining the normal network; use SSH keys. Do not expose administrative ports to the Internet.
8. Consider internal installation only after checks pass, following the selected image's instructions.

Automated flashing is not implemented. The diagnostic script does not write storage.

For a read-only ADB/Base64 capture on rooted Android, see the [eMMC backup guide](emmc-backup.md). A live image does not replace a validated offline recovery path.
