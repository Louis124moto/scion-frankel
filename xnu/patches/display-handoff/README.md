# Frankel boot framebuffer handoff

The pinned XNU 8796 tree already contains the native CPU software display stack:
- `MiniIOMobileFramebuffer` composites IOSurface layers into the boot framebuffer;
- `MiniIOSurface` provides CPU-backed shared surfaces;
- `GenericARMPE` starts both services.

The observed QEMU log showed that the framebuffer service started with an empty
`vinfo` (0x0, depth 0), despite xnuloader discovering the GOP framebuffer
and filling `boot_args.Video`.

This patch is deliberately narrow: when the existing service starts and
`vinfo` is still unusable, it reads the `PE_Video` handoff and asks XNU's
existing `PE_initialize_console` path to map it. Invalid or incomplete
handoffs are not mapped.

No second framebuffer implementation is added. The DPU frame kicker remains
opt-in; QEMU uses the CPU software path only.