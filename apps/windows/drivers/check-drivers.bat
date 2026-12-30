@echo off
chcp 65001 >nul
title ERT OS 4000 - USB-Serial Drivers & COM Ports Check
echo ====================================================================
echo   ERT OS 4000 - فحص منافذ COM وتعريفات USB-Serial
echo ====================================================================
echo.
powershell -NoProfile -Command "Write-Host '--- منافذ COM المتصلة (Ports) ---' -ForegroundColor Cyan; $ports = Get-PnpDevice -Class Ports -ErrorAction SilentlyContinue; if($ports){ $ports | Sort-Object FriendlyName | Format-Table Status, FriendlyName, Manufacturer -AutoSize } else { Write-Host 'لا توجد منافذ COM متصلة حالياً.' -ForegroundColor Yellow }; Write-Host '--- أجهزة USB غير معرّفة (إن وجدت) ---' -ForegroundColor Cyan; $bad = Get-PnpDevice -PresentOnly -ErrorAction SilentlyContinue | Where-Object { $_.Status -ne 'OK' -and ($_.FriendlyName -match 'USB|Serial|COM|CH34|CP210|FTDI|STM|PL2303|GPS|UART') }; if($bad){ $bad | Format-Table Status, FriendlyName, Problem -AutoSize } else { Write-Host 'لا توجد أخطاء تعريفات لأجهزة USB-Serial.' -ForegroundColor Green }"
echo.
echo راجع ملف DRIVERS_AR.md داخل نفس المجلد لتحميل التعريفات الرسمية عند الحاجة.
echo.
pause
