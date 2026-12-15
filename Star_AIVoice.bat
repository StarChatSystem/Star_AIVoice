@echo off
setlocal
set "TOOL=%~dp0"
set "GS="
for /f "usebackq delims=" %%i in (`powershell -NoProfile -ExecutionPolicy Bypass -Command "$p='%~dp0config.json'; if(Test-Path -LiteralPath $p){ (Get-Content -LiteralPath $p -Raw -Encoding UTF8 | ConvertFrom-Json).gpt_sovits_root }"`) do set "GS=%%i"
if not defined GS set "GS=env"
if exist "%GS%\runtime\python.exe" goto found
if exist "%TOOL%%GS%\runtime\python.exe" set "GS=%TOOL%%GS%"
:found
if not exist "%GS%\runtime\python.exe" (
  echo [ERROR] GPT-SoVITS runtime not found: %GS%
  echo Please edit gpt_sovits_root in config.json
  pause
  exit /b 1
)
cd /d "%TOOL%"
"%GS%\runtime\python.exe" -u "%TOOL%Star_AIVoice.py"
if errorlevel 1 pause
