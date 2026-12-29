@echo off
@REM Rerunnable LifeDemandDeath Wasm build:
@REM   compile Shipping -> cook BC stage -> cook ASTC stage -> patch ASTC meta -> merge dual texture set -> publish site -> release check
setlocal EnableExtensions
set "ERRORLEVEL="
cd /d "%~dp0" || exit /b 1

set "DIR=%~dp0"
if not defined LDD_UAT     set "LDD_UAT=C:\UE_5.9\Engine\Build\BatchFiles\RunUAT.bat"
if not defined LDD_PROJECT set "LDD_PROJECT=C:\doc\LifeDemandDeath\LifeDemandDeath.uproject"

@REM Leave LDD_MAP undefined to cook all maps; set it to a map package path to cook only that map.
set "MAP_ARG="
set "COOK_ALL_ARG="
if defined LDD_MAP (
  set "MAP_ARG=-map=%LDD_MAP%"
) else (
  set "COOK_ALL_ARG=-cookall"
)

set "UAT=%LDD_UAT%"
set "PROJECT=%LDD_PROJECT%"
set "DUAL=%DIR%_dual"
set "BC=%DUAL%\Bc"
set "ASTC=%DUAL%\Astc"

if not exist "%UAT%" (
  echo Build: RunUAT not found: "%UAT%"
  exit /b 1
)
if not exist "%PROJECT%" (
  echo Build: project not found: "%PROJECT%"
  exit /b 1
)

if not exist "%DUAL%" mkdir "%DUAL%"
if errorlevel 1 exit /b 1

echo Build: [1/5] BC Shipping build + cook + stage + package
call "%UAT%" BuildCookRun -project="%PROJECT%" -noP4 ^
 -platform=Wasm -clientconfig=Shipping -serverconfig=Shipping ^
 -build -cook %MAP_ARG% %COOK_ALL_ARG% -stage -pak -iostore -package -nodebuginfo ^
 -stagingdirectory="%BC%" -nocompileeditor -unattended -utf8output
if errorlevel 1 exit /b 1
if not exist "%BC%\Wasm\index.html" (
  echo Build: BC stage missing: "%BC%\Wasm\index.html"
  exit /b 1
)

echo Build: [2/5] ASTC cook + stage + package from the same binaries
call "%UAT%" BuildCookRun -project="%PROJECT%" -noP4 ^
 -platform=Wasm -clientconfig=Shipping -serverconfig=Shipping -cookflavor=ASTC ^
 -skipbuild -cook %MAP_ARG% %COOK_ALL_ARG% -stage -pak -iostore -package -nodebuginfo ^
 -stagingdirectory="%ASTC%" -unattended -utf8output
if errorlevel 1 exit /b 1
if not exist "%ASTC%\Wasm_ASTC\index.html" (
  echo Build: ASTC stage missing: "%ASTC%\Wasm_ASTC\index.html"
  exit /b 1
)

echo Build: [3/5] mark ASTC stage as texture-compression-astc
powershell -NoProfile -ExecutionPolicy Bypass -File "%DIR%patch_astc_meta.ps1" -Index "%ASTC%\Wasm_ASTC\index.html"
if errorlevel 1 exit /b 1

echo Build: [4/5] merge ASTC texture set into BC stage
call "%UAT%" BuildCookRun -project="%PROJECT%" -noP4 ^
 -platform=Wasm -clientconfig=Shipping -serverconfig=Shipping ^
 -skipbuild -skipcook -stage -pak -iostore -package -nodebuginfo ^
 -stagingdirectory="%BC%" -WasmAddTextureSet="%ASTC%\Wasm_ASTC" -unattended -utf8output
if errorlevel 1 exit /b 1

echo Build: [5/5] publish local/site folders and release check
powershell -NoProfile -ExecutionPolicy Bypass -File "%DIR%publish_wasm.ps1"
if errorlevel 1 exit /b 1
py -3 "%DIR%release_check.py"
if errorlevel 1 exit /b 1

echo Build: SUCCESS
endlocal