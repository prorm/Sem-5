@echo off
REM One-time setup: installs Python packages and Chromium INSIDE this website folder, then builds.
cd /d "%~dp0"
where python >nul 2>nul || (echo Python 3.10+ is required: https://www.python.org/downloads/ & pause & exit /b 1)
where node >nul 2>nul || (echo Node.js is required for KaTeX math: https://nodejs.org/ & pause & exit /b 1)
if not exist .venv python -m venv .venv
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
python -m pip install -r source\requirements.txt
set PLAYWRIGHT_BROWSERS_PATH=%~dp0.playwright-browsers
python -m playwright install chromium
python source\build.py
echo.
echo Done. Open index.html. PDFs are in the pdfs folder.
pause
