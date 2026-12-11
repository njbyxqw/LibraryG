[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][string]$LogPath,
    [Parameter(Mandatory=$true)][int]$DispatcherId,
    [switch]$Once,
    [switch]$DryRun
)
$ErrorActionPreference = 'Stop'
$LogPath = (Resolve-Path -LiteralPath $LogPath).Path
$root = Join-Path (Split-Path -Parent $LogPath) 'feedback'
$statePath = Join-Path $root 'state.json'
$deliveryPath = Join-Path $root 'deliveries.jsonl'
$mutex = [Threading.Mutex]::new($false, "Local\LibraryG-SliceFeedback-$DispatcherId")
$owned = $false
try {
    try { $owned = $mutex.WaitOne(0) } catch [Threading.AbandonedMutexException] { $owned = $true }
    if (-not $owned) { throw 'A Slice feedback watcher is already running in this Windows session.' }
    if (-not $DryRun) { New-Item -ItemType Directory -Path $root -Force | Out-Null }
    $sent = @()
    $blockerKeys = @()
    $initialized = $false
    if (Test-Path -LiteralPath $statePath) {
        $state = Get-Content -LiteralPath $statePath -Raw -Encoding UTF8 | ConvertFrom-Json
        if ($state.logPath -ne $LogPath) { throw 'Feedback state belongs to a different log.' }
        $sent = @($state.processed)
        if ($state.PSObject.Properties.Name -contains 'blockerKeys') { $blockerKeys = @($state.blockerKeys) }
        $initialized = $true
    }
    $pattern = '(?ms)^\[(?<start>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})\] Starting Slice dispatch\r?\n(?<reply>.*?)^\[(?<end>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})\] Finished Slice dispatch; exit=(?<exit>-?\d+); elapsedSeconds=(?<elapsed>[\d.]+)\r?$'
    do {
        $stream = [IO.FileStream]::new($LogPath, [IO.FileMode]::Open, [IO.FileAccess]::Read, [IO.FileShare]::ReadWrite)
        $reader = [IO.StreamReader]::new($stream, [Text.Encoding]::UTF8)
        try { $raw = $reader.ReadToEnd() } finally { $reader.Dispose(); $stream.Dispose() }
        $cycles = [regex]::Matches($raw, $pattern)
        # On first attachment, announce only the latest finished cycle; do not spam old rounds.
        if (-not $initialized) {
            for ($i = 0; $i -lt $cycles.Count - 1; $i++) { $sent += $cycles[$i].Groups['start'].Value }
            $initialized = $true
        }
        for ($i = 0; $i -lt $cycles.Count; $i++) {
            $c = $cycles[$i]; $start = $c.Groups['start'].Value
            if ($sent -contains $start) { continue }
            $reply = $c.Groups['reply'].Value.Trim()
            $exitCode = [int]$c.Groups['exit'].Value
            $progress = $reply -match '(?m)^\[SLICE_PROGRESS\]\s*$'
            $blockerMatch = [regex]::Match($reply, '(?m)^\[SLICE_BLOCKED:(?<key>[^\]\r\n]+)\]\s*$')
            $blockerKey = if ($blockerMatch.Success) { $blockerMatch.Groups['key'].Value.Trim() } elseif ($exitCode -ne 0) { "cli-exit-$exitCode" } else { $null }
            $notify = $progress -or ($blockerKey -and $blockerKeys -notcontains $blockerKey)
            if (-not $notify) {
                if ($DryRun) {
                    [ordered]@{cycleNumber=($i+1);startedAt=$start;suppressed=$true;reason='No substantive progress or new blocker'} | ConvertTo-Json -Compress
                } else {
                    $sent += $start
                    [ordered]@{logPath=$LogPath;processed=$sent;blockerKeys=$blockerKeys} | ConvertTo-Json -Depth 3 | Set-Content -LiteralPath $statePath -Encoding utf8
                    Write-Output "Suppressed unchanged/unmarked cycle $($i+1): $start"
                }
                continue
            }
            $bullets = @($reply -split '\r?\n' | Where-Object { $_ -match '^- ' } | Select-Object -First 2)
            $brief = (($bullets | ForEach-Object { $_ -replace '^- ', '' }) -join "`n")
            if (-not $brief) { $brief = $reply }
            $brief = $brief -replace '\[([^\]]+)\]\([^\)]+\)', '$1'
            if ($brief.Length -gt 220) { $brief = $brief.Substring(0,220) + '…' }
            $exitCode = [int]$c.Groups['exit'].Value
            $status = if ($exitCode -ne 0) { "执行失败（$exitCode）" } elseif ($blockerKey) { '遇到新阻塞' } else { '取得实质进展' }
            $tag = $start -replace '[- :]', ''
            $payload = [ordered]@{
                tag=$tag; cycleNumber=($i+1); startedAt=$start; finishedAt=$c.Groups['end'].Value
                exitCode=$exitCode; title="Slice 第$($i+1)轮$status · $($c.Groups['end'].Value.Substring(11,5))"
                body=$brief; fullReceipt=$reply; sourceLog=$LogPath
            }
            if ($DryRun) { $payload | ConvertTo-Json -Depth 4; if ($blockerKey) { $blockerKeys += $blockerKey }; continue }
            $payloadPath = Join-Path $root "$tag.json"
            $payload | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath $payloadPath -Encoding utf8
            try {
                $delivery = & (Join-Path $PSHOME 'pwsh.exe') -NoProfile -STA -File (Join-Path $PSScriptRoot 'Send-SliceNotification.ps1') -PayloadPath $payloadPath 2>&1
                if ($LASTEXITCODE -ne 0) { throw ($delivery | Out-String) }
                $receipt = ($delivery | Out-String) | ConvertFrom-Json
                [ordered]@{cycle=$tag;at=(Get-Date -Format o);result=$receipt} | ConvertTo-Json -Depth 5 -Compress | Add-Content -LiteralPath $deliveryPath -Encoding utf8
                $sent += $start
                if ($blockerKey) { $blockerKeys += $blockerKey }
                [ordered]@{logPath=$LogPath;processed=$sent;blockerKeys=$blockerKeys} | ConvertTo-Json -Depth 3 | Set-Content -LiteralPath $statePath -Encoding utf8
                Write-Output "Notified cycle $($i+1): $tag; shown=$($receipt.balloonShown)"
            } catch {
                [ordered]@{cycle=$tag;at=(Get-Date -Format o);error=$_.Exception.Message} | ConvertTo-Json -Compress | Add-Content -LiteralPath $deliveryPath -Encoding utf8
                Write-Warning "Notification failed for $tag; retrying on the next poll."
                break
            }
        }
        if ($Once -or $DryRun) { break }
        if (-not (Get-Process -Id $DispatcherId -ErrorAction SilentlyContinue)) { Write-Warning 'Dispatcher has exited; feedback watcher stopped.'; break }
        Start-Sleep -Seconds 10
    } while ($true)
} finally {
    if ($owned) { $mutex.ReleaseMutex() }
    $mutex.Dispose()
}
