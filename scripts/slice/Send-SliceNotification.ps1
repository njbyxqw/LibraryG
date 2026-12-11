[CmdletBinding()]
param([Parameter(Mandatory=$true)][string]$PayloadPath)
$ErrorActionPreference = 'Stop'
$payload = Get-Content -LiteralPath $PayloadPath -Raw -Encoding UTF8 | ConvertFrom-Json
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
$icon = [Windows.Forms.NotifyIcon]::new()
$script:balloonShown = $false
$script:balloonDone = $false
try {
    $icon.Icon = [Drawing.SystemIcons]::Information
    $icon.Text = 'Slice progress'
    $icon.BalloonTipTitle = [string]$payload.title
    $icon.BalloonTipText = [string]$payload.body
    $icon.BalloonTipIcon = [Windows.Forms.ToolTipIcon]::Info
    $icon.add_BalloonTipShown({ $script:balloonShown = $true })
    $icon.add_BalloonTipClosed({ $script:balloonDone = $true })
    $icon.add_BalloonTipClicked({ $script:balloonDone = $true })
    $icon.Visible = $true
    $icon.ShowBalloonTip(15000)
    $timer = [Diagnostics.Stopwatch]::StartNew()
    while ($timer.Elapsed.TotalSeconds -lt 20 -and -not $script:balloonDone) {
        [Windows.Forms.Application]::DoEvents()
        Start-Sleep -Milliseconds 100
    }
    if (-not $script:balloonShown) { throw 'Windows did not report BalloonTipShown; delivery is unconfirmed.' }
    [ordered]@{submittedAt=[DateTimeOffset]::Now.ToString('o');tag=$payload.tag;submitted=$true;balloonShown=$script:balloonShown;humanSeen='unknown'} | ConvertTo-Json -Compress
} finally {
    $icon.Visible = $false
    $icon.Dispose()
}
