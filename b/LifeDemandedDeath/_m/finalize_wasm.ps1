# In-place finalization of the hosted LifeDemandDeath Wasm folder (..\Wasm) after UAT has staged into it.
#
# ..\Wasm is the build output AND the hosted folder; reset_site.ps1 clears the previous generated files before staging,
# so there is nothing stale to prune here. This script only finishes the fresh stage in place:
#   1. gzips the raw .wasm module to .wasm.gz (GitHub Pages rejects files >= 100 MB) and removes the raw .wasm and .wasm.br
#   2. drops symbol/lock/tmp junk and debug folders
#   3. copies Build_Overwrite\wasm-gzshim.js (page-side gzip decompression), patches index.html to load it before
#      wasm-loader.js, prepends Build_Overwrite\sw-gzshim.js to sw.js (the worker's own .wasm fetches must also read
#      the .wasm.gz sibling) and bumps wasm-loader's swv so browsers replace a cached pre-fix worker at once
#   4. sanity + size report (release_check.py then validates the folder)
param(
    [string]$Site       = (Join-Path $PSScriptRoot '..\Wasm'),
    [string]$Overwrite  = (Join-Path $PSScriptRoot 'Build_Overwrite')
)

$ErrorActionPreference = 'Stop'
function Say($m) { Write-Host ("finalize: " + $m) }

$Site      = [IO.Path]::GetFullPath($Site)
$Overwrite = [IO.Path]::GetFullPath($Overwrite)
$index = Join-Path $Site 'index.html'
$manifestPath = Join-Path $Site 'wasm-manifest.json'
$textureSetsPath = Join-Path $Site 'wasm-texture-sets.json'
if (-not (Test-Path -LiteralPath $index))          { throw "site not staged: $index" }
if (-not (Test-Path -LiteralPath $manifestPath))   { throw "manifest missing: $manifestPath" }
if (-not (Test-Path -LiteralPath $textureSetsPath)) { throw "texture sets missing: $textureSetsPath" }

# ---- 1. gzip the raw module in place and drop the unused .wasm.br ----
$bin = Join-Path $Site 'LifeDemandDeath\Binaries\Wasm'
$raw = @(Get-ChildItem -LiteralPath $bin -File -Filter '*.wasm')
$br  = @(Get-ChildItem -LiteralPath $bin -File -Filter '*.wasm.br')
foreach ($f in $raw) {
    $gz = $f.FullName + '.gz'
    if (Test-Path -LiteralPath $gz) { Remove-Item -LiteralPath $gz -Force }
    $in  = [IO.File]::OpenRead($f.FullName)
    $out = [IO.File]::Create($gz)
    $z = New-Object IO.Compression.GZipStream($out, [IO.Compression.CompressionLevel]::Optimal)
    try { $in.CopyTo($z, 1MB) } finally { $z.Dispose(); $out.Dispose(); $in.Dispose() }
    Say ("gzip {0}: {1:N1} MB -> {2:N1} MB" -f $f.Name, ($f.Length / 1MB), ((Get-Item -LiteralPath $gz).Length / 1MB))
    Remove-Item -LiteralPath $f.FullName -Force
}
foreach ($f in $br) { Remove-Item -LiteralPath $f.FullName -Force; Say ("removed unused " + $f.Name) }

# ---- 2. junk ----
foreach ($f in (Get-ChildItem -LiteralPath $Site -Recurse -File | Where-Object { $_.Extension -in '.symbols', '.psym', '.lock', '.tmp' })) {
    Remove-Item -LiteralPath $f.FullName -Force
}
foreach ($d in @('Wasm-Debug', 'Wasm_ASTC-Debug')) {
    $p = Join-Path $Site $d
    if (Test-Path -LiteralPath $p) { Remove-Item -LiteralPath $p -Recurse -Force; Say ("removed " + $d) }
}

# ---- 3. gzip shim + index.html ----
$shimSrc = Join-Path $Overwrite 'wasm-gzshim.js'
if (-not (Test-Path -LiteralPath $shimSrc)) { throw "shim missing: $shimSrc" }
Copy-Item -LiteralPath $shimSrc -Destination (Join-Path $Site 'wasm-gzshim.js') -Force
$page = [IO.File]::ReadAllText($index)
if ($page -notmatch 'wasm-gzshim\.js') {
    $loader = '<script src="wasm-loader.js"></script>'
    if ($page -notmatch [regex]::Escape($loader)) { throw "wasm-loader.js script tag not found in $index" }
    $page = $page.Replace($loader, '<script src="wasm-gzshim.js"></script>' + $loader)
    [IO.File]::WriteAllText($index, $page, (New-Object System.Text.UTF8Encoding($false)))
    Say "index.html patched: wasm-gzshim.js before wasm-loader.js"
} else {
    Say "index.html already loads wasm-gzshim.js"
}

# ---- 3b. sw.js: the worker's own .wasm fetches must use the .wasm.gz sibling too ----
# The page shim above only covers page fetches. sw.js's fills and range fallbacks fetch listed URLs directly, and the
# listed URL is the raw .wasm that step 1 replaced with .wasm.gz: without this the worker gets HTTP 404 and never
# caches the module (every visit re-downloads it, and a browser without the page shim fails to start at all).
$swPath = Join-Path $Site 'sw.js'
if (-not (Test-Path -LiteralPath $swPath)) { throw "service worker missing: $swPath" }
$sw = [IO.File]::ReadAllText($swPath)
if ($sw -notmatch 'UE_SW_GZ_SHIM') {
    $swShim = Join-Path $Overwrite 'sw-gzshim.js'
    if (-not (Test-Path -LiteralPath $swShim)) { throw "service worker shim missing: $swShim" }
    $snippet = [IO.File]::ReadAllText($swShim)
    [IO.File]::WriteAllText($swPath, $snippet + "`n" + $sw, (New-Object System.Text.UTF8Encoding($false)))
    Say "sw.js patched: .wasm -> .wasm.gz fetch translation"
} else {
    Say "sw.js already has the .wasm.gz fetch translation"
}

# ---- 3c. wasm-loader.js: bump the worker script URL so a cached pre-fix sw.js is replaced at once ----
$loaderPath = Join-Path $Site 'wasm-loader.js'
if (-not (Test-Path -LiteralPath $loaderPath)) { throw "loader missing: $loaderPath" }
$loader = [IO.File]::ReadAllText($loaderPath)
if ($loader -notmatch "p\.set\('swv'") {
    $rx = [regex]"(?s)(function swUrl\(\)\s*\{.*?)(\r?\n\s*const q = p\.toString\(\);)"
    if (-not $rx.IsMatch($loader)) { throw "swUrl() anchor not found in $loaderPath" }
    $loader = $rx.Replace($loader, '${1}' + "`n  p.set('swv', '2'); // replaces a cached pre-fix sw.js at once" + '${2}', 1)
    [IO.File]::WriteAllText($loaderPath, $loader, (New-Object System.Text.UTF8Encoding($false)))
    Say "wasm-loader.js patched: swv=2"
} else {
    Say "wasm-loader.js already bumps swv"
}

# ---- 4. sanity + size report ----
$gz = @(Get-ChildItem -LiteralPath $bin -File -Filter '*.wasm.gz' | Sort-Object Length -Descending) | Select-Object -First 1
if (-not $gz) { throw "compressed module missing: no *.wasm.gz in $bin" }
if ($gz.Length -ge 100MB) { throw ("compressed module is too large for GitHub Pages: {0:N1} MB" -f ($gz.Length / 1MB)) }
Say ("module: {0} ({1:N1} MB)" -f $gz.Name, ($gz.Length / 1MB))
$siteFiles = @(Get-ChildItem -LiteralPath $Site -Recurse -File)
$over = @($siteFiles | Where-Object { $_.Length -ge 100MB })
if ($over) { throw ("site contains files >= 100000000 bytes: " + (($over | ForEach-Object FullName) -join ', ')) }
Say ("site files: {0}, total {1:N1} MB" -f $siteFiles.Count, (($siteFiles | Measure-Object Length -Sum).Sum / 1MB))
$siteFiles | Sort-Object Length -Descending | Select-Object -First 8 | ForEach-Object { Say ("  {0,8:N2} MB  {1}" -f ($_.Length / 1MB), $_.FullName.Substring($Site.Length + 1)) }
Say "done"
