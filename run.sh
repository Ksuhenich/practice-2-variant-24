#!/bin/sh
cd "$(dirname "$0")" || exit 1
export PYTHONPATH="$PWD/src"
exec "${PYTHON_EXE:-python3}" -m depgraph "$@"
