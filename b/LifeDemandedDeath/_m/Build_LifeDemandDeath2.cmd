@echo off
echo Build: [2/5] ASTC cook + stage + package from the same binaries into "%ASTC%\Wasm_ASTC"
call "%UAT%" BuildCookRun -project="%PROJECT%" -noP4 -platform=Wasm -clientconfig=Shipping -serverconfig=Shipping -cookflavor=ASTC -skipbuild -cook %MAP_ARG% %COOK_ALL_ARG% -stage -pak -iostore -package -nodebuginfo -stagingdirectory="%ASTC%" -unattended -utf8output
if errorlevel 1 exit /b 1
if not exist "%ASTC%\Wasm_ASTC\index.html" (
  echo Build: ASTC stage missing: "%ASTC%\Wasm_ASTC\index.html"
  exit /b 1
)
exit /b 0
