param([string]$TsRoot = 'D:\TileScape_fresh')
$ErrorActionPreference = 'Stop'
$dst = Join-Path $PSScriptRoot 'Assets/ThirdPartyLocal'
New-Item -ItemType Directory -Force $dst | Out-Null
foreach ($relative in @('Library/ScriptAssemblies/spine-csharp.dll','Assets/3rd/DOTween/DOTween.dll')) {
    $source = Join-Path $TsRoot $relative
    if (!(Test-Path -LiteralPath $source)) {throw "Missing dependency: $source"}
    Copy-Item -LiteralPath $source -Destination $dst
}
Write-Host 'Local runtime dependencies ready.'
