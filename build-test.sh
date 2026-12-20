#!/usr/bin/env bash
# SYNWAVE-UPDATER. Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>. GPL-3.0-or-later.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
[ -d .venv ] || python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev,gui]"
python -m ruff check src tests
python -m mypy
python -m pytest tests -q
