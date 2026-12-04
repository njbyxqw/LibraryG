$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
& "$PSScriptRoot/Prepare-Lab.ps1"
$unityCommand = Get-Command unity -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
$cli = if ($unityCommand) { $unityCommand.Source } else { "$env:LOCALAPPDATA/Unity/bin/unity.exe" }
if (!(Test-Path -LiteralPath $cli)) {
    & winget install --exact --id Unity.CLI --source winget
    if ($LASTEXITCODE -ne 0) {throw 'Unity CLI installation failed. See README.md.'}
    $candidates = @("$env:LOCALAPPDATA/Microsoft/WinGet/Links/unity.exe","$env:LOCALAPPDATA/Unity/bin/unity.exe")
    $cli = $candidates | Where-Object { Test-Path -LiteralPath $_ } | Select-Object -First 1
    if (!$cli) {throw 'Install finished. Reopen PowerShell and run this script again.'}
}
& $cli --version
if ($LASTEXITCODE -ne 0) {throw 'Unity CLI could not start.'}
Write-Host 'Open this project in Unity Hub. Wait for import. Window > Pipeline > Start Server if needed.'
& $cli command --project-path $PSScriptRoot editor status
if ($LASTEXITCODE -ne 0) {throw 'Editor status failed. Check Unity Hub license, import and Pipeline server.'}
Write-Host 'Editor responded. Open this project folder in Codex and start a new session.'
