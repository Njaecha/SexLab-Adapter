param([switch]$NewSession)

$ErrorActionPreference = "Stop"
$base = $null
$portDeadline = (Get-Date).AddMinutes(30)
while (-not $base -and (Get-Date) -lt $portDeadline) {
    foreach ($port in 8920..8925) {
        try {
            $h = Invoke-RestMethod -TimeoutSec 2 "http://127.0.0.1:$port/api/health"
            if ($h.frame -ne $null) { $base = "http://127.0.0.1:$port"; break }
        } catch {}
    }
    if (-not $base) { Start-Sleep -Seconds 5 }
}
if (-not $base) { Write-Host "DevBench not reachable on 8920-8925"; exit 1 }
Write-Host "DevBench at $base"
$log = Join-Path $PSScriptRoot "m5_scenarios.log"
"" | Set-Content $log

function Write-Log([string]$line) {
    Add-Content $log $line
    Write-Host $line
}

function Get-Health {
    try { return Invoke-RestMethod -TimeoutSec 3 "$base/api/health" } catch { return $null }
}

function Invoke-Tool([string]$tool, $body) {
    $json = $body | ConvertTo-Json -Depth 8 -Compress
    return Invoke-RestMethod -Method Post -TimeoutSec 30 -ContentType "application/json" -Body $json "$base/api/tool/$tool"
}

function Wait-Running([string]$label, [int]$timeoutSec = 3600) {
    $deadline = (Get-Date).AddSeconds($timeoutSec)
    while ((Get-Date) -lt $deadline) {
        $a = Get-Health
        Start-Sleep -Milliseconds 1500
        $b = Get-Health
        if ($a -and $b -and $b.frame -gt $a.frame) {
            try { $state = Invoke-Tool "inspect" @{ kind = "state" } } catch { $state = $null }
            if ($state -and $state.playerLoaded) {
                Write-Log "[$label] running at frame $($b.frame) "
                return
            }
        }
    }
    throw "[$label] timed out waiting for the game"
}

function Invoke-Papyrus([string]$script, [string]$fn, $fnArgs = @(), $self = $null, [switch]$Neutral) {
    $body = @{ action = "call"; script = $script; function = $fn; args = $fnArgs }
    if ($Neutral) { $body.fillNeutral = $true }
    if ($self) { $body.self = @{ form = $self } }
    try {
        $r = Invoke-Tool "papyrus" $body
    } catch {
        Write-Log ("{0}.{1} FAILED {2}" -f $script, $fn, $_.Exception.Message)
        return $null
    }
    Write-Log ("{0}.{1} -> {2}" -f $script, $fn, ($r.returned | ConvertTo-Json -Compress -Depth 4))
    return $r.returned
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

function Invoke-Scenario([string]$fn, $fnArgs) {
    $body = @{ action = "call"; script = "FUScenarios"; function = $fn; args = $fnArgs; timeoutMs = 60000 }
    $json = $body | ConvertTo-Json -Depth 8 -Compress
    try {
        $r = Invoke-RestMethod -Method Post -TimeoutSec 90 -ContentType "application/json" -Body $json "$base/api/tool/papyrus"
        Write-Log ("RESULT {0}" -f $r.returned)
    } catch {
        Write-Log ("RESULT {0} FAILED {1}" -f $fn, $_.Exception.Message)
    }
    Start-Sleep -Seconds 3
}

Wait-Running "start"
Start-Sleep -Seconds 3
$cell = Invoke-Papyrus "ObjectReference" "GetParentCell" @() "0x14"
if (-not $cell -or $cell.editorId -ne "WhiterunBanneredMare") {
    Invoke-Tool "console" @{ command = "coc WhiterunBanneredMare" } | Out-Null
    Start-Sleep -Seconds 8
    Wait-Running "after coc"
    Start-Sleep -Seconds 5
}
$player = "0x14"
$fw = "SexLabQuestFramework"
$exists = Invoke-Tool "papyrus" @{ action = "describe"; script = "FUScenarios" }
if (-not $exists -or -not $exists.globalFunctions) { Write-Log "RESULT FUScenarios not loaded - enable the adapter tests mod"; exit 1 }
Invoke-Papyrus "sslSystemConfig" "SetSettingBool" @("debug", $true) | Out-Null

$male = (Invoke-Papyrus "SexLabFramework" "FindAvailableActor" @(@{ form = $player }, 5000.5, 0) $fw -Neutral).formId
$female = (Invoke-Papyrus "SexLabFramework" "FindAvailableActor" @(@{ form = $player }, 5000.5, 1) $fw -Neutral).formId
if (-not $male) { $male = $female }
if (-not $female) { $female = $male }
if (-not $male) { Write-Log "RESULT no NPCs nearby"; exit 1 }
foreach ($a in @($male, $female) | Select-Object -Unique) { Invoke-Papyrus "OSafeThread" "CalmActor" @(@{ form = $a }) | Out-Null }
Write-Log "male $male female $female"

Invoke-Scenario "Fixes" @(@{ form = $female })
Invoke-Scenario "BodySearch" @()
Invoke-Scenario "JailRape" @(@{ form = $male })
Invoke-Scenario "SleepRape" @(@{ form = $female }, @{ form = $male })
Invoke-Scenario "Harassment" @(@{ form = $male }, @{ form = "TrollRace" })
Invoke-Scenario "DrunkRedux" @(@{ form = $male })
Invoke-Scenario "Solutions" @(@{ form = $female })
Invoke-Scenario "Events" @(@{ form = $female })

$papLog = Join-Path ([Environment]::GetFolderPath("MyDocuments")) "My Games\Skyrim Special Edition\Logs\Script\Papyrus.0.log"
if (Test-Path $papLog) {
    $lines = Get-Content $papLog
    foreach ($hook in "JailRapePC", "AQDT", "More", "DrunkRedux", "SS3Test", "FULeadIn") {
        $start = @($lines | Select-String -SimpleMatch "sent AnimationStart hooks=$hook").Count
        $end = @($lines | Select-String -SimpleMatch "sent AnimationEnd hooks=$hook").Count
        Write-Log ("RESULT events {0}: start={1} end={2}" -f $hook, $start, $end)
    }
    foreach ($pair in @("LeadInStart", "FULeadIn"), @("LeadInEnd", "FULeadIn"), @("AnimationChange", "More")) {
        $n = @($lines | Select-String -SimpleMatch "sent $($pair[0]) hooks=$($pair[1])").Count
        Write-Log ("RESULT event {0} ({1}): {2}" -f $pair[0], $pair[1], $n)
    }
    Write-Log "--- Papyrus errors from our scripts ---"
    $lines | Select-String -Pattern "SexLabInterface\.psc|ssl\w+\.psc|SexLab\w+\.psc|FUScenarios\.psc|SLAdapterCompat" | Select-Object -Last 15 | ForEach-Object { Write-Log $_.Line }
}
Invoke-Papyrus "sslSystemConfig" "SetSettingBool" @("debug", $false) | Out-Null
Write-Log "done"
