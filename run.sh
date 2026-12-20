#!/bin/sh
# macOS/Linux launcher. Always work from the project directory.
cd "$(dirname "$0")" || exit 1
export PYTHONUTF8=1

# Keep the Unix environment independent from a copied Windows .venv.
VENV=.venv-mac
PY="$VENV/bin/python"

if [ "${1:-}" = install ]; then
    if ! command -v python3 >/dev/null 2>&1 ||
       ! python3 -c 'import sys; sys.exit(sys.version_info < (3, 9))'; then
        echo 'Python 3.9+ required. Install Python and run python3 --version.' >&2
        exit 1
    fi
    python3 -m venv "$VENV" || exit 1
    exec "$PY" -m pip install -r requirements.txt
fi

if [ ! -x "$PY" ]; then
    echo 'First setup: bash run.sh install' >&2
    exit 1
fi
if ! "$PY" -c 'import lark, yaml' >/dev/null 2>&1; then
    echo 'Dependencies missing. Run: bash run.sh install' >&2
    exit 1
fi
exec "$PY" -m src.demo "$@"
