@echo off
REM SYNWAVE-UPDATER. Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>. GPL-3.0-or-later.
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe py -3 -m venv .venv
if errorlevel 1 exit /b 1
.venv\Scripts\python.exe -m pip install -e ".[dev,gui]"
if errorlevel 1 exit /b 1
.venv\Scripts\python.exe -m ruff check src tests
if errorlevel 1 exit /b 1
.venv\Scripts\python.exe -m mypy
if errorlevel 1 exit /b 1
.venv\Scripts\python.exe -m pytest tests -q
if errorlevel 1 exit /b 1
