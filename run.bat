@echo off
title ContinuousMark - Zero-Break PDF Studio
cd /d "%~dp0"
echo ========================================================
echo  ContinuousMark: Zero-Break Continuous PDF Studio
echo ========================================================
echo.
echo Starting web server on http://127.0.0.1:8000 ...
start "" "http://127.0.0.1:8000"
python app.py
pause
