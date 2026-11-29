#ifndef PIXEL_MIXER_H
#define PIXEL_MIXER_H

#include <stdint.h>
#include "obj_fifo.h"

#define MIXER_LCDC_BG_PRIORITY 0x01
#define MIXER_LCDC_OBJ_ENABLE 0x02

typedef enum
{
    PIXEL_SOURCE_BG = 0,
    PIXEL_SOURCE_OBJ
} PixelSource;

typedef struct
{
    uint8_t color_id;
    uint8_t palette;
    uint8_t priority;
} MixerBgPixel;

typedef struct
{
    uint8_t color_id;
    uint8_t palette;
    PixelSource source;
} MixedPixel;

/*
* Resolve DMG/CGB background and object pixel priority.
*
* A NULL object pointer represents an absent sprite pixel.
*/
MixedPixel pixel_mixer_mix(
    MixerBgPixel bg,
    const ObjPixel *obj,
    uint8_t lcdc,
    int cgb
);

#endif