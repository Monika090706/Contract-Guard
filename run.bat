@echo off
echo ========================================================
echo Starting ContractGuard AI Platform
echo ========================================================
set "PATH=%~dp0.venv\Scripts;%PATH%"
python -m uvicorn src.api.main:app --reload --host 127.0.0.1 --port 8000
