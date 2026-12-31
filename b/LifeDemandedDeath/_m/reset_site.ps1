# Removes the generated build output from the hosted Wasm folder (..\Wasm). Hand-authored files there
# (index_useframe.html, index_inframe.html, LddWasm.md, LddWasm.yaml, any other file not named here) are kept.
# Used by Build_LifeDemandDeath.cmd before each UAT staging run (UAT -stage cannot overwrite existing paks and must not
# clean the folder itself) and by Build_LifeDemandDeath_Clean.cmd.
param([string]$Site = (Join-Path $PSScriptRoot '..\Wasm'))

$ErrorActionPreference = 'Stop'
function Say($m) { Write-Host ("site: " + $m) }

$Site = [IO.Path]::GetFullPath($Site)
if (-not (Test-Path -LiteralPath $Site)) { Say "nothing to reset: $Site"; return }

# generated trees
foreach ($d in 'LifeDemandDeath', 'Engine', 'Wasm-Debug', 'Wasm_ASTC-Debug') {
    $p = Join-Path $Site $d
    if (Test-Path -LiteralPath $p) { Say ("removing " + $d + "\"); Remove-Item -LiteralPath $p -Recurse -Force }
}
# generated files at the root (staged page template, binaries manifest, shim, debug leftovers)
$rootFiles = @('index.html', 'index.html.br', 'index2.html', 'index2.html.br', 'sw.js', 'sw.js.br',
               'NOTICES.txt', 'UECommandLine.txt', '_headers', 'wasm-gzshim.js')
foreach ($n in $rootFiles) {
    $p = Join-Path $Site $n
    if (Test-Path -LiteralPath $p) { Say ("removing " + $n); Remove-Item -LiteralPath $p -Force }
}
foreach ($pat in 'wasm-*.js', 'wasm-*.js.br', 'wasm-*.json', 'wasm-*.json.br', '*.symbols', '*.psym', '*.lock', '*.tmp') {
    Get-ChildItem -LiteralPath $Site -File -Filter $pat -ErrorAction SilentlyContinue | ForEach-Object {
        Say ("removing " + $_.Name); Remove-Item -LiteralPath $_.FullName -Force
    }
}
Say "done"
