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
- [ ] Compile and validate the existing XNU 8796 `MiniIOMobileFramebuffer`/`MiniIOSurface` CPU path with the PE_Video recovery patch staged on `feature/frankel-software-display`. The services are already started by `GenericARMPE`; the QEMU screenshot test now captures the synthetic GOP and rejects an all-black RGB frame, but CI has not yet validated it.
- [ ] The native Mini framebuffer compositor is already the CPU rasterizer; the QEMU-only `fb_test=1` path now exercises `MiniIOSurface` through `drawLayer()`, reads back the red/green framebuffer pixels, and captures the resulting screen. After that passes, verify real CoreAnimation surfaces reach it.
- [ ] Writable APFS root test is not yet proven. V3 completes `vfs_switch_root()` (`error: 0`); the previous run enters the shutdown path before its required userland markers. The filevol self-test now uses the kernel's existing `filevol_qemu_test=1` gate, runs `/etc/rc` from the new APFS root, and requests `-v` so userland test output reaches the console; rerun CI to validate write/read/unlink.

## Phase 1 — Complete the QEMU XNU/APFS boot path

- [x] Add V2 VFS tracing for the name-cache lock, vnode acquisition and filesystem callbacks (commit `ee62e1a`). The trace is included in the current validation run.
- [x] Validate the targeted V3 root-pivot fix (commit `2edc44e`): `vfs_switch_root()` now completes with `error: 0`, and the VFS trace confirms `/redwood` is skipped only as the outgoing root mount. Keep the V2 trace for any later mount that still blocks.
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

- Development branch: `feature/frankel-software-display`.
- Latest branch head: the current head of draft PR #1 (see GitHub for the exact SHA).
- Dedicated `xnu-frankel-linux` run `47900807679` is still queued at older head `11c8614`; it has no jobs yet. No validation of the latest PE_Video/IOSurface patch or screenshot has completed.

1. Obtain a fresh dedicated Frankel workflow run at the latest head; fix compile or QEMU failures until the CPU IOSurface red/green readback and non-black screenshot pass.
2. Validate the writable APFS QEMU test with the `filevol_qemu_test=1` gate, `-v`, and `/etc/rc` from the new root; verify write/read/unlink and bounded disk changes.
3. Only after the native display path passes, implement the Android-local IPSW-to-image workflow.
