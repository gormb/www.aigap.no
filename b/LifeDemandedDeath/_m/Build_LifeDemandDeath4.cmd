@echo off
echo Build: [4/5] merge ASTC texture set into "%SITE%"
powershell -NoProfile -ExecutionPolicy Bypass -File "%DIR%reset_site.ps1"
if errorlevel 1 exit /b 1
call "%UAT%" BuildCookRun -project="%PROJECT%" -noP4 -platform=Wasm -clientconfig=Shipping -serverconfig=Shipping -skipbuild -skipcook -stage -pak -iostore -package -nodebuginfo -stagingdirectory="%SITE_ROOT%" -NoCleanStage -WasmAddTextureSet="%ASTC%\Wasm_ASTC" -unattended -utf8output
if errorlevel 1 exit /b 1
del /f /q "%SITE_ROOT%\Wasm.lock" 2>nul
rd /s /q "%SITE_ROOT%\Wasm-Debug" 2>nul
rd /s /q "%LDD_TMP%" 2>nul
exit /b 0
