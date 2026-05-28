@echo off

cd /d C:\AI_Influencer_OS

call venv\Scripts\activate

start cmd /k python scripts\agent_planner.py

timeout /t 2 >nul

start cmd /k python scripts\asset_scanner.py

timeout /t 2 >nul

start cmd /k python scripts\generation_worker.py

timeout /t 2 >nul

start cmd /k python -m uvicorn dashboard.app:app --reload --host 0.0.0.0 --port 8010

timeout /t 5 >nul

start http://127.0.0.1:8010