@echo off
title Scoring KVV Runner
echo ======================================================
echo          KHOI DONG HE THONG SCORING KVV
echo ======================================================
echo.

start "Scoring KVV Backend" cmd /k "call "%~dp0start_backend.bat""
timeout /t 3 /nobreak >nul
start "Scoring KVV Frontend" cmd /k "call "%~dp0start_frontend.bat""

echo.
echo Da khoi dong Backend tai: http://localhost:8001
echo Da khoi dong Frontend tai: http://localhost:5173
echo.
echo Ban co the mo trinh duyet vao: http://localhost:5173
echo ======================================================
timeout /t 5
