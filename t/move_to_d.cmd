@echo off
if exist "%~2" exit /b 1
set "LOG=%~3"
if not defined LOG set "LOG=%~dpn0.log"
if not exist "%~d2\" (
    >>"%LOG%" echo [%DATE% %TIME%] FAILED drive %~d2 not available
    exit /b 1
)
>>"%LOG%" echo [%DATE% %TIME%] START "%~1" -^> "%~2"
robocopy "%~1" "%~2" /E /MOVE /R:1 /W:1 /LOG+:"%LOG%"
if errorlevel 8 (
    >>"%LOG%" echo [%DATE% %TIME%] FAILED robocopy errorlevel %errorlevel%
    exit /b 1
)
if exist "%~1" rmdir "%~1"
mklink /J "%~1" "%~2" >>"%LOG%" 2>&1
>>"%LOG%" echo [%DATE% %TIME%] DONE "%~1" -^> "%~2"
