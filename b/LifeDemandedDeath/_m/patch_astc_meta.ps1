param(
    [Parameter(Mandatory = $true)]
    [string]$Index
)
$ErrorActionPreference = 'Stop'
$Index = [IO.Path]::GetFullPath($Index)
if (-not (Test-Path -LiteralPath $Index)) { throw "index.html not found: $Index" }

$raw = [IO.File]::ReadAllText($Index)
$pattern = '(<meta\s+name="ue-texture-formats"\s+content=")[^"]*(")'
$matches = [regex]::Matches($raw, $pattern)
if ($matches.Count -ne 1) {
    throw ("expected exactly one ue-texture-formats meta in {0}, found {1}" -f $Index, $matches.Count)
}
$new = [regex]::Replace($raw, $pattern, '${1}texture-compression-astc${2}')
if ($new -notmatch '<meta name="ue-texture-formats" content="texture-compression-astc">') {
    throw "failed to set ue-texture-formats to texture-compression-astc in $Index"
}
[IO.File]::WriteAllText($Index, $new, (New-Object System.Text.UTF8Encoding($false)))
Write-Host ("patch_astc_meta: {0} -> texture-compression-astc" -f $Index)
