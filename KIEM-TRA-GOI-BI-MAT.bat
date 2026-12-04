@echo off
chcp 65001 >nul
echo KIEM TRA GOI BI MAT: thu mat khau va xem trong goi co gi. KHONG ghi de file nao.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0bi-mat.ps1" -KiemTra
echo.
pause
