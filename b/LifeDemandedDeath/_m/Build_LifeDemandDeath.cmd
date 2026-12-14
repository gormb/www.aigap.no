@echo off

@REM  rd /s /q Wasm & rd /s /q Wasm-Debug

call "C:\UE_5.9\Engine\Build\BatchFiles\RunUAT.bat" BuildCookRun ^
 -project="C:\doc\LifeDemandDeath\LifeDemandDeath.uproject" -noP4 -installed ^
 -platform=Wasm -cookflavor=ASTC -clientconfig=Shipping -serverconfig=Shipping ^
 -skipbuild -cook -stage -pak -package ^
 -archive -archivedirectory="C:\doc\www.aigap.no\b\LifeDemandedDeath\_astc" || exit /b 1

call "C:\UE_5.9\Engine\Build\BatchFiles\RunUAT.bat" BuildCookRun ^
 -project="C:\doc\LifeDemandDeath\LifeDemandDeath.uproject" -noP4 -installed ^
 -platform=Wasm -clientconfig=Shipping -serverconfig=Shipping ^
 -skipbuild -skipcook -stage -pak -package -nodebuginfo ^
 -WasmAddTextureSet="C:\doc\www.aigap.no\b\LifeDemandedDeath\_astc\Wasm_ASTC" ^
 -archive -archivedirectory="C:\doc\www.aigap.no\b\LifeDemandedDeath\_m" || exit /b 1

copy /Y "Build_Overwrite\wasm-br-worker.js" "Wasm\" >nul
copy /Y "Build_Overwrite\coi-serviceworker.js" "Wasm\" >nul
powershell -NoProfile -Command "$p='Wasm\index.html';$c=Get-Content -Raw $p;$i=$c.IndexOf('<head>');if($i-ge0){$c=$c.Insert($i+6,\"<script src='coi-serviceworker.js'></script><script>navigator.serviceWorker?.register('wasm-br-worker.js')</script>\");Set-Content -Path $p -Value $c -NoNewline}"
