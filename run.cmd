@echo off
setlocal
set PYTHONUTF8=1
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    python -m venv .venv
    if errorlevel 1 goto failed
)

".venv\Scripts\python.exe" -c "import flask, cv2, numpy" >nul 2>&1
if errorlevel 1 (
    ".venv\Scripts\python.exe" -m pip install --progress-bar off -r requirements.txt
    if errorlevel 1 goto failed
)

echo.
echo Open http://127.0.0.1:5000 in your browser.
echo Press Ctrl+C here to stop the demo.
echo.
".venv\Scripts\python.exe" app.py
if errorlevel 1 goto failed
exit /b 0

:failed
echo.
echo Could not start the demo. See the error above and README.md.
pause
exit /b 1
