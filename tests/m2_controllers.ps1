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
$log = Join-Path $PSScriptRoot "m2_controllers.log"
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

Wait-Running "start"
Start-Sleep -Seconds 3
$cell = Invoke-Papyrus "ObjectReference" "GetParentCell" @() "0x14"
if (-not $cell -or $cell.editorId -ne "WhiterunBanneredMare") {
    Write-Log "coc BanneredMare"
    Invoke-Tool "console" @{ command = "coc WhiterunBanneredMare" } | Out-Null
    Start-Sleep -Seconds 8
    Wait-Running "after coc"
    Start-Sleep -Seconds 5
}

$player = "0x14"
Write-Log "--- race keys ---"
foreach ($race in "NordRace", "TrollRace", "WolfRace", "DLC2RieklingRace", "HorseRace", "DogRace") {
    Write-Log "race $race"
    Invoke-Papyrus "sslCreatureAnimationSlots" "GetRaceKey" @(@{ form = $race }) | Out-Null
}

Write-Log "--- FindAvailableActor ---"
$any = Invoke-Papyrus "SexLabFramework" "FindAvailableActor" @(@{ form = $player }, 5000.5, -1) "SexLabQuestFramework" -Neutral
Invoke-Papyrus "SexLabFramework" "FindAvailableActor" @(@{ form = $player }, 5000.5, 0) "SexLabQuestFramework" -Neutral | Out-Null
Invoke-Papyrus "SexLabFramework" "FindAvailableActor" @(@{ form = $player }, 5000.5, 1) "SexLabQuestFramework" -Neutral | Out-Null
if (-not $any -or -not $any.formId) { Write-Log "RESULT FindAvailableActor found nobody"; exit 1 }
$partner = $any.formId
Invoke-Papyrus "Actor" "GetDisplayName" @() $partner | Out-Null
Invoke-Papyrus "OSafeThread" "CalmActor" @(@{ form = $partner }) | Out-Null

Write-Log "--- controllers before start ---"
Invoke-Papyrus "SexLabFramework" "GetPlayerController" @() "SexLabQuestFramework" | Out-Null
Invoke-Papyrus "SexLabFramework" "GetActorController" @(@{ form = $partner }) "SexLabQuestFramework" | Out-Null

Write-Log "--- QuickStart with an unknown tag (fallback pass) ---"
$ctrl = Invoke-Papyrus "SexLabFramework" "QuickStart" @(@{ form = $player }, @{ form = $partner }, @{ form = $partner }, @{ form = $partner }, @{ form = $partner }, @{ form = $player }, "FrameworkUnifierTest", "FrameworkUnifierNoSuchTag") "SexLabQuestFramework"
if (-not $ctrl -or -not $ctrl.formId) { Write-Log "RESULT QuickStart returned no controller"; exit 1 }
Start-Sleep -Seconds 4
$tid = Invoke-Papyrus "SexLabInterface" "ThreadIdOf" @(@{ form = $ctrl.formId })

Write-Log "--- controllers during scene ---"
Invoke-Papyrus "SexLabFramework" "GetPlayerController" @() "SexLabQuestFramework" | Out-Null
Invoke-Papyrus "SexLabFramework" "GetActorController" @(@{ form = $partner }) "SexLabQuestFramework" | Out-Null
Invoke-Papyrus "SexLabFramework" "GetController" @($tid) "SexLabQuestFramework" | Out-Null
Invoke-Papyrus "SexLabInterface" "ThreadBusy" @($tid) | Out-Null
Invoke-Papyrus "sslThreadController" "HasActor" @(@{ form = $player }) $ctrl.formId | Out-Null
Invoke-Papyrus "sslThreadController" "HasActor" @(@{ form = $partner }) $ctrl.formId | Out-Null
Invoke-Papyrus "SexLabFramework" "FindAvailableActor" @(@{ form = $player }, 5000.5, -1) "SexLabQuestFramework" -Neutral | Out-Null

Write-Log "--- AdvanceStage ---"
$ostimTid = Invoke-Papyrus "OActor" "GetThreadID" @(@{ form = $player })
$before = Invoke-Papyrus "OThread" "GetScene" @($ostimTid)
Invoke-Papyrus "sslThreadController" "AdvanceStage" @($false) $ctrl.formId | Out-Null
Start-Sleep -Seconds 4
$after = Invoke-Papyrus "OThread" "GetScene" @($ostimTid)
Write-Log ("RESULT AdvanceStage changed scene: {0}" -f ($before -ne $after))
Invoke-Papyrus "sslThreadController" "AdvanceStage" @($true) $ctrl.formId | Out-Null
Start-Sleep -Seconds 2
Invoke-Papyrus "OThread" "GetScene" @($ostimTid) | Out-Null

Write-Log "--- stop ---"
Invoke-Papyrus "OThread" "Stop" @($ostimTid) | Out-Null
Start-Sleep -Seconds 8

Write-Log "--- controllers after end ---"
Invoke-Papyrus "SexLabFramework" "GetPlayerController" @() "SexLabQuestFramework" | Out-Null
Invoke-Papyrus "SexLabFramework" "GetController" @($tid) "SexLabQuestFramework" | Out-Null
Invoke-Papyrus "SexLabInterface" "ThreadBusy" @($tid) | Out-Null
Invoke-Papyrus "sslThreadController" "HasActor" @(@{ form = $player }) $ctrl.formId | Out-Null
Invoke-Papyrus "SexLabFramework" "IsActorActive" @(@{ form = $player }) "SexLabQuestFramework" | Out-Null

$papLog = Join-Path ([Environment]::GetFolderPath("MyDocuments")) "My Games\Skyrim Special Edition\Logs\Script\Papyrus.0.log"
if (Test-Path $papLog) {
    Write-Log "--- Papyrus log errors mentioning SexLab/SOS ---"
    Select-String -Path $papLog -Pattern "MusSOS|sslThread|SexLabFramework|SexLabInterface" | Select-Object -Last 15 | ForEach-Object { Write-Log $_.Line }
}
Write-Log "done"
