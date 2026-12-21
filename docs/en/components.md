# Third-party component register
[Русский](../ru/components.md)

The [machine-readable manifest](../../third_party/manifest.json) records eight exact release assets and four pending components. SHA-256 values were retrieved from GitHub release asset metadata on 2026-12-21; local files have not been compared yet. Hash matching establishes identity with recorded release metadata, not trusted authorship, security, or hardware compatibility.

| Component | Selected version | Status |
|---|---|---|
| boot2deb images, loaders and matching headers | 20261005-snapshot (kernel 7.2.9-1) | Six pinned assets; image-wide licensing not reviewed |
| TorrServer ARM64 | MatriX.152 | Pinned binary; upstream GPL-3.0 label; redistribution review pending |
| AdGuard Home ARM64 | v1.0.2 | Pinned archive; upstream GPL-3.0 label; redistribution review pending |
| Armbian candidate | 26.11.0-trunk.137 / 7.3.5 | Published digest and exact provenance pending |
| Uptime Kuma | 2.5.13 | MIT upstream; ARM64 OCI digest pending |
| RKNN Toolkit2 | v2.5.0 | Vendor SDK license and driver/runtime compatibility pending |
| Rocket | v18 proposal | Accepted kernel commit and ABI pending |

These are candidate versions, not automatic installation recommendations. No third-party binary or source has been copied. See the upstream links in the manifest; license labels are not a completed artifact-level license inventory.

## Verify the files already downloaded
From the repository root, on Windows PowerShell:
```powershell
py -3 scripts/verify-assets.py "D:\H96\downloads" --allow-missing
```
On Linux:
```bash
python3 scripts/verify-assets.py /path/to/downloads --allow-missing
```
Use your actual directory. Keep compressed originals: the .img.xz hash cannot verify the unpacked .img. Select a subset with repeated --id options, for example --id boot2deb-forky. Without --allow-missing all selected assets must be present. Mismatches and zero verified files always fail. No files are downloaded, executed or modified.

Do not deploy until the hardware [acceptance](acceptance.md) requirements are met. For reproducible deployment pin container digests and Debian package versions separately. Review source availability, licenses and notices before redistributing any combined image.
