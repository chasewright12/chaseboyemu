#include "pixel_mixer.h"
#include <stddef.h>

static MixedPixel make_bg_pixel(MixerBgPixel bg)
{
    MixedPixel result;

    result.color_id = bg.color_id;
    result.palette = bg.palette;
    result.source = PIXEL_SOURCE_BG;

    return result;
}

static MixedPixel make_obj_pixel(const ObjPixel *obj)
{
    MixedPixel result;
    
    result.color_id = obj->color_id;
    result.palette = obj->palette;
    result.source = PIXEL_SOURCE_OBJ;

    return result;
}

// Resolve pixel priority in DMG mode.
static MixedPixel mix_dmg(
    MixerBgPixel bg,
    const ObjPixel *obj,
    uint8_t lcdc
)
{
    if (!(lcdc & MIXER_LCDC_BG_PRIORITY))
    {
        bg.color_id = 0;
        bg.palette = 0;
        bg.priority = 0;
    }

    if (!(lcdc & MIXER_LCDC_OBJ_ENABLE))
        return make_bg_pixel(bg);

    if (obj == NULL || obj->color_id == 0)
        return make_bg_pixel(bg);

    // Background color ID 0 never hides an opaque object pixel.
    if (bg.color_id == 0)
        return make_obj_pixel(obj);

    if (obj->priority)
        return make_bg_pixel(bg);

    return make_obj_pixel(obj);
}

static MixedPixel mix_cgb(
    MixerBgPixel bg,
    const ObjPixel *obj,
    uint8_t lcdc)
{
    // Objects disabled by LCDC bit 1.
    if (!(lcdc & MIXER_LCDC_OBJ_ENABLE))
        return make_bg_pixel(bg);

    // Absent or transparent object pixel.
    if (obj == NULL || obj->color_id == 0)
        return make_bg_pixel(bg);

    // CGB master background priority disabled.
    if (!(lcdc & MIXER_LCDC_BG_PRIORITY))
        return make_obj_pixel(obj);

    // Background color zero cannot hide objects.
    if (bg.color_id == 0)
        return make_obj_pixel(obj);

    // Background or object priority enabled.
    if (bg.priority || obj->priority)
        return make_bg_pixel(bg);

    return make_obj_pixel(obj);
}

MixedPixel pixel_mixer_mix(
    MixerBgPixel bg,
    const ObjPixel *obj,
    uint8_t lcdc,
    int cgb
)
{
    if (cgb)
        return mix_cgb(bg, obj, lcdc);

    return mix_dmg(bg, obj, lcdc);
}