@echo off
@REM Clean generated LifeDemandDeath Wasm outputs: the generated files in the hosted site folder ..\Wasm (authored files
@REM there are kept by reset_site.ps1), the transient ASTC stage _m\tmp and UAT cook caches. Scripts, docs, Content,
@REM Configs, proto and plans are left alone. The build itself never cleans; run this only for a full rebuild / clean tree.
setlocal EnableExtensions
cd /d "%~dp0" || exit /b 1
set "PROJECT_SAVED=C:\doc\LifeDemandDeath\Saved"

powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0reset_site.ps1"
if errorlevel 1 exit /b 1

@REM transient ASTC stage, UAT cook caches, and folders of the old layout (if still present)
@REM NOTE: ..\Wasm is the live hosted site folder; reset_site.ps1 above removes only its generated files
@REM and keeps hand-authored files there, so it must not be listed for whole-folder removal here.
for %%D in (
  "%~dp0..\Wasm-Debug"
  "%~dp0tmp"
  "%~dp0Wasm_ASTC"
  "%~dp0Wasm_ASTC-Debug"
  "%~dp0_archive"
  "%~dp0_dual"
  "%PROJECT_SAVED%\Cooked\Wasm"
  "%PROJECT_SAVED%\Cooked\Wasm_ASTC"
  "%PROJECT_SAVED%\StagedBuilds\Wasm"
  "%PROJECT_SAVED%\StagedBuilds\Wasm-Debug"
  "%PROJECT_SAVED%\StagedBuilds\Wasm_ASTC"
  "%PROJECT_SAVED%\StagedBuilds\Wasm_ASTC-Debug"
  "%PROJECT_SAVED%\Temp\Wasm"
) do (
  if exist "%%~D" (
    echo clean: removing "%%~D"
    rd /s /q "%%~D"
    if errorlevel 1 exit /b 1
  )
)

for %%F in (
  "%~dp0..\Wasm.lock"
  "%~dp0_build_run.log"
  "%PROJECT_SAVED%\StagedBuilds\Wasm.lock"
  "%PROJECT_SAVED%\StagedBuilds\Wasm_ASTC.lock"
) do (
  if exist "%%~F" (
    echo clean: removing "%%~F"
    del /f /q "%%~F"
    if errorlevel 1 exit /b 1
  )
)
echo clean: done
endlocal
