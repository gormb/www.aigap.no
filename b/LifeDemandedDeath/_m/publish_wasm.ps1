# Post-build publish for LifeDemandDeath Wasm.
# Run after Build_LifeDemandDeath.cmd. Idempotent: safe to run again.
#
# Produces two folders from the dual texture-set stage _m\_dual\Bc\Wasm (BC + ASTC merged):
#   _m\Wasm                   full local stage (raw .wasm + .br siblings) for Play_LifeDemandDeath.bat / serve.py
#   ..\Wasm                   GitHub Pages publish folder: no raw >100 MB .wasm, contains .wasm.gz + page gzip shim
# The dual stage has BC containers (desktop) plus ASTC containers under Content/Paks/ASTC (phones/Apple GPUs);
# UAT writes <meta name="ue-texture-sets" content="bc=texture-compression-bc;astc=texture-compression-astc">.
# Browser DecompressionStream supports gzip, not brotli ('br'); UAT's .br siblings cannot be
# decoded in the page, so the publish copy uses a single-member .wasm.gz like the LddMin pack.
param(
    [string]$Archive = (Join-Path $PSScriptRoot '_dual\Bc\Wasm'),
    [string]$Local   = (Join-Path $PSScriptRoot 'Wasm'),
    [string]$Site    = (Join-Path $PSScriptRoot '..\Wasm')
)

$ErrorActionPreference = 'Stop'
function Say($m) { Write-Host ("publish: " + $m) }
function Mirror($src, $dst) {
    if (-not (Test-Path -LiteralPath $src)) { throw "source folder not found: $src" }
    Say ("mirror -> " + $dst)
    robocopy $src $dst /MIR /NFL /NDL /NJH /NJS /NP /XF *.tmp | Out-Null
    if ($LASTEXITCODE -ge 8) { throw "robocopy failed ($LASTEXITCODE): $src -> $dst" }
}

$Local = [IO.Path]::GetFullPath($Local)
$Site  = [IO.Path]::GetFullPath($Site)
if (-not (Test-Path -LiteralPath (Join-Path $Archive 'index.html'))) { throw "archive stage not found: $Archive" }
if (-not (Test-Path -LiteralPath (Join-Path $Archive 'wasm-manifest.json'))) { throw "archive is not packaged (wasm-manifest.json missing): $Archive" }

# 1. Local runnable stage: Play_LifeDemandDeath.bat serves this folder on localhost:8980.
Mirror $Archive $Local
# The page's template loads ../../_r/music.js (window.uePlay/ueStop): at the site that is b/_r/music.js, at the local root /_r/music.js.
$musicjs = Join-Path $PSScriptRoot '..\..\_r\music.js'
if (Test-Path -LiteralPath $musicjs) {
    $ldd = Join-Path $Local '_r'
    New-Item -ItemType Directory -Force -Path $ldd | Out-Null
    Copy-Item -LiteralPath $musicjs -Destination (Join-Path $ldd 'music.js') -Force
    Say "local stage: _r/music.js"
}

# 2. GitHub Pages stage: same files, without the raw >100 MB wasm modules.
Mirror $Archive $Site
$files = Get-ChildItem -LiteralPath $Site -Recurse -File
$raw = $files | Where-Object { $_.Name -match '\.wasm$' }
if (-not $raw) { throw "raw .wasm module not found in site copy: $Site" }
foreach ($f in $raw) {
    $gz = $f.FullName + '.gz'
    if (Test-Path -LiteralPath $gz) { Remove-Item -LiteralPath $gz -Force }
    $in = [IO.File]::OpenRead($f.FullName)
    $out = [IO.File]::Create($gz)
    $z = New-Object IO.Compression.GZipStream($out, [IO.Compression.CompressionLevel]::Optimal)
    try { $in.CopyTo($z, 1MB) } finally { $z.Dispose(); $out.Dispose(); $in.Dispose() }
    Say ("gzip {0}: {1:N1} MB -> {2:N1} MB" -f $f.Name, ($f.Length / 1MB), ((Get-Item -LiteralPath $gz).Length / 1MB))
    Remove-Item -LiteralPath $f.FullName -Force
    Say ("removed raw module from site: " + $f.FullName)
}
# .br siblings are not decoded by the page (DecompressionStream has no 'br'); the .wasm.br is replaced by .wasm.gz.
foreach ($f in $files | Where-Object { $_.Name -match '\.wasm\.br$' }) {
    if (Test-Path -LiteralPath $f.FullName) { Remove-Item -LiteralPath $f.FullName -Force; Say ("removed unused " + $f.Name) }
}
$files | Where-Object { $_.Extension -in '.symbols', '.psym', '.lock', '.tmp' } | ForEach-Object { Remove-Item -LiteralPath $_.FullName -Force }
foreach ($d in @('Wasm-Debug', 'Wasm_ASTC-Debug')) {
    $p = Join-Path $Site $d
    if (Test-Path -LiteralPath $p) { Remove-Item -LiteralPath $p -Recurse -Force; Say ("removed " + $d) }
}

# 3. Verify the compressed module exists and is under the GitHub Pages 100 MB limit.
$bin = Join-Path $Site 'LifeDemandDeath\Binaries\Wasm'
$gz = Get-ChildItem -LiteralPath $bin -File | Where-Object { $_.Name -match '\.wasm\.gz$' } | Sort-Object Length -Descending | Select-Object -First 1
if (-not $gz) { throw "compressed module missing: no *.wasm.gz in $bin" }
if ($gz.Length -ge 100MB) { throw ("compressed module is too large for GitHub Pages: {0:N1} MB" -f ($gz.Length / 1MB)) }
Say ("module: {0} ({1:N1} MB)" -f $gz.Name, ($gz.Length / 1MB))

# 4. Add the page-level gzip fallback and load it before wasm-loader.js.
$shimSrc = Join-Path $PSScriptRoot 'Build_Overwrite\wasm-gzshim.js'
if (-not (Test-Path -LiteralPath $shimSrc)) { throw "shim missing: $shimSrc" }
Copy-Item -LiteralPath $shimSrc -Destination (Join-Path $Site 'wasm-gzshim.js') -Force
# the local stage's copy of the project template's index2.html names the shim too (raw .wasm here: it falls back to it)
if (Test-Path -LiteralPath $Local) { Copy-Item -LiteralPath $shimSrc -Destination (Join-Path $Local 'wasm-gzshim.js') -Force }

$index = Join-Path $Site 'index.html'
$page = [IO.File]::ReadAllText($index)
if ($page -notmatch 'wasm-gzshim\.js') {
    $loader = '<script src="wasm-loader.js"></script>'
    if ($page -notmatch [regex]::Escape($loader)) { throw "wasm-loader.js script tag not found in $index" }
    $page = $page.Replace($loader, '<script src="wasm-gzshim.js"></script>' + $loader)
    [IO.File]::WriteAllText($index, $page, (New-Object System.Text.UTF8Encoding($false)))
}
Say "site index patched: wasm-gzshim.js before wasm-loader.js"

# 5. Size report: what will be committed to the site.
$siteFiles = Get-ChildItem -LiteralPath $Site -Recurse -File
$max = $siteFiles | Sort-Object Length -Descending | Select-Object -First 1
$over = $siteFiles | Where-Object Length -ge 100MB
Say ("site files: {0}, total {1:N1} MB, largest {2:N1} MB ({3})" -f $siteFiles.Count, (($siteFiles | Measure-Object Length -Sum).Sum / 1MB), ($max.Length / 1MB), $max.Name)
Write-Host "publish: top files:"
$siteFiles | Sort-Object Length -Descending | Select-Object -First 8 | ForEach-Object { Write-Host ("  {0,8:N2} MB  {1}" -f ($_.Length / 1MB), $_.FullName.Substring($Site.Length + 1)) }
if ($over) { throw ("site contains files >= 100000000 bytes: " + (($over | ForEach-Object FullName) -join ', ')) }
Say "done"
