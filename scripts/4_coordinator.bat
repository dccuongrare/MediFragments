@echo off
title Coordinator - Cong 8000
cd /d "%~dp0..\src"
set SITE_ROLE=coordinator
python -m uvicorn api.coordinator:app --port 8000 --reload
