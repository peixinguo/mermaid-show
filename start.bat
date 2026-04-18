@echo off
setlocal

REM Mermaid Show local launcher for Windows.
REM - Creates .venv if missing
REM - Installs project in editable mode
REM - Starts mermaid-show

where python >nul 2>nul
if errorlevel 1 (
  echo [ERROR] Python was not found in PATH.
  echo Please install Python 3.10+ and enable "Add python.exe to PATH".
  exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
  echo [INFO] Creating virtual environment...
  python -m venv .venv
  if errorlevel 1 (
    echo [ERROR] Failed to create virtual environment.
    exit /b 1
  )
)

echo [INFO] Installing/updating dependencies...
call .venv\Scripts\python.exe -m pip install -e .
if errorlevel 1 (
  echo [ERROR] Failed to install project dependencies.
  exit /b 1
)

echo [INFO] Launching Mermaid Show...
call .venv\Scripts\mermaid-show.exe
if errorlevel 1 (
  echo [WARN] Mermaid Show exited with code %errorlevel%.
)

endlocal
