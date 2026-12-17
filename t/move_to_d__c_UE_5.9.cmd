@echo off
set "SCRIPT=%~dp0move_to_d.cmd"

for %%P in (
    "C:\UE_5.9\Engine\Content|D:\c_UE_5.9_Engine_Content"
    "C:\UE_5.9\Engine\Documentation|D:\c_UE_5.9_Engine_Documentation"
    "C:\UE_5.9\Samples|D:\c_UE_5.9_Samples"
    "C:\UE_5.9\FeaturePacks|D:\c_UE_5.9_FeaturePacks"
    "C:\UE_5.9\Templates|D:\c_UE_5.9_Templates"
) do for /f "tokens=1,2 delims=|" %%A in ("%%~P") do if exist "%%~A" start "%%~nxA -> D:" cmd /k ""%SCRIPT%" "%%~A" "%%~B" "%~dp0move_to_d__%%~nxB.log""
