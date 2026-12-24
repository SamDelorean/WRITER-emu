# Development notes

This branch holds the reverse-engineering log, the diagnostic driver
build, and the one-off research scripts used to get WRITER-emu to its
current state on `main`. None of it is needed to build or run the
emulator; it is kept for anyone who wants to see how a finding was
reached, or to pick a dead end back up.

- `docs/`: ~85 dated log entries (`.md`/`.txt`/`.tsv`), one per
  investigation session, covering the keyboard matrix trace, the memory
  map and ROM A19 work, the PIC/Z180 handshake, the Send/IR protocol,
  and more.
- `tools/`: the Python search/disassembly scripts (`buscar_*.py`,
  `z180dis.py`, the Send IR decoder) and the Ghidra analysis scripts
  used while working through the ROM.

**Translation status:** these files are still in the original Spanish
they were written in. Translating all of them to English is a
substantial separate job (the log alone is roughly 60,000 words) and has
not been done yet; `main`'s `docs/hardware-map.md` and `provenance.md`
already carry the English summary of what these notes found.
