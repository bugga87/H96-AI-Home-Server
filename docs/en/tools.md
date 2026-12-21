# Diagnostic tools
[Русский](../ru/tools.md)

On a Linux host: `sudo bash scripts/inspect-image.sh image.img` reports SHA-256 and partition layout via a read-only loop device. Do not pass a physical disk. WSL loop support depends on its kernel.
On the target: `bash scripts/preflight.sh`, `bash scripts/diagnose.sh`, `bash scripts/check-npu.sh`. These commands do not install packages or flash devices.
Compare model outputs with `python3 benchmarks/compare.py cpu.json npu.json`. Inputs are flat numeric arrays in matching order after identical dequantization. Choose tolerances for the model. This checks numerical agreement, not performance.
GitHub Actions checks Bash syntax, documentation parity and Python unit tests. Hardware validation is separate.

## Wired Ethernet troubleshooting
Before modifying Android or storage, compare the old and a known-good cable on the same router LAN port; verify the new cable using another wired device if possible. Check link indication and DHCP leases on the router. A DHCP failure alone does not establish a cable fault. In Android, inspect Ethernet settings and, if already available, use authorized USB ADB for local diagnostics; do not enable wireless debugging on an untrusted network.

After booting Linux, run:
```bash
bash scripts/check-network.sh
# Or specify the actual interface name:
bash scripts/check-network.sh eth0
```
The report includes carrier, speed (Mb/s), duplex, interface addresses/routes and error counters, when available. `carrier: 0` means no detected link; an unavailable field or speed -1 is not a measured zero. A 100 Mb/s link may be valid, but on a path rated for gigabit at both ends it warrants checking the cable, port and negotiation. Compare two snapshots during a short transfer: increasing CRC/errors or carrier changes warrant investigation. A link with no valid address suggests checking DHCP and configuration rather than immediately blaming the cable. Confirm local gateway reachability from the target (use the actual gateway address) and SSH from another LAN device. Do not force speed/duplex or change drivers until the physical path is checked.

The script is read-only and does not run ping, install packages or change network settings. Its exit code 0 means the report completed, not that Ethernet passed acceptance. Keep raw addresses and other identifiers out of public logs.
