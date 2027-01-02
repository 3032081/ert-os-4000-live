@echo off
chcp 65001 >nul
title ERT OS 4000 - فحص منافذ COM وتعريفات USB-Serial
echo ====================================================================
echo   ERT OS 4000 - فحص منافذ COM وتعريفات USB-Serial (قراءة فقط)
echo ====================================================================
echo.
powershell -NoProfile -NonInteractive -Command ^
  "Write-Host '--- منافذ COM المتصلة (Ports) ---' -ForegroundColor Cyan; " ^
  "$ports = Get-CimInstance -ClassName Win32_PnPEntity -ErrorAction SilentlyContinue | Where-Object { $_.Name -match '\(COM\d+\)' }; " ^
  "if ($ports) { $ports | Sort-Object Name | Format-Table Status, Name, Manufacturer -AutoSize } else { Write-Host 'لا توجد منافذ COM متصلة حالياً.' -ForegroundColor Yellow }; " ^
  "Write-Host '--- أجهزة USB-Serial بها خطأ تعريف (إن وجدت) ---' -ForegroundColor Cyan; " ^
  "$bad = Get-CimInstance -ClassName Win32_PnPEntity -ErrorAction SilentlyContinue | Where-Object { $_.Status -ne 'OK' -and ($_.Name -match 'USB|Serial|COM|CH34|CP210|FTDI|STM|PL2303|GPS|UART') }; " ^
  "if ($bad) { $bad | Format-Table Status, Name, ConfigManagerErrorCode -AutoSize } else { Write-Host 'لا توجد أخطاء تعريفات ظاهرة لأجهزة USB-Serial.' -ForegroundColor Green }"
echo.
echo راجع دليل التثبيت والتعريفات في docs\reviews\install-guide.md لتحميل التعريفات الرسمية عند الحاجة.
echo.
pause
