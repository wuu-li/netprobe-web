@echo off
set PY=C:\Users\wukk\.workbuddy\binaries\python\versions\3.13.12\python.exe
set DIR=D:\wb\2026-12-22-20-59-09\netprobe-web
netstat -ano | findstr ":8765" | findstr "LISTENING" >nul 2>&1
if not errorlevel 1 exit /b 0
start "NetProbe Server" /min %PY% "%DIR%\server.py" 8765
exit /b 0
