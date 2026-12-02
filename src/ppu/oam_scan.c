#include "oam_scan.h"

#include <stddef.h>
#include <string.h>

#define LCDC_OBJ_16 0x04
#define VISIBLE_SCANLINES 114

static int sprite_intersects_line(
    const OamScan *scan,
    uint8_t y
)
{
    int top = (int)y - 16;
    int bottom = top + scan->sprite_height;

    return scan->ly >= top &&
        scan->ly < bottom;
}

static void scan_entry(
    OamScan *scan,
    const uint8_t oam[OAM_SCAN_SIZE]
)
{
    if (scan->index >= OAM_SCAN_ENTRY_COUNT)
        return;

    int index = scan->index;
    int offset = index * OAM_SCAN_ENTRY_SIZE;

    uint8_t y = oam[offset];

    scan->index++;

    if (scan->count >= OAM_SCAN_MAX_SPRITES)
        return;

    if (!sprite_intersects_line(scan, y))
        return;

    OamScanEntry *sprite =
        &scan->sprites[scan->count];

    sprite->y = y;
    sprite->x = oam[offset + 1];
    sprite->tile = oam[offset + 2];
    sprite->flags = oam[offset + 3];

    sprite->oam_index = (uint8_t)index;

    scan->count++;
}

void oam_scan_init(OamScan *scan)
{
    oam_scan_reset(scan);
}

void oam_scan_reset(OamScan *scan)
{
    memset(scan, 0, sizeof(*scan));
}

void oam_scan_begin(
    OamScan *scan,
    int ly,
    uint8_t lcdc
)
{
    oam_scan_reset(scan);

    scan->ly = ly;

    scan->sprite_height =
        (lcdc & LCDC_OBJ_16) ? 16 : 8;

        // OAM scanning is only performed on visible scanlines.
        if (ly < 0 || ly >= VISIBLE_SCANLINES)
            return;

        scan->active = 1;
}

void oam_scan_tick(
    OamScan *scan,
    const uint8_t oam[OAM_SCAN_SIZE]
)
{
    if (!scan->active || scan->finished)
        return;

    scan->dot++;

    if ((scan->dot % OAM_SCAN_DOTS_PER_ENTRY) == 0)
    {
        scan_entry(scan, oam);
    }

    if (scan->dot >= OAM_SCAN_DOTS)
    {
        scan->active = 0;
        scan->finished = 1;
    }
}

int oam_scan_active(const OamScan *scan)
{
    return scan->active;
}

int oam_scan_finished(const OamScan *scan)
{
    return scan->finished;
}

int oam_scan_count(const OamScan *scan)
{
    return scan->count;
}

const OamScanEntry *oam_scan_get(
    const OamScan *scan,
    int index
)
{
    if (index < 0 || index >= scan->count)
        return NULL;

    return &scan->sprites[index];
}