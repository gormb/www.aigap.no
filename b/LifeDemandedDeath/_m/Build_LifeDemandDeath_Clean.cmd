@echo off
@REM Clean generated LifeDemandDeath Wasm outputs only. Scripts, docs, Content, Configs, proto and plans are left alone.
@REM The published site folder ..\Wasm is source-controlled and must never be deleted here; publish_wasm.ps1 updates it.
setlocal EnableExtensions
cd /d "%~dp0" || exit /b 1
set "PROJECT_SAVED=C:\doc\LifeDemandDeath\Saved"

for %%D in (
  "%~dp0Wasm"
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