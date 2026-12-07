# Scion Frankel — TODO

Last reviewed: 2026-12-07

## Mission

Run XNU natively on the Google Pixel 10 (frankel, Tensor G5), with a working display using CPU software rendering first (no PowerVR dependency). Then add an on-device workflow that lets the user select a compatible, locally supplied IPSW and generate the system disk image on the phone.

## Non-negotiable constraints

- Boot images are RAM-only: `fastboot boot`; never flash a boot, kernel, recovery, vbmeta or userdata partition.
- Do not erase, format, repartition, or write raw blocks to Android's userdata.
- Do not relock the bootloader as part of testing (that also wipes user data).
- Keep Apple firmware and user-supplied IPSWs out of Git, CI artifacts and releases. Do not fetch firmware or decryption keys on the user's behalf, and do not bypass encryption.
- Mark hardware facts as unverified until observed on a Pixel 10. QEMU results are not hardware results.

## Current baseline

- [x] Pixel 10 Frankel device configuration, Tensor G5 shim and xnuloader route exist.
- [x] XNU 8796 builds for the Frankel configuration in CI.
- [x] QEMU boots through the first user process.
- [x] Read-only UFS path reaches the system in QEMU's synthetic UFS environment.
- [x] File-volume manifest, SHA-256 validation, GPT bounds and extent confinement are implemented.
- [x] Synthetic QEMU UFS test proves in-range block write/read-back/restore and refuses an unmapped LBA.
- [x] Host-tested CPU rasterizer and DC9x00 framebuffer-register decoder exist.
- [ ] No bare-metal Pixel 10 boot has been observed; all Frankel results remain QEMU/host-only.
- [ ] No physical framebuffer address, SMMU mapping, cache policy or panel frame presentation has been verified.
- [x] Confirm the shim discovers the boot framebuffer and exposes it as GOP; xnuloader consumes GOP to populate XNU's video handoff.
- [ ] Compile and validate the Frankel-local CPU-only `IOMobileFramebuffer`/`IOSurface` port against XNU 8796. The APSL reference sources and an idempotent build integration helper are staged on `feature/frankel-software-display`; service instantiation, iOS 16.5 ABI coverage and QEMU registration are not yet proven.
- [ ] CPU rasterizer is not yet connected to XNU/CoreAnimation.
- [ ] Writable APFS root integration does not pass yet. The V3 fix now completes `vfs_switch_root()` (`error: 0`) and clears `/redwood`; the new stall is in `vfs_unmountall(system)` while unmounting `/redwood` and `/dev`, before the APFS write/read/unlink marker.

## Phase 1 — Complete the QEMU XNU/APFS boot path

- [x] Add V2 VFS tracing for the name-cache lock, vnode acquisition and filesystem callbacks (commit `ee62e1a`). The trace is included in the current validation run.
- [ ] Validate the targeted V3 change (commit `2edc44e`): skip path reconstruction only for the outgoing root mount, whose `/redwood` path was already assigned by `vfs_switch_root()`. Keep the V2 trace for any later mount that still blocks.
- [ ] Pass the complete synthetic file-backed APFS test: mount writable, create/write, fsync, read back, unlink, and verify the image and extent boundaries.
- [ ] Keep tests proving that writes outside the mapped APFS file extent are refused before reaching UFS.
- [ ] Re-run the complete Frankel CI workflow and retain logs/artifacts for every failure.
- [ ] Keep all writable-storage tests confined to synthetic QEMU disks; do not run the file-volume writer against the physical Pixel.

## Phase 2 — Functional software display

- [ ] Finish host tests for the portable rasterizer (formats, stride, clipping, alpha, blits, damage and invalid buffers).
- [ ] Integrate the rasterizer with the kernel framebuffer/display abstraction.
- [ ] Connect the Darwin/CoreAnimation software-rendering path to that framebuffer; ensure the boot and UI path does not require PowerVR.
- [ ] Establish a verified framebuffer from ABL/DPU metadata: address, format, stride, dimensions, ownership, CPU mapping, cache attributes and SMMU translation/bypass.
- [ ] Determine the Pixel 10 command-mode panel's frame-start sequence from safe evidence; verify that a frame counter advances before relying on the kick.
- [ ] Verify and enable the existing `lga_dpu` frame kicker on Frankel; it is currently opt-in via `lga_kick` and has not been tested on hardware.
- [ ] Implement and test the minimal DPU frame-present path needed to show changed software-rendered frames.
- [ ] Add a host/QEMU test for the display pipeline and keep its evidence separate from physical-device validation.

## Phase 3 — RAM-only Pixel 10 bring-up

- [ ] Build an image with the real device identity derived from the user's compatible IPSW and audit it before use.
- [ ] Verify image acceptance and shim/loader/kernel progress using logs; keep a recovery path to Android.
- [ ] Verify the inherited framebuffer and one frame update on the physical panel.
- [ ] Verify XNU reaches the first user process and then the intended Darwin launch path.
- [ ] Record each observed result in `devices/frankel/device.conf`; never mark QEMU-only work as `works` on hardware.
- [ ] Do not perform raw userdata writes or any partition flashing.

## Phase 4 — IPSW selection and image generation on the phone

- [ ] Define a supported IPSW compatibility manifest (device/build/product, required members, expected image sizes and hashes); reject unsupported or mixed builds early.
- [ ] Make the existing host-side extraction and APFS-image steps deterministic, resumable, bounded in memory and explicit about required free space.
- [ ] Port or package the required ZIP64/member extraction, APFS extraction and APFS image-generation tools for Android arm64.
- [ ] Add an Android UI with the Storage Access Framework to select a local IPSW and a destination; never require a PC or cloud build.
- [ ] Run long jobs in a foreground service with stage progress, cancellation, error logs, integrity checks and cleanup of partial outputs.
- [ ] Generate the disk image from the selected IPSW, then verify its APFS structure, manifest, size and SHA-256 before making it available to the boot-image builder.
- [ ] Keep all proprietary IPSW contents and generated images out of source control and CI.
- [ ] Resolve the output-storage policy before implementation: ordinary app-generated files need a destination, but raw userdata partition writes remain forbidden.

## Phase 5 — End-to-end acceptance

- [ ] From Android, select a supported IPSW and generate the system image without a computer.
- [ ] Build and audit the RAM-only Frankel boot image using that generated image.
- [ ] Boot XNU on the Pixel 10 and reach the intended user interface.
- [ ] Confirm the display is updated by CPU software rendering, with no PowerVR driver required.
- [ ] Confirm Android is recoverable by a normal restart and that no Android partition was flashed, erased or raw-written.
- [ ] Document exact tested IPSW builds, device build/bootloader, logs, limitations and reproducible steps.

## Current active work

1. Diagnose the post-pivot `vfs_unmountall(system)` stall using the new trace; keep the passing V3 root-pivot fix.
2. Validate the staged SweetFramebuffer/IOSurface port in the XNU build and QEMU; the DPU MMIO frame kicker remains opt-in because its hardware behavior is unverified.
3. After the software display path is validated, implement the Android-local IPSW-to-image workflow.
