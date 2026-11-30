@echo off
title MAKI Study - Development Mode
echo Starting Backend API and Frontend Vite Dev Server...
start "MAKI Study Backend" cmd /k "cd /d %~dp0backend && python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload"
timeout /t 2 /nobreak > nul
start "MAKI Study Frontend" cmd /k "cd /d %~dp0frontend && npm run dev"
echo Both servers launched! Opening browser at http://localhost:5173...
start http://localhost:5173
