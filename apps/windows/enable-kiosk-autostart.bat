@echo off
setlocal
chcp 65001 >nul
title ERT OS 4000 - Enable Exclusive Auto-Start Kiosk Mode
echo ================================================================
echo   ERT OS 4000 - Enable Auto-Start Kiosk Mode
echo ================================================================

set "EXE_PATH="
if exist "%~dp0ERT OS 4000.exe" set "EXE_PATH=%~dp0ERT OS 4000.exe"
if not defined EXE_PATH if exist "%~dp0..\ERT OS 4000.exe" set "EXE_PATH=%~dp0..\ERT OS 4000.exe"
if not defined EXE_PATH if exist "%LOCALAPPDATA%\Programs\ERT OS 4000\ERT OS 4000.exe" set "EXE_PATH=%LOCALAPPDATA%\Programs\ERT OS 4000\ERT OS 4000.exe"
if not defined EXE_PATH if exist "%ProgramFiles%\ERT OS 4000\ERT OS 4000.exe" set "EXE_PATH=%ProgramFiles%\ERT OS 4000\ERT OS 4000.exe"
if not defined EXE_PATH if exist "%ProgramFiles(x86)%\ERT OS 4000\ERT OS 4000.exe" set "EXE_PATH=%ProgramFiles(x86)%\ERT OS 4000\ERT OS 4000.exe"
if not defined EXE_PATH if exist "%~dp0dist\ERT-OS-4000-Portable-V3.2.0.1-x64.exe" set "EXE_PATH=%~dp0dist\ERT-OS-4000-Portable-V3.2.0.1-x64.exe"
if not defined EXE_PATH if exist "%~dp0dist\ERT-OS-4000-Portable-V3.2.0.1-ia32.exe" set "EXE_PATH=%~dp0dist\ERT-OS-4000-Portable-V3.2.0.1-ia32.exe"

if not defined EXE_PATH (
  echo [ERROR] ERT OS 4000.exe was not found!
  echo Please install ERT-OS-4000-Setup-V3.2.0.1-x64.exe first,
  echo or place this script next to ERT OS 4000.exe.
  echo.
  pause
  exit /b 1
)

echo [OK] Found: "%EXE_PATH%"
set "STARTUP=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\ERT_OS_4000_Kiosk.lnk"
set "ERT_EXE=%EXE_PATH%"
set "ERT_LNK=%STARTUP%"

powershell -NoProfile -ExecutionPolicy Bypass -Command "$ws=New-Object -ComObject WScript.Shell; $s=$ws.CreateShortcut($env:ERT_LNK); $s.TargetPath=$env:ERT_EXE; $s.Arguments='--kiosk'; $s.WorkingDirectory=(Split-Path -Parent $env:ERT_EXE); $s.Save()"
if errorlevel 1 (
  echo [ERROR] Failed to create Startup shortcut.
  pause
  exit /b 1
)

reg add "HKCU\Software\Microsoft\Windows\CurrentVersion\Run" /v "ERT_OS_4000_Kiosk" /t REG_SZ /d "\"%EXE_PATH%\" --kiosk" /f >nul 2>&1

echo.
echo [DONE] ERT OS 4000 Kiosk Auto-Start is now ENABLED!
echo   - Shortcut: "%STARTUP%"
echo   - Safe exit to desktop anytime: Ctrl + Shift + Alt + X
echo   - To disable: run disable-kiosk-autostart.bat
echo.
pause
