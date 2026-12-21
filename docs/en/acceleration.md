# Hardware acceleration
[Русский](../ru/acceleration.md)

Source: https://gregordinary.github.io/boot2deb/boards/h96-max-m9.html
Matrix: https://gregordinary.github.io/boot2deb/reference/support-matrix.html

Upstream documentation reports Rocket (one NPU core, 594 MHz, INT8 convolution), Panfrost, H.264/HEVC decode and RGA on its 8/128 GB reference board. No general released Rocket runtime for RK3576 is claimed; mainline hardware encode and Vulkan are absent. These are not measurements of our 4/64 GB board. Current boot2deb matrix lists v7.3.8 and rk3576-fixes, rk3576-npu, rk3576-rga, rk3576-media series; recipe status is expected. The downloaded 7.2.9 snapshot differs.

Porting sequence: identify exact Armbian source commit, compare DTS and kernel configuration, review power/IOMMU/clock dependencies, check patch applicability on a separate branch, build a separate kernel package and retain original boot option. Do not change voltages or clocks or blindly copy DTBs. Evaluate Rocket separately from vendor RKNPU2; ABIs differ. Do not install patches before hardware diagnostics.

Run bash scripts/check-npu.sh and bash scripts/check-media.sh. Prefer direct play for media; test decoder and encoder separately before transcoding. For NPU, compare against CPU first, then measure latency and temperature.
