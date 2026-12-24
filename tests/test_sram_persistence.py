#!/usr/bin/env python3
"""Unit tests for the SRAM persistence and experimental-image override in
src/frontend/writer_session.py. Does not need MAME or a ROM: it only
exercises the plain-Python state-file logic.
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from frontend import writer_session as backend  # noqa: E402


def test_persisted_sram_round_trip() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        state = backend.persistent_state_dir(tmp)
        env = backend.runtime_environment(state)
        assert "WRITER_SRAM_IMAGE" not in env  # nothing persisted yet
        assert env["WRITER_MEM_DUMP_FILE"] == str(backend.sram_persist_file(state))

        sram_file = backend.sram_persist_file(state)
        sram_file.write_bytes(b"\xab" * 0x40000)

        env = backend.runtime_environment(state)
        assert env["WRITER_SRAM_IMAGE"] == str(sram_file)


def test_experimental_override_does_not_touch_persisted_file() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        state = backend.persistent_state_dir(tmp)
        experiment = Path(tmp) / "experiment.bin"
        experiment.write_bytes(b"\xcd" * 0x40000)

        env = backend.runtime_environment(state, sram_image=experiment)
        assert env["WRITER_SRAM_IMAGE"] == str(experiment)
        assert env["WRITER_MEM_DUMP_FILE"] == str(backend.sram_persist_file(state))
        assert env["WRITER_MEM_DUMP_FILE"] != str(experiment)


def test_override_marker_round_trip() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        state = backend.persistent_state_dir(tmp)
        experiment = Path(tmp) / "experiment.bin"
        experiment.write_bytes(b"\x00" * 0x40000)

        assert backend.read_sram_override(state) is None
        backend.write_sram_override(state, experiment)
        assert backend.read_sram_override(state) == experiment
        backend.clear_sram_override(state)
        assert backend.read_sram_override(state) is None


if __name__ == "__main__":
    test_persisted_sram_round_trip()
    test_experimental_override_does_not_touch_persisted_file()
    test_override_marker_round_trip()
    print("OK")
