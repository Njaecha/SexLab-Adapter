import json
from pathlib import Path

from api_helpers import body

F = "SexLabFramework"
I = "SexLabInterface"

PROP = {
    "sslActorLibrary": "ActorLib",
    "sslThreadLibrary": "ThreadLib",
    "sslActorStats": "Stats",
    "sslThreadSlots": "ThreadSlots",
    "sslAnimationSlots": "AnimSlots",
    "sslVoiceSlots": "VoiceSlots",
    "sslExpressionSlots": "ExpressionSlots",
    "sslObjectFactory": "Factory",
    "sslSystemConfig": "Config",
}

RENAMES = {
    "GetAnimationsByType": ("sslAnimationSlots", "GetByType"),
    "PickAnimationsByActors": ("sslAnimationSlots", "PickByActors"),
    "GetAnimationsByDefault": ("sslAnimationSlots", "GetByDefault"),
    "GetAnimationsByDefaultTags": ("sslAnimationSlots", "GetByDefaultTags"),
    "GetAnimationByName": ("sslAnimationSlots", "GetByName"),
    "GetAnimationByRegistry": ("sslAnimationSlots", "GetbyRegistrar"),
    "FindAnimationByName": ("sslAnimationSlots", "FindByName"),
    "GetAnimationCount": ("sslAnimationSlots", "GetCount"),
    "GetAllAnimationTags": ("sslAnimationSlots", "GetAllTags"),
    "MakeAnimationGenderTag": ("sslActorLibrary", "MakeGenderTag"),
    "GetSavedVoice": ("sslVoiceSlots", "GetSaved"),
    "GetVoiceByGender": ("sslVoiceSlots", "PickGender"),
    "GetVoicesByGender": ("sslVoiceSlots", "GetAllGender"),
    "GetVoiceByName": ("sslVoiceSlots", "GetByName"),
    "FindVoiceByName": ("sslVoiceSlots", "FindByName"),
    "GetVoiceBySlot": ("sslVoiceSlots", "GetBySlot"),
    "GetVoiceByTags": ("sslVoiceSlots", "GetByTags"),
    "GetVoicesByTags": ("sslVoiceSlots", "GetAllByTags"),
    "PickExpressionByStatus": ("sslExpressionSlots", "PickByStatus"),
    "GetExpressionsByStatus": ("sslExpressionSlots", "GetByStatus"),
    "GetExpressionByName": ("sslExpressionSlots", "GetByName"),
    "FindExpressionByName": ("sslExpressionSlots", "FindByName"),
    "GetExpressionBySlot": ("sslExpressionSlots", "GetBySlot"),
    "GetActorStat": ("sslActorStats", "GetStat"),
    "GetActorStatInt": ("sslActorStats", "GetStatInt"),
    "GetActorStatFloat": ("sslActorStats", "GetStatFloat"),
    "SetActorStat": ("sslActorStats", "SetStat"),
    "ActorAdjustBy": ("sslActorStats", "AdjustBy"),
    "GetActorStatFull": ("sslActorStats", "GetStatFull"),
    "NewAnimationObject": ("sslObjectFactory", "NewAnimation"),
    "NewVoiceObject": ("sslObjectFactory", "NewVoice"),
    "NewExpressionObject": ("sslObjectFactory", "NewExpression"),
    "GetSetAnimationObject": ("sslObjectFactory", "GetSetAnimation"),
    "GetSetVoiceObject": ("sslObjectFactory", "GetSetVoice"),
    "GetSetExpressionObject": ("sslObjectFactory", "GetSetExpression"),
    "NewAnimationObjectCopy": ("sslObjectFactory", "NewAnimationCopy"),
    "NewVoiceObjectCopy": ("sslObjectFactory", "NewVoiceCopy"),
    "NewExpressionObjectCopy": ("sslObjectFactory", "NewExpressionCopy"),
    "GetAnimationObject": ("sslObjectFactory", "GetAnimation"),
    "GetVoiceObject": ("sslObjectFactory", "GetVoice"),
    "GetExpressionObject": ("sslObjectFactory", "GetExpression"),
    "HasAnimationObject": ("sslObjectFactory", "HasAnimation"),
    "HasVoiceObject": ("sslObjectFactory", "HasVoice"),
    "HasExpressionObject": ("sslObjectFactory", "HasExpression"),
    "ReleaseAnimationObject": ("sslObjectFactory", "ReleaseAnimation"),
    "ReleaseVoiceObject": ("sslObjectFactory", "ReleaseVoice"),
    "ReleaseExpressionObject": ("sslObjectFactory", "ReleaseExpression"),
    "RemoveRegisteredAnimation": ("sslAnimationSlots", "UnregisterAnimation"),
    "RemoveRegisteredVoice": ("sslVoiceSlots", "UnregisterVoice"),
    "RemoveRegisteredExpression": ("sslExpressionSlots", "UnregisterExpression"),
    "GetSexAll": ("sslActorLibrary", "GetSexAll"),
    "CountSexAll": ("sslActorLibrary", "CountSexAll"),
    "CountMale": ("sslActorLibrary", "CountMale"),
    "CountFemale": ("sslActorLibrary", "CountFemale"),
    "CountFuta": ("sslActorLibrary", "CountFuta"),
    "CountCreatures": ("sslActorLibrary", "CountCreatures"),
    "CountCrtMale": ("sslActorLibrary", "CountCrtMale"),
    "CountCrtFemale": ("sslActorLibrary", "CountCrtFemale"),
    "SelectVoice": ("sslVoiceSlots", "SelectVoice"),
    "SelectVoiceByTags": ("sslVoiceSlots", "SelectVoiceByTags"),
    "SelectVoiceByTagsA": ("sslVoiceSlots", "SelectVoiceByTagsA"),
    "StoreVoice": ("sslVoiceSlots", "StoreVoice"),
    "GetStoredVoice": ("sslVoiceSlots", "GetSavedVoice"),
    "ClearVoice": ("sslVoiceSlots", "DeleteVoice"),
}

FUNCTIONS = {
    f"{F}.SetActorStat": body("""
        Stats.SetStat(ActorRef, Name, Value)
        Return Value
    """),
    f"{F}.GetStat": ["Return Stats.GetStat(PlayerRef, Name)"],
    f"{F}.GetStatFull": ["Return Stats.GetStatFull(PlayerRef, Name)"],
    f"{F}.GetStatInt": ["Return Stats.GetStatInt(PlayerRef, Name)"],
    f"{F}.GetStatFloat": ["Return Stats.GetStatFloat(PlayerRef, Name)"],
    f"{F}.AdjustBy": ["Return Stats.AdjustBy(PlayerRef, Name, AdjustBy)"],
    f"{F}.GetVoice": ["Return VoiceSlots.PickVoice(ActorRef)"],
    f"{F}.OpenMouth": ["sslBaseExpression.OpenMouth(ActorRef)"],
    f"{F}.CloseMouth": ["sslBaseExpression.CloseMouth(ActorRef)"],
    f"{F}.IsMouthOpen": ["Return sslBaseExpression.IsMouthOpen(ActorRef)"],
    f"{F}.GetCurrentMFG": ["Return sslBaseExpression.GetCurrentMFG(ActorRef)"],
    f"{F}.ClearMFG": ["sslBaseExpression.ClearMFG(ActorRef)"],
    f"{F}.ClearPhoneme": ["sslBaseExpression.ClearPhoneme(ActorRef)"],
    f"{F}.ClearModifier": ["sslBaseExpression.ClearModifier(ActorRef)"],
    f"{F}.ApplyPresetFloats": ["sslBaseExpression.ApplyPresetFloats(ActorRef, Preset)"],
    f"{F}.ApplyPreset": ["sslBaseExpression.ApplyPreset(ActorRef, Preset)"],
    f"{F}.MergeAnimationLists": ["Return sslUtility.MergeAnimationLists(List1, List2)"],
    f"{F}.GetAllAnimationTagsInArray": ["Return sslUtility.GetAllAnimationTagsInArray(List)"],
    f"{F}.TransGenderCount": body("""
        Int[] out = Utility.CreateIntArray(3)
        Int i = 0
        While Positions && i < Positions.Length
            Int t = ActorLib.GetTrans(Positions[i])
            If t >= 0 && t < 3
                out[t] = out[t] + 1
            ElseIf t >= 3
                out[2] = out[2] + 1
            EndIf
            i += 1
        EndWhile
        Return out
    """),
    f"{F}.TransMaleCount": ["Return TransGenderCount(Positions)[0]"],
    f"{F}.TransFemaleCount": ["Return TransGenderCount(Positions)[1]"],
    f"{F}.TransCreatureCount": ["Return TransGenderCount(Positions)[2]"],
    f"{F}.CountCumVaginal": ["Return ActorLib.CountCum(ActorRef, True, False, False)"],
    f"{F}.CountCumOral": ["Return ActorLib.CountCum(ActorRef, False, True, False)"],
    f"{F}.CountCumAnal": ["Return ActorLib.CountCum(ActorRef, False, False, True)"],
    f"{F}.GetVoiceByTag": ['Return VoiceSlots.GetByTags(sslUtility.MakeArgs(",", Tag1, Tag2), TagSuppress, RequireAll)'],
    f"{F}.PickExpressionsByTag": ["Return ExpressionSlots.RandomByTag(Tag, SexLabInterface.Gender(ActorRef) != 0)"],
    f"{F}.GetExpressionsByTag": ["Return ExpressionSlots.GetByTag(Tag, SexLabInterface.Gender(ActorRef) != 0)"],
    f"{F}.RandomExpressionByTag": ["Return ExpressionSlots.RandomByTag(Tag)"],
    f"{F}.IsAggressor": body("""
        sslThreadController thread = GetController(tid)
        Return thread && thread.IsAggressor(ActorRef)
    """),
    f"{F}.IsUsingStrapon": body("""
        sslThreadController thread = GetController(tid)
        Return thread && thread.IsUsingStrapon(ActorRef)
    """),
    f"{F}.PregnancyRisk": body("""
        sslThreadController thread = GetController(tid)
        Return thread && thread.PregnancyRisk(ActorRef, AllowFemaleCum, AllowCreatureCum)
    """),
    f"{F}.SetStat": ["Stats.SetStat(PlayerRef, Name, Value)", "Return Value"],
    f"{F}.AdjustPlayerPurity": ["Return Stats.AdjustPurity(PlayerRef, amount)"],
    f"{F}.GetPlayerPurityLevel": ["Return Stats.GetPurityLevel(PlayerRef)"],
    f"{F}.GetPlayerPurityTitle": ["Return Stats.GetPurityTitle(PlayerRef)"],
    f"{F}.GetPlayerSexualityTitle": ["Return Stats.GetSexualityTitle(PlayerRef)"],
    f"{F}.GetPlayerSkillLevel": ["Return Stats.GetSkillLevel(PlayerRef, Skill)"],
    f"{F}.GetPlayerSkillTitle": ["Return Stats.GetSkillTitle(PlayerRef, Skill)"],
    f"{F}.GetPlayerStatLevel": ["Return Stats.GetSkillLevel(PlayerRef, Skill)"],
    f"{F}.IsImpure": ["Return Stats.IsLewd(ActorRef)"],
    f"{F}.SetSexuality": ["SexLabStatistics.SetStatistic(ActorRef, 16, amount as Float)"],
    f"{F}.SetSexualityStraight": ["SexLabStatistics.SetSexuality(ActorRef, 0)"],
    f"{F}.SetSexualityBisexual": ["SexLabStatistics.SetSexuality(ActorRef, 2)"],
    f"{F}.SetSexualityGay": ["SexLabStatistics.SetSexuality(ActorRef, 1)"],
    f"{F}.MakeActorArray": ["Return SexLabUtil.MakeActorArray(Actor1, Actor2, Actor3, Actor4, Actor5)"],
    f"{F}.HookStage": [f"Return {I}.ThreadStage(argString as Int)"],
    f"{F}.HookTime": body("""
        sslThreadController thread = GetController(argString as Int)
        If !thread
            Return 0.0
        EndIf
        Return thread.GetTimeTotal()
    """),
    f"{F}.StripWeapon": body("""
        If !ActorRef
            Return None
        EndIf
        Form held = ActorRef.GetEquippedObject(RightHand as Int)
        If held
            ActorRef.UnequipItem(held, False, True)
        EndIf
        Return held
    """),
    f"{F}.Log": ['Debug.Trace("[SexLab] " + Type + ": " + Log)'],
    f"{F}.GetSex": ["Return SexLabUtil.GetSex(akActor)"],
    f"{F}.TreatAsFuta": ["ActorLib.TreatAsSex(ActorRef, 2)"],
    f"{F}.AddCumFxLayers": body("""
        Int i = 0
        While i < aiLayers
            ActorLib.AddCumFx(akActor, aiType)
            i += 1
        EndWhile
    """),
    f"{F}.HasStoredVoice": ['Return sslVoiceSlots.GetSavedVoice(akActor) != ""'],
    f"{F}.SortActorsByScene": body("""
        SexlabRegistry.SortBySceneA(akPositions, akSubmissives, asSceneID)
        Return akPositions
    """),
    f"{F}.RegisterHook": body(f"""
        If !akHook
            Return False
        EndIf
        {I}.RegisterHook(akHook, True)
        Return True
    """),
    f"{F}.UnregisterHook": body(f"""
        If !akHook
            Return False
        EndIf
        {I}.RegisterHook(akHook, False)
        Return True
    """),
    f"{F}.IsHooked": [f"Return akHook && {I}.RegisteredHooks().Find(akHook) >= 0"],
    f"{F}.StartSceneImpl": body(f"""
        sslThreadModel thread = NewThread()
        If !thread
            Return None
        EndIf
        If !thread.AddActorsA(akPositions, akSubmissive)
            thread.Initialize()
            Return None
        EndIf
        If asScenes && asScenes.Length > 0
            thread.SetScenes(asScenes)
        EndIf
        String[] contexts = StringUtil.Split(asContext, ",")
        Int i = 0
        While i < contexts.Length
            thread.AddContext(sslUtility.Trim(contexts[i]))
            i += 1
        EndWhile
        thread.SetFurnitureStatus(aiFurniture)
        thread.SetHook(asHook)
        Return thread.StartThread()
    """),
    f"{F}.StartSceneA": body(f"""
        sslThreadModel thread = NewThread()
        If !thread || !akPositions
            Return None
        EndIf
        If !thread.AddActorsA(akPositions, akSubmissives)
            thread.Initialize()
            Return None
        EndIf
        thread.SetAnimations({I}.RequestFromTags(akPositions.Length, asTags))
        thread.SetFurnitureStatus(aiFurniture)
        thread.SetHook(asHook)
        Return thread.StartThread()
    """),
    f"{F}.StartScene": body(f"""
        Actor[] subs = {I}.ActorsOfSize(0)
        If akSubmissive
            subs = sslUtility.PushActor(akSubmissive, subs)
        EndIf
        Return StartSceneA(akPositions, asTags, subs, akCenter, aiFurniture, asHook)
    """),
    f"{F}.StartSceneExA": ["Return StartSceneImpl(akPositions, asScenes, asContext, akSubmissives, akCenter, aiFurniture, asHook)"],
    f"{F}.StartSceneEx": body(f"""
        Actor[] subs = {I}.ActorsOfSize(0)
        If akSubmissive
            subs = sslUtility.PushActor(akSubmissive, subs)
        EndIf
        Return StartSceneImpl(akPositions, asScenes, asContext, subs, akCenter, aiFurniture, asHook)
    """),
    f"{F}.StartSceneQuick": ["Return StartScene(SexLabUtil.MakeActorArray(akActor1, akActor2, akActor3, akActor4, akActor5), asTags, akSubmissive, None, 1, asHook)"],
}

INERT = {f"{F}.Setup", f"{F}.LogDisabled"}


def _params(p):
    out = []
    for part in p.split(","):
        part = part.strip()
        if not part:
            continue
        decl, _, default = part.partition("=")
        words = decl.split()
        out.append((words[0].lower(), words[-1], bool(default.strip())))
    return out


def _call(lib, lib_fn, fw_fn):
    fw = _params(fw_fn["params"])
    lp = _params(lib_fn["params"])
    if len(lp) < len(fw) or any(lp[i][0] != fw[i][0] for i in range(len(fw))) or any(not x[2] for x in lp[len(fw):]):
        return None
    if bool(lib_fn["return"]) != bool(fw_fn["return"]):
        return None
    target = lib if lib_fn["global"] else PROP.get(lib)
    if not target:
        return None
    call = f"{target}.{lib_fn['name']}({', '.join(n for _, n, _ in fw)})"
    return [f"Return {call}" if fw_fn["return"] else call]


def finish(contract_path, other, inert):
    contract = json.loads(Path(contract_path).read_text(encoding="utf-8"))
    taken = {k.lower() for k in list(FUNCTIONS) + list(other) + list(inert) + list(INERT)}
    index = {}
    for lib in list(PROP) + ["sslUtility", "SexLabUtil"]:
        for f in contract[lib]["functions"]:
            index.setdefault(f["name"].lower(), []).append((lib, f))
    for f in contract[F]["functions"]:
        key = f"{F}.{f['name']}"
        if key.lower() in taken:
            continue
        if f["name"] in RENAMES:
            lib, name = RENAMES[f["name"]]
            cands = [(lib, g) for g in contract[lib]["functions"] if g["name"].lower() == name.lower()]
        else:
            cands = index.get(f["name"].lower(), [])
        for lib, g in cands:
            body_ = _call(lib, g, f)
            if body_:
                FUNCTIONS[key] = body_
                break
