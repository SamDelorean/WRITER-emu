# Building from source

There is no packaged release yet (see the main README). To build:

1. Get a MAME source tree that includes `src/mame/akt/writer.cpp` from
   this repository (copy or symlink it into the matching path of your
   MAME checkout).
2. Build the `akwriter` target the way you would build any other MAME
   driver (`make SUBTARGET=akwriter` or your platform's equivalent).
3. Provide the three ROM/firmware files listed in `provenance.md`, in a
   ROM path MAME can see (`-rompath`, or `$WRITER_ROMPATH` if you use
   `scripts/writer-launcher`).
4. Run with the measured hardware memory map and the ROM A19 fix (see
   `hardware-map.md` for why both are needed):

   ```sh
   WRITER_REAL_MEMMAP=1 WRITER_ROM_A19_XOR_A18=1 \
     ./writer akwriter -rompath /path/to/roms
   ```

## GTK frontend

`src/frontend` is a small GTK3 window (menu bar, LCD view, on-screen
function keys) that launches and talks to the MAME core underneath it.
Requires Python 3, PyGObject with GTK 3 (`python3-gi`, `gir1.2-gtk-3.0`).

```sh
scripts/writer-launcher
```

launches it, with `$WRITER_ROMPATH` defaulting to `roms/` next to the
script.

## Persistence

SRAM (256 KiB, physical `C0000-FFFFF`) is saved to
`$XDG_DATA_HOME/writer/session/nvram/sram_c0000.bin` on exit and reloaded
from there the next time the frontend starts, so the machine's state
survives closing and reopening the app. **File -> Load SRAM image
(experimental)...** lets you boot from a different 256 KiB image instead,
for testing; the normal persisted file is never overwritten by an
experimental session, and **File -> Back to normal memory** returns to it.
Both choices are remembered across restarts of the app.
