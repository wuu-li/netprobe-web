@echo off
title NetProbe Web - Visual Dashboard

set PY=C:\Users\wukk\.workbuddy\binaries\python\versions\3.13.12\python.exe
set DIR=D:\wb\2026-12-22-20-59-09\netprobe-web

netstat -ano | findstr ":8765" | findstr "LISTENING" >nul 2>&1
if not errorlevel 1 (
  echo Service already running at http://127.0.0.1:8765
  start "" http://127.0.0.1:8765
  exit /b 0
)

start "NetProbe Server" /min %PY% "%DIR%\server.py" 8765
timeout /t 2 /nobreak >nul
start "" http://127.0.0.1:8765
echo Opened http://127.0.0.1:8765
echo Close this window to stop the server.
pause
