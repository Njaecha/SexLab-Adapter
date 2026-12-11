param([switch]$Control, [switch]$NewSession)

$ErrorActionPreference = "Stop"
$base = "http://127.0.0.1:8920"
$log = Join-Path $PSScriptRoot "proxy_probe.log"
"" | Set-Content $log

function Write-Log([string]$line) {
    Add-Content $log $line
    Write-Host $line
}

function Get-Health {
    try { return Invoke-RestMethod -TimeoutSec 3 "$base/api/health" } catch { return $null }
}

function Wait-Running([string]$label, [int]$timeoutSec = 600) {
    $deadline = (Get-Date).AddSeconds($timeoutSec)
    while ((Get-Date) -lt $deadline) {
        $a = Get-Health
        Start-Sleep -Milliseconds 1500
        $b = Get-Health
        if ($a -and $b -and $b.frame -gt $a.frame) {
            try { $state = Invoke-RestMethod -Method Post -TimeoutSec 10 -ContentType "application/json" -Body '{"kind":"state"}' "$base/api/tool/inspect" } catch { $state = $null }
            if ($state -and $state.playerLoaded) {
                Write-Log "[$label] running at frame $($b.frame), lifecycle $($b.lastLifecycle)"
                return
            }
        }
    }
    throw "[$label] timed out waiting for the game"
}

function Invoke-Tool([string]$tool, $body) {
    $json = $body | ConvertTo-Json -Depth 8 -Compress
    return Invoke-RestMethod -Method Post -TimeoutSec 30 -ContentType "application/json" -Body $json "$base/api/tool/$tool"
}

function Invoke-Framework([string]$fn, $fnArgs = @()) {
    $body = @{ action = "call"; script = "SexLabFramework"; function = $fn; self = @{ form = "SexLabQuestFramework" }; args = $fnArgs }
    $r = Invoke-Tool "papyrus" $body
    Write-Log ("{0}({1}) -> {2}" -f $fn, ($fnArgs -join ","), ($r.returned | ConvertTo-Json -Compress))
}

if ($NewSession) {
    $oldPid = (Get-Health).pid
    Write-Log "waiting for a new game session (current pid $oldPid)"
    while ($true) {
        $h = Get-Health
        if ($h -and $h.pid -ne $oldPid) { break }
        Start-Sleep -Seconds 3
    }
}

Wait-Running "start" 3600
Start-Sleep -Seconds 3

if (-not $Control) {
    Invoke-Framework "ProbeHold" @(42)
    Invoke-Framework "ProbeRead"
}
Invoke-Framework "ProbeFill"

Invoke-Tool "console" @{ command = "save frameworkunifierprobe" } | Out-Null
$deadline = (Get-Date).AddSeconds(60)
while ((Get-Date) -lt $deadline -and (Get-Health).lastLifecycle -ne "saveGame") { Start-Sleep -Milliseconds 300 }
$saveFile = Join-Path $env:USERPROFILE "Documents\My Games\Skyrim Special Edition\Saves\frameworkunifierprobe.ess"
$saveStart = Get-Date
$deadline = $saveStart.AddSeconds(60)
while ((Get-Date) -lt $deadline) {
    if ((Test-Path $saveFile) -and (Get-Item $saveFile).LastWriteTime -ge $saveStart.AddSeconds(-2)) { break }
    Start-Sleep -Milliseconds 500
}
Start-Sleep -Seconds 3
Write-Log "saved FrameworkUnifierProbe (control=$Control)"

Invoke-Tool "console" @{ command = "load frameworkunifierprobe" } | Out-Null
Write-Log "load issued"
$loadSeen = $false
$deadline = (Get-Date).AddSeconds(120)
while (-not $loadSeen -and (Get-Date) -lt $deadline) {
    $h = Get-Health
    if ($h -and $h.lastLifecycle -eq "postLoadGame") { $loadSeen = $true }
    Start-Sleep -Milliseconds 300
}
if (-not $loadSeen) { Write-Log "load never observed"; exit 1 }
Write-Log "load in progress"
Start-Sleep -Seconds 5
Wait-Running "after load"
if ((Get-Health).lastLifecycle -ne "postLoadGame") { Write-Log "load did not complete"; exit 1 }
Start-Sleep -Seconds 5

Invoke-Framework "ProbeRead"
Write-Log "fill bits: 1=thread quest running 2=AnimatingFaction 4=SexLabActive 8=sslActorAlias attached"
