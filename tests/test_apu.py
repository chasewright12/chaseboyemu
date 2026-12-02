import subprocess
import tempfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
APU = SRC / "apu"

HARNESS= r"""
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

#include "apu.h"

static Apu apu;

static void setup(int cgb)
{
    apu_init(&apu, cgb);
}

static void setup_powered(int cgb)
{
    setup(cgb);
    apu_write(&apu, 0xFF26, 0x80);
}

static void test_initialization(void)
{
    setup(0);

    assert(apu.cgb == 0);
    assert(apu_is_powered(&apu) == 0);
    assert(apu_channel_status(&apu) == 0);

    for (int i = 0; i < APU_CHANNEL_COUNT; i++)
    {
        assert(apu.channels[i].enabled == 0);
        assert(apu.channels[i].dac_enabled == 0);
        assert(apu.channels[i].length_counter == 0);
        assert(apu.channels[i].length_enabled == 0);
    }
}

static void test_cgb_initialization(void)
{
    setup(1);

    assert(apu.cgb == 1);
    assert(apu_is_powered(&apu) == 0);

    for (int i = 0; i < APU_WAVE_SIZE; i++)
    {
        uint8_t expected = (i & 1) ? 0xFF : 0x00;

        assert(apu.wave_ram[i] == expected);
    }
}

static void test_address_range(void)
{
    assert(!apu_handles_address(0xFF0F));
    assert(apu_handles_address(0xFF10));
    assert(apu_handles_address(0xFF26));
    assert(apu_handles_address(0xFF27));
    assert(apu_handles_address(0xFF30));
    assert(apu_handles_address(0xFF3F));
    assert(!apu_handles_address(0xFF40));
}

static void test_invalid_address(void)
{
    setup_powered(0);

    apu_write(&apu, 0xFF0F, 0xAA);
    apu_write(&apu, 0xFF40, 0x55);

    assert(apu_read(&apu, 0xFF0F) == 0xFF);
    assert(apu_read(&apu, 0xFF40) == 0xFF);
    assert(apu_is_powered(&apu));
}

static void test_unused_registers(void)
{
    setup_powered(0);

    const uint16_t addresses[] = {
        0xFF15,
        0xFF1F,
        0xFF27,
        0xFF28,
        0xFF29,
        0xFF2A,
        0xFF2B,
        0xFF2C,
        0xFF2D,
        0xFF2E,
        0xFF2F,
    };

    for (unsigned int i = 0;
        i < sizeof(addresses) / sizeof(addresses[0]); i++)
    {
        apu_write(&apu, addresses[i], 0x12);

        assert(apu_read(&apu, addresses[i]) == 0xFF);
    }
}

static void test_power_on(void)
{
    setup(0);

    assert(apu_read(&apu, 0xFF26) == 0x70);

    apu_write(&apu, 0xFF26, 0x80);

    assert(apu_is_powered(&apu));
    assert(apu_read(&apu, 0xFF26) == 0xF0);
}

static void test_power_off(void)
{
    setup_powered(0);

    apu_write(&apu, 0xFF12, 0xF3);
    apu_write(&apu, 0xFF14, 0x80);
    apu_write(&apu, 0xFF24, 0x77);
    apu_write(&apu, 0xFF25, 0xFF);

    assert(apu_channel_enabled(&apu, APU_CH1));

    apu_write(&apu, 0xFF26, 0x00);

    assert(!apu_is_powered(&apu));
    assert(apu_channel_status(&apu) == 0);
    assert(apu_read(&apu, 0xFF26) == 0x70);
    assert(apu_read(&apu, 0xFF24) == 0x00);
    assert(apu_read(&apu, 0xFF25) == 0x00);

    for (int i = 0; i < APU_CHANNEL_COUNT; i++)
    {
        assert(!apu.channels[i].enabled);
        assert(!apu.channels[i].dac_enabled);
        assert(!apu.channels[i].length_enabled);
    }
}

static void test_power_cycle(void)
{
    setup_powered(1);

    apu_write(&apu, 0xFF12, 0xF3);
    apu_write(&apu, 0xFF14, 0x80);

    assert(apu_channel_enabled(&apu, APU_CH1));

    apu_write(&apu, 0xFF26, 0x00);
    apu_write(&apu, 0xFF26, 0x80);

    assert(apu_is_powered(&apu));
    assert(!apu_channel_enabled(&apu, APU_CH1));
    assert(apu_read(&apu, 0xFF12) == 0x00);
    assert(apu_read(&apu, 0xFF26) == 0xF0);
}

static void test_nr52_read_only_bits(void)
{
    setup_powered(0);

    apu_write(&apu, 0xFF26, 0x8F);

    assert(apu_read(&apu, 0xFF26) == 0xF0);
    assert(apu_channel_status(&apu) == 0);

    apu_write(&apu, 0xFF26, 0x0F);

    assert(!apu_is_powered(&apu));
    assert(apu_read(&apu, 0xFF26) == 0x70);
}

static void test_register_read_masks(void)
{
    setup_powered(0);

    const uint8_t expected[] = {
        0x80, 0x3F, 0x00, 0xFF, 0xBF,
        0xFF, 0x3F, 0x00, 0xFF, 0xBF,
        0x7F, 0xFF, 0x9F, 0xFF, 0xBF,
        0xFF, 0xFF, 0x00, 0x00, 0xBF,
        0x00, 0x00
    };

    for (unsigned int i = 0;
        i < sizeof(expected); i++)
    {
        uint16_t addr = (uint16_t)(0xFF10 + i);

        uint8_t actual = apu_read(&apu, addr);

        if (actual != expected[i])
        {
            fprintf(
                stderr,
                "Register %04X: expected %02X, got %02X\n",
                (unsigned int) addr,
                (unsigned int)expected[i],
                (unsigned int)actual
            );
        }

        assert(actual == expected[i]);
    }
}

static void test_register_write_masks(void)
{
    setup_powered(0);

    apu_write(&apu, 0xFF10, 0xFF);
    apu_write(&apu, 0xFF1A, 0xFF);
    apu_write(&apu, 0xFF1C, 0xFF);
    apu_write(&apu, 0xFF20, 0xFF);

    assert(apu.regs[0xFF10 - APU_REG_START] == 0x7F);
    assert(apu.regs[0xFF1A - APU_REG_START] == 0x80);
    assert(apu.regs[0xFF1C - APU_REG_START] == 0x60);
    assert(apu.regs[0xFF20 - APU_REG_START] == 0x3F);
}

static void test_powered_off_register_writes(void)
{
    setup(0);

    apu_write(&apu, 0xFF12, 0xF3);
    apu_write(&apu, 0xFF22, 0xF3);
    apu_write(&apu, 0xFF24, 0x77);
    apu_write(&apu, 0xFF25, 0xFF);

    assert(apu_read(&apu, 0xFF12) == 0x00);
    assert(apu_read(&apu, 0xFF22) == 0x00);
    assert(apu_read(&apu, 0xFF24) == 0x00);
    assert(apu_read(&apu, 0xFF25) == 0x00);
}

static void test_wave_ram(void)
{
    setup_powered(0);

    for (int i = 0; i < APU_WAVE_SIZE; i++)
    {
        uint16_t addr = (uint16_t)(0xFF30 + i);
        uint8_t value = (uint8_t)(i * 17);

        apu_write(&apu, addr, value);
    }

    for (int i = 0; i < APU_WAVE_SIZE; i++)
    {
        uint16_t addr = (uint16_t)(0xFF30 + i);
        uint8_t expected = (uint8_t)(i * 17);

        assert(apu_read(&apu, addr) == expected);
    }
}

static void test_wave_ram_powered_off(void)
{
    setup(0);

    apu_write(&apu, 0xFF30, 0x12);
    apu_write(&apu, 0xFF3F, 0x34);

    assert(apu_read(&apu, 0xFF30) == 0x12);
    assert(apu_read(&apu, 0xFF3F) == 0x34);
}

static void test_wave_ram_power_preservation(void)
{
    setup_powered(0);

    apu_write(&apu, 0xFF30, 0xAB);
    apu_write(&apu, 0xFF3F, 0xCD);

    apu_write(&apu, 0xFF26, 0x00);

    assert(apu_read(&apu, 0xFF30) == 0xAB);
    assert(apu_read(&apu, 0xFF3F) == 0xCD);

    apu_write(&apu, 0xFF26, 0x80);

    assert(apu_read(&apu, 0xFF30) == 0xAB);
    assert(apu_read(&apu, 0xFF3F) == 0xCD);
}

static void test_channel1_trigger(void)
{
    setup_powered(0);

    apu_write(&apu, 0xFF12, 0xF3);
    apu_write(&apu, 0xFF14, 0x80);

    assert(apu.channels[APU_CH1].dac_enabled);
    assert(apu_channel_enabled(&apu, APU_CH1));
    assert(apu_channel_status(&apu) == 0x01);
    assert(apu_read(&apu, 0xFF26) == 0xF1);
    assert(apu.channels[APU_CH1].length_counter == 64);
}

static void test_channel2_trigger(void)
{
    setup_powered(0);

    apu_write(&apu, 0xFF17, 0xF3);
    apu_write(&apu, 0xFF19, 0x80);

    assert(apu.channels[APU_CH2].dac_enabled);
    assert(apu_channel_enabled(&apu, APU_CH2));
    assert(apu_channel_status(&apu) == 0x02);
    assert(apu_read(&apu, 0xFF26) == 0xF2);
    assert(apu.channels[APU_CH2].length_counter == 64);
}

static void test_channel3_trigger(void)
{
    setup_powered(0);

    apu_write(&apu, 0xFF1A, 0x80);
    apu_write(&apu, 0xFF1E, 0x80);

    assert(apu.channels[APU_CH3].dac_enabled);
    assert(apu_channel_enabled(&apu, APU_CH3));
    assert(apu_channel_status(&apu) == 0x04);
    assert(apu_read(&apu, 0xFF26) == 0xF4);
    assert(apu.channels[APU_CH3].length_counter == 256);
}

static void test_channel4_trigger(void)
{
    setup_powered(0);

    apu_write(&apu, 0xFF21, 0xF3);
    apu_write(&apu, 0xFF23, 0x80);

    assert(apu.channels[APU_CH4].dac_enabled);
    assert(apu_channel_enabled(&apu, APU_CH4));
    assert(apu_channel_status(&apu) == 0x08);
    assert(apu_read(&apu, 0xFF26) == 0xF8);
    assert(apu.channels[APU_CH4].length_counter == 64);
}

static void test_all_channels(void)
{
    setup_powered(0);

    apu_write(&apu, 0xFF12, 0xF3);
    apu_write(&apu, 0xFF17, 0xF3);
    apu_write(&apu, 0xFF1A, 0x80);
    apu_write(&apu, 0xFF21, 0xF3);

    apu_write(&apu, 0xFF14, 0x80);
    apu_write(&apu, 0xFF19, 0x80);
    apu_write(&apu, 0xFF1E, 0x80);
    apu_write(&apu, 0xFF23, 0x80);

    assert(apu_channel_status(&apu) == 0x0F);
    assert(apu_read(&apu, 0xFF26) == 0xFF);

    apu_disable_channel(&apu, APU_CH2);

    assert(apu_channel_status(&apu) == 0x0D);
    assert(apu_read(&apu, 0xFF26) == 0xFD);
}

static void test_trigger_without_dac(void)
{
    setup_powered(0);

    apu_write(&apu, 0xFF14, 0x80);
    apu_write(&apu, 0xFF19, 0x80);
    apu_write(&apu, 0xFF1E, 0x80);
    apu_write(&apu, 0xFF23, 0x80);

    assert(apu_channel_status(&apu) == 0);
    assert(apu_read(&apu, 0xFF26) == 0xF0);
}

static void test_dac_disable(void)
{
    setup_powered(0);

    apu_write(&apu, 0xFF12, 0xF3);
    apu_write(&apu, 0xFF14, 0x80);

    apu_write(&apu, 0xFF17, 0xF3);
    apu_write(&apu, 0xFF19, 0x80);

    apu_write(&apu, 0xFF1A, 0x80);
    apu_write(&apu, 0xFF1E, 0x80);

    apu_write(&apu, 0xFF21, 0xF3);
    apu_write(&apu, 0xFF23, 0x80);

    assert(apu_channel_status(&apu) == 0x0F);

    apu_write(&apu, 0xFF12, 0x00);
    assert(apu_channel_status(&apu) == 0x0E);

    apu_write(&apu, 0xFF17, 0x00);
    assert(apu_channel_status(&apu) == 0x0C);

    apu_write(&apu, 0xFF1A, 0x00);
    assert(apu_channel_status(&apu) == 0x08);

    apu_write(&apu, 0xFF21, 0x00);
    assert(apu_channel_status(&apu) == 0x00);
}

static void test_length_registers(void)
{
    setup_powered(0);

    apu_write(&apu, 0xFF11, 0x3F);
    apu_write(&apu, 0xFF16, 0x20);
    apu_write(&apu, 0xFF1B, 0xFF);
    apu_write(&apu, 0xFF20, 0x10);

    assert(apu.channels[APU_CH1].length_counter == 1);
    assert(apu.channels[APU_CH2].length_counter == 32);
    assert(apu.channels[APU_CH3].length_counter == 1);
    assert(apu.channels[APU_CH4].length_counter == 48);
}

static void test_length_clock(void)
{
    setup_powered(0);

    apu_write(&apu, 0xFF11, 0x3D);
    apu_write(&apu, 0xFF12, 0xF3);
    apu_write(&apu, 0xFF14, 0xC0);

    assert(apu.channels[APU_CH1].length_counter == 3);
    assert(apu.channels[APU_CH1].length_enabled);
    assert(apu_channel_enabled(&apu, APU_CH1));

    apu_clock_length(&apu);

    assert(apu.channels[APU_CH1].length_counter == 2);

    apu_clock_length(&apu);

    assert(apu.channels[APU_CH1].length_counter == 1);
    assert(apu_channel_enabled(&apu, APU_CH1));

    apu_clock_length(&apu);

    assert(apu.channels[APU_CH1].length_counter == 0);
    assert(!apu_channel_enabled(&apu, APU_CH1));

    apu_clock_length(&apu);

    assert(apu.channels[APU_CH1].length_counter == 0);
}

static void test_length_disabled(void)
{
    setup_powered(0);

    apu_write(&apu, 0xFF11, 0x3F);
    apu_write(&apu, 0xFF12, 0xF3);
    apu_write(&apu, 0xFF14, 0x80);

    assert(!apu.channels[APU_CH1].length_enabled);
    assert(apu.channels[APU_CH1].length_counter == 1);

    for (int i = 0; i < 128; i++)
        apu_clock_length(&apu);

    assert(apu.channels[APU_CH1].length_counter == 1);
    assert(apu_channel_enabled(&apu, APU_CH1));
}

static void test_length_reload(void)
{
    setup_powered(0);

    apu_write(&apu, 0xFF11, 0x3F);
    apu_write(&apu, 0xFF12, 0xF3);
    apu_write(&apu, 0xFF14, 0xC0);

    apu_clock_length(&apu);

    assert(apu.channels[APU_CH1].length_counter == 0);
    assert(!apu_channel_enabled(&apu, APU_CH1));

    apu_write(&apu, 0xFF14, 0xC0);

    assert(apu.channels[APU_CH1].length_counter == 64);
    assert(apu_channel_enabled(&apu, APU_CH1));
}

static void test_dmg_powered_off_length(void)
{
    setup(0);

    apu_write(&apu, 0xFF11, 0x3F);
    apu_write(&apu, 0xFF16, 0x20);
    apu_write(&apu, 0xFF1B, 0xFE);
    apu_write(&apu, 0xFF20, 0x10);

    assert(apu.channels[APU_CH1].length_counter == 1);
    assert(apu.channels[APU_CH2].length_counter == 32);
    assert(apu.channels[APU_CH3].length_counter == 2);
    assert(apu.channels[APU_CH4].length_counter == 48);

    apu_write(&apu, 0xFF26, 0x80);
    apu_write(&apu, 0xFF26, 0x00);

    assert(apu.channels[APU_CH1].length_counter == 1);
    assert(apu.channels[APU_CH2].length_counter == 32);
    assert(apu.channels[APU_CH3].length_counter == 2);
    assert(apu.channels[APU_CH4].length_counter == 48);
}

static void test_cgb_powered_off_length(void)
{
    setup(1);

    apu_write(&apu, 0xFF11, 0x3F);
    apu_write(&apu, 0xFF16, 0x20);
    apu_write(&apu, 0xFF1B, 0xFE);
    apu_write(&apu, 0xFF20, 0x10);

    for (int i = 0; i < APU_CHANNEL_COUNT; i++)
        assert(apu.channels[i].length_counter == 0);

    apu_write(&apu, 0xFF26, 0x80);

    apu_write(&apu, 0xFF11, 0x3F);
    apu_write(&apu, 0xFF16, 0x20);
    apu_write(&apu, 0xFF1B, 0xFE);
    apu_write(&apu, 0xFF20, 0x10);

    assert(apu.channels[APU_CH1].length_counter == 1);
    assert(apu.channels[APU_CH2].length_counter == 32);
    assert(apu.channels[APU_CH3].length_counter == 2);
    assert(apu.channels[APU_CH4].length_counter == 48);

    apu_write(&apu, 0xFF26, 0x00);

    for (int i = 0; i < APU_CHANNEL_COUNT; i++)
        assert(apu.channels[i].length_counter == 0);
}

static void test_mixer_registers(void)
{
    setup_powered(0);

    apu_write(&apu, 0xFF24, 0x77);
    apu_write(&apu, 0xFF25, 0xF3);

    assert(apu_read(&apu, 0xFF24) == 0x77);
    assert(apu_read(&apu, 0xFF25) == 0xF3);

    apu_write(&apu, 0xFF24, 0x00);
    apu_write(&apu, 0xFF25, 0x00);

    assert(apu_read(&apu, 0xFF24) == 0x00);
    assert(apu_read(&apu, 0xFF25) == 0x00);
}

static void test_reset(void)
{
    setup_powered(1);

    apu_write(&apu, 0xFF12, 0xF3);
    apu_write(&apu, 0xFF14, 0x80);
    apu_write(&apu, 0xFF24, 0x77);
    apu_write(&apu, 0xFF30, 0xAB);

    apu_reset(&apu);

    assert(apu.cgb == 1);
    assert(!apu_is_powered(&apu));
    assert(apu_channel_status(&apu) == 0);
    assert(apu_read(&apu, 0xFF24) == 0);
    assert(apu_read(&apu, 0xFF26) == 0x70);

    for (int i = 0; i < APU_CHANNEL_COUNT; i++)
    {
        assert(apu.channels[i].enabled == 0);
        assert(apu.channels[i].dac_enabled == 0);
        assert(apu.channels[i].length_counter == 0);
        assert(apu.channels[i].length_enabled == 0);
    }

    for (int i = 0; i < APU_WAVE_SIZE; i++)
    {
        uint8_t expected = (i & 1) ? 0xFF : 0x00;

        assert(apu.wave_ram[i] == expected);
    }
}

typedef void (*TestFunction)(void);

typedef struct
{
    const char *name;
    TestFunction function;
} TestCase;

static const TestCase tests[] = {
{"initialization", test_initialization},
    {"cgb_initialization", test_cgb_initialization},
    {"address_range", test_address_range},
    {"invalid_address", test_invalid_address},
    {"unused_registers", test_unused_registers},
    {"power_on", test_power_on},
    {"power_off", test_power_off},
    {"power_cycle", test_power_cycle},
    {"nr52_read_only_bits", test_nr52_read_only_bits},
    {"register_read_masks", test_register_read_masks},
    {"register_write_masks", test_register_write_masks},
    {"powered_off_register_writes", test_powered_off_register_writes},
    {"wave_ram", test_wave_ram},
    {"wave_ram_powered_off", test_wave_ram_powered_off},
    {"wave_ram_power_preservation", test_wave_ram_power_preservation},
    {"channel1_trigger", test_channel1_trigger},
    {"channel2_trigger", test_channel2_trigger},
    {"channel3_trigger", test_channel3_trigger},
    {"channel4_trigger", test_channel4_trigger},
    {"all_channels", test_all_channels},
    {"trigger_without_dac", test_trigger_without_dac},
    {"dac_disable", test_dac_disable},
    {"length_registers", test_length_registers},
    {"length_clock", test_length_clock},
    {"length_disabled", test_length_disabled},
    {"length_reload", test_length_reload},
    {"dmg_powered_off_length", test_dmg_powered_off_length},
    {"cgb_powered_off_length", test_cgb_powered_off_length},
    {"mixer_registers", test_mixer_registers},
    {"reset", test_reset}
};

int main(int argc, char **argv)
{
    setvbuf(stdout, NULL, _IONBF, 0);

    if (argc != 2)
    {
        fprintf(stderr, "Usage: %s <test_name>\n", argv[0]);
        return 1;
    }

    unsigned int count =
        sizeof(tests) / sizeof(tests[0]);

    for (unsigned int i = 0; i < count; i++)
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
    "cgb_initialization",
    "address_range",
    "invalid_address",
    "unused_registers",
    "power_on",
    "power_off",
    "power_cycle",
    "nr52_read_only_bits",
    "register_read_masks",
    "register_write_masks",
    "powered_off_register_writes",
    "wave_ram",
    "wave_ram_powered_off",
    "wave_ram_power_preservation",
    "channel1_trigger",
    "channel2_trigger",
    "channel3_trigger",
    "channel4_trigger",
    "all_channels",
    "trigger_without_dac",
    "dac_disable",
    "length_registers",
    "length_clock",
    "length_disabled",
    "length_reload",
    "dmg_powered_off_length",
    "cgb_powered_off_length",
    "mixer_registers",
    "reset",
]

@pytest.fixture(scope="session")
def apu_executable():
    sources = sorted(
        path
        for path in APU.rglob("*.c")
        if path.read_text(encoding="utf-8").strip()
    )

    if not sources:
        pytest.fail(
            f"No APU source files found in {APU}",
            pytrace=False,
        )

    with tempfile.TemporaryDirectory(
        prefix="gbemu_apu_"
    ) as directory:
        directory = Path(directory)

        source = directory / "test_apu.c"
        executable = directory / "test_apu"

        source.write_text(HARNESS, encoding="utf-8")

        command = [
            "gcc",
            "-std=c11",
            "-Wall",
            "-Wextra",
            "-Wpedantic",
            "-g",
            "-O0",
            "-I", str(SRC),
            "-I", str(APU),
            "-Wl,--no-undefined",
            str(source),
            *(str(path) for path in sources),
            "-o", str(executable),
        ]

        result = subprocess.run(
            command,
            cwd=ROOT,
            capture_output=True,
            text=True,
        )

        if result.returncode != 0:
            pytest.fail(
                "APU compilation failed:\n"
                f"{result.stdout}\n"
                f"{result.stderr}",
                pytrace=False,
            )

        if not executable.is_file():
            pytest.fail(
                "APU test executable was not generated.",
                pytrace=False,
            )

        yield executable


@pytest.mark.parametrize("test_name", TEST_CASES)
def test_apu(apu_executable, test_name):
    result = subprocess.run(
        [str(apu_executable), test_name],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=10,
    )

    assert result.returncode == 0, (
        f"APU test failed: {test_name}\n"
        f"STDOUT:\n{result.stdout}\n"
        f"STDERR:\n{result.stderr}"
    )


if __name__ == "__main__":
    raise SystemExit(
        pytest.main([__file__, "-v", "--tb=short"])
    )