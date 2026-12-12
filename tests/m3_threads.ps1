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
$log = Join-Path $PSScriptRoot "m3_threads.log"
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
    Invoke-Tool "console" @{ command = "coc WhiterunBanneredMare" } | Out-Null
    Start-Sleep -Seconds 8
    Wait-Running "after coc"
    Start-Sleep -Seconds 5
}
$player = "0x14"
$fw = "SexLabQuestFramework"

Write-Log "--- area 1 helpers ---"
$partner = (Invoke-Papyrus "SexLabFramework" "FindAvailableActor" @(@{ form = $player }, 5000.5, -1) $fw -Neutral).formId
if (-not $partner) { Write-Log "RESULT no partner"; exit 1 }
Invoke-Papyrus "OSafeThread" "CalmActor" @(@{ form = $partner }) | Out-Null
$arr = Invoke-Papyrus "SexLabUtil" "MakeActorArray" @(@{ form = $player }, @{ form = $partner }) -Neutral
Invoke-Papyrus "SexLabUtil" "GetGenderTag" @(1, 1, 0) | Out-Null
Invoke-Papyrus "SexLabUtil" "IntIfElse" @($true, 7, 3) | Out-Null
Invoke-Papyrus "SexLabUtil" "RemoveSubString" @("a,b,c", ",b") | Out-Null
Invoke-Papyrus "SexLabUtil" "ActorName" @(@{ form = $partner }) | Out-Null
Invoke-Papyrus "SexLabUtil" "IsValidActor" @(@{ form = $partner }) | Out-Null
Invoke-Papyrus "SexLabUtil" "GetSex" @(@{ form = $player }) | Out-Null
Invoke-Papyrus "sslUtility" "ArgString" @(" x , y ,z", ",") | Out-Null
Invoke-Papyrus "sslUtility" "Trim" @("  pad  ") | Out-Null
Invoke-Papyrus "sslUtility" "IntArray" @(4) | Out-Null
Invoke-Papyrus "sslThreadLibrary" "FindBed" @(@{ form = $player }, 3000.5, $true) $fw -Neutral | Out-Null
Invoke-Papyrus "sslThreadLibrary" "TrackActor" @(@{ form = $partner }, "FUTrackTest") $fw | Out-Null
Invoke-Papyrus "sslThreadLibrary" "IsActorTracked" @(@{ form = $partner }) $fw | Out-Null

Write-Log "--- builder start with no bed ---"
$model = Invoke-Papyrus "SexLabFramework" "NewThread" @(30.5) $fw
if (-not $model -or -not $model.formId) { Write-Log "RESULT NewThread failed"; exit 1 }
$ctrl = $model.formId
Invoke-Papyrus "sslThreadModel" "AddActor" @(@{ form = $player }, $true) $ctrl -Neutral | Out-Null
Invoke-Papyrus "sslThreadModel" "AddActor" @(@{ form = $partner }, $false) $ctrl -Neutral | Out-Null
Invoke-Papyrus "sslThreadModel" "DisableBedUse" @($true) $ctrl | Out-Null
Invoke-Papyrus "sslThreadModel" "SetHook" @("FUThreadTest") $ctrl | Out-Null
Invoke-Papyrus "sslThreadModel" "SetConsent" @($false) $ctrl | Out-Null
$started = Invoke-Papyrus "sslThreadModel" "StartThread" @() $ctrl
if (-not $started -or -not $started.formId) { Write-Log "RESULT StartThread failed"; exit 1 }
Start-Sleep -Seconds 5

Write-Log "--- thread state ---"
foreach ($fn in "GetStatus", "GetActiveScene", "GetActiveStage", "GetPositions", "GetPositionSexes", "IsConsent", "GetTime", "GetHook", "GetSubmissives") {
    Invoke-Papyrus "sslThreadController" $fn @() $ctrl | Out-Null
}
Invoke-Papyrus "sslThreadController" "GetSubmissive" @(@{ form = $player }) $ctrl | Out-Null
Invoke-Papyrus "sslThreadController" "IsAggressor" @(@{ form = $partner }) $ctrl | Out-Null
Invoke-Papyrus "sslThreadController" "GetInteractionFlags" @(@{ form = $player }) $ctrl | Out-Null
Invoke-Papyrus "sslThreadController" "GetInteractionFlags" @(@{ form = $partner }) $ctrl | Out-Null
Invoke-Papyrus "sslThreadController" "AddTag" @("FUTag") $ctrl | Out-Null
Invoke-Papyrus "sslThreadController" "HasTag" @("FUTag") $ctrl | Out-Null
Invoke-Papyrus "sslThreadController" "RemoveTag" @("FUTag") $ctrl | Out-Null
Invoke-Papyrus "sslThreadController" "HasTag" @("FUTag") $ctrl | Out-Null
Invoke-Papyrus "sslThreadController" "AddContext" @("FUContext") $ctrl | Out-Null
Invoke-Papyrus "sslThreadController" "HasContext" @("FUContext") $ctrl | Out-Null
Invoke-Papyrus "sslThreadController" "SetConsent" @($true) $ctrl | Out-Null
Invoke-Papyrus "sslThreadController" "IsConsent" @() $ctrl | Out-Null
Invoke-Papyrus "sslThreadController" "DisableOrgasm" @(@{ form = $player }, $true) $ctrl | Out-Null
Invoke-Papyrus "sslThreadController" "IsOrgasmAllowed" @(@{ form = $player }) $ctrl | Out-Null
Invoke-Papyrus "sslThreadController" "DisableOrgasm" @(@{ form = $player }, $false) $ctrl | Out-Null
Invoke-Papyrus "sslThreadController" "SetEnjoyment" @(@{ form = $partner }, 40) $ctrl | Out-Null
Invoke-Papyrus "OActor" "GetExcitement" @(@{ form = $partner }) | Out-Null
Invoke-Papyrus "sslThreadSlots" "ActiveThreads" @() $fw | Out-Null
Invoke-Papyrus "sslThreadSlots" "GetThreadByActor" @(@{ form = $partner }) $fw | Out-Null

Write-Log "--- GoToStage ---"
$before = Invoke-Papyrus "sslThreadController" "GetActiveStage" @() $ctrl
Invoke-Papyrus "sslThreadController" "GoToStage" @(2) $ctrl | Out-Null
Start-Sleep -Seconds 5
$after = Invoke-Papyrus "sslThreadController" "GetActiveStage" @() $ctrl
Write-Log ("RESULT GoToStage changed stage: {0}" -f ($before -ne $after))
Invoke-Papyrus "sslThreadController" "GetStageHistory" @() $ctrl | Out-Null

Write-Log "--- StopAll ---"
Invoke-Papyrus "sslThreadSlots" "StopAll" @() $fw | Out-Null
Start-Sleep -Seconds 8
Invoke-Papyrus "sslThreadController" "GetStatus" @() $ctrl | Out-Null
Invoke-Papyrus "sslThreadController" "GetTimeTotal" @() $ctrl | Out-Null
Invoke-Papyrus "sslThreadController" "GetStageHistoryLength" @() $ctrl | Out-Null
Invoke-Papyrus "SexLabFramework" "IsActorActive" @(@{ form = $player }) $fw | Out-Null
Invoke-Papyrus "sslThreadLibrary" "UntrackActor" @(@{ form = $partner }, "FUTrackTest") $fw | Out-Null

$papLog = Join-Path ([Environment]::GetFolderPath("MyDocuments")) "My Games\Skyrim Special Edition\Logs\Script\Papyrus.0.log"
if (Test-Path $papLog) {
    Write-Log "--- Papyrus errors from our scripts ---"
    Select-String -Path $papLog -Pattern "SexLabInterface|sslThread|SexLabUtil|sslUtility|FrameworkUnifier" | Select-Object -Last 20 | ForEach-Object { Write-Log $_.Line }
}
Write-Log "done"
