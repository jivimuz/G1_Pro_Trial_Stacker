rem Repositori: jivimuz/G1_Pro_Trial_Stacker
@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Claude Subscription Stacker
set PYTHONUTF8=1
set PYTHONIOENCODING=utf-8
set PYTHONUNBUFFERED=1

set "PY="
where python >nul 2>nul && set "PY=python"
if not defined PY ( where py >nul 2>nul && set "PY=py -3" )
if not defined PY (
  echo [X] Python tidak ditemukan. Pasang versi 3.10+ dengan mencentang "Add python.exe to PATH".
  pause & exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
  echo [1/2] Membuat venv dan memasang frida 16.5.9, jalankan pertama memakan waktu 1-2 menit ...
  %PY% -m venv .venv
  ".venv\Scripts\python.exe" -m pip install -q --upgrade pip
  ".venv\Scripts\python.exe" -m pip install -q frida==16.5.9
)

echo [2/2] Menjalankan ...
".venv\Scripts\python.exe" run_claude.py %*
echo.
echo ---- kode keluar %ERRORLEVEL% ----
pause
