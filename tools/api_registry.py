from api_helpers import body

AS = "sslAnimationSlots"
CS = "sslCreatureAnimationSlots"
BA = "sslBaseAnimation"
BO = "sslBaseObject"
AF = "sslAnimationFactory"
R = "SexlabRegistry"
F = "SexLabFramework"
I = "SexLabInterface"


def find(count, tags, suppress, require, race='""', males="-1", females="-1", creatures="0"):
    return [f"Return {I}.FindAnims({count}, {tags}, {suppress}, {require}, {race}, {males}, {females}, {creatures})"]


def ids_to_proxies(expr):
    return [f'Return {I}.ProxiesFor({expr}, "", "", True)']


def proxy_of(id_expr):
    return body(f"""
        String sceneId = {id_expr}
        If sceneId == ""
            Return None
        EndIf
        Return {I}.MakeSceneProxy(sceneId, "", "", True)
    """)


def bool_any_sex(sex_values, id_="asID", n="n"):
    cond = " || ".join(f"s == {v}" for v in sex_values)
    return body(f"""
        Int s = {I}.ScenePositionSex({id_}, {n})
        Return {cond}
    """)


def annotation(prefix_expr):
    return prefix_expr


FUNCTIONS = {
    f"{AS}.GetByTags": find("ActorCount", "Tags", "TagsSuppressed", "RequireAll"),
    f"{AS}.GetByCommonTags": find("ActorCount", 'sslUtility.MakeArgs(",", CommonTags, Tags)', "TagsSuppressed", "RequireAll"),
    f"{AS}.GetByType": body(f"""
        String tags = ""
        If Aggressive
            tags = "Aggressive"
        EndIf
        Return {I}.FindAnims(ActorCount, tags, "", True, "", Males, Females, 0)
    """),
    f"{AS}.PickByActors": body(f"""
        If !Positions
            Return None
        EndIf
        String tags = ""
        If Aggressive
            tags = "Aggressive"
        EndIf
        Int creatures = {I}.CountGender(Positions, 2)
        Return {I}.FindAnims(Positions.Length, tags, "", True, {I}.CreatureKeyOf(Positions), {I}.CountGender(Positions, 0), {I}.CountGender(Positions, 1), creatures)
    """),
    f"{AS}.GetByDefault": ["Return GetByDefaultTags(Males, Females, IsAggressive, UsingBed, RestrictAggressive, \"\", \"\", True)"],
    f"{AS}.GetByDefaultTags": body(f"""
        String wanted = Tags
        String blocked = TagsSuppressed
        If IsAggressive
            wanted = sslUtility.MakeArgs(",", wanted, "Aggressive")
        ElseIf RestrictAggressive
            blocked = sslUtility.MakeArgs(",", blocked, "Aggressive")
        EndIf
        Return {I}.FindAnims(Males + Females, wanted, blocked, RequireAll, "", Males, Females, 0)
    """),
    f"{AS}.GetBySlot": proxy_of(f"{I}.SceneIdAt(index)"),
    f"{AS}.GetByName": proxy_of(f"{I}.SceneByName(FindName)"),
    f"{AS}.GetbyRegistrar": proxy_of(f"{I}.SceneByName(Registrar)"),
    f"{AS}.FindByRegistrar": [f"Return {I}.SceneIndexOf({I}.SceneByName(Registrar))"],
    f"{AS}.FindByName": [f"Return {I}.SceneIndexOf({I}.SceneByName(FindName))"],
    f"{AS}.IsRegistered": [f'Return {I}.SceneByName(Registrar) != ""'],
    f"{AS}.Register": [f"Return {I}.SceneIndexOf({I}.SceneByName(Registrar))"],
    f"{AS}.GetList": body(f"""
        String out = ""
        Int i = 0
        While Valid && i < Valid.Length
            If Valid[i]
                out = {I}.CsvAppend(out, {I}.SceneIdAt(i))
            EndIf
            i += 1
        EndWhile
        Return {I}.ProxiesFor(StringUtil.Split(out, ","), "", "", True)
    """),
    f"{AS}.GetNames": ["Return sslUtility.GetAnimationNames(SlotList)"],
    f"{AS}.CountTag": body("""
        String[] wanted = sslUtility.ArgString(Tags)
        Int count = 0
        Int i = 0
        While Anims && i < Anims.Length
            If Anims[i] && Anims[i].HasOneTag(wanted)
                count += 1
            EndIf
            i += 1
        EndWhile
        Return count
    """),
    f"{AS}.GetCount": [f'Return {I}.SceneCount(-1, "", "", True, "", 0)'],
    f"{AS}.FindFirstTagged": body(f"""
        String[] ids = {I}.SceneIds(-1, Tags, "", False, "", -1, -1, 0, 1)
        If ids.Length == 0
            Return -1
        EndIf
        Return {I}.SceneIndexOf(ids[0])
    """),
    f"{AS}.CountTagUsage": [f'Return {I}.SceneCount(-1, Tags, "", False, "", 0)'],
    f"{AS}.GetAllTags": [f"Return {I}.SceneAllTags(ActorCount, False, True)"],
    f"{AS}.ValidateCache": ["Return True"],
    f"{AS}.IsCached": ["Return False"],
    f"{AS}.CheckCache": ["Return None"],
    f"{AS}.GetCacheSlot": ["Return None"],
    f"{AS}.OldestCache": ["Return 0"],
    f"{AS}.CacheInfo": ['Return ""'],
    f"{AS}.PageCount": body(f"""
        If perpage <= 0
            Return 1
        EndIf
        Return ({I}.SceneTotal() + perpage - 1) / perpage
    """),
    f"{AS}.FindPage": body(f"""
        Int index = {I}.SceneIndexOf({I}.SceneByName(Registrar))
        If index < 0 || perpage <= 0
            Return -1
        EndIf
        Return index / perpage + 1
    """),
    f"{AS}.GetSlotNames": body(f"""
        String[] out = Utility.CreateStringArray(0)
        Int start = (page - 1) * perpage
        Int i = start
        While i < start + perpage && i < {I}.SceneTotal()
            out = sslUtility.PushString({I}.SceneName({I}.SceneIdAt(i)), out)
            i += 1
        EndWhile
        Return out
    """),
    f"{AS}.GetSlots": body(f"""
        String ids = ""
        Int start = (page - 1) * perpage
        Int i = start
        While i < start + perpage && i < {I}.SceneTotal() && i < start + 128
            ids = {I}.CsvAppend(ids, {I}.SceneIdAt(i))
            i += 1
        EndWhile
        Return {I}.ProxiesFor(StringUtil.Split(ids, ","), "", "", True)
    """),
    f"{AS}.RegisterAnimation": [f'Return {I}.MakeRequest(0, "", "", True)'],
    f"{AS}.UnregisterAnimation": body(f"""
        String id = {I}.SceneByName(Registrar)
        If id == ""
            Return False
        EndIf
        {I}.SetSceneEnabled(id, False)
        Return True
    """),
    f"{AS}.IsSuppressed": body(f"""
        String id = {I}.SceneByName(Registrar)
        Return id != "" && !{I}.SceneEnabled(id)
    """),
    f"{AS}.NeverRegister": [f"{I}.SetSceneEnabled({I}.SceneByName(Registrar), False)"],
    f"{AS}.AllowRegister": [f"{I}.SetSceneEnabled({I}.SceneByName(Registrar), True)"],
    f"{AS}.ClearSuppressed": ["Return 0"],
    f"{AS}.GetDisabledCount": ["Return 0"],
    f"{AS}.GetSuppressedCount": ["Return 0"],
    f"{AS}.SuppressDisabled": ["Return 0"],
    f"{AS}.GetSuppressedList": ["Return Utility.CreateStringArray(0)"],
    f"{AS}.GetTagCache": [f"Return {I}.SceneAllTags(-1, False, True)"],
    f"{AS}.HasTagCache": [f'Return {I}.SceneCount(-1, Tag, "", True, "", 0) > 0'],
    f"{AS}.Log": ['Debug.Trace("[SexLab] AnimSlots: " + msg)'],
    f"{AS}.TestSlots": ["Return True"],
    f"{AS}.RemoveTagged": ["Return sslUtility.RemoveTaggedAnimations(Anims, sslUtility.ArgString(Tags))"],
    f"{AS}.MergeLists": ["Return sslUtility.MergeAnimationLists(List1, List2)"],
    f"{AS}.FindTagged": ["Return sslUtility.FindTaggedAnimations(Anims, sslUtility.ArgString(Tags))"],
    f"{AS}.CreateProxyArray": body(f"""
        Int creatures = 0
        If aiOnlyCreatures > 0
            creatures = -1
        EndIf
        Return {I}.SceneIds(-1, asTags, "", True, "", -1, -1, creatures, aiReturnSize)
    """),
    f"{AS}.GetAllPackages": ["Return Utility.CreateStringArray(0)"],
    f"{AS}.GetByTagsImpl": [f'Return {I}.SceneIds(aiActorCount, {I}.JoinStrings(asTags), "", True, "", -1, -1, 0, 32)'],
    f"{AS}.GetByTypeImpl": [f'Return {I}.SceneIds(aiActorCount, {I}.JoinStrings(asTags), "", True, "", aiMales, aiFemales, 0, 32)'],
    f"{AS}.PickByActorsImpl": [f'Return {I}.SceneIds(akActors.Length, {I}.JoinStrings(asTags), "", True, {I}.CreatureKeyOf(akActors), -1, -1, {I}.CountGender(akActors, 2), 32)'],
    f"{AS}.GetSetAnimation": [f'Return {I}.MakeSceneProxy(asScene, "", "", True)'],
    f"{AS}.AsBaseAnimation": ids_to_proxies("asSceneIDs"),
    f"{AS}.GetCrtSpecifier": ["Return 0"],

    f"{CS}.GetRaceKeyByID": [f"Return {I}.RaceKey({I}.RaceByEditorID(RaceID))"],
    f"{CS}.AddRaceID": [f"{I}.AddRaceKey({I}.RaceByEditorID(RaceID), RaceKey)"],
    f"{CS}.HasRaceID": [f"Return {I}.RaceKey({I}.RaceByEditorID(RaceID)) == RaceKey"],
    f"{CS}.HasRaceKey": [f"Return {I}.AllRaceKeys().Find(RaceKey) >= 0"],
    f"{CS}.ClearRaceKey": ["Return False"],
    f"{CS}.HasRaceIDType": [f'Return {I}.RaceKey({I}.RaceByEditorID(RaceID)) != ""'],
    f"{CS}.GetAllRaceIDs": body(f"""
        Race[] races = {I}.RacesForKey(RaceKey)
        String[] out = Utility.CreateStringArray(races.Length)
        Int i = 0
        While i < races.Length
            out[i] = {I}.RaceEditorID(races[i])
            i += 1
        EndWhile
        Return out
    """),
    f"{CS}.GetAllRaces": [f"Return {I}.RacesForKey(RaceKey)"],
    f"{CS}.GetRaceByEditorID": [f"Return {I}.RaceByEditorID(asEditorID)"],
    f"{CS}.GetByRace": find("ActorCount", '""', '""', "True", f"{I}.RaceKey(RaceRef)", creatures="-1"),
    f"{CS}.GetByRaceTags": find("ActorCount", "Tags", "TagsSuppressed", "RequireAll", f"{I}.RaceKey(RaceRef)", creatures="-1"),
    f"{CS}.GetByRaceKey": find("ActorCount", '""', '""', "True", "RaceKey", creatures="-1"),
    f"{CS}.GetByRaceKeyTags": find("ActorCount", "Tags", "TagsSuppressed", "RequireAll", "RaceKey", creatures="-1"),
    f"{CS}.GetByCreatureActors": find("ActorCount", '""', '""', "True", f"{I}.CreatureKeyOf(Positions)", creatures=f"{I}.CountGender(Positions, 2)"),
    f"{CS}.GetByCreatureActorsTags": find("ActorCount", "Tags", "TagsSuppressed", "RequireAll", f"{I}.CreatureKeyOf(Positions)", creatures=f"{I}.CountGender(Positions, 2)"),
    f"{CS}.GetByRaceGenders": find("ActorCount", '""', '""', "True", f"{I}.RaceKey(RaceRef)", creatures="MaleCreatures + FemaleCreatures"),
    f"{CS}.GetByRaceGendersTags": find("ActorCount", "Tags", "TagsSuppressed", "RequireAll", f"{I}.RaceKey(RaceRef)", creatures="MaleCreatures + FemaleCreatures"),
    f"{CS}.FilterCreatureGenders": ["Return Anims"],
    f"{CS}.RaceHasAnimation": [f'Return {I}.SceneCount(ActorCount, "", "", True, {I}.RaceKey(RaceRef), -1) > 0'],
    f"{CS}.RaceKeyHasAnimation": [f'Return {I}.SceneCount(ActorCount, "", "", True, RaceKey, -1) > 0'],
    f"{CS}.HasCreature": [f'Return ActorRef && {I}.RaceKey(ActorRef.GetLeveledActorBase().GetRace()) != ""'],
    f"{CS}.HasRace": [f'Return {I}.RaceKey(RaceRef) != ""'],
    f"{CS}.AllowedCreature": [f'Return {I}.RaceKey(RaceRef) != ""'],
    f"{CS}.AllowedCreatureCombination": body(f"""
        String a = {I}.RaceKey(RaceRef1)
        Return a != "" && a == {I}.RaceKey(RaceRef2)
    """),
    f"{CS}.AllowedRaceKeyCombination": body("""
        Int i = 0
        While Keys1 && i < Keys1.Length
            If Keys2 && Keys2.Find(Keys1[i]) >= 0
                Return True
            EndIf
            i += 1
        EndWhile
        Return False
    """),
    f"{CS}.HasAnimation": [f'Return {I}.SceneCount(-1, "", "", True, {I}.RaceKey(RaceRef), -1) > 0'],
    f"{CS}.GetByRaceKeyTagsImpl": [f'Return {I}.SceneIds(aiActorCount, {I}.JoinStrings(asTags), "", True, asRaceKey, -1, -1, -1, 32)'],
    f"{CS}.GetByCreatureActorsTagsImpl": [f'Return {I}.SceneIds(aiActorCount, {I}.JoinStrings(asTags), "", True, {I}.CreatureKeyOf(akCreatures), -1, -1, -1, 32)'],
    f"{CS}.GetByRaceGendersTagsImpl": [f'Return {I}.SceneIds(aiActorCount, {I}.JoinStrings(asTags), "", True, asRaceKey, -1, -1, aiMaleCrt + aiFemaleCrt, 32)'],
    f"{CS}.GetCrtSpecifier": ["Return 1"],

    f"{F}.GetCreatureAnimationsByRace": find("ActorCount", '""', '""', "True", f"{I}.RaceKey(RaceRef)", creatures="-1"),
    f"{F}.GetCreatureAnimationsByRaceTags": find("ActorCount", "Tags", "TagSuppress", "RequireAll", f"{I}.RaceKey(RaceRef)", creatures="-1"),
    f"{F}.GetCreatureAnimationsByRaceGenders": find("ActorCount", '""', '""', "True", f"{I}.RaceKey(RaceRef)", creatures="MaleCreatures + FemaleCreatures"),
    f"{F}.GetCreatureAnimationsByRaceGendersTags": find("ActorCount", "Tags", "TagSuppress", "RequireAll", f"{I}.RaceKey(RaceRef)", creatures="MaleCreatures + FemaleCreatures"),
    f"{F}.GetCreatureAnimationsByRaceKey": find("ActorCount", '""', '""', "True", "RaceKey", creatures="-1"),
    f"{F}.GetCreatureAnimationsByRaceKeyTags": find("ActorCount", "Tags", "TagSuppress", "RequireAll", "RaceKey", creatures="-1"),
    f"{F}.GetCreatureAnimationsByActors": find("ActorCount", '""', '""', "True", f"{I}.CreatureKeyOf(Positions)", creatures=f"{I}.CountGender(Positions, 2)"),
    f"{F}.GetCreatureAnimationsByActorsTags": find("ActorCount", "Tags", "TagSuppress", "RequireAll", f"{I}.CreatureKeyOf(Positions)", creatures=f"{I}.CountGender(Positions, 2)"),
    f"{F}.GetCreatureAnimationsByTags": find("ActorCount", "Tags", "TagSuppress", "RequireAll", creatures="-1"),
    f"{F}.GetCreatureAnimationByName": proxy_of(f"{I}.SceneByName(FindName)"),
    f"{F}.GetCreatureAnimationByRegistry": proxy_of(f"{I}.SceneByName(Registry)"),
    f"{F}.HasCreatureRaceAnimation": [f'Return {I}.SceneCount(ActorCount, "", "", True, {I}.RaceKey(CreatureRace), -1) > 0'],
    f"{F}.HasCreatureRaceKeyAnimation": [f'Return {I}.SceneCount(ActorCount, "", "", True, RaceKey, -1) > 0'],
    f"{F}.HasCreatureAnimation": [f'Return {I}.SceneCount(-1, "", "", True, {I}.RaceKey(CreatureRace), -1) > 0'],
    f"{F}.AllowedCreature": [f'Return {I}.RaceKey(CreatureRace) != ""'],
    f"{F}.AllowedCreatureCombination": body(f"""
        String a = {I}.RaceKey(CreatureRace)
        Return a != "" && a == {I}.RaceKey(CreatureRace2)
    """),
    f"{F}.CountCreatureTagUsage": [f'Return {I}.SceneCount(-1, Tags, "", False, "", -1) - {I}.SceneCount(-1, Tags, "", False, "", 0)'],
    f"{F}.GetAllCreatureAnimationTags": [f"Return {I}.SceneAllTags(ActorCount, True, False)"],
    f"{F}.GetAllBothAnimationTags": [f"Return {I}.SceneAllTags(ActorCount, True, True)"],
    f"{F}.RegisterCreatureAnimation": [f'Return {I}.MakeRequest(0, "", "", True)'],
    f"{F}.RemoveRegisteredCreatureAnimation": body(f"""
        String id = {I}.SceneByName(Registrar)
        If id == ""
            Return False
        EndIf
        {I}.SetSceneEnabled(id, False)
        Return True
    """),

    f"{BA}.ActorCount": [f"Return {I}.ProxyActorCount(RequestID)"],
    f"{BA}.GetGender": [f"Return {I}.ProxyGender(RequestID, Position)"],
    f"{BA}.MalePosition": [f"Return {I}.ProxyGender(RequestID, Position) == 0"],
    f"{BA}.FemalePosition": [f"Return {I}.ProxyGender(RequestID, Position) == 1"],
    f"{BA}.CreaturePosition": [f"Return {I}.ProxyGender(RequestID, Position) >= 2"],
    f"{BA}.MatchGender": body(f"""
        Int g = {I}.ProxyGender(RequestID, Position)
        Return g == Gender || g < 0
    """),
    f"{BA}.FemaleCount": [f"Return {I}.CountProxyGender(RequestID, 1)"],
    f"{BA}.MaleCount": [f"Return {I}.CountProxyGender(RequestID, 0)"],
    f"{BA}.IsSexual": ['Return !HasTag("Foreplay") && !HasTag("LeadIn")'],
    f"{BA}.HasActorRace": [f"Return ActorRef && HasRace(ActorRef.GetLeveledActorBase().GetRace())"],
    f"{BA}.HasRace": body(f"""
        String wanted = {I}.RaceKey(RaceRef)
        Int i = 0
        While i < ActorCount()
            String found = {I}.ProxyRaceKey(RequestID, i)
            If (wanted == "" && found == "") || (wanted != "" && found == wanted)
                Return True
            EndIf
            i += 1
        EndWhile
        Return False
    """),
    f"{BA}.HasRaceID": [f"Return HasRace({I}.RaceByEditorID(RaceID))"],
    f"{BA}.HasValidRaceKey": ["Return CountValidRaceKey(RaceKeys) > 0"],
    f"{BA}.CountValidRaceKey": body(f"""
        Int count = 0
        Int i = 0
        While RaceKeys && i < RaceKeys.Length
            If GetRaceTypes().Find(RaceKeys[i]) >= 0
                count += 1
            EndIf
            i += 1
        EndWhile
        Return count
    """),
    f"{BA}.IsPositionRace": [f"Return {I}.ProxyRaceKey(RequestID, Position) == RaceKey"],
    f"{BA}.HasPostionRace": [f"Return RaceKeys && RaceKeys.Find({I}.ProxyRaceKey(RequestID, Position)) >= 0"],
    f"{BA}.GetRaceTypes": body(f"""
        String[] out = Utility.CreateStringArray(0)
        Int i = 0
        While i < ActorCount()
            String found = {I}.ProxyRaceKey(RequestID, i)
            If found != "" && out.Find(found) < 0
                out = sslUtility.PushString(found, out)
            EndIf
            i += 1
        EndWhile
        Return out
    """),
    f"{BA}.GetRaceIDs": body(f"""
        String[] keys = GetRaceTypes()
        String[] out = Utility.CreateStringArray(0)
        Int k = 0
        While k < keys.Length
            Race[] races = {I}.RacesForKey(keys[k])
            Int i = 0
            While i < races.Length
                out = sslUtility.PushString({I}.RaceEditorID(races[i]), out)
                i += 1
            EndWhile
            k += 1
        EndWhile
        Return out
    """),
    f"{BA}.IsInterspecies": body(f"""
        Bool human = False
        Bool creature = False
        Int i = 0
        While i < ActorCount()
            If {I}.ProxyRaceKey(RequestID, i) == ""
                human = True
            Else
                creature = True
            EndIf
            i += 1
        EndWhile
        Return human && creature
    """),
    f"{BA}.GenderTag": body("""
        String out = ""
        Int i = 0
        While i < count
            out += gender
            i += 1
        EndWhile
        Return out
    """),
    f"{BA}.GetGenderString": body("""
        If Gender == 1
            Return "F"
        ElseIf Gender >= 2
            Return "C"
        EndIf
        Return "M"
    """),
    f"{BA}.GetGenderTag": body(f"""
        Int f = {I}.CountProxyGender(RequestID, 1)
        Int m = {I}.CountProxyGender(RequestID, 0)
        Int c = ActorCount() - f - m
        If Reverse
            Return SexLabUtil.GetReverseGenderTag(f, m, c)
        EndIf
        Return SexLabUtil.GetGenderTag(f, m, c)
    """),
    f"{BA}.CheckByTags": ["Return (ActorCount <= 0 || Self.ActorCount() == ActorCount) && TagSearch(Search, Suppress, RequireAll)"],
    f"{BA}.AsSceneIDs": body(f"""
        Int n = 0
        If akAnimations
            n = akAnimations.Length
        EndIf
        String[] out = Utility.CreateStringArray(n)
        Int i = 0
        While i < n
            If akAnimations[i]
                out[i] = {I}.ProxyScene(akAnimations[i].RequestID)
            EndIf
            i += 1
        EndWhile
        Return out
    """),
    f"{BA}.GetSceneID": [f"Return {I}.ProxyScene(RequestID)"],
    f"{BA}.GetCumID": [f"Return {I}.ProxyCum(RequestID, Position)"],
    f"{BA}.GetCumSource": ["Return -1"],
    f"{BA}.IsCumSource": ["Return False"],
    f"{BA}.IsSilent": ["Return False"],
    f"{BA}.UseOpenMouth": ["Return False"],
    f"{BA}.UseStrapon": ["Return False"],
    f"{BA}._GetEnabled": [f'Return {I}.ProxyScene(RequestID) == "" || {I}.SceneEnabled({I}.ProxyScene(RequestID))'],
    f"{BA}._SetEnabled": [f"{I}.SetSceneEnabled({I}.ProxyScene(RequestID), aSet)"],
    f"{BA}._GetName": ["Return Name"],
    f"{BA}._GetTags": ["Return GetTags()"],
    f"{BA}._SetTags": ["Parent._SetTags(asSet)"],
    f"{BA}.AddTag": body(f"""
        If {I}.AnimIsRegistered(RequestID)
            Return {I}.AnimSetTag(RequestID, Tag, True)
        EndIf
        Return Parent.AddTag(Tag)
    """),
    f"{BA}.RemoveTag": body(f"""
        If {I}.AnimIsRegistered(RequestID)
            Return {I}.AnimSetTag(RequestID, Tag, False)
        EndIf
        Return Parent.RemoveTag(Tag)
    """),
    f"{BA}.GetMaxDepth": [f"Return {I}.ProxyStageCount(RequestID)"],
    f"{BA}.GetGendersA": body(f"""
        Int[] out = Utility.CreateIntArray(ActorCount())
        Int i = 0
        While i < out.Length
            out[i] = {I}.ProxyGender(RequestID, i)
            i += 1
        EndWhile
        Return out
    """),
    f"{BA}.GetRunTime": ["Return 0.0"],
    f"{BA}.GetRunTimeLeadIn": ["Return 0.0"],
    f"{BA}.GetRunTimeAggressive": ["Return 0.0"],
    f"{BA}.HasTimer": ["Return False"],
    f"{BA}.GetTimer": ["Return 0.0"],
    f"{BA}.GetTimersRunTime": ["Return 0.0"],
    f"{BA}.AddPosition": body(f"""
        If {I}.AnimIsRegistered(RequestID)
            Return {I}.AnimAddPosition(RequestID, Gender, "", AddCum)
        EndIf
        Return {I}.ProxyActorCount(RequestID)
    """),
    f"{BA}.AddCreaturePosition": body(f"""
        If !{I}.AnimIsRegistered(RequestID)
            Return {I}.ProxyActorCount(RequestID)
        EndIf
        If Gender == 1
            Gender = 3
        ElseIf Gender != 3
            Gender = 2
        EndIf
        Return {I}.AnimAddPosition(RequestID, Gender, RaceKey, AddCum)
    """),
    f"{BA}.AddPositionStage": [f"{I}.AnimAddStage(RequestID, Position, AnimationEvent)"],
    f"{BA}.FetchPositionStage": [f"Return {I}.AnimStage(RequestID, Position, Stage)"],
    f"{BA}.SetPositionStage": [f"{I}.AnimSetStage(RequestID, Position, Stage, AnimationEvent)"],
    f"{BA}.FetchPosition": body(f"""
        If !{I}.AnimIsRegistered(RequestID)
            Return None
        EndIf
        String[] out = Utility.CreateStringArray(StageCount())
        Int i = 0
        While i < out.Length
            out[i] = {I}.AnimStage(RequestID, Position, i + 1)
            i += 1
        EndWhile
        Return out
    """),
    f"{BA}.FetchStage": body(f"""
        If !{I}.AnimIsRegistered(RequestID)
            Return None
        EndIf
        String[] out = Utility.CreateStringArray(ActorCount())
        Int i = 0
        While i < out.Length
            out[i] = {I}.AnimStage(RequestID, i, Stage)
            i += 1
        EndWhile
        Return out
    """),
    f"{BA}.GetAnimEvents": body(f"""
        Int i = 0
        While AnimEvents && i < AnimEvents.Length && i < ActorCount()
            AnimEvents[i] = {I}.AnimStage(RequestID, i, Stage)
            i += 1
        EndWhile
    """),
    f"{BA}.Save": body(f"""
        If !{I}.AnimIsRegistered(RequestID)
            Return
        EndIf
        String forward = ""
        String backward = ""
        Int n = ActorCount()
        Int i = 0
        While i < n
            String letter = GetGenderString(GetGender(i))
            forward = forward + letter
            backward = letter + backward
            i += 1
        EndWhile
        AddTag(forward)
        AddTag(backward)
        If n > 2
            AddTag(GetGenderTag(False))
            AddTag(GetGenderTag(True))
        EndIf
    """),
    f"{BA}.GetBedOffsets": ["Return Utility.CreateFloatArray(4)"],
    f"{BA}.GetPositionOffsets": ["Return Utility.CreateFloatArray(4)"],
    f"{BA}.GetRawOffsets": ["Return Utility.CreateFloatArray(4)"],
    f"{BA}.PositionOffsets": ["Return Output"],
    f"{BA}.RawOffsets": ["Return Output"],
    f"{BA}.GetEmptyAdjustments": ["Return Utility.CreateFloatArray(4)"],
    f"{BA}.GetPositionFlags": ["Return Utility.CreateIntArray(6)"],
    f"{BA}.PositionFlags": ["Return Output"],
    f"{BA}.FlagsArray": ["Return Utility.CreateIntArray(6)"],
    f"{BA}.OffsetsArray": ["Return Utility.CreateFloatArray(4)"],

    f"{BO}.GetRawTags": ["Return GetTags()"],
    f"{BO}.AddTag": body("""
        If Tag == "" || HasTag(Tag)
            Return False
        EndIf
        FUTags = sslUtility.PushString(Tag, FUTags)
        Return True
    """),
    f"{BO}.RemoveTag": body("""
        If !FUTags || FUTags.Find(Tag) < 0
            Return False
        EndIf
        FUTags[FUTags.Find(Tag)] = ""
        FUTags = sslUtility.ClearEmpty(FUTags)
        Return True
    """),
    f"{BO}.AddTags": body("""
        Int i = 0
        While TagList && i < TagList.Length
            AddTag(TagList[i])
            i += 1
        EndWhile
    """),
    f"{BO}.SetTags": ["AddTags(sslUtility.ArgString(TagList))"],
    f"{BO}.ToggleTag": body("""
        If HasTag(Tag)
            RemoveTag(Tag)
            Return False
        EndIf
        AddTag(Tag)
        Return True
    """),
    f"{BO}.AddTagConditional": body("""
        If AddTag
            Self.AddTag(Tag)
        Else
            RemoveTag(Tag)
        EndIf
        Return AddTag
    """),
    f"{BO}.ParseTags": body("""
        If RequireAll
            Return HasAllTag(TagList)
        EndIf
        Return HasOneTag(TagList)
    """),
    f"{BO}.TagSearch": body("""
        If Suppress && HasOneTag(Suppress)
            Return False
        EndIf
        Return !TagList || TagList.Length == 0 || ParseTags(TagList, RequireAll)
    """),
    f"{BO}.HasOneTag": body("""
        Int i = 0
        While TagList && i < TagList.Length
            If TagList[i] != "" && HasTag(TagList[i])
                Return True
            EndIf
            i += 1
        EndWhile
        Return False
    """),
    f"{BO}.HasAllTag": body("""
        Int i = 0
        While TagList && i < TagList.Length
            If TagList[i] != "" && !HasTag(TagList[i])
                Return False
            EndIf
            i += 1
        EndWhile
        Return True
    """),
    f"{BO}.Key": ['Return "FU." + Name + "." + type'],
    f"{BO}.Log": ['Debug.Trace("[SexLab] " + Name + " " + Type + ": " + Log)'],
    f"{BO}._GetName": ["Return Name"],
    f"{BO}._SetName": ["FUName = aSet"],
    f"{BO}._GetEnabled": ["Return True"],
    f"{BO}._GetRegistryID": body("""
        sslBaseAnimation anim = Self as sslBaseAnimation
        If anim
            Return SexLabInterface.ProxyScene(anim.RequestID)
        EndIf
        Return Name
    """),
    f"{BO}._GetTags": ["Return GetTags()"],
    f"{BO}._SetTags": ["FUTags = asSet"],

    f"{AF}.Create": proxy_of(f"{I}.SceneIdAt(id)"),
    f"{AF}.RegisterJSON": ["Return None"],
    f"{AF}.ValidateJSON": ["Return False"],
    f"{AF}.StringSFX": ["Return None"],
    f"{AF}.FactoryLog": ['Debug.Trace("[SexLab] AnimationFactory: " + msg)'],

    f"{R}.GetRaceKey": [f"Return GetRaceKeyByRace(akActor.GetLeveledActorBase().GetRace())"],
    f"{R}.GetRaceKeyByRace": body(f"""
        String found = {I}.RaceKey(akRace)
        If found == ""
            Return "Human"
        EndIf
        Return found
    """),
    f"{R}.GetRaceKeyA": [f"Return Utility.CreateStringArray(1, GetRaceKey(akActor))"],
    f"{R}.GetRaceKeyByRaceA": [f"Return Utility.CreateStringArray(1, GetRaceKeyByRace(akRace))"],
    f"{R}.GetRaceID": [f"Return MapRaceKeyToID(GetRaceKey(akActor))"],
    f"{R}.GetRaceIDA": [f"Return Utility.CreateIntArray(1, GetRaceID(akActor))"],
    f"{R}.MapRaceKeyToID": body(f"""
        If asRaceKey == "Human" || asRaceKey == ""
            Return 0
        EndIf
        Int i = {I}.AllRaceKeys().Find(asRaceKey)
        If i < 0
            Return -1
        EndIf
        Return i + 1
    """),
    f"{R}.MapRaceKeyToIDA": [f"Return Utility.CreateIntArray(1, MapRaceKeyToID(asRaceKey))"],
    f"{R}.MapRaceIDToRaceKey": body(f"""
        If aiRaceID == 0
            Return "Human"
        EndIf
        String[] keys = {I}.AllRaceKeys()
        If aiRaceID < 0 || aiRaceID > keys.Length
            Return ""
        EndIf
        Return keys[aiRaceID - 1]
    """),
    f"{R}.MapRaceIDToRaceKeyA": [f"Return Utility.CreateStringArray(1, MapRaceIDToRaceKey(aiRaceID))"],
    f"{R}.GetAllRaceKeys": [f'Return sslUtility.PushString("Human", {I}.AllRaceKeys())'],
    f"{R}.GetSex": body(f"""
        If abIgnoreOverwrite
            Int forced = {I}.GetForcedSex(akActor)
            {I}.SetForcedSex(akActor, -1)
            Int natural = {I}.ActorSex(akActor)
            {I}.SetForcedSex(akActor, forced)
            Return natural
        EndIf
        Return {I}.ActorSex(akActor)
    """),
    f"{R}.LookupScenes": [f"Return LookupScenesA(akPositions, asTags, sslUtility.PushActor(akSubmissive, {I}.ActorsOfSize(0)), aiFurniturePreference, akCenter)"],
    f"{R}.LookupScenesA": body(f"""
        If !akPositions
            Return Utility.CreateStringArray(0)
        EndIf
        Return {I}.SceneIds(akPositions.Length, asTags, "", True, {I}.CreatureKeyOf(akPositions), {I}.CountGender(akPositions, 0), {I}.CountGender(akPositions, 1), {I}.CountGender(akPositions, 2), 64)
    """),
    f"{R}.ValidateScene": [f"Return ValidateSceneA(asSceneID, akPositions, asTags, sslUtility.PushActor(akSubmissive, {I}.ActorsOfSize(0)))"],
    f"{R}.ValidateSceneA": body(f"""
        If !{I}.SceneExists(asSceneID) || !akPositions || {I}.SceneActorCount(asSceneID) != akPositions.Length
            Return False
        EndIf
        String[] tags = sslUtility.ClearEmpty(StringUtil.Split(asTags, ","))
        Int i = 0
        While i < tags.Length
            String tag = sslUtility.Trim(tags[i])
            String head = StringUtil.GetNthChar(tag, 0)
            If head == "-"
                If {I}.SceneHasTag(asSceneID, StringUtil.Substring(tag, 1))
                    Return False
                EndIf
            ElseIf head != "~" && !{I}.SceneHasTag(asSceneID, tag)
                Return False
            EndIf
            i += 1
        EndWhile
        Return True
    """),
    f"{R}.ValidateScenes": [f"Return ValidateScenesA(asSceneIDs, akPositions, asTags, sslUtility.PushActor(akSubmissive, {I}.ActorsOfSize(0)))"],
    f"{R}.ValidateScenesA": body("""
        String[] out = Utility.CreateStringArray(0)
        Int i = 0
        While asSceneIDs && i < asSceneIDs.Length
            If ValidateSceneA(asSceneIDs[i], akPositions, asTags, akSubmissive)
                out = sslUtility.PushString(asSceneIDs[i], out)
            EndIf
            i += 1
        EndWhile
        Return out
    """),
    f"{R}.SortByScene": [f"Return {I}.SceneExists(asScene)"],
    f"{R}.SortBySceneA": [f"Return {I}.SceneExists(asScene)"],
    f"{R}.SortBySceneEx": body(f"""
        Int i = 0
        While asScenes && i < asScenes.Length
            If {I}.SceneExists(asScenes[i])
                Return i
            EndIf
            i += 1
        EndWhile
        Return -1
    """),
    f"{R}.SortBySceneExA": body(f"""
        Int i = 0
        While asScenes && i < asScenes.Length
            If {I}.SceneExists(asScenes[i])
                Return i
            EndIf
            i += 1
        EndWhile
        Return -1
    """),
    f"{R}.GetSceneByName": [f"Return {I}.SceneByName(asName)"],
    f"{R}.SceneExists": [f"Return {I}.SceneExists(asID)"],
    f"{R}.SceneExistA": body(f"""
        String[] out = Utility.CreateStringArray(0)
        Int i = 0
        While asSceneIDs && i < asSceneIDs.Length
            If {I}.SceneExists(asSceneIDs[i])
                out = sslUtility.PushString(asSceneIDs[i], out)
            EndIf
            i += 1
        EndWhile
        Return out
    """),
    f"{R}.StageExists": [f"Return {I}.SceneExists(asStage)"],
    f"{R}.IsSceneEnabled": [f"Return {I}.SceneEnabled(asID)"],
    f"{R}.SetSceneEnabled": [f"{I}.SetSceneEnabled(asID, abEnabled)"],
    f"{R}.GetSceneName": [f"Return {I}.SceneName(asID)"],
    f"{R}.IsCompatibleCenter": body(f"""
        String needed = {I}.SceneFurniture(asID)
        If needed == ""
            Return !akCenter || {I}.FurnitureType(akCenter) == ""
        EndIf
        Return akCenter && {I}.FurnitureIsA(akCenter, needed)
    """),
    f"{R}.IsSceneTag": [f"Return {I}.SceneHasTag(asID, asTag)"],
    f"{R}.IsSceneTagA": body(f"""
        Int i = 0
        While asTags && i < asTags.Length
            If !{I}.SceneHasTag(asID, asTags[i])
                Return False
            EndIf
            i += 1
        EndWhile
        Return True
    """),
    f"{R}.IsStageTag": [f"Return {I}.SceneHasTag(asStage, asTag)"],
    f"{R}.IsStageTagA": body(f"""
        Int i = 0
        While asTags && i < asTags.Length
            If !{I}.SceneHasTag(asStage, asTags[i])
                Return False
            EndIf
            i += 1
        EndWhile
        Return True
    """),
    f"{R}.IsPositionTag": [f"Return {I}.ScenePositionTags(asStage, n).Find({I}.LowerCase(asTag)) >= 0"],
    f"{R}.IsPositionTagA": body(f"""
        String[] tags = {I}.ScenePositionTags(asStage, n)
        Int i = 0
        While asTags && i < asTags.Length
            If tags.Find({I}.LowerCase(asTags[i])) < 0
                Return False
            EndIf
            i += 1
        EndWhile
        Return True
    """),
    f"{R}.GetSceneTags": [f"Return {I}.SceneTags(asID)"],
    f"{R}.GetStageTags": [f"Return {I}.SceneTags(asStage)"],
    f"{R}.GetPositionTags": [f"Return {I}.ScenePositionTags(asStage, n)"],
    f"{R}.GetCommonTags": body(f"""
        If !asIDs || asIDs.Length == 0
            Return Utility.CreateStringArray(0)
        EndIf
        String[] common = {I}.SceneTags(asIDs[0])
        Int i = 1
        While i < asIDs.Length
            String[] next = {I}.SceneTags(asIDs[i])
            Int j = 0
            While j < common.Length
                If common[j] != "" && next.Find(common[j]) < 0
                    common[j] = ""
                EndIf
                j += 1
            EndWhile
            i += 1
        EndWhile
        Return sslUtility.ClearEmpty(common)
    """),
    f"{R}.GetAnimationEvent": ['Return ""'],
    f"{R}.GetAnimationEventA": ["Return Utility.CreateStringArray(0)"],
    f"{R}.GetStartAnimation": ["Return asID"],
    f"{R}.GetNumStages": ["Return 1"],
    f"{R}.GetAllStages": ["Return Utility.CreateStringArray(1, asID)"],
    f"{R}.BranchTo": ['Return ""'],
    f"{R}.GetNumBranches": ["Return 0"],
    f"{R}.GetNodeType": ["Return 0"],
    f"{R}.GetPathMin": ["Return Utility.CreateStringArray(1, asStage)"],
    f"{R}.GetPathMax": ["Return Utility.CreateStringArray(1, asStage)"],
    f"{R}.GetEndingStages": ["Return Utility.CreateStringArray(1, asID)"],
    f"{R}.GetFixedLengthStages": ["Return Utility.CreateStringArray(0)"],
    f"{R}.GetFixedLength": ["Return 0.0"],
    f"{R}.GetClimaxStages": ["Return Utility.CreateStringArray(0)"],
    f"{R}.GetClimaxingActors": ["Return Utility.CreateIntArray(0)"],
    f"{R}.GetActorCount": [f"Return {I}.SceneActorCount(asID)"],
    f"{R}.IsSimilarPosition": [f"Return {I}.ScenePositionSex(asID, n) == {I}.ScenePositionSex(asID, m)"],
    f"{R}.CanFillPosition": body(f"""
        Int wanted = {I}.ScenePositionSex(asID, n)
        Int sex = {I}.ActorSex(akActor)
        If wanted < 0 || sex < 0
            Return False
        ElseIf wanted >= 3
            Return sex >= 3 && {I}.RaceKey(akActor.GetLeveledActorBase().GetRace()) == {I}.ScenePositionRaceKey(asID, n)
        EndIf
        Return sex == wanted || (wanted == 0 && sex == 2) || (wanted == 1 && sex == 2)
    """),
    f"{R}.GetPositionSex": [f"Return {I}.ScenePositionSex(asID, n)"],
    f"{R}.GetPositionSexA": body(f"""
        Int[] out = Utility.CreateIntArray({I}.SceneActorCount(asID))
        Int i = 0
        While i < out.Length
            out[i] = {I}.ScenePositionSex(asID, i)
            i += 1
        EndWhile
        Return out
    """),
    f"{R}.GetIsMalePosition": bool_any_sex([0]),
    f"{R}.GetIsFemalePosition": bool_any_sex([1]),
    f"{R}.GetIsFutaPositon": bool_any_sex([2]),
    f"{R}.GetIsCreaturePositon": bool_any_sex([3, 4]),
    f"{R}.GetIsMaleCreaturePositon": bool_any_sex([3]),
    f"{R}.GetIsFemaleCreaturePositon": bool_any_sex([4]),
    f"{R}.GetRaceKeyPosition": body(f"""
        String found = {I}.ScenePositionRaceKey(asID, n)
        If found == ""
            Return "Human"
        EndIf
        Return found
    """),
    f"{R}.GetRaceKeyPositionA": body(f"""
        String[] out = Utility.CreateStringArray({I}.SceneActorCount(asID))
        Int i = 0
        While i < out.Length
            out[i] = GetRaceKeyPosition(asID, i)
            i += 1
        EndWhile
        Return out
    """),
    f"{R}.GetRaceIDPosition": ["Return MapRaceKeyToID(GetRaceKeyPosition(asID, n))"],
    f"{R}.GetRaceIDPositionA": body(f"""
        Int[] out = Utility.CreateIntArray({I}.SceneActorCount(asID))
        Int i = 0
        While i < out.Length
            out[i] = GetRaceIDPosition(asID, i)
            i += 1
        EndWhile
        Return out
    """),
    f"{R}.GetStripData": ["Return 0"],
    f"{R}.GetStripDataA": [f"Return Utility.CreateIntArray({I}.SceneActorCount(asID))"],
    f"{R}.GetSceneOffset": ["Return Utility.CreateFloatArray(4)"],
    f"{R}.GetSceneOffsetRaw": ["Return Utility.CreateFloatArray(4)"],
    f"{R}.GetStageOffset": ["Return Utility.CreateFloatArray(4)"],
    f"{R}.GetStageOffsetRaw": ["Return Utility.CreateFloatArray(4)"],
    f"{R}.HasSceneAnnotation": [f'Return {I}.GetFormValue({I}.AnnotationStore(), "annot." + {I}.LowerCase(asID) + "." + asTag) != ""'],
    f"{R}.AddSceneAnnotation": [f'{I}.SetFormValue({I}.AnnotationStore(), "annot." + {I}.LowerCase(asID) + "." + asTag, "1")'],
    f"{R}.RemoveSceneAnnotation": [f'{I}.SetFormValue({I}.AnnotationStore(), "annot." + {I}.LowerCase(asID) + "." + asTag, "")'],
    f"{R}.GetSceneAnnotations": [f'Return {I}.GetFormKeys({I}.AnnotationStore(), "annot." + {I}.LowerCase(asID) + ".")'],
    f"{R}.HasPositionAnnotation": [f'Return {I}.GetFormValue({I}.AnnotationStore(), "pannot." + {I}.LowerCase(asID) + "." + n + "." + asTag) != ""'],
    f"{R}.AddPositionAnnotation": [f'{I}.SetFormValue({I}.AnnotationStore(), "pannot." + {I}.LowerCase(asID) + "." + n + "." + asTag, "1")'],
    f"{R}.RemovePositionAnnotation": [f'{I}.SetFormValue({I}.AnnotationStore(), "pannot." + {I}.LowerCase(asID) + "." + n + "." + asTag, "")'],
    f"{R}.GetPositionAnnotations": [f'Return {I}.GetFormKeys({I}.AnnotationStore(), "pannot." + {I}.LowerCase(asID) + "." + n + ".")'],
}

INERT = {
    f"{AS}.{n}" for n in (
        "ClearAnimCache", "CacheAnims", "InvalidateByAnimation", "InvalidateByTags", "InvalidateBySlot", "OutputCacheLog",
        "RegisterSlots", "PreloadCategoryLoaders", "Setup", "ClearTagCache", "DoCache", "SyncBackEnd",
    )
} | {
    f"{CS}.{n}" for n in ("Setup", "RegisterSlots", "RegisterRaces")
} | {
    f"{BA}.{n}" for n in (
        "DataIndex", "StageIndex", "AdjIndex", "OffsetIndex", "FlagIndex", "SetStageTimer", "GetSoundFX", "SetStageSoundFX", "_GetStageAdjustments",
        "GetPositionAdjustments", "_GetAllAdjustments", "GetAllAdjustments", "_HasAdjustments", "HasAdjustments",
        "_PositionOffsets", "SetBedOffsets", "_SetAdjustment", "SetAdjustment", "_GetAdjustment", "GetAdjustment",
        "_UpdateAdjustment", "UpdateAdjustment", "UpdateAdjustmentAll", "AdjustForward", "AdjustSideways", "AdjustUpward",
        "AdjustSchlong", "_ClearAdjustments", "RestoreOffsets", "_CopyAdjustments", "CopyAdjustmentsFrom", "GetLastKey",
        "InitAdjustments", "_GetAdjustKeys", "GetAdjustKeys", "_GetSchlong", "GetSchlong", "SetStageCumID", "SetContent",
        "AddRace", "AddRaceID", "SetRaceKey", "SetPositionRaceKey", "SetRaceIDs",
        "CalcCenterAdjuster", "Initialize", "FlagsSave", "OffsetsSave", "InitArrays", "ExportOffsets", "ImportOffsets",
        "ImportOffsetsDefault", "ExportJSON", "GetStageBounded", "LogRedundant",
    )
} | {
    f"{BO}.{n}" for n in ("MakeEphemeral", "Save", "Initialize", "_SetEnabled", "_SetRegistryID")
} | {
    f"{AF}.{n}" for n in ("PrepareFactory", "PrepareFactoryCreatures", "RegisterAnimation", "Initialize", "RegisterOtherCategories", "RegisterCategory")
} | {
    f"{R}.{n}" for n in (
        "SetSceneOffset", "SetSceneOffsetA", "ResetSceneOffset", "SetStageOffset", "SetStageOffsetA", "ResetStageOffset",
        "ResetStageOffsetA",
    )
}

PROPERTIES = {
    f"{BA}.PositionCount": [f"Return {I}.ProxyActorCount(RequestID)"],
    f"{BA}.IsCreature": ["Return GetRaceTypes().Length > 0"],
    f"{BA}.IsSexual": ['Return !HasTag("Foreplay") && !HasTag("LeadIn")'],
    f"{BA}.IsVaginal": ['Return HasTag("Vaginal")'],
    f"{BA}.IsAnal": ['Return HasTag("Anal")'],
    f"{BA}.IsOral": ['Return HasTag("Oral")'],
    f"{BA}.IsDirty": ['Return HasTag("Dirty")'],
    f"{BA}.IsLoving": ['Return HasTag("Loving")'],
    f"{BA}.IsBedOnly": ['Return HasTag("BedOnly")'],
    f"{BA}.Males": [f"Return {I}.CountProxyGender(RequestID, 0)"],
    f"{BA}.Females": [f"Return {I}.CountProxyGender(RequestID, 1)"],
    f"{BA}.Creatures": [f"Return {I}.ProxyActorCount(RequestID) - {I}.CountProxyGender(RequestID, 0) - {I}.CountProxyGender(RequestID, 1)"],
    f"{BA}.MaleCreatures": [f"Return {I}.CountProxyGender(RequestID, 2)"],
    f"{BA}.FemaleCreatures": [f"Return {I}.CountProxyGender(RequestID, 3)"],
}
