# ROM and firmware provenance

None of these files are distributed with the emulator. Each was dumped by
the project owner from a physical AKT Inc. "The Writer / Writer Instructor"
unit and is the user's own responsibility to provide.

| File                                   | Contents                         | Size        | SHA-1                                     |
| --------------------------------------- | --------------------------------- | ----------- | ------------------------------------------ |
| `akt_writer_v3.70_m27c801.bin`           | Main system firmware, v3.70       | 1048576 B   | `6bd0691f96c7987b2e266e220834bf4d7e3e22b4` |
| `ks0066_f05.bin`                        | KS0066 F05 LCD character ROM      | 4096 B      | `0196e871584ee5d370856e7307c0f9d1466e3e51` |
| `writer_instructor_pic16c54c_u11.bin`    | PIC16C54C (U11) keyboard/power MCU | 1024 B      | `2259c2c463d35730ea2b80caa8bf970d677ca287` |

The PIC16C54C dump was read three times on the programmer
(`..._read01/02/03.bin`) and all three reads were byte-identical before it
was accepted as the working dump.

## How to provide them

Place the three files above in your ROM path (see `BUILDING.md`), named
exactly as shown. The driver will refuse to run (`-verifyroms`) without the
first two; the PIC dump is required for the keyboard and power-on
handshake to work at all.
