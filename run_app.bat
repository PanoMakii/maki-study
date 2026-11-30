@echo off
title MAKI Study - Academic Notebook & Exam Prep
echo ========================================================
echo    MAKI STUDY: Academic Notebook & Exam Prep System
echo ========================================================
echo Starting local server at http://localhost:8000
echo Access from your phone on the same Wi-Fi using your laptop's IP:8000
echo.
cd /d "%~dp0backend"
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
pause
