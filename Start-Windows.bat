@echo off
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (set "PYTHON=python") else (set "PYTHON=py -3")
%PYTHON% -m pip install -r requirements.txt
if errorlevel 1 goto fail
%PYTHON% app.py
:fail
pause
