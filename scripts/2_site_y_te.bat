@echo off
title Site Y te - Cong 8001
cd /d "%~dp0..\src"
set SITE_ROLE=medical
python -m uvicorn api.medical_site:app --port 8001 --reload
