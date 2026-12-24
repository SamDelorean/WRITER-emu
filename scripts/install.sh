#!/usr/bin/env sh
# Install a built WRITER-emu core and the GTK frontend system-wide (needs root).
# Usage: sudo scripts/install.sh PATH_TO_WRITER_BINARY
set -eu
[ "$#" -eq 1 ] || { echo "Usage: install.sh PATH_TO_WRITER_BINARY"; exit 2; }
CORE=$1
[ -s "$CORE" ] && [ -x "$CORE" ] || { echo "Missing or non-executable writer binary"; exit 2; }
[ "$(id -u)" -eq 0 ] || { echo "Root required (run with sudo)"; exit 2; }
SRC=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd -P)/src
PREFIX=/usr/local/libexec/writer
install -d -m 0755 "$PREFIX" "$PREFIX/frontend" /usr/local/bin /usr/local/share/applications
install -m 0755 "$CORE" "$PREFIX/writer.next"
mv -f "$PREFIX/writer.next" "$PREFIX/writer"
install -m 0644 "$SRC/ui_bridge_writer.lua" "$PREFIX/ui_bridge_writer.lua"
install -m 0644 "$SRC/frontend/__init__.py" "$PREFIX/frontend/__init__.py"
install -m 0644 "$SRC/frontend/writer_session.py" "$PREFIX/frontend/writer_session.py"
install -m 0644 "$SRC/frontend/writer_ui.py" "$PREFIX/frontend/writer_ui.py"
cat > /usr/local/bin/writer-emu <<EOF
#!/bin/sh
export WRITER_EMU_ROOT="$PREFIX"
export WRITER_ROMPATH="\${WRITER_ROMPATH:-\$HOME/.config/writer/roms}"
exec /usr/bin/env python3 -c \\
  "import sys; sys.path.insert(0,'$PREFIX'); from frontend.writer_ui import main; sys.exit(main())"
EOF
chmod 0755 /usr/local/bin/writer-emu
cat > /usr/local/share/applications/writer-emu.desktop <<'EOF'
[Desktop Entry]
Type=Application
Name=Writer Emulator
Comment=AKT Writer Instructor
Exec=/usr/local/bin/writer-emu
Icon=input-keyboard
Terminal=false
Categories=Education;Utility;
StartupNotify=true
EOF
chmod 0644 /usr/local/share/applications/writer-emu.desktop
if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database /usr/local/share/applications >/dev/null 2>&1 || :
fi
echo "Installed: /usr/local/bin/writer-emu"
echo "Put your ROMs (see docs/provenance.md) in \$HOME/.config/writer/roms/akwriter/"
