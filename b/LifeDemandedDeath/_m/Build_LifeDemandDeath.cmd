@REM  rd /s /q Wasm & rd /s /q Wasm-Debug

call "C:\UE_5.9\Engine\Build\BatchFiles\RunUAT.bat" BuildCookRun ^
 -project="C:\doc\LifeDemandDeath\LifeDemandDeath.uproject" -noP4 -installed ^
 -platform=Wasm -clientconfig=Shipping -serverconfig=Shipping ^
 -cook -allmaps -stage -pak -package -nodebuginfo ^
 -archive -archivedirectory="C:\doc\www.aigap.no\b\LifeDemandedDeath\_m" || exit /b 1

copy /Y "Build_Overwrite\index.html" "Wasm\" >nul
copy /Y "Build_Overwrite\wasm-br-worker.js" "Wasm\" >nul
copy /Y "Build_Overwrite\coi-serviceworker.js" "Wasm\" >nul

