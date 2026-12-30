@echo off
setlocal
chcp 65001 >nul
title ERT OS 4000 - Disable Auto-Start Kiosk Mode
echo ================================================================
echo   ERT OS 4000 - Disable Auto-Start Kiosk Mode
echo ================================================================

set "REMOVED=0"
set "STARTUP=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\ERT_OS_4000_Kiosk.lnk"
if exist "%STARTUP%" (
  del /f /q "%STARTUP%"
  echo [OK] Removed user Startup shortcut.
  set "REMOVED=1"
)

set "ALL_STARTUP=%ProgramData%\Microsoft\Windows\Start Menu\Programs\Startup\ERT_OS_4000_Kiosk.lnk"
if exist "%ALL_STARTUP%" (
  del /f /q "%ALL_STARTUP%" >nul 2>&1
  echo [OK] Removed all-users Startup shortcut.
  set "REMOVED=1"
)

reg delete "HKCU\Software\Microsoft\Windows\CurrentVersion\Run" /v "ERT_OS_4000_Kiosk" /f >nul 2>&1
if not errorlevel 1 (
  echo [OK] Removed Run registry entry.
  set "REMOVED=1"
)

if "%REMOVED%"=="0" (
  echo [INFO] No active Kiosk auto-start entry was found.
)

echo Checking Windows desktop (explorer.exe)...
tasklist /FI "IMAGENAME eq explorer.exe" 2>NUL | find /I /N "explorer.exe" >NUL
if errorlevel 1 start "" explorer.exe

echo.
echo [DONE] Windows returned to normal startup mode.
echo.
pause
