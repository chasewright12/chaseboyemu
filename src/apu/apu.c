#include "apu.h"

#include <string.h>

#define NR10 0xFF10
#define NR11 0xFF11
#define NR12 0xFF12
#define NR13 0xFF13
#define NR14 0xFF14

#define NR21 0xFF16
#define NR22 0xFF17
#define NR23 0xFF18
#define NR24 0xFF19

#define NR30 0xFF1A
#define NR31 0xFF1B
#define NR32 0xFF1C
#define NR33 0xFF1D
#define NR34 0xFF1E

#define NR41 0xFF20
#define NR42 0xFF21
#define NR43 0xFF22
#define NR44 0xFF23

#define NR50 0xFF24
#define NR51 0xFF25
#define NR52 0xFF26

#define APU_POWER_BIT   0x80
#define APU_TRIGGER_BIT 0x80
#define APU_LENGTH_BIT  0x40

static const uint8_t read_masks[APU_REG_COUNT] = {
    0x80, 0x3F, 0x00, 0xFF, 0xBF,
    0xFF, 0x3F, 0x00, 0xFF, 0xBF,
    0x7F, 0xFF, 0x9F, 0xFF, 0xBF,
    0xFF, 0xFF, 0x00, 0x00, 0xBF,
    0x00, 0x00, 0x70
};

static const uint8_t write_masks[APU_REG_COUNT] = {
    0x7F, 0xFF, 0xFF, 0xFF, 0x47,
    0x00, 0xFF, 0xFF, 0xFF, 0x47,
    0x80, 0xFF, 0x60, 0xFF, 0x47,
    0x00, 0x3F, 0xFF, 0xFF, 0x40,
    0xFF, 0xFF, 0x80
};

static int valid_channel(ApuChannelId channel)
{
    return (unsigned int)channel < APU_CHANNEL_COUNT;
}

static unsigned int reg_index(uint16_t addr)
{
    return (unsigned int)(addr - APU_REG_START);
}

static int unused_register(uint16_t addr)
{
    return addr == 0xFF15 ||
           addr == 0xFF1F ||
           (addr >= 0xFF27 && addr <= 0xFF2F);
}

static uint16_t max_length(ApuChannelId channel)
{
    return channel == APU_CH3 ? 256 : 64;
}

static void update_dac(
    Apu *apu,
    ApuChannelId channel,
    uint8_t enabled
)
{
    if (!valid_channel(channel))
        return;

    ApuChannel *ch = &apu->channels[channel];

    ch->dac_enabled = enabled != 0;

    if (!ch->dac_enabled)
        ch->enabled = 0;
}

static void write_length(
    Apu *apu,
    ApuChannelId channel,
    uint8_t value
)
{
    if (!valid_channel(channel))
        return;

    ApuChannel *ch = &apu->channels[channel];

    if (channel == APU_CH3)
    {
        ch->length_counter =
            (uint16_t)(256 - value);
    }
    else
    {
        ch->length_counter =
            (uint16_t)(64 - (value & 0x3F));
    }
}

static void write_channel_control(
    Apu *apu,
    ApuChannelId channel,
    uint8_t value
)
{
    if (!valid_channel(channel))
        return;

    ApuChannel *ch = &apu->channels[channel];

    ch->length_enabled =
        (value & APU_LENGTH_BIT) != 0;

    if (value & APU_TRIGGER_BIT)
        apu_trigger_channel(apu, channel);
}

static void write_powered_off(
    Apu *apu,
    uint16_t addr,
    uint8_t value
)
{
    if (apu->cgb)
        return;

    switch (addr)
    {
    case NR11:
        write_length(apu, APU_CH1, value);
        break;

    case NR21:
        write_length(apu, APU_CH2, value);
        break;

    case NR31:
        write_length(apu, APU_CH3, value);
        break;

    case NR41:
        write_length(apu, APU_CH4, value);
        break;

    default:
        break;
    }
}

void apu_init(Apu *apu, int cgb)
{
    memset(apu, 0, sizeof(*apu));

    apu->cgb = cgb != 0;

    if (apu->cgb)
    {
        for (int i = 0; i < APU_WAVE_SIZE; i++)
        {
            apu->wave_ram[i] =
                (i & 1) ? 0xFF : 0x00;
        }
    }
}

void apu_reset(Apu *apu)
{
    int cgb = apu->cgb;

    apu_init(apu, cgb);
}

void apu_power_on(Apu *apu)
{
    if (apu->powered)
        return;

    apu->powered = 1;
}

void apu_power_off(Apu *apu)
{
    if (!apu->powered)
        return;

    uint16_t lengths[APU_CHANNEL_COUNT];

    for (int i = 0; i < APU_CHANNEL_COUNT; i++)
    {
        lengths[i] =
            apu->channels[i].length_counter;
    }

    memset(
        apu->regs,
        0,
        sizeof(apu->regs)
    );

    memset(
        apu->channels,
        0,
        sizeof(apu->channels)
    );

    if (!apu->cgb)
    {
        for (int i = 0; i < APU_CHANNEL_COUNT; i++)
        {
            apu->channels[i].length_counter =
                lengths[i];
        }
    }

    apu->powered = 0;
}

int apu_is_powered(const Apu *apu)
{
    return apu->powered != 0;
}

int apu_handles_address(uint16_t addr)
{
    return addr >= APU_REG_START &&
           addr <= APU_WAVE_END;
}

uint8_t apu_channel_status(const Apu *apu)
{
    if (!apu->powered)
        return 0;

    uint8_t status = 0;

    for (int i = 0; i < APU_CHANNEL_COUNT; i++)
    {
        if (apu->channels[i].enabled)
            status |= (uint8_t)(1u << i);
    }

    return status;
}

int apu_channel_enabled(
    const Apu *apu,
    ApuChannelId channel
)
{
    if (!valid_channel(channel))
        return 0;

    return apu->powered &&
           apu->channels[channel].enabled;
}

void apu_trigger_channel(
    Apu *apu,
    ApuChannelId channel
)
{
    if (!apu->powered ||
        !valid_channel(channel))
    {
        return;
    }

    ApuChannel *ch = &apu->channels[channel];

    if (ch->length_counter == 0)
    {
        ch->length_counter =
            max_length(channel);
    }

    ch->enabled = ch->dac_enabled;
}

void apu_disable_channel(
    Apu *apu,
    ApuChannelId channel
)
{
    if (!valid_channel(channel))
        return;

    apu->channels[channel].enabled = 0;
}

uint8_t apu_read(
    const Apu *apu,
    uint16_t addr
)
{
    if (!apu_handles_address(addr))
        return 0xFF;

    if (addr >= APU_WAVE_START &&
        addr <= APU_WAVE_END)
    {
        return apu->wave_ram[
            addr - APU_WAVE_START
        ];
    }

    if (unused_register(addr))
        return 0xFF;

    if (addr == NR52)
    {
        return (uint8_t)(
            0x70 |
            (apu->powered ? APU_POWER_BIT : 0) |
            apu_channel_status(apu)
        );
    }

    if (addr < APU_REG_START || addr > NR52)
        return 0xFF;

    unsigned int index = reg_index(addr);

    if (index >= APU_REG_COUNT)
        return 0xFF;

    return (uint8_t)(
        apu->regs[index] |
        read_masks[index]
    );
}

void apu_write(
    Apu *apu,
    uint16_t addr,
    uint8_t value
)
{
    if (!apu_handles_address(addr))
        return;

    if (addr >= APU_WAVE_START &&
        addr <= APU_WAVE_END)
    {
        apu->wave_ram[
            addr - APU_WAVE_START
        ] = value;

        return;
    }

    if (unused_register(addr))
        return;

    if (addr == NR52)
    {
        if (value & APU_POWER_BIT)
            apu_power_on(apu);
        else
            apu_power_off(apu);

        return;
    }

    if (!apu->powered)
    {
        write_powered_off(
            apu,
            addr,
            value
        );

        return;
    }

    if (addr < APU_REG_START || addr > NR52)
        return;

    unsigned int index = reg_index(addr);

    if (index >= APU_REG_COUNT)
        return;

    apu->regs[index] =
        value & write_masks[index];

    switch (addr)
    {
    case NR10:
        break;

    case NR11:
        write_length(
            apu,
            APU_CH1,
            value
        );
        break;

    case NR12:
        update_dac(
            apu,
            APU_CH1,
            value & 0xF8
        );
        break;

    case NR13:
        break;

    case NR14:
        write_channel_control(
            apu,
            APU_CH1,
            value
        );
        break;

    case NR21:
        write_length(
            apu,
            APU_CH2,
            value
        );
        break;

    case NR22:
        update_dac(
            apu,
            APU_CH2,
            value & 0xF8
        );
        break;

    case NR23:
        break;

    case NR24:
        write_channel_control(
            apu,
            APU_CH2,
            value
        );
        break;

    case NR30:
        update_dac(
            apu,
            APU_CH3,
            value & 0x80
        );
        break;

    case NR31:
        write_length(
            apu,
            APU_CH3,
            value
        );
        break;

    case NR32:
        break;

    case NR33:
        break;

    case NR34:
        write_channel_control(
            apu,
            APU_CH3,
            value
        );
        break;

    case NR41:
        write_length(
            apu,
            APU_CH4,
            value
        );
        break;

    case NR42:
        update_dac(
            apu,
            APU_CH4,
            value & 0xF8
        );
        break;

    case NR43:
        break;

    case NR44:
        write_channel_control(
            apu,
            APU_CH4,
            value
        );
        break;

    case NR50:
    case NR51:
        break;

    default:
        break;
    }
}

void apu_clock_length(Apu *apu)
{
    if (!apu->powered)
        return;

    for (int i = 0; i < APU_CHANNEL_COUNT; i++)
    {
        ApuChannel *ch = &apu->channels[i];

        if (!ch->length_enabled)
            continue;

        if (ch->length_counter == 0)
            continue;

        ch->length_counter--;

        if (ch->length_counter == 0)
            ch->enabled = 0;
    }
}