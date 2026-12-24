from api_helpers import body, ladder

BE = "sslBaseExpression"
BV = "sslBaseVoice"
ES = "sslExpressionSlots"
VS = "sslVoiceSlots"
EF = "sslExpressionFactory"
VF = "sslVoiceFactory"
OF = "sslObjectFactory"
SA = "sslSystemAlias"
SC = "sslSystemConfig"
I = "SexLabInterface"
STORE = f"{I}.AnnotationStore()"


def const(value):
    return [f"Return {value}"]


def setting_get(kind, key):
    conv = {"Bool": ' == "1"', "Int": " as Int", "Flt": " as Float", "Str": ""}[kind]
    return [f'Return {I}.GetFormValue({STORE}, "setting." + {key}){conv}']


def setting_set(value_expr, key):
    return [f'{I}.SetFormValue({STORE}, "setting." + {key}, {value_expr})']


FUNCTIONS = {
    f"{BE}.GetModifier": [f"Return {I}.FaceGetModifier(ActorRef, id)"],
    f"{BE}.GetPhoneme": [f"Return {I}.FaceGetPhoneme(ActorRef, id)"],
    f"{BE}.GetExpression": [f"Return {I}.FaceGetExpression(ActorRef, getId)"],
    f"{BE}.ClearPhoneme": [f"{I}.FaceClear(ActorRef, True, False, False)"],
    f"{BE}.ClearModifier": [f"{I}.FaceClear(ActorRef, False, True, False)"],
    f"{BE}.ClearMFG": [f"{I}.FaceClear(ActorRef, True, True, True)"],
    f"{BE}.OpenMouth": body(f"""
        Float[] open = SexLabUtil.GetConfig().GetOpenMouthPhonemes({I}.Gender(ActorRef) == 1)
        Int i = 0
        While i < open.Length
            {I}.FaceSetPhoneme(ActorRef, i, open[i])
            i += 1
        EndWhile
    """),
    f"{BE}.CloseMouth": [f"{I}.FaceClear(ActorRef, True, False, False)"],
    f"{BE}.IsMouthOpen": [f"Return {I}.FaceGetPhoneme(ActorRef, 0) >= 0.4 || {I}.FaceGetPhoneme(ActorRef, 1) >= 0.4"],
    f"{BE}.GetCurrentMFG": body(f"""
        Float[] out = Utility.CreateFloatArray(32)
        Int i = 0
        While i < 16
            out[i] = {I}.FaceGetPhoneme(ActorRef, i)
            i += 1
        EndWhile
        i = 0
        While i < 14
            out[16 + i] = {I}.FaceGetModifier(ActorRef, i)
            i += 1
        EndWhile
        out[30] = {I}.FaceGetExpression(ActorRef, True)
        out[31] = {I}.FaceGetExpression(ActorRef, False)
        Return out
    """),
    f"{BE}.ApplyPresetFloats": body(f"""
        If !ActorRef || !Preset || Preset.Length < 32
            Return
        EndIf
        Int i = 0
        While i < 16
            {I}.FaceSetPhoneme(ActorRef, i, Preset[i])
            i += 1
        EndWhile
        i = 0
        While i < 14
            {I}.FaceSetModifier(ActorRef, i, Preset[16 + i])
            i += 1
        EndWhile
        {I}.FaceSetExpression(ActorRef, Preset[30] as Int, Preset[31])
    """),
    f"{BE}.ApplyPresetFloatsLegacy": body(f"""
        ApplyPresetFloats(ActorRef, Preset)
        If IsMouthOpen
            OpenMouth(ActorRef)
        EndIf
    """),
    f"{BE}.ApplyPreset": ["ApplyPresetFloats(ActorRef, ToFloatArray(Preset))"],
    f"{BE}.TransitPresetFloats": ["ApplyPresetFloats(ActorRef, ToPreset)"],
    f"{BE}.ToIntArray": body("""
        Int n = 0
        If FloatArray
            n = FloatArray.Length
        EndIf
        Int[] out = Utility.CreateIntArray(n)
        Int i = 0
        While i < n
            If i == 30
                out[i] = FloatArray[i] as Int
            Else
                out[i] = (FloatArray[i] * 100.0) as Int
            EndIf
            i += 1
        EndWhile
        Return out
    """),
    f"{BE}.ToFloatArray": body("""
        Int n = 0
        If IntArray
            n = IntArray.Length
        EndIf
        Float[] out = Utility.CreateFloatArray(n)
        Int i = 0
        While i < n
            If i == 30
                out[i] = IntArray[i] as Float
            Else
                out[i] = IntArray[i] / 100.0
            EndIf
            i += 1
        EndWhile
        Return out
    """),
    f"{BE}.SelectPhase": [f"Return {I}.ExpressionPreset(Name, Strength, Gender == 1, False)"],
    f"{BE}.GenderPhase": [f"Return {I}.ExpressionPreset(Name, Phase * 20, Gender == 1, False)"],
    f"{BE}.GetPhonemes": body(f"""
        Float[] preset = {I}.ExpressionPreset(Name, Phase * 20, Gender == 1, False)
        Return Utility.ResizeFloatArray(preset, 16)
    """),
    f"{BE}.GetModifiers": body(f"""
        Float[] preset = {I}.ExpressionPreset(Name, Phase * 20, Gender == 1, False)
        Float[] out = Utility.CreateFloatArray(14)
        Int i = 0
        While i < 14
            out[i] = preset[16 + i]
            i += 1
        EndWhile
        Return out
    """),
    f"{BE}.GetMoodType": [f"Return {I}.ExpressionMood(Name)"],
    f"{BE}.GetMoodAmount": body("""
        Int amount = Phase * 20
        If amount > 100
            Return 100
        EndIf
        Return amount
    """),
    f"{BE}.PickPhase": body("""
        Int phase = Strength / 20 + 1
        If phase > 5
            Return 5
        ElseIf phase < 1
            Return 1
        EndIf
        Return phase
    """),
    f"{BE}.CalcPhase": ["Return PickPhase(Strength, IsFemale as Int)"],
    f"{BE}.HasPhase": ["Return Phase >= 1 && Phase <= 5"],
    f"{BE}.GetPhase": ["Return ToIntArray(GenderPhase(Phase, 1))"],
    f"{BE}.PickPreset": [f"Return ToIntArray({I}.ExpressionPreset(Name, Strength, IsFemale, False))"],
    f"{BE}.GetIndex": ["Return 0"],
    f"{BE}.ValidatePreset": body("""
        If !Preset || Preset.Length < 32
            Return 0
        EndIf
        Return 1
    """),
    f"{BE}.Apply": [f"ApplyPresetFloats(ActorRef, {I}.ExpressionPreset(Name, Strength, Gender == 1, False))"],
    f"{BE}.ApplyPhase": [f"ApplyPresetFloats(ActorRef, {I}.ExpressionPreset(Name, Phase * 20, Gender == 1, False))"],
    f"{BE}.ApplyTo": [f"ApplyPresetFloats(ActorRef, {I}.ExpressionPreset(Name, Strength, IsFemale, OpenMouth))"],
    f"{BE}.ExportJson": ["Return False"],
    f"{BE}.ImportJson": ["Return False"],
    f"{BE}.GetVersion": ["Return 1"],
    f"{BE}.GetEnabled": [f'Return {I}.GetFormValue({STORE}, "expoff." + asID) == ""'],
    f"{BE}.SetEnabled": body(f"""
        If abEnabled
            {I}.SetFormValue({STORE}, "expoff." + asID, "")
        Else
            {I}.SetFormValue({STORE}, "expoff." + asID, "1")
        EndIf
    """),
    f"{BE}.GetExpressionScaleMode": ["Return 0"],
    f"{BE}.GetExpressionTags": [f"Return {I}.ExpressionTagsOf(asID)"],
    f"{BE}.GetLevelCounts": ["Return Utility.CreateIntArray(2, 5)"],
    f"{BE}.GetValues": [f"Return {I}.ExpressionPreset(asID, (afStrength * 100.0) as Int, abFemale, False)"],
    f"{BE}.GetNthValues": [f"Return {I}.ExpressionPreset(asID, n * 20, abFemale, False)"],
    f"{BE}.ApplyExpression": [f"ApplyPresetFloats(akActor, {I}.ExpressionPreset(asExpression, (afStrength * 100.0) as Int, {I}.Gender(akActor) == 1, False))"],
    f"{BE}.CreateEmptyProfile": ["Return False"],
    f"{BE}._GetRegistryID": ["Return Name"],
    f"{BE}._GetName": ["Return Name"],
    f"{BE}._GetEnabled": ["Return GetEnabled(Name)"],
    f"{BE}._SetEnabled": ["SetEnabled(Name, abEnabled)"],
    f"{BE}._GetTags": ["Return GetTags()"],
    f"{BE}._SetTags": ["Parent._SetTags(asSet)"],

    f"{BV}.MoveLips": [f"{I}.MoveLips(ActorRef, Strength, 0.2)"],
    f"{BV}.MoveLipsEx": [f"{I}.MoveLips(ActorRef, Strength, MoveTime)"],
    f"{BV}.PlayMoan": body(f"""
        If UseLipSync
            {I}.MoveLips(ActorRef, Strength / 100.0, 0.3)
        EndIf
    """),
    f"{BV}.PlayMoanEx": body(f"""
        If UseLipSync
            {I}.MoveLips(ActorRef, Strength / 100.0, MoveTime)
        EndIf
    """),
    f"{BV}.Moan": [f"{I}.MoveLips(ActorRef, Strength / 100.0, 0.3)"],
    f"{BV}.MoanNoWait": [f"{I}.MoveLips(ActorRef, Strength / 100.0, 0.3)"],
    f"{BV}.LipSync": [f"{I}.MoveLips(ActorRef, Strength / 100.0, 0.3)"],
    f"{BV}.GetSound": ["Return None"],
    f"{BV}.TransitUp": [f"{I}.FaceSetPhoneme(ActorRef, 1, to / 100.0)"],
    f"{BV}.TransitDown": [f"{I}.FaceSetPhoneme(ActorRef, 1, to / 100.0)"],
    f"{BV}.CheckGender": body(f"""
        Int g = {I}.VoiceGender(Name)
        Return g < 0 || g == CheckGender || (CheckGender >= 2 && g >= 2)
    """),
    f"{BV}.SetRaceKeys": ["AddTags(sslUtility.ArgString(RaceList))"],
    f"{BV}.AddRaceKey": ["AddTag(RaceKey)"],
    f"{BV}.HasRaceKey": ['Return RaceKey == "" || HasTag(RaceKey)'],
    f"{BV}.HasRaceKeyMatch": ["Return !RaceList || RaceList.Length == 0 || HasOneTag(RaceList)"],
    f"{BV}.GetEnabled": [f'Return {I}.GetFormValue({STORE}, "voiceoff." + asID) == ""'],
    f"{BV}.SetEnabled": body(f"""
        If abEnabled
            {I}.SetFormValue({STORE}, "voiceoff." + asID, "")
        Else
            {I}.SetFormValue({STORE}, "voiceoff." + asID, "1")
        EndIf
    """),
    f"{BV}.GetVoiceTags": [f"Return {I}.VoiceTagsOf(asID)"],
    f"{BV}.GetCompatibleSex": [f"Return {I}.VoiceGender(asID)"],
    f"{BV}.GetCompatibleRaces": ["Return Utility.CreateStringArray(0)"],
    f"{BV}.GetSoundObject": ["Return None"],
    f"{BV}.GetOrgasmSound": ["Return None"],
    f"{BV}.PlaySound": body(f"""
        If akSound && akActor
            akSound.Play(akActor)
        EndIf
        If abSyncLips
            {I}.MoveLips(akActor, afStrength, 0.3)
        EndIf
    """),
    f"{BV}.GetDisplayName": ["Return asID"],
    f"{BV}.InitializeVoiceObject": ["Return False"],
    f"{BV}.GetSoundObjectLeg": ["Return None"],
    f"{BV}._GetRegistryID": ["Return Name"],
    f"{BV}._GetName": ["Return Name"],
    f"{BV}._GetEnabled": ["Return GetEnabled(Name)"],
    f"{BV}._SetEnabled": ["SetEnabled(Name, abEnabled)"],
    f"{BV}._GetTags": ["Return GetTags()"],
    f"{BV}._SetTags": ["Parent._SetTags(asSet)"],

    f"{ES}.PickExpression": ["Return PickByStatus(ActorRef, VictimRef == ActorRef, VictimRef && VictimRef != ActorRef)"],
    f"{ES}.PickByStatus": body("""
        sslBaseExpression[] list = GetByStatus(ActorRef, IsVictim, IsAggressor)
        If !list || list.Length == 0
            Return None
        EndIf
        Return list[Utility.RandomInt(0, list.Length - 1)]
    """),
    f"{ES}.GetByStatus": [f"Return {I}.ExpressionObjects({I}.ExpressionsForStatus(IsVictim, IsAggressor))"],
    f"{ES}.RandomByTag": body("""
        sslBaseExpression[] list = GetByTag(Tag, ForFemale)
        If !list || list.Length == 0
            Return None
        EndIf
        Return list[Utility.RandomInt(0, list.Length - 1)]
    """),
    f"{ES}.GetByTag": [f"Return {I}.ExpressionObjects({I}.ExpressionsWithTag(Tag))"],
    f"{ES}.SelectRandom": body("""
        sslBaseExpression[] list = GetList(Valid)
        If !list || list.Length == 0
            Return None
        EndIf
        Return list[Utility.RandomInt(0, list.Length - 1)]
    """),
    f"{ES}.GetList": body(f"""
        String[] names = {I}.ExpressionNames()
        String picked = ""
        Int i = 0
        While Valid && i < Valid.Length && i < names.Length
            If Valid[i]
                picked = {I}.CsvAppend(picked, names[i])
            EndIf
            i += 1
        EndWhile
        Return {I}.ExpressionObjects(StringUtil.Split(picked, ","))
    """),
    f"{ES}.GetNames": body("""
        Int n = 0
        If SlotList
            n = SlotList.Length
        EndIf
        String[] out = Utility.CreateStringArray(n)
        Int i = 0
        While i < n
            If SlotList[i]
                out[i] = SlotList[i].Name
            EndIf
            i += 1
        EndWhile
        Return out
    """),
    f"{ES}.GetBySlot": body(f"""
        String[] names = {I}.ExpressionNames()
        If index < 0 || index >= names.Length
            Return None
        EndIf
        Return {I}.MakeExpression(names[index])
    """),
    f"{ES}.IsRegistered": [f"Return {I}.ExpressionNames().Find(Registrar) >= 0"],
    f"{ES}.FindByRegistrar": [f"Return {I}.ExpressionNames().Find(Registrar)"],
    f"{ES}.FindByName": [f"Return {I}.ExpressionNames().Find(FindName)"],
    f"{ES}.GetByName": body(f"""
        If {I}.ExpressionNames().Find(FindName) < 0
            Return None
        EndIf
        Return {I}.MakeExpression(FindName)
    """),
    f"{ES}.GetbyRegistrar": ["Return GetByName(Registrar)"],
    f"{ES}.PageCount": ["Return 1"],
    f"{ES}.FindPage": body("""
        If FindByName(Registrar) < 0
            Return -1
        EndIf
        Return 1
    """),
    f"{ES}.GetSlotNames": [f"Return {I}.ExpressionNames()"],
    f"{ES}.GetSlots": [f"Return {I}.ExpressionObjects({I}.ExpressionNames())"],
    f"{ES}.Register": ["Return FindByName(Registrar)"],
    f"{ES}.RegisterExpression": [f"Return {I}.MakeExpression(Registrar)"],
    f"{ES}.UnregisterExpression": ["Return False"],
    f"{ES}.Log": ['Debug.Trace("[SexLab] ExpressionSlots: " + msg)'],
    f"{ES}.TestSlots": ["Return True"],
    f"{ES}.GetAllProfileIDs": [f"Return {I}.ExpressionNames()"],
    f"{ES}.GetExpressionsByStatus": [f"Return {I}.ExpressionsForStatus(aiVictimStatus == 1, aiVictimStatus == 2)"],
    f"{ES}.GetExpressionsByTags": [f"Return {I}.ExpressionsWithTag(asTags)"],
    f"{ES}.FindEmpty": ["Return -1"],

    f"{VS}.FilterTaggedVoices": body("""
        Int n = 0
        If VoiceList
            n = VoiceList.Length
        EndIf
        Bool[] keep = Utility.CreateBoolArray(n)
        Int count = 0
        Int i = 0
        While i < n
            keep[i] = VoiceList[i] && VoiceList[i].HasOneTag(Tags) == HasTag
            If keep[i]
                count += 1
            EndIf
            i += 1
        EndWhile
        sslBaseVoice[] out = sslUtility.VoiceArray(count)
        Int j = 0
        i = 0
        While i < n
            If keep[i]
                out[j] = VoiceList[i]
                j += 1
            EndIf
            i += 1
        EndWhile
        Return out
    """),
    f"{VS}.GetAllGender": [f"Return {I}.VoiceObjects({I}.VoicesForGender(Gender))"],
    f"{VS}.PickGender": body(f"""
        String[] names = {I}.VoicesForGender(Gender)
        If names.Length == 0
            Return None
        EndIf
        Return {I}.MakeVoice(names[Utility.RandomInt(0, names.Length - 1)])
    """),
    f"{VS}.PickVoice": body(f"""
        String saved = GetSavedVoice(ActorRef)
        If saved != ""
            Return {I}.MakeVoice(saved)
        EndIf
        Return {I}.MakeVoice(SelectVoice(ActorRef))
    """),
    f"{VS}.GetByTags": body("""
        sslBaseVoice[] list = GetAllByTags(Tags, TagsSuppressed, RequireAll)
        If !list || list.Length == 0
            Return None
        EndIf
        Return list[Utility.RandomInt(0, list.Length - 1)]
    """),
    f"{VS}.GetAllByTags": body(f"""
        String[] names = {I}.VoiceNames()
        String[] wanted = sslUtility.ArgString(Tags)
        String[] blocked = sslUtility.ArgString(TagsSuppressed)
        String picked = ""
        Int i = 0
        While i < names.Length
            If {I}.CheckTagList({I}.VoiceTagsOf(names[i]), wanted, RequireAll, False) && {I}.CheckTagList({I}.VoiceTagsOf(names[i]), blocked, False, True)
                picked = {I}.CsvAppend(picked, names[i])
            EndIf
            i += 1
        EndWhile
        Return {I}.VoiceObjects(StringUtil.Split(picked, ","))
    """),
    f"{VS}.PickByRaceKey": [f"Return {I}.MakeVoice(SelectVoiceByRace(RaceKey))"],
    f"{VS}.FindSaved": [f"Return {I}.VoiceNames().Find(GetSavedVoice(ActorRef))"],
    f"{VS}.GetSaved": body(f"""
        String saved = GetSavedVoice(ActorRef)
        If saved == ""
            Return None
        EndIf
        Return {I}.MakeVoice(saved)
    """),
    f"{VS}.GetSavedName": ["Return GetSavedVoice(ActorRef)"],
    f"{VS}.SaveVoice": body("""
        If Saving
            StoreVoice(ActorRef, Saving.Name)
        EndIf
    """),
    f"{VS}.ForgetVoice": ["DeleteVoice(ActorRef)"],
    f"{VS}.HasCustomVoice": ['Return GetSavedVoice(ActorRef) != ""'],
    f"{VS}.GetList": body(f"""
        String[] names = {I}.VoiceNames()
        String picked = ""
        Int i = 0
        While Valid && i < Valid.Length && i < names.Length
            If Valid[i]
                picked = {I}.CsvAppend(picked, names[i])
            EndIf
            i += 1
        EndWhile
        Return {I}.VoiceObjects(StringUtil.Split(picked, ","))
    """),
    f"{VS}.GetNames": body("""
        Int n = 0
        If SlotList
            n = SlotList.Length
        EndIf
        String[] out = Utility.CreateStringArray(n)
        Int i = 0
        While i < n
            If SlotList[i]
                out[i] = SlotList[i].Name
            EndIf
            i += 1
        EndWhile
        Return out
    """),
    f"{VS}.GetBySlot": body(f"""
        String[] names = {I}.VoiceNames()
        If index < 0 || index >= names.Length
            Return None
        EndIf
        Return {I}.MakeVoice(names[index])
    """),
    f"{VS}.IsRegistered": [f"Return {I}.VoiceNames().Find(Registrar) >= 0"],
    f"{VS}.FindByRegistrar": [f"Return {I}.VoiceNames().Find(Registrar)"],
    f"{VS}.FindByName": [f"Return {I}.VoiceNames().Find(FindName)"],
    f"{VS}.GetByName": body(f"""
        If {I}.VoiceNames().Find(FindName) < 0
            Return None
        EndIf
        Return {I}.MakeVoice(FindName)
    """),
    f"{VS}.GetbyRegistrar": ["Return GetByName(Registrar)"],
    f"{VS}.PageCount": ["Return 1"],
    f"{VS}.FindPage": body("""
        If FindByName(Registrar) < 0
            Return -1
        EndIf
        Return 1
    """),
    f"{VS}.GetSlotNames": [f"Return {I}.VoiceNames()"],
    f"{VS}.GetSlots": [f"Return {I}.VoiceObjects({I}.VoiceNames())"],
    f"{VS}.GetNormalSlotNames": body(f"""
        If WithRandom
            Return sslUtility.MergeStringArray({I}.VoiceNames(), Utility.CreateStringArray(1, "Random"))
        EndIf
        Return {I}.VoiceNames()
    """),
    f"{VS}.GetCount": [f"Return {I}.VoiceNames().Length"],
    f"{VS}.Register": ["Return FindByName(Registrar)"],
    f"{VS}.RegisterVoice": [f"Return {I}.MakeVoice(Registrar)"],
    f"{VS}.UnregisterVoice": ["Return False"],
    f"{VS}.Log": ['Debug.Trace("[SexLab] VoiceSlots: " + msg)'],
    f"{VS}.TestSlots": ["Return True"],
    f"{VS}.SelectVoice": body(f"""
        String saved = GetSavedVoice(akActor)
        If saved != ""
            Return saved
        EndIf
        String[] names = {I}.VoicesForGender({I}.Gender(akActor))
        If names.Length == 0
            Return ""
        EndIf
        Return names[Utility.RandomInt(0, names.Length - 1)]
    """),
    f"{VS}.SelectVoiceByTags": ["Return SelectVoiceByTagsA(akActor, sslUtility.ArgString(asTags))"],
    f"{VS}.SelectVoiceByTagsA": body(f"""
        String[] names = {I}.VoicesForGender({I}.Gender(akActor))
        Int i = 0
        While i < names.Length
            If {I}.CheckTagList({I}.VoiceTagsOf(names[i]), asTags, True, False)
                Return names[i]
            EndIf
            i += 1
        EndWhile
        Return SelectVoice(akActor)
    """),
    f"{VS}.GetSavedVoice": [f'Return {I}.GetFormValue(akActor, "voice")'],
    f"{VS}.StoreVoice": [f'{I}.SetFormValue(akActor, "voice", asVoice)'],
    f"{VS}.DeleteVoice": [f'{I}.SetFormValue(akActor, "voice", "")'],
    f"{VS}.GetAllVoices": body(f"""
        If asRaceKey == "" || asRaceKey == "Human"
            Return {I}.VoiceNames()
        EndIf
        Return Utility.CreateStringArray(0)
    """),
    f"{VS}.GetAllCachedUniqueActorsSorted": [f'Return {I}.ActorsWithValue("voice")'],
    f"{VS}.SelectVoiceByRace": body(f"""
        String[] names = {I}.VoiceNames()
        If names.Length == 0 || (asRaceKey != "" && asRaceKey != "Human")
            Return ""
        EndIf
        Return names[Utility.RandomInt(0, names.Length - 1)]
    """),
    f"{VS}.FindEmpty": ["Return -1"],

    f"{EF}.Create": body(f"""
        String[] names = {I}.ExpressionNames()
        If id < 0 || id >= names.Length
            Return None
        EndIf
        Return {I}.MakeExpression(names[id])
    """),
    f"{VF}.Create": body(f"""
        String[] names = {I}.VoiceNames()
        If id < 0 || id >= names.Length
            Return None
        EndIf
        Return {I}.MakeVoice(names[id])
    """),

    f"{OF}.Male": const("0"),
    f"{OF}.Female": const("1"),
    f"{OF}.MaleFemale": const("-1"),
    f"{OF}.Creature": const("2"),
    f"{OF}.CreatureMale": const("2"),
    f"{OF}.CreatureFemale": const("3"),
    f"{OF}.Vaginal": const("1"),
    f"{OF}.Oral": const("2"),
    f"{OF}.Anal": const("3"),
    f"{OF}.VaginalOral": const("4"),
    f"{OF}.VaginalAnal": const("5"),
    f"{OF}.OralAnal": const("6"),
    f"{OF}.VaginalOralAnal": const("7"),
    f"{OF}.Misc": const("0"),
    f"{OF}.Sexual": const("1"),
    f"{OF}.Foreplay": const("2"),
    f"{OF}.Phoneme": const("0"),
    f"{OF}.Modifier": const("1"),
    f"{OF}.Expression": const("2"),
    f"{OF}.Squishing": const("None"),
    f"{OF}.Sucking": const("None"),
    f"{OF}.SexMix": const("None"),
    f"{OF}.Squirting": const("None"),
    f"{OF}.NewAnimation": body(f"""
        Return {I}.AnimProxy({I}.AnimRegister(Token, Owner))
    """),
    f"{OF}.GetSetAnimation": body(f"""
        sslBaseAnimation found = GetAnimation(Token)
        If found || Callback == ""
            Return found
        EndIf
        found = NewAnimation(Token, Owner)
        If found
            SendCallback(Callback, found.RequestID, Owner)
        EndIf
        Return found
    """),
    f"{OF}.SendCallback": body("""
        If CallbackForm
            CallbackForm.RegisterForModEvent(Token, Token)
        EndIf
        If CallbackAlias
            CallbackAlias.RegisterForModEvent(Token, Token)
        EndIf
        Int eid = ModEvent.Create(Token)
        If eid
            ModEvent.PushInt(eid, Slot)
            ModEvent.Send(eid)
        EndIf
        Utility.WaitMenuMode(0.5)
        If CallbackForm
            CallbackForm.UnregisterForModEvent(Token)
        EndIf
        If CallbackAlias
            CallbackAlias.UnregisterForModEvent(Token)
        EndIf
    """),
    f"{OF}.NewAnimationCopy": body(f"""
        sslBaseAnimation made = NewAnimation(Token, Owner)
        If made && CopyFrom
            {I}.AnimCopy(made.RequestID, CopyFrom.RequestID)
        EndIf
        Return made
    """),
    f"{OF}.GetAnimation": [f"Return {I}.AnimProxy({I}.AnimByToken(Token))"],
    f"{OF}.FindAnimation": body(f"""
        Int id = {I}.AnimByToken(Token)
        If id == 0
            Return -1
        EndIf
        Return id
    """),
    f"{OF}.HasAnimation": [f"Return {I}.AnimByToken(Token) != 0"],
    f"{OF}.ReleaseAnimation": body(f"""
        Int id = {I}.AnimByToken(Token)
        If id == 0
            Return False
        EndIf
        {I}.AnimRelease(id)
        Return True
    """),
    f"{OF}.ReleaseOwnerAnimations": body(f"""
        Int[] ids = {I}.AnimsOwnedBy(Owner)
        Int i = 0
        While i < ids.Length
            {I}.AnimRelease(ids[i])
            i += 1
        EndWhile
        Return ids.Length
    """),
    f"{OF}.GetOwnerAnimations": body(f"""
        Int[] ids = {I}.AnimsOwnedBy(Owner)
        sslBaseAnimation[] out = sslUtility.AnimationArray(ids.Length)
        Int i = 0
        While i < ids.Length
            out[i] = {I}.AnimProxy(ids[i])
            i += 1
        EndWhile
        Return out
    """),
    f"{OF}.MakeAnimationRegistered": ["Return GetAnimation(Token)"],
    f"{OF}.NewVoice": body(f"""
        {I}.SetFormValue({STORE}, "token.voice." + Token, "1")
        {I}.SetFormValue({STORE}, "owner.voice." + Token, Owner.GetFormID() as String)
        Return {I}.MakeVoice(Token)
    """),
    f"{OF}.GetSetVoice": ["Return NewVoice(Token, Owner)"],
    f"{OF}.NewVoiceCopy": ["Return NewVoice(Token, Owner)"],
    f"{OF}.GetVoice": body(f"""
        If !HasVoice(Token)
            Return None
        EndIf
        Return {I}.MakeVoice(Token)
    """),
    f"{OF}.FindVoice": [f'Return {I}.GetFormKeys({STORE}, "token.voice.").Find(Token)'],
    f"{OF}.HasVoice": [f'Return {I}.GetFormValue({STORE}, "token.voice." + Token) != ""'],
    f"{OF}.ReleaseVoice": body(f"""
        If !HasVoice(Token)
            Return False
        EndIf
        {I}.SetFormValue({STORE}, "token.voice." + Token, "")
        {I}.SetFormValue({STORE}, "owner.voice." + Token, "")
        Return True
    """),
    f"{OF}.ReleaseOwnerVoices": [f'Return {I}.ReleaseOwned("voice", Owner)'],
    f"{OF}.GetOwnerVoices": ["Return None"],
    f"{OF}.MakeVoiceRegistered": ["Return GetVoice(Token)"],
    f"{OF}.NewExpression": body(f"""
        {I}.SetFormValue({STORE}, "token.expr." + Token, "1")
        {I}.SetFormValue({STORE}, "owner.expr." + Token, Owner.GetFormID() as String)
        Return {I}.MakeExpression(Token)
    """),
    f"{OF}.GetSetExpression": ["Return NewExpression(Token, Owner)"],
    f"{OF}.NewExpressionCopy": ["Return NewExpression(Token, Owner)"],
    f"{OF}.GetExpression": body(f"""
        If !HasExpression(Token)
            Return None
        EndIf
        Return {I}.MakeExpression(Token)
    """),
    f"{OF}.FindExpression": [f'Return {I}.GetFormKeys({STORE}, "token.expr.").Find(Token)'],
    f"{OF}.HasExpression": [f'Return {I}.GetFormValue({STORE}, "token.expr." + Token) != ""'],
    f"{OF}.ReleaseExpression": body(f"""
        If !HasExpression(Token)
            Return False
        EndIf
        {I}.SetFormValue({STORE}, "token.expr." + Token, "")
        {I}.SetFormValue({STORE}, "owner.expr." + Token, "")
        Return True
    """),
    f"{OF}.ReleaseOwnerExpressions": [f'Return {I}.ReleaseOwned("expr", Owner)'],
    f"{OF}.GetOwnerExpressions": ["Return None"],
    f"{OF}.MakeExpressionRegistered": ["Return GetExpression(Token)"],
    f"{OF}.CopyAnimation": body(f"""
        If Copy && Orig
            {I}.AnimCopy(Copy.RequestID, Orig.RequestID)
        EndIf
        Return Copy
    """),
    f"{OF}.CopyVoice": ["Return Copy"],
    f"{OF}.CopyExpression": ["Return Copy"],

    f"{SA}.SetupSystem": ["Return True"],
    f"{SA}.IsActor": ["Return SexLabUtil.IsActor(FormRef)"],
    f"{SA}.IsImportant": ["Return SexLabUtil.IsImportant(ActorRef, Strict)"],
    f"{SA}.Log": ['Debug.Trace("[SexLab] " + Type + ": " + Log)'],
    f"{SA}.LogAll": ['Debug.Trace("[SexLab] " + Log)'],

    f"{SC}.GetVersion": ["Return SexLabUtil.GetVersion()"],
    f"{SC}.GetStringVer": ["Return SexLabUtil.GetStringVer()"],
    f"{SC}.GetVoiceDelay": ["Return 3.0"],
    f"{SC}.GetStrip": ["Return Utility.CreateBoolArray(33, True)"],
    f"{SC}.GetStripSettings": ["Return Utility.CreateIntArray(2, -1)"],
    f"{SC}.GetStripForms": ["Return Utility.CreateIntArray(2, -1)"],
    f"{SC}.UsesNudeSuit": ["Return False"],
    f"{SC}.HasCreatureInstall": ['Return Game.GetModByName("OCreatures.esp") != 255'],
    f"{SC}.GetOpenMouthPhonemes": body(f"""
        Float[] out = Utility.CreateFloatArray(16)
        Int i = 0
        While i < 16
            String value = {I}.GetFormValue({STORE}, "mouth." + (isFemale as Int) + "." + i)
            If value != ""
                out[i] = value as Float
            EndIf
            i += 1
        EndWhile
        If {I}.GetFormValue({STORE}, "mouth." + (isFemale as Int) + ".set") == ""
            out[1] = 0.8
        EndIf
        Return out
    """),
    f"{SC}.SetOpenMouthPhonemes": body("""
        Int i = 0
        While Phonemes && i < Phonemes.Length && i < 16
            SetOpenMouthPhoneme(isFemale, i, Phonemes[i])
            i += 1
        EndWhile
        Return True
    """),
    f"{SC}.SetOpenMouthPhoneme": body(f"""
        If id < 0 || id >= 16
            Return False
        EndIf
        {I}.SetFormValue({STORE}, "mouth." + (isFemale as Int) + "." + id, value as String)
        {I}.SetFormValue({STORE}, "mouth." + (isFemale as Int) + ".set", "1")
        Return True
    """),
    f"{SC}.GetOpenMouthExpression": body(f"""
        String value = {I}.GetFormValue({STORE}, "mouthexpr." + (isFemale as Int))
        If value == ""
            Return 16
        EndIf
        Return value as Int
    """),
    f"{SC}.SetOpenMouthExpression": body(f"""
        {I}.SetFormValue({STORE}, "mouthexpr." + (isFemale as Int), value as String)
        Return True
    """),
    f"{SC}.AddCustomBed": body(f"""
        If !BaseBed
            Return False
        EndIf
        {I}.SetFormValue(BaseBed, "bedtype", BedType as String)
        Return True
    """),
    f"{SC}.SetCustomBedOffset": body(f"""
        If !BaseBed
            Return False
        EndIf
        {I}.SetFormValue(BaseBed, "bedoffset", Forward + "," + Sideward + "," + Upward + "," + Rotation)
        Return True
    """),
    f"{SC}.ClearCustomBedOffset": body(f"""
        If !BaseBed
            Return False
        EndIf
        {I}.SetFormValue(BaseBed, "bedoffset", "")
        Return True
    """),
    f"{SC}.GetBedOffsets": body(f"""
        Float[] out = Utility.CreateFloatArray(4)
        out[2] = 37.0
        String stored = ""
        If BaseBed
            stored = {I}.GetFormValue(BaseBed, "bedoffset")
        EndIf
        If stored != ""
            String[] parts = StringUtil.Split(stored, ",")
            Int i = 0
            While i < parts.Length && i < 4
                out[i] = parts[i] as Float
                i += 1
            EndWhile
        EndIf
        Return out
    """),
    f"{SC}.GetStrapon": body(f"""
        Form[] list = {I}.Strapons()
        If list.Length == 0
            Return None
        EndIf
        Return list[Utility.RandomInt(0, list.Length - 1)]
    """),
    f"{SC}.WornStrapon": body(f"""
        Form[] list = {I}.Strapons()
        Int i = 0
        While ActorRef && i < list.Length
            If ActorRef.IsEquipped(list[i])
                Return list[i]
            EndIf
            i += 1
        EndWhile
        Return None
    """),
    f"{SC}.HasStrapon": body(f"""
        Form[] list = {I}.Strapons()
        Int i = 0
        While ActorRef && i < list.Length
            If ActorRef.GetItemCount(list[i]) > 0
                Return True
            EndIf
            i += 1
        EndWhile
        Return False
    """),
    f"{SC}.PickStrapon": body(f"""
        Form[] list = {I}.Strapons()
        Int i = 0
        While ActorRef && i < list.Length
            If ActorRef.GetItemCount(list[i]) > 0
                Return list[i]
            EndIf
            i += 1
        EndWhile
        Return GetStrapon()
    """),
    f"{SC}.EquipStrapon": body("""
        Form strapon = PickStrapon(ActorRef)
        If ActorRef && strapon
            If ActorRef.GetItemCount(strapon) == 0
                ActorRef.AddItem(strapon, 1, True)
            EndIf
            ActorRef.EquipItem(strapon, False, True)
        EndIf
        Return strapon
    """),
    f"{SC}.UnequipStrapon": body("""
        Form strapon = WornStrapon(ActorRef)
        If strapon
            ActorRef.UnequipItem(strapon, False, True)
        EndIf
    """),
    f"{SC}.LoadStrapon": body(f"""
        Armor strapon = Game.GetFormFromFile(id, esp) as Armor
        If strapon
            {I}.SetFormValue({STORE}, "strapon." + strapon.GetFormID(), "1")
        EndIf
        Return strapon
    """),
    f"{SC}.LoadStraponEx": body(f"""
        If akStraponForm
            {I}.SetFormValue({STORE}, "strapon." + akStraponForm.GetFormID(), "1")
        EndIf
    """),
    f"{SC}.GetThreadControlled": ["Return None"],
    f"{SC}.BackwardsPressed": ["Return False"],
    f"{SC}.AdjustStagePressed": ["Return False"],
    f"{SC}.IsAdjustStagePressed": ["Return False"],
    f"{SC}.MirrorPress": ["Return False"],
    f"{SC}.ModifierPressed": ["Return False"],
    f"{SC}.HasThreadControl": ["Return False"],
    f"{SC}.SetAdjustmentProfile": ["Return False"],
    f"{SC}.SaveAdjustmentProfile": ["Return False"],
    f"{SC}.GetHDTSpell": ["Return None"],
    f"{SC}.CheckBardAudience": ["Return False"],
    f"{SC}.BystanderClear": ["Return False"],
    f"{SC}.CheckSystemPart": ["Return True"],
    f"{SC}.CheckSystem": ["Return True"],
    f"{SC}.RegisterThreadHook": body(f"""
        If !Hook
            Return -1
        EndIf
        {I}.RegisterHook(Hook, True)
        Return {I}.RegisteredHooks().Find(Hook)
    """),
    f"{SC}.GetThreadHooks": [f"Return {I}.LegacyHooks()"],
    f"{SC}.GetThreadHookCount": [f"Return {I}.RegisteredHooks().Length"],
    f"{SC}.AddHook": body(f"""
        If !akHook
            Return False
        EndIf
        {I}.RegisterHook(akHook, True)
        Return True
    """),
    f"{SC}.RemoveHook": body(f"""
        If !akHook
            Return False
        EndIf
        {I}.RegisterHook(akHook, False)
        Return True
    """),
    f"{SC}.IsHooked": [f"Return akHook && {I}.RegisteredHooks().Find(akHook) >= 0"],
    f"{SC}.ImportInt": ["Return Value"],
    f"{SC}.ImportBool": ["Return Value"],
    f"{SC}.ImportFloat": ["Return Value"],
    f"{SC}.ImportFloatList": ["Return Values"],
    f"{SC}.ImportBoolList": ["Return Values"],
    f"{SC}.GetAnimationCount": [f'Return {I}.SceneCount(-1, "", "", True, "", 0)'],
    f"{SC}.GetEnjoymentFactors": ["Return Utility.CreateFloatArray(0)"],
    f"{SC}.GetEnjoymentFactor": ["Return 1.0"],
    f"{SC}.GetStrippableItems": body("""
        Form[] out = Utility.CreateFormArray(0)
        If !akActor
            Return out
        EndIf
        sslActorLibrary lib = SexLabUtil.GetAPI().ActorLib
        Int i = 0
        While i < 32
            Form item = akActor.GetWornForm(Math.LeftShift(1, i))
            If item && out.Find(item) < 0 && lib.IsStrippable(item)
                out = sslUtility.PushForm(item, out)
            EndIf
            i += 1
        EndWhile
        Return out
    """),
    f"{SC}.GetSettingBool": setting_get("Bool", "asSetting"),
    # The adapter always climaxes like SexLab P+'s SLSO mode (per-actor orgasms, see SeparateOrgasms), whatever is stored.
    f"{SC}.GetSettingInt": body(f"""
        If asSetting == "iClimaxType"
            Return 2
        EndIf
    """) + setting_get("Int", "asSetting"),
    f"{SC}.GetSettingFlt": setting_get("Flt", "asSetting"),
    f"{SC}.GetSettingStr": setting_get("Str", "asSetting"),
    f"{SC}.GetSettingIntA": setting_get("Int", 'asSetting + "." + n'),
    f"{SC}.GetSettingFltA": setting_get("Flt", 'asSetting + "." + n'),
    f"{SC}.SetSettingBool": body(f"""
        If abValue
            {I}.SetFormValue({STORE}, "setting." + asSetting, "1")
        Else
            {I}.SetFormValue({STORE}, "setting." + asSetting, "0")
        EndIf
    """),
    f"{SC}.SetSettingInt": setting_set("aiValue as String", "asSetting"),
    f"{SC}.SetSettingFlt": setting_set("aiValue as String", "asSetting"),
    f"{SC}.SetSettingStr": setting_set("asValue", "asSetting"),
    f"{SC}.SetSettingIntA": setting_set("aiValue as String", 'asSetting + "." + n'),
    f"{SC}.SetSettingFltA": setting_set("aiValue as String", 'asSetting + "." + n'),
    f"{SC}.ParseMMTagString": ['Return ""'],
    f"{SC}.MergeTagString": body("""
        String out = req
        Int i = 0
        While add && i < add.Length
            If add[i] != ""
                If out != ""
                    out += ","
                EndIf
                out += prefix + add[i]
            EndIf
            i += 1
        EndWhile
        Return out
    """),
    f"{SC}._GetfTimers": body("""
        Float[] out = Utility.CreateFloatArray(5)
        out[0] = 30.0
        out[1] = 20.0
        out[2] = 15.0
        out[3] = 15.0
        out[4] = 9.0
        Return out
    """),
    f"{SC}.CheckForSkyrimVR": ['Return Game.GetModByName("SkyrimVR.esm") != 255'],
    f"{SC}.CheckForVRIK": ['Return Game.GetModByName("vrik.esp") != 255'],
    f"{SC}.UpdatePositioningVRIK": ["Return 0"],
}

INERT = {
    f"{BE}.{n}" for n in (
        "SetIndex", "SetPreset", "SetMood", "SetModifier", "SetPhoneme", "EmptyPhase", "AddPhase", "SetPhase",
        "CountPhases", "Save", "Initialize", "SetExpressionScaleMode", "SetExpressionTags", "SetValues", "SaveExpression",
        "_SetRegistryID",
    )
} | {
    f"{BV}.{n}" for n in (
        "Save", "Initialize", "FinalizeVoiceObject", "SetSoundObjectLeg", "SetVoiceTags", "SetCompatibleSex",
        "SetCompatibleRaces", "_SetRegistryID",
    )
} | {
    f"{ES}.{n}" for n in ("RegisterSlots", "Setup", "SyncBackend")
} | {
    f"{VS}.{n}" for n in ("RegisterSlots", "Setup", "SyncBackend")
} | {
    f"{EF}.{n}" for n in ("PrepareFactory", "RegisterExpression", "Initialize")
} | {
    f"{VF}.{n}" for n in ("PrepareFactory", "RegisterVoice", "Initialize")
} | {
    f"{OF}.{n}" for n in ("Setup", "Cleanup")
} | {
    f"{SA}.{n}" for n in (
        "SendVersionEvent", "CleanTrackedActors", "CleanTrackedFactions", "CleanActorStorage", "ClearFromActorStorage",
        "MenuWait", "LoadLibs",
    )
} | {
    f"{SC}.{n}" for n in (
        "LoadStrapons", "SetTargetActor", "AddTargetActor", "GetThreadControl", "DisableThreadControl", "ToggleFreeCamera",
        "ExportProfile", "ImportProfile", "SwapToProfile", "Reload", "InitThreadHooks", "Setup", "SetDefaults",
        "ExportSettings", "ImportSettings", "ExportInt", "ExportBool", "ExportFloat", "ExportFloatList", "ExportBoolList",
        "ExportAnimations", "ImportAnimations", "ExportCreatures", "ImportCreatures", "ExportExpressions",
        "ImportExpressions", "ExportVoices", "ImportVoices", "StoreActor", "RemoveFade", "ApplyFade", "ReloadData",
        "AddRemoveMatchmakerSpells", "_SetfTimers", "ToggleThreadControl", "RunHook", "ToggleVRIK", "SetPOVModeVRIK",
        "RefreshConfigsVRIK", "ApplyConfigsVRIK", "RestoreHmdVRIK", "DoWhiteOutEfffect", "InitFootStepVariablesVR",
    )
}

PROPERTIES = {
    f"{SC}.Enabled": ["Return True"],
    f"{SC}.DebugMode": ['Return GetSettingBool("debug")'],
    f"{SC}.SeparateOrgasms": ["Return True"],
    f"{BV}.Male": [f"Return {I}.VoiceGender(Name) == 0"],
    f"{BV}.Female": [f"Return {I}.VoiceGender(Name) == 1"],
    f"{BV}.Creature": [f"Return {I}.VoiceGender(Name) >= 2"],
}

FUNCTIONS = {k: v for k, v in FUNCTIONS.items()}
