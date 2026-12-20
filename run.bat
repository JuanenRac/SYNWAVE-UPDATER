@echo off
REM SYNWAVE-UPDATER. Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>. GPL-3.0-or-later.
cd /d "%~dp0"
if "%~1"=="" (
  wscript.exe //B "%~dp0run-gui.vbs"
  exit /b
)
set "PYTHONPATH=%~dp0src"
if exist .venv\Scripts\python.exe (
  .venv\Scripts\python.exe -m synwave_updater.main %*
) else (
  py -3 -m synwave_updater.main %*
)
