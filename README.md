<div align="center">

# Chase Boy Emulator | Game Boy & Game Boy Color Emulator

<img src="./docs/images/chaseboyemulator_v2.0.png" width="250" alt="Chase Boy Emulator logo">

**A hardware-oriented Game Boy (DMG) and Game Boy Color (CGB) emulator written from scratch in C11.** 

Focused on low-level programming, hardware emulation, modular architecture, and automated testing.

Written by **ChaseWright12**.

![Language](https://img.shields.io/badge/C-C11-00599C?style=for-the-badge&logo=c&logoColor=white)
![Platform](https://img.shields.io/badge/Linux%20%7C%20WSL-FCC624?style=for-the-badge&logo=linux&logoColor=black)
![Build](https://img.shields.io/badge/build-make-4EAA25?style=for-the-badge&logo=gnu&logoColor=white)
![DualShock 4](https://img.shields.io/badge/DualShock%204-supported-2ea44f?style=for-the-badge)
![Controllers](https://img.shields.io/badge/SDL2-game%20controllers-2ea44f?style=for-the-badge)
![Tests](https://img.shields.io/badge/tests-180%20passing-2ea44f?style=for-the-badge)
![APU](https://img.shields.io/badge/APU-core%20tested-orange?style=for-the-badge)
![Testing](https://img.shields.io/badge/Python-pytest-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Graphics](https://img.shields.io/badge/Graphics-SDL2-3178C6?style=for-the-badge)
![DMG](https://img.shields.io/badge/DMG-supported-2ea44f?style=for-the-badge)
![CGB](https://img.shields.io/badge/CGB-in%20development-orange?style=for-the-badge)
![Status](https://img.shields.io/badge/status-work%20in%20progress-orange?style=for-the-badge)
![Learning](https://img.shields.io/badge/project-learning-blueviolet?style=for-the-badge)
<br>
![Last commit](https://img.shields.io/github/last-commit/chasewright12/gbemu?style=flat-square)
![Code size](https://img.shields.io/github/languages/code-size/chasewright12/gbemu?style=flat-square)
![License](https://img.shields.io/badge/license-MIT-blue?style=flat-square)
![PRs](https://img.shields.io/badge/PRs-welcome-brightgreen?style=flat-square)
<br>
[![Build](https://github.com/chasewright12/gbemu/actions/workflows/build.yml/badge.svg)](https://github.com/chasewright12/gbemu/actions/workflows/build.yml)
[![Unit Tests](https://github.com/chasewright12/gbemu/actions/workflows/unit-tests.yml/badge.svg)](https://github.com/chasewright12/gbemu/actions/workflows/unit-tests.yml)
[![Integration Tests](https://github.com/chasewright12/gbemu/actions/workflows/integration-tests.yml/badge.svg)](https://github.com/chasewright12/gbemu/actions/workflows/integration-tests.yml)
[![Sanitizers](https://github.com/chasewright12/gbemu/actions/workflows/sanitizers.yml/badge.svg)](https://github.com/chasewright12/gbemu/actions/workflows/sanitizers.yml)
[![Release](https://img.shields.io/github/v/release/chasewright12/gbemu)](https://github.com/chasewright12/gbemu/releases)

</div>

---

> ⚠️ **Work in progress.** Chase Boy Emulator is an open-source hardware emulation project under active development. It implements the CPU, memory bus, timer, cartridge bank controllers, DMG/CGB graphics, progressive VRAM DMA, and a modular pixel rendering pipeline.
>
> The graphics architecture integrates a Background Fetcher, Background FIFO, Sprite Fetcher, Object FIFO, and a unified DMG/CGB Pixel Priority Mixer. The latest recorded validation includes **180 passing automated tests across 13 suites**.
>
> Progressive OAM scanning and the initial APU register interface have also been developed. The audio core has 30 passing tests, while waveform generation, timing integration and audio output remain development goals. Five GitHub Actions workflow files have been added locally; their execution results have not yet been verified.
>
> Complete hardware timing accuracy, CGB compatibility, audio, and save persistence remain unfinished. Commercial game compatibility is not guaranteed.

## Contents

[About](#-about) · [Screenshots](#-screenshots) · [Current Status](#-current-status) · [Hardware](#-hardware-specifications) · [Build](#-building-and-running) · [Testing](#-testing) · [Architecture](#-system-architecture) · [PPU Pipeline](#-ppu-rendering-pipeline) · [Audio](#-audio-processing-unit) · [CI/CD](#-continuous-integration-and-release) · [Compatibility](#-rom-compatibility) · [Limitations](#-known-limitations) · [Roadmap](#-development-roadmap)

## 📖 About

**Chase Boy Emulator** is a hands-on study project to understand how the Game Boy and the Game Boy Color work under the hood by rebuilding each piece of their hardware in software. I'm building it to learn C, low-level programming, and computer architecture. The goal is to run real games with video, controls, and, last of all, sound.

Because the main goal is learning, the code favors **clarity over performance**: simple structures, explicit component state, and modular interfaces.

## 🖼️ Screenshots

### DMG Graphics Validation — dmg-acid2

The dmg-acid2 graphics test ROM exercises background, window, sprite rendering, and pixel priority. The image below documents the earlier validation; the current build should be compared against the official reference again.

<div align="center">
  <img src="./docs/images/reference-dmg.png" width="320" alt="DMG Acid2 rendering">
</div>

### CPU Validation — Blargg Test ROMs

The emulator successfully executing Blargg's CPU instruction tests.

<div align="center">
  <img src="./docs/images/teste.png" width="320" alt="Blargg CPU test result">
</div>

### Commercial Game Rendering

<div align="center">

| Pokémon Gold Version | Donald Duck - Goin' Quackers |
|:---:|:---:|
| <img src="./docs/images/pokemon_screenshot_chaseboyemulator.png" width="320"> | <img src="./docs/images/quackers.png" width="320"> |

| Rayman |
|:---:|
<img src="./docs/images/rayman.png" width="320"> |

</div>

These screenshots document earlier rendering results. Full game compatibility is not guaranteed, and the latest build has not been revalidated against every ROM shown.


## ✨ Current Status

**Status legend:**

✅ Implemented | 🧪 Implemented and tested | 🚧 In progress | ⬜ Planned

| Component | Status | Notes |
|---|:---:|---|
| ROM loading | ✅ | ROM header parsing and cartridge identification |
| Memory bus | ✅ | Memory mapping and hardware register access |
| Sharp LR35902 CPU | 🧪 | Instruction set, CB prefix, interrupts, HALT and delayed EI |
| Timer | 🧪 | DIV, TIMA, TMA, TAC and falling-edge behavior |
| Blargg CPU tests | 🧪 | 11 individual CPU instruction test ROMs previously passed |
| DMG graphics | 🧪 | Background, Window and Object rendering |
| CGB graphics | 🚧 | Color palettes, tile attributes, VRAM banking and object priority |
| Cartridge controllers | ✅ | MBC1, MBC3 and MBC5 bank switching |
| Background FIFO | 🧪 | 16-pixel circular buffer |
| Background Fetcher | 🧪 | Dot-based tile fetching and 2BPP decoding |
| Object FIFO | 🧪 | 8-pixel circular buffer and sprite priority |
| Sprite Fetcher | 🧪 | Sprite decoding, attributes and six-dot base fetch timing |
| Pixel Priority Mixer | 🧪 | Unified DMG/CGB pixel composition |
| Sprite Pipeline Integration | 🧪 | Integrated sprite rendering during PPU Mode 3 |
| CGB Palette RAM | 🧪 | Background and Object palette memory |
| CGB Tile Attributes | 🧪 | Palette, VRAM bank, X/Y flipping and BG priority |
| CGB Double Speed | ✅ | KEY1 speed switching |
| Progressive GDMA/HDMA | 🧪 | Progressive byte transfers and CPU suspension |
| Progressive OAM Scan | 🧪 | Dot-based OAM selection module; 20 recorded passing tests |
| Variable Sprite Fetch Penalties | ⬜ | Hardware-oriented Mode 3 timing |
| Progressive OAM DMA | ⬜ | Incremental OAM transfers |
| Cycle-accurate PPU | 🚧 | Hardware timing improvements |
| SDL2 Graphics | ✅ | Interactive window and PNG screenshots |
| Joypad Input | 🧪 | Keyboard and SDL2 controller input |
| APU core | 🧪 | NR10–NR52, Wave RAM, DAC, channel status and basic length counters; 30 passing tests |
| APU memory bus integration | ⬜ | CPU access to the audio register interface still to be verified |
| Frame Sequencer | 🚧 | Module files prepared; DIV synchronization pending validation |
| Pulse, Wave and Noise channels | 🚧 | Module and test files prepared; waveform generation not yet validated |
| Stereo audio mixer | 🚧 | Module and test files prepared; sample mixing not yet validated |
| SDL2 audio output | ⬜ | Audio buffering, resampling and playback pending |
| GitHub Actions | 🚧 | Five workflow files added locally; execution pending verification |
| Save Persistence | ⬜ | Battery-backed cartridge RAM |
| MBC3 RTC | 🚧 | Complete RTC behavior pending |

## 🔬 Hardware Specifications

The following table describes the original hardware, not a claim of complete emulator support.

| Specification | Game Boy (DMG) | Game Boy Color (CGB) |
|---|---|---|
| CPU | LR35902 | LR35902-compatible core |
| CPU clock | 4.194304 MHz | 4.194304 / 8.388608 MHz |
| Address space | 64 KiB | 64 KiB |
| Display | 160 × 144 | 160 × 144 |
| Refresh rate | ~59.73 Hz | ~59.73 Hz |
| VRAM | 8 KiB | 16 KiB |
| WRAM | 8 KiB | 32 KiB |
| OAM | 160 bytes | 160 bytes |
| Hardware sprites | 40 | 40 |
| Sprites per scanline | 10 | 10 |
| Sprite dimensions | 8×8 / 8×16 | 8×8 / 8×16 |
| Tile format | 8×8, 2BPP | 8×8, 2BPP |
| Color format | Four shades | RGB555 |
| Background palettes | 1 | 8 |
| Object palettes | 2 | 8 |
| Dots per scanline | 456 | 456 |
| Scanlines per frame | 154 | 154 |
| Dots per frame | 70,224 | 70,224 |
| Audio channels | 4 | 4 |

## 🛠️ Requirements

- A Linux system (or **WSL** on Windows)
- `gcc` (or `clang`) and `make`
- `libsdl2-dev` for the graphical window and game controller support

On Ubuntu/WSL:

```bash
sudo apt update
sudo apt install build-essential git
sudo apt install libsdl2-dev python3 python3-venv python3-pip curl
```

### Development and testing environment

The native test scripts use GCC. Python tests use pytest and ctypes (part of the Python standard library).

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install pytest
```

| Language | Build system | Graphics | Testing | Development environment |
|---|---|---|---|---|
| C11 | GNU Make | SDL2 | Python, pytest, ctypes, native C | Ubuntu on WSL2 |

## 🚀 Building and running

```bash
# 1. Clone the repository
git clone https://github.com/chasewright12/gbemu.git
cd gbemu

# 2. Build
make           # No window (headless)
make clean
make SDL=1     # SDL2 window and game controller support

# 3. Run with a ROM
./gbemu path/to/rom.gb
```

The Makefile includes the APU, PPU, DMA and cartridge source directories. SDL2 compiler and linker flags are obtained through `sdl2-config`. Clean before switching build modes.

To remove the generated executable:

```bash
make clean
```

### Command-line options

| Option | What it does |
|---|---|
| `--frames N` | Runs exactly N frames and stops |
| `--png FILE` | Saves the last frame as a PNG (enlarged 4x), with no external library |
| `--headless` | Does not open a window, even in a build made with `SDL=1` |
| `--doctor` | Prints one log line per instruction in the [Gameboy Doctor](https://github.com/robert/gameboy-doctor) format |

Without `SDL=1`, the emulator always runs headless. With it, a window opens at 4x scale, paced at the real Game Boy speed (about 59.7 frames per second). Close it with `Esc`.

### 🎮 Controls

Interactive controls require an SDL-enabled build (`make SDL=1`). The keyboard controls remain available alongside SDL2 game controller input. **PS4 DualShock 4 support has been tested over USB.**

| Game Boy control | Keyboard | Controller |
|---|---|---|
| D-pad | Arrow keys | D-pad or left analog stick |
| A / B | `Z` / `X` | Mapped controller action buttons |
| Start | `Enter` | Start button |
| Select | `Backspace` | Back/Select button |
| Quit emulator | `Esc` | — |

> **WSL note:** If the window does not open, check that your WSL installation supports graphical applications through WSLg. USB controller access may require forwarding the device to WSL with [`usbipd-win`](https://github.com/dorssel/usbipd-win). The `--png` option works without a graphical window.

## 🧪 Testing

The ROM-based checks below use public test ROMs. Keep commercial ROMs outside version control.

### CPU: Blargg's `cpu_instrs`

```bash
mkdir -p roms
git clone https://github.com/retrio/gb-test-roms.git roms/gb-test-roms

for rom in roms/gb-test-roms/cpu_instrs/individual/*.gb; do
  echo "== $(basename "$rom")"
  ./gbemu "$rom" --headless 2>&1 | grep -E "Passed|Failed"
done
```

All 11 individual ROMs should print `Passed`. The complete `cpu_instrs.gb` also exercises cartridge banking, so it is useful for checking MBC1 support.

### Video: `dmg-acid2`

```bash
mkdir -p roms
curl -L -o roms/dmg-acid2.gb https://github.com/mattcurrie/dmg-acid2/releases/download/v1.0/dmg-acid2.gb
./gbemu roms/dmg-acid2.gb --frames 60 --png acid.png
```

Open `acid.png` and compare it with the [reference image](https://github.com/mattcurrie/dmg-acid2/blob/master/img/reference-dmg.png). They should be identical.

### Automated Testing Infrastructure

The project combines Python, pytest, ctypes, and native C assertions. Test harnesses compile C components into temporary shared libraries or standalone executables. The updated PPU bridge and native test runners discover C sources recursively, excluding the emulator entry point where appropriate.

#### Latest recorded test results

| Test suite | Tests | Status |
|---|---:|:---:|
| Background FIFO | 13 | Passing |
| Background Fetcher | 11 | Passing |
| PPU Pipeline | 6 | Passing |
| PPU Rendering | 10 | Passing |
| Object FIFO | 9 | Passing |
| Sprite Fetcher | 13 | Passing |
| Pixel Priority Mixer | 23 | Passing |
| Sprite Pipeline Integration | 23 | Passing |
| Progressive HDMA | 6 | Passing |
| Palette RAM | 11 | Passing |
| Joypad Input | 5 | Passing |
| Progressive OAM Scan | 20 | Passing |
| APU Core | 30 | Passing |
| **Total** | **180** | **180/180** |

The Pixel Priority Mixer includes an exhaustive matrix of 512 priority combinations, counted as one test. Results were recorded across multiple local runs through December 2, 2026. The APU core suite most recently reported `30 passed in 0.62s`. The total is historical, not a fresh full regression run or a live CI badge.

| Pending suite | Status |
|---|---|
| Legacy HDMA | Update for progressive transfer model |
| HDMA and PPU integration | Update for progressive transfer model |
| DualShock | Hardware revalidation pending |
| APU Pulse, Wave, Noise and Mixer | Test files present; results not yet recorded |
| Frame Sequencer and APU bus integration | Further tests needed |

### Running Automated Tests

Activate the virtual environment from the repository root:

```bash
source .venv/bin/activate
python3 -m pytest -v --tb=short \
    tests/test_ppu_fifo.py \
    tests/test_ppu_fetcher.py \
    tests/test_ppu_pipeline.py \
    tests/test_ppu_rendering.py \
    tests/test_oam_scan.py \
    tests/test_apu.py
```

Run the standalone native test harnesses separately:

```bash
python3 tests/test_obj_fifo.py && \
python3 tests/test_sprite_fetcher.py && \
python3 tests/test_pixel_mixer.py && \
python3 tests/test_sprite_pipeline.py && \
python3 tests/test_hdma_progressive.py && \
python3 tests/test_palette_ram.py && \
python3 tests/test_input.py --source src/input.c
```

Use pytest for fixture-based suites. Standalone native harnesses have separate entry points. The new audio channel test files are not included in the validated total until their implementations and results are confirmed.

### Sprite Pipeline Validation

The integrated sprite pipeline is validated by 68 tests (included in the total of 180): 9 Object FIFO tests, 13 Sprite Fetcher tests, 23 Pixel Mixer tests, and 23 integration tests.

- [x] Circular FIFO operations, transparency, alignment and clipping
- [x] Scanline selection and ten-sprite limit
- [x] 2BPP decoding, X/Y flipping, 8×8 and 8×16 addressing
- [x] VRAM banking and DMG/CGB palettes
- [x] DMG coordinate priority and CGB OAM priority
- [x] OPRI, CGB background tile priority and LCDC master priority
- [x] SCX and Window alignment
- [x] Integrated Mode 3 rendering and six-dot base fetch timing
- [x] Scanline and LCD reset behavior
- [x] Progressive OAM scanning module (20 separate tests)
- [ ] Hardware-accurate variable sprite fetch penalties

### Progressive OAM Scan Tests

The OAM scan module models the 80-dot Mode 2 selection period, examining OAM entries progressively and retaining up to ten sprites for a visible scanline. The module has 20 recorded passing tests. Full pipeline timing and interaction with OAM DMA still require validation.

```bash
python3 -m pytest tests/test_oam_scan.py -v --tb=short
```

### APU Core Tests

The initial audio register interface is tested independently of SDL2 and the main emulator loop. Each case runs a native C harness compiled by the pytest session fixture.

```bash
python3 -m pytest tests/test_apu.py -v --tb=short
```

| Area | Cases |
|---|---:|
| Initialization and reset | 3 |
| Address handling | 3 |
| Power control | 5 |
| Register masks | 2 |
| Wave RAM | 3 |
| Channel triggering, status and DAC | 7 |
| Length counters | 6 |
| Mixer registers | 1 |
| **Total** | **30** |

The tests cover the current register model, not audible output or every hardware timing quirk. Additional files `test_apu_pulse.py`, `test_apu_wave.py`, `test_apu_noise.py` and `test_apu_mixer.py` are present in the working tree; no passing results have been recorded for them yet.

### CGB VRAM DMA Tests

The progressive DMA model transfers one byte every two PPU dots, completing a 16-byte block in 32 dots.

| Test | Status |
|---|:---:|
| Progressive GDMA | Passing |
| Consecutive GDMA blocks | Passing |
| Progressive HBlank DMA | Passing |
| Progressive VRAM bank selection | Passing |
| Progressive HDMA cancellation | Passing |
| 32-dot block timing | Passing |

The six tests above are included in the total. Legacy integration tests still require updates.

### Cartridge controllers: MBC1, MBC3, and MBC5

Use homebrew and public test ROMs to verify bank switching and cartridge behavior. The ROM header's cartridge type byte identifies the controller:

| Header type | Controller |
|---|---|
| `0x01`–`0x03` | MBC1 |
| `0x0F`–`0x13` | MBC3 |
| `0x19`–`0x1E` | MBC5 |

For example, run a ROM with:

```bash
./gbemu roms/game.gb
```

Check the printed cartridge type and test ROM behavior. MBC3 RTC ticking/latching details, battery-backed save persistence, and some controller-specific hardware behavior may still need further implementation and testing.

## 🌈 Game Boy Color (CGB) Improvements

| Feature | Implementation |
|---|---|
| Banked VRAM | Two 8 KiB banks selected through VBK (`0xFF4F`) |
| Banked WRAM | Eight 4 KiB banks, with SVBK (`0xFF70`) controlling the switchable region |
| Palette RAM | Eight BG and eight OBJ palettes, four RGB555 colors each |
| Color conversion | RGB555 to ARGB8888 framebuffer output |
| Tile attributes | Palette, bank, X/Y flipping and background priority |
| KEY1 | Double-speed switching |
| OPRI | Coordinate-based or OAM-index-based object priority |
| Pixel Priority Mixer | Unified DMG/CGB pixel visibility and priority resolution |
| Sprite pipeline | Sprite Fetcher and Object FIFO integrated into Mode 3 |
| Progressive OAM scan | Dedicated dot-based sprite selection module |
| Dynamic Mode 3 | Rendering duration varies with pipeline stalls |
| VRAM DMA | Progressive GDMA and HBlank DMA, registers `0xFF51`–`0xFF55` |
| DMA timing | One byte per two dots; 32 dots per block |
| DMA synchronization | CPU suspension during active blocks and visible HBlank triggering |
| DMA cancellation | HBlank DMA cancellation between blocks |

Full CGB compatibility and exact hardware timing remain development goals.

## 🗂️ Project Structure

```text
gbemu/
├── .github/
│   └── workflows/
│       ├── build.yml
│       ├── integration-tests.yml
│       ├── release.yml
│       ├── sanitizers.yml
│       └── unit-tests.yml
├── Makefile
├── README.md
├── docs/
│   └── images/
├── src/
│   ├── apu/
│   │   ├── apu.c / apu.h
│   │   ├── frame_sequencer.c / frame_sequencer.h
│   │   ├── mixer.c / mixer.h
│   │   ├── noise.c / noise.h
│   │   ├── pulse.c / pulse.h
│   │   └── wave.c / wave.h
│   ├── cartridge/
│   │   ├── cartridge.c / cartridge.h
│   │   ├── mbc1.c / mbc1.h
│   │   ├── mbc3.c / mbc3.h
│   │   └── mbc5.c / mbc5.h
│   ├── dma/
│   │   └── hdma.c / hdma.h
│   ├── ppu/
│   │   ├── fifo.c / fifo.h
│   │   ├── fetcher.c / fetcher.h
│   │   ├── oam_scan.c / oam_scan.h
│   │   ├── obj_fifo.c / obj_fifo.h
│   │   ├── sprite_fetcher.c / sprite_fetcher.h
│   │   ├── pixel_mixer.c / pixel_mixer.h
│   │   └── ppu.c / ppu.h
│   ├── cart.c / cart.h
│   ├── cpu.c / cpu.h
│   ├── input.c / input.h
│   ├── joypad.c / joypad.h
│   ├── main.c
│   ├── mem.c / mem.h
│   ├── png.c / png.h
│   └── timer.c / timer.h
└── tests/
    ├── conftest.py
    ├── make_joytest.py
    ├── ppu_test_utils.py
    ├── test_apu.py
    ├── test_apu_mixer.py
    ├── test_apu_noise.py
    ├── test_apu_pulse.py
    ├── test_apu_wave.py
    ├── test_dualshock.py
    ├── test_hdma.py
    ├── test_hdma_ppu.py
    ├── test_hdma_progressive.py
    ├── test_input.py
    ├── test_oam_scan.py
    ├── test_obj_fifo.py
    ├── test_palette_ram.py
    ├── test_pixel_mixer.py
    ├── test_ppu_fetcher.py
    ├── test_ppu_fifo.py
    ├── test_ppu_pipeline.py
    ├── test_ppu_rendering.py
    ├── test_sprite_fetcher.py
    └── test_sprite_pipeline.py
```

Generated executables, local ROMs, virtual environments, backup files, and caches are omitted from this overview.

## 🏗️ System Architecture
I used [Mermaid](https://mermaid.js.org/) to visualize how the emulator's hardware components interact with each other. Dashed links show planned or not yet validated audio connections.
```mermaid
flowchart TD
    MAIN[Main Execution Loop]
    CPU[CPU]
    MEM[Memory Bus]
    TIMER[Timer]
    PPU[Picture Processing Unit]
    DMA[VRAM DMA Controller]
    CART[Cartridge Controllers]
    INPUT[Joypad Input]
    FB[Framebuffer]
    APU[APU Core]
    MAIN --> CPU
    MAIN --> TIMER
    MAIN --> PPU
    MAIN --> DMA
    CPU <--> MEM
    MEM <--> CART
    MEM <--> PPU
    MEM <--> TIMER
    MEM <--> DMA
    MEM <--> INPUT
    MEM -.-> APU
    TIMER -.-> APU
    PPU --> FB
    FB --> SDL[SDL2 Window]
    FB --> PNG[PNG Output]
```

## 🎨 PPU Rendering Pipeline

The PPU combines Background, Window and Object pixels during Mode 3. The new OAM scan module models progressive sprite selection during Mode 2. Its standalone behavior has been tested; complete integration timing still needs regression validation.

```mermaid
flowchart TD
    BG[Background and Window Tile Maps] --> FETCH[Background Fetcher]
    FETCH --> DECODE[2BPP Decoding]
    DECODE --> BGFIFO[Background FIFO - 16 Pixels]
    OAM[Object Attribute Memory] --> SELECT[Progressive OAM Scan - Mode 2]
    SELECT --> SF[Sprite Fetcher]
    SF --> OBJFIFO[Object FIFO - 8 Pixels]
    BGFIFO --> MIXER[Pixel Priority Mixer]
    OBJFIFO --> MIXER
    MIXER --> PALETTE[DMG / CGB Palette Resolution]
    PALETTE --> FB[Framebuffer - 160x144]
    FB --> OUTPUT[SDL2 / PNG Output]
```

| Module | Responsibility |
|---|---|
| `fetcher.c` | Background/Window map fetching, tile attributes and bitplane decoding |
| `fifo.c` | Background pixel buffering |
| `oam_scan.c` | Progressive OAM scanning and scanline sprite selection |
| `sprite_fetcher.c` | Sprite fetching and decoding |
| `obj_fifo.c` | Object buffering, alignment and overlapping sprite priority |
| `pixel_mixer.c` | Background/Object visibility and priority |
| `ppu.c` | LCD modes, pipeline scheduling and framebuffer output |

## 🔊 Audio Processing Unit

I started the APU by implementing the register interface and channel state before working on actual sound generation. This lets me test the basic hardware behavior without needing an audio device.

| Register range | Purpose |
|---|---|
| `0xFF10`–`0xFF14` | Channel 1: pulse and frequency sweep |
| `0xFF16`–`0xFF19` | Channel 2: pulse |
| `0xFF1A`–`0xFF1E` | Channel 3: programmable wave |
| `0xFF20`–`0xFF23` | Channel 4: noise |
| `0xFF24`–`0xFF25` | Master volume and stereo routing |
| `0xFF26` | APU power and channel status |
| `0xFF30`–`0xFF3F` | 16-byte Wave RAM |

### Audio architecture

The following diagram shows the intended audio pipeline. Only the core register and channel-state layer is currently confirmed by the 30-test suite.

```mermaid
flowchart TD
    BUS[Memory Bus] -.-> CORE[APU Core - Register Interface]
    DIV[DIV Timer] -.-> FS[Frame Sequencer]
    FS -.-> LEN[Length Counter]
    FS -.-> ENV[Volume Envelope]
    FS -.-> SW[Frequency Sweep]
    CORE -.-> P1[Pulse Channel 1]
    CORE -.-> P2[Pulse Channel 2]
    CORE -.-> W[Wave Channel]
    CORE -.-> N[Noise Channel]
    P1 -.-> MIX[Stereo Mixer]
    P2 -.-> MIX
    W -.-> MIX
    N -.-> MIX
    MIX -.-> RES[Resampling and Buffering]
    RES -.-> SDL[SDL2 Audio Output]
```

| Module | Responsibility | Recorded status |
|---|---|---|
| `apu.c` | Register masks, power, DAC, channel triggers, basic length counters and Wave RAM | 30 tests passing |
| `frame_sequencer.c` | Length, envelope and sweep timing | Prepared; validation pending |
| `pulse.c` | Two pulse channels and duty cycles | Prepared; validation pending |
| `wave.c` | Programmable waveform playback | Prepared; validation pending |
| `noise.c` | LFSR-based noise generation | Prepared; validation pending |
| `mixer.c` | Stereo routing and sample mixing | Prepared; validation pending |

The intended frame sequencer runs at 512 Hz, with length counters at 256 Hz, sweep at 128 Hz and envelope at 64 Hz. Synchronization with DIV, including CGB double-speed behavior, remains to be validated. The basic core does not yet establish audible game sound.

## ⚙️ Continuous Integration and Release

The working tree now contains five GitHub Actions workflow files. Their intended responsibilities are listed below; actual triggers, build matrices, artifacts and successful runs still need verification after committing the workflows.

| Workflow | Intended responsibility |
|---|---|
| [`build.yml`](.github/workflows/build.yml) | Compile and check emulator builds |
| [`unit-tests.yml`](.github/workflows/unit-tests.yml) | Run component-level automated tests |
| [`integration-tests.yml`](.github/workflows/integration-tests.yml) | Validate interactions between emulator modules |
| [`sanitizers.yml`](.github/workflows/sanitizers.yml) | Check memory and undefined-behavior issues |
| [`release.yml`](.github/workflows/release.yml) | Automate release preparation and build artifacts |

[View GitHub Actions](https://github.com/chasewright12/gbemu/actions) after the workflows are pushed. A passing local test suite is not the same as a successful CI run.

## 🧠 How it works

The emulator operates through a centralized execution loop that coordinates the CPU, memory bus, timer, PPU, and DMA controller.

During normal execution, the CPU executes an instruction and reports the number of elapsed cycles. During DMA transfers, CPU instruction execution is temporarily suspended while the remaining hardware components continue advancing.

The execution loop also accounts for CGB double-speed mode, maintaining the PPU's dot frequency independently of the CPU clock frequency.

### CGB VRAM DMA (GDMA/HDMA)

The Game Boy Color introduces a dedicated VRAM DMA controller that allows data transfers into video memory without requiring the CPU to copy each byte individually.

The DMA controller is implemented as a separate hardware module in `src/dma/`, integrated with the memory bus, PPU, and main execution loop.

| Register | Address | Description |
|---|---|---|
| HDMA1 | `0xFF51` | Source address high byte |
| HDMA2 | `0xFF52` | Source address low byte |
| HDMA3 | `0xFF53` | Destination address high byte |
| HDMA4 | `0xFF54` | Destination address low byte |
| HDMA5 | `0xFF55` | Transfer length, mode, and status |

Two transfer modes are currently supported:

- **GDMA (General Purpose DMA):** Transfers all requested blocks consecutively.
- **HDMA (HBlank DMA):** Transfers one 16-byte block when the PPU enters HBlank on a visible scanline.

During DMA stalls, the CPU stops executing instructions while the timer and PPU continue advancing.

**Progressive DMA:** The implementation transfers one byte every two PPU dots. Each 16-byte block takes 32 dots (32 normal-speed or 64 double-speed CPU T-cycles). Exact bus arbitration and instruction-level synchronization remain incomplete.

### Memory bus

The Game Boy CPU sees a single 64 KB address space, but each range of addresses is a different piece of hardware. The memory bus (`mem_read` / `mem_write`) translates each address to the right region:

| Range | Region |
|---|---|
| `0x0000`–`0x7FFF` | Cartridge ROM |
| `0x8000`–`0x9FFF` | VRAM (two banks on Color) |
| `0xA000`–`0xBFFF` | Cartridge RAM / RTC registers (depending on controller) |
| `0xC000`–`0xDFFF` | WRAM (eight banks on Color) |
| `0xE000`–`0xFDFF` | Echo RAM (mirror of WRAM) |
| `0xFE00`–`0xFE9F` | OAM (sprites) |
| `0xFEA0`–`0xFEFF` | Unusable region |
| `0xFF00`–`0xFF7F` | I/O registers |
| `0xFF80`–`0xFFFE` | HRAM |
| `0xFFFF` | Interrupt enable register |

### Cartridge and memory bank controllers

Cartridge access is handled through a separate cartridge interface in `src/cartridge/`. The interface identifies the controller from the ROM header and dispatches reads and writes to the appropriate implementation.

- **MBC1:** ROM bank selection and switchable external RAM banks.
- **MBC3:** ROM bank selection, RAM bank selection, and RTC register selection/latching support.
- **MBC5:** 9-bit ROM bank selection and switchable RAM banks, with rumble-cartridge type recognition.

The cartridge controller maps the selected ROM or RAM bank into the CPU's address space. Battery-backed RAM persistence and complete RTC behavior are separate features and are not yet considered complete.

### CPU

The CPU uses the registers `A`, `F`, `B`, `C`, `D`, `E`, `H`, `L`, plus `SP` and `PC`. The `F` register holds the flags:

| Bit | Flag | Meaning |
|:---:|---|---|
| 7 | `Z` | Zero |
| 6 | `N` | Subtraction |
| 5 | `H` | Half-carry |
| 4 | `C` | Carry |

`cpu_step` first services any pending interrupt, then fetches an opcode, decodes it, executes it, and returns the cycles spent. Most opcodes are decoded from their bit patterns instead of one `case` each, which keeps the decoder compact.

### Timer

`DIV` is the high byte of a 16-bit counter that increments every cycle. `TIMA` increments when a selected bit of that counter falls from 1 to 0, and the `TAC` register chooses which bit (four frequencies, from 4096 Hz to 262144 Hz). When `TIMA` overflows it reloads from `TMA` and requests an interrupt. Writing to `DIV` or `TAC` can also make `TIMA` tick, as on the real hardware.

### PPU

Each scanline lasts 456 dots and each frame contains 154 scanlines (144 visible and 10 VBlank), totaling 70,224 dots.

| Mode | Name | Function |
|---|---|---|
| 0 | HBlank | Horizontal blanking and HDMA triggering |
| 1 | VBlank | Vertical blanking |
| 2 | OAM Scan | 80-dot sprite selection period |
| 3 | Drawing | Pixel fetching, buffering and composition |

The renderer uses a 16-pixel Background FIFO and an 8-pixel Object FIFO. The background fetcher advances through tile, low-byte, high-byte and push stages, using a dot-based state machine. It stalls when the FIFO cannot accept eight more pixels. CGB tile attributes preserve palette, VRAM bank, X/Y flip and priority bits.

The sprite fetcher uses a six-dot base timing model. The Pixel Priority Mixer resolves Background and Object visibility, then the PPU resolves palette colors and writes the framebuffer. Mode 3 duration varies with the pipeline's stalls and alignment. CPU VRAM/OAM access is restricted according to PPU mode. STAT and VBlank interrupts, LCD transitions, and HBlank DMA synchronization are implemented with remaining timing limitations.

## 🎮 ROM Compatibility

| ROM | Platform | Category | Recorded status |
|---|---|---|---|
| Blargg CPU Instructions | DMG / CGB | CPU test | 11 individual ROMs previously passed |
| dmg-acid2 | DMG | Graphics test | Previously reported passing |
| cgb-acid2 | CGB | Graphics test | Validation pending |
| Tetris | DMG | Commercial | Previously tested |
| Pokémon Gold Version | DMG / CGB | Commercial | Previously playable |
| Donald Duck - Goin' Quackers | CGB | Commercial | Earlier screenshot available; revalidation pending |
| Rayman | CGB | Commercial | Earlier graphical issues; revalidation pending |

These are historical observations, not a fresh compatibility certification of the current build.

## ⚠️ Known Limitations

### Graphics and timing

- Progressive OAM scan is implemented as a module; full pipeline and DMA interaction timing still need regression validation.
- Sprite fetch timing uses a simplified six-dot model.
- Exact Mode 3 penalties and dot-level bus arbitration remain incomplete.
- CGB Palette RAM auto-increment on blocked Mode 3 writes requires hardware-accuracy review.
- Full CGB compatibility is not guaranteed.

### DMA and core hardware

- Progressive OAM DMA is not implemented.
- VRAM DMA synchronization remains instruction-granular in parts of the execution loop.
- Legacy HDMA and PPU integration tests need updating.
- Additional CPU, timer and hardware edge-case validation is needed.

### Audio and cartridge support

- The APU register core is tested, but bus and DIV integration, channel waveform generation, mixing, resampling and SDL2 audio playback are not yet validated.
- Wave RAM access during playback and length-counter timing quirks require further hardware tests.
- Battery-backed RAM persistence and save files are not implemented.
- Complete MBC3 RTC behavior and broader cartridge compatibility remain unfinished.

## 🗺️ Development Roadmap

### CPU and core hardware

- [x] ROM loading and header parsing
- [x] Memory bus
- [x] CPU instruction set and CB-prefixed instructions
- [x] Interrupt handling and timer
- [x] Blargg CPU instruction tests (previous validation)
- [ ] Extended instruction timing and hardware edge-case validation

### Picture Processing Unit

- [x] DMG Background, Window and Object rendering
- [x] STAT and VBlank interrupts
- [x] Background FIFO and Background Fetcher
- [x] Object FIFO and Sprite Fetcher
- [x] Pixel Priority Mixer
- [x] Sprite Pipeline Integration
- [x] CGB Palette RAM and Tile Attributes
- [x] CGB OPRI and master priority
- [x] Progressive OAM Scan module (20 tests)
- [ ] Full OAM scan pipeline timing validation
- [ ] Variable Sprite Fetch Penalties
- [ ] Hardware-accurate Mode 3 timing
- [ ] Palette RAM Mode 3 auto-increment accuracy
- [ ] CGB Acid2 validation
- [ ] Extended PPU timing validation

### DMA controllers

- [x] Progressive GDMA and HBlank DMA
- [x] CPU suspension during active blocks
- [x] VRAM bank selection and HDMA cancellation
- [ ] Legacy HDMA test updates
- [ ] Progressive OAM DMA
- [ ] DMA bus arbitration and timing edge cases

### Cartridge controllers

- [x] MBC1, MBC3 and MBC5 bank switching
- [ ] Battery-backed RAM persistence
- [ ] Save file management
- [ ] Complete MBC3 RTC behavior

### Audio Processing Unit

- [x] APU core and NR10–NR52 register interface
- [x] Power control, channel status, DAC and trigger behavior
- [x] Basic length counters and Wave RAM
- [x] 30 passing APU core tests
- [x] Frame sequencer, pulse, wave, noise and mixer module files prepared
- [x] Pulse, wave, noise and mixer test files prepared
- [ ] Memory bus integration validation
- [ ] DIV-synchronized frame sequencer
- [ ] Volume envelope and frequency sweep
- [ ] Pulse channels 1 and 2 waveform validation
- [ ] Wave channel playback validation
- [ ] Noise channel and LFSR validation
- [ ] Stereo mixer validation
- [ ] Audio resampling, buffering and SDL2 output
- [ ] Audio hardware test ROMs

### Testing and infrastructure

- [x] Native C test executables
- [x] pytest and ctypes integration
- [x] Automatic source discovery in updated test harnesses
- [x] PPU regression tests
- [x] Exhaustive pixel priority validation
- [x] 180 passing tests across 13 suites
- [ ] Controller hardware revalidation
- [ ] Unified test runner
- [x] Five GitHub Actions workflow files prepared locally
- [ ] Verify CI and release workflow execution
- [ ] AddressSanitizer and UndefinedBehaviorSanitizer validation
- [ ] Mooneye Test Suite integration

### Additional features

- [x] SDL2 window and PNG screenshots
- [x] Keyboard and SDL2 controller input
- [x] DualShock 4 USB support (previous validation)
- [ ] Boot ROM support
- [ ] Save states
- [ ] Debugger
- [ ] Tile, palette and OAM viewers
- [ ] Serial link emulation

## 🤝 Contributing

Since this is a learning project, I'm especially happy to receive:

- Explanations of things I got wrong or implemented in a roundabout way
- Pointers to good resources about the Game Boy hardware
- Bug reports and suggestions

Feel free to open an issue or a pull request. Please keep in mind that I'm doing most of the implementation myself on purpose, so I may prefer to discuss a fix before merging a large change.

## ⚖️ Legal notice

This project is an emulator and is intended to contain no commercial ROMs or proprietary Nintendo code. Use lawfully obtained test ROMs, homebrew, or cartridge dumps where permitted by applicable law. Do not distribute copyrighted ROMs without authorization.

*Game Boy is a trademark of Nintendo. This project is not affiliated with or endorsed by Nintendo.*

## 📚 References

- [Pan Docs](https://gbdev.io/pandocs/): the main hardware reference
- [Opcode table](https://gbdev.io/gb-opcodes/optables/)
- [gb-test-roms](https://github.com/retrio/gb-test-roms): Blargg's test ROMs
- [dmg-acid2](https://github.com/mattcurrie/dmg-acid2): PPU test ROM
- [Gameboy Doctor](https://github.com/robert/gameboy-doctor): CPU log comparison tool
- [SameBoy](https://github.com/LIJI32/SameBoy) and [Gambatte](https://github.com/sinamas/gambatte): reference emulators

- [Game Boy: Complete Technical Reference](https://gekkio.fi/files/gb-docs/gbctr.pdf)
- [Mooneye Test Suite](https://github.com/Gekkio/mooneye-test-suite)
- [CGB Acid2](https://github.com/mattcurrie/cgb-acid2)
- [GBDev](https://gbdev.io/)
- [SDL2 Documentation](https://wiki.libsdl.org/SDL2/FrontPage)
- [pytest Documentation](https://docs.pytest.org/)
- [Pan Docs — Audio](https://gbdev.io/pandocs/Audio.html)
- [GitHub Actions Documentation](https://docs.github.com/en/actions)
- [Mermaid Documentation](https://mermaid.js.org/)
- [Python ctypes Documentation](https://docs.python.org/3/library/ctypes.html)

## 📄 License

Distributed under the MIT License. See the `LICENSE` file for more details.

---

<div align="center">

<a href="https://github.com/chasewright12">
  <img src="https://images.weserv.nl/?url=github.com/chasewright12.png&w=200&h=200&fit=cover&mask=circle" width="150" alt="Lucas Marques">
</a>

### Lucas Marques

Brazilian student passionate about programming and computer science.  
I build software on the side and I'm learning how computers work by creating this emulator from scratch.

[![GitHub](https://img.shields.io/badge/GitHub-chasewright12-181717?style=flat-square&logo=github)](https://github.com/chasewright12)  
[![LinkedIn](https://img.shields.io/badge/LinkedIn-lucasmarquesdev-0A66C2?style=flat-square&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/lucasmarquesdev/)

**A Brazilian open-source project.**  
If you like the project or learned something from it, consider giving it a star!

</div>
