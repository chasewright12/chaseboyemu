from test_hdma import run_test


SOURCE = r"""
#include <assert.h>
#include <stdio.h>
#include <stdint.h>
#include <stddef.h>

#include "pixel_mixer.h"

#define LCDC_BOTH 0x03
#define LCDC_BG   0x01
#define LCDC_OBJ  0x02

static MixerBgPixel make_bg(
    uint8_t color,
    uint8_t palette,
    uint8_t priority
)
{
    MixerBgPixel pixel = {0};

    pixel.color_id = color;
    pixel.palette = palette;
    pixel.priority = priority;

    return pixel;
}

static ObjPixel make_obj(
    uint8_t color,
    uint8_t palette,
    uint8_t priority
)
{
    ObjPixel pixel = {0};

    pixel.color_id = color;
    pixel.palette = palette;
    pixel.priority = priority;

    return pixel;
}

static void expect_bg(
    MixedPixel result,
    uint8_t color,
    uint8_t palette
)
{
    assert(result.source == PIXEL_SOURCE_BG);
    assert(result.color_id == color);
    assert(result.palette == palette);
}

static void expect_obj(
    MixedPixel result,
    uint8_t color,
    uint8_t palette
)
{
    assert(result.source == PIXEL_SOURCE_OBJ);
    assert(result.color_id == color);
    assert(result.palette == palette);
}

static void test_dmg_no_object(void)
{
    MixerBgPixel bg = make_bg(2, 0, 0);

    expect_bg(
        pixel_mixer_mix(bg, NULL, LCDC_BOTH, 0),
        2, 0
    );

    puts("PASS: DMG absent object");
}

static void test_dmg_transparent_object(void)
{
    MixerBgPixel bg = make_bg(2, 0, 0);
    ObjPixel obj = make_obj(0, 1, 0);

    expect_bg(
        pixel_mixer_mix(bg, &obj, LCDC_BOTH, 0),
        2, 0
    );

    puts("PASS: DMG object transparency");
}

static void test_dmg_objects_disabled(void)
{
    MixerBgPixel bg = make_bg(2, 0, 0);
    ObjPixel obj = make_obj(3, 1, 0);

    expect_bg(
        pixel_mixer_mix(bg, &obj, LCDC_BG, 0),
        2, 0
    );

    puts("PASS: DMG objects disabled");
}

static void test_dmg_bg_disabled(void)
{
    MixerBgPixel bg = make_bg(3, 0, 0);
    ObjPixel obj = make_obj(2, 1, 1);

    expect_obj(
        pixel_mixer_mix(bg, &obj, LCDC_OBJ, 0),
        2, 1
    );

    puts("PASS: DMG background disabled");
}

static void test_dmg_all_disabled(void)
{
    MixerBgPixel bg = make_bg(3, 0, 0);
    ObjPixel obj = make_obj(2, 1, 0);

    expect_bg(
        pixel_mixer_mix(bg, &obj, 0, 0),
        0, 0
    );

    puts("PASS: DMG background and objects disabled");
}

static void test_dmg_bg_color_zero(void)
{
    MixerBgPixel bg = make_bg(0, 0, 0);
    ObjPixel obj = make_obj(3, 1, 1);

    expect_obj(
        pixel_mixer_mix(bg, &obj, LCDC_BOTH, 0),
        3, 1
    );

    puts("PASS: DMG background color zero");
}

static void test_dmg_obj_behind_bg(void)
{
    MixerBgPixel bg = make_bg(2, 0, 0);
    ObjPixel obj = make_obj(3, 1, 1);

    expect_bg(
        pixel_mixer_mix(bg, &obj, LCDC_BOTH, 0),
        2, 0
    );

    puts("PASS: DMG object behind background");
}

static void test_dmg_obj_in_front(void)
{
    MixerBgPixel bg = make_bg(2, 0, 0);
    ObjPixel obj = make_obj(3, 1, 0);

    expect_obj(
        pixel_mixer_mix(bg, &obj, LCDC_BOTH, 0),
        3, 1
    );

    puts("PASS: DMG object in front of background");
}

static void test_dmg_ignore_bg_priority(void)
{
    MixerBgPixel bg = make_bg(2, 0, 1);
    ObjPixel obj = make_obj(3, 1, 0);

    expect_obj(
        pixel_mixer_mix(bg, &obj, LCDC_BOTH, 0),
        3, 1
    );

    puts("PASS: DMG ignores CGB tile priority");
}

static void test_dmg_palette_preservation(void)
{
    MixerBgPixel bg = make_bg(1, 0, 0);
    ObjPixel obj = make_obj(2, 1, 0);

    expect_obj(
        pixel_mixer_mix(bg, &obj, LCDC_BOTH, 0),
        2, 1
    );

    puts("PASS: DMG object palette preservation");
}

static void test_cgb_no_object(void)
{
    MixerBgPixel bg = make_bg(2, 5, 1);

    expect_bg(
        pixel_mixer_mix(bg, NULL, LCDC_BOTH, 1),
        2, 5
    );

    puts("PASS: CGB absent object");
}

static void test_cgb_transparent_object(void)
{
    MixerBgPixel bg = make_bg(2, 4, 0);
    ObjPixel obj = make_obj(0, 7, 0);

    expect_bg(
        pixel_mixer_mix(bg, &obj, LCDC_BOTH, 1),
        2, 4
    );

    puts("PASS: CGB object transparency");
}

static void test_cgb_objects_disabled(void)
{
    MixerBgPixel bg = make_bg(2, 3, 0);
    ObjPixel obj = make_obj(3, 7, 0);

    expect_bg(
        pixel_mixer_mix(bg, &obj, LCDC_BG, 1),
        2, 3
    );

    puts("PASS: CGB objects disabled");
}

static void test_cgb_master_priority_disabled(void)
{
    MixerBgPixel bg = make_bg(3, 5, 1);
    ObjPixel obj = make_obj(2, 7, 1);

    expect_obj(
        pixel_mixer_mix(bg, &obj, LCDC_OBJ, 1),
        2, 7
    );

    puts("PASS: CGB master priority disabled");
}

static void test_cgb_bg_preserved(void)
{
    MixerBgPixel bg = make_bg(3, 6, 1);

    expect_bg(
        pixel_mixer_mix(bg, NULL, 0, 1),
        3, 6
    );

    puts("PASS: CGB background remains visible");
}

static void test_cgb_bg_color_zero(void)
{
    MixerBgPixel bg = make_bg(0, 4, 0);
    ObjPixel obj = make_obj(3, 7, 1);

    expect_obj(
        pixel_mixer_mix(bg, &obj, LCDC_BOTH, 1),
        3, 7
    );

    puts("PASS: CGB background color zero");
}

static void test_cgb_bg_priority(void)
{
    MixerBgPixel bg = make_bg(2, 5, 1);
    ObjPixel obj = make_obj(3, 7, 0);

    expect_bg(
        pixel_mixer_mix(bg, &obj, LCDC_BOTH, 1),
        2, 5
    );

    puts("PASS: CGB background tile priority");
}

static void test_cgb_obj_priority(void)
{
    MixerBgPixel bg = make_bg(2, 4, 0);
    ObjPixel obj = make_obj(3, 7, 1);

    expect_bg(
        pixel_mixer_mix(bg, &obj, LCDC_BOTH, 1),
        2, 4
    );

    puts("PASS: CGB object behind background");
}

static void test_cgb_both_priorities(void)
{
    MixerBgPixel bg = make_bg(2, 5, 1);
    ObjPixel obj = make_obj(3, 7, 1);

    expect_bg(
        pixel_mixer_mix(bg, &obj, LCDC_BOTH, 1),
        2, 5
    );

    puts("PASS: CGB combined priority flags");
}

static void test_cgb_color_zero_overrides_priority(void)
{
    MixerBgPixel bg = make_bg(0, 5, 1);
    ObjPixel obj = make_obj(3, 7, 1);

    expect_obj(
        pixel_mixer_mix(bg, &obj, LCDC_BOTH, 1),
        3, 7
    );

    puts("PASS: CGB color zero overrides priority");
}

static void test_cgb_obj_in_front(void)
{
    MixerBgPixel bg = make_bg(2, 5, 0);
    ObjPixel obj = make_obj(3, 7, 0);

    expect_obj(
        pixel_mixer_mix(bg, &obj, LCDC_BOTH, 1),
        3, 7
    );

    puts("PASS: CGB object in front of background");
}

static void test_cgb_palette_preservation(void)
{
    MixerBgPixel bg = make_bg(2, 6, 0);
    ObjPixel obj = make_obj(1, 7, 0);

    expect_obj(
        pixel_mixer_mix(bg, &obj, LCDC_BOTH, 1),
        1, 7
    );

    expect_bg(
        pixel_mixer_mix(bg, &obj, LCDC_BG, 1),
        2, 6
    );

    puts("PASS: CGB palette preservation");
}

static void test_priority_matrix(void)
{
    unsigned int cases = 0;

    for (int cgb = 0; cgb <= 1; cgb++)
    {
        for (int lcdc = 0; lcdc < 4; lcdc++)
        {
            for (int bg_color = 0; bg_color < 4; bg_color++)
            {
                for (int obj_color = 0; obj_color < 4; obj_color++)
                {
                    for (int bg_prio = 0; bg_prio < 2; bg_prio++)
                    {
                        for (int obj_prio = 0; obj_prio < 2; obj_prio++)
                        {
                            MixerBgPixel bg = make_bg(
                                bg_color, 0, bg_prio
                            );

                            ObjPixel obj = make_obj(
                                obj_color, 1, obj_prio
                            );

                            MixedPixel result = pixel_mixer_mix(
                                bg, &obj, lcdc, cgb
                            );

                            int bg_enabled = (lcdc & 1) != 0;
                            int obj_enabled = (lcdc & 2) != 0;

                            int effective_bg =
                                (!cgb && !bg_enabled)
                                ? 0 : bg_color;

                            int obj_visible =
                                obj_enabled &&
                                obj_color != 0 &&
                                (
                                    !bg_enabled ||
                                    effective_bg == 0 ||
                                    (
                                        !obj_prio &&
                                        (!cgb || !bg_prio)
                                    )
                                );

                            if (obj_visible)
                            {
                                expect_obj(
                                    result, obj_color, 1
                                );
                            }
                            else
                            {
                                expect_bg(
                                    result, effective_bg, 0
                                );
                            }

                            cases++;
                        }
                    }
                }
            }
        }
    }

    assert(cases == 512);

    printf(
        "PASS: exhaustive priority matrix (%u cases)\n",
        cases
    );
}

int main(void)
{
    /* DMG */
    test_dmg_no_object();
    test_dmg_transparent_object();
    test_dmg_objects_disabled();
    test_dmg_bg_disabled();
    test_dmg_all_disabled();
    test_dmg_bg_color_zero();
    test_dmg_obj_behind_bg();
    test_dmg_obj_in_front();
    test_dmg_ignore_bg_priority();
    test_dmg_palette_preservation();

    /* CGB */
    test_cgb_no_object();
    test_cgb_transparent_object();
    test_cgb_objects_disabled();
    test_cgb_master_priority_disabled();
    test_cgb_bg_preserved();
    test_cgb_bg_color_zero();
    test_cgb_bg_priority();
    test_cgb_obj_priority();
    test_cgb_both_priorities();
    test_cgb_color_zero_overrides_priority();
    test_cgb_obj_in_front();
    test_cgb_palette_preservation();

    /* Exhaustive validation */
    test_priority_matrix();

    puts("\nAll pixel mixer tests passed.");

    return 0;
}
"""


if __name__ == "__main__":
    run_test("test_pixel_mixer", SOURCE)
