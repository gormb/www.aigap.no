@echo off
@REM Rerunnable LifeDemandDeath Wasm build. The hosted site folder (..\Wasm) IS the UAT stage of the deployment root .. :
@REM   [1] compile Shipping, cook, stage BC, package directly into ..\Wasm
@REM   [2] cook + stage ASTC into the transient _m\tmp\astc
@REM   [3] mark the ASTC stage as texture-compression-astc
@REM   [4] merge the ASTC texture set into ..\Wasm
@REM   [5] finalize ..\Wasm in place (prune stale paks, gzip .wasm, shim, index.html), release check
@REM
@REM Usage: Build_LifeDemandDeath.cmd [steps]
@REM   steps is a string of digits 1-5 naming the steps to run, in that order. Default (no argument): 12345.
@REM   Examples: Build_LifeDemandDeath.cmd 4      only step 4
@REM             Build_LifeDemandDeath.cmd 45     steps 4 then 5
@REM             Build_LifeDemandDeath.cmd 1 2 4  steps 1, 2 and 4
@REM   The step bodies live in Build_LifeDemandDeath1.cmd .. Build_LifeDemandDeath5.cmd and contain commands only;
@REM   all comments and parameter handling are here. Override LDD_UAT, LDD_PROJECT or (lowercase) LDD_MAP in the environment.
setlocal EnableExtensions EnableDelayedExpansion
set "ERRORLEVEL="
cd /d "%~dp0" || exit /b 1

set "STEPS=%*"
if not defined STEPS set "STEPS=12345"
set "STEPS=!STEPS: =!"
echo(!STEPS!| findstr /r /c:"^[1-5][1-5]*$" >nul
if errorlevel 1 (
  echo Build: steps must be digits 1-5, got: !STEPS!
  exit /b 2
)

set "DIR=%~dp0"
if not defined LDD_UAT     set "LDD_UAT=C:\UE_5.9\Engine\Build\BatchFiles\RunUAT.bat"
if not defined LDD_PROJECT set "LDD_PROJECT=C:\doc\LifeDemandDeath\LifeDemandDeath.uproject"

@REM Leave LDD_MAP undefined to cook all maps; set it to a map package path to cook only that map.
set "MAP_ARG="
set "COOK_ALL_ARG="
if defined LDD_MAP (
  set "MAP_ARG=-map=!LDD_MAP!"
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

set "I=0"
:next_step
set "S=!STEPS:~%I%,1!"
if not defined S goto done
call "%DIR%Build_LifeDemandDeath!S!.cmd"
if errorlevel 1 exit /b 1
set /a I+=1
goto next_step

:done
echo Build: SUCCESS
endlocal
exit /b 0
