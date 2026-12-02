#ifndef OAM_SCAN_H
#define OAM_SCAN_H

#include <stdint.h>
 
#define OAM_SCAN_ENTRY_COUNT 40
#define OAM_SCAN_ENTRY_SIZE 4
#define OAM_SCAN_SIZE 0xA0
#define OAM_SCAN_MAX_SPRITES 10
#define OAM_SCAN_DOTS 80
#define OAM_SCAN_DOTS_PER_ENTRY 2

typedef struct
{
    uint8_t y;
    uint8_t x;
    uint8_t tile;
    uint8_t flags;

    uint8_t oam_index;
} OamScanEntry;

typedef struct
{
    OamScanEntry sprites[OAM_SCAN_MAX_SPRITES];

    int count;
    int index;

    int dot;
    int ly;
    int sprite_height;

    int active;
    int finished;
} OamScan;

// Initialize scanner state.
void oam_scan_init(OamScan *scan);

void oam_scan_reset(OamScan *scan);

// Begin scanning a new visible scanline.
void oam_scan_begin(
    OamScan *scan,
    int ly,
    uint8_t lcdc
);

void oam_scan_tick(
    OamScan *scan,
    const uint8_t oam[OAM_SCAN_SIZE]
);

// Check wether the scanline has finished scanning.
int oam_scan_active(const OamScan *scan);

int oam_scan_finished(const OamScan *scan);

int oam_scan_count(const OamScan *scan);

// Return a selected sprite.
const OamScanEntry *oam_scan_get(
    const OamScan *scan,
    int index
);

#endif