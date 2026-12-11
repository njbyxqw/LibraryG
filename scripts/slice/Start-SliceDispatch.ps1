# Run in a local Windows PowerShell session. Ctrl+C stops the dispatcher.
[CmdletBinding()]
param()

$ErrorActionPreference = 'Stop'
$vault = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$codex = Get-Command codex.exe -ErrorAction SilentlyContinue | Select-Object -First 1 -ExpandProperty Source
if (-not $codex) {
    $package = Get-AppxPackage -Name 'OpenAI.Codex' | Select-Object -First 1
    if ($package) {
        $codex = Join-Path $package.InstallLocation 'app\resources\codex.exe'
    }
}
if (-not $codex -or -not (Test-Path -LiteralPath $codex -PathType Leaf)) {
    throw 'Codex CLI unavailable. Install or expose codex.exe on PATH.'
}

$prompt = @'
Run one Slice dispatch cycle in Chinese. Read AGENTS.md, the Slice project MOC, the development plan, and the current dispatch section and latest receipt in the Slice execution table in 00-INBOX. Use the same working copy for all reads and writes.
Follow the existing project authorizations and acceptance criteria. Review pending receipts first against their primary evidence. If an authorized card is available and unclaimed, claim it and do the work. If another executor is active, leave its work to that executor. Re-read the task state before writing. Leave your own new receipts for the next independent review. Record substantive progress in the table and Windows DAILY. If the phase is closed, do not expand scope. Preserve Git, device and project-development authorization boundaries.
Follow the latest dispatch instruction over historical handoffs. Review each NEW research receipt once; never recursively review handoff-only records or unchanged evidence. Continue the authorized task card or its fallback. Do not append repetitive no-change entries to the table or DAILY.
End with one status marker on the first line: [SLICE_PROGRESS] for substantive new evidence or a first research acceptance that changes status; [SLICE_BLOCKED:stable_reason_key] only for a new blocker with no authorized fallback; [SLICE_NO_CHANGE] otherwise. Keep the same key for the same blocker. Then give two short Chinese bullets for progress and next step. The local watcher notifies progress and new blockers only; do not claim delivery yourself.
'@

$mutex = [System.Threading.Mutex]::new($false, 'Local\LibraryG-SliceDispatch')
$owned = $false
try {
    try {
        $owned = $mutex.WaitOne(0)
    } catch [System.Threading.AbandonedMutexException] {
        $owned = $true
    }
    if (-not $owned) { throw 'A Slice dispatcher is already running in this Windows session.' }

    $logRoot = Join-Path $vault ('06-PRODUCT-ASSETS\SliceAway\197\04-ReverseEngineering\dispatch-' + (Get-Date -Format 'yyyy-MM-dd'))
    New-Item -ItemType Directory -Path $logRoot -Force | Out-Null
    $runStamp = Get-Date -Format 'yyyyMMdd-HHmmss'
    # Keep notification deduplication state separate for each dispatcher launch.
    $logRoot = Join-Path $logRoot $runStamp
    New-Item -ItemType Directory -Path $logRoot -Force | Out-Null
    $dispatchLog = Join-Path $logRoot "$runStamp-cycles.log"
    New-Item -ItemType File -Path $dispatchLog | Out-Null
    function Write-DispatchStatus([string]$Message) {
        Add-Content -LiteralPath $dispatchLog -Value $Message -Encoding utf8
        Write-Host $Message
    }
    $feedbackShell = (Get-Command pwsh.exe -ErrorAction Stop).Source
    $feedbackArgs = '-NoProfile -File "{0}" -LogPath "{1}" -DispatcherId {2}' -f (Join-Path $PSScriptRoot 'Watch-SliceFeedback.ps1'), $dispatchLog, $PID
    $feedbackProcess = Start-Process -FilePath $feedbackShell -ArgumentList $feedbackArgs -WindowStyle Hidden -RedirectStandardOutput (Join-Path $logRoot "$runStamp-feedback-stdout.log") -RedirectStandardError (Join-Path $logRoot "$runStamp-feedback-stderr.log") -PassThru
    Write-Host "Slice feedback watcher PID=$($feedbackProcess.Id); cycle log=$dispatchLog"

    while ($true) {
        $elapsed = [System.Diagnostics.Stopwatch]::StartNew()
        Write-DispatchStatus ("[{0:yyyy-MM-dd HH:mm:ss}] Starting Slice dispatch" -f (Get-Date))
        # Explicit MXC uses the installed Windows runtime without the legacy
        # elevated backend's unavailable provisioning service. Keep workspace-write.
        & $codex exec -c windows.sandbox=mxc --sandbox workspace-write --cd $vault $prompt | Tee-Object -FilePath $dispatchLog -Append
        $cycleExitCode = $LASTEXITCODE
        Write-DispatchStatus ("[{0:yyyy-MM-dd HH:mm:ss}] Finished Slice dispatch; exit={1}; elapsedSeconds={2:F3}" -f (Get-Date), $cycleExitCode, $elapsed.Elapsed.TotalSeconds)
        if ($cycleExitCode -ne 0) { throw "Codex exited with code $cycleExitCode. Dispatch stopped." }
        $remaining = [TimeSpan]::FromMinutes(10) - $elapsed.Elapsed
        if ($remaining.TotalMilliseconds -gt 0) {
            Write-DispatchStatus ("[{0:yyyy-MM-dd HH:mm:ss}] Waiting {1:F3} seconds before next Slice dispatch" -f (Get-Date), $remaining.TotalSeconds)
            Start-Sleep -Milliseconds ([int][Math]::Ceiling($remaining.TotalMilliseconds))
        }
    }
} finally {
    if ($owned) { $mutex.ReleaseMutex() }
    $mutex.Dispose()
}
