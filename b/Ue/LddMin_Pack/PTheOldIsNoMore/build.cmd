@echo off
set "UE_ROOT=C:\UE_5.9"
set "PROJECT=C:\doc\LifeDemandDeath\LifeDemandDeath.uproject"
set "OUT_DIR=C:\doc\www.aigap.no\b\Ue\LddMin_Pack\PTheOldIsNoMore\wasm"
set "STAGE_ROOT=C:\doc\www.aigap.no\b\Ue\LddMin_Pack\PTheOldIsNoMore\_stage_tmp"

if exist "%OUT_DIR%" rmdir /s /q "%OUT_DIR%" || exit /b 1
if exist "%STAGE_ROOT%" rmdir /s /q "%STAGE_ROOT%"

call "%UE_ROOT%\Engine\Build\BatchFiles\RunUAT.bat" BuildCookRun ^
  -project="%PROJECT%" ^
  -platform=Wasm ^
  -clientconfig=Shipping ^
  -build -cook -stage -pak ^
  -stagingdirectory="%STAGE_ROOT%" ^
  -unattended -nop4 || exit /b 1

mkdir "%OUT_DIR%"
for /d %%D in ("%STAGE_ROOT%\*") do (
  robocopy "%%D" "%OUT_DIR%" /E /NFL /NDL /NJH /NJS /NP >nul
  if errorlevel 8 exit /b 1
)

rmdir /s /q "%STAGE_ROOT%"
del /s /q "%OUT_DIR%\*.psym" "%OUT_DIR%\*.symbols" "%OUT_DIR%\UnrealGame.wasm" >nul 2>&1
