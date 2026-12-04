@echo off
chcp 65001 >nul
echo MO GOI BI MAT tren may moi (so giao thuc Claude, tri nho, API key).
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0bi-mat.ps1" -MoRa
echo.
pause
