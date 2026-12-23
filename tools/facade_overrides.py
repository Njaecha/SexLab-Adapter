EXTENDS = {
    "sslThreadModel": "SexLabThread",
}

API = 'Game.GetFormFromFile(0xD62, "SexLab.esm")'
THREAD = "SexLabInterface.ThreadIdOf(Self as Quest)"
ALIAS_THREAD = "SexLabInterface.ThreadIdOf(GetOwningQuest())"

FUNCTIONS = {
    "SexLabUtil.GetVersion": ["Return 16603"],
    "SexLabUtil.GetStringVer": ['Return "1.66d AE"'],
    "SexLabUtil.GetAPI": [f"Return {API} as SexLabFramework"],
    "SexLabUtil.GetConfig": [f"Return {API} as sslSystemConfig"],
    "SexLabUtil.SexLabIsActive": ["Return GetAPI() != None"],
    "SexLabUtil.SexLabIsReady": ["SexLabFramework api = GetAPI()", "Return api != None && api.Enabled"],
    "SexLabFramework.GetVersion": ["Return SexLabUtil.GetVersion()"],
    "SexLabFramework.GetStringVer": ["Return SexLabUtil.GetStringVer()"],
    "SexLabFramework.GetAnimationsByTags": ['Return SexLabInterface.FindAnims(ActorCount, Tags, TagSuppress, RequireAll, "", -1, -1, 0)'],
    "SexLabFramework.GetAnimationsByTag": ['Return SexLabInterface.FindAnims(ActorCount, sslUtility.MakeArgs(",", Tag1, Tag2, Tag3), TagSuppress, RequireAll, "", -1, -1, 0)'],
    "SexLabFramework.StartSex": [
        "Int tid = SexLabInterface.Start(Positions, SexLabInterface.RequestOf(Anims), Victim, AllowBed, Hook, -1, SexLabInterface.ScenesOf(Anims))",
        "If tid >= 0",
        "\t(SexLabInterface.ThreadQuest(tid) as sslThreadModel).FUAnims = Anims",
        "EndIf",
        "Return tid",
    ],
    "SexLabFramework.QuickStart": [
        "Actor[] positions = SexLabInterface.ActorArray(Actor1, Actor2, Actor3, Actor4, Actor5)",
        'sslBaseAnimation[] anims = SexLabInterface.Requested(positions.Length, AnimationTags, "", False)',
        "Int tid = SexLabInterface.Start(positions, SexLabInterface.RequestOf(anims), Victim, True, Hook)",
        "If tid < 0",
        "\tReturn None",
        "EndIf",
        "Return SexLabInterface.ThreadQuest(tid) as sslThreadController",
    ],
    "SexLabFramework.HookActors": ["Return SexLabInterface.ThreadActors(argString as Int)"],
    "SexLabFramework.HookVictim": ["Return SexLabInterface.ThreadVictim(argString as Int)"],
    "SexLabFramework.HookController": ["Return SexLabInterface.ThreadQuest(argString as Int) as sslThreadController"],
    "SexLabFramework.IsActorActive": ["Return SexLabInterface.IsActorActive(ActorRef)"],
    "SexLabFramework.HookAnimation": ["Return SexLabInterface.ThreadAnimation(argString as Int)"],
    "sslThreadModel.IsVictim": ["Return ActorRef && SexLabInterface.ThreadVictim(tid) == ActorRef"],
    "sslThreadModel.ActorAlias": [
        "Int index = SexLabInterface.ThreadActors(tid).Find(ActorRef)",
        "If index < 0 && !SexLabInterface.ThreadRunning(tid)",
        "\tindex = SexLabInterface.BuilderActors(tid).Find(ActorRef)",
        "EndIf",
        "If index < 0 || index > 4",
        "\tReturn None",
        "EndIf",
        "Return (Self as Quest).GetAlias(index + 1) as sslActorAlias",
    ],
    "sslThreadModel.PositionAlias": [
        "If Position < 0 || Position > 4 || Position >= SexLabInterface.ThreadActors(tid).Length",
        "\tReturn None",
        "EndIf",
        "Return (Self as Quest).GetAlias(Position + 1) as sslActorAlias",
    ],
    "sslThreadModel.GetEnjoyment": ["Return OActor.GetExcitement(ActorRef) as Int"],
    "sslThreadController.Get_minimum_aggressor_orgasm_Count": ["Return SexLabInterface.AggressorOrgasms(tid, False)"],
    "sslThreadController.Get_maximum_aggressor_orgasm_Count": ["Return SexLabInterface.AggressorOrgasms(tid, True)"],
    "sslThreadController.Set_minimum_aggressor_orgasm_Count": ["SexLabInterface.SetAggressorOrgasms(tid, False, i)"],
    "sslThreadController.Set_maximum_aggressor_orgasm_Count": ["SexLabInterface.SetAggressorOrgasms(tid, True, i)"],
    "SexLabFramework.GetGender": ["Return SexLabInterface.Gender(ActorRef)"],
    "SexLabFramework.MaleCount": ["Return SexLabInterface.CountGender(Positions, 0)"],
    "SexLabFramework.FemaleCount": ["Return SexLabInterface.CountGender(Positions, 1)"],
    "SexLabFramework.CreatureCount": ["Return SexLabInterface.CountGender(Positions, 2)"],
    "SexLabFramework.GetEnjoyment": ["Return OActor.GetExcitement(ActorRef) as Int"],
    "SexLabFramework.IsVictim": ["Return ActorRef && SexLabInterface.ThreadVictim(tid) == ActorRef"],
    "sslBaseAnimation.GetCum": ["Return SexLabInterface.ProxyCum(RequestID, Position)"],
    "sslBaseAnimation.StageCount": ["Return SexLabInterface.ProxyStageCount(RequestID)"],
    "sslActorAlias.GetGender": ["Return SexLabInterface.Gender(GetActorReference())"],
    "sslActorAlias.IsVictim": [f"Return GetActorReference() && SexLabInterface.ThreadVictim({ALIAS_THREAD}) == GetActorReference()"],
    "sslActorAlias.GetEnjoyment": ["Return OActor.GetExcitement(GetActorReference()) as Int"],
    "sslActorAlias.GetFullEnjoyment": ["Return OActor.GetExcitement(GetActorReference()) as Int"],
    "sslActorAlias.CalculateFullEnjoyment": ["Return OActor.GetExcitement(GetActorReference()) as Int"],
    "sslActorAlias.SLSO_GetEnjoyment": ["Return OActor.GetExcitement(GetActorReference()) as Int"],
    "sslActorAlias.GetFullEnjoymentMod": ["Return OActor.GetExcitement(GetActorReference()) / 100.0"],
    "sslActorAlias.GetOrgasmCount": [f"Return SexLabInterface.OrgasmCount({ALIAS_THREAD}, GetActorReference())"],
    "sslActorAlias.SetOrgasmCount": [f"SexLabInterface.SetOrgasmCount({ALIAS_THREAD}, GetActorReference(), SetOrgasms)"],
    "sslActorAlias.IsCreature": ["Return SexLabInterface.Gender(GetActorReference()) >= 2"],
    "sslActorAlias.IsAggressor": [
        f"Int threadId = {ALIAS_THREAD}",
        "Actor who = GetActorReference()",
        "Return who && SexLabInterface.ThreadIsAggressive(threadId) && SexLabInterface.ThreadVictim(threadId) != who",
    ],
    "sslActorAlias.IsSilent": ["Return False"],
    "sslActorAlias.GetActorName": [
        "Actor who = GetActorReference()",
        "If who",
        "\tReturn who.GetDisplayName()",
        "EndIf",
        'Return ""',
    ],
    "sslActorAlias.Orgasm": [
        "Actor who = GetActorReference()",
        "If who",
        "\tOActor.Climax(who)",
        "EndIf",
    ],
    "SexLabFramework.NewThread": [
        "Int threadId = SexLabInterface.ReserveThread(TimeOut)",
        "If threadId < 0",
        "\tReturn None",
        "EndIf",
        'SexLabInterface.ClearThread(threadId, "Making")',
        "Return SexLabInterface.ThreadQuest(threadId) as sslThreadModel",
    ],
    "sslThreadModel.AddActor": ["Return SexLabInterface.BuilderAddActor(tid, ActorRef, IsVictim)"],
    "sslThreadModel.AddActors": [
        "If !ActorList || ActorList.Length < 1 || ActorList.Find(None) != -1",
        "\tReturn False",
        "EndIf",
        "Int threadId = tid",
        "Int i = 0",
        "While i < ActorList.Length",
        "\tIf SexLabInterface.BuilderAddActor(threadId, ActorList[i], ActorList[i] == VictimActor) < 0",
        "\t\tReturn False",
        "\tEndIf",
        "\ti += 1",
        "EndWhile",
        "Return True",
    ],
    "sslThreadModel.SetAnimations": [
        "If !AnimationList",
        "\tReturn",
        "EndIf",
        "FUAnims = AnimationList",
        "If !FUForced",
        "\tSexLabInterface.BuilderSetRequest(tid, SexLabInterface.RequestOf(AnimationList), False)",
        '\tSexLabInterface.ThreadSetVar(tid, "scenes", SexLabInterface.ScenesOf(AnimationList))',
        "EndIf",
    ],
    "sslThreadModel.SetForcedAnimations": [
        "If !AnimationList",
        "\tReturn",
        "EndIf",
        "FUForced = AnimationList",
        "SexLabInterface.BuilderSetRequest(tid, SexLabInterface.RequestOf(AnimationList), False)",
        'SexLabInterface.ThreadSetVar(tid, "scenes", SexLabInterface.ScenesOf(AnimationList))',
    ],
    "sslThreadModel.AddAnimation": [
        "If AddAnimation",
        "\tFUAnims = sslUtility.PushAnimation(AddAnimation, FUAnims)",
        "\tSexLabInterface.BuilderSetRequest(tid, AddAnimation.RequestID, !ForceTo)",
        '\tSexLabInterface.ThreadSetVar(tid, "scenes", SexLabInterface.CsvAdd(SexLabInterface.ThreadGetVar(tid, "scenes"), SexLabInterface.ProxyScene(AddAnimation.RequestID)))',
        "EndIf",
    ],
    "sslThreadModel.SetHook": ["SexLabInterface.BuilderAddHooks(tid, AddHooks)"],
    "sslThreadModel.DisableBedUse": ["SexLabInterface.BuilderSetAllowBed(tid, !disabling)"],
    "sslThreadModel.SetBedding": ["SexLabInterface.BuilderSetAllowBed(tid, flag >= 0)"],
    "sslThreadModel.Initialize": [
        "SexLabInterface.BuilderReset(tid)",
        "If !SexLabInterface.ThreadRunning(tid)",
        "\tFUAnims = SexLabInterface.NoAnims()",
        "\tFUForced = SexLabInterface.NoAnims()",
        "EndIf",
        "Int i = 1",
        "While i <= 5",
        "\tsslActorAlias slot = (Self as Quest).GetAlias(i) as sslActorAlias",
        "\tIf slot",
        "\t\tslot.Initialize()",
        "\tEndIf",
        "\ti += 1",
        "EndWhile",
    ],
    "sslThreadController.Initialize": ["Parent.Initialize()"],
    "sslThreadModel.StartThread": [
        "Int threadId = tid",
        'Int started = SexLabInterface.Start(SexLabInterface.BuilderActors(threadId), SexLabInterface.BuilderRequest(threadId), SexLabInterface.BuilderVictim(threadId), SexLabInterface.BuilderAllowBed(threadId), SexLabInterface.BuilderHooks(threadId), threadId, SexLabInterface.ThreadGetVar(threadId, "scenes"))',
        "If started < 0",
        '\tSexLabInterface.ClearThread(threadId, "Unlocked")',
        "\tReturn None",
        "EndIf",
        "Return (Self as Quest) as sslThreadController",
    ],
    "SexLabFramework.GetController": ["Return SexLabInterface.ThreadQuest(tid) as sslThreadController"],
    "SexLabFramework.FindActorController": ["Return SexLabInterface.ThreadOfActor(ActorRef)"],
    "SexLabFramework.FindPlayerController": ["Return SexLabInterface.ThreadOfActor(Game.GetPlayer())"],
    "SexLabFramework.GetActorController": ["Return SexLabInterface.Controller(SexLabInterface.ThreadOfActor(ActorRef))"],
    "SexLabFramework.GetPlayerController": ["Return SexLabInterface.Controller(SexLabInterface.ThreadOfActor(Game.GetPlayer()))"],
    "sslThreadSlots.GetController": ["Return SexLabInterface.ThreadQuest(tid) as sslThreadController"],
    "sslThreadSlots.FindActorController": ["Return SexLabInterface.ThreadOfActor(ActorRef)"],
    "sslThreadSlots.GetActorController": ["Return SexLabInterface.Controller(SexLabInterface.ThreadOfActor(ActorRef))"],
    "SexLabFramework.FindAvailableActor": ['Return SexLabInterface.FindOne(CenterRef, Radius, FindGender, IgnoreRef1, IgnoreRef2, IgnoreRef3, IgnoreRef4, "", None, True, 0, True)'],
    "SexLabFramework.FindAvailableActorByFaction": ['Return SexLabInterface.FindOne(CenterRef, Radius, FindGender, IgnoreRef1, IgnoreRef2, IgnoreRef3, IgnoreRef4, "", FactionRef, HasFaction, 0, True)'],
    "SexLabFramework.FindAvailableActorWornForm": ['Return SexLabInterface.FindOne(CenterRef, Radius, FindGender, IgnoreRef1, IgnoreRef2, IgnoreRef3, IgnoreRef4, "", None, True, slotMask, HasWornForm)'],
    "SexLabFramework.FindAvailableCreature": ["Return SexLabInterface.FindOne(CenterRef, Radius, FindGender, IgnoreRef1, IgnoreRef2, IgnoreRef3, IgnoreRef4, RaceKey, None, True, 0, True)"],
    "SexLabFramework.FindAvailableCreatureByFaction": ["Return SexLabInterface.FindOne(CenterRef, Radius, FindGender, IgnoreRef1, IgnoreRef2, IgnoreRef3, IgnoreRef4, RaceKey, FactionRef, HasFaction, 0, True)"],
    "SexLabFramework.FindAvailableCreatureWornForm": ["Return SexLabInterface.FindOne(CenterRef, Radius, FindGender, IgnoreRef1, IgnoreRef2, IgnoreRef3, IgnoreRef4, RaceKey, None, True, slotMask, HasWornForm)"],
    "sslThreadLibrary.FindAvailableActor": ["Return SexLabInterface.FindOne(CenterRef, Radius, FindGender, IgnoreRef1, IgnoreRef2, IgnoreRef3, IgnoreRef4, RaceKey, None, True, 0, True)"],
    "sslThreadLibrary.FindAvailableActorInFaction": ["Return SexLabInterface.FindOne(CenterRef, Radius, FindGender, IgnoreRef1, IgnoreRef2, IgnoreRef3, IgnoreRef4, RaceKey, FactionRef, HasFaction, 0, True)"],
    "sslThreadLibrary.FindAvailableActorWornForm": ["Return SexLabInterface.FindOne(CenterRef, Radius, FindGender, IgnoreRef1, IgnoreRef2, IgnoreRef3, IgnoreRef4, RaceKey, None, True, slotMask, HasWornForm)"],
    "sslThreadLibrary.FindAvailableActors": ["Return SexLabInterface.FindActors(CenterRef, Radius, FindGender, SexLabInterface.ActorArray(IgnoreRef1, IgnoreRef2, IgnoreRef3, IgnoreRef4, None), RaceKey, None, True, 0, True)"],
    "sslCreatureAnimationSlots.GetRaceKey": ["Return SexLabInterface.RaceKey(RaceRef)"],
    "sslCreatureAnimationSlots.GetAllRaceKeys": ["Return SexLabInterface.RaceKeyArray(RaceRef)"],
    "sslCreatureAnimationSlots.HasRaceType": ['Return SexLabInterface.RaceKey(RaceRef) != ""'],
    "sslCreatureAnimationSlots.HasCreatureType": ['Return ActorRef && SexLabInterface.RaceKey(ActorRef.GetLeveledActorBase().GetRace()) != ""'],
    "sslThreadController.AdvanceStage": ["SexLabInterface.AdvanceScene(tid, backwards)"],
    "sslThreadModel.HasActor": ["Return ActorRef && SexLabInterface.ThreadActors(tid).Find(ActorRef) >= 0"],
    "SexLabThread.HasActor": [f"Return akActor && SexLabInterface.ThreadActors({THREAD}).Find(akActor) >= 0"],
    "sslThreadModel.HasTag": ['Return SexLabInterface.ThreadHasTag(tid, Tag) || SexLabInterface.CsvHas(SexLabInterface.ThreadGetVar(tid, "xtags"), Tag)'],
    "sslThreadModel.GetTags": ["Return SexLabInterface.ThreadTags(tid)"],
    "sslThreadModel.CheckTags": ["Return SexLabInterface.CheckTagList(SexLabInterface.ThreadTags(tid), CheckTags, RequireAll, Suppress)"],
    "SexLabThread.IsConsent": [f"Return !SexLabInterface.ThreadIsAggressive({THREAD})"],
    "SexLabThread.HasContext": [f"Return SexLabInterface.ThreadHasContext({THREAD}, asTag)"],
    "SexLabThread.GetPositions": [f"Return SexLabInterface.ThreadActors({THREAD})"],
    "SexLabThread.GetSubmissives": [f"Return SexLabInterface.ThreadVictims({THREAD})"],
    "SexLabThread.GetActiveScene": [f"Return SexLabInterface.ThreadScene({THREAD})"],
    "SexLabThread.HasSceneTag": [f"Return SexLabInterface.ThreadHasTag({THREAD}, asTag)"],
    "sslBaseObject.GetTags": [
        "sslBaseAnimation anim = Self as sslBaseAnimation",
        "If anim",
        "\tReturn sslUtility.MergeStringArray(FUTags, SexLabInterface.ProxyTags(anim.RequestID))",
        "EndIf",
        "Return FUTags",
    ],
    "sslBaseObject.HasTag": [
        "If FUTags && FUTags.Find(Tag) >= 0",
        "\tReturn True",
        "EndIf",
        "sslBaseAnimation anim = Self as sslBaseAnimation",
        "Return anim && SexLabInterface.ProxyHasTag(anim.RequestID, Tag)",
    ],
    "sslBaseObject.CheckTags": [
        "Return SexLabInterface.CheckTagList(GetTags(), CheckTags, RequireAll, Suppress)",
    ],
    "sslThreadModel.SendThreadEvent": [
        "Int threadId = SexLabInterface.ThreadIdOf(Self as Quest)",
        'If sslSystemConfig.GetSettingBool("debug")',
        '\tDebug.Trace("[SexLabAdapter] Thread " + threadId + " sent " + HookEvent + " hooks=" + SexLabInterface.JoinStrings(SexLabInterface.ThreadHooks(threadId)))',
        "EndIf",
        "SetupThreadEvent(HookEvent)",
        "String[] hooks = SexLabInterface.ThreadHooks(threadId)",
        "Int i = hooks.Length",
        "While i > 0",
        "\ti -= 1",
        '\tSetupThreadEvent(HookEvent + "_" + hooks[i])',
        "EndWhile",
        "If SexLabInterface.ThreadHasPlayer(threadId)",
        '\tSendModEvent("Player" + HookEvent, threadId as String)',
        "EndIf",
    ],
    "sslThreadModel.SetupThreadEvent": [
        "Int threadId = SexLabInterface.ThreadIdOf(Self as Quest)",
        'Int eid = ModEvent.Create("Hook" + HookEvent)',
        "If eid",
        "\tModEvent.PushInt(eid, threadId)",
        "\tModEvent.PushBool(eid, SexLabInterface.ThreadHasPlayer(threadId))",
        "\tModEvent.Send(eid)",
        "EndIf",
        "SendModEvent(HookEvent, threadId as String)",
    ],
}

LIBRARIES = {
    "Config": "sslSystemConfig",
    "ActorLib": "sslActorLibrary",
    "ThreadLib": "sslThreadLibrary",
    "Stats": "sslActorStats",
    "ThreadSlots": "sslThreadSlots",
    "AnimSlots": "sslAnimationSlots",
    "VoiceSlots": "sslVoiceSlots",
    "ExpressionSlots": "sslExpressionSlots",
    "Factory": "sslObjectFactory",
}

PROPERTIES = {
    "SexLabFramework.Enabled": ["Return True"],
    "SexLabFramework.AnimatingFaction": ['Return Game.GetFormFromFile(0x00E50F, "SexLab.esm") as Faction'],
    "SexLabFramework.PlayerRef": ["Return Game.GetPlayer()"],
    "SexLabFramework.CreatureSlots": ['Return Game.GetFormFromFile(0x0664FB, "SexLab.esm") as sslCreatureAnimationSlots'],
    "sslSystemLibrary.CreatureSlots": ['Return Game.GetFormFromFile(0x0664FB, "SexLab.esm") as sslCreatureAnimationSlots'],
}
for prop, script in LIBRARIES.items():
    PROPERTIES[f"SexLabFramework.{prop}"] = [f"Return (Self as Quest) as {script}"]
    if prop != "Factory":
        PROPERTIES[f"sslSystemLibrary.{prop}"] = [f"Return {API} as {script}"]

PROPERTIES.update({
    "sslThreadModel.tid": [f"Return {THREAD}"],
    "sslActorAlias.ActorRef": ["Return GetActorReference()"],
    "sslActorAlias.Position": [f"Return SexLabInterface.ThreadActors({ALIAS_THREAD}).Find(GetActorReference())"],
    "sslThreadModel.Stage": ["Return SexLabInterface.ThreadStage(tid)"],
    "sslThreadModel.IsLocked": ["Return SexLabInterface.ThreadBusy(tid)"],
    "sslBaseAnimation.StageCount": ["Return SexLabInterface.ProxyStageCount(RequestID)"],
    "sslThreadModel.Positions": ["Return SexLabInterface.ThreadActors(tid)"],
    "sslThreadModel.ActorCount": ["Return SexLabInterface.ThreadActors(tid).Length"],
    "sslThreadModel.HasPlayer": ["Return SexLabInterface.ThreadHasPlayer(tid)"],
    "sslThreadModel.Victims": ["Return SexLabInterface.ThreadVictims(tid)"],
    "sslThreadModel.IsAggressive": ["Return SexLabInterface.ThreadIsAggressive(tid)"],
    "sslThreadModel.Animation": ["Return SexLabInterface.ThreadAnimation(tid)"],
    "sslThreadModel.Animations": ["Return SexLabInterface.ThreadAnimations(tid)"],
    "sslThreadModel.StartingAnimation": ["Return SexLabInterface.ThreadAnimation(tid)"],
    "sslBaseObject.Name": [
        'If FUName != ""',
        "\tReturn FUName",
        "EndIf",
        "sslBaseAnimation anim = Self as sslBaseAnimation",
        "If anim",
        "\tReturn SexLabInterface.ProxyName(anim.RequestID)",
        "EndIf",
        'Return ""',
    ],
})

SETTERS = {
    "sslBaseObject.Name": [
        "sslBaseAnimation anim = Self as sslBaseAnimation",
        "If anim && SexLabInterface.AnimIsRegistered(anim.RequestID)",
        "\tSexLabInterface.AnimSetName(anim.RequestID, aValue)",
        "Else",
        "\tFUName = aValue",
        "EndIf",
    ],
}

EXTRA = {
    "sslBaseObject": [
        "String Property FUName Auto Hidden",
        "String[] Property FUTags Auto Hidden",
        "",
    ],
    "sslBaseAnimation": [
        "Int Property RequestID Auto Hidden",
        "",
    ],
}

import api_helpers
import api_threads
import api_framework
import api_actors
import api_registry
import api_stats
import api_media

api_threads.finish(__import__("pathlib").Path(__file__).resolve().parent.parent / "contract" / "sexlab.json", FUNCTIONS)

api_framework.finish(__import__("pathlib").Path(__file__).resolve().parent.parent / "contract" / "sexlab.json", FUNCTIONS, set())

INERT = set()
for _area in (api_helpers, api_threads, api_framework, api_actors, api_registry, api_stats, api_media):
    _clash = {k.lower() for k in _area.FUNCTIONS} & {k.lower() for k in FUNCTIONS}
    if _clash:
        raise SystemExit(f"override defined twice: {sorted(_clash)}")
    FUNCTIONS.update(_area.FUNCTIONS)
    INERT |= _area.INERT
    PROPERTIES.update(getattr(_area, "PROPERTIES", {}))
    for _script, _lines in getattr(_area, "EXTRA", {}).items():
        EXTRA[_script] = EXTRA.get(_script, []) + _lines
