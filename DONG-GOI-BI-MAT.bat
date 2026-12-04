@echo off
chcp 65001 >nul
echo DONG GOI BI MAT: so giao thuc Claude, tri nho, API key (OpenMontage\.env) - ma hoa bang mat khau anh tu dat.
echo Mat khau it nhat 10 ky tu. QUEN MAT KHAU = KHONG MO DUOC.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0bi-mat.ps1" -DongGoi
echo.
pause
