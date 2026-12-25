@echo off
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel%==0 (py tools\serve.py 8080 --open) else (python tools\serve.py 8080 --open)
pause
