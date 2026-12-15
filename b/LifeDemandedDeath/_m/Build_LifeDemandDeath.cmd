cd /d "%~dp0"
@REM  rd /s /q Wasm_ASTC & rd /s /q Wasm_ASTC-Debug

call "C:\UE_5.9\Engine\Build\BatchFiles\RunUAT.bat" BuildCookRun ^
 -project="C:\doc\LifeDemandDeath\LifeDemandDeath.uproject" -noP4 -installed ^
 -platform=Wasm -cookflavor=ASTC -clientconfig=Shipping -serverconfig=Shipping ^
 -skipbuild -cook -allmaps -stage -pak -package -nodebuginfo ^
 -archive -archivedirectory="C:\doc\www.aigap.no\b\LifeDemandedDeath\_m" || exit /b 1

copy /Y "Build_Overwrite\index.html" "Wasm_ASTC\" >nul
copy /Y "Build_Overwrite\wasm-br-worker.js" "Wasm_ASTC\" >nul
copy /Y "Build_Overwrite\coi-serviceworker.js" "Wasm_ASTC\" >nul