Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
[System.Windows.Forms.Application]::EnableVisualStyles()

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$DistDir = Join-Path $ScriptDir 'dist'
$DriversDir = Join-Path $ScriptDir 'drivers'

# Auto-detect Windows architecture (x64 vs ia32/x86)
$Is64 = [Environment]::Is64BitOperatingSystem
$Arch = if ($Is64) { 'x64' } else { 'ia32' }
$ArchLabel = if ($Is64) { '64-bit (x64)' } else { '32-bit (x86 / ia32)' }

function Find-Installer([string]$kind) {
  $candidates = @(
    (Join-Path $DistDir "ERT-OS-4000-$kind-V3.2.0.1-$Arch.exe"),
    (Join-Path $ScriptDir "ERT-OS-4000-$kind-V3.2.0.1-$Arch.exe")
  )
  foreach ($c in $candidates) {
    if (Test-Path $c) { return $c }
  }
  return $null
}

$SetupExe = Find-Installer 'Setup'
$PortableExe = Find-Installer 'Portable'

$Form = New-Object System.Windows.Forms.Form
$Form.Text = 'ERT OS 4000 - Smart Setup Launcher (V3.2.0.1)'
$Form.Size = New-Object System.Drawing.Size(560, 460)
$Form.StartPosition = 'CenterScreen'
$Form.FormBorderStyle = 'FixedDialog'
$Form.MaximizeBox = $false
$Form.BackColor = [System.Drawing.Color]::FromArgb(7, 15, 31)
$Form.ForeColor = [System.Drawing.Color]::FromArgb(241, 245, 249)
$Form.Font = New-Object System.Drawing.Font('Segoe UI', 10)

$Title = New-Object System.Windows.Forms.Label
$Title.Location = New-Object System.Drawing.Point(20, 14)
$Title.Size = New-Object System.Drawing.Size(510, 34)
$Title.Font = New-Object System.Drawing.Font('Segoe UI', 15, [System.Drawing.FontStyle]::Bold)
$Title.ForeColor = [System.Drawing.Color]::FromArgb(253, 224, 71)
$Form.Controls.Add($Title)

$SysInfo = New-Object System.Windows.Forms.Label
$SysInfo.Location = New-Object System.Drawing.Point(20, 52)
$SysInfo.Size = New-Object System.Drawing.Size(510, 40)
$SysInfo.ForeColor = [System.Drawing.Color]::FromArgb(125, 211, 252)
$Form.Controls.Add($SysInfo)

$LangLbl = New-Object System.Windows.Forms.Label
$LangLbl.Location = New-Object System.Drawing.Point(20, 102)
$LangLbl.Size = New-Object System.Drawing.Size(200, 26)
$Form.Controls.Add($LangLbl)

$LangBox = New-Object System.Windows.Forms.ComboBox
$LangBox.Location = New-Object System.Drawing.Point(230, 100)
$LangBox.Size = New-Object System.Drawing.Size(300, 28)
$LangBox.DropDownStyle = 'DropDownList'
[void]$LangBox.Items.Add('العربية (Arabic)')
[void]$LangBox.Items.Add('English')
$LangBox.SelectedIndex = 0
$Form.Controls.Add($LangBox)

$ChkInstall = New-Object System.Windows.Forms.CheckBox
$ChkInstall.Location = New-Object System.Drawing.Point(20, 145)
$ChkInstall.Size = New-Object System.Drawing.Size(510, 28)
$ChkInstall.Checked = ($null -ne $SetupExe)
$ChkInstall.Enabled = ($null -ne $SetupExe)
$Form.Controls.Add($ChkInstall)

$ChkKiosk = New-Object System.Windows.Forms.CheckBox
$ChkKiosk.Location = New-Object System.Drawing.Point(20, 180)
$ChkKiosk.Size = New-Object System.Drawing.Size(510, 28)
$ChkKiosk.Checked = $false
$Form.Controls.Add($ChkKiosk)

$ChkDrivers = New-Object System.Windows.Forms.CheckBox
$ChkDrivers.Location = New-Object System.Drawing.Point(20, 215)
$ChkDrivers.Size = New-Object System.Drawing.Size(510, 28)
$ChkDrivers.Checked = $true
$Form.Controls.Add($ChkDrivers)

$ChkLaunch = New-Object System.Windows.Forms.CheckBox
$ChkLaunch.Location = New-Object System.Drawing.Point(20, 250)
$ChkLaunch.Size = New-Object System.Drawing.Size(510, 28)
$ChkLaunch.Checked = $true
$Form.Controls.Add($ChkLaunch)

$StatusLbl = New-Object System.Windows.Forms.Label
$StatusLbl.Location = New-Object System.Drawing.Point(20, 290)
$StatusLbl.Size = New-Object System.Drawing.Size(510, 44)
$StatusLbl.ForeColor = [System.Drawing.Color]::FromArgb(134, 239, 172)
$Form.Controls.Add($StatusLbl)

$BtnStart = New-Object System.Windows.Forms.Button
$BtnStart.Location = New-Object System.Drawing.Point(20, 350)
$BtnStart.Size = New-Object System.Drawing.Size(245, 48)
$BtnStart.BackColor = [System.Drawing.Color]::FromArgb(22, 163, 74)
$BtnStart.ForeColor = [System.Drawing.Color]::White
$BtnStart.FlatStyle = 'Flat'
$BtnStart.Font = New-Object System.Drawing.Font('Segoe UI', 11, [System.Drawing.FontStyle]::Bold)
$Form.Controls.Add($BtnStart)

$BtnDrv = New-Object System.Windows.Forms.Button
$BtnDrv.Location = New-Object System.Drawing.Point(280, 350)
$BtnDrv.Size = New-Object System.Drawing.Size(250, 48)
$BtnDrv.BackColor = [System.Drawing.Color]::FromArgb(30, 58, 138)
$BtnDrv.ForeColor = [System.Drawing.Color]::FromArgb(253, 224, 71)
$BtnDrv.FlatStyle = 'Flat'
$BtnDrv.Font = New-Object System.Drawing.Font('Segoe UI', 10, [System.Drawing.FontStyle]::Bold)
$Form.Controls.Add($BtnDrv)

function Apply-Lang {
  $isAr = ($LangBox.SelectedIndex -eq 0)
  if ($isAr) {
    $Form.RightToLeft = 'Yes'
    $Form.RightToLeftLayout = $true
    $Title.Text = 'ERT OS 4000 — معالج التثبيت الذكي V3.2.0.1'
    $SysInfo.Text = "النظام المكتشف تلقائياً: Windows $ArchLabel`r`nالنسخة المختارة: " + ($(if ($SetupExe) { Split-Path -Leaf $SetupExe } else { 'غير موجودة بجانب المعالج' }))
    $LangLbl.Text = 'لغة المعالج / Language:'
    $ChkInstall.Text = "تثبيت البرنامج تلقائياً ($ArchLabel)"
    $ChkKiosk.Text = 'تفعيل وضع الكشك والتشغيل الذاتي عند فتح الويندوز (--kiosk)'
    $ChkDrivers.Text = 'فحص وتثبيت تعريفات USB-Serial وGPS المتاحة'
    $ChkLaunch.Text = 'تشغيل ERT OS 4000 فور انتهاء التثبيت'
    $BtnStart.Text = '🚀 ابدأ التثبيت الآن'
    $BtnDrv.Text = '🔌 دليل التعريفات 32/64'
    $StatusLbl.Text = 'جاهز — اختر الخيارات المطلوبة ثم اضغط ابدأ التثبيت.'
  } else {
    $Form.RightToLeft = 'No'
    $Form.RightToLeftLayout = $false
    $Title.Text = 'ERT OS 4000 — Smart Setup Wizard V3.2.0.1'
    $SysInfo.Text = "Detected OS: Windows $ArchLabel`r`nSelected package: " + ($(if ($SetupExe) { Split-Path -Leaf $SetupExe } else { 'Not found next to wizard' }))
    $LangLbl.Text = 'Wizard Language:'
    $ChkInstall.Text = "Install ERT OS 4000 automatically ($ArchLabel)"
    $ChkKiosk.Text = 'Enable exclusive Kiosk auto-start mode (--kiosk)'
    $ChkDrivers.Text = 'Check & install available USB-Serial / GPS drivers'
    $ChkLaunch.Text = 'Launch ERT OS 4000 when finished'
    $BtnStart.Text = '🚀 Start Setup'
    $BtnDrv.Text = '🔌 Drivers Guide 32/64'
    $StatusLbl.Text = 'Ready — choose your options and click Start Setup.'
  }
}

$LangBox.Add_SelectedIndexChanged({ Apply-Lang })
Apply-Lang

$BtnDrv.Add_Click({
  $guide = Join-Path $DriversDir 'DRIVERS_AR.md'
  if (Test-Path $guide) { Start-Process notepad.exe $guide }
})

$BtnStart.Add_Click({
  $isAr = ($LangBox.SelectedIndex -eq 0)
  $BtnStart.Enabled = $false
  try {
    if ($ChkInstall.Checked -and $SetupExe) {
      $StatusLbl.Text = if ($isAr) { 'جارٍ تثبيت البرنامج...' } else { 'Installing ERT OS 4000...' }
      $Form.Refresh()
      Start-Process -FilePath $SetupExe -Wait
    }

    if ($ChkKiosk.Checked) {
      $en = Join-Path $ScriptDir 'enable-kiosk-autostart.bat'
      if (Test-Path $en) {
        $StatusLbl.Text = if ($isAr) { 'جارٍ تفعيل وضع الكشك...' } else { 'Enabling Kiosk auto-start...' }
        $Form.Refresh()
        Start-Process cmd.exe -ArgumentList "/c `"$en`"" -Wait
      }
    } else {
      $dis = Join-Path $ScriptDir 'disable-kiosk-autostart.bat'
      if (Test-Path $dis) {
        Start-Process cmd.exe -ArgumentList "/c echo.| `"$dis`"" -WindowStyle Hidden -Wait
      }
    }

    if ($ChkDrivers.Checked) {
      $instDir = Join-Path $DriversDir 'installers'
      if (Test-Path $instDir) {
        Get-ChildItem $instDir -File | Where-Object { $_.Extension -in '.exe', '.msi' } | ForEach-Object {
          $StatusLbl.Text = $(if ($isAr) { 'جارٍ تثبيت التعريف: ' } else { 'Installing driver: ' }) + $_.Name
          $Form.Refresh()
          if ($_.Extension -eq '.msi') { Start-Process msiexec.exe -ArgumentList "/i `"$($_.FullName)`"" -Wait }
          else { Start-Process -FilePath $_.FullName -Wait }
        }
      }
      $chk = Join-Path $DriversDir 'check-drivers.bat'
      if (Test-Path $chk) {
        Start-Process cmd.exe -ArgumentList "/c `"$chk`"" -Wait
      }
    }

    $StatusLbl.Text = if ($isAr) { '✅ اكتمل الإعداد بنجاح!' } else { '✅ Setup completed successfully!' }

    if ($ChkLaunch.Checked) {
      $installed = @(
        (Join-Path $env:LOCALAPPDATA 'Programs\ERT OS 4000\ERT OS 4000.exe'),
        (Join-Path $env:ProgramFiles 'ERT OS 4000\ERT OS 4000.exe'),
        $(if (${env:ProgramFiles(x86)}) { Join-Path ${env:ProgramFiles(x86)} 'ERT OS 4000\ERT OS 4000.exe' } else { '' }),
        $PortableExe
      ) | Where-Object { $_ -and (Test-Path $_) } | Select-Object -First 1
      if ($installed) {
        if ($ChkKiosk.Checked) {
          Start-Process -FilePath $installed -ArgumentList '--kiosk'
        } else {
          Start-Process -FilePath $installed
        }
      }
    }
  } finally {
    $BtnStart.Enabled = $true
  }
})

[void]$Form.ShowDialog()
