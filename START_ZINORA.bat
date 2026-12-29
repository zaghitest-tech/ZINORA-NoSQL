@echo off
title Lancement ZINORA
echo ============================================
echo    Lancement de ZINORA (Backend + Frontend)
echo ============================================
echo Assurez-vous que MongoDB et Neo4j (TP2-Neo4j) sont demarres.
echo.

start "ZINORA Backend (FastAPI - 8000)" cmd /k "cd /d C:\Users\hp\Desktop\06_NoSQL\projet\ZINORA\backend && .\venv\Scripts\activate.bat && uvicorn app.main:app --reload"
timeout /t 3 /nobreak >nul
start "ZINORA Frontend (React - 5173)" cmd /k "cd /d C:\Users\hp\Desktop\06_NoSQL\projet\ZINORA\frontend && npm run dev"
timeout /t 3 /nobreak >nul
start "" http://localhost:5173/

echo.
echo ZINORA est lance ! Ne fermez pas les deux fenetres noires pendant l'utilisation.
pause
