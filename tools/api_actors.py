from api_helpers import body

L = "sslActorLibrary"
A = "sslActorAlias"
SYS = "sslSystemLibrary"
I = "SexLabInterface"
TH = "(GetOwningQuest() as sslThreadModel)"
ACT = "GetActorReference()"


def count_gender(wanted):
    return [f"Return {I}.CountGender(Positions, {wanted})"]


def count_sex(sexes):
    cond = " || ".join(f"s == {x}" for x in sexes)
    return body(f"""
        Int count = 0
        Int i = 0
        While akPositions && i < akPositions.Length
            Int s = {I}.ActorSex(akPositions[i])
            If {cond}
                count += 1
            EndIf
            i += 1
        EndWhile
        Return count
    """)


FUNCTIONS = {
    f"{L}.ApplyCum": body("""
        AddCum(ActorRef, CumID == 1 || CumID == 4 || CumID == 5 || CumID == 7, CumID == 2 || CumID == 4 || CumID == 6 || CumID == 7, CumID == 3 || CumID == 5 || CumID == 6 || CumID == 7)
    """),
    f"{L}.AddCum": body(f"""
        If !ActorRef
            Return
        EndIf
        If Vaginal
            {I}.SetFormValue(ActorRef, "cum.v", (({I}.GetFormValue(ActorRef, "cum.v") as Int) + 1) as String)
        EndIf
        If Oral
            {I}.SetFormValue(ActorRef, "cum.o", (({I}.GetFormValue(ActorRef, "cum.o") as Int) + 1) as String)
        EndIf
        If Anal
            {I}.SetFormValue(ActorRef, "cum.a", (({I}.GetFormValue(ActorRef, "cum.a") as Int) + 1) as String)
        EndIf
        {I}.SetFormValue(ActorRef, "cum.t", Utility.GetCurrentGameTime() as String)
    """),
    f"{L}.legacy_AddCum": ["AddCum(ActorRef, Vaginal, Oral, Anal)"],
    f"{L}.ClearCum": [f'{I}.ClearFormValues(ActorRef, "cum.")'],
    f"{L}.CountCum": body(f"""
        If !ActorRef
            Return 0
        EndIf
        Int total = 0
        If Vaginal
            total += {I}.GetFormValue(ActorRef, "cum.v") as Int
        EndIf
        If Oral
            total += {I}.GetFormValue(ActorRef, "cum.o") as Int
        EndIf
        If Anal
            total += {I}.GetFormValue(ActorRef, "cum.a") as Int
        EndIf
        Return total
    """),
    f"{L}.AddCumFx": ["AddCum(akActor, aiType == FX_VAGINAL || aiType == FX_ALL, aiType == FX_ORAL || aiType == FX_ALL, aiType == FX_ANAL || aiType == FX_ALL)"],
    f"{L}.RemoveCumFx": body(f"""
        If aiType == FX_ALL || aiType < 0
            ClearCum(akTarget)
        ElseIf aiType == FX_VAGINAL
            {I}.SetFormValue(akTarget, "cum.v", "")
        ElseIf aiType == FX_ORAL
            {I}.SetFormValue(akTarget, "cum.o", "")
        ElseIf aiType == FX_ANAL
            {I}.SetFormValue(akTarget, "cum.a", "")
        EndIf
    """),
    f"{L}.CountCumFx": ["Return CountCum(akActor, aiType == FX_VAGINAL || aiType == FX_ALL || aiType < 0, aiType == FX_ORAL || aiType == FX_ALL || aiType < 0, aiType == FX_ANAL || aiType == FX_ALL || aiType < 0)"],
    f"{L}.StripActor": [f"Return {I}.StripMask(ActorRef, -1, True, True)"],
    f"{L}.StripActorImpl": [f"Return {I}.StripMask(akActor, aiSlots, abStripWeapons, True)"],
    f"{L}.UnequipSlots": [f"Return {I}.StripMask(akActor, aiSlots, False, False)"],
    f"{L}.StripSlots": body(f"""
        If !ActorRef || !Strip
            Return None
        EndIf
        Int mask = 0
        Int i = 0
        While i < Strip.Length && i < 32
            If Strip[i]
                mask = Math.LogicalOr(mask, Math.LeftShift(1, i))
            EndIf
            i += 1
        EndWhile
        Return {I}.StripMask(ActorRef, mask, Strip.Length > 32 && Strip[32], True)
    """),
    f"{L}.StripSlot": body("""
        If !ActorRef
            Return None
        EndIf
        Form item = ActorRef.GetWornForm(SlotMask)
        If item && IsStrippable(item)
            ActorRef.UnequipItem(item, False, True)
            Return item
        EndIf
        Return None
    """),
    f"{L}.UnstripActor": body("""
        Int i = 0
        While ActorRef && Stripped && i < Stripped.Length
            If Stripped[i] && ActorRef.GetItemCount(Stripped[i]) > 0
                ActorRef.EquipItem(Stripped[i], False, True)
            EndIf
            i += 1
        EndWhile
    """),
    f"{L}.MakeNoStrip": [f"{I}.SetStripFlag(ItemRef, -1)"],
    f"{L}.MakeAlwaysStrip": [f"{I}.SetStripFlag(ItemRef, 1)"],
    f"{L}.ClearStripOverride": [f"{I}.SetStripFlag(ItemRef, 0)"],
    f"{L}.ResetStripOverrides": [f"{I}.ClearStripFlags()"],
    f"{L}.IsNoStrip": [f"Return {I}.GetStripFlag(ItemRef) < 0"],
    f"{L}.IsAlwaysStrip": [f"Return {I}.GetStripFlag(ItemRef) > 0"],
    f"{L}.IsStrippable": [f"Return ItemRef && {I}.GetStripFlag(ItemRef) >= 0 && (ItemRef as Armor || ItemRef as Weapon || ItemRef as Ammo || ItemRef as Light)"],
    f"{L}.ContinueStrip": body(f"""
        Int flag = {I}.GetStripFlag(ItemRef)
        If flag < 0
            Return False
        ElseIf flag > 0
            Return True
        EndIf
        Return DoStrip
    """),
    f"{L}.WriteStrip": body(f"""
        If abNeverStrip
            {I}.SetStripFlag(akExcludeForm, -1)
        Else
            {I}.SetStripFlag(akExcludeForm, 1)
        EndIf
    """),
    f"{L}.EraseStrip": [f"{I}.SetStripFlag(akExcludeForm, 0)"],
    f"{L}.EraseStripAll": [f"{I}.ClearStripFlags()"],
    f"{L}.CheckStrip": [f"Return {I}.GetStripFlag(akCheckForm)"],
    f"{L}.ValidateActor": [f"Return {I}.ValidateActor(ActorRef)"],
    f"{L}.ValidateActorImpl": [f"Return {I}.ValidateActor(akActor)"],
    f"{L}.CanAnimate": body(f"""
        Int code = {I}.ValidateActor(ActorRef)
        Return code != -1 && code != -2 && code != -18
    """),
    f"{L}.IsValidActor": [f"Return {I}.ValidateActor(ActorRef) == 1"],
    f"{L}.ForbidActor": body("""
        Faction forbidden = Game.GetFormFromFile(0x049068, "SexLab.esm") as Faction
        If ActorRef && forbidden
            ActorRef.AddToFaction(forbidden)
        EndIf
    """),
    f"{L}.AllowActor": body("""
        Faction forbidden = Game.GetFormFromFile(0x049068, "SexLab.esm") as Faction
        If ActorRef && forbidden
            ActorRef.RemoveFromFaction(forbidden)
        EndIf
    """),
    f"{L}.IsForbidden": body("""
        Faction forbidden = Game.GetFormFromFile(0x049068, "SexLab.esm") as Faction
        Return ActorRef && forbidden && ActorRef.IsInFaction(forbidden)
    """),
    f"{L}.TreatAsMale": [f"{I}.ForceSex(ActorRef, 0)"],
    f"{L}.TreatAsFemale": [f"{I}.ForceSex(ActorRef, 1)"],
    f"{L}.TreatAsGender": [f"{I}.ForceSex(ActorRef, AsFemale as Int)"],
    f"{L}.ClearForcedGender": [f"{I}.ForceSex(ActorRef, -1)"],
    f"{L}.TreatAsSex": [f"{I}.ForceSex(akActor, aiSexTag)"],
    f"{L}.ClearForcedSex": [f"{I}.ForceSex(akActor, -1)"],
    f"{L}.GetTrans": body(f"""
        If {I}.GetForcedSex(ActorRef) < 0
            Return -1
        EndIf
        Return {I}.Gender(ActorRef)
    """),
    f"{L}.GetTransAll": body("""
        Int n = 0
        If Positions
            n = Positions.Length
        EndIf
        Int[] out = Utility.CreateIntArray(n)
        Int i = 0
        While i < n
            out[i] = GetTrans(Positions[i])
            i += 1
        EndWhile
        Return out
    """),
    f"{L}.TransCount": body("""
        Int[] out = Utility.CreateIntArray(3)
        Int i = 0
        While Positions && i < Positions.Length
            Int t = GetTrans(Positions[i])
            If t == 0
                out[0] = out[0] + 1
            ElseIf t == 1
                out[1] = out[1] + 1
            ElseIf t >= 2
                out[2] = out[2] + 1
            EndIf
            i += 1
        EndWhile
        Return out
    """),
    f"{L}.GetGender": [f"Return {I}.Gender(ActorRef)"],
    f"{L}.GetGendersAll": body(f"""
        Int n = 0
        If Positions
            n = Positions.Length
        EndIf
        Int[] out = Utility.CreateIntArray(n)
        Int i = 0
        While i < n
            out[i] = {I}.Gender(Positions[i])
            i += 1
        EndWhile
        Return out
    """),
    f"{L}.GenderCount": body(f"""
        Int[] out = Utility.CreateIntArray(4)
        Int i = 0
        While Positions && i < Positions.Length
            Int g = {I}.Gender(Positions[i])
            If g >= 0 && g < 4
                out[g] = out[g] + 1
            EndIf
            i += 1
        EndWhile
        Return out
    """),
    f"{L}.IsCreature": [f"Return {I}.Gender(ActorRef) >= 2"],
    f"{L}.MaleCount": count_gender(0),
    f"{L}.FemaleCount": count_gender(1),
    f"{L}.CreatureCount": count_gender(2),
    f"{L}.CreatureMaleCount": body(f"""
        Int count = 0
        Int i = 0
        While Positions && i < Positions.Length
            If {I}.Gender(Positions[i]) == 2
                count += 1
            EndIf
            i += 1
        EndWhile
        Return count
    """),
    f"{L}.CreatureFemaleCount": body(f"""
        Int count = 0
        Int i = 0
        While Positions && i < Positions.Length
            If {I}.Gender(Positions[i]) == 3
                count += 1
            EndIf
            i += 1
        EndWhile
        Return count
    """),
    f"{L}.MakeGenderTag": ["Return SexLabUtil.MakeGenderTag(Positions)"],
    f"{L}.GetGenderTag": ["Return SexLabUtil.GetGenderTag(Females, Males, Creatures)"],
    f"{L}.GetSexAll": body(f"""
        Int n = 0
        If akPositions
            n = akPositions.Length
        EndIf
        Int[] out = Utility.CreateIntArray(n)
        Int i = 0
        While i < n
            out[i] = {I}.ActorSex(akPositions[i])
            i += 1
        EndWhile
        Return out
    """),
    f"{L}.CountSexAll": body(f"""
        Int[] out = Utility.CreateIntArray(5)
        Int i = 0
        While akPositions && i < akPositions.Length
            Int s = {I}.ActorSex(akPositions[i])
            If s >= 0 && s < 5
                out[s] = out[s] + 1
            EndIf
            i += 1
        EndWhile
        Return out
    """),
    f"{L}.CountMale": count_sex([0]),
    f"{L}.CountFemale": count_sex([1]),
    f"{L}.CountFuta": count_sex([2]),
    f"{L}.CountCreatures": count_sex([3, 4]),
    f"{L}.CountCrtMale": count_sex([3]),
    f"{L}.CountCrtFemale": count_sex([4]),
    f"{L}.PickRandomFxSet": ['Return ""'],
    f"{L}.GetFxSetCount": ["Return 0"],
    f"{L}.TypeToString": body("""
        If aiType == FX_VAGINAL
            Return "Vaginal"
        ElseIf aiType == FX_ORAL
            Return "Oral"
        ElseIf aiType == FX_ANAL
            Return "Anal"
        EndIf
        Return ""
    """),
    f"{L}.HasVehicle": ["Return akActor && akActor.IsOnMount()"],

    f"{SYS}.Log": ['Debug.Trace("[SexLab] " + Type + ": " + msg)'],

    f"{A}.SetActor": body("""
        If !ProspectRef
            Return False
        EndIf
        ForceRefTo(ProspectRef)
        Return True
    """),
    f"{A}.ClearAlias": body("""
        Clear()
        Initialize()
    """),
    f"{A}.Initialize": body("""
        FUVoice = None
        FUExpression = None
        FUSilent = False
    """),
    f"{A}.GetActorKey": body(f"""
        Actor who = {ACT}
        If !who
            Return ""
        EndIf
        Return "FU" + who.GetFormID()
    """),
    f"{A}.SetVictim": [f"{TH}.SetVictim({ACT}, Victimize)"],
    f"{A}.AdjustEnjoyment": [f"{TH}.AdjustEnjoyment({ACT}, AdjustBy)"],
    f"{A}.SetEnjoyment": [f"{TH}.SetEnjoyment({ACT}, aiSet)"],
    f"{A}.BonusEnjoyment": body(f"""
        Actor who = Ref
        If !who
            who = {ACT}
        EndIf
        If who && fixedvalue != 0
            OActor.ModifyExcitement(who, fixedvalue as Float)
        EndIf
    """),
    f"{A}.CalcReaction": body(f"""
        Actor who = {ACT}
        If !who
            Return 0
        EndIf
        Return OActor.GetExcitement(who) as Int
    """),
    f"{A}.GetPain": ["Return 0"],
    f"{A}.ApplyCum": body(f"""
        sslThreadModel thread = {TH}
        Actor who = {ACT}
        If who && thread
            SexLabUtil.GetAPI().ActorLib.AddCum(who, thread.HasTag("Vaginal"), thread.HasTag("Oral"), thread.HasTag("Anal"))
        EndIf
    """),
    f"{A}.DisableOrgasm": [f"{TH}.DisableOrgasm({ACT}, bNoOrgasm)"],
    f"{A}.IsOrgasmAllowed": [f"Return {TH}.IsOrgasmAllowed({ACT})"],
    f"{A}.NeedsOrgasm": [f"Return {TH}.NeedsOrgasm({ACT})"],
    f"{A}.DoOrgasm": body(f"""
        Actor who = {ACT}
        If who
            OActor.Climax(who, Forced)
        EndIf
    """),
    f"{A}.SetVoice": body(f"""
        FUVoice = ToVoice
        FUSilent = ForceSilence
        Actor who = {ACT}
        If who && ForceSilence
            OActor.Mute(who)
        EndIf
    """),
    f"{A}.GetVoice": ["Return FUVoice"],
    f"{A}.SetExpression": ["FUExpression = ToExpression"],
    f"{A}.GetExpression": ["Return FUExpression"],
    f"{A}.IsUsingStrapon": [f"Return {TH}.IsUsingStrapon({ACT})"],
    f"{A}.EquipStrapon": [f"{TH}.EquipStrapon({ACT})"],
    f"{A}.UnequipStrapon": [f"{TH}.UnequipStrapon({ACT})"],
    f"{A}.RemoveStrapon": [f"{TH}.UnequipStrapon({ACT})"],
    f"{A}.SetStrapon": [f"{TH}.SetStrapon({ACT}, ToStrapon)"],
    f"{A}.SetStraponAnimationImpl": [f"{TH}.SetStrapon({ACT}, akNewStrapon)"],
    f"{A}.GetStrapon": [f"Return {TH}.GetStrapon({ACT})"],
    f"{A}.PregnancyRisk": [f"Return {TH}.PregnancyRisk({ACT}, False, False)"],
    f"{A}.OverrideStrip": [f"{TH}.SetStrip({ACT}, SetStrip)"],
    f"{A}.ContinueStrip": ["Return SexLabUtil.GetAPI().ActorLib.ContinueStrip(ItemRef, DoStrip)"],
    f"{A}.Strip": [f"SexLabUtil.GetAPI().ActorLib.StripActor({ACT})"],
    f"{A}.UnStrip": body(f"""
        Actor who = {ACT}
        If who
            OActor.Redress(who)
        EndIf
    """),
    f"{A}.Redress": body(f"""
        Actor who = {ACT}
        If who
            OActor.Redress(who)
        EndIf
    """),
    f"{A}.TrackedEvent": [f"{I}.SendTrackedEvent({ACT}, EventName, {I}.ThreadIdOf(GetOwningQuest()))"],
    f"{A}.Log": ['Debug.Trace("[SexLab] Alias " + GetID() + " " + src + ": " + msg)'],
    f"{A}.Error": ['Debug.Trace("[SexLab] Alias " + GetID() + " ERROR " + src + ": " + msg)'],
    f"{A}.IsInPosition": ["Return CheckActor && CheckMarker && CheckActor.GetDistance(CheckMarker) <= maxdistance"],
    f"{A}.IntIfElse": body("""
        If check
            Return isTrue
        EndIf
        Return isFalse
    """),
    f"{A}.GetSex": [f"Return {I}.ActorSex({ACT})"],
    f"{A}.GetRaceID": [f"Return SexlabRegistry.GetRaceID({ACT})"],
    f"{A}.GetIsDead": body(f"""
        Actor who = {ACT}
        Return who && who.IsDead()
    """),
    f"{A}.ModEnjoymentMult": body(f"""
        Actor who = {ACT}
        If !who
            Return
        EndIf
        If bAdjust
            OActor.SetExcitementMultiplier(who, OActor.GetExcitementMultiplier(who) + afSet)
        Else
            OActor.SetExcitementMultiplier(who, afSet)
        EndIf
    """),
    f"{A}.GetInteractionFlags": [f"Return {TH}.GetInteractionFlags({ACT})"],
    f"{A}.ShouldMouthOpen": body(f"""
        Bool[] flags = {I}.InterFlags({I}.ThreadIdOf(GetOwningQuest()), {ACT})
        Return flags[0] || flags[15] || flags[17] || flags[19]
    """),
    f"{A}.IsAnalPenetrated": [f"Return {I}.InterHas({I}.ThreadIdOf(GetOwningQuest()), {ACT}, 26, None)"],
    f"{A}.IsGenitalInteraction": body(f"""
        Bool[] flags = {I}.InterFlags({I}.ThreadIdOf(GetOwningQuest()), {ACT})
        Return flags[7] || flags[8] || flags[9] || flags[10] || flags[11] || flags[12] || flags[17] || flags[18] || flags[23] || flags[24] || flags[25] || flags[26]
    """),
    f"{A}.SetStripping": [f"{TH}.SetCustomStrip({ACT}, aiSlots, abStripWeapons, abApplyNow)"],
    f"{A}.DeleteCustomStripping": [f"{TH}.ResetCustomStrip({ACT})"],
    f"{A}.DisableStripAnimation": [f"{TH}.SetIsUndressAnimationAllowed({ACT}, !abDisable)"],
    f"{A}.SetAllowRedress": [f"{TH}.SetIsRedressAllowed({ACT}, abAllowRedress)"],
    f"{A}.GetActorVoice": [f"Return {TH}.GetActorVoice({ACT})"],
    f"{A}.SetActorVoiceImpl": [f"{TH}.SetActorVoice({ACT}, asNewVoice, FUSilent)"],
    f"{A}.SetActorVoice": [f"{TH}.SetActorVoice({ACT}, asNewVoice, abForceSilent)"],
    f"{A}.GetActorExpression": [f"Return {TH}.GetActorExpression({ACT})"],
    f"{A}.SetActorExpressionImpl": [f"{TH}.SetActorExpression({ACT}, asExpression)"],
    f"{A}.SetActorExpression": [f"{TH}.SetActorExpression({ACT}, asExpression)"],
    f"{A}.InitiateUndressing": ["Return False"],
    f"{A}.WaitForOrgasm": ["Return False"],
    f"{A}.EnjFindConSubStatusMult": ["Return 1.0"],
    f"{A}.GetStripSettings": ["Return Utility.CreateIntArray(0)"],
}

INERT = {
    f"{L}.{n}" for n in ("Setup", "BeginOverlay", "ApplyOverlay", "RemovePartOverlay", "GetEmptySlot", "GetAreas", "GetNumSlots")
} | {
    f"{SYS}.{n}" for n in ("LoadLibs", "Setup")
} | {
    f"{A}.{n}" for n in (
        "LoadShares", "SendAnimation", "GetPositionInfo", "SyncAll", "StopAnimating", "SendDefaultAnimEvent", "AttachMarker",
        "LockActor", "UnlockActor", "RestoreActorDefaults", "RefreshActor", "SetAdjustKey", "SetStartAnimationEvent",
        "SetEndAnimationEvent", "ResolveStrapon", "ForcePathToCenter", "DisablePathToCenter", "RefreshExpression",
        "ClearEffects", "RegisterEvents", "ClearEvents", "Setup", "PlayLouder", "PrepareActor", "PathToCenter",
        "StartAnimating", "SyncActor", "SyncThread", "SyncLocation", "RefreshLoc", "Snap", "OrgasmEffect", "OffsetCoords",
        "CalcEnjoyment", "SLSO_Initialize", "HoldOut", "SLSO_DoOrgasm_Conditions", "SLSO_DoOrgasm_Multiorgasm",
        "SLSO_DoOrgasm_SexLabOrgasmSeparate", "SLSO_StartAnimating", "SLSO_Animating_Moan", "SLSO_DoOrgasm_Moan",
        "SetMouthForcedOpen", "SetPathing", "NativeActorLockApplied", "WaitForPathToCenter", "ReadyActor",
        "TryLockAndUnpause", "TryPauseAndUnlock", "SetActorCollisions", "StripByData", "UpdateNext", "ResetPosition",
        "RefreshExpressionEx", "RefreshLovenseActions", "TryRefreshExpression", "StripByDataEx", "ResolveStraponImpl",
        "EnjBarsUpdateSlider", "RegisterRaiseEnjAttempt", "ResetEnjoymentVariables", "UpdateBaseEnjoymentCalculations",
        "UpdateEffectiveEnjoymentCalculations", "CalcContextPain", "CalcContextEnjFactor", "CalcInteractionPainRaw",
        "CalcPainAdjusted", "CalcInteractionEnjoymentInst", "CalcEnjoymentAdjusted", "CalcEnjoymentAndPainDelta",
        "UpdateArousalStat", "BackupExcitementState", "RestoreExcitementState", "InitRaiseEnjAttempt",
        "OnRaiseEnjAttemptResult", "DebugBaseCalcVariables", "DebugEffectiveCalcVariables", "DoStatistics", "LogRedundant",
    )
}

EXTRA = {
    A: [
        "sslBaseVoice FUVoice",
        "sslBaseExpression FUExpression",
        "Bool FUSilent",
        "",
    ],
}
