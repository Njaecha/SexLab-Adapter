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
$log = Join-Path $PSScriptRoot "m1_quickstart.log"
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
                Write-Log "[$label] running at frame $($b.frame)"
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
    $r = Invoke-Tool "papyrus" $body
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

Invoke-Tool "console" @{ command = "player.placeatme A2C8E 1" } | Out-Null
Start-Sleep -Seconds 3
$refs = Invoke-Tool "inspect" @{ kind = "refs"; formType = "Actor"; limit = 300 }
$partner = $refs.refs | Where-Object { $_.base.name -eq "Lydia" } | Sort-Object { [Convert]::ToUInt32(($_.formId -replace '^0x', ''), 16) } | Select-Object -Last 1
if (-not $partner) { Write-Log "no spawned partner found"; exit 1 }
$lydia = $partner.formId
Write-Log "partner $lydia"
Invoke-Papyrus "OSafeThread" "CalmActor" @(@{ form = $lydia }) | Out-Null

$player = "0x14"
$ctrl = Invoke-Papyrus "SexLabFramework" "QuickStart" @(@{ form = $player }, @{ form = $lydia }, @{ form = $lydia }, @{ form = $lydia }, @{ form = $lydia }, @{ form = $player }, "FrameworkUnifierTest", "Vaginal") "SexLabQuestFramework"
if (-not $ctrl -or -not $ctrl.formId) { Write-Log "RESULT QuickStart returned no controller"; exit 1 }
Start-Sleep -Seconds 4

$tid = Invoke-Papyrus "SexLabInterface" "ThreadIdOf" @(@{ form = $ctrl.formId })
Invoke-Papyrus "SexLabFramework" "IsActorActive" @(@{ form = $player }) "SexLabQuestFramework" | Out-Null
Invoke-Papyrus "SexLabFramework" "HookActors" @("$tid") "SexLabQuestFramework" | Out-Null
Invoke-Papyrus "SexLabFramework" "HookVictim" @("$tid") "SexLabQuestFramework" | Out-Null
$faction = Invoke-Papyrus "Game" "GetFormFromFile" @(58639, "SexLab.esm")
Invoke-Papyrus "Actor" "IsInFaction" @(@{ form = $faction.formId }) $player | Out-Null
Invoke-Papyrus "sslThreadController" "GetTags" @() $ctrl.formId | Out-Null
Invoke-Papyrus "sslThreadController" "HasTag" @("Vaginal") $ctrl.formId | Out-Null
Invoke-Papyrus "sslThreadController" "HasTag" @("Aggressive") $ctrl.formId | Out-Null
Invoke-Papyrus "sslThreadController" "IsVictim" @(@{ form = $player }) $ctrl.formId | Out-Null
Invoke-Papyrus "sslThreadController" "IsConsent" @() $ctrl.formId | Out-Null
Invoke-Papyrus "sslThreadController" "GetActiveScene" @() $ctrl.formId | Out-Null
Invoke-Papyrus "SexLabInterface" "ThreadIsAggressive" @($tid) | Out-Null
Invoke-Papyrus "SexLabInterface" "ThreadStage" @($tid) | Out-Null
Invoke-Papyrus "SexLabInterface" "ThreadStageCount" @($tid) | Out-Null
Invoke-Papyrus "SexLabFramework" "GetGender" @(@{ form = $player }) "SexLabQuestFramework" | Out-Null
Invoke-Papyrus "SexLabFramework" "GetEnjoyment" @($tid, @{ form = $player }) "SexLabQuestFramework" | Out-Null
Invoke-Papyrus "SexLabInterface" "ThreadCum" @($tid, 0) | Out-Null
Invoke-Papyrus "SexLabInterface" "ThreadCum" @($tid, 1) | Out-Null
Invoke-Papyrus "OActor" "Climax" @(@{ form = $player }, $false) | Out-Null
Start-Sleep -Seconds 3
Invoke-Papyrus "SexLabInterface" "OrgasmCount" @($tid, @{ form = $player }) | Out-Null
Invoke-Papyrus "SexLabInterface" "ThreadStageCount" @($tid) | Out-Null
Invoke-Papyrus "SexLabInterface" "ThreadStage" @($tid) | Out-Null
$ostimTid = Invoke-Papyrus "OActor" "GetThreadID" @(@{ form = $player })
Invoke-Papyrus "OThread" "GetScene" @($ostimTid) | Out-Null

Start-Sleep -Seconds 6
Invoke-Papyrus "OThread" "Stop" @($ostimTid) | Out-Null
Start-Sleep -Seconds 5
Invoke-Papyrus "SexLabFramework" "IsActorActive" @(@{ form = $player }) "SexLabQuestFramework" | Out-Null
Invoke-Papyrus "Actor" "IsInFaction" @(@{ form = $faction.formId }) $player | Out-Null
Invoke-Papyrus "SexLabFramework" "HookActors" @("$tid") "SexLabQuestFramework" | Out-Null

Write-Log "--- thread builder ---"
Start-Sleep -Seconds 3
$model = Invoke-Papyrus "SexLabFramework" "NewThread" @(30.5) "SexLabQuestFramework"
if (-not $model -or -not $model.formId) { Write-Log "RESULT NewThread returned no model"; exit 1 }
$btid = Invoke-Papyrus "SexLabInterface" "ThreadIdOf" @(@{ form = $model.formId })
Invoke-Papyrus "sslThreadModel" "AddActor" @(@{ form = $player }, $true) $model.formId -Neutral | Out-Null
Invoke-Papyrus "sslThreadModel" "AddActor" @(@{ form = $lydia }, $false) $model.formId -Neutral | Out-Null
Invoke-Papyrus "sslThreadModel" "AddActor" @(@{ form = $lydia }, $false) $model.formId -Neutral | Out-Null
Invoke-Papyrus "sslThreadModel" "SetHook" @("FrameworkUnifierBuilderA,FrameworkUnifierBuilderB") $model.formId | Out-Null
Invoke-Papyrus "sslThreadModel" "DisableBedUse" @($true) $model.formId | Out-Null
Invoke-Papyrus "SexLabInterface" "BuilderActors" @($btid) | Out-Null
Invoke-Papyrus "SexLabInterface" "BuilderVictim" @($btid) | Out-Null
Invoke-Papyrus "SexLabInterface" "BuilderHooks" @($btid) | Out-Null
Invoke-Papyrus "SexLabInterface" "BuilderAllowBed" @($btid) | Out-Null
$bctrl = Invoke-Papyrus "sslThreadModel" "StartThread" @() $model.formId
if (-not $bctrl -or -not $bctrl.formId) { Write-Log "RESULT builder StartThread returned no controller" }
Start-Sleep -Seconds 4
Invoke-Papyrus "SexLabInterface" "ThreadActors" @($btid) | Out-Null
Invoke-Papyrus "SexLabInterface" "ThreadVictim" @($btid) | Out-Null
Invoke-Papyrus "SexLabInterface" "ThreadHooks" @($btid) | Out-Null
Invoke-Papyrus "SexLabInterface" "ThreadIsAggressive" @($btid) | Out-Null
$ostimTid = Invoke-Papyrus "OActor" "GetThreadID" @(@{ form = $player })
Invoke-Papyrus "OThread" "GetScene" @($ostimTid) | Out-Null
Start-Sleep -Seconds 4
Invoke-Papyrus "OThread" "Stop" @($ostimTid) | Out-Null
Start-Sleep -Seconds 5
Invoke-Papyrus "SexLabFramework" "IsActorActive" @(@{ form = $player }) "SexLabQuestFramework" | Out-Null
Write-Log "done"
