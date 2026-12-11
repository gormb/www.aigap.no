@echo off
setlocal EnableDelayedExpansion

set "UE_ROOT=C:\UE_5.9"
set "PROJECT=C:\doc\LifeDemandDeath\LifeDemandDeath.uproject"
set "OUT_DIR=C:\doc\www.aigap.no\b\Ue\LddMin_Pack\PTheOldIsNoMore\Wasm"
set "PREV_ZIP=C:\doc\www.aigap.no\b\Ue\LddMin_Pack\PTheOldIsNoMore\prev.zip"
set "STAGE_ROOT=C:\doc\www.aigap.no\b\Ue\LddMin_Pack\PTheOldIsNoMore\_stage_tmp"

if exist "%OUT_DIR%" (
  echo Archiving existing Wasm folder to "%PREV_ZIP%"...
  powershell -NoProfile -Command "Compress-Archive -Path '%OUT_DIR%\*' -DestinationPath '%PREV_ZIP%' -Force"
  if errorlevel 1 (
    echo ERROR: Failed to create prev.zip
    exit /b 1
  )
  echo Removing old Wasm folder...
  rmdir /s /q "%OUT_DIR%"
  if errorlevel 1 (
    echo ERROR: Failed to remove old Wasm folder
    exit /b 1
  )
)

if exist "%STAGE_ROOT%" rmdir /s /q "%STAGE_ROOT%"

echo Building and staging LifeDemandDeath for Wasm (Shipping)...
call "%UE_ROOT%\Engine\Build\BatchFiles\RunUAT.bat" BuildCookRun ^
  -project="%PROJECT%" ^
  -platform=Wasm ^
  -clientconfig=Shipping ^
  -build -cook -stage -pak ^
  -stagingdirectory="%STAGE_ROOT%" ^
  -unattended -nop4
if errorlevel 1 (
  echo ERROR: RunUAT BuildCookRun failed
  exit /b 1
)

mkdir "%OUT_DIR%"
for /d %%D in ("%STAGE_ROOT%\*") do (
  robocopy "%%D" "%OUT_DIR%" /E /NFL /NDL /NJH /NJS /NP >nul
  if errorlevel 8 (
    echo ERROR: Failed copying staged output to Wasm folder
    exit /b 1
  )
)

rmdir /s /q "%STAGE_ROOT%"
del /s /q "%OUT_DIR%\*.psym" >nul 2>&1

echo Compressing any files larger than 100 MiB to .gz...
powershell -NoProfile -Command "$lim=104857600; Get-ChildItem -Path '%OUT_DIR%' -Recurse -File | Where-Object { $_.Length -gt $lim -and $_.Extension -ne '.gz' } | ForEach-Object { $src=$_.FullName; $dst=$src+'.gz'; $in=[System.IO.File]::OpenRead($src); $out=[System.IO.File]::Create($dst); $gz=New-Object System.IO.Compression.GZipStream($out,[System.IO.Compression.CompressionLevel]::Optimal); $in.CopyTo($gz); $gz.Dispose(); $out.Dispose(); $in.Dispose(); Remove-Item -LiteralPath $src -Force; Write-Host ('Compressed: {0} -> {1:N2} MiB' -f $dst,((Get-Item -LiteralPath $dst).Length/1MB)) }"

echo Checking final file sizes in "%OUT_DIR%" (limit: 100 MiB)...
powershell -NoProfile -Command "$dir='%OUT_DIR%'; $limit=104857600; $over=@(Get-ChildItem $dir -Recurse -File | Where-Object { $_.Length -gt $limit }); if ($over.Count -gt 0) { $over | ForEach-Object { Write-Host ('OVER 100 MiB: {0:N2} MiB - {1}' -f ($_.Length/1MB),$_.FullName) }; exit 1 } else { Write-Host 'All files in Wasm are within 100 MiB.' }"
if errorlevel 1 exit /b 1

echo Done: Shipping output in "%OUT_DIR%" and all files are within 100 MiB.
exit /b 0
