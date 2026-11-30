#include "ppu.h"
#include "../dma/hdma.h"

#include <string.h>

/* Forward declarations */
static int tick_sprite_pipeline(Ppu *p, int ly);

/* Video registers */
#define REG_IF 0x0F
#define REG_LCDC 0x40
#define REG_STAT 0x41
#define REG_SCY 0x42
#define REG_SCX 0x43
#define REG_LY 0x44
#define REG_LYC 0x45
#define REG_BGP 0x47
#define REG_OBP0 0x48
#define REG_OBP1 0x49
#define REG_WY 0x4A
#define REG_WX 0x4B

/* LCDC flags */
#define LCDC_BG_ON 0x01
#define LCDC_OBJ_ON 0x02
#define LCDC_OBJ_16 0x04
#define LCDC_WIN_ON 0x20
#define LCDC_LCD_ON 0x80

/* Timing */
#define DOTS_PER_LINE 456
#define DOTS_OAM 80
#define LINES_PER_FRAME 154
#define DOTS_PER_FRAME (DOTS_PER_LINE * LINES_PER_FRAME)

/* DMG colors */
static const uint32_t shades[4] = {
    0xFFFFFFFF,
    0xFFAAAAAA,
    0xFF555555,
    0xFF000000};

static void update_stat(Ppu *p)
{
    Mem *m = p->mem;

    uint8_t stat = m->io[REG_STAT];
    int lyc_eq = m->io[REG_LY] == m->io[REG_LYC];
    int mode = p->lcd_on ? p->mode : 0;

    stat = (uint8_t)((stat & 0x78) |
                     (lyc_eq ? 0x04 : 0) |
                     mode);

    m->io[REG_STAT] = stat;

    int line = p->lcd_on &&
               (((stat & 0x08) && mode == 0) ||
                ((stat & 0x10) && mode == 1) ||
                ((stat & 0x20) && mode == 2) ||
                ((stat & 0x40) && lyc_eq));

    if (line && !p->stat_line)
        m->io[REG_IF] |= 0x02;

    p->stat_line = line;
}

// Clean pipeline state behind scanlines when LCD is off.
static void reset_sprite_pipeline(Ppu *p)
{
    obj_fifo_clear(&p->obj_fifo);

    sprite_fetcher_reset(&p->sprite_fetcher);

    memset(
        p->line_sprites,
        0,
        sizeof(p->line_sprites)
    );

    p->sprite_count = 0;
    p->sprite_fetched_mask = 0;
}

static void set_mode(Ppu *p, int mode)
{
    int previous_mode = p->mode;
    Mem *m = p->mem;

    p->mode = mode;
    m->ppu_mode = (uint8_t)mode;

    update_stat(p);

    /* Transfer one HDMA block on entry into visible HBlank. */
    if (previous_mode == 3 && mode == 0 &&
        p->lcd_on &&
        m->io[REG_LY] < LCD_H &&
        m->cgb &&
        m->hdma != NULL)
    {
        hdma_hblank(m->hdma);
    }
}

static uint32_t cgb_color(
    const uint8_t *pal,
    int palette,
    int id)
{
    int c =
        pal[palette * 8 + id * 2] |
        (pal[palette * 8 + id * 2 + 1] << 8);

    int r = c & 31;
    int g = (c >> 5) & 31;
    int b = (c >> 10) & 31;

    r = (r << 3) | (r >> 2);
    g = (g << 3) | (g >> 2);
    b = (b << 3) | (b >> 2);

    return 0xFF000000u |
           (uint32_t)(r << 16 | g << 8 | b);
}

static void begin_transfer(Ppu *p, int ly)
{
    Mem *m = p->mem;

    uint8_t scx = m->io[REG_SCX];
    uint8_t scy = m->io[REG_SCY];

    // Reset background pipeline.
    ppu_fifo_clear(&p->bg_fifo);

    ppu_fetcher_init(
        &p->fetcher,
        scx & 0xF8,
        (uint8_t)(ly + scy),
        0);

    // Reset object pipeline.
    reset_sprite_pipeline(p);

    p->sprite_count = sprite_fetcher_select(
        m,
        ly,
        p->line_sprites);

    p->output_x = 0;
    p->fetch_discard = scx & 7;
    p->window_started = 0;

    memset(p->bg_id, 0, sizeof(p->bg_id));
    memset(p->bg_prio, 0, sizeof(p->bg_prio));
}

// Start fetching the Window when its screen position is reached.
static void try_start_window(Ppu *p, int ly)
{
    Mem *m = p->mem;

    uint8_t lcdc = m->io[REG_LCDC];

    int cgb = m->cgb;
    int bg_on = cgb || (lcdc & LCDC_BG_ON);

    int wx = m->io[REG_WX];

    if (p->window_started)
        return;

    if (!bg_on ||
        !(lcdc & LCDC_WIN_ON) ||
        !p->wy_triggered ||
        wx > 166)
    {
        return;
    }

    int window_start = wx - 7;

    if (p->output_x < window_start)
        return;

    /*
     * If WX < 7, part of the Window is already
     * outside the left edge of the screen.
     */
    int source_x = p->output_x - window_start;

    ppu_fifo_clear(&p->bg_fifo);

    ppu_fetcher_init(
        &p->fetcher,
        (uint8_t)source_x,
        (uint8_t)p->window_line,
        1);

    p->fetch_discard = source_x & 7;
    p->window_started = 1;

    (void)ly;
}

static void output_mixed_pixel(
    Ppu *p,
    int ly,
    MixerBgPixel bg)
{
    Mem *m = p->mem;

    uint8_t lcdc = m->io[REG_LCDC];

    ObjPixel obj = {0};

    const ObjPixel *obj_ptr = NULL;

    /*
     * Consume one object pixel for each
     * visible screen pixel.
     */
    if (obj_fifo_pop(&p->obj_fifo, &obj))
        obj_ptr = &obj;

    MixedPixel mixed = pixel_mixer_mix(
        bg,
        obj_ptr,
        lcdc,
        m->cgb);

    uint32_t color;

    if (m->cgb)
    {
        const uint8_t *palette_ram =
            mixed.source == PIXEL_SOURCE_OBJ
                ? m->obj_pal
                : m->bg_pal;

        color = cgb_color(
            palette_ram,
            mixed.palette,
            mixed.color_id);
    }
    else
    {
        if (mixed.source == PIXEL_SOURCE_OBJ)
        {
            uint8_t palette =
                mixed.palette
                    ? m->io[REG_OBP1]
                    : m->io[REG_OBP0];

            int shade =
                (palette >> (mixed.color_id * 2)) & 3;

            color = shades[shade];
        }
        else if (!(lcdc & LCDC_BG_ON))
        {
            color = shades[0];
        }
        else
        {
            uint8_t palette = m->io[REG_BGP];

            int shade =
                (palette >> (mixed.color_id * 2)) & 3;

            color = shades[shade];
        }
    }

    int x = p->output_x;

    p->bg_id[x] = bg.color_id;
    p->bg_prio[x] = bg.priority;

    p->fb[ly * LCD_W + x] = color;

    p->output_x++;
}

static void output_bg_pixel(Ppu *p, int ly)
{
    Mem *m = p->mem;

    uint8_t lcdc = m->io[REG_LCDC];

    int bg_on =
        m->cgb || (lcdc & LCDC_BG_ON);

    /*
     * Sprite fetching temporarily stalls
     * the background pipeline.
     */
    if (tick_sprite_pipeline(p, ly))
        return;

    /*
     * DMG background disabled.
     * Objects can still be rendered.
     */
    if (!bg_on)
    {
        MixerBgPixel bg = {0};

        output_mixed_pixel(p, ly, bg);

        return;
    }

    /*
     * Window activation only resets
     * the background pipeline.
     */
    try_start_window(p, ly);

    ppu_fetcher_tick(
        &p->fetcher,
        m,
        &p->bg_fifo);

    PpuPixel pixel;

    if (!ppu_fifo_pop(
            &p->bg_fifo,
            &pixel))
    {
        return;
    }

    /*
     * Discard hidden background/window pixels.
     *
     * Do not consume the object FIFO here:
     * no visible screen pixel was emitted.
     */
    if (p->fetch_discard > 0)
    {
        p->fetch_discard--;
        return;
    }

    MixerBgPixel bg = {
        .color_id = pixel.color_id,
        .palette = pixel.palette,
        .priority = pixel.priority};

    output_mixed_pixel(p, ly, bg);
}

static void merge_sprite_pixels(Ppu *p)
{
    Mem *m = p->mem;

    ObjPixel pixels[SPRITE_WIDTH];

    int sprite_x =
        (int)p->sprite_fetcher.sprite.x - 8;

    if (!sprite_fetcher_take(
        &p->sprite_fetcher,
        pixels))
    {
        return;
    }

    int offset = sprite_x - p->output_x;

    /*
     * DMG uses X-coordinate priority.
     *
     * CGB uses OAM priority unless OPRI
     * selects DMG-style priority.
     */
    int dmg_priority =
        !m->cgb || (m->opri & 1);

    obj_fifo_merge(
        &p->obj_fifo,
        pixels,
        offset,
        dmg_priority
    );
}

static int tick_sprite_pipeline(Ppu *p, int ly)
{
    Mem *m = p->mem;

    if (sprite_fetcher_busy(&p->sprite_fetcher))
    {
        sprite_fetcher_tick(
            &p->sprite_fetcher,
            m
        );

        if (sprite_fetcher_ready(
            &p->sprite_fetcher))
        {
            merge_sprite_pixels(p);
        }

        return 1;
    }

    if (!(m->io[REG_LCDC] & LCDC_OBJ_ON))
        return 0;

    for (int i = 0; i < p->sprite_count; i++)
    {
        uint16_t mask = (uint16_t)(1u << i);

        if (p->sprite_fetched_mask & mask)
            continue;

        SpriteEntry *sprite =
            &p->line_sprites[i];

        int sprite_x = (int)sprite->x - 8;

        if (sprite_x >= LCD_W || sprite_x + SPRITE_WIDTH <= p->output_x)
        {
            p->sprite_fetched_mask |= mask;
            continue;
        }

        if (sprite_x > p->output_x)
            continue;

        p->sprite_fetched_mask |= mask;

        if (!sprite_fetcher_start(
            &p->sprite_fetcher,
            m,
            sprite,
            ly))
        {
            continue;
        }

        sprite_fetcher_tick(
            &p->sprite_fetcher,
            m
        );

        return 1;
    }

    return 0;
}

static void start_line(Ppu *p, int ly)
{
    Mem *m = p->mem;

    m->io[REG_LY] = (uint8_t)ly;

    if (ly == 0)
    {
        p->window_line = 0;
        p->wy_triggered = 0;
    }

    if (ly < LCD_H)
    {
        if (ly == m->io[REG_WY])
            p->wy_triggered = 1;

        p->window_started = 0;

        set_mode(p, 2);
    }
    else if (ly == LCD_H)
    {
        m->io[REG_IF] |= 0x01;

        p->frame_ready = 1;
        p->frames++;

        set_mode(p, 1);
    }
    else
    {
        update_stat(p);
    }
}
static void lcd_turn_on(Ppu *p)
{
    p->lcd_on = 1;

    p->dot = 0;
    p->off_dots = 0;

    start_line(p, 0);
}

static void lcd_turn_off(Ppu *p)
{
    p->lcd_on = 0;

    p->dot = 0;
    p->mode = 0;

    p->mem->ppu_mode = 0;
    p->mem->io[REG_LY] = 0;

    /* Reset background pipeline. */
    ppu_fifo_clear(&p->bg_fifo);
    ppu_fetcher_reset(&p->fetcher);

    /* Reset object pipeline. */
    reset_sprite_pipeline(p);

    p->output_x = 0;
    p->fetch_discard = 0;
    p->window_started = 0;

    for (int i = 0; i < LCD_W * LCD_H; i++)
        p->fb[i] = shades[0];

    update_stat(p);
}

void ppu_init(Ppu *p, Mem *mem)
{
    memset(p, 0, sizeof(*p));

    p->mem = mem;

    mem->ppu_mode = 0;

    /* Initialize background pipeline. */
    ppu_fifo_init(&p->bg_fifo);

    ppu_fetcher_init(
        &p->fetcher,
        0,
        0,
        0);

    /* Initialize object pipeline. */
    obj_fifo_init(&p->obj_fifo);

    sprite_fetcher_init(
        &p->sprite_fetcher);

    p->sprite_count = 0;
    p->sprite_fetched_mask = 0;

    /* Initialize framebuffer. */
    for (int i = 0; i < LCD_W * LCD_H; i++)
        p->fb[i] = shades[0];
}

void ppu_tick(Ppu *p, int dots)
{
    Mem *m = p->mem;

    if (!(m->io[REG_LCDC] & LCDC_LCD_ON))
    {
        if (p->lcd_on)
            lcd_turn_off(p);

        p->off_dots += dots;

        if (p->off_dots >= DOTS_PER_FRAME)
        {
            p->off_dots -= DOTS_PER_FRAME;

            p->frame_ready = 1;
            p->frames++;
        }

        return;
    }

    if (!p->lcd_on)
        lcd_turn_on(p);

    while (dots-- > 0)
    {
        p->dot++;

        int ly = m->io[REG_LY];

        if (ly < LCD_H)
        {
            if (p->dot == DOTS_OAM)
            {
                begin_transfer(p, ly);

                set_mode(p, 3);
            }

            else if (p->mode == 3)
            {
                output_bg_pixel(p, ly);

                if (p->output_x >= LCD_W)
                {
                    if (p->window_started)
                        p->window_line++;

                    set_mode(p, 0);
                }
            }
        }

        if (p->dot == DOTS_PER_LINE)
        {
            p->dot = 0;

            start_line(
                p,
                (ly + 1) % LINES_PER_FRAME);
        }
    }

    /* CPU may have written LYC or STAT. */
    update_stat(p);
}
