#!/bin/bash
# SPDX-License-Identifier: MIT-0
# build-small-libs.sh OUT : the three small libraries of the iOS 27 root's userland (docs/ios27/INSTALL-S9.md section 4) that
# had no build recipe, laid out as the root has them, in OUT (the overlay/ directory the root build reads):
#   OUT/usr/lib/sbmtlc.dylib  tools/ios27/metal/sbmtlc.c: inserted into Metal clients other than backboardd (sweetinject), so that
#                             the kernel starts them with ptrauth_disabled=1 and dyld takes the arm64 Metal plug-in; os_log capture
#   OUT/usr/lib/m.dylib       the same and tools/ios27/metal/sbwall.m (the stop-gap static wallpaper), for PosterBoard and
#                             SpringBoard: the kernel's built-in sweetinject names it
#   OUT/usr/lib/b.dylib       tools/ios27/brightness/sbbright.m: the brightness slider, in backboardd (built-in sweetinject)
# As the test phones' copies were made (28 November 2026, read from them): arm64, iOS 16.0 minimum, Xcode 16.4's iPhoneOS
# SDK (DEVELOPER_DIR, as for the kernel), ad hoc signed. Nothing of Apple's is copied: the SDK's headers and stubs are linked
# against, as for any program. A few seconds.
set -euo pipefail
OUT=${1:?usage: build-small-libs.sh OUT_DIR}
T27=$(cd "$(dirname "$0")/.." && pwd)
: "${DEVELOPER_DIR:?DEVELOPER_DIR: Xcode 16.4 (export DEVELOPER_DIR=/Applications/Xcode_16.4.app/Contents/Developer)}"
export DEVELOPER_DIR
SDK=$(xcrun --sdk iphoneos --show-sdk-path)
CC=(xcrun --sdk iphoneos clang -arch arm64 -miphoneos-version-min=16.0 -isysroot "$SDK" -O2 -Wall -Wno-unused-function)
mkdir -p "$OUT/usr/lib"
"${CC[@]}" -dynamiclib -install_name /usr/lib/sbmtlc.dylib -framework CoreFoundation \
	"$T27/metal/sbmtlc.c" -o "$OUT/usr/lib/sbmtlc.dylib"
"${CC[@]}" -dynamiclib -install_name /usr/lib/sbmtlc.dylib -fobjc-arc -framework CoreFoundation -framework Foundation \
	-weak_framework UIKit -framework QuartzCore -framework CoreGraphics -lobjc \
	"$T27/metal/sbmtlc.c" "$T27/metal/sbwall.m" -o "$OUT/usr/lib/m.dylib"
"${CC[@]}" -dynamiclib -install_name /usr/lib/b.dylib -fobjc-arc -framework Foundation -lobjc \
	"$T27/brightness/sbbright.m" -o "$OUT/usr/lib/b.dylib"
for f in sbmtlc m b; do
	codesign -f -s - "$OUT/usr/lib/$f.dylib" 2>/dev/null
	echo "build-small-libs: $OUT/usr/lib/$f.dylib $(shasum -a 256 "$OUT/usr/lib/$f.dylib" | cut -c1-16)"
done
