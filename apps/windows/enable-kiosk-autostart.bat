@echo off
chcp 65001 >nul
title ERT OS 4000 - Enable Exclusive Auto-Start Kiosk Mode
echo ================================================================
echo   ERT OS 4000 - تفعيل التشغيل التلقائي ووضع الجهاز المستقل Kiosk
echo ================================================================
set "EXE_PATH=%~dp0ERT OS 4000.exe"
if not exist "%EXE_PATH%" set "EXE_PATH=%~dp0..\ERT OS 4000.exe"
if not exist "%EXE_PATH%" (
  echo [خطأ] لم يتم العثور على ملف "ERT OS 4000.exe" بجانب هذا السكربت.
  pause
  exit /b 1
)
set "STARTUP=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\ERT_OS_4000_Kiosk.lnk"
powershell -NoProfile -Command "$ws=New-Object -ComObject WScript.Shell; $s=$ws.CreateShortcut('%STARTUP%'); $s.TargetPath='%EXE_PATH%'; $s.Arguments='--kiosk'; $s.WorkingDirectory='%~dp0'; $s.Save()"
echo [تم] تمت إضافة ERT OS 4000 إلى بدء تشغيل ويندوز بوضع الشاشة الكاملة (--kiosk).
echo.
echo للخروج الآمن لسطح المكتب في أي وقت اضغط: Ctrl + Shift + Alt + X
echo لإلغاء التشغيل التلقائي شغّل ملف: disable-kiosk-autostart.bat
echo.
pause
