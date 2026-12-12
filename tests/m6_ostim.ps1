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
$log = Join-Path $PSScriptRoot "m6_ostim.log"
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
    $body = @{ action = "call"; script = "FUOStimScenarios"; function = $fn; args = $fnArgs; timeoutMs = 240000 }
    $json = $body | ConvertTo-Json -Depth 8 -Compress
    try {
        $r = Invoke-RestMethod -Method Post -TimeoutSec 300 -ContentType "application/json" -Body $json "$base/api/tool/papyrus"
        Write-Log ("RESULT {0}" -f $r.returned)
    } catch {
        Write-Log ("RESULT {0} FAILED {1}" -f $fn, $_.Exception.Message)
    }
    Start-Sleep -Seconds 3
}

Wait-Running "start"
$testStart = Get-Date
Start-Sleep -Seconds 3
$cell = Invoke-Papyrus "ObjectReference" "GetParentCell" @() "0x14"
if (-not $cell -or $cell.editorId -ne "WhiterunBanneredMare") {
    Invoke-Tool "console" @{ command = "coc WhiterunBanneredMare" } | Out-Null
    Start-Sleep -Seconds 8
    Wait-Running "after coc"
    Start-Sleep -Seconds 5
}
$player = "0x14"
$exists = Invoke-Tool "papyrus" @{ action = "describe"; script = "FUOStimScenarios" }
if (-not $exists -or -not $exists.globalFunctions) { Write-Log "RESULT FUOStimScenarios not loaded - enable the Framework Unifier - Tests mod"; exit 1 }

$male = (Invoke-Papyrus "SexLabFramework" "FindAvailableActor" @(@{ form = $player }, 5000.5, 0) "SexLabQuestFramework" -Neutral).formId
if (-not $male) { Write-Log "RESULT no male NPC nearby"; exit 1 }
Invoke-Papyrus "OSafeThread" "CalmActor" @(@{ form = $male }) | Out-Null
Write-Log "male $male"

Invoke-Scenario "Lifecycle" @(@{ form = $male })
Invoke-Scenario "Vaginal" @(@{ form = $male })
Invoke-Scenario "Anal" @(@{ form = $male })
Invoke-Scenario "Aggressive" @(@{ form = $male })
Invoke-Scenario "Surrender" @(@{ form = $male })

$skse = Join-Path ([Environment]::GetFolderPath("MyDocuments")) "My Games\Skyrim Special Edition\SKSE"
$since = $testStart.ToString("HH:mm:ss")
Write-Log "--- OMania.log since $since ---"
Get-Content (Join-Path $skse "OMania.log") | Where-Object { $_ -match "OStim|climax|Surrender|scene" -and $_.Substring(1, 8) -ge $since } | ForEach-Object { Write-Log $_ }
Write-Log "--- OStim.log ---"
Get-Content (Join-Path $skse "OStim.log") | Select-Object -Last 20 | ForEach-Object { Write-Log $_ }
Write-Log "--- AccuratePenetration frameworks ---"
Get-Content (Join-Path $skse "AccuratePenetration.log") | Where-Object { $_ -match "Framework" } | ForEach-Object { Write-Log $_ }
Write-Log "done"
