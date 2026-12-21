# Diagnostic tools
[Русский](../ru/tools.md)

On a Linux host: `sudo bash scripts/inspect-image.sh image.img` reports SHA-256 and partition layout via a read-only loop device. Do not pass a physical disk. WSL loop support depends on its kernel.
On the target: `bash scripts/preflight.sh`, `bash scripts/diagnose.sh`, `bash scripts/check-npu.sh`. These commands do not install packages or flash devices.
Compare model outputs with `python3 benchmarks/compare.py cpu.json npu.json`. Inputs are flat numeric arrays in matching order after identical dequantization. Choose tolerances for the model. This checks numerical agreement, not performance.
GitHub Actions checks Bash syntax, documentation parity and Python unit tests. Hardware validation is separate.
