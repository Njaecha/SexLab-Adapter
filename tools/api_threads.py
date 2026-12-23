import json
import re
from pathlib import Path

from api_helpers import body

M = "sslThreadModel"
C = "sslThreadController"
SL = "SexLabThread"
SLOTS = "sslThreadSlots"
LIB = "sslThreadLibrary"
HOOK = "sslThreadHook"
NHOOK = "SexLabThreadHook"

T = "tid"
I = "SexLabInterface"
OST = f"{I}.ThreadOStimId(tid)"


def var_get(key):
    return f'{I}.ThreadGetVar(tid, {key})'


def var_set(key, value):
    return f'{I}.ThreadSetVar(tid, {key}, {value})'


def akey(name, actor):
    return f'{I}.ActorKey("{name}", {actor})'


FUNCTIONS = {
    f"{M}.UseLimitedStrip": ["Return False"],
    f"{M}.SetStrip": body(f"""
        If !ActorRef || !StripSlots
            Return
        EndIf
        Int mask = 0
        Int bit = 1
        Int i = 0
        While i < StripSlots.Length && i < 31
            If StripSlots[i]
                mask += bit
            EndIf
            bit *= 2
            i += 1
        EndWhile
        SetCustomStrip(ActorRef, mask, StripSlots.Length > 32 && StripSlots[32], {I}.ThreadRunning(tid))
    """),
    f"{M}.SetNoStripping": body(f"""
        SetCustomStrip(ActorRef, 0, False, False)
        If ActorRef && {I}.ThreadRunning(tid)
            OActor.Redress(ActorRef)
        EndIf
    """),
    f"{M}.SetCustomStrip": body(f"""
        If !akActor
            Return
        EndIf
        {var_set(akey("strip", "akActor"), "aiSlots as String")}
        If abApplyNow && {I}.ThreadRunning(tid)
            If aiSlots != 0
                OActor.UndressPartial(akActor, aiSlots)
            EndIf
            If abWeapon
                OActor.RemoveWeapons(akActor)
            EndIf
        EndIf
    """),
    f"{M}.ResetCustomStrip": [var_set(akey("strip", "akActor"), '""')],
    f"{M}.DisableUndressAnimation": [var_set('"noundressanim"', '"1"')],
    f"{M}.IsUndressAnimationAllowed": [f'Return {var_get(chr(34) + "noundressanim" + chr(34))} == ""'],
    f"{M}.SetIsUndressAnimationAllowed": body(f"""
        If abAllowed
            {var_set('"noundressanim"', '""')}
        Else
            {var_set('"noundressanim"', '"1"')}
        EndIf
    """),
    f"{M}.DisableRedress": body(f"""
        String value = ""
        If disabling
            value = "1"
        EndIf
        If ActorRef
            {var_set(akey("noredress", "ActorRef"), "value")}
        Else
            {var_set('"noredress"', "value")}
        EndIf
    """),
    f"{M}.IsRedressAllowed": [f'Return {var_get(chr(34) + "noredress" + chr(34))} == "" && {var_get(akey("noredress", "akActor"))} == ""'],
    f"{M}.SetIsRedressAllowed": ["DisableRedress(akActor, !abAllowed)"],
    f"{M}.DisableAllOrgasms": body(f"""
        Int ostimId = {OST}
        If ostimId < 0
            Return
        EndIf
        If OrgasmsDisabled
            OThread.StallClimax(ostimId)
        Else
            OThread.PermitClimax(ostimId, True)
        EndIf
    """),
    f"{M}.DisableOrgasm": body("""
        If !ActorRef
            Return
        EndIf
        If OrgasmDisabled
            OActor.StallClimax(ActorRef)
        Else
            OActor.PermitClimax(ActorRef)
        EndIf
    """),
    f"{M}.IsOrgasmAllowed": ["Return ActorRef && !OActor.IsClimaxStalled(ActorRef)"],
    f"{M}.NeedsOrgasm": [f"Return ActorRef && {I}.OrgasmCount(tid, ActorRef) == 0 && IsOrgasmAllowed(ActorRef)"],
    f"{M}.ForceOrgasm": body("""
        If ActorRef
            OActor.Climax(ActorRef, True)
        EndIf
    """),
    f"{M}.TriggerOrgasm": body(f"""
        Actor[] actors = {I}.ThreadActors(tid)
        Int i = 0
        While i < actors.Length
            ForceOrgasm(actors[i])
            i += 1
        EndWhile
    """),
    f"{M}.GetOrgasmCount": [f"Return {I}.OrgasmCount(tid, ActorRef)"],
    f"{M}.SetVoice": body("""
        sslActorAlias slot = ActorAlias(ActorRef)
        If slot
            slot.SetVoice(Voice, ForceSilent)
        EndIf
        If ForceSilent && ActorRef
            OActor.Mute(ActorRef)
        EndIf
    """),
    f"{M}.GetVoice": body("""
        sslActorAlias slot = ActorAlias(ActorRef)
        If slot
            Return slot.GetVoice()
        EndIf
        Return None
    """),
    f"{M}.SetExpression": body("""
        sslActorAlias slot = ActorAlias(ActorRef)
        If slot
            slot.SetExpression(Expression)
        EndIf
    """),
    f"{M}.GetExpression": body("""
        sslActorAlias slot = ActorAlias(ActorRef)
        If slot
            Return slot.GetExpression()
        EndIf
        Return None
    """),
    f"{M}.SetActorVoice": body(f"""
        {var_set(akey("voice", "akActor"), "asVoice")}
        If abForceSilent && akActor
            OActor.Mute(akActor)
        ElseIf akActor && OActor.IsMuted(akActor)
            OActor.Unmute(akActor)
        EndIf
    """),
    f"{M}.GetActorVoice": [f"Return {var_get(akey('voice', 'akActor'))}"],
    f"{M}.SetActorExpression": [var_set(akey("expression", "akActor"), "asExpression")],
    f"{M}.GetActorExpression": [f"Return {var_get(akey('expression', 'akActor'))}"],
    f"{M}.SetStrapon": body(f"""
        If ToStrapon
            {var_set(akey("strapon", "ActorRef"), "ToStrapon.GetFormID() as String")}
        Else
            {var_set(akey("strapon", "ActorRef"), '""')}
        EndIf
    """),
    f"{M}.GetStrapon": body(f"""
        Int id = {var_get(akey("strapon", "ActorRef"))} as Int
        If id == 0
            Return None
        EndIf
        Return Game.GetForm(id)
    """),
    f"{M}.IsUsingStrapon": body("""
        Form strapon = GetStrapon(ActorRef)
        Return strapon && ActorRef.IsEquipped(strapon)
    """),
    f"{M}.EquipStrapon": body("""
        Form strapon = GetStrapon(ActorRef)
        If strapon
            ActorRef.EquipItem(strapon, False, True)
        EndIf
    """),
    f"{M}.UnequipStrapon": body("""
        Form strapon = GetStrapon(ActorRef)
        If strapon
            ActorRef.UnequipItem(strapon, False, True)
        EndIf
    """),
    f"{M}.GetPlayerPosition": [f"Return {I}.ThreadActors(tid).Find(Game.GetPlayer())"],
    f"{M}.GetPosition": [f"Return {I}.ThreadActors(tid).Find(ActorRef)"],
    f"{M}.FindSlot": [f"Return {I}.ThreadActors(tid).Find(ActorRef)"],
    f"{M}.GetPositionIdx": [f"Return {I}.ThreadActors(tid).Find(akActor)"],
    f"{M}.IsPlayerActor": ["Return ActorRef && ActorRef == Game.GetPlayer()"],
    f"{M}.IsPlayerPosition": body(f"""
        Actor[] actors = {I}.ThreadActors(tid)
        Return Position >= 0 && Position < actors.Length && actors[Position] == Game.GetPlayer()
    """),
    f"{M}.GetPositions": [f"Return {I}.ThreadActors(tid)"],
    f"{M}.GetNthPosition": body(f"""
        Actor[] actors = {I}.ThreadActors(tid)
        If n < 0 || n >= actors.Length
            Return None
        EndIf
        Return actors[n]
    """),
    f"{M}.GetActorSex": ["Return SexLabUtil.GetSex(akActor)"],
    f"{M}.GetNthPositionSex": ["Return SexLabUtil.GetSex(GetNthPosition(n))"],
    f"{M}.GetPositionSexes": body(f"""
        Actor[] actors = {I}.ThreadActors(tid)
        Int[] out = Utility.CreateIntArray(actors.Length)
        Int i = 0
        While i < actors.Length
            out[i] = SexLabUtil.GetSex(actors[i])
            i += 1
        EndWhile
        Return out
    """),
    f"{M}.HasPlayer": [f"Return {I}.ThreadHasPlayer(tid)"],
    f"{M}.GetPlayer": body(f"""
        If {I}.ThreadHasPlayer(tid)
            Return Game.GetPlayer()
        EndIf
        Return None
    """),
    f"{M}.GetVictim": body(f"""
        If {I}.ThreadRunning(tid) || {I}.ThreadActors(tid).Length > 0
            Return {I}.ThreadVictim(tid)
        EndIf
        Return {I}.BuilderVictim(tid)
    """),
    f"{M}.GetAllVictims": [f"Return {I}.ThreadVictims(tid)"],
    f"{M}.GetSubmissives": [f"Return {I}.ThreadVictims(tid)"],
    f"{M}.SetVictim": body(f"""
        If !ActorRef
            Return
        EndIf
        If !{I}.ThreadRunning(tid)
            If Victimize
                {I}.BuilderSetVictim(tid, ActorRef)
            ElseIf {I}.BuilderVictim(tid) == ActorRef
                {I}.BuilderSetVictim(tid, None)
            EndIf
        EndIf
        If Victimize
            {var_set(akey("sub", "ActorRef"), '"1"')}
        Else
            {var_set(akey("sub", "ActorRef"), '"0"')}
        EndIf
    """),
    f"{M}.SetIsSubmissive": ["SetVictim(akActor, abIsSubmissive)"],
    f"{M}.GetSubmissive": body(f"""
        String flag = {var_get(akey("sub", "akActor"))}
        If flag != ""
            Return flag == "1"
        EndIf
        Return akActor && {I}.ThreadVictims(tid).Find(akActor) >= 0
    """),
    f"{M}.IsAggressor": [f"Return ActorRef && {I}.ThreadIsAggressive(tid) && HasActor(ActorRef) && !GetSubmissive(ActorRef)"],
    f"{M}.GetHighestPresentRelationshipRank": body(f"""
        Actor[] actors = {I}.ThreadActors(tid)
        Int best = -4
        Int i = 0
        While i < actors.Length
            If actors[i] && actors[i] != ActorRef && ActorRef.GetRelationshipRank(actors[i]) > best
                best = ActorRef.GetRelationshipRank(actors[i])
            EndIf
            i += 1
        EndWhile
        If best == -4
            Return 0
        EndIf
        Return best
    """),
    f"{M}.GetLowestPresentRelationshipRank": body(f"""
        Actor[] actors = {I}.ThreadActors(tid)
        Int worst = 4
        Bool found = False
        Int i = 0
        While i < actors.Length
            If actors[i] && actors[i] != ActorRef
                found = True
                If ActorRef.GetRelationshipRank(actors[i]) < worst
                    worst = ActorRef.GetRelationshipRank(actors[i])
                EndIf
            EndIf
            i += 1
        EndWhile
        If !found
            Return 0
        EndIf
        Return worst
    """),
    f"{M}.CheckLoverAssociation": ["Return akPosition && TargetRef && akPosition.GetRelationshipRank(TargetRef) >= 4"],
    f"{M}.ActorIsWithLover": [f"Return akPosition && GetHighestPresentRelationshipRank(akPosition) >= 4"],
    f"{M}.PregnancyRisk": body(f"""
        Actor[] partners = {I}.InterPartners(tid, ActorRef, 24)
        Int i = 0
        While i < partners.Length
            Int g = {I}.Gender(partners[i])
            If g == 0 || (AllowFemaleCum && g == 1) || (AllowCreatureCum && g >= 2)
                Return True
            EndIf
            i += 1
        EndWhile
        Return False
    """),
    f"{M}.CanBeImpregnated": body(f"""
        Actor[] partners = {I}.InterPartners(tid, akActor, 24)
        Actor[] out = {I}.ActorsOfSize(0)
        Int i = 0
        While i < partners.Length
            Int sex = SexLabUtil.GetSex(partners[i])
            If sex == 0 || (sex == 2 && abFutaCanPregnate) || (sex == 3 && abCreatureCanPregnate)
                out = sslUtility.PushActor(partners[i], out)
            EndIf
            i += 1
        EndWhile
        Return out
    """),
    f"{M}.GetForcedAnimations": ["Return FUForced"],
    f"{M}.GetAnimations": body(f"""
        If FUAnims
            Return FUAnims
        EndIf
        sslBaseAnimation anim = {I}.ThreadAnimation(tid)
        If !anim
            Return None
        EndIf
        Return sslUtility.PushAnimation(anim, None)
    """),
    f"{M}.ClearForcedAnimations": body(f"""
        FUForced = {I}.NoAnims()
        {I}.BuilderSetRequest(tid, {I}.RequestOf(FUAnims), False)
        {I}.ThreadSetVar(tid, "scenes", {I}.ScenesOf(FUAnims))
    """),
    f"{M}.ClearAnimations": body(f"""
        FUAnims = {I}.NoAnims()
        If !FUForced
            {I}.BuilderSetRequest(tid, 0, False)
            {I}.ThreadSetVar(tid, "scenes", "")
        EndIf
    """),
    f"{M}.SetAnimation": [f"{I}.SwitchAnimation(tid, {I}.SwitchList(tid), aid)"],
    f"{M}.ChangeActors": [f"{I}.ChangeActors(tid, NewPositions)"],
    f"{M}.SetStartingAnimation": body(f"""
        If FirstAnimation
            {I}.BuilderSetRequest(tid, FirstAnimation.RequestID, False)
        EndIf
    """),
    f"{M}.SetAnimationImpl": body(f"""
        If akAnimation
            {I}.BuilderSetRequest(tid, akAnimation.RequestID, False)
            {I}.SwitchAnimation(tid, sslUtility.PushAnimation(akAnimation, None), 0)
        EndIf
    """),
    f"{M}.GetSetAnimationLegacyCast": [f"Return {I}.ThreadAnimation(tid)"],
    f"{M}.GetAnimationsLegacyCast": ["Return GetAnimations()"],
    f"{M}.FilterAnimations": ["Return 1"],
    f"{M}.SetBedFlag": [f"{I}.BuilderSetAllowBed(tid, flag >= 0)"],
    f"{M}.SetFurnitureIgnored": [f"{I}.BuilderSetAllowBed(tid, !disabling)"],
    f"{M}.SetFurnitureStatus": [f"{I}.BuilderSetAllowBed(tid, aiStatus > 0)"],
    f"{M}.AreUsingFurniture": body(f"""
        Int ostimId = {OST}
        If ostimId >= 0 && OThread.GetFurniture(ostimId) && ActorList
            Return ActorList.Length
        EndIf
        Return 0
    """),
    f"{M}.CenterOnBed": ["Return False"],
    f"{M}.ReassignCenter": ["Return False"],
    f"{M}.GetHook": body(f"""
        String[] hooks = {I}.ThreadHooks(tid)
        If hooks.Length > 0
            Return hooks[0]
        EndIf
        Return ""
    """),
    f"{M}.GetHooks": [f"Return {I}.ThreadHooks(tid)"],
    f"{M}.RemoveHook": [f"{I}.RemoveHooks(tid, DelHooks)"],
    f"{M}.AddTag": body(f"""
        If Tag == "" || HasTag(Tag)
            Return False
        EndIf
        {var_set('"xtags"', f'{I}.CsvAdd({var_get(chr(34) + "xtags" + chr(34))}, Tag)')}
        Return True
    """),    f"{M}.RemoveTag": body(f"""
        String tags = {var_get('"xtags"')}
        If !{I}.CsvHas(tags, Tag)
            Return False
        EndIf
        {var_set('"xtags"', f'{I}.CsvRemove(tags, Tag)')}
        Return True
    """),    f"{M}.ToggleTag": body("""
        If HasTag(Tag)
            RemoveTag(Tag)
            Return False
        EndIf
        AddTag(Tag)
        Return True
    """),
    f"{M}.AddTagConditional": body("""
        If AddTag
            Self.AddTag(Tag)
        Else
            RemoveTag(Tag)
        EndIf
        Return AddTag
    """),
    f"{M}.AddString": body("""
        If RemoveDupes && ArrayValues && ArrayValues.Find(ToAdd) >= 0
            Return ArrayValues
        EndIf
        Return sslUtility.PushString(ToAdd, ArrayValues)
    """),
    f"{M}.HasSceneTag": ["Return HasTag(Tag)"],
    f"{M}.HasStageTag": ["Return HasTag(Tag)"],
    f"{M}.IsVaginal": ['Return HasTag("Vaginal")'],
    f"{M}.IsAnal": ['Return HasTag("Anal")'],
    f"{M}.IsOral": ['Return HasTag("Oral")'],
    f"{M}.HasContext": [f'Return {I}.ThreadHasContext(tid, asTag) || {I}.CsvHas({var_get(chr(34) + "ctx" + chr(34))}, asTag)'],    f"{M}.AddContext": [var_set('"ctx"', f'{I}.CsvAdd({var_get(chr(34) + "ctx" + chr(34))}, asContext)')],    f"{M}.AddContextEx": ["AddContext(asContext)"],
    f"{M}.AddContextExImpl": body("""
        If asOldContext && asOldContext.Find(asContext) >= 0
            Return asOldContext
        EndIf
        Return sslUtility.PushString(asContext, asOldContext)
    """),
    f"{M}.RemoveContext": [var_set('"ctx"', f'{I}.CsvRemove({var_get(chr(34) + "ctx" + chr(34))}, asContext)')],    f"{M}.IsConsent": body(f"""
        String flag = {var_get('"consent"')}
        If flag != ""
            Return flag == "1"
        EndIf
        Return !{I}.ThreadIsAggressive(tid)
    """),
    f"{M}.SetConsent": body(f"""
        If abIsConsent
            {var_set('"consent"', '"1"')}
        Else
            {var_set('"consent"', '"0"')}
        EndIf
    """),
    f"{M}.IdentifyConsentSubStatus": body("""
        Int status = 0
        If !IsConsent()
            status = 1
        EndIf
        If GetSubmissives().Length > 0
            status += 2
        EndIf
        Return status
    """),
    f"{M}.IsLeadIn": ["Return LeadIn"],
    f"{M}.GetThreadID": ["Return tid"],
    f"{M}.GetStatus": body(f"""
        If {I}.ThreadRunning(tid)
            Return 3
        ElseIf {I}.ThreadBusy(tid)
            Return 2
        EndIf
        Return 1
    """),
    f"{M}.GetActiveScene": [f"Return {I}.ThreadScene(tid)"],
    f"{M}.GetActiveStage": body(f"""
        Int ostimId = {OST}
        If ostimId < 0
            Return ""
        EndIf
        Return OThread.GetScene(ostimId)
    """),
    f"{M}.GetPlayingScenes": body(f"""
        String active = {I}.ThreadScene(tid)
        If active == ""
            Return Utility.CreateStringArray(0)
        EndIf
        Return Utility.CreateStringArray(1, active)
    """),
    f"{M}.GetStageHistory": [f'Return sslUtility.ClearEmpty(StringUtil.Split({var_get(chr(34) + "history" + chr(34))}, ","))'],
    f"{M}.GetStageHistoryLength": ["Return GetStageHistory().Length"],
    f"{M}.GetLegacyStageNum": [f"Return {I}.ThreadStage(tid)"],
    f"{M}.GetLegacyStagesCount": [f"Return {I}.ThreadStageCount(tid)"],
    f"{M}.GetTime": [f'Return {var_get(chr(34) + "started" + chr(34))} as Float'],
    f"{M}.GetTimeTotal": body(f"""
        Float started = {var_get('"started"')} as Float
        If started <= 0.0
            Return 0.0
        EndIf
        Float ended = {var_get('"ended"')} as Float
        If ended <= 0.0
            ended = Utility.GetCurrentRealTime()
        EndIf
        Return ended - started
    """),
    f"{M}.StopAnimation": ["EndAnimation(False)"],
    f"{M}.EndAnimation": body(f"""
        Int ostimId = {OST}
        If ostimId >= 0 && {I}.ThreadRunning(tid)
            OThread.Stop(ostimId)
        EndIf
    """),
    f"{M}.ResetScene": body(f"""
        Int ostimId = {OST}
        If ostimId < 0 || asNewScene == ""
            Return False
        EndIf
        OThread.WarpTo(ostimId, asNewScene, False)
        Return True
    """),
    f"{M}.SetActiveScene": ["Return ResetScene(asScene)"],
    f"{C}.PickRandomScene": ["ResetScene(asNewScene)"],
    f"{M}.SkipTo": body(f"""
        Int ostimId = {OST}
        If ostimId >= 0 && asNextStage != ""
            OThread.NavigateTo(ostimId, asNextStage)
        EndIf
    """),
    f"{M}.BranchTo": [f"{I}.AdvanceScene(tid, False)"],
    f"{M}.PlayNext": [f"{I}.AdvanceScene(tid, False)"],
    f"{M}.PlayNextImpl": ["SkipTo(asNewStage)"],
    f"{M}.GoToStage": body(f"""
        Int current = {I}.ThreadStage(tid)
        If ToStage > {I}.ThreadStageCount(tid)
            EndAnimation(False)
        ElseIf ToStage != current && ToStage > 0
            {I}.AdvanceScene(tid, ToStage < current)
        EndIf
    """),
    f"{M}.ResetAnimationQuick": [f"Return {I}.NavigateByTags(tid, asTagString)"],
    f"{M}.ResetAnimation": [f'Return {I}.NavigateByTags(tid, "")'],
    f"{M}.AddActorsA": body("""
        If !AddActors(akActors)
            Return False
        EndIf
        Int i = 0
        While akVictims && i < akVictims.Length
            SetVictim(akVictims[i], True)
            i += 1
        EndWhile
        Return True
    """),
    f"{M}.SetScenes": [f'{I}.ThreadSetVar(tid, "scenes", {I}.JoinStrings(asScenes))'],
    f"{M}.SetForcedScenes": [f'{I}.ThreadSetVar(tid, "scenes", {I}.JoinStrings(asScenes))'],
    f"{M}.ClearScenes": [var_set('"scenes"', '""')],
    f"{M}.ClearForcedScenes": [var_set('"scenes"', '""')],
    f"{M}.AddScene": [var_set('"scenes"', f'{I}.CsvAdd({var_get(chr(34) + "scenes" + chr(34))}, asSceneID)')],    f"{M}.SetStartingScene": body(f"""
        String rest = {I}.CsvRemove({var_get('"scenes"')}, asFirstAnimation)
        If rest == ""
            {var_set('"scenes"', "asFirstAnimation")}
        Else
            {var_set('"scenes"', 'asFirstAnimation + "," + rest')}
        EndIf
    """),    f"{M}.GetPrimaryScenes": [f'Return sslUtility.ClearEmpty(StringUtil.Split({var_get(chr(34) + "scenes" + chr(34))}, ","))'],
    f"{M}.GetCustomScenes": ["Return GetPrimaryScenes()"],
    f"{M}.GetLeadInScenes": ["Return Utility.CreateStringArray(0)"],
    f"{M}.IsInteractionRegistered": [f"Return {I}.ThreadRunning(tid)"],
    f"{M}.GetInteractionFlags": [f"Return {I}.InterFlags(tid, akPosition)"],
    f"{M}.GetInteractionFlagsImpl": [f"Return {I}.InterFlags(tid, akPosition)"],
    f"{M}.GetActiveInterTypesImpl": [f"Return {I}.InterTypes(tid, akPosition, akPartner)"],
    f"{M}.HasActiveInteraction": [f"Return {I}.InterHas(tid, akPosition, aiInterType, None)"],
    f"{M}.HasActiveInteractionImpl": [f"Return {I}.InterHas(tid, akPosition, aiInterType, akPartner)"],
    f"{M}.HasActiveInteractionAll": body(f"""
        Int i = 0
        While aiInterTypes && i < aiInterTypes.Length
            If !{I}.InterHas(tid, akPosition, aiInterTypes[i], None)
                Return False
            EndIf
            i += 1
        EndWhile
        Return True
    """),
    f"{M}.HasActiveInteractionAny": body(f"""
        Int i = 0
        While aiInterTypes && i < aiInterTypes.Length
            If {I}.InterHas(tid, akPosition, aiInterTypes[i], None)
                Return True
            EndIf
            i += 1
        EndWhile
        Return False
    """),
    f"{M}.GetPartnerByInteractionType": body(f"""
        Actor[] partners = {I}.InterPartners(tid, akPosition, aiInterType)
        If partners.Length > 0
            Return partners[0]
        EndIf
        Return None
    """),
    f"{M}.GetPartnersByInteractionType": [f"Return {I}.InterPartners(tid, akPosition, aiInterType)"],
    f"{M}.GetInteractionVelocity": ["Return 0.0"],
    f"{M}.GetInteractionStringImpl": [f'Return {I}.JoinInts({I}.InterTypes(tid, akPosition, None))'],
    f"{M}.GetInteractionStringArrayImpl": [f'Return StringUtil.Split({I}.JoinInts({I}.InterTypes(tid, akPosition, None)), ",")'],
    f"{M}.IndexTravelComplex": body(f"""
        Actor[] actors = {I}.ThreadActors(tid)
        Int n = actors.Length
        If n == 0
            Return 0
        EndIf
        Int i = sslUtility.IndexTravel(curIdx, n, abReverse)
        If akSkip && actors[i] == akSkip && n > 1
            i = sslUtility.IndexTravel(i, n, abReverse)
        EndIf
        Return i
    """),
    f"{M}.PickAlias": ["Return ActorAlias(ActorRef)"],
    f"{M}.Make": ["Return Self"],
    f"{M}.LogConsole": [f"{I}.PrintConsole(asReport)"],
    f"{M}.Log": ['Debug.Trace("[SexLab] Thread " + tid + " " + src + ": " + msg)'],
    f"{M}.Fatal": ['Debug.Trace("[SexLab] Thread " + tid + " FATAL " + src + ": " + msg)'],
    f"{M}.SendTrackedEvent": [f"{I}.SendTrackedEvent(ActorRef, Hook, tid)"],
    f"{M}.SetupActorEvent": [f"{I}.MakeTrackingEvent(ActorRef, Callback, tid)"],
    f"{M}.QuickEvent": ['SendModEvent(Key(Callback))'],
    f"{M}.Key": ['Return "SSL_" + tid + "_" + Callback'],
    f"{M}.GetPain": ["Return 0"],
    f"{M}.GetStageTimer": ["Return 0.0"],
    f"{M}.GetTimer": ["Return 0.0"],

    f"{SL}.IsSceneVaginal": ['Return (Self as sslThreadModel).HasTag("Vaginal")'],
    f"{SL}.IsSceneAnal": ['Return (Self as sslThreadModel).HasTag("Anal")'],
    f"{SL}.IsSceneOral": ['Return (Self as sslThreadModel).HasTag("Oral")'],

    f"{C}.SetAnimation": ["Parent.SetAnimation(aid)"],
    f"{C}.ChangeAnimation": [f"{I}.AdvanceScene(tid, backwards)"],
    f"{C}.SLSO_Animating_GoToStage": body("""
        GoToStage(ToStage)
        Return Stage
    """),
    f"{C}.GetTargetPartner": body(f"""
        Actor[] actors = {I}.ThreadActors(tid)
        Actor player = Game.GetPlayer()
        Int i = 0
        While i < actors.Length
            If actors[i] != player
                Return actors[i]
            EndIf
            i += 1
        EndWhile
        Return None
    """),
    f"{C}.GetCenterFX": body(f"""
        Int ostimId = {OST}
        If ostimId >= 0 && OThread.GetFurniture(ostimId)
            Return OThread.GetFurniture(ostimId)
        EndIf
        Actor[] actors = {I}.ThreadActors(tid)
        If actors.Length > 0
            Return actors[0]
        EndIf
        Return None
    """),
    f"{C}.GetAnimationRunTime": ["Return GetTimeTotal()"],
    f"{C}.GetAdjustPos": ["Return 0"],

    f"{SLOTS}.PickModel": ["Return SexLabUtil.GetAPI().NewThread(TimeOut)"],
    f"{SLOTS}.IsRunning": ["Return ActiveThreads() > 0"],
    f"{SLOTS}.ActiveThreads": body(f"""
        Int count = 0
        Int i = 0
        While i < 15
            If {I}.ThreadRunning(i)
                count += 1
            EndIf
            i += 1
        EndWhile
        Return count
    """),
    f"{SLOTS}.StopThread": body("""
        If Slot
            Slot.EndAnimation(False)
        EndIf
    """),
    f"{SLOTS}.StopAll": body(f"""
        Int i = 0
        While i < 15
            If {I}.ThreadRunning(i)
                OThread.Stop({I}.ThreadOStimId(i))
            EndIf
            i += 1
        EndWhile
        {I}.SendSimpleEvent("SexLabStoppedActive")
    """),
    f"{SLOTS}.TestSlots": ["Return True"],
    f"{SLOTS}.Log": ['Debug.Trace("[SexLab] ThreadSlots: " + msg)'],
    f"{SLOTS}.GetTotalThreadCount": ["Return 15"],
    f"{SLOTS}.GetThread": [f"Return {I}.ThreadQuest(aiThreadID) as SexLabThread"],
    f"{SLOTS}.GetThreadByActor": body(f"""
        Int t = {I}.ThreadOfActor(akActor)
        If t < 0
            Return None
        EndIf
        Return {I}.ThreadQuest(t) as SexLabThread
    """),

    f"{LIB}.CheckActor": body(f"""
        If !{I}.IsValidActor(CheckRef)
            Return False
        EndIf
        Return CheckGender < 0 || {I}.Gender(CheckRef) == CheckGender
    """),
    f"{LIB}.FindAvailablePartners": body(f"""
        Actor[] out = Positions
        If !out
            out = {I}.ActorsOfSize(0)
        EndIf
        Int need = total - out.Length
        If need <= 0 || !Positions || Positions.Length == 0
            Return out
        EndIf
        Int wantMales = males
        Int wantFemales = females
        Actor[] found = {I}.FindActors(Positions[0], radius, -1, Positions, "", None, True, 0, True)
        Int i = 0
        While i < found.Length && need > 0
            Int g = {I}.Gender(found[i])
            Bool take = True
            If g == 0 && wantMales == 0
                take = False
            ElseIf g == 1 && wantFemales == 0
                take = False
            EndIf
            If take
                out = sslUtility.PushActor(found[i], out)
                need -= 1
                If g == 0 && wantMales > 0
                    wantMales -= 1
                ElseIf g == 1 && wantFemales > 0
                    wantFemales -= 1
                EndIf
            EndIf
            i += 1
        EndWhile
        Return out
    """),
    f"{LIB}.FindAnimationPartners": body(f"""
        Actor[] out = SexLabUtil.MakeActorArray(IncludedRef1, IncludedRef2, IncludedRef3, IncludedRef4)
        Int want = 2
        If Animation && Animation.PositionCount > 0
            want = Animation.PositionCount
        EndIf
        Int need = want - out.Length
        If need <= 0
            Return out
        EndIf
        Actor[] found = {I}.FindActors(CenterRef, Radius, -1, out, "", None, True, 0, True)
        Int i = 0
        While i < found.Length && need > 0
            out = sslUtility.PushActor(found[i], out)
            need -= 1
            i += 1
        EndWhile
        Return out
    """),
    f"{LIB}.FindAnimationPartnersImpl": body(f"""
        Actor[] out = akIncludes
        If !out
            out = {I}.ActorsOfSize(0)
        EndIf
        If out.Length >= 2
            Return out
        EndIf
        Actor[] found = {I}.FindActors(akCenterRef, afRadius, -1, out, "", None, True, 0, True)
        If found.Length > 0
            out = sslUtility.PushActor(found[0], out)
        EndIf
        Return out
    """),
    f"{LIB}.SortActors": [f"Return {I}.SortByGender(Positions, FemaleFirst)"],
    f"{LIB}.SortActors_Legacy": [f"Return {I}.SortByGender(Positions, FemaleFirst)"],
    f"{LIB}.IsLesserGender": ["Return i < n"],
    f"{LIB}.SortActorsByAnimation": ["Return Positions"],
    f"{LIB}.SortActorsByAnimationImpl": ["Return akPositions"],
    f"{LIB}.SortCreatures": ["Return Positions"],
    f"{LIB}.FindNext": ["Return -1"],
    f"{LIB}.IsBed": [f'Return {I}.FurnitureIsA(akReference, "bed")'],
    f"{LIB}.IsBedRoll": [f'Return {I}.FurnitureIsA(BedRef, "bedroll")'],
    f"{LIB}.IsSingleBed": [f'Return {I}.FurnitureIsA(BedRef, "singlebed")'],
    f"{LIB}.IsDoubleBed": [f'Return {I}.FurnitureIsA(BedRef, "doublebed")'],
    f"{LIB}.GetBedType": ["Return GetBedTypeImpl(BedRef)"],
    f"{LIB}.GetBedTypeImpl": body(f"""
        If {I}.FurnitureIsA(akReference, "bedroll")
            Return 1
        ElseIf {I}.FurnitureIsA(akReference, "singlebed")
            Return 2
        ElseIf {I}.FurnitureIsA(akReference, "doublebed")
            Return 3
        ElseIf {I}.FurnitureIsA(akReference, "bed")
            Return 2
        EndIf
        Return 0
    """),
    f"{LIB}.IsBedAvailable": ["Return BedRef && !BedRef.IsDisabled() && !BedRef.IsFurnitureInUse(True)"],
    f"{LIB}.CheckBed": body(f"""
        If !{I}.FurnitureIsA(BedRef, "bed") || BedRef.IsDisabled()
            Return False
        EndIf
        Return IgnoreUsed || !BedRef.IsFurnitureInUse(True)
    """),
    f"{LIB}.LeveledAngle": body("""
        If !ObjectRef
            Return False
        EndIf
        Float x = ObjectRef.GetAngleX()
        Float y = ObjectRef.GetAngleY()
        Return x <= Tolerance && x >= -Tolerance && y <= Tolerance && y >= -Tolerance
    """),
    f"{LIB}.SameFloor": body("""
        If !BedRef
            Return False
        EndIf
        Float dz = BedRef.GetPositionZ() - Z
        Return dz <= Tolerance && dz >= -Tolerance
    """),
    f"{LIB}.FindBeds": [f'Return {I}.FindFurniture(akCenterRef, afRadius, afRadiusZ, "bed")'],
    f"{LIB}.FindBed": body(f"""
        ObjectReference[] beds = {I}.FindFurniture(CenterRef, Radius, 0.0, "bed")
        Int i = 0
        While i < beds.Length
            If beds[i] != IgnoreRef1 && beds[i] != IgnoreRef2 && CheckBed(beds[i], IgnoreUsed)
                Return beds[i]
            EndIf
            i += 1
        EndWhile
        Return None
    """),
    f"{LIB}.GetNearestUnusedBed": ["Return FindBed(akCenterRef, afRadius, False)"],
    f"{LIB}.TrackActor": [f"{I}.TrackForm(ActorRef, Callback, True)"],
    f"{LIB}.TrackFaction": [f"{I}.TrackForm(FactionRef, Callback, True)"],
    f"{LIB}.UntrackActor": [f"{I}.TrackForm(ActorRef, Callback, False)"],
    f"{LIB}.UntrackFaction": [f"{I}.TrackForm(FactionRef, Callback, False)"],
    f"{LIB}.IsActorTracked": [f"Return {I}.IsTracked(ActorRef)"],
    f"{LIB}.TrackActorImpl": [f"{I}.TrackForm(akActor, asCallback, abTrack)"],
    f"{LIB}.TrackFactionImpl": [f"{I}.TrackForm(akFaction, asCallback, abTrack)"],
    f"{LIB}.IsActorTrackedImpl": [f"Return {I}.IsTracked(akActor)"],
    f"{LIB}.GetAllTrackingEvents": body(f"""
        String[] callbacks = {I}.TrackedCallbacks(akTrackedActor)
        Int i = 0
        While i < callbacks.Length
            callbacks[i] = callbacks[i] + "_" + asHook
            i += 1
        EndWhile
        Return callbacks
    """),
    f"{LIB}.SendTrackedEvent": [f"{I}.SendTrackedEvent(ActorRef, Hook, id)"],
    f"{LIB}.SendTrackingEvents": [f"{I}.SendTrackedEvent(akActor, asHook, aiID)"],
    f"{LIB}.SetupActorEvent": [f"{I}.MakeTrackingEvent(ActorRef, Callback, id)"],
    f"{LIB}.MakeTrackingEvent": [f"{I}.MakeTrackingEvent(akActor, asCallback, aiID)"],

    f"{HOOK}.AddActorFilter": body("""
        If _FilteredRef && (!FUActorFilters || FUActorFilters.Find(_FilteredRef) < 0)
            FUActorFilters = sslUtility.PushActor(_FilteredRef, FUActorFilters)
        EndIf
    """),
    f"{HOOK}.RemoveActorFilter": [f"FUActorFilters = {I}.Without(FUActorFilters, _FilteredRef)"],
    f"{HOOK}.ClearAllActorFilters": ["FUActorFilters = None"],
    f"{HOOK}.GetFilteredActors": ["Return FUActorFilters"],
    f"{HOOK}.IsActorFiltered": ["Return FUActorFilters && FUActorFilters.Find(_FilteredRef) >= 0"],
    f"{HOOK}.ActorFilterMatch": body("""
        If !FUActorFilters || FUActorFilters.Length == 0
            Return True
        EndIf
        Int i = 0
        While _ActorList && i < _ActorList.Length
            If FUActorFilters.Find(_ActorList[i]) >= 0
                Return True
            EndIf
            i += 1
        EndWhile
        Return False
    """),
    f"{HOOK}.AddTagFilter": body("""
        If _FilteredTag != "" && (!FUTagFilters || FUTagFilters.Find(_FilteredTag) < 0)
            FUTagFilters = sslUtility.PushString(_FilteredTag, FUTagFilters)
        EndIf
    """),
    f"{HOOK}.RemoveTagFilter": body("""
        If !FUTagFilters
            Return
        EndIf
        Int i = FUTagFilters.Find(_FilteredTag)
        If i >= 0
            FUTagFilters[i] = ""
            FUTagFilters = sslUtility.ClearEmpty(FUTagFilters)
        EndIf
    """),
    f"{HOOK}.ClearAllTagFilters": ["FUTagFilters = None"],
    f"{HOOK}.GetFilteredTags": ["Return FUTagFilters"],
    f"{HOOK}.IsTagFiltered": ["Return FUTagFilters && FUTagFilters.Find(_FilteredTag) >= 0"],
    f"{HOOK}.TagFilterMatch": body("""
        If !FUTagFilters || FUTagFilters.Length == 0
            Return True
        EndIf
        Int i = 0
        While _TagList && i < _TagList.Length
            If FUTagFilters.Find(_TagList[i]) >= 0
                Return True
            EndIf
            i += 1
        EndWhile
        Return False
    """),
    f"{HOOK}.CanRunHook": ["Return ActorFilterMatch(_ActorList) && TagFilterMatch(_TagList)"],

    f"{NHOOK}.Register": [f"{I}.RegisterHook(Self, True)"],
    f"{NHOOK}.Unregister": [f"{I}.RegisterHook(Self, False)"],
    f"{NHOOK}.IsLocked": [f'Return akThread && {I}.ThreadGetVar(akThread.GetThreadID(), {I}.HookKey(Self)) == "1"'],
    f"{NHOOK}.SetLocked": body(f"""
        If !akThread
            Return
        EndIf
        If abLocked
            {I}.ThreadSetVar(akThread.GetThreadID(), {I}.HookKey(Self), "1")
        Else
            {I}.ThreadSetVar(akThread.GetThreadID(), {I}.HookKey(Self), "")
        EndIf
    """),
}

INERT = {
    f"{M}.{n}" for n in (
        "DisableRagdollEnd", "DisablePathToCenter", "ForcePathToCenter", "SetStartAnimationEvent", "SetEndAnimationEvent",
        "SetLeadAnimations", "GetLeadAnimations", "ClearLeadAnimations", "DisableLeadIn", "SetLeadInScenes",
        "ClearLeadInScenes", "EndLeadIn", "SetTimers", "CenterOnObject", "CenterOnCoords", "Action", "HookAnimationStarting",
        "HookAnimationPrepare", "HookStageStart", "HookStageEnd", "HookAnimationEnding", "HookAnimationEnd", "SyncEvent",
        "SyncEventDone", "UpdateAdjustKey", "RemoveFade", "ApplyFade", "ResolveTimers", "SetTID", "InitShares", "FireAction",
        "EndAction", "SyncDone", "RefreshDone", "PrepareDone", "ResetDone", "StripDone", "OrgasmDone", "StartupDone",
        "EnableHotkeys", "RealignActors", "SetPathingFlag", "SetActorMouthForcedOpen", "ModEnjoymentMult",
        "SetConfigsVRIK", "ContinueSetup", "UndressAndStripActors", "CreateInstance", "BeginActorRecovery",
        "BeginPlayerDialogueWait", "BeginPlayerSheatheWait", "ResetStage", "StartStage", "ReStartTimer",
        "ConfigureStageTimer", "UpdateTimer", "PauseTimer", "OnSceneResetBySearch", "PlayStageAnimations",
        "OnAnimationSyncFailed", "OnNativeActorsPrepared", "OnFixedLengthStageComplete", "AdvanceFromTimer",
        "OnAnimationSynchronized", "AdvanceScene", "SelectNextStage", "SetNextPermutation", "UpdatePlacement",
        "RestartFixedLengthTimer", "AdjustFixedLengthTimer", "SetFixedLengthTimerPaused", "ConsumeFixedLengthTimerExpiration",
        "IsCollisionRegistered", "UnregisterCollision", "HasActiveInteractionAllImpl", "HasActiveInteractionAnyImpl",
        "GetPartnerByInteractionTypeImpl", "GetPartnersByInteractionTypeImpl", "GetInteractionVelocityImpl",
        "OnNativeActorRecoveryComplete", "OnPlayerDialogueComplete", "BeginAliasPreparation", "OnPlayerSheatheComplete",
        "FinishPreparation", "AnimationStart", "SortAliasesToPositions", "GetAliasSound", "GetAliasOrgasmSound",
        "CalcPathingTargetDistance", "UpdateAnimatingActorMovement", "MoveActorsAwayFromPlayer", "AddExperience",
        "UpdateStatistics", "RequestStatisticUpdate", "UpdateEncounters", "UpdateAllEncounters", "TryInitSceneHUD",
        "TryCloseSceneHUD", "RefreshPropertiesSceneHUD", "InitSceneHUDImpl", "DestroySceneHUDImpl", "SetFocusSceneHUDImpl",
        "UpdateMenuTimerDisplay", "OnStageChangedUpdateHUD", "EnjBarsChangeHighlightedPartner", "OpenStageSelectMenuImpl",
        "SetVisibilitySceneGraphImpl", "InitCumFX", "ApplyCumFX", "RunHook", "DestroyInstance", "CancelPendingAnimations",
        "CalcInteractionFactor", "CalcInterVelocityFactor", "CheckActiveHomoTypes", "ThreadWaitsForOrgasm",
        "FindSimilarSceneStage", "CheckSpecificStageTags", "GetSchlongSizeTierImpl", "GameRaiseEnjoyment", "GameHoldback",
        "ProcessEnjGameArg", "OnRaiseEnjAttemptResult", "EnjBasedSkipToLastStage", "UpdateBaseSpeed",
        "CalcInstThreadAnimSpeed", "UpdateAnimationSpeed", "SetAnimationPlaybackSpeed", "LogRedundant", "StopTranslations",
        "StartTranslations", "SetBonuses", "RecordSkills",
    )
} | {
    f"{C}.{n}" for n in (
        "ResolveTimers", "UpdateTimer", "EndLeadIn", "RecordSkills", "SetBonuses", "EnableHotkeys", "DisableHotkeys",
        "PlayStageAnimations", "ChangePositions", "AdjustForward", "AdjustSideways", "AdjustUpward", "RotateScene",
        "AdjustSchlong", "AdjustChange", "RestoreOffsets", "MoveScene", "RealignActors", "MoveActors", "ResetPositions",
        "PlayHotkeyFX", "InitHotkeys", "RegisterHotkeys", "UnregisterHotkeys", "ToggleVisibilitySceneHUD",
        "ToggleFocusSceneHUD", "ToggleVisibilitySceneGraph", "CycleTargetPartner", "SelectTargetPartner",
        "UpdateTargetPartner", "UpdateAnnotations", "GetOffsetIdx", "SetSceneOffset", "SetStageOffset", "RegisterGesture",
        "UnregisterGesture", "EnableGesturesVR", "DisableGesturesVR", "VRHandleGesture", "CyclePOVModesVR",
        "AdjustCoordinate",
    )
} | {
    f"{SLOTS}.{n}" for n in ("Setup", "InstallSlots")
} | {
    f"{LIB}.Setup",
} | {
    f"{HOOK}.{n}" for n in (
        "AnimationStarting", "AnimationPrepare", "StageStart", "StageEnd", "AnimationEnding", "AnimationEnd",
        "OnStartUp", "OnAnimationStarting", "OnStageStart", "OnStageEnd", "OnAnimationEnd",
    )
} | {
    f"{NHOOK}.{n}" for n in ("OnAnimationStarting", "OnStageStart", "OnStageEnd", "OnAnimationEnd")
} | {
    f"{SL}.{n}" for n in ("SetConfigsVRIK", "ModEnjoymentMult", "SetPathingFlag")
}

STATES = ("Making", "Prepare", "Animating", "Ending")

EXTRA = {
    M: [
        "sslBaseAnimation[] Property FUAnims Auto Hidden",
        "sslBaseAnimation[] Property FUForced Auto Hidden",
        "",
    ],
    C: ["Auto State Unlocked", "EndState", ""] + [line for name in STATES for line in (f"State {name}", "EndState", "")],
    HOOK: [
        "Actor[] FUActorFilters",
        "String[] FUTagFilters",
        "",
        "Event OnInit()",
        "\tSexLabInterface.RegisterHook(Self, True)",
        "\tOnStartUp()",
        "EndEvent",
        "",
    ],
}

FUNCTIONS[f"{M}.SetEnjoyment"] = ["If ActorRef", "\tOActor.SetExcitement(ActorRef, aiSet as Float)", "EndIf"]
FUNCTIONS[f"{M}.AdjustEnjoyment"] = ["If ActorRef", "\tOActor.ModifyExcitement(ActorRef, AdjustBy as Float)", "EndIf"]


def _param_names(params):
    names = []
    for part in params.split(","):
        part = part.split("=")[0].strip()
        if part:
            names.append(part.split()[-1])
    return names


def finish(contract_path, other):
    contract = json.loads(Path(contract_path).read_text(encoding="utf-8"))
    known = {k.lower() for k in list(FUNCTIONS) + list(other)}
    model = {f["name"].lower(): f for f in contract[M]["functions"]}
    for f in contract[SL]["functions"]:
        key = f"{SL}.{f['name']}"
        if key.lower() in known or key in INERT or f["name"].lower() not in model:
            continue
        call = f"(Self as sslThreadModel).{f['name']}({', '.join(_param_names(f['params']))})"
        FUNCTIONS[key] = [f"Return {call}" if f["return"] else call]
    for f in contract[C]["functions"]:
        key = f"{C}.{f['name']}"
        mkey = f"{M}.{f['name']}"
        if key.lower() in known or key in INERT or f["name"].lower() not in model:
            continue
        if mkey.lower() in known or mkey in FUNCTIONS:
            call = f"Parent.{f['name']}({', '.join(_param_names(f['params']))})"
            FUNCTIONS[key] = [f"Return {call}" if f["return"] else call]
