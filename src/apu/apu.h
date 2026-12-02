#ifndef APU_H
#define APU_H

#include <stdint.h>

#define APU_CLOCK_HZ_4194304u
#define APU_SAMPLE_RATE 48000u

#define APU_REG_START 0xFF10
#define APU_REG_END 0xFF26
#define APU_REG_COUNT 0x17

#define APU_WAVE_START 0xFF30
#define APU_WAVE_END 0xFF3F
#define APU_WAVE_SIZE 16

#define APU_CHANNEL_COUNT 4

typedef enum
{
    APU_CH1 = 0,
    APU_CH2 = 1,
    APU_CH3 = 2,
    APU_CH4 = 3
} ApuChannelId;

typedef struct
{
    uint8_t enabled;
    uint8_t dac_enabled;
    uint8_t length_enabled;

    uint16_t length_counter;
} ApuChannel;

typedef struct
{
    uint8_t regs[APU_REG_COUNT];
    uint8_t wave_ram[APU_WAVE_SIZE];

    ApuChannel channels[APU_CHANNEL_COUNT];

    uint8_t powered;
    uint8_t cgb;

    uint64_t cycles;
} Apu;

void apu_init(Apu *apu, int cgb);

void apu_reset(Apu *apu);

void apu_power_off(Apu *apu);

int apu_is_powered(const Apu *apu);

int apu_handles_address(uint16_t addr);

uint8_t apu_read(
    const Apu *apu,
    uint16_t addr);

void apu_write(
    Apu *apu,
    uint16_t addr,
    uint8_t value);

void apu_tick(
    Apu *apu,
    int cycles);

int apu_channel_enabled(
    const Apu *apu,
    ApuChannelId channel);

uint8_t apu_channel_status(
    const Apu *apu);

void apu_trigger_channel(
    Apu *apu,
    ApuChannelId channel);

void apu_clock_length(Apu *apu);

void apu_disable_channel(
    Apu *apu,
    ApuChannelId channel);

#endif