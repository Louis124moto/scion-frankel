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
- [x] Validate the independent Frankel Linux/QEMU workflow `.github/workflows/xnu-frankel-linux.yml`: run `47201137053` succeeded end to end, including exact pinned repositories, storage audits, shim, XNU kernel, loader, RAM userland, QEMU, and artifact uploads. The earlier `efi-virtio.rom` failure was fixed by installing `ipxe-qemu`. A follow-up hardens the QEMU test to keep PID 1 alive through the loader's 60-second scheduled return and explicitly reject kernel panics (commit `1dae29f`); sustained run `47442162781` passed.
- [x] Add CI coverage for the Pixel 10 shim: source-write audit negative test, FDT host test, and ARM64 shim cross-build. These steps passed in check run `47196755767`; the full check suite is still running.
- [x] Reproduce a clean Frankel iOS 16.5 kernel/loader build and QEMU execution from this fork: run `47201137053` succeeded. The guest reached `CurrentEL=1`, executed the minimal `/sbin/launchd` as PID 1, and printed the user-space banner. The first test let PID 1 exit after 10 seconds, which predictably panicked XNU; commit `1dae29f` changed the test to keep PID 1 alive beyond the 60-second loader return. Sustained run `47442162781` passed: PID 1/UID 0 ran, XNU returned to the loader at the scheduled deadline, and the log contained no panic.
- [x] Preserve reproducible CI build logs and artifact hashes for the RAM-only QEMU probe: artifacts `xnu-frankel-build-logs` and `xnu-ios165-frankel-qemu` were uploaded in run `47201137053`. Artifact SHA-256 digests: `e3809f8f2d68fb02def839e9f955e032b68a73d940c3f7150db0c2efe4288e9e` and `cf82d9f9d95e021c0e6c81def3a54622e4f6192fde6155dfe7ff358418fc5d56`. This is CI evidence, not a local build.
- [x] Correct the Pixel 10 build notes with the repository-native command `MACHINE_CONFIG=FRANKEL OS_PROFILE=ios-27 JOBS=4 make kernel`; verified that `dxb-common.sh` honors the explicit machine override.

## Phase 1 — repository and dependency integrity

- [x] Confirm both external manifest pins are resolvable in GitHub: `scion-frankel` at `827b93e9a9d23131d3fa111a5006170c3c5053f4` and `scion-soc-lga` at `0a332c35c7a0aa795cd166599f23c5badeafc2dc`. A local sync/check is still required.
- [ ] Run `tools/hakios-device.py check`, `tools/soc-check.py`, `tools/arch-check.py --report`, `tools/docs-check.py`, and the full test suite from `.github/workflows/check.yml`.
- [x] Audit `profiles/ios-27.conf`, `profiles/ios-27.copy`, `tools/ios27/dxb-common.sh`, and `xnu/apply-series.sh`: the profile defaults to `STARLTE`, but `dxb_env` preserves an explicit `MACHINE_CONFIG=FRANKEL` override. The pinned XNU fork commit `03ac856a76f258760e66d505b23bd0e0a8c69b7b` is 123 commits after and descends from FRANKEL port commit `153e1bfd0f18e4845fcd255d2f326e935a466324`. Do not change the global profile and break the S9; build FRANKEL with the explicit override.
- [x] Verify the pinned XNU source contains the FRANKEL port history by commit ancestry. A clean local `apply-series.sh` and compile are still required.
- [x] Verify that the device and SoC repository revisions in the manifest are available and contain the expected Pixel config, shim, QEMU tests, and audit scripts.

## Phase 2 — iOS 16.5 first, Pixel 10 port

**Corrected baseline:** the pinned external `Scion-Project/scion-frankel` repository already contains `frankel_defconfig`, `frankel_ufs_defconfig`, the Tensor G5 shim integration, the read-only UFS path and a documented iOS 16.5 QEMU run that reached SpringBoard (6 November 2026). This is still QEMU-only. The shared repository's `profiles/ios-16.5.conf` independently defaults to `BCM2837`; `xnu-linux.yml` now remains a reference-only baseline workflow; the independent `xnu-frankel-linux.yml` builds the Frankel device defconfig using the `ios-16.5` profile's supported `BCM2837` XNU machine config. Frankel runtime selection remains device-tree based. The new path built the kernel, loader and minimal userland and successfully executed the RAM-root PID 1 process in QEMU. The first test let PID 1 exit after 10 seconds, causing the expected XNU panic; commit `1dae29f` changes the test to hold PID 1 beyond the loader's 60-second return and fail on any panic. The stricter run `47442162781` passed: PID 1/UID 0 remained alive until `loader_return_after=60`, and no panic occurred. Android boot-image v4/AVB packaging run `47443914986` also passed; source/toolchain provenance is being added to subsequent artifacts in commit `63b3f16`. SpringBoard reproduction remains separate and requires the iOS userland inputs.

- [x] Validate the explicit Frankel 16.5 Linux path: `make frankel_defconfig`, assert XNU `8796.121.2`, and build with the profile-supported `BCM2837` machine config (XNU 8796 rejects `FRANKEL` as a machine config). Device/SoC selection is `CONFIG_DEVICE=frankel` and `CONFIG_SOC=lga`; successful run `47201137053`.
- [x] Validate end-to-end Frankel CI run `47201137053`: exact pinned repos, no-storage/UFS-RO audits, shim, XNU kernel, loader, minimal RAM QEMU execution, artifact hashes and uploads all passed. Follow-up commit `1dae29f` strengthens the QEMU test so PID 1 must remain alive until the loader's scheduled return and any kernel panic fails the step; run `47442162781` is in progress.
- [ ] Reproduce the documented iOS 16.5 QEMU-to-SpringBoard run from the exact pinned sources and preserve logs, commands and hashes. `sysimage/unpack.sh` requires a local iOS 16.5 20F66 IPSW for iPhone10,3/10,6; it extracts the root filesystem, OS/App cryptexes, dyld shared cache and device tree. Do not commit or upload the IPSW or extracted private images. Distinguish QEMU's emulated UFS from the real Pixel's UFS controller.
- [ ] Complete the XNU 8796 vs 12377 FRANKEL audit. Confirmed so far: XNU 8796.121.2 already has the Tensor G5 GICv4 redistributor handling in `osfmk/arm64/gic_v3_irq.c` (`GICR_FRAME_SIZE_V4=0x40000`, `VLPIS`-aware stepping and explicit LGA/Frankel comments). XNU 12377 adds `config/MASTER.arm64.frankel` and `bsd/dev/frankel_stubs.c`; the latter contains deliberate no-op/refusal entry points for S9/Qualcomm subsystems, not real Pixel drivers. Do not copy these as implemented features or silently port them to iOS 16.5. Continue comparing loader, UFS and platform interfaces.
- [ ] Keep the existing iOS 27 FRANKEL path intact as a reference and regression baseline while developing iOS 16.5. Do not replace or delete it.
- [ ] Once iOS 16.5 Frankel reaches a verified milestone, evaluate forward-porting the stable Pixel 10 platform work to iOS 27. This is conditional on API compatibility and available build inputs; do not promise a successful forward port in advance.
- [x] Run the full existing check suite to completion: run `47201511064` passed, including shim audit/FDT/ARM64 build and all six Frankel storage-audit regression cases.
- [x] Add Frankel-specific negative tests in `tools/frankel-audit-test.py`: no-storage config passes; adding UFS to it fails; `ufs_write=1` fails; the UFS read-only config passes; `ufs_native_ro=0` fails; changing the LGA source's `.read_only` declaration fails. The new CI step passed in run `47201137140`.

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

- [x] Run `audit-image.py` on the Frankel no-storage config and UFS read-only config; both audits passed in trial `47197577895`. The shim source audit also passed.
- [x] Validate Android boot-image v4 + AVB packaging. CI pins the AOSP-derived `mkbootimg.py` and `avbtool.py`, uses a placeholder identity and ephemeral test key, verifies the Android v4 header, AVB footer/signature and partition digest, then deletes the image and private key. Run `47443914986` passed. This is a packaging smoke test only, not a Darwin image for the phone; a real image still requires the user's local IPSW identity.
- [ ] Produce the display probe with and without a frame kick; record SHA-256 hashes and the exact source revisions.
- [ ] Produce the no-storage XNU 8796 RAM-root image; confirm the audit rejects every storage-write route.
- [ ] Use only `fastboot boot` for the first tests. Never use `fastboot flash` or `fastboot erase`.
- [ ] Collect the shim/loader/kernel logs, framebuffer observations, CPU feature report, and ramoops output.
- [ ] Validate the new firmware-free UFS QEMU smoke test: `qemu/run-lga-ufs-smoke.sh` attaches a synthetic 64-MiB UFS logical unit read-only on the host and runs `frankel_ufs_defconfig` with `ufs_native_soc=lga-qemu`, `ufs_native_ro=1`, `ufs_native_step=4` (NOP + unit descriptors + READ CAPACITY only; no GPT, no cold-start). CI integration is in `.github/workflows/xnu-frankel-linux.yml`; run `47445364999` is queued. This tests QEMU's UFS controller, not the physical Pixel UFS host. Do not build or run the cold-start UFS path without a separate review of its hardware side effects.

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

1. **Build host / target split:** the Linux toolchain and iOS 16.5/XNU 8796.121.2 baseline are available. Frankel run `47201137053` built the kernel, loader and RAM userland and reached PID 1 in QEMU; the original short hold ended in the expected PID 1 exit panic. The stricter sustained-PID1 verification `47442162781` passed: PID 1/UID 0 remained alive until `loader_return_after=60`, the loader recovered the kernel log, and no panic occurred. Android boot-image v4/AVB smoke test `47443914986` passed after commit `dc211d9` changed the temporary image name to `boot.img`. It verified the v4 header, partition hash descriptor and AVB signature using the ephemeral test key. The minimal QEMU root is not SpringBoard. Reproducing SpringBoard requires the matching local 20F66 IPSW inputs, which are not stored in this repository.
2. **Apple build inputs:** the documented iOS 27 root build requires the user's own matching iPhone 11 IPSW and the corresponding local build environment. These files must not be uploaded or committed.
3. **Hardware validation:** QEMU cannot prove ABL state, real-core errata, panel frame triggering, SMMU behavior, or UFS host state. Those require logs from the Pixel 10.
4. **Repository separation:** the common kernel fork is this repository; the Pixel-specific device and Tensor G5 SoC sources are separate repositories named in `devices/manifest.conf`. Changes to those repositories cannot be committed from this fork unless their own writable forks are available.
5. **GPU licensing/support:** the exact DXT BVNC `71.2.2448.1212` is absent from Mesa's published PowerVR support table. The official Mesa documentation lists other Rogue BVNCs, not this DXT target. The public `TheAndersMadsen/ios-on-pixel-10` repository is a useful read-only hardware reference but has no repository-wide LICENSE file; do not copy code without path-specific licensing permission. The public `freesilicon/mesa` fork's checked-in PowerVR documentation likewise does not list this BVNC as supported.

## Work log

- 2026-12-04: added `qemu/run-lga-ufs-smoke.sh` and integrated a second `frankel_ufs_defconfig` kernel build into the dedicated CI workflow. The smoke test attaches a synthetic 64-MiB UFS LU through QEMU's `ufs`/`ufs-lu`, marks the host drive read-only, passes `ufs_native_ro=1`, selects the read-only `lga-qemu` quirks, and stops at step 4 (NOP, unit descriptors, TEST UNIT READY and READ CAPACITY; no GPT, no cold-start). It then requires PID 1 to stay alive until the loader returns, with no kernel panic. Run `47445364999` is queued; the script is invoked explicitly through `bash` because GitHub's contents API records new files as mode 100644.

- 2026-12-04: Android boot-image v4/AVB packaging test passed in run `47443914986`. `mkxnuimg.py` built a 64-MiB boot image with a 16,363,520-byte kernel payload and the expected 50-byte empty Android ramdisk stub (the loader/kernel/hello payload is in XNUP). `avbtool info_image` showed the `boot` SHA-256 descriptor and `SHA256_RSA2048`; `avbtool verify_image --key` verified both the vbmeta footer and the boot partition digest. The image and temporary private key were deleted. A first run `47442523588` caught that `verify_image` resolves the embedded partition name to `boot.img`; commit `dc211d9` fixed the temporary filename. Commit `63b3f16` adds exact source/toolchain provenance to subsequent artifacts.

- 2026-12-04: Frankel CI run `47201137053` completed successfully. The kernel was linked at `xnu-src/xnu-8796.121.2/BUILD/obj/DEVELOPMENT_ARM64_BCM2837/mach.development.bcm2837`; `tools/make-kernel.sh` correctly judged XNU's exit status 2 as only the known kext symbol-set export/import checks and verified the kernel file exists. Loader and RAM userland built. QEMU entered EL2 (`CurrentEL=1`), loaded XNU, brought up the eight-core virtual configuration, mounted devfs, started PID 1 and printed `Hello from user space on Darwin!`. The original `hello_wait=10` then let PID 1 exit, causing the expected XNU panic; this was corrected in commit `1dae29f`. Sustained run `47442162781` passed with PID 1/UID 0 alive until `loader_return_after=60`, the kernel log returned to the loader, and no panic. Both artifact ZIPs from `47201137053` were downloaded and their internal `SHA256SUMS` verified with `sha256sum -c`. Commit `d23ca52` added a pinned AOSP-derived boot-image v4/AVB packaging smoke test with placeholder identity and an ephemeral key. The first run exposed an AVB partition-name mismatch; commit `dc211d9` corrected it. Run `47443914986` passed `avbtool info_image`, `avbtool verify_image`, the Android v4 header checks and the boot partition digest check. The temporary image and private key are deleted; the image is not uploaded.
- 2026-12-04: full `check` run `47201511064` succeeded. Both `xnu-linux` reference run `47201137035` and Frankel run `47201137053` succeeded. The latest `main` commit was checked before editing; no newer Claude-authored commit was present.

- 2026-12-03: added `tools/frankel-audit-test.py` and wired it into the full check workflow. All six positive/negative storage-audit cases passed; complete check runs `47201137140`, `47201311698` and `47201511064` completed successfully.

- 2026-12-03: compared the pinned XNU 8796.121.2 and 12377.121.6 trees. The iOS 16.5 tree already contains the LGA GICv4 256-KiB redistributor-frame logic (`GICR_TYPER.VLPIS` aware). The later iOS 27 tree adds a Frankel machine config and `frankel_stubs.c`; the latter is a safety layer of no-op/refusal functions for unsupported S9/Qualcomm paths, not Pixel hardware support. Do not treat those stubs as completed drivers or backport them as features. Full platform/UFS/loader comparison remains open.

- 2026-12-03: inspected `main`, the latest Claude-authored commit, the Pixel 10 port notes, the `ios-27` profile, the manifest, the pinned device repository, and the Linux CI workflow. No code or phone state changed.
- 2026-12-03: narrowed the product target to Pixel 10 only. Other device implementations remain reference material, not compatibility requirements. User has Linux and Windows but no Mac; Linux-native build feasibility is now a priority.
- 2026-12-03: audited the existing XNU build infrastructure. `xnu-build.sh`/`xnu-deps/setup.sh` support Linux for the iOS 16.5/XNU 8796 baseline. An initial assessment incorrectly treated Frankel as iOS-27-only; later inspection of the pinned device repository found its existing iOS 16.5 config and QEMU-to-SpringBoard result. The iOS 27 path remains intact as a separate reference.
- 2026-12-03: manual run `47194709733` was cancelled by a later push because the old concurrency group was shared; push run `47195178621` was also cancelled during kernel build. Neither produced a completed build result. The concurrency policy was then changed to keep active builds running.
- 2026-12-03: corrected the 16.5 assessment after inspecting the pinned Frankel device repository: a Frankel-specific 16.5 config and QEMU-to-SpringBoard result already exist. The shared profile/workflow still defaults to BCM2837 and does not compile Frankel, so CI integration remains outstanding.
- 2026-12-03: online research confirmed upstream Linux's initial Laguna/Frankel device-tree work is described as basic boot-to-initramfs support, not a complete hardware-driver set. The exact DXT BVNC remains absent from Mesa's published PVR support list. Keep the public Pixel 10 Pro port as read-only reference because no repository-wide licence was found.

- 2026-12-03: split Pixel 10 validation into the independent `.github/workflows/xnu-frankel-linux.yml`; `.github/workflows/xnu-linux.yml` is again reference-only. The Frankel workflow syncs exact pins, asserts iOS 16.5/XNU 8796, audits no-storage and UFS read-only configurations, builds shim/kernel/loader, and QEMU-tests the minimal `userland/hello` root. This verifies the QEMU route only, not SpringBoard or the physical Pixel 10.
- 2026-12-03: check run `47196755767` passed all 58 steps. The earlier config failure was traced to the moved `CAM_S9_REAR_TURN` entry and corrected in `configs/common_defconfig`.
- 2026-12-03: pre-split `xnu-linux` trial `47196050347` remains a reference-only run. Frankel trial `47197577895` passed repository sync, defconfig, no-storage/UFS audits and shim tests, then failed at `Unsupported CURRENT_MACHINE_CONFIG FRANKEL`. The pinned README's prescribed `make frankel_defconfig && make kernel` keeps the iOS 16.5 profile machine `BCM2837`; the workflow was corrected to follow that. Corrected run `47198324370` passed toolchain/dependencies, exact pin checks, both storage audits, shim tests, XNU kernel build, loader build and RAM userland build. QEMU stopped before guest boot because `efi-virtio.rom` was missing; the workflow now installs `ipxe-qemu` and stages the ROM in commit `ed926694`. Verification run `47200404306` is queued. The earlier manual run `47194709733` was cancelled by the old shared concurrency group; workflows now have separate groups and do not cancel active builds.
