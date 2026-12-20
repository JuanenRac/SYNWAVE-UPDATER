#!/usr/bin/env bash
# SYNWAVE-UPDATER. Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>. GPL-3.0-or-later.
cd "$(dirname "${BASH_SOURCE[0]}")"
PY=python3
[ -x .venv/bin/python ] && PY=.venv/bin/python
PYTHONPATH="$PWD/src" exec "$PY" -m synwave_updater.main "$@"
