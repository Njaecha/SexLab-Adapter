from api_helpers import body

S = "sslActorStats"
N = "SexLabStatistics"
I = "SexLabInterface"
STORE = f"{I}.AnnotationStore()"


def skill_by_name(actor="ActorRef", name="Skill"):
    return f"{I}.SkillGet({actor}, {name})"


def since(scale, real=False):
    getter = "LastSexRealTime(ActorRef)" if real else "LastSexGameTime(ActorRef)"
    now = "SexLabUtil.GetCurrentGameRealTime()" if real else "Utility.GetCurrentGameTime()"
    return body(f"""
        Float last = {getter}
        If last <= 0.0
            Return -1.0
        EndIf
        Return ({now} - last) * {scale}
    """)


def custom_get(actor, stat):
    return f'{I}.GetFormValue({actor}, "custom." + {stat})'


def custom_set(actor, stat, value):
    return f'{I}.SetFormValue({actor}, "custom." + {stat}, {value})'


def times(prefix, actor="akActor", partner="akPartner"):
    return [f'Return {I}.GetFormValue({actor}, "{prefix}." + {partner}.GetFormID()) as Int']


FUNCTIONS = {
    f"{S}.FindStat": [f'Return {I}.GetFormKeys({STORE}, "statdef.").Find(Stat)'],
    f"{S}.RegisterStat": body(f"""
        {I}.SetFormValue({STORE}, "statdef." + Stat, "=" + Value)
        {I}.SetFormValue({STORE}, "statpre." + Stat, Prepend)
        {I}.SetFormValue({STORE}, "statapp." + Stat, Append)
        Return FindStat(Stat)
    """),
    f"{S}.GetNumStats": [f'Return {I}.GetFormKeys({STORE}, "statdef.").Length'],
    f"{S}.GetNthStat": body(f"""
        String[] names = {I}.GetFormKeys({STORE}, "statdef.")
        If i < 0 || i >= names.Length
            Return ""
        EndIf
        Return names[i]
    """),
    f"{S}.Alter": body(f"""
        String target = Name
        If NewName != "" && NewName != Name
            RegisterStat(NewName, GetStatDefault(Name), GetStatPrepend(Name), GetStatAppend(Name))
            {I}.SetFormValue({STORE}, "statdef." + Name, "")
            {I}.SetFormValue({STORE}, "statpre." + Name, "")
            {I}.SetFormValue({STORE}, "statapp." + Name, "")
            target = NewName
        EndIf
        If Value != ""
            {I}.SetFormValue({STORE}, "statdef." + target, "=" + Value)
        EndIf
        If Prepend != ""
            {I}.SetFormValue({STORE}, "statpre." + target, Prepend)
        EndIf
        If Append != ""
            {I}.SetFormValue({STORE}, "statapp." + target, Append)
        EndIf
    """),
    f"{S}.GetStatDefault": body(f"""
        String value = {I}.GetFormValue({STORE}, "statdef." + Stat)
        If value == ""
            Return ""
        EndIf
        Return StringUtil.Substring(value, 1)
    """),
    f"{S}.GetStatPrepend": [f'Return {I}.GetFormValue({STORE}, "statpre." + Stat)'],
    f"{S}.GetStatAppend": [f'Return {I}.GetFormValue({STORE}, "statapp." + Stat)'],
    f"{S}.ClearStat": body(f"""
        If !HasStat(ActorRef, Stat)
            Return False
        EndIf
        {custom_set("ActorRef", "Stat", '""')}
        Return True
    """),
    f"{S}.SetStat": [custom_set("ActorRef", "Stat", "Value")],
    f"{S}.AdjustBy": body(f"""
        Int value = (GetStat(ActorRef, Stat) as Int) + Adjust
        SetStat(ActorRef, Stat, value as String)
        Return value
    """),
    f"{S}.FloatAdjustBy": body(f"""
        Float value = (GetStat(ActorRef, Stat) as Float) + Adjust
        SetStat(ActorRef, Stat, value as String)
        Return value
    """),
    f"{S}.HasStat": [f'Return {custom_get("ActorRef", "Stat")} != ""'],
    f"{S}.GetStat": body(f"""
        String value = {custom_get("ActorRef", "Stat")}
        If value == ""
            Return GetStatDefault(Stat)
        EndIf
        Return value
    """),
    f"{S}.GetStatString": ["Return GetStat(ActorRef, Stat)"],
    f"{S}.GetStatFloat": ["Return GetStat(ActorRef, Stat) as Float"],
    f"{S}.GetStatInt": ["Return GetStat(ActorRef, Stat) as Int"],
    f"{S}.GetStatLevel": ["Return CalcLevel(GetStatFloat(ActorRef, Stat), Curve)"],
    f"{S}.GetStatTitle": ["Return GetTitle(GetStatLevel(ActorRef, Stat, Curve))"],
    f"{S}.GetStatFull": ["Return GetStatPrepend(Stat) + GetStat(ActorRef, Stat) + GetStatAppend(Stat)"],
    f"{S}.CalcSexuality": body("""
        Int total = Males + Females
        If total <= 0
            Return 100
        EndIf
        Int opposite = Males
        If !IsFemale
            opposite = Females
        EndIf
        Return (opposite * 100) / total
    """),
    f"{S}.CalcLevelFloat": body("""
        If Total <= 0.0
            Return 0.0
        EndIf
        Return Math.Pow(Total / 10.0, Curve)
    """),
    f"{S}.CalcLevel": body("""
        Int level = Math.Floor(CalcLevelFloat(Total, Curve))
        If level > 6
            Return 6
        EndIf
        Return level
    """),
    f"{S}.ZeroFill": body("""
        If StringUtil.GetLength(num) < 2
            Return "0" + num
        EndIf
        Return num
    """),
    f"{S}.ParseTime": body("""
        If time < 0
            time = 0
        EndIf
        Int hours = time / 3600
        Int minutes = (time / 60) % 60
        Int seconds = time % 60
        Return ZeroFill(hours as String) + ":" + ZeroFill(minutes as String) + ":" + ZeroFill(seconds as String)
    """),
    f"{S}.IsSkilled": [f'Return ActorRef && {I}.GetFormValue(ActorRef, "tracked") != ""'],
    f"{S}._SeedActor": body(f"""
        If ActorRef && {I}.GetFormValue(ActorRef, "tracked") == ""
            {I}.SetFormValue(ActorRef, "tracked", "1")
        EndIf
    """),
    f"{S}.SeedActor": ["_SeedActor(ActorRef, 0.0, 0.0)"],
    f"{S}._GetSkill": body(f"""
        String[] names = {I}.SkillNameList()
        If Stat < 0 || Stat >= names.Length
            Return 0.0
        EndIf
        Return {I}.SkillGet(ActorRef, names[Stat])
    """),
    f"{S}.GetSkill": [f"Return {skill_by_name()} as Int"],
    f"{S}.GetSkillFloat": [f"Return {skill_by_name()}"],
    f"{S}._SetSkill": body(f"""
        String[] names = {I}.SkillNameList()
        If Stat >= 0 && Stat < names.Length
            {I}.SkillSet(ActorRef, names[Stat], Value)
        EndIf
    """),
    f"{S}._SetSkil": ["_SetSkill(ActorRef, Stat, Value)"],
    f"{S}.SetSkill": [f"{I}.SkillSet(ActorRef, Skill, Amount as Float)"],
    f"{S}.SetSkillFloat": [f"{I}.SkillSet(ActorRef, Skill, Amount)"],
    f"{S}._AdjustSkill": body(f"""
        String[] names = {I}.SkillNameList()
        If Stat < 0 || Stat >= names.Length
            Return 0.0
        EndIf
        Return {I}.SkillAdjust(ActorRef, names[Stat], By)
    """),
    f"{S}.AdjustSkill": [f"{I}.SkillAdjust(ActorRef, Skill, Amount as Float)"],
    f"{S}.AdjustSkillFloat": [f"{I}.SkillAdjust(ActorRef, Skill, Amount)"],
    f"{S}.GetSkillLevel": [f"Return CalcLevel({skill_by_name()}, Curve)"],
    f"{S}.GetSkillTitle": ["Return GetTitle(GetSkillLevel(ActorRef, Skill, Curve))"],
    f"{S}.GetTitle": body("""
        String[] titles = StringUtil.Split("Unskilled,Novice,Apprentice,Journeyman,Expert,Master,Grand Master", ",")
        If Level < 0
            Return titles[0]
        ElseIf Level >= titles.Length
            Return titles[titles.Length - 1]
        EndIf
        Return titles[Level]
    """),
    f"{S}.GetSkills": body(f"""
        String[] names = {I}.SkillNameList()
        Float[] out = Utility.CreateFloatArray(names.Length)
        Int i = 0
        While i < names.Length
            out[i] = {I}.SkillGet(ActorRef, names[i])
            i += 1
        EndWhile
        Return out
    """),
    f"{S}.GetSkillLevels": body("""
        Float[] out = GetSkills(ActorRef)
        Int i = 0
        While i < out.Length
            out[i] = CalcLevel(out[i]) as Float
            i += 1
        EndWhile
        Return out
    """),
    f"{S}.AddSkillXP": body(f"""
        {I}.SkillAdjust(ActorRef, "Foreplay", Foreplay)
        {I}.SkillAdjust(ActorRef, "Vaginal", Vaginal)
        {I}.SkillAdjust(ActorRef, "Anal", Anal)
        {I}.SkillAdjust(ActorRef, "Oral", Oral)
    """),
    f"{S}.GetPure": [f'Return {I}.SkillGet(ActorRef, "Pure") as Int'],
    f"{S}.GetPureLevel": [f'Return CalcLevel({I}.SkillGet(ActorRef, "Pure"))'],
    f"{S}.GetPureTitle": ["Return GetTitle(GetPureLevel(ActorRef))"],
    f"{S}.GetLewd": [f'Return {I}.SkillGet(ActorRef, "Lewd") as Int'],
    f"{S}.GetLewdLevel": [f'Return CalcLevel({I}.SkillGet(ActorRef, "Lewd"))'],
    f"{S}.GetLewdTitle": ["Return GetTitle(GetLewdLevel(ActorRef))"],
    f"{S}.GetPurity": [f'Return {I}.SkillGet(ActorRef, "Pure") - {I}.SkillGet(ActorRef, "Lewd")'],
    f"{S}.IsPure": ["Return GetPurity(ActorRef) >= 0.0"],
    f"{S}.IsLewd": ["Return GetPurity(ActorRef) < 0.0"],
    f"{S}.AdjustPurity": body(f"""
        If Adjust >= 0.0
            {I}.SkillAdjust(ActorRef, "Pure", Adjust)
        Else
            {I}.SkillAdjust(ActorRef, "Lewd", -Adjust)
        EndIf
        Return GetPurity(ActorRef)
    """),
    f"{S}.GetPurityLevel": body("""
        Float purity = GetPurity(ActorRef)
        If purity < 0.0
            Return -CalcLevel(-purity)
        EndIf
        Return CalcLevel(purity)
    """),
    f"{S}.GetPurityTitle": body("""
        Int level = GetPurityLevel(ActorRef)
        If level < 0
            Return GetLewdTitle(ActorRef)
        EndIf
        Return GetPureTitle(ActorRef)
    """),
    f"{S}.AddPurityXP": body(f"""
        {I}.SkillAdjust(ActorRef, "Pure", Pure)
        {I}.SkillAdjust(ActorRef, "Lewd", Lewd)
    """),
    f"{S}.AddSex": body(f"""
        {I}.SkillAdjust(ActorRef, "SexCount", 1.0)
        {I}.SkillAdjust(ActorRef, "TimeSpent", TimeSpent)
        {I}.SkillSet(ActorRef, "LastSex.GameTime", Utility.GetCurrentGameTime())
        {I}.SkillSet(ActorRef, "LastSex.RealTime", SexLabUtil.GetCurrentGameRealTime())
        {I}.SkillAdjust(ActorRef, "Males", Males as Float)
        {I}.SkillAdjust(ActorRef, "Females", Females as Float)
        {I}.SkillAdjust(ActorRef, "Creatures", Creatures as Float)
        If WithPlayer
            {I}.SkillAdjust(ActorRef, "PlayerSex", 1.0)
        EndIf
        If IsAggressive
            {I}.SkillAdjust(ActorRef, "Aggressor", 1.0)
        EndIf
    """),
    f"{S}.RecordThread": body(f"""
        Float spent = RealTime - StartedAt
        If spent < 0.0
            spent = 0.0
        EndIf
        {I}.SkillAdjust(ActorRef, "SexCount", 1.0)
        {I}.SkillAdjust(ActorRef, "TimeSpent", spent)
        {I}.SkillSet(ActorRef, "LastSex.GameTime", GameTime)
        {I}.SkillSet(ActorRef, "LastSex.RealTime", SexLabUtil.GetCurrentGameRealTime())
        If WithPlayer && ActorRef != Game.GetPlayer()
            {I}.SkillAdjust(ActorRef, "PlayerSex", 1.0)
        EndIf
        If VictimRef == ActorRef
            {I}.SkillAdjust(ActorRef, "Victim", 1.0)
        ElseIf VictimRef
            {I}.SkillAdjust(ActorRef, "Aggressor", 1.0)
        EndIf
        If SkillXP && SkillXP.Length >= 4
            {I}.SkillAdjust(ActorRef, "Foreplay", SkillXP[0])
            {I}.SkillAdjust(ActorRef, "Vaginal", SkillXP[1])
            {I}.SkillAdjust(ActorRef, "Anal", SkillXP[2])
            {I}.SkillAdjust(ActorRef, "Oral", SkillXP[3])
        EndIf
    """),
    f"{S}.AddPartners": body(f"""
        Bool isVictim = Victims && Victims.Find(ActorRef) >= 0
        Int i = 0
        While AllPositions && i < AllPositions.Length
            Actor other = AllPositions[i]
            Int encounter = 0
            If isVictim && Victims.Find(other) < 0
                encounter = 1
            ElseIf !isVictim && Victims && Victims.Find(other) >= 0
                encounter = 2
            EndIf
            {I}.AddEncounter(ActorRef, other, encounter)
            i += 1
        EndWhile
    """),
    f"{S}.SexCount": [f'Return {I}.SkillGet(ActorRef, "SexCount") as Int'],
    f"{S}.HadSex": ["Return SexCount(ActorRef) > 0"],
    f"{S}.PlayerSexCount": [f'Return {I}.SkillGet(ActorRef, "PlayerSex") as Int'],
    f"{S}.HadPlayerSex": ["Return PlayerSexCount(ActorRef) > 0"],
    f"{S}.LastSexPartner": [f'Return {I}.LastOf(ActorRef, "partner")'],
    f"{S}.HasHadSexTogether": [f'Return ActorRef1 && ActorRef2 && {I}.GetFormValue(ActorRef1, "met." + ActorRef2.GetFormID()) != ""'],
    f"{S}.LastAggressor": [f'Return {I}.LastOf(ActorRef, "aggressor")'],
    f"{S}.WasVictimOf": [f'Return VictimRef && AggressorRef && {I}.GetFormValue(VictimRef, "vic." + AggressorRef.GetFormID()) != ""'],
    f"{S}.LastVictim": [f'Return {I}.LastOf(ActorRef, "victim")'],
    f"{S}.WasAggressorTo": [f'Return VictimRef && AggressorRef && {I}.GetFormValue(AggressorRef, "asl." + VictimRef.GetFormID()) != ""'],
    f"{S}.CleanActorList": body(f"""
        String prefix = "met."
        If List == "Victims"
            prefix = "asl."
        ElseIf List == "Aggressors"
            prefix = "vic."
        EndIf
        Actor[] found = {I}.ActorsUnder(ActorRef, prefix)
        Form[] out = Utility.CreateFormArray(found.Length)
        Int i = 0
        While i < found.Length
            out[i] = found[i]
            i += 1
        EndWhile
        Return out
    """),
    f"{S}.LastActorInList": body(f"""
        If List == "Victims"
            Return {I}.LastOf(ActorRef, "victim")
        ElseIf List == "Aggressors"
            Return {I}.LastOf(ActorRef, "aggressor")
        EndIf
        Return {I}.LastOf(ActorRef, "partner")
    """),
    f"{S}.MostUsedPlayerSexPartner": body("""
        Actor[] top = MostUsedPlayerSexPartners(1)
        If top.Length == 0
            Return None
        EndIf
        Return top[0]
    """),
    f"{S}.MostUsedPlayerSexPartner2": ["Return MostUsedPlayerSexPartner()"],
    f"{S}.MostUsedPlayerSexPartners": body(f"""
        Actor player = Game.GetPlayer()
        Actor[] partners = {I}.ActorsUnder(player, "met.")
        Int[] counts = Utility.CreateIntArray(partners.Length)
        Int i = 0
        While i < partners.Length
            counts[i] = {I}.GetFormValue(player, "met." + partners[i].GetFormID()) as Int
            i += 1
        EndWhile
        Actor[] out = {I}.ActorsOfSize(0)
        While out.Length < MaxActors && out.Length < partners.Length
            Int best = SexLabUtil.IntMinMaxIndex(counts, True)
            If best < 0 || counts[best] < 0
                Return out
            EndIf
            out = sslUtility.PushActor(partners[best], out)
            counts[best] = -1
        EndWhile
        Return out
    """),
    f"{S}.AdjustSexuality": body(f"""
        Int g = {I}.Gender(ActorRef)
        Int same = Males
        Int other = Females
        If g == 1
            same = Females
            other = Males
        EndIf
        {I}.SkillSet(ActorRef, "Sexuality", sslUtility.ClampFloat({I}.SkillGet(ActorRef, "Sexuality") + other - same, 0.0, 100.0))
    """),
    f"{S}.GetSexuality": [f'Return {I}.SkillGet(ActorRef, "Sexuality") as Int'],
    f"{S}.GetSexualityTitle": body("""
        If IsStraight(ActorRef)
            Return "Heterosexual"
        ElseIf IsGay(ActorRef)
            Return "Homosexual"
        EndIf
        Return "Bisexual"
    """),
    f"{S}.IsStraight": ["Return GetSexuality(ActorRef) >= 65"],
    f"{S}.IsBisexual": ["Return GetSexuality(ActorRef) < 65 && GetSexuality(ActorRef) > 35"],
    f"{S}.IsGay": ["Return GetSexuality(ActorRef) <= 35"],
    f"{S}.LastSexGameTime": [f'Return {I}.SkillGet(ActorRef, "LastSex.GameTime")'],
    f"{S}.DaysSinceLastSex": since("1.0"),
    f"{S}.HoursSinceLastSex": since("24.0"),
    f"{S}.MinutesSinceLastSex": since("1440.0"),
    f"{S}.SecondsSinceLastSex": since("86400.0"),
    f"{S}.LastSexTimerString": ["Return ParseTime(SecondsSinceLastSex(ActorRef) as Int)"],
    f"{S}.LastSexRealTime": [f'Return {I}.SkillGet(ActorRef, "LastSex.RealTime")'],
    f"{S}.SecondsSinceLastSexRealTime": since("1.0", True),
    f"{S}.MinutesSinceLastSexRealTime": since("(1.0 / 60.0)", True),
    f"{S}.HoursSinceLastSexRealTime": since("(1.0 / 3600.0)", True),
    f"{S}.DaysSinceLastSexRealTime": since("(1.0 / 86400.0)", True),
    f"{S}.LastSexTimerStringRealTime": ["Return ParseTime(SecondsSinceLastSexRealTime(ActorRef) as Int)"],
    f"{S}.GetHighestRelationshipRankInList": body("""
        Int best = -4
        Int i = 0
        While ActorList && i < ActorList.Length
            If ActorList[i] && ActorList[i] != ActorRef && ActorRef.GetRelationshipRank(ActorList[i]) > best
                best = ActorRef.GetRelationshipRank(ActorList[i])
            EndIf
            i += 1
        EndWhile
        Return best
    """),
    f"{S}.TrimList": [],
    f"{S}._ResetStats": [f"{I}.ResetStats(ActorRef)"],
    f"{S}.ResetStats": [f"{I}.ResetStats(ActorRef)"],
    f"{S}.EmptyStats": [f"{I}.ResetStats(ActorRef)"],
    f"{S}.GetAllSkilledActors": [f'Return {I}.ActorsWithValue("tracked")'],
    f"{S}.ClearNPCSexSkills": body(f"""
        Actor[] tracked = {I}.ActorsWithValue("tracked")
        Actor player = Game.GetPlayer()
        Int i = 0
        While i < tracked.Length
            If tracked[i] != player
                {I}.ResetStats(tracked[i])
            EndIf
            i += 1
        EndWhile
    """),
    f"{S}.ClearCustomStats": [f'{I}.ClearFormValues(FormRef, "custom.")'],
    f"{S}.GetGender": [f"Return {I}.Gender(ActorRef)"],
    f"{S}.StatID": [f"Return {I}.SkillNameList().Find(Name)"],
    f"{S}.PrintSkills": body(f"""
        String[] names = {I}.SkillNameList()
        String out = ""
        Int i = 0
        While i < names.Length
            out += names[i] + "=" + {I}.SkillGet(ActorRef, names[i]) + " "
            i += 1
        EndWhile
        Return out
    """),
    f"{S}.HasInt": [f"Return HasStat(ActorRef, Stat) || ({I}.IsSkillName(Stat) && {I}.SkillGet(ActorRef, Stat) != 0.0)"],
    f"{S}.HasFloat": [f"Return HasStat(ActorRef, Stat) || ({I}.IsSkillName(Stat) && {I}.SkillGet(ActorRef, Stat) != 0.0)"],
    f"{S}.HasStr": ["Return HasStat(ActorRef, Stat)"],
    f"{S}.GetInt": body(f"""
        If {I}.IsSkillName(Stat)
            Return {I}.SkillGet(ActorRef, Stat) as Int
        EndIf
        Return GetStat(ActorRef, Stat) as Int
    """),
    f"{S}.GetFloat": body(f"""
        If {I}.IsSkillName(Stat)
            Return {I}.SkillGet(ActorRef, Stat)
        EndIf
        Return GetStat(ActorRef, Stat) as Float
    """),
    f"{S}.GetStr": ["Return GetStat(ActorRef, Stat)"],
    f"{S}.SetInt": body(f"""
        If {I}.IsSkillName(Stat)
            {I}.SkillSet(ActorRef, Stat, Value)
        Else
            SetStat(ActorRef, Stat, Value as String)
        EndIf
    """),
    f"{S}.SetFloat": body(f"""
        If {I}.IsSkillName(Stat)
            {I}.SkillSet(ActorRef, Stat, Value)
        Else
            SetStat(ActorRef, Stat, Value as String)
        EndIf
    """),
    f"{S}.SetStr": ["SetStat(ActorRef, Stat, Value)"],
    f"{S}.ClearInt": body(f"""
        If {I}.IsSkillName(Stat)
            {I}.SkillSet(ActorRef, Stat, 0.0)
        EndIf
        ClearStat(ActorRef, Stat)
    """),
    f"{S}.ClearFloat": body(f"""
        If {I}.IsSkillName(Stat)
            {I}.SkillSet(ActorRef, Stat, 0.0)
        EndIf
        ClearStat(ActorRef, Stat)
    """),
    f"{S}.ClearStr": ["ClearStat(ActorRef, Stat)"],
    f"{S}.AdjustInt": body(f"""
        If {I}.IsSkillName(Stat)
            {I}.SkillAdjust(ActorRef, Stat, Amount)
        Else
            AdjustBy(ActorRef, Stat, Amount)
        EndIf
    """),
    f"{S}.AdjustFloat": body(f"""
        If {I}.IsSkillName(Stat)
            {I}.SkillAdjust(ActorRef, Stat, Amount)
        Else
            FloatAdjustBy(ActorRef, Stat, Amount)
        EndIf
    """),
    f"{S}.GetEveryStatisticID": [f"Return {I}.SkillNameList()"],
    f"{S}.GetLegacyStatistic": ["Return _GetSkill(akActor, id)"],
    f"{S}.GetAllLegycSkills": ["Return GetSkills(akActor)"],
    f"{S}.SetLegacyStatistic": ["_SetSkill(akActor, id, afValue)"],
    f"{S}.SkillNames": [f"Return {I}.SkillNameList()"],
    f"{S}.StatTitles": ['Return StringUtil.Split("Unskilled,Novice,Apprentice,Journeyman,Expert,Master,Grand Master", ",")'],

    f"{N}.GetAllTrackedActors": [f'Return {I}.ActorsWithValue("tracked")'],
    f"{N}.GetAllTrackedUniqueActorsSorted": body(f"""
        Actor[] tracked = {I}.ActorsWithValue("tracked")
        Actor[] out = {I}.ActorsOfSize(0)
        Int i = 0
        While i < tracked.Length
            If tracked[i].GetLeveledActorBase().IsUnique()
                out = sslUtility.PushActor(tracked[i], out)
            EndIf
            i += 1
        EndWhile
        Return out
    """),
    f"{N}.GetStatistic": [f"Return {I}.SkillGet(akActor, {I}.StatisticKey(id))"],
    f"{N}.SetStatistic": [f"{I}.SkillSet(akActor, {I}.StatisticKey(id), afValue)"],
    f"{N}.GetSexuality": [f'Return MapSexuality({I}.SkillGet(akActor, "Sexuality"))'],
    f"{N}.MapSexuality": body("""
        If aiSexualityStat >= 65.0
            Return 0
        ElseIf aiSexualityStat <= 35.0
            Return 1
        EndIf
        Return 2
    """),
    f"{N}.SetSexuality": body(f"""
        Float value = 100.0
        If mapping == 1
            value = 0.0
        ElseIf mapping == 2
            value = 50.0
        EndIf
        {I}.SkillSet(akActor, "Sexuality", value)
    """),
    f"{N}.SetCustomStatFlt": [custom_set("akActor", "asStat", "afValue as String")],
    f"{N}.SetCustomStatStr": [custom_set("akActor", "asStat", "asValue")],
    f"{N}.GetCustomStatFlt": body(f"""
        String value = {custom_get("akActor", "asStat")}
        If value == ""
            Return afDefault
        EndIf
        Return value as Float
    """),
    f"{N}.GetCustomStatStr": body(f"""
        String value = {custom_get("akActor", "asStat")}
        If value == ""
            Return asDefault
        EndIf
        Return value
    """),
    f"{N}.HasCustomStat": [f'Return {custom_get("akActor", "asStat")} != ""'],
    f"{N}.DeleteCustomStat": [custom_set("akActor", "asStat", '""')],
    f"{N}.GetAllCustomStatIDs": [f'Return {I}.GetFormKeys(akActor, "custom.")'],
    f"{N}.GetAllEncounters": [f'Return {I}.ActorsUnder(akActor, "met.")'],
    f"{N}.GetAllEncounteredVictims": [f'Return {I}.ActorsUnder(akActor, "asl.")'],
    f"{N}.GetAllEncounteredAssailants": [f'Return {I}.ActorsUnder(akActor, "vic.")'],
    f"{N}.GetMostRecentEncounter": body(f"""
        If aiEncounterType == 1
            Return {I}.LastOf(akActor, "aggressor")
        ElseIf aiEncounterType == 2
            Return {I}.LastOf(akActor, "victim")
        ElseIf aiEncounterType == 3
            Return {I}.LastOf(akActor, "dominant")
        ElseIf aiEncounterType == 4
            Return {I}.LastOf(akActor, "submissive")
        EndIf
        Return {I}.LastOf(akActor, "partner")
    """),
    f"{N}.GetLastEncounterTime": [f'Return {I}.GetFormValue(akActor, "metlast." + akPartner.GetFormID()) as Float'],
    f"{N}.GetTimesMet": times("met"),
    f"{N}.GetTimesVictimzed": times("vic", partner="akAssailant"),
    f"{N}.GetTimesAssaulted": times("asl", partner="akVictim"),
    f"{N}.GetTimesSubmissive": times("sub"),
    f"{N}.GetTimesDominant": times("dom"),
    f"{N}.AddEncounter": [f"{I}.AddEncounter(akActor, akPartner, aiEncounterType)"],
    f"{N}.ResetStatistics": [f"{I}.ResetStats(akActor)"],
}

FUNCTIONS = {k: v for k, v in FUNCTIONS.items() if v}

INERT = {
    f"{S}.{n}" for n in ("TrimList", "Setup", "UpgradeLegacyStats", "ClearLegacyStats", "Tester")
}
