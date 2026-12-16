@echo off
title MCA Studio Project

cd /d "%~dp0"

echo Installing required packages...
python -m pip install -r requirements.txt

echo Starting MCA Studio...
python BACKEND\app.py

pause