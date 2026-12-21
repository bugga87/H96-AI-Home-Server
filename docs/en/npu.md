# NPU integration
[Русский](../ru/npu.md)

Goal: extend an existing Armbian image without mandatory OS replacement. Inspect kernel configuration, device tree, IOMMU, `/dev/accel` and driver logs first. Rocket and RKNPU2 have different ABIs; do not mix their userspace runtimes. Evaluate Rocket as a minimally invasive option, then assess RKNPU2/RKNN/RKLLM for application models. If needed, build a separate kernel package with rollback. Never copy binary modules across incompatible kernels.

Acceptance criteria: INT8 correctness against CPU, latency, throughput, memory, temperature and stability. A device node alone does not establish model support. Add a REST API only after successful inference. Full 6 TOPS, all cores and specific models remain unverified.
