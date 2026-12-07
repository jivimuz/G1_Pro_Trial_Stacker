rem Repositori: jivimuz/G1_Pro_Trial_Stacker
@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Hanya memindai uji coba gratis
set PYTHONUTF8=1
set PYTHONIOENCODING=utf-8

set "PY="
where python >nul 2>nul && set "PY=python"
if not defined PY ( where py >nul 2>nul && set "PY=py -3" )
if not defined PY ( echo [X] Python tidak ditemukan & pause & exit /b 1 )

if not exist ".venv\Scripts\python.exe" (
  %PY% -m venv .venv
  ".venv\Scripts\python.exe" -m pip install -q frida==16.5.9
)
".venv\Scripts\python.exe" run.py --scan %*
echo.
pause
