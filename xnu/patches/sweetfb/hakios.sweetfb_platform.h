#ifndef HAKIOS_SWEETFB_PLATFORM_H
#define HAKIOS_SWEETFB_PLATFORM_H

/*
 * Keep the Frankel platform selection local to the software framebuffer
 * port. The generic XNU board configuration remains unchanged.
 */
#include <bsd/dev/hakios.drivers.h>

#if defined(HAKIOS_DEVICE_IS_FRANKEL)
#ifndef ARM64_BOARD_CONFIG_FRANKEL
#define ARM64_BOARD_CONFIG_FRANKEL 1
#endif
#ifndef ARM64_BOARD_CONFIG_SWEET
#define ARM64_BOARD_CONFIG_SWEET 1
#endif
#ifndef SWEET
#define SWEET 1
#endif
#endif

#endif /* HAKIOS_SWEETFB_PLATFORM_H */
