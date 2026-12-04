@echo off
chcp 65001 >nul
echo Dang cai con AI dung video Editor... (10-30 phut tuy mang, dung tat cua so)
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0cai-dat-editor.ps1" %*
echo.
pause
