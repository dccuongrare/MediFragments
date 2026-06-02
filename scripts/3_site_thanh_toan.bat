@echo off
title Site Thanh toan - Cong 8002
cd /d "%~dp0..\src"
set SITE_ROLE=billing
python -m uvicorn api.billing_site:app --port 8002 --reload
