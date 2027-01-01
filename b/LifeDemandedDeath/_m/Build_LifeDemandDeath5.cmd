@echo off
echo Build: [5/5] finalize "%SITE%" in place and release check
powershell -NoProfile -ExecutionPolicy Bypass -File "%DIR%finalize_wasm.ps1"
if errorlevel 1 exit /b 1
py -3 "%DIR%release_check.py"
if errorlevel 1 exit /b 1
exit /b 0
