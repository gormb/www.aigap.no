@echo off
echo Build: [1/5] BC Shipping build + cook + stage + package into "%SITE%"
powershell -NoProfile -ExecutionPolicy Bypass -File "%DIR%reset_site.ps1"
if errorlevel 1 exit /b 1
call "%UAT%" BuildCookRun -project="%PROJECT%" -noP4 -platform=Wasm -clientconfig=Shipping -serverconfig=Shipping -build -cook %MAP_ARG% %COOK_ALL_ARG% -stage -pak -iostore -package -nodebuginfo -stagingdirectory="%SITE_ROOT%" -NoCleanStage -nocompileeditor -unattended -utf8output
if errorlevel 1 exit /b 1
if not exist "%SITE%\index.html" (
  echo Build: stage missing: "%SITE%\index.html"
  exit /b 1
)
exit /b 0
