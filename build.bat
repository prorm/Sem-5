@echo off
REM Rebuild the site, print editions and PDFs using the local .venv and Chromium.
cd /d "%~dp0"
if not exist .venv (echo Run setup.bat first. & pause & exit /b 1)
call .venv\Scripts\activate.bat
set PLAYWRIGHT_BROWSERS_PATH=%~dp0.playwright-browsers
python source\build.py %*
pause
