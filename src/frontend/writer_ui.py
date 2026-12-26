# SPDX-License-Identifier: BSD-3-Clause
"""Writer (akwriter) GTK3 front-end.

This is a fresh, self-contained window -- NOT a subclass of AS2K's
AS2KWindow. Writer has no PC/printer/IR/Send/payload concepts (confirmed:
writer.cpp models none of those), its keyboard is an 8x16 matrix addressed
by (port tag, bit) rather than AS2K's named virtual keys, and its LCD is
mirrored as a ready-made PNG snapshot (WRITER_UI_FRAME_PNG_FILE, written by
ui_bridge_writer.lua) instead of a raw 8bpp buffer -- so AS2KWindow's
keyboard table and _poll_frame_file() do not apply and are not reused here.

Keyboard mapping is the full 8x16 matrix as committed to origin/main
(src/mame/akt/writer.cpp, commit 6d499a9, 2026-12-16): 50 positions have a
confirmed PC-key equivalent (CELL_PC, host keyboard passthrough) and are
not duplicated as on-screen buttons; the remaining confirmed-meaning
positions with no PC equivalent (F1-F8, Enter, Premium Apps, Exit) are
CELL_VIRTUAL and appear as press-and-hold buttons, matching AS2K's
_virtual_keys() pattern for non-PC keys. Dozens of other matrix positions
are left out of both tables and out of the UI: writer.cpp itself marks them
as having no assigned key / no physical legend (unconfirmed), so exposing
them would be guessing, not documented behavior.

Scope of this version: window, LCD display from the PNG mirror, the menu
bar (File/Machine/View/Settings/Help), PNG screenshot capture, MP4
recording, the full keyboard mapping above, and the "unblock stuck boot"
chord (ESC+Z) with its manual password (A C E 1 3 5 Enter).
"""
from __future__ import annotations

import getpass
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Optional

import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
gi.require_version("GdkPixbuf", "2.0")
from gi.repository import Gdk, GdkPixbuf, GLib, Gtk  # noqa: E402

from . import writer_session as b

LCD_WIDTH = 240
LCD_HEIGHT = 36
VIDEO_FPS = 25

# Full 8x16 matrix from origin/main's src/mame/akt/writer.cpp (commit
# 6d499a9, 2026-12-16), (ROW tag, bit index). CELL keeps both tables merged
# so _send_cell/_on_cell_button_* work on either without caring which.
CELL_PC = {
    "P": ("ROW0", 3), "W": ("ROW0", 5), "Q": ("ROW0", 6), "E": ("ROW0", 10),
    "O": ("ROW0", 11), "I": ("ROW0", 12), "U": ("ROW0", 13), "R": ("ROW0", 14),
    "0": ("ROW1", 3), "2": ("ROW1", 5), "1": ("ROW1", 6), "3": ("ROW1", 10),
    "9": ("ROW1", 11), "8": ("ROW1", 12), "7": ("ROW1", 13), "4": ("ROW1", 14),
    "X": ("ROW2", 5), "Z": ("ROW2", 6), "C": ("ROW2", 10),
    "COMMA": ("ROW2", 12), "M": ("ROW2", 13), "V": ("ROW2", 14),
    "COLON": ("ROW3", 3), "BACKSLASH": ("ROW3", 4), "S": ("ROW3", 5), "A": ("ROW3", 6),
    "D": ("ROW3", 10), "L": ("ROW3", 11), "K": ("ROW3", 12), "J": ("ROW3", 13), "F": ("ROW3", 14),
    "MINUS": ("ROW4", 3), "TILDE": ("ROW4", 6), "EQUALS": ("ROW4", 12), "6": ("ROW4", 13), "5": ("ROW4", 14),
    "OPENBRACE": ("ROW5", 3), "BACKSPACE": ("ROW5", 4), "TAB": ("ROW5", 6),
    "CLOSEBRACE": ("ROW5", 12), "Y": ("ROW5", 13), "T": ("ROW5", 14),
    "QUOTE": ("ROW6", 3), "ESC": ("ROW6", 6), "H": ("ROW6", 13), "G": ("ROW6", 14),
    "SLASH": ("ROW7", 3), "SPACE": ("ROW7", 4), "N": ("ROW7", 13), "B": ("ROW7", 14),
}
# Writer-only keys with a confirmed meaning but no PC equivalent -> on-screen
# buttons (AS2K's _virtual_keys() pattern). writer.cpp's own comments mark
# dozens of other positions as having no assigned key / no physical legend
# (unconfirmed); those are deliberately left out, not guessed at.
CELL_VIRTUAL = {
    "F1": ("ROW4", 5), "F2": ("ROW4", 10), "F3": ("ROW5", 10), "F4": ("ROW6", 10),
    "F5": ("ROW6", 4), "F6": ("ROW6", 12), "F7": ("ROW5", 11), "F8": ("ROW4", 11),
    "ENTER": ("ROW2", 4),  # code 0x0D = CR; physical legend unconfirmed but near-certain
    "PREMIUM_APPS": ("ROW7", 1), "EXIT": ("ROW7", 7),
}
CELL = {**CELL_PC, **CELL_VIRTUAL}

HOST_KEYVAL_TO_CELL = {
    "p": "P", "P": "P", "w": "W", "W": "W", "q": "Q", "Q": "Q", "e": "E", "E": "E",
    "o": "O", "O": "O", "i": "I", "I": "I", "u": "U", "U": "U", "r": "R", "R": "R",
    "0": "0", "2": "2", "1": "1", "3": "3", "9": "9", "8": "8", "7": "7", "4": "4",
    "x": "X", "X": "X", "z": "Z", "Z": "Z", "c": "C", "C": "C",
    "comma": "COMMA", "m": "M", "M": "M", "v": "V", "V": "V",
    "colon": "COLON", "backslash": "BACKSLASH", "s": "S", "S": "S", "a": "A", "A": "A",
    "d": "D", "D": "D", "l": "L", "L": "L", "k": "K", "K": "K", "j": "J", "J": "J", "f": "F", "F": "F",
    "minus": "MINUS", "asciitilde": "TILDE", "grave": "TILDE", "equal": "EQUALS", "6": "6", "5": "5",
    "bracketleft": "OPENBRACE", "BackSpace": "BACKSPACE", "Tab": "TAB",
    "bracketright": "CLOSEBRACE", "y": "Y", "Y": "Y", "t": "T", "T": "T",
    "apostrophe": "QUOTE", "quotedbl": "QUOTE", "Escape": "ESC", "h": "H", "H": "H", "g": "G", "G": "G",
    "slash": "SLASH", "space": "SPACE", "n": "N", "N": "N", "b": "B", "B": "B",
    "F1": "F1", "F2": "F2", "F3": "F3", "F4": "F4", "F5": "F5", "F6": "F6", "F7": "F7", "F8": "F8",
    "Return": "ENTER", "KP_Enter": "ENTER",
}

PASSWORD_HINT = "Unblocked boot: type A C E 1 3 5 + Enter manually"


def xdg_runtime_dir() -> Path:
    value = os.environ.get("XDG_RUNTIME_DIR")
    if value:
        return Path(value) / "writer"
    user = str(os.getuid()) if hasattr(os, "getuid") else getpass.getuser()
    return Path(tempfile.gettempdir()) / f"writer-{user}"


class WriterWindow(Gtk.ApplicationWindow):
    def __init__(self, app: Gtk.Application) -> None:
        super().__init__(application=app)
        self.set_title("Writer Emulator")
        self.set_border_width(0)
        # Fixed, generous default size set explicitly: do not rely on
        # natural-size negotiation from the LCD DrawingArea alone (its
        # size_request is only applied inside _build_ui()/_set_scale(),
        # and depends on realize/resize ordering that is not guaranteed
        # on every window manager). Without this the window can open
        # stuck at a tiny default size with the menu bar and LCD area
        # clipped out of view, even though both are correctly built.
        self.set_default_size(620, 420)
        self.connect("delete-event", self._on_delete_event)
        self.connect("key-press-event", self._on_host_key_press)
        self.connect("key-release-event", self._on_host_key_release)

        self.core: Optional[subprocess.Popen] = None
        # Restore whatever experimental SRAM image (if any) was chosen the
        # last time this app was open, so reopening it comes back to that
        # same state instead of silently reverting to the normal memory.
        self.sram_override: Optional[Path] = b.read_sram_override(b.persistent_state_dir())
        self.recording = False
        self.video_process: Optional[subprocess.Popen] = None
        self.video_tmp: Optional[Path] = None
        self.video_timer = 0

        runtime = xdg_runtime_dir()
        runtime.mkdir(parents=True, exist_ok=True)
        self.control_file = Path(os.environ.get("WRITER_UI_CONTROL_FILE", runtime / "control.queue"))
        self.frame_png_file = Path(os.environ.get("WRITER_UI_FRAME_PNG_FILE", runtime / "lcd.png"))
        self.control_file.write_text("", encoding="utf-8")
        self.frame_mtime_ns = -1

        self.lcd_pixbuf = GdkPixbuf.Pixbuf.new(GdkPixbuf.Colorspace.RGB, False, 8, LCD_WIDTH, LCD_HEIGHT)
        self.lcd_pixbuf.fill(0x8A929400)  # LCD_BG, opaque

        self._build_ui()
        GLib.timeout_add(50, self._poll_frame_png)
        GLib.idle_add(self._start_core)

    def _start_core(self) -> bool:
        """Launch the persistent MAME core and connect it to this window's
        control/frame files. Without this, the window opens but the LCD
        never shows anything (nothing is ever running underneath it)."""
        status = b.rom_status()
        if not status[b.MAIN_ROM_NAME]["present"]:
            self.status.set_text("Missing main ROM; use File \u2192 Open boot ROM\u2026")
            return False
        if not status[b.PIC_ROM_NAME]["present"]:
            self.status.set_text(f"Missing {b.PIC_ROM_NAME} in {b.rom_dir()}; copy it there manually")
            return False
        autoboot = b.ROOT / "ui_bridge_writer.lua"
        if not autoboot.is_file():
            self.status.set_text(f"Could not find {autoboot}")
            return False
        try:
            # headless=True: no own MAME video window. The LCD is shown only
            # through our PNG mirror in this window (two separate windows
            # otherwise, one from us and one native from MAME).
            self.core = b.persistent_run(self.control_file, self.frame_png_file,
                                         autoboot_script=autoboot, headless=True,
                                         sram_image=self.sram_override)
        except b.FormatError as exc:
            self.status.set_text(f"Could not start the core: {exc}")
            return False
        suffix = f" with experimental SRAM ({self.sram_override.name})" if self.sram_override else ""
        self.status.set_text(f"MAME core connected (PID {self.core.pid}){suffix}")
        return False

    def _restart_core(self) -> None:
        """Stop the running core (if any) and launch a fresh one picking up
        self.sram_override. Needed because WRITER_SRAM_IMAGE is only read
        once, at machine_start() -- a live 'RESET' control command does not
        reload it, only a brand-new process does."""
        if self.core is not None and self.core.poll() is None:
            self._send_control("EXIT")
            self.core.terminate()
            try:
                self.core.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.core.kill()
                self.core.wait()
        # persistent_run() takes an exclusive, non-blocking lock on
        # session.lock to stop two cores running at once; that lock lives
        # on this fd in our own process, so it must be released here or
        # the new persistent_run() call below sees it as still held and
        # refuses to start.
        lock = getattr(self.core, "_writer_session_lock", None) if self.core else None
        if lock is not None:
            lock.close()
        self.core = None
        self._start_core()

    # ---- UI construction ------------------------------------------------

    def _build_ui(self) -> None:
        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        self.add(root)
        root.pack_start(self._build_menu_bar(), False, False, 0)

        lcd_frame = Gtk.Frame()
        lcd_frame.set_shadow_type(Gtk.ShadowType.IN)
        lcd_frame.set_margin_start(12)
        lcd_frame.set_margin_end(12)
        lcd_frame.set_margin_top(12)
        lcd_frame.set_margin_bottom(8)
        self.lcd_area = Gtk.DrawingArea()
        self.lcd_area.connect("draw", self._draw_lcd)
        lcd_frame.add(self.lcd_area)
        root.pack_start(lcd_frame, True, True, 0)

        keys = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=4)
        keys.set_margin_start(8)
        keys.set_margin_end(8)
        keys.set_margin_bottom(4)
        virtual_row_labels = (
            "ESC", "Z",  # quick access for the unblock chord, even though both have PC keys too
            "F1", "F2", "F3", "F4", "F5", "F6", "F7", "F8",
            "ENTER", "PREMIUM_APPS", "EXIT",
        )
        display_label = {"ENTER": "Enter", "PREMIUM_APPS": "Premium Apps", "EXIT": "Exit"}
        for label in virtual_row_labels:
            button = Gtk.Button(label=display_label.get(label, label))
            button.set_can_focus(False)
            button.connect("pressed", self._on_cell_button_pressed, label)
            button.connect("released", self._on_cell_button_released, label)
            keys.pack_start(button, False, False, 0)
        root.pack_start(keys, False, False, 0)

        self.status = Gtk.Label(label="Frontend ready; core not connected yet")
        self.status.set_xalign(0.0)
        self.status.set_margin_start(10)
        self.status.set_margin_end(10)
        self.status.set_margin_bottom(6)
        root.pack_start(self.status, False, False, 0)

        self._set_scale(2.0)

    def _build_menu_bar(self) -> Gtk.MenuBar:
        bar = Gtk.MenuBar()

        file_menu = Gtk.Menu()
        file_root = Gtk.MenuItem(label="File")
        file_root.set_submenu(file_menu)
        bar.append(file_root)
        self._menu_item(file_menu, "Open boot ROM…", self._choose_boot_rom)
        file_menu.append(Gtk.SeparatorMenuItem())
        self._menu_item(file_menu, "Load SRAM image (experimental)…", self._choose_sram_image)
        self._menu_item(file_menu, "Back to normal memory", self._clear_sram_override)
        file_menu.append(Gtk.SeparatorMenuItem())
        self._menu_item(file_menu, "Screenshot (PNG)…", self._save_screenshot)
        self.record_start_item = self._menu_item(file_menu, "Start recording (MP4)", self._start_recording)
        self.record_stop_item = self._menu_item(file_menu, "Stop and save…", self._stop_recording)
        self.record_stop_item.set_sensitive(False)
        file_menu.append(Gtk.SeparatorMenuItem())
        self._menu_item(file_menu, "Exit", lambda *_: self.close())

        machine_menu = Gtk.Menu()
        machine_root = Gtk.MenuItem(label="Machine")
        machine_root.set_submenu(machine_menu)
        bar.append(machine_root)
        self._menu_item(machine_menu, "Reset", self._reset_machine)
        self._menu_item(machine_menu, "Unblock boot (ESC+Z)", self._master_reset_chord)
        # No serial printer, IR or PC-send modeled in writer.cpp: this menu
        # deliberately does not include those entries (unlike AS3K's).

        view_menu = Gtk.Menu()
        view_root = Gtk.MenuItem(label="View")
        view_root.set_submenu(view_menu)
        bar.append(view_root)
        scale_group = None
        for label, scale in (("100 %", 1.0), ("200 %", 2.0), ("300 %", 3.0)):
            item = Gtk.RadioMenuItem.new_with_label(scale_group, label)
            scale_group = item.get_group()
            item.connect("toggled", self._on_scale_selected, scale)
            if scale == 2.0:
                item.set_active(True)
            view_menu.append(item)
        view_menu.append(Gtk.SeparatorMenuItem())
        full = Gtk.CheckMenuItem(label="Full screen")
        full.connect("toggled", self._toggle_fullscreen)
        view_menu.append(full)

        config_menu = Gtk.Menu()
        config_root = Gtk.MenuItem(label="Settings")
        config_root.set_submenu(config_menu)
        bar.append(config_root)
        self._menu_item(config_menu, "Show working paths", self._show_paths)

        help_menu = Gtk.Menu()
        help_root = Gtk.MenuItem(label="Help")
        help_root.set_submenu(help_menu)
        bar.append(help_root)
        self._menu_item(help_menu, "Keyboard shortcuts…", self._show_shortcuts)
        help_menu.append(Gtk.SeparatorMenuItem())
        self._menu_item(help_menu, "About Writer Emulator", self._show_about)
        return bar

    @staticmethod
    def _menu_item(menu: Gtk.Menu, label: str, callback):
        item = Gtk.MenuItem(label=label)
        item.connect("activate", callback)
        menu.append(item)
        return item

    # ---- LCD --------------------------------------------------------------

    def _draw_lcd(self, widget: Gtk.DrawingArea, cr) -> bool:
        alloc = widget.get_allocation()
        scale = max(min(alloc.width / LCD_WIDTH, alloc.height / LCD_HEIGHT), 1.0)
        width, height = LCD_WIDTH * scale, LCD_HEIGHT * scale
        x, y = (alloc.width - width) / 2.0, (alloc.height - height) / 2.0
        cr.save()
        cr.translate(x, y)
        cr.scale(scale, scale)
        Gdk.cairo_set_source_pixbuf(cr, self.lcd_pixbuf, 0, 0)
        cr.get_source().set_filter(0)
        cr.paint()
        cr.restore()
        return False

    def _poll_frame_png(self) -> bool:
        try:
            st = self.frame_png_file.stat()
            if st.st_mtime_ns == self.frame_mtime_ns:
                return True
            pixbuf = GdkPixbuf.Pixbuf.new_from_file(str(self.frame_png_file))
        except (OSError, GLib.Error):
            return True
        self.frame_mtime_ns = st.st_mtime_ns
        self.lcd_pixbuf = pixbuf
        self.lcd_area.queue_draw()
        return True

    def _set_scale(self, scale: float) -> None:
        self.ui_scale = scale
        if not hasattr(self, "lcd_area"):
            # The View menu's radio items fire "toggled" (and set_active(True)
            # on the default one) while _build_menu_bar() runs, which is
            # before the LCD DrawingArea exists in _build_ui(). The explicit
            # self._set_scale(2.0) call at the end of _build_ui() applies the
            # real initial scale once lcd_area is there; this just no-ops the
            # premature one instead of crashing with AttributeError.
            return
        self.lcd_area.set_size_request(int(LCD_WIDTH * scale), int(LCD_HEIGHT * scale))
        self.queue_resize()

    def _on_scale_selected(self, item: Gtk.RadioMenuItem, scale: float) -> None:
        if item.get_active():
            self._set_scale(scale)

    def _toggle_fullscreen(self, item: Gtk.CheckMenuItem) -> None:
        self.fullscreen() if item.get_active() else self.unfullscreen()

    # ---- control-file commands ---------------------------------------------

    def _send_control(self, command: str) -> bool:
        try:
            with self.control_file.open("a", encoding="utf-8") as stream:
                stream.write(command + "\n")
            return True
        except OSError as exc:
            self.status.set_text(f"Could not send to the backend: {exc}")
            return False

    def _send_cell(self, label: str, down: bool) -> None:
        row, bit = CELL[label]
        self._send_control(f"CELL {row} {bit} {1 if down else 0}")

    def _on_cell_button_pressed(self, _button, label: str) -> None:
        self._send_cell(label, True)

    def _on_cell_button_released(self, _button, label: str) -> None:
        self._send_cell(label, False)

    def _on_host_key_press(self, _widget, event) -> bool:
        name = Gdk.keyval_name(event.keyval) or ""
        label = HOST_KEYVAL_TO_CELL.get(name)
        if label:
            self._send_cell(label, True)
        return False

    def _on_host_key_release(self, _widget, event) -> bool:
        name = Gdk.keyval_name(event.keyval) or ""
        label = HOST_KEYVAL_TO_CELL.get(name)
        if label:
            self._send_cell(label, False)
        return False

    def _reset_machine(self, *_args) -> None:
        self._send_control("RESET")
        self.status.set_text("Reset sent")

    def _master_reset_chord(self, *_args) -> None:
        self._send_control("MASTER_RESET_ACE135")
        self.status.set_text(PASSWORD_HINT)

    # ---- ROM selection ------------------------------------------------------

    def _choose_boot_rom(self, *_args) -> None:
        dialog = Gtk.FileChooserDialog(title="Choose boot ROM", parent=self,
                                       action=Gtk.FileChooserAction.OPEN)
        dialog.add_buttons(Gtk.STOCK_CANCEL, Gtk.ResponseType.CANCEL,
                          Gtk.STOCK_OPEN, Gtk.ResponseType.OK)
        response = dialog.run()
        path = dialog.get_filename() if response == Gtk.ResponseType.OK else None
        dialog.destroy()
        if not path:
            return
        try:
            dest = b.install_main_rom(path)
        except b.FormatError as exc:
            self._error("Could not install the ROM", str(exc))
            return
        self.status.set_text(f"Boot ROM installed: {dest.name} (from {path}); "
                             f"use Machine → Reset")

    # ---- experimental SRAM image ---------------------------------------------

    def _choose_sram_image(self, *_args) -> None:
        dialog = Gtk.FileChooserDialog(title="Choose SRAM image (256 KiB, c0000)",
                                       parent=self, action=Gtk.FileChooserAction.OPEN)
        dialog.add_buttons(Gtk.STOCK_CANCEL, Gtk.ResponseType.CANCEL,
                          Gtk.STOCK_OPEN, Gtk.ResponseType.OK)
        response = dialog.run()
        path = dialog.get_filename() if response == Gtk.ResponseType.OK else None
        dialog.destroy()
        if not path:
            return
        path = Path(path)
        size = path.stat().st_size
        if size != 0x40000:
            self._error("Invalid SRAM image",
                       f"{path.name} is {size} bytes; expected 262144 (256 KiB, c0000-fffff).")
            return
        self.sram_override = path
        b.write_sram_override(b.persistent_state_dir(), path)
        self.status.set_text(f"Loading {path.name} as experimental SRAM…")
        self._restart_core()

    def _clear_sram_override(self, *_args) -> None:
        if self.sram_override is None:
            self.status.set_text("Already using normal memory")
            return
        self.sram_override = None
        b.clear_sram_override(b.persistent_state_dir())
        self.status.set_text("Reverting to normal persisted memory…")
        self._restart_core()

    # ---- captures -------------------------------------------------------------

    def _rgb_bytes(self) -> bytes:
        pixbuf = self.lcd_pixbuf
        if pixbuf.get_has_alpha():
            pixbuf = pixbuf.add_alpha(False, 0, 0, 0) if False else pixbuf
        w, h, stride = pixbuf.get_width(), pixbuf.get_height(), pixbuf.get_rowstride()
        n_channels = pixbuf.get_n_channels()
        pixels = pixbuf.get_pixels()
        out = bytearray(w * h * 3)
        for y in range(h):
            src_row = y * stride
            dst_row = y * w * 3
            for x in range(w):
                s = src_row + x * n_channels
                d = dst_row + x * 3
                out[d:d + 3] = pixels[s:s + 3]
        return bytes(out)

    def _save_dialog(self, title: str, default_name: str) -> Optional[Path]:
        dialog = Gtk.FileChooserDialog(title=title, parent=self, action=Gtk.FileChooserAction.SAVE)
        dialog.add_buttons(Gtk.STOCK_CANCEL, Gtk.ResponseType.CANCEL,
                          Gtk.STOCK_SAVE, Gtk.ResponseType.OK)
        dialog.set_current_name(default_name)
        dialog.set_do_overwrite_confirmation(True)
        response = dialog.run()
        path = Path(dialog.get_filename()) if response == Gtk.ResponseType.OK else None
        dialog.destroy()
        return path

    def _save_screenshot(self, *_args) -> None:
        path = self._save_dialog("Save screenshot", "writer-screenshot.png")
        if path is None:
            return
        try:
            self.lcd_pixbuf.savev(str(path), "png", [], [])
        except GLib.Error as exc:
            self._error("Could not save the screenshot", str(exc))
            return
        self.status.set_text(f"Screenshot saved: {path}")

    def _start_recording(self, *_args) -> None:
        if self.recording:
            return
        fd, tmp_name = tempfile.mkstemp(suffix=".raw")
        os.close(fd)
        self.video_tmp = Path(tmp_name)
        self.video_raw = self.video_tmp.open("wb")
        self.recording = True
        self.record_start_item.set_sensitive(False)
        self.record_stop_item.set_sensitive(True)
        self.video_timer = GLib.timeout_add(int(1000 / VIDEO_FPS), self._write_video_frame)
        self.status.set_text("Recording started")

    def _write_video_frame(self) -> bool:
        if not self.recording:
            return False
        self.video_raw.write(self._rgb_bytes())
        return True

    def _stop_recording(self, *_args) -> None:
        if not self.recording:
            return
        GLib.source_remove(self.video_timer)
        self.video_timer = 0
        self.recording = False
        self.record_start_item.set_sensitive(True)
        self.record_stop_item.set_sensitive(False)
        self.video_raw.close()
        path = self._save_dialog("Save video", "writer-video.mp4")
        if path is None:
            self.video_tmp.unlink(missing_ok=True)
            self.status.set_text("Recording discarded")
            return
        try:
            subprocess.run(["ffmpeg", "-y", "-f", "rawvideo", "-pixel_format", "rgb24",
                           "-video_size", f"{LCD_WIDTH}x{LCD_HEIGHT}", "-framerate", str(VIDEO_FPS),
                           "-i", str(self.video_tmp), "-vf", "scale=iw*4:ih*4:flags=neighbor",
                           str(path)], check=True, capture_output=True)
        except (subprocess.CalledProcessError, FileNotFoundError) as exc:
            self._error("Could not encode the video", str(exc))
            self.video_tmp.unlink(missing_ok=True)
            return
        self.video_tmp.unlink(missing_ok=True)
        self.status.set_text(f"Video saved: {path}")

    # ---- misc ---------------------------------------------------------------

    def _show_paths(self, *_args) -> None:
        self._info("Working paths",
                   f"Control:\n{self.control_file}\n\nLCD (PNG):\n{self.frame_png_file}\n\n"
                   f"ROMs:\n{b.rom_dir()}")

    def _show_shortcuts(self, *_args) -> None:
        self._info("Keyboard shortcuts",
                   "ESC, Z, A, C, E, 1, 3, 5, Enter: buttons/keys mapped to the boot "
                   "chord and the manual password. The rest of the full matrix "
                   "keyboard is not yet mapped in this version.")

    def _show_about(self, *_args) -> None:
        dialog = Gtk.AboutDialog(transient_for=self, modal=True)
        dialog.set_program_name("Writer")
        dialog.set_version("1.0")
        dialog.set_comments("An emulator of the AKT Inc. \"The Writer / Writer Instructor\", built on MAME "
                            "with a GTK window and menus.\n"
                            "ROMs and firmware are not included and must be supplied by the user.\n"
                            "AKT Inc. and \"Writer Instructor\" are trademarks of their owner. This project "
                            "is not affiliated with or endorsed by them.")
        dialog.set_copyright("Copyright (C) 2026 Samuel Corona")
        dialog.set_license_type(Gtk.License.GPL_2_0)
        dialog.set_website("https://samuelcorona.ing")
        dialog.set_website_label("samuelcorona.ing")
        dialog.set_authors(["Samuel Corona"])
        dialog.run()
        dialog.destroy()

    def _info(self, title: str, detail: str) -> None:
        dialog = Gtk.MessageDialog(transient_for=self, modal=True, message_type=Gtk.MessageType.INFO,
                                   buttons=Gtk.ButtonsType.OK, text=title)
        dialog.format_secondary_text(detail)
        dialog.run()
        dialog.destroy()

    def _error(self, title: str, detail: str) -> None:
        dialog = Gtk.MessageDialog(transient_for=self, modal=True, message_type=Gtk.MessageType.ERROR,
                                   buttons=Gtk.ButtonsType.OK, text=title)
        dialog.format_secondary_text(detail)
        dialog.run()
        dialog.destroy()

    def _on_delete_event(self, *_args) -> bool:
        if self.core is not None and self.core.poll() is None:
            self._send_control("EXIT")
            self.core.terminate()
        return False


class WriterApplication(Gtk.Application):
    def __init__(self) -> None:
        super().__init__(application_id="mx.samdelorean.writeremulator")
        self.window = None

    def do_activate(self) -> None:
        if self.window is None:
            self.window = WriterWindow(self)
        # GTK3 does not show children added via add()/pack_start() on their
        # own: present() alone only raises/focuses the window, leaving an
        # empty frame with no menu bar, LCD area, buttons or status label
        # (confirmed against AS2K's own do_activate(), which always calls
        # show_all() here -- this call was missing in Writer).
        self.window.show_all()
        self.window.present()


def main() -> int:
    app = WriterApplication()
    return app.run([])


if __name__ == "__main__":
    sys.exit(main())
