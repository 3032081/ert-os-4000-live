@echo off
chcp 65001 >nul
title ERT OS 4000 - Disable Auto-Start Kiosk Mode
echo ================================================================
echo   ERT OS 4000 - إلغاء التشغيل التلقائي والعودة لوضع ويندوز العادي
echo ================================================================
set "STARTUP=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\ERT_OS_4000_Kiosk.lnk"
if exist "%STARTUP%" (
  del /f /q "%STARTUP%"
  echo [تم] تم حذف اختصار التشغيل التلقائي بنجاح.
) else (
  echo [معلومة] لا يوجد اختصار تشغيل تلقائي مفعّل حالياً.
)
echo جاري التأكد من تشغيل سطح المكتب (explorer.exe)...
tasklist /FI "IMAGENAME eq explorer.exe" 2>NUL | find /I /N "explorer.exe">NUL
if "%ERRORLEVEL%" NEQ "0" start "" explorer.exe
echo [تم] عاد الجهاز إلى وضع Windows العادي.
pause
