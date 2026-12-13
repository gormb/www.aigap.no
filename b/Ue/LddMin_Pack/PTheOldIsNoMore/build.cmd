@echo off
set "UE_ROOT=C:\UE_5.9"
set "PROJECT=C:\doc\LifeDemandDeath\LifeDemandDeath.uproject"
set "DEPLOY_ROOT=C:\doc\www.aigap.no\b\Ue\LddMin_Pack\PTheOldIsNoMore"
set "OUT_DIR=%DEPLOY_ROOT%\wasm"

if exist "%OUT_DIR%" rmdir /s /q "%OUT_DIR%" || exit /b 1

call "%UE_ROOT%\Engine\Build\BatchFiles\RunUAT.bat" BuildCookRun ^
  -project="%PROJECT%" ^
  -platform=Wasm ^
  -clientconfig=Shipping ^
  -build -cook -stage -pak -iostore ^
  -package -archive ^
  -archivedirectory="%DEPLOY_ROOT%" ^
  -unattended -nop4 || exit /b 1

del /s /q "%OUT_DIR%\*.psym" "%OUT_DIR%\*.symbols" "%OUT_DIR%\UnrealGame.wasm" >nul 2>&1