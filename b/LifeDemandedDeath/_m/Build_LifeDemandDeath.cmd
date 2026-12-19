cd /d "%~dp0"

call "C:\UE_5.9\Engine\Build\BatchFiles\RunUAT.bat" BuildCookRun ^
 -project="C:\doc\LifeDemandDeath\LifeDemandDeath.uproject" -noP4 ^
 -platform=Wasm -cookflavor=ASTC -clientconfig=Shipping -serverconfig=Shipping ^
 -build -cook -map=/Game/FirstPerson/Lvl_FirstPerson -stage -pak -iostore -package -nodebuginfo ^
 -archive -archivedirectory="C:\doc\www.aigap.no\b\LifeDemandedDeath\_m\_archive" -unattended -utf8output || exit /b 1

if exist "Build_Overwrite\index.html" copy /Y "Build_Overwrite\index.html" "_archive\Wasm_ASTC\"
copy /Y "Build_Overwrite\wasm-br-worker.js" "_archive\Wasm_ASTC\"
copy /Y "Build_Overwrite\coi-serviceworker.js" "_archive\Wasm_ASTC\"