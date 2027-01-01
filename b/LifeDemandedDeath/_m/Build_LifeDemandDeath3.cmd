@echo off
echo Build: [3/5] mark ASTC stage as texture-compression-astc
powershell -NoProfile -ExecutionPolicy Bypass -File "%DIR%patch_astc_meta.ps1" -Index "%ASTC%\Wasm_ASTC\index.html"
if errorlevel 1 exit /b 1
exit /b 0
