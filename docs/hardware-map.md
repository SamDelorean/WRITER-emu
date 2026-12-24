# Hardware, as reverse-engineered

Everything below was established by continuity-tracing the physical board
with a multimeter and cross-checking it against firmware behavior observed
in the emulator, not guessed from the ROM alone.

## Core

- CPU: Zilog Z8S180, PHI = 3.072 MHz (XTAL/2; the earlier 6.144 MHz
  assumption was wrong and measurably too fast).
- Main ROM: M27C801 EPROM, 1 MiB, firmware v3.70.
- SRAM: two K6X1008C2D devices, 256 KiB total, battery-backed.
- LCD: 40-column, 4-row character display driven by two KS0066
  controllers.
- Keyboard: 8x16 matrix, read through two 74VHC244 buffers and a 74HC138
  row decoder.
- PIC16C54C (U11), 32.768 kHz: handles power-on sequencing and part of the
  keyboard/reset handshake with the Z180; see "PIC/Z180 interconnect"
  below.

## Measured physical memory map (`WRITER_REAL_MEMMAP=1`)

The firmware's own self-relocation (it copies ROM 0000-2FFF to physical
C0000 with an LDIR and continues executing from there) only makes sense if
SRAM sits at C0000, not at the 40000-7FFFF window an earlier, unverified
map had assumed:

| Physical (Z180) | Contents |
| ---------------- | -------- |
| 00000-BFFFF       | ROM      |
| C0000-FFFFF       | SRAM (256 KiB) |

## ROM address line A19 (`WRITER_ROM_A19_XOR_A18=1`)

With the plain physical map above, the firmware's own "find the SHELL
application" scanner (ROM routine at `0x20FF`, called from the Master
Reset path at `0x2560`) looks at file offset `0x40000` and finds nothing
usable there — ROM bytes `37 22 FF 00`, not the `3C 5A` block-header
signature every real application block in the dump starts with (there are
21 such blocks, 20 of them in `C0000-E0800`, including one literally named
`SHELL` at file offset `C0014`).

Feeding ROM address line A19 through an XOR with A18 before it reaches the
EPROM moves the scanner's fixed read window from `0x40000` into
`0xC0000`, exactly where those blocks live. With `WRITER_REAL_MEMMAP=1
WRITER_ROM_A19_XOR_A18=1` and a cold (zeroed) SRAM, the firmware finds and
installs `SHELL` itself after a Master Reset — it reaches the normal
"F1 Available ... F8 Available" screen instead of
`Missing Application BIOS, 0x203B`. No SRAM image needs to be preloaded;
the firmware does this initialization on its own, the way the physical
machine does.

This does create one open question: measured continuity on U5 currently
puts pin 13 (4B) at GND, which would mean A19 is *not* inverted on the
real board. That measurement has not been double-checked against this
result; it is the one loose end in an otherwise working memory map.

## PIC/Z180 interconnect

- PIC RA2 -> Z180 `/INT1`
- PIC RB0 -> Z180 ASCI1 `RXA1`
- PIC RB7 samples Z180 `TXA1`
- PIC RB1 samples Z180 `/HALT` (including the Z180's `SLP` state)
- PIC RB2 defaults high in the emulator as the idle J1 line level; the
  real idle voltage has not been measured yet
- PIC RB3 is wired to U9 pin 11 (2A1); which keyboard matrix column that
  corresponds to, and the rest of the U8/U9/U10 wiring, is still untraced

## Keyboard

- Row decoder: U19 (74HC138). Select lines A/B/C map to Z180 A1/A6/A7;
  `/G2B`/`G1` map to Z180 `/IORQ`/`E`. This reproduces, without any
  emulator behavior change, the already-known firmware port map
  (`0x40/0x80/0x82/0xC0/0xC2`).
- Translation table: a 128-entry key dispatch table at ROM `0x0964`
  (4 bytes/entry: handler pointer, base byte, Shift/alternate byte),
  driven by the matrix scanner at `0x0BE2` and the modifier sampler at
  `0x0B64` through a FIFO dispatcher at `0x0D55`.
- Master Reset: hold **ESC + Z** at power-on, then enter the password
  **ACE135** to continue. Confirmed both in the emulator and directly on
  the physical unit.

## Application storage ("Missing Application BIOS")

- Directory table lives in RAM at `D0BB`; an empty descriptor at index
  `0x12` (`D0DF=0000`) is what the firmware's fatal handler at `0x1FF7`
  (reached from `0x203B`) reports as "Missing Application BIOS".
- Descriptors are built by a block scanner (ROM `0x2206`) that reads the
  current CBR, computes a window with `0x1064`, and checks for a
  `[16-bit length][3C 5A][flags]` header; flag bits 0-2 enable directory
  indices `0x11`, `0x12` and `0x13` (handlers at `0x21CD`, `0x21E0`,
  `0x21F3`).
