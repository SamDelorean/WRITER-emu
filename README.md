# WRITER-emu

An emulator for the AKT Inc. "The Writer / Writer Instructor" portable word
processor (firmware v3.70). It is built on [MAME](https://www.mamedev.org/)
and wrapped in a small GTK window with a menu bar, an LCD view and
on-screen function keys.

WRITER-emu runs the original firmware on an emulated Zilog Z8S180 with the
40x4 character LCD, the 8x16 keyboard matrix, the PIC16C54C power/keyboard
controller, and battery-backed SRAM.

## Status

The firmware boots to its normal function-key screen after a Master Reset
(hold **ESC + Z** at power-on, then enter the password **ACE135**), with
the measured hardware memory map and the ROM A19 fix both in place — see
`docs/hardware-map.md`. The keyboard matrix and PIC/Z180 handshake are
mostly traced and working; a few individual matrix columns and the exact
idle voltage of one PIC line are still unconfirmed. There is no packaged
release yet; see `docs/BUILDING.md` to build and run it from source.

## Files you must provide

ROMs and firmware are not distributed with WRITER-emu and are your own
responsibility. See `docs/provenance.md` for the exact files, sizes and
checksums the emulator expects.

## Using the emulator

Start it with `scripts/writer-launcher` (see `docs/BUILDING.md`). From the
menu bar:

- **File > Open boot ROM...** installs a firmware image.
- **File > Load SRAM image (experimental)...** / **Back to normal
  memory** switch between the persisted machine state and an experimental
  SRAM image, for testing. Both choices are remembered the next time you
  open the emulator.
- **Machine > Reset** / **Unlock boot (ESC+Z)** send a soft reset or the
  Master Reset key chord to the running machine.

Machine state (the 256 KiB of battery-backed SRAM) is saved on exit and
restored the next time you open the emulator, the same way the real
machine's battery-backed RAM keeps its contents when it is turned off.

## Development notes

The reverse-engineering log, diagnostic driver build and one-off test
tools used to get here live on the `notes` branch, not on `main`.

## License

GNU GPL v2 or later (see `LICENSE`). `src/writer.cpp` keeps the BSD-3
copyright header MAME itself requires for driver files.

## About

Written by Samuel Corona — [samuelcorona.ing](https://samuelcorona.ing)
