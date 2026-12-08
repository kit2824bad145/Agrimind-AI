@echo off
cd /d "%~dp0backend"
echo ===== [1/2] Python environment and packages =====
python -m venv .venv
if errorlevel 1 goto err
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt
if errorlevel 1 goto err
if not exist ".env" copy ".env.example" ".env" >nul
cd /d "%~dp0frontend"
echo ===== [2/2] Frontend packages =====
call npm install
if errorlevel 1 goto err
echo.
echo SETUP COMPLETE. Now double-click start.bat
pause
exit /b 0
:err
echo.
echo Something failed. Read the message above (Python 3.10+ and Node 18+ are required).
pause
exit /b 1
