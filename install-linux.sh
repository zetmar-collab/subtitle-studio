#!/usr/bin/env bash
# Install Subtitle Studio dependencies into .venv-linux and add a menu entry.
set -euo pipefail

root="$(cd "$(dirname "$(readlink -f "$0")")" && pwd)"
venv="$root/.venv-linux"
python="${PYTHON:-python3.12}"

fail() { echo "BŁĄD: $*" >&2; exit 1; }

command -v "$python" >/dev/null || fail "brak Pythona 3.12. Ubuntu 24.04: sudo apt install python3.12"

if command -v uv >/dev/null; then
    [ -x "$venv/bin/python" ] || uv venv --python "$python" "$venv"
    VIRTUAL_ENV="$venv" uv pip install --require-hashes -r "$root/requirements-lock-linux.txt"
else
    if [ ! -x "$venv/bin/pip" ]; then
        "$python" -c 'import ensurepip' 2>/dev/null || fail "brak modułu venv. Zainstaluj: sudo apt install python3-venv"
        "$python" -m venv --clear "$venv"
    fi
    "$venv/bin/python" -m pip install --require-hashes -r "$root/requirements-lock-linux.txt"
fi

apps="${XDG_DATA_HOME:-$HOME/.local/share}/applications"
mkdir -p "$apps"
cat > "$apps/subtitle-studio.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=Subtitle Studio
Comment=Lokalny edytor napisów i logo
Exec="$root/run-linux.sh" %F
Icon=$root/assets/icon.png
Terminal=false
Categories=AudioVideo;Video;AudioVideoEditing;
StartupWMClass=subtitle-studio
EOF

echo "Gotowe. Uruchom: $root/run-linux.sh (lub z menu aplikacji: Subtitle Studio)"
if ! command -v ffmpeg >/dev/null || ! command -v ffprobe >/dev/null; then
    echo "UWAGA: brak FFmpeg, bez niego nie otworzysz ani nie wyeksportujesz filmu: sudo apt install ffmpeg"
fi
if command -v ldconfig >/dev/null || [ -x /sbin/ldconfig ]; then
    # Capture first: with pipefail, "grep -q" closing the pipe early would look like a miss.
    libraries="$(PATH="$PATH:/sbin" ldconfig -p)"
    if [[ "$libraries" != *libxcb-cursor.so* ]]; then
        echo "UWAGA: w sesji X11 Qt wymaga: sudo apt install libxcb-cursor0"
    fi
fi
