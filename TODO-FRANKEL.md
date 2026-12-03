# Pixel 10 (frankel) port — engineering TODO

**Scope:** bring up Scion's bare-metal XNU path on the Google Pixel 10 (Tensor G5 / `lga`).
**Working branch:** `main` only.
**Baseline inspected:** `8accc9ca1095c0b8cae5fc41e2b40e08a94bf51a` (2026-12-03).
**Safety boundary:** no partition writes, no flashing, no bootloader changes, no userdata modification. First physical tests must use the audited RAM-only `fastboot boot` images. The Pixel 10 bootloader is already unlocked; do not run an unlock command.

This file tracks engineering work, not assumed capabilities. A task is complete only with a reproducible check or a device log appropriate to that task.

## Current verified baseline

- [x] The common kernel repository is accessible as `Louis124moto/scion-frankel`; default branch is `main`, with push permission.
- [x] The `ios-27` profile and Pixel 10 design notes are present in the common repository.
- [x] `devices/manifest.conf` pins the external `scion-frankel` device repository and `scion-soc-lga` SoC repository.
- [x] The pinned Pixel device repository contains `frankel_defconfig`, `frankel_ufs_defconfig`, `mkimage.sh`, `audit-image.py`, and `FIRST-TEST.md`.
- [x] The Pixel 10 notes explicitly mark bare-metal results as **built / QEMU-only / not run on a phone**.
- [x] The latest main-branch commit was inspected. The newest PanVK fragment-footprint diagnostic is explicitly not in the build; preserve it and do not treat it as a Pixel PowerVR driver.
- [ ] Run the repository's complete CI checks from this fork. The Actions API currently reports no workflow runs.
- [ ] Reproduce a clean FRANKEL build and QEMU boot from this fork.
- [ ] Obtain a reproducible local build log and artifact hashes for the RAM-only probe images.

## Phase 1 — repository and dependency integrity

- [ ] Run `tools/hakios-device.py sync` against the exact manifest revisions; record resolved SHAs and fail on dirty/mismatched sources.
- [ ] Run `tools/hakios-device.py check`, `tools/soc-check.py`, `tools/arch-check.py --report`, `tools/docs-check.py`, and the full test suite from `.github/workflows/check.yml`.
- [ ] Audit `profiles/ios-27.conf`, `profiles/ios-27.copy`, `tools/ios27/dxb-common.sh`, and `xnu/apply-series.sh` for the actual FRANKEL machine selection. The profile currently defaults to `STARLTE`; the Pixel notes describe FRANKEL as a machine configuration in the shared XNU tree. Do not silently change the global profile and break the S9.
- [ ] Verify the pinned XNU source and series contain the FRANKEL machine configuration and all referenced patches/files.
- [ ] Verify that the device and SoC repository revisions in the manifest are still available and match the notes.

## Phase 2 — build and emulation

- [ ] Build the open/QEMU kernel path and run the SoC shim's QEMU tests.
- [ ] Build the iOS 27 FRANKEL kernel with the documented Xcode + Kernel Debug Kit toolchain; verify the output is newly linked, not a stale artifact.
- [ ] Run the existing iOS 27 tests, image-audit tests, shim audit, and any FRANKEL-specific checks.
- [ ] Reproduce the documented QEMU boot to `launchd` and the read-only-root stop at `mount-phase-1`; preserve logs and distinguish expected limitations from regressions.
- [ ] Add automated tests for any FRANKEL-specific invariants that are currently only documented, without duplicating existing checks.

## Phase 3 — safe first physical boot (RAM only)

- [ ] Audit the shim, image packer, AVB footer, boot arguments, and `audit-image.py` before producing images.
- [ ] Produce the display probe with and without a frame kick; record SHA-256 hashes and the exact source revisions.
- [ ] Produce the no-storage XNU 8796 RAM-root image; confirm the audit rejects every storage-write route.
- [ ] Use only `fastboot boot` for the first tests. Never use `fastboot flash` or `fastboot erase`.
- [ ] Collect the shim/loader/kernel logs, framebuffer observations, CPU feature report, and ramoops output.
- [ ] Only after the no-storage path is understood, test the UFS *read-only* survey. Do not build or run the cold-start UFS path without a separate review of its hardware side effects.

## Phase 4 — hardware drivers, one subsystem at a time

- [ ] Display: prove framebuffer discovery and command-mode frame kick on the real panel.
- [ ] CPU: verify PSCI and core topology on real Tensor G5 cores; start conservatively and only enable cores supported by observed logs.
- [ ] UFS: validate ABL hand-off and read-only I/O; preserve the write prohibition.
- [ ] Touch: research and implement the FocalTech SPI / AOC shared-bus path from compatible, license-reviewed sources.
- [ ] PowerVR: identify the exact DXT-48-1536 BVNC and a compatible open driver path. Mesa's Mali/PanVK work is not a substitute. Do not import code until its hardware match, license, kernel/userspace interface, and build feasibility are established.
- [ ] Audio, battery, thermal, USB, Wi-Fi, Bluetooth, cellular: identify chips and firmware requirements from public sources; implement only after the earlier boot path is stable.
- [ ] Update `device.conf` only when the corresponding feature has been observed on the Pixel 10 itself.

## Phase 5 — release-quality evidence

- [ ] Run all host tests and CI after each code change.
- [ ] Record build inputs, toolchain versions, source SHAs, image hashes, and exact device logs.
- [ ] Update the Pixel device documentation from evidence; keep `missing`, `partial`, and `works` accurate.
- [ ] Keep the common S9 path byte-compatible where its architecture requires it; verify before/after builds rather than assuming.
- [ ] Do not claim a native iOS home screen, GPU acceleration, touch, or storage support without a real-device result.

## Current blockers / required inputs

1. **Build host:** the iOS 27 kernel build documented by the project requires macOS, Xcode, and Apple's Kernel Debug Kit. GitHub's current CI workflow is Linux-only and does not perform that build.
2. **Apple build inputs:** the documented iOS 27 root build requires the user's own matching iPhone 11 IPSW and the corresponding local build environment. These files must not be uploaded or committed.
3. **Hardware validation:** QEMU cannot prove ABL state, real-core errata, panel frame triggering, SMMU behavior, or UFS host state. Those require logs from the Pixel 10.
4. **Repository separation:** the common kernel fork is this repository; the Pixel-specific device and Tensor G5 SoC sources are separate repositories named in `devices/manifest.conf`. Changes to those repositories cannot be committed from this fork unless their own writable forks are available.

## Work log

- 2026-12-03: inspected `main`, the latest Claude-authored commit, the Pixel 10 port notes, the `ios-27` profile, the manifest, the pinned device repository, and the Linux CI workflow. No code or phone state changed.
