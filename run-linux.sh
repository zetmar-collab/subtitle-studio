#!/usr/bin/env bash
# Start Subtitle Studio from the environment created by install-linux.sh.
set -euo pipefail

root="$(cd "$(dirname "$(readlink -f "$0")")" && pwd)"
python="$root/.venv-linux/bin/python"

if [ ! -x "$python" ]; then
    echo "Najpierw zainstaluj zależności: $root/install-linux.sh" >&2
    exit 1
fi
# The working directory stays unchanged so relative file arguments keep working.
exec "$python" "$root/main.py" "$@"
