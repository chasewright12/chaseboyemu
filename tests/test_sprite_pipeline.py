from test_hdma import run_test

SOURCE=r'''
#include <assert.h>
#include <stdio.h>
#include <stdint.h>
#include <string.h>

#include "mem.h"
#include "ppu.h"

#define WHITE 0xFFFFFFFFu
#define LIGHT 0xFFAAAAAAu
#define DARK  0xFF555555u
#define BLACK 0xFF000000u

#define RED   0xFFFF0000u
#define GREEN 0xFF00FF00u
#define BLUE  0xFF0000FFu

static Mem mem;
static Ppu ppu;

static void setup(int cgb)
{
    memset(&mem, 0, sizeof(mem));

    mem.cgb = cgb;

    mem.io[0x40] = 0x93;

    mem.io[0x47] = 0xE4;
    mem.io[0x48] = 0xE4;
    mem.io[0x49] = 0xE4;

    ppu_init(&ppu, &mem);
}

static void set_tile(
    int bank,
    int tile,
    uint8_t low,
    uint8_t high
)
{
    for (int row = 0; row < 8; row++)
    {
        int address = tile * 16 + row * 2;

        mem.vram[bank][address] = low;
        mem.vram[bank][address + 1] = high;
    }
}

static void set_sprite(
    int index,
    int x,
    int y,
    int tile,
    uint8_t flags
)
{
    int offset = index * 4;

    mem.oam[offset] = (uint8_t)(y + 16);
    mem.oam[offset + 1] = (uint8_t)(x + 8);
    mem.oam[offset + 2] = (uint8_t)tile;
    mem.oam[offset + 3] = flags;
}

static void set_color(
    uint8_t *ram,
    int palette,
    int color,
    uint16_t rgb555
)
{
    int offset = palette * 8 + color * 2;

    ram[offset] = rgb555 & 0xFF;
    ram[offset + 1] = rgb555 >> 8;
}

static void render_line(void)
{
    ppu_tick(&ppu, 80);

    assert(ppu.mode == 3);

    int remaining = 376;

    while (ppu.mode == 3 && remaining-- > 0)
        ppu_tick(&ppu, 1);

    assert(ppu.mode == 0);
    assert(ppu.output_x == LCD_W);
}

static void test_pipeline_initialization(void)
{
    setup(0);

    assert(obj_fifo_empty(&ppu.obj_fifo));

    assert(!sprite_fetcher_busy(
    &ppu.sprite_fetcher));

    assert(ppu.sprite_count == 0);
    assert(ppu.sprite_fetched_mask == 0);

    puts("PASS: sprite pipeline initialization");
}

/* DMG rendering */
static void test_dmg_sprite_rendering(void)
{
    setup(0);

    set_tile(0, 1, 0xFF, 0xFF);
    set_sprite(0, 16, 0, 1, 0);

    render_line();

    assert(ppu.fb[15] == WHITE);

    for (int x = 16; x < 24; x++)
        assert(ppu.fb[x] == BLACK);

    assert(ppu.fb[24] == WHITE);

    puts("PASS: DMG sprite rendering");
}

static void test_sprite_rendered_during_mode3(void)
{
    setup(0);

    set_tile(0, 1, 0xFF, 0xFF);
    set_sprite(0, 0, 0, 1, 0);

    ppu_tick(&ppu, 80);

    for (int i = 0;
        i < 100 && ppu.output_x == 0;
        i++)
    {
        ppu_tick(&ppu, 1);
    }

    assert(ppu.mode == 3);
    assert(ppu.output_x > 0);
    assert(ppu.fb[0] == BLACK);

    puts("PASS: sprite output during mode 3");
}

static void test_sprite_transparency(void)
{
    setup(0);

    set_tile(0, 0, 0xFF, 0x00);
    set_tile(0, 1, 0x80, 0x80);

    set_sprite(0, 0, 0, 1, 0);

    render_line();

    assert(ppu.fb[0] == BLACK);
    assert(ppu.fb[1] == LIGHT);
    assert(ppu.fb[7] == LIGHT);

    puts("PASS: integrated sprite transparency");
}

static void test_dmg_background_priority(void)
{
    setup(0);

    set_tile(0, 0, 0xFF, 0x00);
    set_tile(0, 1, 0xFF, 0xFF);

    set_sprite(0, 0, 0, 1, 0x80);

    render_line();

    assert(ppu.fb[0] == LIGHT);

    puts("PASS: DMG background priority");
}

static void test_dmg_bg_disabled(void)
{
    setup(0);

    mem.io[0x40] &= (uint8_t)~0x01;

    set_tile(0, 1, 0xFF, 0xFF);
    set_sprite(0, 8, 0, 1, 0x80);

    render_line();

    assert(ppu.fb[0] == WHITE);
    assert(ppu.fb[8] == BLACK);

    puts("PASS: sprites with DMG BG disabled");
}

static void test_objects_disabled(void)
{
    setup(0);

    mem.io[0x40] &= (uint8_t)~0x02;

    set_tile(0, 1, 0xFF, 0xFF);
    set_sprite(0, 0, 0, 1, 0);

    render_line();

    assert(ppu.fb[0] == WHITE);

    puts("PASS: objects disabled");
}

/* Clipping and alignment */
static void test_left_edge_clipping(void)
{
    setup(0);

    set_tile(0, 1, 0xFF, 0xFF);
    set_sprite(0, -4, 0, 1, 0);

    render_line();

    for (int x = 0; x < 4; x++)
        assert(ppu.fb[x] == BLACK);

    assert(ppu.fb[4] == WHITE);

    puts("PASS: sprite left-edge clipping");
}

static void test_right_edge_clipping(void)
{
    setup(0);

    set_tile(0, 1, 0xFF, 0xFF);
    set_sprite(0, 156, 0, 1, 0);

    render_line();

    assert(ppu.fb[155] == WHITE);

    for (int x = 156; x < 160; x++)
        assert(ppu.fb[x] == BLACK);

    puts("PASS: sprite right-edge clipping");
}

static void test_scx_alignment(void)
{
    setup(0);

    mem.io[0x43] = 5;

    set_tile(0, 1, 0xFF, 0xFF);
    set_sprite(0, 0, 0, 1, 0);

    render_line();

    for (int x = 0; x < 8; x++)
        assert(ppu.fb[x] == BLACK);

    assert(ppu.fb[8] == WHITE);

    puts("PASS: sprite alignment with SCX");
}

static void test_window_alignment(void)
{
    setup(0);

    mem.io[0x40] |= 0x60;

    mem.io[0x4A] = 0;
    mem.io[0x4B] = 11;

    set_tile(0, 1, 0xFF, 0xFF);
    set_sprite(0, 0, 0, 1, 0);

    render_line();

    for (int x = 0; x < 8; x++)
        assert(ppu.fb[x] == BLACK);

    assert(ppu.fb[8] == WHITE);

    puts("PASS: sprite alignment across window");
}

/* OBJ priority */
static void test_dmg_sprite_overlap(void)
{
    setup(0);

    set_tile(0, 1, 0xFF, 0x00);
    set_tile(0, 2, 0x00, 0xFF);

    set_sprite(0, 4, 0, 1, 0);
    set_sprite(1, 0, 0, 2, 0);

    render_line();

    assert(ppu.fb[4] == DARK);
    assert(ppu.fb[8] == LIGHT);

    puts("PASS: DMG overlapping sprite priority");
}

static void test_hidden_priority_winner(void)
{
    setup(0);

    set_tile(0, 0, 0xFF, 0x00);
    set_tile(0, 1, 0xFF, 0xFF);
    set_tile(0, 2, 0x00, 0xFF);

    set_sprite(0, 0, 0, 1, 0x80);
    set_sprite(1, 0, 0, 2, 0);

    render_line();

    assert(ppu.fb[0] == LIGHT);

    puts("PASS: hidden sprite priority winner");
}

/* CGB rendering */
static void test_cgb_sprite_palette(void)
{
    setup(1);

    set_color(mem.bg_pal, 0, 0, 0x7FFF);
    set_color(mem.obj_pal, 5, 1, 0x001F);

    set_tile(0, 1, 0xFF, 0x00);
    set_sprite(0, 0, 0, 1, 5);

    render_line();

    assert(ppu.fb[0] == RED);
    assert(ppu.fb[8] == WHITE);

    puts("PASS: CGB sprite palette rendering");
}

static void test_cgb_sprite_bank(void)
{
    setup(1);

    set_color(mem.obj_pal, 0, 1, 0x001F);

    set_tile(1, 1, 0xFF, 0x00);
    set_sprite(0, 0, 0, 1, 0x08);

    render_line();

    assert(ppu.fb[0] == RED);

    puts("PASS: CGB sprite VRAM bank rendering");
}

static void test_cgb_oam_priority(void)
{
    setup(1);

    set_color(mem.obj_pal, 0, 1, 0x001F);
    set_color(mem.obj_pal, 0, 2, 0x03E0);

    set_tile(0, 1, 0xFF, 0x00);
    set_tile(0, 2, 0x00, 0xFF);

    set_sprite(0, 4, 0, 1, 0);
    set_sprite(1, 0, 0, 2, 0);

    render_line();

    assert(ppu.fb[0] == GREEN);
    assert(ppu.fb[4] == RED);

    puts("PASS: CGB OAM priority integration");
}

static void test_cgb_opri(void)
{
     setup(1);

    mem.opri = 1;

    set_color(mem.obj_pal, 0, 1, 0x001F);
    set_color(mem.obj_pal, 0, 2, 0x03E0);

    set_tile(0, 1, 0xFF, 0x00);
    set_tile(0, 2, 0x00, 0xFF);

    set_sprite(0, 4, 0, 1, 0);
    set_sprite(1, 0, 0, 2, 0);

    render_line();

    assert(ppu.fb[4] == GREEN);

    puts("PASS: CGB OPRI integration");
}

static void test_cgb_bg_tile_priority(void)
{
    setup(1);

    set_color(mem.bg_pal, 0, 1, 0x7C00);
    set_color(mem.obj_pal, 0, 1, 0x001F);

    set_tile(0, 0, 0xFF, 0x00);
    set_tile(0, 1, 0xFF, 0x00);

    mem.vram[1][0x1800] = 0x80;

    set_sprite(0, 0, 0, 1, 0);

    render_line();

    printf("\n--- CGB Priority Debug ---\n");

    printf("CGB mode: %d\n", mem.cgb);
    printf("LCDC: 0x%02X\n", (unsigned)mem.io[0x40]);

    printf("Tile attribute: 0x%02X\n",
           (unsigned)mem.vram[1][0x1800]);

    printf("BG color ID: %u\n",
           (unsigned)ppu.bg_id[0]);

    printf("BG priority: %u\n",
           (unsigned)ppu.bg_prio[0]);

    printf("Expected pixel: 0x%08X\n",
           (unsigned)BLUE);

    printf("Actual pixel: 0x%08X\n",
           (unsigned)ppu.fb[0]);

    printf("--------------------------\n\n");

    assert(ppu.fb[0] == BLUE);

    puts("PASS: CGB background tile priority");
}

static void test_cgb_master_priority(void)
{
    setup(1);

    mem.io[0x40] &= (uint8_t)~0x01;

    set_color(mem.bg_pal, 0, 1, 0x7C00);
    set_color(mem.obj_pal, 0, 1, 0x001F);

    set_tile(0, 0, 0xFF, 0x00);
    set_tile(0, 1, 0xFF, 0x00);

    mem.vram[1][0x1800] = 0x80;

    set_sprite(0, 0, 0, 1, 0x80);

    render_line();

    assert(ppu.fb[0] == RED);

    puts("PASS: CGB master priority integration");
}

/* Timing and lifecycle */
static void test_scanline_sprite_limit(void)
{
    setup(0);

    set_tile(0, 1, 0xFF, 0xFF);

    for (int i = 0; i < 10; i++)
        set_sprite(i, i * 8, 0, 1, 0);

    set_sprite(10, 100, 0, 1, 0);

    render_line();

    assert(ppu.sprite_count == 10);
    assert(ppu.fb[0] == BLACK);
    assert(ppu.fb[79] == BLACK);
    assert(ppu.fb[100] == WHITE);

    puts("PASS: integrated ten-sprite limit");
}

static void test_sprite_fetch_penalty(void)
{
    setup(0);

    render_line();

    int baseline = ppu.dot;

    setup(0);

    set_tile(0, 1, 0xFF, 0xFF);
    set_sprite(0, 16, 0, 1, 0);

    render_line();

    assert(ppu.dot == baseline + 6);

    puts("PASS: six-dot sprite fetch penalty");
}

static void test_scanline_reset(void)
{
    setup(0);

    set_tile(0, 1, 0xFF, 0xFF);
    set_sprite(0, 0, -7, 1, 0);

    render_line();

    assert(ppu.fb[0] == BLACK);

    ppu_tick(&ppu, 456 - ppu.dot);

    render_line();

    assert(ppu.sprite_count == 0);
    assert(ppu.fb[LCD_W] == WHITE);

    puts("PASS: sprite pipeline scanline reset");
}

static void test_lcd_reset(void)
{
    setup(0);

    set_tile(0, 1, 0xFF, 0xFF);
    set_sprite(0, 0, 0, 1, 0);

    ppu_tick(&ppu, 81);

    assert(sprite_fetcher_busy(
        &ppu.sprite_fetcher));

    mem.io[0x40] = 0;

    ppu_tick(&ppu, 1);

    assert(ppu.mode == 0);
    assert(ppu.sprite_count == 0);
    assert(ppu.sprite_fetched_mask == 0);
    assert(obj_fifo_empty(&ppu.obj_fifo));

    assert(!sprite_fetcher_busy(
        &ppu.sprite_fetcher));

    puts("PASS: sprite pipeline LCD reset");
}

int main(void)
{
    /*
    * Disable buffering to preserve output on failure.
    */
    setvbuf(stdout, NULL, _IONBF, 0);

    test_pipeline_initialization();

    test_dmg_sprite_rendering();
    test_sprite_rendered_during_mode3();
    test_sprite_transparency();
    test_dmg_background_priority();
    test_dmg_bg_disabled();
    test_objects_disabled();

    test_left_edge_clipping();
    test_right_edge_clipping();
    test_scx_alignment();
    test_window_alignment();

    test_dmg_sprite_overlap();
    test_hidden_priority_winner();

    test_cgb_sprite_palette();
    test_cgb_sprite_bank();
    test_cgb_oam_priority();
    test_cgb_opri();
    test_cgb_bg_tile_priority();
    test_cgb_master_priority();

    test_scanline_sprite_limit();
    test_sprite_fetch_penalty();
    test_scanline_reset();
    test_lcd_reset();

    puts("\nAll sprite pipeline tests passed.");

    return 0;
}
'''

if __name__ == "__main__":
    print("Running sprite pipeline integration tests... \n", flush=True)

    run_test("test_sprite_pipeline", SOURCE)