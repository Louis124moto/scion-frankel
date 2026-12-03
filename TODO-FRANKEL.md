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
- [x] Fix `xnu-linux.yml` concurrency so a push no longer cancels a long manual build: event-specific groups and `cancel-in-progress: false`.
- [x] Correct generated `configs/common_defconfig` after Claude moved `CAM_S9_REAR_TURN` from User space to Cameras; `listing common` now passes in check run `47196755767`.
- [ ] Validate the new Frankel Linux/QEMU path in `xnu-linux.yml`. The latest run `47196755719` is pending; an earlier trial `47196050347` is still compiling the reference SoC matrix.
- [x] Add CI coverage for the Pixel 10 shim: source-write audit negative test, FDT host test, and ARM64 shim cross-build. These steps passed in check run `47196755767`; the full check suite is still running.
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

**Corrected baseline:** the pinned external `Scion-Project/scion-frankel` repository already contains `frankel_defconfig`, `frankel_ufs_defconfig`, the Tensor G5 shim integration, the read-only UFS path and a documented iOS 16.5 QEMU run that reached SpringBoard (6 November 2026). This is still QEMU-only. The shared repository's `profiles/ios-16.5.conf` independently defaults to `BCM2837`; `xnu-linux.yml` now preserves that baseline and adds an explicit Frankel build path with `MACHINE=FRANKEL`. The new path still needs a successful CI build and QEMU result; the SpringBoard reproduction remains a separate task requiring the iOS userland inputs.

- [ ] Finish run `47194709733` and confirm the Linux baseline result. Do not label its `mach.development.bcm2837` output as a Pixel 10 kernel.
- [ ] Validate the explicit Frankel 16.5 Linux path added to `xnu-linux.yml`: `make frankel_defconfig`, assert XNU `8796.121.2`, then build with `MACHINE=FRANKEL`. Keep the shared `ios-16.5` profile default at BCM2837.
- [ ] Validate the Frankel CI path now present in `xnu-linux.yml`: sync exact pinned `scion-frankel`/`scion-soc-lga` revisions, audit the no-storage and read-only-UFS configs, build the shim/kernel/loader, QEMU-test a minimal RAM userland, and upload hashes/logs. Latest run `47196755719` is pending.
- [ ] Reproduce the documented iOS 16.5 QEMU-to-SpringBoard run from the exact pinned sources and preserve logs, commands and hashes. Distinguish QEMU's emulated UFS from the real Pixel's UFS controller.
- [ ] Audit the XNU 8796 FRANKEL code against the XNU 12377 FRANKEL port. Record which platform code is already shared and which interfaces need backporting; do not assume the whole later port must be rewritten.
- [ ] Keep the existing iOS 27 FRANKEL path intact as a reference and regression baseline while developing iOS 16.5. Do not replace or delete it.
- [ ] Once iOS 16.5 Frankel reaches a verified milestone, evaluate forward-porting the stable Pixel 10 platform work to iOS 27. This is conditional on API compatibility and available build inputs; do not promise a successful forward port in advance.
- [ ] Run the full existing check suite to completion. The shim audit/FDT tests, ARM64 cross-build and generated-config consistency test passed in run `47196755767`; the remaining suite is still running.
- [ ] Add automated tests for FRANKEL-specific invariants without duplicating existing checks.

## Existing Pixel 10 functionality (evidence-based)

These are implementation/QEMU results, not claims that the bare-metal port has booted on the phone:

- [x] Device-specific repository and configuration exist: `frankel_defconfig`, `frankel_ufs_defconfig`, image packer, image audit and first-test documentation.
- [x] Boot chain is implemented in source: Google ABL -> Tensor G5 EL2 shim -> `xnuloader` -> XNU. Android boot-image v4 packaging and AVB hash-footer generation are present.
- [x] Tensor G5 shim has source-write auditing, FDT host tests and an ARM64 cross-build wired into the common `.github/workflows/check.yml`; all three passed in check run `47196755767`.
- [x] QEMU path: GICv3/v4 setup, PSCI HVC CPU bring-up and eight virtual CPUs are documented as working under QEMU.
- [x] Display path: ABL framebuffer discovery and a command-mode panel frame-kick implementation exist; the kick was exercised against RAM-mapped controller registers in QEMU, not the physical panel.
- [x] Read-only UFS driver exists. The Frankel device README records iOS 16.5 reaching SpringBoard in QEMU using QEMU's UFS device. This does not prove Google's physical UFS host, DMA/SMMU or ABL hand-off.
- [x] iOS 27 FRANKEL kernel builds and reaches Apple's `launchd` boot tasks in QEMU on one and eight virtual CPUs; it stops at `mount-phase-1` because the intentionally read-only root cannot be remounted writable.
- [x] Separate Android AVF/pKVM route: iOS 16.5 reached the home screen in a VM on a Pixel 10 through the Scion app. This is not a bare-metal boot.
- [ ] No bare-metal image has been run on a physical Pixel 10. `device.conf` correctly leaves every hardware feature at `partial` or `missing`.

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

1. **Build host / target split:** the Linux toolchain and iOS 16.5/XNU 8796.121.2 baseline are available. The pinned Frankel device repository already documents an iOS 16.5 QEMU-to-SpringBoard run; the common workflow now adds an explicit `MACHINE=FRANKEL` build and a minimal QEMU boot test. Those new CI steps are not yet validated. Reproducing SpringBoard requires the matching iOS userland/system image, which is not stored in this repository.
2. **Apple build inputs:** the documented iOS 27 root build requires the user's own matching iPhone 11 IPSW and the corresponding local build environment. These files must not be uploaded or committed.
3. **Hardware validation:** QEMU cannot prove ABL state, real-core errata, panel frame triggering, SMMU behavior, or UFS host state. Those require logs from the Pixel 10.
4. **Repository separation:** the common kernel fork is this repository; the Pixel-specific device and Tensor G5 SoC sources are separate repositories named in `devices/manifest.conf`. Changes to those repositories cannot be committed from this fork unless their own writable forks are available.
5. **GPU licensing/support:** the exact DXT BVNC `71.2.2448.1212` is absent from Mesa's published PowerVR support table. The official Mesa documentation lists other Rogue BVNCs, not this DXT target. The public `TheAndersMadsen/ios-on-pixel-10` repository is a useful read-only hardware reference but has no repository-wide LICENSE file; do not copy code without path-specific licensing permission. The public `freesilicon/mesa` fork's checked-in PowerVR documentation likewise does not list this BVNC as supported.

## Work log

- 2026-12-03: inspected `main`, the latest Claude-authored commit, the Pixel 10 port notes, the `ios-27` profile, the manifest, the pinned device repository, and the Linux CI workflow. No code or phone state changed.
- 2026-12-03: narrowed the product target to Pixel 10 only. Other device implementations remain reference material, not compatibility requirements. User has Linux and Windows but no Mac; Linux-native build feasibility is now a priority.
- 2026-12-03: audited the existing XNU build infrastructure. `xnu-build.sh`/`xnu-deps/setup.sh` support Linux for the iOS 16.5/XNU 8796 baseline. The `xnu-linux.yml` workflow currently builds `BCM2837`, not Frankel. The Pixel 10 machine port is currently in XNU 12377/iOS 27, so an iOS 16.5 Frankel backport is a distinct engineering task. The iOS 27 path remains intact as a later forward-port target.
- 2026-12-03: owner enabled Actions and manually started run `47194709733` (`xnu-linux`). It reached dependency setup; the run was still in progress at the last poll.
- 2026-12-03: corrected the 16.5 assessment after inspecting the pinned Frankel device repository: a Frankel-specific 16.5 config and QEMU-to-SpringBoard result already exist. The shared profile/workflow still defaults to BCM2837 and does not compile Frankel, so CI integration remains outstanding.
- 2026-12-03: online research confirmed upstream Linux's initial Laguna/Frankel device-tree work is described as basic boot-to-initramfs support, not a complete hardware-driver set. The exact DXT BVNC remains absent from Mesa's published PVR support list. Keep the public Pixel 10 Pro port as read-only reference because no repository-wide licence was found.

- 2026-12-03: added the Frankel path to `.github/workflows/xnu-linux.yml`: exact manifest sync, iOS 16.5/XNU 8796 assertion, no-storage and read-only-UFS audits, Tensor G5 shim build, `MACHINE=FRANKEL` kernel build, placeholder-identity loader build, and QEMU boot with the minimal `userland/hello` root. This verifies the QEMU route only, not SpringBoard or the physical Pixel 10.
- 2026-12-03: the check workflow passed the Pixel 10 shim audit/FDT/ARM64 build and the generated-config consistency test in run `47196755767`; the full suite is still in progress. The earlier config failure was traced to the moved `CAM_S9_REAR_TURN` entry and corrected in `configs/common_defconfig`.
- 2026-12-03: the Frankel Linux build workflow run `47196050347` is still in the reference SoC compile stage; the corrected latest run `47196755719` is pending. The earlier manual run `47194709733` was cancelled when a push shared its concurrency group; the workflow now separates event groups and does not cancel active builds.
