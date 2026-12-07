#include <stdint.h>
#include <pexpert/pexpert.h>
#include "hakios.sweetfb_platform.h"

#if defined(HAKIOS_DEVICE_IS_FRANKEL)

/*
 * The iOS 27 reference tree obtains these from its SWEET-specific XNU
 * additions. XNU 8796 has neither symbol, so provide the actual Frankel
 * boot-argument implementation here rather than a constant feature stub.
 */
extern "C" uint32_t
sweet_speed_flags(void)
{
	uint32_t flags = 0;
	PE_parse_boot_argn("sweetspeed", &flags, sizeof(flags));
	return flags;
}

/* Shared with the console/framebuffer path; starts unmuted. */
extern "C" int sweet_console_muted = 0;

#endif /* HAKIOS_DEVICE_IS_FRANKEL */
