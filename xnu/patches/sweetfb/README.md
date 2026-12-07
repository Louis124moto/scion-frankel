# Frankel software framebuffer port

These sources are adapted from `Scion-Project/xnu`, branch
`p10/frankel-ios27`, commit
`153e1bfd0f18e4845fcd255d2f326e935a466324`.

They provide the reference CPU-only `IOMobileFramebuffer` and `IOSurfaceRoot`
implementation. The iOS 27 branch is not assumed to be hardware-validated on
Frankel or ABI-identical to the iOS 16.5 userland. This port must be audited
against XNU 8796.121.2 and the iOS 16.5 IPSW before being enabled.

The copied source is kept under the Apple Public Source License 2.0; see
`APPLE_LICENSE`. Do not relicense these files under the repository's MIT-0
license.

The integration must:
- compile only for the Frankel device;
- use the framebuffer handed off by the LGA shim/GOP through `PE_current_console`;
- use CPU surface copies only (no PowerVR dependency);
- return `kIOReturnUnsupported` for unknown selectors rather than silently
  accepting fake operations;
- implement every selector required by the iOS 16.5 IOMFB/IOSurface clients;
- be tested in QEMU before any RAM-only hardware validation.
