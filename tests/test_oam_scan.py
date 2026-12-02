import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
PPU = SRC / "ppu"

TEST_SOURCE = r"""
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

#include "oam_scan.h"

static void set_sprite(
    uint8_t *oam,
    int index,
    uint8_t y,
    uint8_t x,
    uint8_t tile,
    uint8_t flags
)
{
    int offset = index * 4;

    oam[offset] = y;
    oam[offset + 1] = x;
    oam[offset + 2] = tile;
    oam[offset + 3] = flags;
}

static void tick(
    OamScan *scan,
    const uint8_t *oam,
    int dots
)
{
    for (int i = 0; i < dots; i++)
        oam_scan_tick(scan, oam);
}

static void test_initialization(void)
{
    OamScan scan;

    oam_scan_init(&scan);

    assert(scan.count == 0);
    assert(scan.index == 0);
    assert(scan.dot == 0);

    assert(!oam_scan_active(&scan));
    assert(!oam_scan_finished(&scan));
}

static void test_begin(void)
{
    OamScan scan;

    oam_scan_init(&scan);
    oam_scan_begin(&scan, 25, 0x00);

    assert(scan.ly == 25);
    assert(scan.sprite_height == 8);
    assert(scan.count == 0);
    assert(scan.dot == 0);
    assert(scan.index == 0);

    assert(oam_scan_active(&scan));
    assert(!oam_scan_finished(&scan));
}

static void test_two_dot_timing(void)
{
    OamScan scan;
    uint8_t oam[OAM_SCAN_SIZE] = {0};

    set_sprite(oam, 0, 16, 8, 1, 0);
    set_sprite(oam, 1, 16, 16, 2, 0);

    oam_scan_begin(&scan, 0, 0);

    tick(&scan, oam, 1);

    assert(scan.dot == 1);
    assert(scan.index == 0);
    assert(scan.count == 0);

    tick(&scan, oam, 1);

    assert(scan.dot == 2);
    assert(scan.index == 1);
    assert(scan.count == 1);

    tick(&scan, oam, 2);

    assert(scan.dot == 4);
    assert(scan.index == 2);
    assert(scan.count == 2);
}

static void test_completion(void)
{
    OamScan scan;
    uint8_t oam[OAM_SCAN_SIZE] = {0};

    oam_scan_begin(&scan, 0, 0);

    tick(&scan, oam, 79);

    assert(scan.dot == 79);
    assert(scan.index == 39);

    assert(oam_scan_active(&scan));
    assert(!oam_scan_finished(&scan));

    tick(&scan, oam, 1);

    assert(scan.dot == 80);
    assert(scan.index == 40);

    assert(!oam_scan_active(&scan));
    assert(oam_scan_finished(&scan));
}

static void test_extra_dots(void)
{
    OamScan scan;
    uint8_t oam[OAM_SCAN_SIZE] = {0};

    oam_scan_begin(&scan, 0, 0);

    tick(&scan, oam, 100);

    assert(scan.dot == 80);
    assert(scan.index == 40);
    assert(oam_scan_finished(&scan));
}

static void test_all_entries(void)
{
    OamScan scan;
    uint8_t oam[OAM_SCAN_SIZE] = {0};

    set_sprite(oam, 39, 16, 32, 7, 0);

    oam_scan_begin(&scan, 0, 0);

    tick(&scan, oam, 78);

    assert(scan.count == 0);

    tick(&scan, oam, 2);

    assert(scan.index == 40);
    assert(scan.count == 1);

    assert(scan.sprites[0].oam_index == 39);
}

static void test_sprite_limit(void)
{
    OamScan scan;
    uint8_t oam[OAM_SCAN_SIZE] = {0};

    for (int i = 0; i < 40; i++)
    {
        set_sprite(
            oam,
            i,
            16,
            (uint8_t)(8 + i),
            (uint8_t)i,
            0
        );
    }

    oam_scan_begin(&scan, 0, 0);

    tick(&scan, oam, 20);

    assert(scan.count == 10);
    assert(scan.index == 10);
    assert(oam_scan_active(&scan));

    tick(&scan, oam, 60);

    assert(scan.count == 10);
    assert(scan.index == 40);
    assert(oam_scan_finished(&scan));

    for (int i = 0; i < 10; i++)
    {
        assert(scan.sprites[i].oam_index == i);
    }
}

static void test_oam_order(void)
{
    OamScan scan;
    uint8_t oam[OAM_SCAN_SIZE] = {0};

    set_sprite(oam, 2, 16, 100, 1, 0);
    set_sprite(oam, 7, 16, 20, 2, 0);
    set_sprite(oam, 12, 16, 8, 3, 0);

    oam_scan_begin(&scan, 0, 0);

    tick(&scan, oam, 80);

    assert(scan.count == 3);

    assert(scan.sprites[0].oam_index == 2);
    assert(scan.sprites[1].oam_index == 7);
    assert(scan.sprites[2].oam_index == 12);
}

static void test_sprite_8x8(void)
{
    OamScan scan;
    uint8_t oam[OAM_SCAN_SIZE] = {0};

    set_sprite(oam, 0, 26, 8, 0, 0);

    oam_scan_begin(&scan, 9, 0);
    tick(&scan, oam, 80);
    assert(scan.count == 0);

    oam_scan_begin(&scan, 10, 0);
    tick(&scan, oam, 80);
    assert(scan.count == 1);

    oam_scan_begin(&scan, 17, 0);
    tick(&scan, oam, 80);
    assert(scan.count == 1);

    oam_scan_begin(&scan, 18, 0);
    tick(&scan, oam, 80);
    assert(scan.count == 0);
}

static void test_sprite_8x16(void)
{
    OamScan scan;
    uint8_t oam[OAM_SCAN_SIZE] = {0};

    set_sprite(oam, 0, 26, 8, 0, 0);

    oam_scan_begin(&scan, 9, 0x04);
    tick(&scan, oam, 80);
    assert(scan.count == 0);

    oam_scan_begin(&scan, 10, 0x04);
    tick(&scan, oam, 80);
    assert(scan.sprite_height == 16);
    assert(scan.count == 1);

    oam_scan_begin(&scan, 25, 0x04);
    tick(&scan, oam, 80);
    assert(scan.count == 1);

    oam_scan_begin(&scan, 26, 0x04);
    tick(&scan, oam, 80);
    assert(scan.count == 0);
}

static void test_horizontal_offscreen(void)
{
    OamScan scan;
    uint8_t oam[OAM_SCAN_SIZE] = {0};

    set_sprite(oam, 0, 16, 0, 1, 0);
    set_sprite(oam, 1, 16, 168, 2, 0);
    set_sprite(oam, 2, 16, 255, 3, 0);

    oam_scan_begin(&scan, 0, 0);

    tick(&scan, oam, 80);

    assert(scan.count == 3);
}

static void test_offscreen_limit(void)
{
    OamScan scan;
    uint8_t oam[OAM_SCAN_SIZE] = {0};

    for (int i = 0; i < 10; i++)
    {
        set_sprite(oam, i, 16, 0, 1, 0);
    }

    set_sprite(oam, 10, 16, 40, 2, 0);

    oam_scan_begin(&scan, 0, 0);
    tick(&scan, oam, 80);

    assert(scan.count == 10);

    for (int i = 0; i < 10; i++)
    {
        assert(scan.sprites[i].x == 0);
        assert(scan.sprites[i].oam_index == i);
    }
}

static void test_vertical_offscreen(void)
{
    OamScan scan;
    uint8_t oam[OAM_SCAN_SIZE] = {0};

    set_sprite(oam, 0, 0, 8, 1, 0);
    set_sprite(oam, 1, 160, 8, 2, 0);
    set_sprite(oam, 2, 255, 8, 3, 0);

    oam_scan_begin(&scan, 0, 0);
    tick(&scan, oam, 80);

    assert(scan.count == 0);
}

static void test_partial_top(void)
{
    OamScan scan;
    uint8_t oam[OAM_SCAN_SIZE] = {0};

    set_sprite(oam, 0, 2, 8, 0, 0);

    oam_scan_begin(&scan, 0, 0);
    tick(&scan, oam, 80);
    assert(scan.count == 0);

    oam_scan_begin(&scan, 0, 0x04);
    tick(&scan, oam, 80);

    assert(scan.count == 1);

    oam_scan_begin(&scan, 1, 0x04);
    tick(&scan, oam, 80);

    assert(scan.count == 1);

    oam_scan_begin(&scan, 2, 0x04);
    tick(&scan, oam, 80);

    assert(scan.count == 0);
}

static void test_attributes(void)
{
    OamScan scan;
    uint8_t oam[OAM_SCAN_SIZE] = {0};

    set_sprite(oam, 5, 16, 32, 0x42, 0xEB);

    oam_scan_begin(&scan, 0, 0);
    tick(&scan, oam, 80);

    const OamScanEntry *sprite =
        oam_scan_get(&scan, 0);

    assert(sprite != NULL);

    assert(sprite->y == 16);
    assert(sprite->x == 32);
    assert(sprite->tile == 0x42);
    assert(sprite->flags == 0xEB);
    assert(sprite->oam_index == 5);
}

static void test_scanline_reset(void)
{
    OamScan scan;
    uint8_t oam[OAM_SCAN_SIZE] = {0};

    set_sprite(oam, 0, 16, 8, 1, 0);
    
    oam_scan_begin(&scan, 0, 0);
    tick(&scan, oam, 80);

    assert(scan.count == 1);
    assert(oam_scan_finished(&scan));

    oam_scan_begin(&scan, 8, 0);

    assert(scan.count == 0);
    assert(scan.index == 0);
    assert(scan.dot == 0);
    assert(!oam_scan_finished(&scan));

    tick(&scan, oam, 80);

    assert(scan.count == 0);
}

static void test_vblank(void)
{
    OamScan scan;
    uint8_t oam[OAM_SCAN_SIZE] = {0};

    oam_scan_begin(&scan, 144, 0);

    assert(!oam_scan_active(&scan));

    tick(&scan, oam, 80);

    assert(scan.dot == 0);
    assert(scan.count == 0);
    assert(scan.index == 0);
}

static void test_invalid_access(void)
{
    OamScan scan;

    oam_scan_init(&scan);

    assert(oam_scan_get(&scan, -1) == NULL);
    assert(oam_scan_get(&scan, 0) == NULL);
    assert(oam_scan_get(&scan, 10) == NULL);
}

static void test_progressive_reads(void)
{
    OamScan scan;
    uint8_t oam[OAM_SCAN_SIZE] = {0};

    set_sprite(oam, 0, 16, 8, 1, 0);

    oam_scan_begin(&scan, 0, 0);

    tick(&scan, oam, 2);

    assert(scan.count == 1);

    set_sprite(oam, 0, 0, 0, 0, 0);
    set_sprite(oam, 1, 16, 16, 2, 0);

    tick(&scan, oam, 2);

    assert(scan.count == 2);
    assert(scan.sprites[0].tile == 1);
    assert(scan.sprites[1].tile == 2);
}

static void test_active_reset(void)
{
    OamScan scan;
    uint8_t oam[OAM_SCAN_SIZE] = {0};

    set_sprite(oam, 0, 16, 8, 1, 0);

    oam_scan_begin(&scan, 0, 0);
    tick(&scan, oam, 2);

    assert(scan.count == 1);

    oam_scan_reset(&scan);

    assert(scan.count == 0);
    assert(scan.index == 0);
    assert(scan.dot == 0);
    assert(!oam_scan_active(&scan));
    assert(!oam_scan_finished(&scan));

    tick(&scan, oam, 10);

    assert(scan.dot == 0);
}

typedef struct
{
    const char *name;
    void (*function)(void);

} TestCase;

static const TestCase tests[] = {
    {"initialization", test_initialization},
    {"begin", test_begin},
    {"two_dot_timing", test_two_dot_timing},
    {"completion", test_completion},
    {"extra_dots", test_extra_dots},
    {"all_entries", test_all_entries},
    {"sprite_limit", test_sprite_limit},
    {"oam_order", test_oam_order},
    {"sprite_8x8", test_sprite_8x8},
    {"sprite_8x16", test_sprite_8x16},
    {"horizontal_offscreen", test_horizontal_offscreen},
    {"offscreen_limit", test_offscreen_limit},
    {"vertical_offscreen", test_vertical_offscreen},
    {"partial_top", test_partial_top},
    {"attributes", test_attributes},
    {"scanline_reset", test_scanline_reset},
    {"vblank", test_vblank},
    {"invalid_access", test_invalid_access},
    {"progressive_reads", test_progressive_reads},
    {"active_reset", test_active_reset}
};

int main(int argc, char **argv)
{
    if (argc != 2)
    {
        fprintf(stderr, "Expected a test name\n");
        return 1;
    }

    size_t count = sizeof(tests) / sizeof(tests[0]);

    for (size_t i = 0; i < count; i++)
    {
        if (strcmp(argv[1], tests[i].name) == 0)
        {
            tests[i].function();

            printf("PASS: %s\n", tests[i].name);

            return 0;
        }
    }

    fprintf(stderr, "Unknown test: %s\n", argv[1]);

    return 1;
}
"""

TEST_CASES = [
    "initialization",
    "begin",
    "two_dot_timing",
    "completion",
    "extra_dots",
    "all_entries",
    "sprite_limit",
    "oam_order",
    "sprite_8x8",
    "sprite_8x16",
    "horizontal_offscreen",
    "offscreen_limit",
    "vertical_offscreen",
    "partial_top",
    "attributes",
    "scanline_reset",
    "vblank",
    "invalid_access",
    "progressive_reads",
    "active_reset",
]

@pytest.fixture(scope="module")
def oam_scan_binary(tmp_path_factory):
    build_dir = tmp_path_factory.mktemp("oam_scan")

    source = build_dir / "test_oam_scan.c"
    binary = build_dir / "test_oam_scan"

    source.write_text(TEST_SOURCE, encoding="utf-8")

    command = [
        "gcc",
        "-std=c11",
        "-Wall",
        "-Wextra",
        "-Werror",
        "-g",
        "-O2",
        "-I",
        str(PPU),
        str(source),
        str(PPU / "oam_scan.c"),
        "-o",
        str(binary),
    ]

    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0, (
        "OAM Scan compilation failed:\n"
        f"{result.stdout}\n"
        f"{result.stderr}"
    )

    return binary

@pytest.mark.parametrize("case", TEST_CASES)
def test_oam_scan(oam_scan_binary, case):
    result = subprocess.run(
        [str(oam_scan_binary), case],
        capture_output=True,
        text=True,
        timeout=10,
    )

    assert result.returncode == 0, (
        f"OAM Scan test failed: {case}\n"
        f"{result.stdout}\n"
        f"{result.stderr}"
    )

    assert f"PASS: {case}" in result.stdout