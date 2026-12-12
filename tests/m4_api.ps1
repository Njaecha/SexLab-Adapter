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
$log = Join-Path $PSScriptRoot "m4_api.log"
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
$anims = "SexLabQuestAnimations"
$crts = "SexLabQuestCreatureAnimations"
$partner = (Invoke-Papyrus "SexLabFramework" "FindAvailableActor" @(@{ form = $player }, 5000.5, -1) $fw -Neutral).formId
if (-not $partner) { Write-Log "RESULT no partner"; exit 1 }
Invoke-Papyrus "OSafeThread" "CalmActor" @(@{ form = $partner }) | Out-Null

Write-Log "--- area 5 registry ---"
Invoke-Papyrus "SexLabInterface" "ScenesReady" @() | Out-Null
Invoke-Papyrus "sslAnimationSlots" "GetCount" @($true) $anims | Out-Null
Invoke-Papyrus "sslAnimationSlots" "CountTagUsage" @("Vaginal", $true) $anims | Out-Null
$tags = Invoke-Papyrus "sslAnimationSlots" "GetAllTags" @(2, $true) $anims
Write-Log ("tag count {0}" -f @($tags).Count)
Invoke-Papyrus "sslAnimationSlots" "GetSlotNames" @(1, 5) $anims | Out-Null
$ids = Invoke-Papyrus "SexLabInterface" "SceneIds" @(2, "Vaginal", "Aggressive", $true, "", 1, 1, 0, 3)
$id = @($ids)[0]
Write-Log "scene id $id"
$name = Invoke-Papyrus "SexlabRegistry" "GetSceneName" @($id)
Invoke-Papyrus "sslAnimationSlots" "FindByName" @($name) $anims | Out-Null
Invoke-Papyrus "sslAnimationSlots" "IsRegistered" @($name) $anims | Out-Null
Invoke-Papyrus "SexlabRegistry" "SceneExists" @($id) | Out-Null
Invoke-Papyrus "SexlabRegistry" "GetActorCount" @($id) | Out-Null
Invoke-Papyrus "SexlabRegistry" "GetPositionSexA" @($id) | Out-Null
Invoke-Papyrus "SexlabRegistry" "GetSceneTags" @($id) | Out-Null
Invoke-Papyrus "SexlabRegistry" "IsSceneTag" @($id, "Vaginal") | Out-Null
Invoke-Papyrus "SexlabRegistry" "GetRaceKey" @(@{ form = $partner }) | Out-Null
Invoke-Papyrus "SexlabRegistry" "AddSceneAnnotation" @($id, "FUNote") | Out-Null
Invoke-Papyrus "SexlabRegistry" "GetSceneAnnotations" @($id) | Out-Null
Invoke-Papyrus "sslCreatureAnimationSlots" "RaceKeyHasAnimation" @("Trolls", -1, -1) $crts | Out-Null
Invoke-Papyrus "sslCreatureAnimationSlots" "HasRaceKey" @("Trolls") $crts | Out-Null
Invoke-Papyrus "sslCreatureAnimationSlots" "GetAllRaceIDs" @("Trolls") $crts | Out-Null
Invoke-Papyrus "SexLabFramework" "HasCreatureRaceKeyAnimation" @("Canines", 2, -1) $fw | Out-Null

Write-Log "--- area 4 actors ---"
Invoke-Papyrus "sslActorLibrary" "ValidateActor" @(@{ form = $partner }) $fw | Out-Null
Invoke-Papyrus "sslActorLibrary" "GetGender" @(@{ form = $partner }) $fw | Out-Null
Invoke-Papyrus "sslActorLibrary" "TreatAsFemale" @(@{ form = $partner }) $fw | Out-Null
Invoke-Papyrus "sslActorLibrary" "GetGender" @(@{ form = $partner }) $fw | Out-Null
Invoke-Papyrus "sslActorLibrary" "GetTrans" @(@{ form = $partner }) $fw | Out-Null
Invoke-Papyrus "sslActorLibrary" "ClearForcedGender" @(@{ form = $partner }) $fw | Out-Null
Invoke-Papyrus "sslActorLibrary" "GetGender" @(@{ form = $partner }) $fw | Out-Null
Invoke-Papyrus "sslActorLibrary" "AddCum" @(@{ form = $partner }, $true, $true, $false) $fw | Out-Null
Invoke-Papyrus "sslActorLibrary" "CountCum" @(@{ form = $partner }, $true, $true, $true) $fw | Out-Null
Invoke-Papyrus "sslActorLibrary" "ClearCum" @(@{ form = $partner }) $fw | Out-Null
Invoke-Papyrus "sslActorLibrary" "CountCum" @(@{ form = $partner }, $true, $true, $true) $fw | Out-Null
Invoke-Papyrus "sslActorLibrary" "ForbidActor" @(@{ form = $partner }) $fw | Out-Null
Invoke-Papyrus "sslActorLibrary" "ValidateActor" @(@{ form = $partner }) $fw | Out-Null
Invoke-Papyrus "sslActorLibrary" "AllowActor" @(@{ form = $partner }) $fw | Out-Null
Invoke-Papyrus "sslActorLibrary" "IsForbidden" @(@{ form = $partner }) $fw | Out-Null

Write-Log "--- area 3 framework: scene by id through the builder ---"
$model = Invoke-Papyrus "SexLabFramework" "NewThread" @(30.5) $fw
$ctrl = $model.formId
Invoke-Papyrus "sslThreadModel" "AddActor" @(@{ form = $player }, $false) $ctrl -Neutral | Out-Null
Invoke-Papyrus "sslThreadModel" "AddActor" @(@{ form = $partner }, $false) $ctrl -Neutral | Out-Null
Invoke-Papyrus "sslThreadModel" "DisableBedUse" @($true) $ctrl | Out-Null
Invoke-Papyrus "sslThreadModel" "SetScenes" @(,@($id)) $ctrl | Out-Null
Invoke-Papyrus "sslThreadModel" "StartThread" @() $ctrl | Out-Null
Start-Sleep -Seconds 5
$active = Invoke-Papyrus "sslThreadController" "GetActiveScene" @() $ctrl
Write-Log ("RESULT requested scene played: {0}" -f ($active -eq $id))
Invoke-Papyrus "SexLabFramework" "IsAggressor" @(0, @{ form = $partner }) $fw | Out-Null
Invoke-Papyrus "SexLabFramework" "HookStage" @("0") $fw | Out-Null
Invoke-Papyrus "sslThreadSlots" "StopAll" @() $fw | Out-Null
Start-Sleep -Seconds 8

Write-Log "--- area 6 stats ---"
Invoke-Papyrus "sslActorStats" "SexCount" @(@{ form = $player }) $fw | Out-Null
Invoke-Papyrus "sslActorStats" "GetSkill" @(@{ form = $player }, "Vaginal") $fw | Out-Null
Invoke-Papyrus "sslActorStats" "LastSexPartner" @(@{ form = $player }) $fw | Out-Null
Invoke-Papyrus "sslActorStats" "HasHadSexTogether" @(@{ form = $player }, @{ form = $partner }) $fw | Out-Null
Invoke-Papyrus "sslActorStats" "HoursSinceLastSex" @(@{ form = $player }) $fw | Out-Null
Invoke-Papyrus "sslActorStats" "GetSexuality" @(@{ form = $partner }) $fw | Out-Null
Invoke-Papyrus "SexLabStatistics" "GetTimesMet" @(@{ form = $player }, @{ form = $partner }) | Out-Null
Invoke-Papyrus "SexLabStatistics" "GetStatistic" @(@{ form = $player }, 15) | Out-Null
Invoke-Papyrus "sslActorStats" "RegisterStat" @("FUTestStat", "5") $fw -Neutral | Out-Null
Invoke-Papyrus "sslActorStats" "GetStat" @(@{ form = $player }, "FUTestStat") $fw | Out-Null
Invoke-Papyrus "sslActorStats" "AdjustBy" @(@{ form = $player }, "FUTestStat", 2) $fw | Out-Null
Invoke-Papyrus "sslActorStats" "GetStatFull" @(@{ form = $player }, "FUTestStat") $fw | Out-Null

Write-Log "--- area 7 voices, expressions, config ---"
Invoke-Papyrus "sslBaseExpression" "OpenMouth" @(@{ form = $player }) | Out-Null
Invoke-Papyrus "sslBaseExpression" "IsMouthOpen" @(@{ form = $player }) | Out-Null
Invoke-Papyrus "sslBaseExpression" "GetCurrentMFG" @(@{ form = $player }) | Out-Null
Invoke-Papyrus "sslBaseExpression" "ClearMFG" @(@{ form = $player }) | Out-Null
Invoke-Papyrus "sslBaseExpression" "IsMouthOpen" @(@{ form = $player }) | Out-Null
Invoke-Papyrus "sslExpressionSlots" "GetSlotNames" @(1, 125) $fw | Out-Null
Invoke-Papyrus "sslExpressionSlots" "GetExpressionsByStatus" @(@{ form = $player }, 1) | Out-Null
Invoke-Papyrus "sslVoiceSlots" "GetSlotNames" @(1, 125) $fw | Out-Null
Invoke-Papyrus "sslVoiceSlots" "SelectVoice" @(@{ form = $partner }) | Out-Null
Invoke-Papyrus "sslVoiceSlots" "StoreVoice" @(@{ form = $partner }, "defaultmale") | Out-Null
Invoke-Papyrus "sslVoiceSlots" "GetSavedVoice" @(@{ form = $partner }) | Out-Null
Invoke-Papyrus "sslVoiceSlots" "DeleteVoice" @(@{ form = $partner }) | Out-Null
Invoke-Papyrus "sslSystemConfig" "GetOpenMouthPhonemes" @($true) $fw | Out-Null
Invoke-Papyrus "sslSystemConfig" "SetSettingInt" @("FUTestSetting", 42) | Out-Null
Invoke-Papyrus "sslSystemConfig" "GetSettingInt" @("FUTestSetting") | Out-Null
Invoke-Papyrus "sslSystemConfig" "HasCreatureInstall" @() $fw | Out-Null
Invoke-Papyrus "sslObjectFactory" "VaginalOralAnal" @() | Out-Null

$papLog = Join-Path ([Environment]::GetFolderPath("MyDocuments")) "My Games\Skyrim Special Edition\Logs\Script\Papyrus.0.log"
if (Test-Path $papLog) {
    Write-Log "--- Papyrus errors from our scripts ---"
    Select-String -Path $papLog -Pattern "error.*(SexLabInterface|ssl|SexLab)|(SexLabInterface|ssl[A-Z]\w+|SexLab\w+)\.psc" | Select-Object -Last 20 | ForEach-Object { Write-Log $_.Line }
}
Write-Log "done"
