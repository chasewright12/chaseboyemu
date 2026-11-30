#ifndef PPU_H
#define PPU_H

#include <stdint.h>
#include "../mem.h"
#include "fifo.h"
#include "fetcher.h"
#include "obj_fifo.h"
#include "sprite_fetcher.h"
#include "pixel_mixer.h"

#define LCD_W 160
#define LCD_H 144

typedef struct
{
    Mem *mem;
    uint32_t fb[LCD_W * LCD_H];

    int lcd_on;
    int dot;
    int mode;

    int window_started;
    int window_line;
    int wy_triggered;
    int stat_line;
    int off_dots;
    int frame_ready;

    uint64_t frames;

    PpuFifo bg_fifo;
    PpuFetcher fetcher;

    ObjFifo obj_fifo;
    SpriteFetcher sprite_fetcher;

    SpriteEntry line_sprites[SPRITE_MAX_PER_LINE];

    int sprite_count;
    uint16_t sprite_fetched_mask;

    int output_x;
    int fetch_discard;

    uint8_t bg_id[LCD_W];
    uint8_t bg_prio[LCD_W];
} Ppu;

void ppu_init(Ppu *ppu, Mem *mem);
void ppu_tick(Ppu *ppu, int dots);

#endif