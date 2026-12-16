if exist "%~2" exit /b 1
robocopy "%~1" "%~2" /E /COPYALL /MOVE
if %errorlevel% lss 8 (
    takeown /F "%~2" /R /D Y >nul 2>&1
    icacls "%~2" /setowner "*S-1-1-0" /T /C /Q >nul 2>&1
    icacls "%~2" /inheritance:r /grant "*S-1-1-0:(OI)(CI)F" /T /C /Q >nul 2>&1
    if exist "%~1" rmdir "%~1"
    mklink /D "%~1" "%~2"
)
