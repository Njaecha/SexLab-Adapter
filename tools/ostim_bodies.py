INERT = {
    "OThread.ChangeFurniture", "OThread.PlaySequence", "OThread.SetSpeed", "OThread.CallEvent",
    "OThread.AutoTransition", "OThread.AutoTransitionForActor",
    "OThreadBuilder.SetDuration", "OThreadBuilder.SetStartingSequence", "OThreadBuilder.ConcatStartingSequence",
    "OThreadBuilder.EndAfterSequence", "OThreadBuilder.UndressActors", "OThreadBuilder.NoAutoMode",
    "OThreadBuilder.NoPlayerControl", "OThreadBuilder.NoPostDialogue", "OThreadBuilder.NoUndressing",
    "OActor.SetExpressionsEnabled", "OActor.PlayExpression", "OActor.ClearExpression", "OActor.HasExpressionOverride",
    "OActor.EquipObject", "OActor.UnequipObject", "OActor.IsObjectEquipped", "OActor.SetObjectVariant",
    "OActor.UnsetObjectVariant", "OActor.AutoTransition", "OActor.UpdateExpression",
    "OPlayerThread.SetPlayerControl",
}

BODIES = {
    "OThread.NavigateTo": "\tFUOStimBridge.GoToScene(ThreadID, SceneID)",
    "OThread.QueueNavigation": "\tFUOStimBridge.GoToScene(ThreadID, SceneID)",
    "OThread.WarpTo": "\tFUOStimBridge.GoToScene(ThreadID, SceneID)",
    "OThread.QueueWarp": "\tFUOStimBridge.GoToScene(ThreadID, SceneID)",
    "OThread.StallClimax": "\tFUOStimBridge.SetThreadStalled(ThreadID, True)\n\tFUOStimBridge.ApplyStall(ThreadID)",
    "OThread.PermitClimax": "\tFUOStimBridge.SetThreadStalled(ThreadID, False)\n\tIf PermitActors\n\t\tFUOStimBridge.ClearActorStalls(ThreadID)\n\tEndIf\n\tFUOStimBridge.ApplyStall(ThreadID)",
    "OThread.IsInAutoMode": "\tsslThreadController thread = FUOStimBridge.ControllerOf(ThreadID)\n\tReturn thread && thread.AutoAdvance",
    "OThread.StartAutoMode": "\tsslThreadController thread = FUOStimBridge.ControllerOf(ThreadID)\n\tIf thread\n\t\tthread.AutoAdvance = True\n\tEndIf",
    "OThread.StopAutoMode": "\tsslThreadController thread = FUOStimBridge.ControllerOf(ThreadID)\n\tIf thread\n\t\tthread.AutoAdvance = False\n\tEndIf",

    "OThreadBuilder.Example": "\tStart(Create(Actors))",

    "OActor.GetExcitement": "\tsslActorAlias slot = FUOStimBridge.AliasOf(Act)\n\tIf slot\n\t\tReturn slot.GetEnjoyment() as Float\n\tEndIf\n\tReturn 0.0",
    "OActor.SetExcitement": "\tsslActorAlias slot = FUOStimBridge.AliasOf(Act)\n\tIf slot\n\t\tslot.AdjustEnjoyment((Excitement - slot.GetEnjoyment()) as Int)\n\tEndIf",
    "OActor.ModifyExcitement": "\tsslActorAlias slot = FUOStimBridge.AliasOf(Act)\n\tIf slot\n\t\tIf RespectMultiplier\n\t\t\tExcitement *= GetExcitementMultiplier(Act)\n\t\tEndIf\n\t\tslot.AdjustEnjoyment(Excitement as Int)\n\tEndIf",
    "OActor.StallClimax": "\tFUOStimBridge.SetActorStalled(Act, True)\n\tFUOStimBridge.ApplyStall(GetThreadID(Act))",
    "OActor.PermitClimax": "\tFUOStimBridge.SetActorStalled(Act, False)\n\tFUOStimBridge.ApplyStall(GetThreadID(Act))",
    "OActor.Climax": "\tIf !IgnoreStall && IsClimaxStalled(Act, True)\n\t\tReturn\n\tEndIf\n\tsslActorAlias slot = FUOStimBridge.AliasOf(Act)\n\tIf slot\n\t\tslot.OrgasmEffect()\n\tEndIf",
    "OActor.Mute": "\tFUOStimBridge.SetMuted(Act, True)\n\tsslActorAlias slot = FUOStimBridge.AliasOf(Act)\n\tIf slot\n\t\tslot.SetVoice(None, True)\n\tEndIf",
    "OActor.Unmute": "\tFUOStimBridge.SetMuted(Act, False)\n\tsslActorAlias slot = FUOStimBridge.AliasOf(Act)\n\tIf slot\n\t\tslot.SetVoice(None, False)\n\tEndIf",
    "OActor.VerifyActors": "\tSexLabFramework SexLab = SexLabUtil.GetAPI()\n\tIf !SexLab || !Actors\n\t\tReturn False\n\tEndIf\n\tInt i = 0\n\tWhile i < Actors.Length\n\t\tIf !Actors[i] || IsInOStim(Actors[i]) || !SexLab.IsValidActor(Actors[i])\n\t\t\tReturn False\n\t\tEndIf\n\t\ti += 1\n\tEndWhile\n\tReturn True",
    "OActor.UpdateExpression": "",
    "OActor.HasSchlong": "\tReturn OActorUtil.HasSchlong(Act)",
    "OActor.SortActors": "\tReturn OActorUtil.Sort(Actors, OActorUtil.EmptyArray(), PlayerIndex)",
    "OActor.GetSceneID": "\tReturn GetThreadID(Act)",

    "OActorUtil.SayTo": "\tIf Act && Dialogue\n\t\tAct.Say(Dialogue)\n\tEndIf",
    "OActorUtil.SayAs": "\tIf Act && Dialogue\n\t\tAct.Say(Dialogue)\n\tEndIf",
    "OActorUtil.SelectIndexAndSort": "\tReturn Sort(Actors, DominantActors)",
    "OActorUtil.GetActorsInRange": "\tReturn GetActorsInRangeV2(Center, Range, IncludeCenter, IncludePlayer, False, Condition)",

    "OPlayerThread.SetPlayerControl": "",
}


import re as _re

AREA3_INERT_PREFIXES = ("OSequence.",)


def _params(text):
    out = []
    for part in [p.strip() for p in text.split(",") if p.strip()]:
        decl = part.split("=")[0].strip().split()
        out.append((decl[0].lower(), decl[1]))
    return out


def _value(params, name):
    for kind, pname in params:
        if pname.lower() == name.lower():
            if kind == "string[]":
                return f'FUOStimBridge.JoinStrings({pname}, ",")'
            if kind == "int[]":
                return f"FUOStimBridge.JoinInts({pname})"
            if kind == "int":
                return f"({pname} as String)"
            return pname
    return None


def _array(params, name):
    for kind, pname in params:
        if pname.lower() == name.lower():
            return pname if kind == "string[]" else f"FUOStimBridge.Split({pname})"
    return None


def _library(name, params):
    m = _re.match(r"GetRandom(Furniture)?Scene(?:With(.+))?$", name)
    if not m or name == "GetRandomSceneSuperloadCSV":
        return None
    args = []
    if m.group(1):
        args.append("FurnitureType = FurnitureType")
    rest = (m.group(2) or "")
    csv = rest.lower().endswith("csv")
    core = rest[:-3] if csv else rest
    low = core.lower()
    tags = _value(params, "Tags") or _value(params, "Tag")
    types = _value(params, "Types") or _value(params, "Type")
    pos = _value(params, "Position")

    def per_actor(field):
        if csv:
            return f'{field} = FUOStimBridge.JoinStrings(FUOStimBridge.Split(Tags), ";")'
        return f'{field} = FUOStimBridge.JoinStrings(Tags, ";")'

    simple = {
        "scenetag": f"AnySceneTag = {tags}", "anyscenetag": f"AnySceneTag = {tags}", "allscenetags": f"AllSceneTags = {tags}",
        "singleactortag": f"AnyActorTagForAll = FUOStimBridge.AtPosition(Position, {tags})",
        "anysingleactortag": f"AnyActorTagForAll = FUOStimBridge.AtPosition(Position, {tags})",
        "allsingleactortags": f"AllActorTagsForAll = FUOStimBridge.AtPosition(Position, {tags})",
        "anymultiactortagforany": "AnyActorTagForAny = Tags", "anymultiactortagforall": "AnyActorTagForAll = Tags",
        "allmultiactortagsforany": "AllActorTagsForAny = Tags", "allmultiactortagsforall": "AllActorTagsForAll = Tags",
    }
    if low == "":
        pass
    elif low in simple:
        args.append(simple[low])
    elif low == "multiactortagforany":
        args.append(per_actor("AnyActorTagForAny"))
    elif low == "multiactortagforall":
        args.append(per_actor("AnyActorTagForAll"))
    elif mm := _re.match(r"(any|all)scenetags?and(any|all)multiactortags?for(any|all)$", low):
        scene = "AnySceneTag" if mm.group(1) == "any" else "AllSceneTags"
        actor = {("any", "any"): "AnyActorTagForAny", ("any", "all"): "AnyActorTagForAll",
                 ("all", "any"): "AllActorTagsForAny", ("all", "all"): "AllActorTagsForAll"}[(mm.group(2), mm.group(3))]
        args += [f"{scene} = SceneTags", f"{actor} = ActorTags"]
    elif mm := _re.match(r"(any|all)?actions?(?:for(actorandtarget|actor|target))?$", low):
        field = "AllAction" if mm.group(1) == "all" else "AnyAction"
        args.append(f"{field}{'Types' if field == 'AllAction' else 'Type'} = {types}")
        role = mm.group(2)
        many = mm.group(1) is not None
        suffix = "s" if field == "AllAction" else ""
        def roleval(param):
            v = _value(params, param)
            return f"FUOStimBridge.RepeatFor({v}, {types})" if many else v
        if role == "actor":
            args.append(f"{field}Actor{suffix} = {roleval('Position')}")
        elif role == "target":
            args.append(f"{field}Target{suffix} = {roleval('Position')}")
        elif role == "actorandtarget":
            args.append(f"{field}Actor{suffix} = {roleval('ActorPosition')}")
            args.append(f"{field}Target{suffix} = {roleval('TargetPosition')}")
    else:
        return None
    extra = (", " + ", ".join(args)) if args else ""
    return f"\tReturn GetRandomSceneSuperloadCSV(Actors{extra})"


_ROLE_FIELDS = {
    "actor": ["ActorPositions"], "actors": ["ActorPositions"], "target": ["TargetPositions"], "targets": ["TargetPositions"],
    "performer": ["PerformerPositions"], "performers": ["PerformerPositions"], "actorandtarget": ["ActorPositions", "TargetPositions"],
    "actorsandtargets": ["ActorPositions", "TargetPositions"], "mate": ["MatePositionsAny"], "matesany": ["MatePositionsAny"],
    "matesall": ["MatePositionsAll"], "participant": ["ParticipantPositionsAny"], "participantsany": ["ParticipantPositionsAny"],
    "participantsall": ["ParticipantPositionsAll"],
}


def _find(name, params):
    if name in ("FindActionSuperloadCSV", "FindActionsSuperloadCSV"):
        call = "FindActionSuperloadCSVv2" if name == "FindActionSuperloadCSV" else "FindActionsSuperloadCSVv2"
        names = ["ActorPositions", "TargetPositions", "PerformerPositions", "MatePositionsAny", "MatePositionsAll",
                 "ParticipantPositionsAny", "ParticipantPositionsAll", "Types"]
        return f"\tReturn {call}(Id, " + ", ".join(f"{n} = {n}" for n in names) + ")"
    m = _re.match(r"Find(AnyAction|AllActions|Actions|Action)(?:For(\w+?))?(CSV)?$", name)
    if not m or "Superload" in name:
        return None
    kind, role = m.group(1), (m.group(2) or "").lower()
    plural = kind in ("Actions", "AllActions")
    call = "FindActionsSuperloadCSVv2" if plural else "FindActionSuperloadCSVv2"
    args = [f"Types = {_value(params, 'Types') or _value(params, 'Type')}"]
    if role:
        fields = _ROLE_FIELDS[role]
        sources = (["ActorPosition", "TargetPosition"] if role == "actorandtarget" else
                   ["ActorPositions", "TargetPositions"] if role == "actorsandtargets" else
                   ["Positions"] if role.endswith("s") or role.endswith("any") or role.endswith("all") else ["Position"])
        for field, src in zip(fields, sources):
            args.append(f"{field} = {_value(params, src)}")
    return f"\tReturn {call}(Id, " + ", ".join(args) + ")"


def _metadata(name, params, ret):
    low = name.lower()
    if "custom" in low:
        for p in ("Fallback", "StartValue"):
            if _value(params, p):
                return f"\tReturn {p}"
        return ""
    fixed = {"IsTransition": "\tReturn False", "GetDefaultSpeed": "\tReturn 0", "GetMaxSpeed": "\tReturn 0",
             "GetAnimationId": '\tReturn ""', "GetAutoTransitionForActor": '\tReturn ""'}
    if name in fixed:
        return fixed[name]
    if mm := _re.match(r"Has(Any|All)Requirements?(CSV)?$", name):
        op = "AnyIn" if mm.group(1) == "Any" else "AllIn"
        return f"\tReturn FUOStimBridge.{op}(FUOStimBridge.Requirements(Id, Position), {_array(params, 'Requirements')})"
    for subject, getter in (("SceneTag", "GetSceneTags(Id)"), ("ActorTag", "GetActorTags(Id, Position)")):
        if mm := _re.match(rf"Has(Any|All){subject}s?(CSV)?$", name):
            op = "AnyIn" if mm.group(1) == "Any" else "AllIn"
            return f"\tReturn FUOStimBridge.{op}({getter}, {_array(params, 'Tags')})"
        if _re.match(rf"Get{subject}Overlap(CSV)?$", name):
            return f"\tReturn FUOStimBridge.Overlap({getter}, {_array(params, 'Tags')})"
    if mm := _re.match(r"Has(Any|All)?ActionTags?(OnAny|OverAll)?(CSV)?$", name):
        op = "AllIn" if mm.group(1) == "All" else "AnyIn"
        want = _array(params, "Tags") or f"FUOStimBridge.Split({_value(params, 'Tag')})"
        where = mm.group(2)
        if where == "OverAll":
            return f"\tReturn FUOStimBridge.{op}(GetAllActionsTags(Id), {want})"
        if where == "OnAny":
            return (f"\tString[] want = {want}\n\tInt count = GetActionTypes(Id).Length\n\tInt i = 0\n\tWhile i < count\n"
                    f"\t\tIf FUOStimBridge.{op}(GetActionTags(Id, i), want)\n\t\t\tReturn True\n\t\tEndIf\n\t\ti += 1\n\tEndWhile\n\tReturn False")
        return f"\tReturn FUOStimBridge.{op}(GetActionTags(Id, Index), {want})"
    if mm := _re.match(r"GetActionTagOverlap(OverAll)?(CSV)?$", name):
        source = "GetAllActionsTags(Id)" if mm.group(1) else "GetActionTags(Id, Index)"
        return f"\tReturn FUOStimBridge.Overlap({source}, {_array(params, 'Tags')})"
    return _find(name, params)


def rule(script, fn):
    params = _params(fn["params"])
    if script in ("OSequence", "OBarsScript", "OSexBar"):
        return "", True
    if script == "OLibrary":
        body = _library(fn["name"], params)
        return (body, False) if body else None
    if script == "OMetadata":
        body = _metadata(fn["name"], params, fn["ret"])
        if body is None:
            return None
        return body, "custom" in fn["name"].lower() or fn["name"] in ("IsTransition", "GetDefaultSpeed", "GetMaxSpeed", "GetAnimationId", "GetAutoTransitionForActor")
    return None


EXTRA = {
    "OStimSubthread": ["Int ThreadID = -1"],
}

_SCENE = "OThread.GetScene(0)"

_MAIN = {
    "GetBarScript": "\tReturn None",
    "ActorHasFacelight": "\tReturn False",
    "LightActor": "",
    "IsSceneAggressiveThemed": f"\tReturn OMetadata.HasSceneTag({_SCENE}, \"aggressive\")",
    "GetAggressiveActor": "\tActor[] actors = OThread.GetActors(0)\n\tBool anyVictim = False\n\tInt i = 0\n\tWhile i < actors.Length\n\t\tIf FUOStimBridge.IsVictim(actors[i])\n\t\t\tanyVictim = True\n\t\tEndIf\n\t\ti += 1\n\tEndWhile\n\tIf !anyVictim\n\t\tReturn None\n\tEndIf\n\ti = 0\n\tWhile i < actors.Length\n\t\tIf !FUOStimBridge.IsVictim(actors[i])\n\t\t\tReturn actors[i]\n\t\tEndIf\n\t\ti += 1\n\tEndWhile\n\tReturn None",
    "IsVictim": "\tReturn FUOStimBridge.IsVictim(act)",
    "GetSexPartner": "\tInt id = OActor.GetThreadID(Char)\n\tIf id < 0\n\t\tReturn None\n\tEndIf\n\tActor[] actors = OThread.GetActors(id)\n\tInt i = 0\n\tWhile i < actors.Length\n\t\tIf actors[i] != Char\n\t\t\tReturn actors[i]\n\t\tEndIf\n\t\ti += 1\n\tEndWhile\n\tReturn None",
    "PlayAnimationSequence": "", "FadeFromBlack": "", "FadeToBlack": "",
    "IsFemale": "\tReturn Act && Act.GetLeveledActorBase().GetSex() == 1",
    "AppearsFemale": "\tReturn Act && !OActorUtil.HasSchlong(Act)",
    "GetScene": "\tString[] out = new String[1]\n\tout[0] = OThread.GetScene(0)\n\tReturn out",
    "HideAllSkyUIWidgets": "", "ShowAllSkyUIWidgets": "",
    "ModifyStimMult": "\tOActor.SetExcitementMultiplier(act, OActor.GetExcitementMultiplier(act) + by)",
    "IsBeingStimulated": "\tReturn OActor.IsInOStim(act)",
    "FindBed": "\tSexLabFramework SexLab = SexLabUtil.GetAPI()\n\tIf !SexLab || !CenterRef\n\t\tReturn None\n\tEndIf\n\tIf Radius <= 0.0\n\t\tRadius = 1000.0\n\tEndIf\n\tReturn SexLab.FindBed(CenterRef, Radius)",
    "SameFloor": "\tReturn BedRef && Math.Abs(BedRef.Z - Z) <= Tolerance",
    "CheckBed": "\tSexLabFramework SexLab = SexLabUtil.GetAPI()\n\tIf !SexLab || !BedRef || !IsBed(BedRef)\n\t\tReturn False\n\tEndIf\n\tReturn !IgnoreUsed || SexLab.IsBedAvailable(BedRef)",
    "GetCurrentStimulation": "\tReturn 0.0",
    "GetHighestExcitement": "\tActor[] actors = OThread.GetActors(0)\n\tFloat best = 0.0\n\tInt i = 0\n\tWhile i < actors.Length\n\t\tFloat value = OActor.GetExcitement(actors[i])\n\t\tIf value > best\n\t\t\tbest = value\n\t\tEndIf\n\t\ti += 1\n\tEndWhile\n\tReturn best",
    "MuteFaceData": "\tOActor.Mute(Act)", "UnMuteFaceData": "\tOActor.Unmute(Act)", "FaceDataIsMuted": "\tReturn OActor.IsMuted(Act)",
    "SendExpressionEvent": "",
    "Console": "\tDebug.Trace(In)",
    "ChanceRoll": "\tReturn Utility.RandomInt(1, 100) <= Chance",
    "ShakeController": "\tGame.ShakeController(Power, Power, Duration)",
    "DisplayToastAsync": "\tDebug.Notification(txt)",
    "GetGameIsVR": "\tReturn False",
    "Profile": "",
    "RandomInt": "\tReturn Utility.RandomInt(min, max)",
    "Startup": "", "OnLoadGame": "",
    "GetAPIVersion": "\tReturn SKSE.GetPluginVersion(\"OStim\")",
    "GetDomActor": "\tReturn OThread.GetActor(0, 0)",
    "GetSubActor": "\tReturn OThread.GetActor(0, 1)",
    "GetThirdActor": "\tReturn OThread.GetActor(0, 2)",
    "GetBed": "\tReturn OThread.GetFurniture(0)",
    "SoloAnimsInstalled": "\tReturn True", "ThreesomeAnimsInstalled": "\tReturn True",
    "IsVaginal": f"\tReturn OMetadata.FindAction({_SCENE}, \"vaginalsex\") >= 0",
    "IsOral": f"\tReturn OMetadata.HasActionTagOnAny({_SCENE}, \"oral\")",
    "GetCurrentLeadingActor": "\tReturn GetDomActor()",
    "GetCurrentAnimIsAggressive": "\tReturn IsSceneAggressiveThemed()",
    "GetMostRecentOrgasmedActor": "\tReturn FUOStimBridge.LastClimaxActor(0)",
    "IsNaked": "\tReturn NPC && !NPC.GetWornForm(0x00000004)",
    "PrintBedInfo": "",
    "IsPlayerInvolved": "\tReturn OThread.IsRunning(0)",
    "IsNPCScene": "\tReturn False",
    "GetMaxSpanksAllowed": "\tReturn 0",
    "ToggleFreeCam": "", "RemapStartKey": "", "RemapFreecamKey": "", "RemapControlToggleKey": "",
    "RemapSpeedUpKey": "", "RemapSpeedDownKey": "", "RemapPullOutKey": "",
    "IntArrayContainsValue": "\tReturn Arr && Arr.Length > 0 && Arr.Find(Val) >= 0",
    "StringArrayContainsValue": "\tReturn Arr && Arr.Length > 0 && Arr.Find(Val) >= 0",
    "StringContains": "\tReturn StringUtil.Find(str, contains) >= 0",
    "IsModLoaded": "\tReturn Game.IsPluginInstalled(ESPFile)",
    "IsChild": "\tReturn act && act.IsChild()",
    "GetSpankCount": "\tReturn 0",
    "SetGameSpeed": "",
    "GetTimesOrgasm": "\tReturn OActor.GetTimesClimaxed(Act)",
    "GetTimeScale": "\tGlobalVariable scale = Game.GetFormFromFile(0x3A, \"Skyrim.esm\") as GlobalVariable\n\tReturn scale.GetValueInt()",
    "SetTimeScale": "\tGlobalVariable scale = Game.GetFormFromFile(0x3A, \"Skyrim.esm\") as GlobalVariable\n\tscale.SetValue(Time)",
    "ShowBars": "",
    "GetActorExcitement": "\tReturn OActor.GetExcitement(Act)",
    "SetActorExcitement": "\tOActor.SetExcitement(Act, Value)",
    "AddActorExcitement": "\tOActor.ModifyExcitement(Act, Value)",
    "IsInFreeCam": "\tReturn False",
    "GetScenePassword": "\tReturn 0",
    "IsActorActive": "\tReturn OActor.IsInOStim(Act)",
    "AnimationRunning": "\tReturn OThread.IsRunning(0)",
    "IsSoloScene": "\tReturn OThread.GetActors(0).Length == 1",
    "IsThreesome": "\tReturn OThread.GetActors(0).Length == 3",
    "GetCurrentAnimationSpeed": "\tReturn OThread.GetSpeed(0)",
    "AnimationIsAtMaxSpeed": "\tReturn True",
    "GetCurrentAnimationMaxSpeed": "\tReturn 0",
    "IncreaseAnimationSpeed": "", "DecreaseAnimationSpeed": "", "AdjustAnimationSpeed": "", "SetCurrentAnimationSpeed": "",
    "GetCurrentAnimation": f"\tReturn {_SCENE}",
    "GetCurrentAnimationSceneID": f"\tReturn {_SCENE}",
    "TravelToAnimationIfPossible": "\tOThread.NavigateTo(0, Animation)",
    "TravelToAnimation": "\tOThread.NavigateTo(0, Animation)",
    "WarpToAnimation": "\tOThread.WarpTo(0, Animation)",
    "IsActorInvolved": "\tReturn OThread.GetActorPosition(0, act) >= 0",
    "ForceStop": "\tOThread.Stop(0)",
    "IsBed": "\tSexLabFramework SexLab = SexLabUtil.GetAPI()\n\tReturn SexLab && Bed && (SexLab.IsBedRoll(Bed) || SexLab.IsSingleBed(Bed) || SexLab.IsDoubleBed(Bed))",
    "IsBedRoll": "\tSexLabFramework SexLab = SexLabUtil.GetAPI()\n\tReturn SexLab && Bed && SexLab.IsBedRoll(Bed)",
    "SetDefaultSettings": "",
    "Climax": "\tOActor.Climax(Act)", "Orgasm": "\tOActor.Climax(Act)",
    "GetActors": "\tReturn OThread.GetActors(0)",
    "GetActor": "\tReturn OThread.GetActor(0, Index)",
    "UsingBed": "\tReturn OThread.GetFurniture(0) != None",
    "UsingFurniture": "\tReturn OThread.GetFurniture(0) != None",
    "GetFurnitureType": "\tReturn OThread.GetFurnitureType(0)",
    "GetFurniture": "\tReturn OThread.GetFurniture(0)",
    "GetStimMult": "\tReturn OActor.GetExcitementMultiplier(Act)",
    "SetStimMult": "\tOActor.SetExcitementMultiplier(Act, Value)",
    "AddSceneMetadata": "\tOThread.AddMetadata(0, MetaTag)",
    "HasSceneMetadata": "\tReturn OThread.HasMetadata(0, MetaTag)",
    "GetAllSceneMetadata": "\tReturn OThread.GetMetadata(0)",
    "GetTimeSinceLastPlayerInteraction": "\tReturn 0.0",
    "GetTimeSinceStart": "\tReturn FUOStimBridge.SecondsSinceStart(0)",
    "SetOrgasmStall": "\tIf Set\n\t\tOThread.StallClimax(0)\n\tElse\n\t\tOThread.PermitClimax(0)\n\tEndIf",
    "GetOrgasmStall": "\tReturn OThread.IsClimaxStalled(0)",
    "AutoTransitionForActor": "\tReturn False", "AutoTransitionForPosition": "\tReturn False",
    "EndAnimation": "\tOThread.Stop(0)",
    "GetUnusedSubthread": "\tInt i = 0\n\tWhile i < 10\n\t\tOStimSubthread sub = GetSubthread(i)\n\t\tIf sub && !sub.IsInUse()\n\t\t\tReturn sub\n\t\tEndIf\n\t\ti += 1\n\tEndWhile\n\tReturn None",
    "GetSubthread": "\tQuest subthreads = Game.GetFormFromFile(0x806, \"OStim.esp\") as Quest\n\tIf !subthreads\n\t\tReturn None\n\tEndIf\n\tReturn subthreads.GetAlias(id) as OStimSubthread",
    "StartScene": "\tInt builder = OThreadBuilder.Create(OActorUtil.ToArray(Dom, Sub, zThirdActor))\n\tIf Aggressive && AggressingActor\n\t\tOThreadBuilder.SetDominantActors(builder, OActorUtil.ToArray(AggressingActor))\n\tEndIf\n\tIf Bed\n\t\tOThreadBuilder.SetFurniture(builder, Bed)\n\tEndIf\n\tIf zStartingAnimation != \"\"\n\t\tOThreadBuilder.SetStartingAnimation(builder, zStartingAnimation)\n\tEndIf\n\tReturn OThreadBuilder.Start(builder) >= 0",
    "Masturbate": "\tInt builder = OThreadBuilder.Create(OActorUtil.ToArray(Masturbator))\n\tIf MBed\n\t\tOThreadBuilder.SetFurniture(builder, MBed)\n\tEndIf\n\tOThreadBuilder.Start(builder)",
}

_MAIN_INERT = {"GetBarScript", "ActorHasFacelight", "LightActor", "PlayAnimationSequence", "FadeFromBlack", "FadeToBlack",
               "HideAllSkyUIWidgets", "ShowAllSkyUIWidgets", "GetCurrentStimulation", "SendExpressionEvent", "Profile", "Startup",
               "OnLoadGame", "PrintBedInfo", "GetMaxSpanksAllowed", "ToggleFreeCam", "RemapStartKey", "RemapFreecamKey",
               "RemapControlToggleKey", "RemapSpeedUpKey", "RemapSpeedDownKey", "RemapPullOutKey", "GetSpankCount", "SetGameSpeed",
               "ShowBars", "IsInFreeCam", "AnimationIsAtMaxSpeed", "GetCurrentAnimationMaxSpeed", "IncreaseAnimationSpeed",
               "DecreaseAnimationSpeed", "AdjustAnimationSpeed", "SetCurrentAnimationSpeed", "SetDefaultSettings",
               "GetTimeSinceLastPlayerInteraction", "AutoTransitionForActor", "AutoTransitionForPosition", "GetGameIsVR"}

_SUB = {
    "StartAI": "",
    "IsInUse": "\tReturn ThreadID >= 0 && OThread.IsRunning(ThreadID)",
    "GetScenePassword": "\tReturn ThreadID",
    "GetFurniture": "\tReturn OThread.GetFurniture(ThreadID)",
    "AnimationRunning": "\tReturn IsInUse()",
    "GetActor": "\tReturn OThread.GetActor(ThreadID, Index)",
    "GetActors": "\tReturn OThread.GetActors(ThreadID)",
    "GetHighestExcitement": "\tActor[] actors = GetActors()\n\tFloat best = 0.0\n\tInt i = 0\n\tWhile i < actors.Length\n\t\tFloat value = OActor.GetExcitement(actors[i])\n\t\tIf value > best\n\t\t\tbest = value\n\t\tEndIf\n\t\ti += 1\n\tEndWhile\n\tReturn best",
    "AdjustAnimationSpeed": "", "IncreaseAnimationSpeed": "", "DecreaseAnimationSpeed": "", "SetCurrentAnimationSpeed": "",
    "StartScene": "\tReturn StartSubthreadScene(dom, sub, third, \"\", bed, True, isAggressive, aggressingActor)",
    "GetActorExcitement": "\tReturn OActor.GetExcitement(Act)",
    "SetActorExcitement": "\tOActor.SetExcitement(Act, Value)",
    "AddActorExcitement": "\tOActor.ModifyExcitement(Act, Value)",
    "DidAnyActorDie": "\tActor[] actors = GetActors()\n\tInt i = 0\n\tWhile i < actors.Length\n\t\tIf actors[i].IsDead()\n\t\t\tReturn True\n\t\tEndIf\n\t\ti += 1\n\tEndWhile\n\tReturn False",
    "IsAnyActorInCombat": "\tActor[] actors = GetActors()\n\tInt i = 0\n\tWhile i < actors.Length\n\t\tIf actors[i].IsInCombat()\n\t\t\tReturn True\n\t\tEndIf\n\t\ti += 1\n\tEndWhile\n\tReturn False",
    "runOsexCommand": "", "AutoIncreaseSpeed": "",
    "Orgasm": "\tOActor.Climax(Act)",
    "EndAnimation": "\tOThread.Stop(ThreadID)",
    "WarpToAnimation": "\tOThread.WarpTo(ThreadID, Animation)",
    "StartSubthreadScene": "\tIf IsInUse()\n\t\tReturn False\n\tEndIf\n\tInt builder = OThreadBuilder.Create(OActorUtil.ToArray(dom, sub, zThirdActor))\n\tIf isAggressive && aggressingActor\n\t\tOThreadBuilder.SetDominantActors(builder, OActorUtil.ToArray(aggressingActor))\n\tEndIf\n\tIf furnitureObj\n\t\tOThreadBuilder.SetFurniture(builder, furnitureObj)\n\tEndIf\n\tIf startingAnimation != \"\"\n\t\tOThreadBuilder.SetStartingAnimation(builder, startingAnimation)\n\tEndIf\n\tThreadID = OThreadBuilder.Start(builder)\n\tReturn ThreadID >= 0",
}
_SUB_INERT = {"StartAI", "AdjustAnimationSpeed", "IncreaseAnimationSpeed", "DecreaseAnimationSpeed", "SetCurrentAnimationSpeed",
              "runOsexCommand", "AutoIncreaseSpeed"}

for _name, _body in _MAIN.items():
    BODIES[f"OSexIntegrationMain.{_name}"] = _body
for _name in _MAIN_INERT:
    INERT.add(f"OSexIntegrationMain.{_name}")
for _name, _body in _SUB.items():
    BODIES[f"OStimSubthread.{_name}"] = _body
for _name in _SUB_INERT:
    INERT.add(f"OStimSubthread.{_name}")


_FOREPLAY = "kissing,blowjob,vulvaleating,handjob,boobjob,footjob,vaginalfingering"

_AREA5 = {
    "OAIUtils.GetRandomForeplayAnimation": f"\tReturn OLibrary.GetRandomSceneSuperloadCSV(Actors, FurnitureType = FurnitureType, AnyActionType = \"{_FOREPLAY}\", ActionBlacklistTypes = \"intercourse\")",
    "OAIUtils.GetRandomSexAnimation": "\tReturn OLibrary.GetRandomSceneSuperloadCSV(Actors, FurnitureType = FurnitureType, AnyActionType = \"intercourse\")",
    "OAIUtils.GetPulledOutVersion": "\tReturn SceneID",

    "OActionData.FulfillsActorConditions": "\tReturn FUOStimBridge.FulfillsAction(ActionType, Act, 0)",
    "OActionData.FulfillsTargetConditions": "\tReturn FUOStimBridge.FulfillsAction(ActionType, Act, 1)",
    "OActionData.FulfillsPerformerConditions": "\tReturn FUOStimBridge.FulfillsAction(ActionType, Act, 0)",

    "OData.GetUndressingSlotMask": "\tReturn FUOStimBridge.GetUndressMask()",
    "OData.SetUndressingSlotMask": "\tFUOStimBridge.SetUndressMask(Mask)",
    "OData.GetActions": "\tReturn FUOStimBridge.ActionNames()",
    "OData.ToLocalizedString": "\tReturn Text",
    "OData.Localize": "\tReturn Text",

    "OEvent.IsChildOf": "\tReturn SuperType == SubType",

    "OFurniture.GetFurnitureType": "\tReturn FUOStimBridge.FurnitureTypeOf(FurnitureRef)",
    "OFurniture.IsChildOf": "\tReturn SuperType == SubType || (SuperType == \"bed\" && (SubType == \"singlebed\" || SubType == \"doublebed\" || SubType == \"bedroll\"))",
    "OFurniture.FindFurniture": "\tObjectReference bed = FUOStimBridge.NearestBed(CenterRef, Radius, SameFloor)\n\tIf !bed\n\t\tReturn None\n\tEndIf\n\tObjectReference[] out = new ObjectReference[1]\n\tout[0] = bed\n\tReturn out",
    "OFurniture.FindFurnitureOfType": "\tObjectReference bed = FUOStimBridge.NearestBed(CenterRef, Radius, SameFloor)\n\tIf bed && IsChildOf(Type, GetFurnitureType(bed))\n\t\tReturn bed\n\tEndIf\n\tReturn None",
    "OFurniture.GetOffset": "\tReturn new Float[4]",
    "OFurniture.GetSceneID": "\tReturn -1",

    "OIntUtil.CreateArray": "\tReturn Utility.CreateIntArray(Size, Filler)",

    "OJSON.GetActors": "\tReturn FUOStimBridge.JsonActors(Json)",
    "OJSON.GetScene": "\tReturn FUOStimBridge.JsonScene(Json)",
    "OJSON.GetMetadata": "\tReturn FUOStimBridge.JsonMetadata(Json)",

    "OSKSE.GetRmScale": "\tReturn 1.0",
    "OSKSE.SayPostDialogue": "\tIf Act && Dialogue\n\t\tAct.Say(Dialogue)\n\tEndIf",
    "OSKSE.UIExtMessageBox": "\tReturn 0",

    "OUndress.UsePapyrusUndressing": "\tReturn False",
    "OUndress.Undress": "\tArmor[] worn = FUOStimBridge.WornArmor(Act, -1)\n\tOActor.Undress(Act)\n\tReturn worn",
    "OUndress.Redress": "\tOActor.Redress(Act)\n\tReturn UndressedItems",
    "OUndress.UndressPartial": "\tArmor[] worn = FUOStimBridge.WornArmor(Act, SlotMask)\n\tOActor.UndressPartial(Act, SlotMask)\n\tReturn worn",
    "OUndress.RedressPartial": "\tOActor.RedressPartial(Act, SlotMask)\n\tReturn UndressedItems",
    "OUndress.CanUndress": "\tReturn FUOStimBridge.CanUndress(Item)",
    "OUndress.IsWig": "\tReturn FUOStimBridge.IsWig(Act, Item)",
    "OUndress.GetWornItems": "\tReturn FUOStimBridge.WornArmor(Act, -1)",
    "OUndress.TrimArmorArray": "\tReturn FUOStimBridge.TrimArmors(Items)",

    "OUtility.Translate": "\tReturn Text",
    "OUtility.ShuffleFormArray": "\tReturn FUOStimBridge.ShuffleForms(Array)",

    "OStimAddon.InstallAddon": "\tostim = OUtils.GetOStim()\n\tPlayerRef = Game.GetPlayer()\n\tAddonName = name\n\tOUtils.RegisterForOUpdate(self)\n\tDebug.Notification(name + \" installed\")",
    "OStimAddon.RegisterSavedEvents": "\tIf !RegisteredEvents\n\t\tReturn\n\tEndIf\n\tInt i = 0\n\tWhile i < RegisteredEvents.Length\n\t\tRegisterForOEvent(RegisteredEvents[i])\n\t\ti += 1\n\tEndWhile",
    "OStimAddon.RegisterForOEvent": "\tRegisterForModEvent(EventName, EventName)",

    "OUtils.GetOStim": "\tReturn Game.GetFormFromFile(0x801, \"OStim.esp\") as OSexIntegrationMain",
    "OUtils.Console": "\tDebug.Trace(In)",
    "OUtils.GetTimeOfDay": "\tFloat hour = GetCurrentHourOfDay()\n\tIf hour < 4.0 || hour > 20.0\n\t\tReturn 2\n\tElseIf hour >= 18.0 || hour <= 6.0\n\t\tReturn 1\n\tEndIf\n\tReturn 0",
    "OUtils.GetCurrentHourOfDay": "\tFloat time = Utility.GetCurrentGameTime()\n\tReturn (time - Math.Floor(time)) * 24.0",
    "OUtils.RegisterForOUpdate": "\tFUOStimBridge.RegisterForGameLoad(f)",
    "OUtils.StoreNPCDataFloat": "\tFUOStimBridge.SetNPCValue(npc, keys, num)",
    "OUtils.GetNPCDataFloat": "\tReturn FUOStimBridge.GetNPCValue(npc, keys)",
    "OUtils.StoreNPCDataInt": "\tFUOStimBridge.SetNPCValue(npc, keys, num as Float)",
    "OUtils.GetNPCDataInt": "\tReturn FUOStimBridge.GetNPCValue(npc, keys) as Int",
    "OUtils.StoreNPCDataBool": "\tFloat stored = 0.0\n\tIf value\n\t\tstored = 1.0\n\tEndIf\n\tFUOStimBridge.SetNPCValue(npc, keys, stored)",
    "OUtils.GetNPCDataBool": "\tReturn FUOStimBridge.GetNPCValue(npc, keys) != 0.0",
    "OUtils.IntArrayContainsValue": "\tReturn Arr && Arr.Length > 0 && Arr.Find(Val) >= 0",
    "OUtils.StringArrayContainsValue": "\tReturn Arr && Arr.Length > 0 && Arr.Find(Val) >= 0",
    "OUtils.StringContains": "\tReturn StringUtil.Find(str, contains) >= 0",
    "OUtils.IsModLoaded": "\tReturn Game.IsPluginInstalled(ESPFile)",
    "OUtils.GetNodeLocation": "\tFloat[] out = new Float[3]\n\tIf act && NetImmerse.HasNode(act, node, False)\n\t\tout[0] = NetImmerse.GetNodeWorldPositionX(act, node, False)\n\t\tout[1] = NetImmerse.GetNodeWorldPositionY(act, node, False)\n\t\tout[2] = NetImmerse.GetNodeWorldPositionZ(act, node, False)\n\tEndIf\n\tReturn out",
    "OUtils.GetFloatMin": "\tInt best = 0\n\tInt i = 1\n\tWhile i < arr.Length\n\t\tIf arr[i] < arr[best]\n\t\t\tbest = i\n\t\tEndIf\n\t\ti += 1\n\tEndWhile\n\tReturn best",
    "OUtils.GetFloatMax": "\tInt best = 0\n\tInt i = 1\n\tWhile i < arr.Length\n\t\tIf arr[i] > arr[best]\n\t\t\tbest = i\n\t\tEndIf\n\t\ti += 1\n\tEndWhile\n\tReturn best",
    "OUtils.ThreeDeeDistance": "\tFloat x = pointSet1[0] - pointSet2[0]\n\tFloat y = pointSet1[1] - pointSet2[1]\n\tFloat z = pointSet1[2] - pointSet2[2]\n\tReturn Math.Sqrt(x * x + y * y + z * z)",
    "OUtils.DisplayTextBanner": "\tDebug.Notification(Txt)",
    "OUtils.DisplayToastText": "\tDebug.Notification(Txt)",
    "OUtils.IsChild": "\tReturn act && act.IsChild()",
    "OUtils.GetNPC": "\tReturn Game.GetFormFromFile(id, source) as Actor",
    "OUtils.GetOriginalScale": "\tIf obj\n\t\tReturn obj.GetScale()\n\tEndIf\n\tReturn 1.0",
    "OUtils.TrigAngleZ": "\tFloat angle = 90.0 - GameAngleZ\n\tIf angle < 0.0\n\t\tangle += 360.0\n\tEndIf\n\tReturn angle",
    "OUtils.BoolArrToIntArr": "\tReturn FUOStimBridge.BoolsToInts(arr)",
    "OUtils.ObjRefArrToFormArr": "\tReturn FUOStimBridge.RefsToForms(arr)",
    "OUtils.FormArrToObjRefArr": "\tReturn FUOStimBridge.FormsToRefs(arr)",
    "OUtils.ChanceRoll": "\tReturn Utility.RandomInt(1, 100) <= Chance",
    "OUtils.FormatToDecimalPlace": "\tReturn FUOStimBridge.FormatDecimal(num, DecimalPlacesToShow)",
    "OUtils.PadString": "\tReturn FUOStimBridge.Pad(str, to, side, char)",
    "OUtils.GetFormFromFile": "\tReturn Game.GetFormFromFile(aiFormID, asFilename)",
    "OUtils.MenuOpen": "\tReturn Utility.IsInMenuMode()",
    "OUtils.FilterToPlayerFollowers": "\tReturn FUOStimBridge.Followers(acts)",
    "OUtils.IsInFirstPerson": "\tReturn Game.GetCameraState() == 0",
    "OUtils.AppearsFemale": "\tReturn Act && !OActorUtil.HasSchlong(Act)",
    "OUtils.IsNaked": "\tReturn NPC && !NPC.GetWornForm(0x00000004)",
    "OUtils.IsUIVisible": "\tReturn True",
    "OUtils.ShuffleActorArray": "\tReturn FUOStimBridge.ShuffleActors(arr)",
    "OUtils.StringArray": "\tReturn FUOStimBridge.Strings(one, two, three, four, five, six, seven, eight, nine, ten)",

    "OSANative.GetSex": "\tReturn Base.GetSex()",
    "OSANative.GetRace": "\tReturn Base.GetRace()",
    "OSANative.GetVoiceType": "\tReturn Base.GetVoiceType()",
    "OSANative.GetLeveledActorBase": "\tReturn Act.GetLeveledActorBase()",
    "OSANative.GetActors": "\tIf !CenterRef\n\t\tCenterRef = Game.GetPlayer()\n\tEndIf\n\tIf Radius <= 0.0\n\t\tRadius = 1000.0\n\tEndIf\n\tReturn OActorUtil.GetActorsInRangeV2(CenterRef, Radius, True, True)",
    "OSANative.SetPositionEx": "\tAct.SetPosition(X, Y, Z)",
    "OSANative.SortActorsByDistance": "\tReturn FUOStimBridge.SortByDistance(from, actors)",
    "OSANative.RemoveActorsWithGender": "\tReturn FUOStimBridge.RemoveGender(actors, gender)",
    "OSANative.IsWig": "\tReturn FUOStimBridge.IsWig(act, item)",
    "OSANative.SetFace": "\tIf Mode == 0\n\t\tAct.SetExpressionPhoneme(ID, Value / 100.0)\n\tElseIf Mode == 1\n\t\tAct.SetExpressionModifier(ID, Value / 100.0)\n\tElse\n\t\tAct.SetExpressionOverride(ID, Value)\n\tEndIf\n\tReturn True",
    "OSANative.ResetFace": "\tAct.ClearExpressionOverride()\n\tAct.ResetExpressionOverrides()\n\tReturn True",
    "OSANative.SetFacePhoneme": "\tAct.SetExpressionPhoneme(ID, Value / 100.0)\n\tReturn True",
    "OSANative.SetFaceModifier": "\tAct.SetExpressionModifier(ID, Value / 100.0)\n\tReturn True",
    "OSANative.GetFormID": "\tReturn FormRef.GetFormID()",
    "OSANative.GetWeight": "\tReturn FormRef.GetWeight()",
    "OSANative.GetName": "\tReturn FormRef.GetName()",
    "OSANative.GetDisplayName": "\tReturn ObjectRef.GetDisplayName()",
    "OSANative.FindBed": "\tReturn OFurniture.FindFurniture(2, CenterRef, Radius, SameFloor)",
    "OSANative.GetCoords": "\tFloat[] out = new Float[6]\n\tout[0] = ObjectRef.X\n\tout[1] = ObjectRef.Y\n\tout[2] = ObjectRef.Z\n\tout[3] = ObjectRef.GetAngleX()\n\tout[4] = ObjectRef.GetAngleY()\n\tout[5] = ObjectRef.GetAngleZ()\n\tReturn out",
    "OSANative.GetScaleFactor": "\tReturn ObjectRef.GetScale()",
    "OSANative.RemoveFormsBelowValue": "\tReturn FUOStimBridge.RemoveCheap(forms, goldvalue)",
    "OSANative.DetectionActive": "\tReturn True",
    "OSANative.PrintConsole": "\tDebug.Trace(a_str)",
    "OSANative.RandomInt": "\tReturn Utility.RandomInt(Min, Max)",
    "OSANative.RandomFloat": "\tReturn Utility.RandomFloat(Min, Max)",
    "OSANative.SendEvent": "\tIf FormRef\n\t\tFormRef.SendModEvent(Evnt)\n\tEndIf",
    "OSANative.TryLock": "\tReturn True",
    "OSANative.Translate": "\tReturn a_key",
    "OSANative.GetSceneIdFromAnimId": "\tReturn Id",
}

for _key, _body in _AREA5.items():
    BODIES[_key] = _body

_FULLY_INERT = {"OSettings", "OSexIntegrationMCM", "OStimPlayerAliasScript"}
_AREA5_SCRIPTS = {"OAIUtils", "OActionData", "OData", "OEvent", "OFurniture", "OIntUtil", "OJSON", "OSKSE", "OUndress",
                  "OUtility", "OStimAddon", "OUtils", "OSANative"}

EXTRA["OStimAddon"] = [
    "Event OnGameLoad()", "\tIf RegisteredEvents", "\t\tRegisterSavedEvents()", "\tEndIf", "EndEvent", "",
    "Event OStim_PreStart(String eventName, String strArg, Float numArg, Form sender)", "EndEvent",
    "Event OStim_Start(String eventName, String strArg, Float numArg, Form sender)", "EndEvent",
    "Event OStim_AnimationChanged(String eventName, String strArg, Float numArg, Form sender)", "EndEvent",
    "Event OStim_SceneChanged(String eventName, String strArg, Float numArg, Form sender)", "EndEvent",
    "Event OStim_Orgasm(String eventName, String strArg, Float numArg, Form sender)", "EndEvent",
    "Event OStim_End(String eventName, String strArg, Float numArg, Form sender)", "EndEvent",
]
EXTRA["OStimPlayerAliasScript"] = []


def _area5_rule(script, fn):
    if script in _FULLY_INERT or script in _AREA5_SCRIPTS:
        return "", True
    return None


_area3_rule = rule


def rule(script, fn):
    found = _area3_rule(script, fn)
    if found is not None:
        return found
    return _area5_rule(script, fn)


for _sep, _kind in ((",", "List"), (";", "Matrix")):
    _plural = "Lists" if _kind == "List" else "Matrices"
    _a, _b = ("ListA", "ListB") if _kind == "List" else ("MatrixA", "MatrixB")
    BODIES[f"OCSV.ToCSV{_kind}"] = f'\tReturn FUOStimBridge.JoinStrings(Values, "{_sep}")'
    BODIES[f"OCSV.FromCSV{_kind}"] = f'\tReturn FUOStimBridge.SplitRaw(Values, "{_sep}")'
    BODIES[f"OCSV.CreateCSV{_kind}"] = f'\tReturn FUOStimBridge.RepeatJoin(Filler, Size, "{_sep}")'
    BODIES[f"OCSV.CreateSingleCSV{_kind}Entry"] = f'\tReturn FUOStimBridge.RepeatJoin("", Index + 1, "{_sep}") + Entry'
    BODIES[f"OCSV.ConcatCSV{_plural}"] = f'\tIf {_a} == ""\n\t\tReturn {_b}\n\tElseIf {_b} == ""\n\t\tReturn {_a}\n\tEndIf\n\tReturn {_a} + "{_sep}" + {_b}'


def _superload_params():
    text = open(r"D:\Development\OStimNG\data\Scripts\Source\OLibrary.psc", encoding="utf-8", errors="replace").read()
    m = _re.search(r"Function GetRandomSceneSuperloadCSV\((.*?)\)\s*Global", text)
    return [p.split("=")[0].strip().split()[1] for p in m.group(1).split(",")]


_SUPERLOAD = _superload_params()
BODIES["OLibrary.GetRandomSceneSuperloadCSV"] = "\tFUOStimBridge.IndexScenes()\n\tReturn FUOStimBridge.SceneSuperload(" + ", ".join(_SUPERLOAD) + ")"
BODIES["OLibrary.GetAllScenes"] = "\tFUOStimBridge.IndexScenes()\n\tReturn FUOStimBridge.AllScenes()"
BODIES["OLibrary.GetScenesInRange"] = "\tFUOStimBridge.IndexScenes()\n\tReturn FUOStimBridge.ScenesInRange(Id, Actors, Distance)"
SUPERLOAD_DECL = "String Function SceneSuperload(Actor[] Actors, " + ", ".join(f"String {p}" for p in _SUPERLOAD[1:]) + ") Global Native"


# Papyrus wrappers (not natives) so plugins that copy OStim's native stubs and call them with OStim's own
# C++ signatures (AccuratePenetration) fail to bind instead of calling ours with the wrong layout.
BODIES["OThread.IsRunning"] = "\tReturn FUOStimBridge.ThreadIsRunning(ThreadID)"
BODIES["OThread.GetAllThreadIDs"] = "\tReturn FUOStimBridge.ThreadIDs()"
BODIES["OThread.GetScene"] = "\tReturn FUOStimBridge.ThreadScene(ThreadID)"
BODIES["OThread.GetActors"] = "\tReturn FUOStimBridge.ThreadActors(ThreadID)"
BODIES["OMetadata.GetActionTypes"] = "\tReturn FUOStimBridge.SceneActionTypes(Id)"


# SexLab P+: thread-level enjoyment and ForceOrgasm instead of the legacy alias calls.
BODIES["OActor.Climax"] = ("\tIf !IgnoreStall && IsClimaxStalled(Act, True)\n\t\tReturn\n\tEndIf\n"
    "\tIf FUOStimBridge.IsPlus()\n\t\tSexLabThread plus = FUOStimBridge.PlusThreadOf(Act)\n\t\tIf plus\n\t\t\tplus.ForceOrgasm(Act)\n\t\tEndIf\n\t\tReturn\n\tEndIf\n"
    "\tsslActorAlias slot = FUOStimBridge.AliasOf(Act)\n\tIf slot\n\t\tslot.OrgasmEffect()\n\tEndIf")
BODIES["OActor.GetExcitement"] = ("\tIf FUOStimBridge.IsPlus()\n\t\tSexLabThread plus = FUOStimBridge.PlusThreadOf(Act)\n\t\tIf plus\n\t\t\tReturn plus.GetEnjoyment(Act) as Float\n\t\tEndIf\n\t\tReturn 0.0\n\tEndIf\n"
    "\tsslActorAlias slot = FUOStimBridge.AliasOf(Act)\n\tIf slot\n\t\tReturn slot.GetEnjoyment() as Float\n\tEndIf\n\tReturn 0.0")
BODIES["OActor.SetExcitement"] = ("\tIf FUOStimBridge.IsPlus()\n\t\tSexLabThread plus = FUOStimBridge.PlusThreadOf(Act)\n\t\tIf plus\n\t\t\tplus.SetEnjoyment(Act, Excitement as Int)\n\t\tEndIf\n\t\tReturn\n\tEndIf\n"
    "\tsslActorAlias slot = FUOStimBridge.AliasOf(Act)\n\tIf slot\n\t\tslot.AdjustEnjoyment((Excitement - slot.GetEnjoyment()) as Int)\n\tEndIf")
BODIES["OActor.ModifyExcitement"] = ("\tIf RespectMultiplier\n\t\tExcitement *= GetExcitementMultiplier(Act)\n\tEndIf\n"
    "\tIf FUOStimBridge.IsPlus()\n\t\tSexLabThread plus = FUOStimBridge.PlusThreadOf(Act)\n\t\tIf plus\n\t\t\tplus.AdjustEnjoyment(Act, Excitement as Int)\n\t\tEndIf\n\t\tReturn\n\tEndIf\n"
    "\tsslActorAlias slot = FUOStimBridge.AliasOf(Act)\n\tIf slot\n\t\tslot.AdjustEnjoyment(Excitement as Int)\n\tEndIf")
