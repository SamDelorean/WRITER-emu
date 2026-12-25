# SPDX-License-Identifier: BSD-3-Clause
"""Writer (akwriter) launch backend: command-line + isolated session state.

Unlike AS3K's backend.py, there is no Flash/applet composition here -- Writer
loads a standard MAME ROM set (akt_writer_v3.70_m27c801.bin + PIC16C54C dump)
by exact file name under -rompath, same as any other MAME driver. "Choosing a
boot ROM" means copying the chosen file to that exact expected name, which
install_main_rom() below does; the PIC dump is never swapped (it is treated as
fixed, paired hardware, not a user-selectable image).
"""
from __future__ import annotations

import hashlib
import os
import shutil
import signal
import subprocess
import sys
from pathlib import Path

ROOT = Path(os.environ.get("WRITER_EMU_ROOT", str(Path(__file__).resolve().parents[2])))
MACHINE = "akwriter"
MAIN_ROM_NAME = "akt_writer_v3.70_m27c801.bin"
PIC_ROM_NAME = "writer_instructor_pic16c54c_u11.bin"


class FormatError(ValueError):
    pass


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def default_rompath() -> str:
    value = os.environ.get("WRITER_ROMPATH")
    if value:
        return value
    return str(ROOT / "roms")


def rom_dir() -> Path:
    d = Path(default_rompath()) / MACHINE
    d.mkdir(parents=True, exist_ok=True)
    return d


def install_main_rom(chosen_path) -> Path:
    """Copy a user-chosen ROM image to the exact file name MAME expects for
    the main EPROM (akt_writer_v3.70_m27c801.bin). Overwrites any previous
    choice; MAME itself will warn (not fail) on a checksum mismatch against
    the verified dump, which is the intended behavior for testing new/own
    ROM builds, per the user's own design decision for this installation."""
    src = Path(chosen_path).expanduser().resolve()
    if not src.is_file():
        raise FormatError(f"No es un archivo: {src}")
    dest = rom_dir() / MAIN_ROM_NAME
    shutil.copyfile(src, dest)
    return dest


def rom_status() -> dict:
    d = rom_dir()
    out = {}
    for name in (MAIN_ROM_NAME, PIC_ROM_NAME):
        p = d / name
        out[name] = dict(present=p.is_file(),
                          size=p.stat().st_size if p.is_file() else None,
                          sha256=sha256(p) if p.is_file() else None)
    return out


def sram_persist_file(state) -> Path:
    """Where the SRAM (C0000-FFFFF, 256 KiB) persists between runs.

    -nvram_directory is wired into emulator_command() but the akwriter
    driver has no NVRAM_HANDLER, so MAME's generic mechanism is a no-op
    here: it never actually saved or restored anything. Persistence has
    to go through the driver's own opt-in hooks instead: WRITER_SRAM_IMAGE
    loads this file into SRAM at machine_start(), and WRITER_MEM_DUMP_FILE
    writes it back out on MACHINE_NOTIFY_EXIT (every exit, not just
    diagnostic -seconds_to_run runs). Lives under the nvram/ subdir
    emulator_command() already creates per state.
    """
    directory = Path(state).expanduser().absolute() / "nvram"
    directory.mkdir(parents=True, exist_ok=True)
    return directory / "sram_c0000.bin"


def sram_override_marker(state) -> Path:
    """Where the chosen experimental-SRAM path is remembered across app
    relaunches (not just within one running session)."""
    return Path(state).expanduser().absolute() / "nvram" / "sram_override_path.txt"


def read_sram_override(state) -> Path | None:
    marker = sram_override_marker(state)
    if not marker.is_file():
        return None
    saved = Path(marker.read_text(encoding="utf-8").strip())
    return saved if saved.is_file() else None


def write_sram_override(state, path) -> None:
    marker = sram_override_marker(state)
    marker.parent.mkdir(parents=True, exist_ok=True)
    marker.write_text(str(Path(path).expanduser().absolute()), encoding="utf-8")


def clear_sram_override(state) -> None:
    sram_override_marker(state).unlink(missing_ok=True)


def runtime_environment(state=None, control_file=None, frame_png_file=None,
                        sram_image=None) -> dict:
    env = dict(os.environ)
    for key in list(env):
        if key.startswith("WRITER_TEST_") or key.startswith("WRITER_TRACE_"):
            env.pop(key)
    # Measured hardware memory map (multimetro, U21/74139) + ROM A19 XOR A18.
    # Sin esto el firmware no encuentra la app SHELL en la SRAM fria y muestra
    # "Missing Application BIOS, 0x203B" tras un Master Reset. Confirmado en
    # Vontar 2026-12-01 (ver docs/BLOCKER_MISSING_APPLICATION_BIOS_STATE_20261201.md,
    # commit 477079a): con estas dos variables el SHELL se arma solo, sin
    # necesitar ninguna imagen de SRAM precargada.
    env.setdefault("WRITER_REAL_MEMMAP", "1")
    env.setdefault("WRITER_ROM_A19_XOR_A18", "1")
    if state is not None:
        sram_file = sram_persist_file(state)
        if sram_image is not None:
            # Experimental override (Archivo -> Cargar imagen de SRAM...):
            # boot from this file instead of the persisted one, for this
            # session only. The normal persisted file is left untouched as
            # the load source, but WRITER_MEM_DUMP_FILE below still points
            # at it (not at sram_image), so a crashed/garbage experiment
            # never overwrites the known-good saved state on exit.
            env["WRITER_SRAM_IMAGE"] = str(sram_image)
        # Load last session's SRAM if we have one; a first run / fresh state
        # has none yet, so it boots cold (Master Reset screen) as before.
        elif sram_file.is_file() and "WRITER_SRAM_IMAGE" not in env:
            env["WRITER_SRAM_IMAGE"] = str(sram_file)
        # Always arrange to save it back on exit (MACHINE_NOTIFY_EXIT),
        # overwriting the same file, so the next launch picks up where
        # this session left off.
        env.setdefault("WRITER_MEM_DUMP_FILE", str(sram_file))
        env.setdefault("WRITER_MEM_DUMP_BASE", "c0000")
        env.setdefault("WRITER_MEM_DUMP_LEN", "40000")
    if control_file is not None:
        env["WRITER_UI_CONTROL_FILE"] = str(control_file)
    if frame_png_file is not None:
        env["WRITER_UI_FRAME_PNG_FILE"] = str(frame_png_file)
    return env


def emulator_command(state, rompath=None, headless=False, seconds=None,
                     autoboot_script=None):
    state = Path(state).expanduser().absolute()
    state.mkdir(parents=True, exist_ok=True)
    core_name = "writer.exe" if sys.platform == "win32" else "writer"
    command = [str(ROOT / core_name), MACHINE,
               "-rompath", str(rompath or default_rompath()),
               "-skip_gameinfo", "-noreadconfig", "-noconfirm_quit", "-noautosave"]
    for flag, subdir in (("-cfg_directory", "cfg"), ("-nvram_directory", "nvram"),
                        ("-state_directory", "states"), ("-snapshot_directory", "snap"),
                        ("-diff_directory", "diff"), ("-input_directory", "input")):
        directory = state / subdir
        directory.mkdir(exist_ok=True)
        command += [flag, str(directory)]
    if headless:
        command += ["-video", "none", "-sound", "none", "-nothrottle"]
    if autoboot_script is not None:
        command += ["-autoboot_delay", "2", "-autoboot_script", str(Path(autoboot_script).resolve())]
    if seconds is not None:
        if seconds <= 0:
            raise FormatError("Invalid duration")
        command += ["-seconds_to_run", str(seconds)]
    return command


def run_process(command, state, env):
    if "-video" in command and command[command.index("-video") + 1] == "none":
        env = dict(env, SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy", QT_QPA_PLATFORM="offscreen")
    log = Path(state) / "emulator.log"
    process = None
    handlers = {}

    def stop(signum, _frame):
        if process is not None and process.poll() is None:
            process.terminate()
        raise KeyboardInterrupt

    try:
        for sig in (signal.SIGINT, signal.SIGTERM):
            handlers[sig] = signal.signal(sig, stop)
        with log.open("ab") as output:
            process = subprocess.Popen(command, cwd=state, env=env, stdout=output,
                                       stderr=subprocess.STDOUT)
            return process
    except BaseException:
        for sig, previous in handlers.items():
            signal.signal(sig, previous)
        raise


def persistent_state_dir(state_root=None) -> Path:
    root = Path(state_root or os.environ.get("XDG_DATA_HOME", str(Path.home() / ".local" / "share")))
    state = root / "writer" / "session"
    state.mkdir(parents=True, exist_ok=True)
    return state


def persistent_run(control_file, frame_png_file, autoboot_script, state_root=None,
                   headless=False, rompath=None, seconds=None, sram_image=None):
    """Launch, with session-lock, the one interactive persistent instance the
    GTK frontend drives (NVRAM/config kept across relaunches, unlike
    temporary diagnostic runs). Returns the live subprocess.Popen."""
    state = persistent_state_dir(state_root)
    lock = (state / "session.lock").open("a")
    if sys.platform == "win32":
        import msvcrt
        try:
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError as exc:
            raise FormatError("A Writer session is already open") from exc
    else:
        import fcntl
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise FormatError("A Writer session is already open") from exc
    log = state / "emulator.log"
    if log.exists():
        archive = state / ("emulator-" + str(os.stat(log).st_mtime_ns) + ".log")
        log.rename(archive)
    env = runtime_environment(state, control_file, frame_png_file, sram_image=sram_image)
    command = emulator_command(state, rompath, headless, seconds, autoboot_script)
    if "-nothrottle" in command:
        # Matches AS2K/AS3K's own start_core() override (same fix already
        # proven there for this exact symptom): -nothrottle lets MAME spin
        # as fast as the single CPU core allows, which on this hardware
        # starves the GTK frontend of cycles and makes the whole session
        # feel slow/unresponsive (ESC+Z chord, menu clicks). Run at real
        # time instead; -video none/-sound none (headless, no MAME window)
        # are kept as-is.
        command.remove("-nothrottle")
        command.append("-throttle")
    process = run_process(command, state, env)
    process._writer_session_lock = lock  # keep the fd alive for the lock's lifetime
    return process
