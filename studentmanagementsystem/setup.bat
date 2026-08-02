@echo off
python -m pip install Flask
if %errorlevel% neq 0 (
  echo Failed to install Flask. Please run this script again or install Flask manually.
  pause
  exit /b 1
)
echo Flask installed successfully.
pause
