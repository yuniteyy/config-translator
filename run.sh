#!/bin/sh
cd "$(dirname "$0")" || exit 1
if [ "$1" = install ]; then
    exec python3 -m pip install -r requirements.txt
fi
exec python3 -m src.demo "$@"
