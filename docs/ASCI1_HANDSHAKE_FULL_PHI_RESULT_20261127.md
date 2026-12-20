# ASCI1 handshake test with full-PHI clock — 2026-11-27

## Test configuration

- Existing executable: `/home/spc/projects/WRITER_INSTRUCTOR/diag/writerdiag`
- SHA-256: `9b549ca53b147293b4f8b83ee0560a8ee28f6e03bc023ee4cec7cc3e586642d8`
- Machine: `akwriter`
- ROM path: `/home/spc/projects/WRITER_INSTRUCTOR/roms`
- Emulated duration: 20 seconds (reported average speed 100%)
- Environment: `WRITER_TEST_ASCI1_FULL_PHI=1`, `WRITER_TEST_ASCI1_CLOCK_TRACE=1`
- PIC reset behavior: enabled; no reset suppression variable was set.

## Observations

- ASCI1 trace repeatedly confirms effective clock `3,072,000 Hz`, full-PHI mode.
- 10 `/RESET ASSERT` events and 10 `/RESET CLEAR` events were logged during the run; the final reset assertion occurred at 19.881348 s, at the end of the run.
- The diagnostic log contains 10 `PIC RB0/TX=0` and 9 `PIC RB0/TX=1` messages.
- Final Z180 state: `PC=0639`, `SP=CFFC`, `D011=0000`, `D013=0000`.
- No explicit RDRF, RDR1, or decoded ASCI1 receive-byte events are present in this log.
- Process reported `Average speed: 100.00% (19 seconds)`; the wrapper captured a normal run and the diagnostic output files were written.

## Result

The full-PHI clock selection is active, but this run does **not** demonstrate a successful PIC-to-Z180 handshake. The final PC (`0x0639`) is inside the ROMs