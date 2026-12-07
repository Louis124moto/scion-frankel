#!/usr/bin/env python3
"""Install the Frankel CPU-only IOMobileFramebuffer/IOSurface port into XNU."""

from pathlib import Path
import shutil
import sys


SOURCE_FILES = (
    "SweetSurface.h",
    "SweetSurface.cpp",
    "SweetFramebuffer.cpp",
    "SweetFBCompat.cpp",
    "hakios.sweetfb_platform.h",
)
BUILD_ENTRIES = (
    "iokit/Kernel/arm/SweetSurface.cpp optional iokitcpp",
    "iokit/Kernel/arm/SweetFramebuffer.cpp optional iokitcpp",
    "iokit/Kernel/arm/SweetFBCompat.cpp optional iokitcpp",
)


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: apply.py XNU_SOURCE_ROOT", file=sys.stderr)
        return 2

    root = Path(sys.argv[1]).resolve()
    patch_dir = Path(__file__).resolve().parent
    generated_header = root / "bsd/dev/hakios.drivers.h"
    files_arm64 = root / "iokit/conf/files.arm64"

    if not generated_header.is_file():
        raise SystemExit(f"missing generated device header: {generated_header}")
    if "HAKIOS_DEVICE_IS_FRANKEL" not in generated_header.read_text():
        print("HAKIOS_SWEETFB: skipped (not a Frankel device)")
        return 0
    if not files_arm64.is_file():
        raise SystemExit(f"missing XNU IOKit source list: {files_arm64}")

    destination = root / "iokit/Kernel/arm"
    destination.mkdir(parents=True, exist_ok=True)
    for name in SOURCE_FILES:
        source = patch_dir / name
        if not source.is_file():
            raise SystemExit(f"missing port source: {source}")
        shutil.copy2(source, destination / name)

    current = files_arm64.read_text()
    missing = [entry for entry in BUILD_ENTRIES if entry not in current.splitlines()]
    if missing:
        with files_arm64.open("a") as stream:
            if current and not current.endswith("\n"):
                stream.write("\n")
            stream.write("\n# HakiOS Frankel CPU-only software display\n")
            for entry in missing:
                stream.write(entry + "\n")

    print(
        "HAKIOS_SWEETFB: installed "
        f"{len(SOURCE_FILES)} source/header files; registered "
        f"{len(BUILD_ENTRIES)} IOKit C++ translation units"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
