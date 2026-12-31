@echo off
@REM Rerunnable LifeDemandDeath Wasm build. The hosted site folder (..\Wasm) IS the UAT stage of the deployment root .. :
@REM   [1] compile Shipping, cook, stage BC, package directly into ..\Wasm
@REM   [2] cook + stage ASTC into the transient _m\tmp\astc
@REM   [3] mark the ASTC stage as texture-compression-astc
@REM   [4] merge the ASTC texture set into ..\Wasm
@REM   [5] finalize ..\Wasm in place (prune stale paks, gzip .wasm, shim, index.html), release check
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
@REM UAT stages into <stagingdirectory>\Wasm (BC) or <stagingdirectory>\Wasm_ASTC (ASTC).
@REM The hosted folder ..\Wasm is that "Wasm" subfolder of the deployment root .. (b\LifeDemandedDeath).
for %%I in ("%DIR%..") do set "SITE_ROOT=%%~fI"
set "SITE=%SITE_ROOT%\Wasm"
for %%I in ("%DIR%tmp")    do set "LDD_TMP=%%~fI"
set "ASTC=%LDD_TMP%\astc"

if not exist "%UAT%" (
  echo Build: RunUAT not found: "%UAT%"
  exit /b 1
)
if not exist "%PROJECT%" (
  echo Build: project not found: "%PROJECT%"
  exit /b 1
)
if not exist "%SITE%" mkdir "%SITE%"
if not exist "%LDD_TMP%" mkdir "%LDD_TMP%"

@REM Clear the previous generated output in ..\Wasm (hand-authored files there are kept): UAT must not clean the folder
@REM itself (-NoCleanStage would be too late: UAT would delete it entirely), and UnrealPak cannot overwrite existing paks.
powershell -NoProfile -ExecutionPolicy Bypass -File "%DIR%reset_site.ps1"
if errorlevel 1 exit /b 1

echo Build: [1/5] BC Shipping build + cook + stage + package into "%SITE%"
call "%UAT%" BuildCookRun -project="%PROJECT%" -noP4 ^
 -platform=Wasm -clientconfig=Shipping -serverconfig=Shipping ^
 -build -cook %MAP_ARG% %COOK_ALL_ARG% -stage -pak -iostore -package -nodebuginfo ^
 -stagingdirectory="%SITE_ROOT%" -NoCleanStage -nocompileeditor -unattended -utf8output
if errorlevel 1 exit /b 1
if not exist "%SITE%\index.html" (
  echo Build: stage missing: "%SITE%\index.html"
  exit /b 1
)

echo Build: [2/5] ASTC cook + stage + package from the same binaries into "%ASTC%\Wasm_ASTC"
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

echo Build: [4/5] merge ASTC texture set into "%SITE%"
@REM fresh stage again: clear the BC stage's generated files so UAT repackages with the merged texture set (no pak conflicts)
powershell -NoProfile -ExecutionPolicy Bypass -File "%DIR%reset_site.ps1"
if errorlevel 1 exit /b 1
call "%UAT%" BuildCookRun -project="%PROJECT%" -noP4 ^
 -platform=Wasm -clientconfig=Shipping -serverconfig=Shipping ^
 -skipbuild -skipcook -stage -pak -iostore -package -nodebuginfo ^
 -stagingdirectory="%SITE_ROOT%" -NoCleanStage -WasmAddTextureSet="%ASTC%\Wasm_ASTC" -unattended -utf8output
if errorlevel 1 exit /b 1

@REM UAT writes staging bookkeeping next to the stage folder ("<stagingdirectory>\Wasm.lock", "Wasm-Debug\"); not needed to host
del /f /q "%SITE_ROOT%\Wasm.lock" 2>nul
rd /s /q "%SITE_ROOT%\Wasm-Debug" 2>nul
rd /s /q "%LDD_TMP%"

echo Build: [5/5] finalize "%SITE%" in place and release check
powershell -NoProfile -ExecutionPolicy Bypass -File "%DIR%finalize_wasm.ps1"
if errorlevel 1 exit /b 1
py -3 "%DIR%release_check.py"
if errorlevel 1 exit /b 1

echo Build: SUCCESS
endlocal