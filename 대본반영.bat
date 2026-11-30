@echo off
chcp 65001 >nul
cd /d "%~dp0"
python "%~dp0대본반영.py"
if errorlevel 1 pause