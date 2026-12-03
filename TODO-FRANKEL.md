# Pixel 10 (frankel) port — engineering TODO

**Scope:** bring up Scion's bare-metal XNU path exclusively on the Google Pixel 10 (Tensor G5 / `lga`). Other device trees, drivers, configs and tests are retained as read-only engineering references; they are not compatibility targets and must not constrain the Frankel design.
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
- [ ] Run the repository's complete CI checks from this fork. The workflow is active and now supports manual dispatch, but the Actions API still reports no workflow runs; the fork owner may need to enable Actions.
- [x] Add CI coverage for the Pixel 10 shim: source-write audit negative test, FDT host test, and ARM64 shim cross-build.
- [ ] Reproduce a clean FRANKEL build and QEMU boot from this fork.
- [ ] Obtain a reproducible local build log and artifact hashes for the RAM-only probe images.
- [x] Correct the Pixel 10 build notes with the repository-native command `MACHINE_CONFIG=FRANKEL OS_PROFILE=ios-27 JOBS=4 make kernel`; verified that `dxb-common.sh` honors the explicit machine override.

## Phase 1 — repository and dependency integrity

- [x] Confirm both external manifest pins are resolvable in GitHub: `scion-frankel` at `827b93e9a9d23131d3fa111a5006170c3c5053f4` and `scion-soc-lga` at `0a332c35c7a0aa795cd166599f23c5badeafc2dc`. A local sync/check is still required.
- [ ] Run `tools/hakios-device.py check`, `tools/soc-check.py`, `tools/arch-check.py --report`, `tools/docs-check.py`, and the full test suite from `.github/workflows/check.yml`.
- [x] Audit `profiles/ios-27.conf`, `profiles/ios-27.copy`, `tools/ios27/dxb-common.sh`, and `xnu/apply-series.sh`: the profile defaults to `STARLTE`, but `dxb_env` preserves an explicit `MACHINE_CONFIG=FRANKEL` override. The pinned XNU fork commit `03ac856a76f258760e66d505b23bd0e0a8c69b7b` is 123 commits after and descends from FRANKEL port commit `153e1bfd0f18e4845fcd255d2f326e935a466324`. Do not change the global profile and break the S9; build FRANKEL with the explicit override.
- [x] Verify the pinned XNU source contains the FRANKEL port history by commit ancestry. A clean local `apply-series.sh` and compile are still required.
- [x] Verify that the device and SoC repository revisions in the manifest are available and contain the expected Pixel config, shim, QEMU tests, and audit scripts.

## Phase 2 — iOS 16.5 first, Pixel 10 port

**Primary milestone:** make the first bare-metal Pixel 10 port target iOS 16.5, using the older XNU 8796.121.2 base and the existing Linux/Theos build chain. This is a feasibility-first strategy, not an assumption that the port is already easier: the current `ios-16.5` profile targets `BCM2837`, and the Pixel 10 FRANKEL machine configuration currently lives in the later XNU 12377/iOS 27 line. A backward port of the required Frankel platform code, SoC glue and drivers must be evaluated and implemented before calling this target real.

- [ ] Run the existing `xnu-linux.yml` workflow and establish a clean, reproducible Linux iOS 16.5 baseline build. Its current output is `mach.development.bcm2837`, not a Pixel 10 kernel; treat it only as proof of the older Linux build pipeline.
- [ ] Map the FRANKEL-specific XNU 12377 changes (machine config, platform startup, interrupt controller, timer, memory map, UART/console, FDT/ACPI assumptions and shim interfaces) against XNU 8796. Identify which pieces can be backported and which depend on newer XNU APIs.
- [ ] Create an iOS 16.5 FRANKEL machine configuration and port the minimum Tensor G5/Pixel 10 bring-up path. Do not copy the S9/BCM2837 target configuration as if it were compatible.
- [ ] Validate the iOS 16.5 Frankel build on Linux, first with compile/link checks and then QEMU where the hardware model permits. QEMU success is not physical-device proof.
- [ ] Keep the existing iOS 27 FRANKEL path intact as a reference and regression baseline while developing iOS 16.5. Do not replace or delete it.
- [ ] Once iOS 16.5 Frankel reaches a verified milestone, evaluate forward-porting the stable Pixel 10 platform work to iOS 27. This is conditional on API compatibility and available build inputs; do not promise a successful forward port in advance.
- [ ] Run the existing iOS 27 tests and image-audit tests. The shim audit/FDT tests and ARM64 cross-build are wired into `check.yml` but still need a successful CI run.
- [ ] Add automated tests for FRANKEL-specific invariants without duplicating existing checks.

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
- [x] Identify the exact PowerVR target: DXT-48-1536, BVNC `71.2.2448.1212` (Volcanic). Mesa's published PVR support table does not list this BVNC; it is not a drop-in supported target. See [Mesa PVR support](https://docs.mesa3d.org/drivers/powervr.html) and [Imagination's open-source driver overview](https://developer.imaginationtech.com/solutions/open-source-gpu-driver/).
- [ ] PowerVR: find a license-compatible implementation path for DXT. The public `TheAndersMadsen/ios-on-pixel-10` repo states that it has no repository-wide licence; its implementation must not be copied wholesale. Treat it as read-only technical reference only. Do not import code until each exact path's license, hardware match, kernel/userspace interface, and build feasibility are established.
- [ ] Audio, battery, thermal, USB, Wi-Fi, Bluetooth, cellular: identify chips and firmware requirements from public sources; implement only after the earlier boot path is stable.
- [ ] Update `device.conf` only when the corresponding feature has been observed on the Pixel 10 itself.

## Phase 5 — release-quality evidence

- [ ] Run all host tests and CI after each code change.
- [ ] Record build inputs, toolchain versions, source SHAs, image hashes, and exact device logs.
- [ ] Update the Pixel device documentation from evidence; keep `missing`, `partial`, and `works` accurate.
- [x] Drop cross-device compatibility as a product requirement. Keep S9 and other device code/tests available as reference material; avoid deleting or casually rewriting them, but Frankel-specific architecture and performance take priority.
- [ ] Do not claim a native iOS home screen, GPU acceleration, touch, or storage support without a real-device result.

## Current blockers / required inputs

1. **Build host / target split:** the existing `xnu-linux.yml` workflow uses Linux + Theos + the iPhoneOS 16.5 SDK, but currently compiles `BCM2837`; it is not a Pixel 10 build. The current Frankel device configuration is in the later XNU 12377/iOS 27 line. The key engineering risk is whether the FRANKEL platform port can be backported to XNU 8796.121.2 without depending on newer XNU interfaces.
2. **Apple build inputs:** the documented iOS 27 root build requires the user's own matching iPhone 11 IPSW and the corresponding local build environment. These files must not be uploaded or committed.
3. **Hardware validation:** QEMU cannot prove ABL state, real-core errata, panel frame triggering, SMMU behavior, or UFS host state. Those require logs from the Pixel 10.
4. **Repository separation:** the common kernel fork is this repository; the Pixel-specific device and Tensor G5 SoC sources are separate repositories named in `devices/manifest.conf`. Changes to those repositories cannot be committed from this fork unless their own writable forks are available.
5. **GPU licensing/support:** the exact DXT BVNC is absent from Mesa's published PVR support list. The most relevant public Pixel 10 Pro implementation repository explicitly grants no repository-wide licence, so its code is not safe to import as-is.

## Work log

- 2026-12-03: inspected `main`, the latest Claude-authored commit, the Pixel 10 port notes, the `ios-27` profile, the manifest, the pinned device repository, and the Linux CI workflow. No code or phone state changed.
- 2026-12-03: narrowed the product target to Pixel 10 only. Other device implementations remain reference material, not compatibility requirements. User has Linux and Windows but no Mac; Linux-native build feasibility is now a priority.
- 2026-12-03: audited the existing XNU build infrastructure. `xnu-build.sh`/`xnu-deps/setup.sh` support Linux for the iOS 16.5/XNU 8796 baseline. The `xnu-linux.yml` workflow currently builds `BCM2837`, not Frankel. The Pixel 10 machine port is currently in XNU 12377/iOS 27, so an iOS 16.5 Frankel backport is a distinct engineering task. The iOS 27 path remains intact as a later forward-port target.
- 2026-12-03: confirmed the GitHub Actions workflow files are present and active, but the Actions API still reports zero runs. The repository owner must enable Actions in the fork before push/manual workflow triggers can execute.
