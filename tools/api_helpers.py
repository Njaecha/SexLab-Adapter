import textwrap


def body(text):
    lines = textwrap.dedent(text).strip("\n").splitlines()
    out = []
    for line in lines:
        stripped = line.lstrip(" ")
        out.append("\t" * ((len(line) - len(stripped)) // 4) + stripped)
    return out


def ladder(type_name, var="size", limit=128):
    lines = [f"If {var} <= 0", "\tReturn None"]
    for n in range(1, limit + 1):
        lines += [f"ElseIf {var} == {n}", f"\tReturn new {type_name}[{n}]"]
    lines += ["EndIf", f"Return new {type_name}[{limit}]"]
    return lines


def resize(type_name, maker):
    return body(f"""
        {type_name}[] out = {maker}(size)
        Int i = 0
        While i < out.Length && Array && i < Array.Length
            out[i] = Array[i]
            i += 1
        EndWhile
        Return out
    """)


def push(type_name, maker):
    return body(f"""
        Int n = 0
        If Array
            n = Array.Length
        EndIf
        {type_name}[] out = {maker}(n + 1)
        Int i = 0
        While i < n
            out[i] = Array[i]
            i += 1
        EndWhile
        out[n] = var
        Return out
    """)


def merge(type_name, maker, first="Push", second="Array"):
    return body(f"""
        Int a = 0
        Int b = 0
        If {second}
            a = {second}.Length
        EndIf
        If {first}
            b = {first}.Length
        EndIf
        {type_name}[] out = {maker}(a + b)
        Int i = 0
        While i < a
            out[i] = {second}[i]
            i += 1
        EndWhile
        i = 0
        While i < b
            out[a + i] = {first}[i]
            i += 1
        EndWhile
        Return out
    """)


def increase(type_name, maker):
    return body(f"""
        Int n = 0
        If Array
            n = Array.Length
        EndIf
        {type_name}[] out = {maker}(n + by)
        Int i = 0
        While i < n && i < out.Length
            out[i] = Array[i]
            i += 1
        EndWhile
        Return out
    """)


def trim(type_name, maker):
    return body(f"""
        {type_name}[] out = {maker}(len)
        Int i = 0
        While i < out.Length && Array && i < Array.Length
            out[i] = Array[i]
            i += 1
        EndWhile
        Return out
    """)


U = "sslUtility"
S = "SexLabUtil"

FUNCTIONS = {
    f"{S}.StartSex": ["Return SexLabUtil.GetAPI().StartSex(sexActors, anims, victim, centerOn, allowBed, hook)"],
    f"{S}.NewThread": ["Return SexLabUtil.GetAPI().NewThread(timeout)"],
    f"{S}.QuickStart": ["Return SexLabUtil.GetAPI().QuickStart(a1, a2, a3, a4, a5, victim, hook, animationTags)"],
    f"{S}.StartScene": ["Return SexLabUtil.GetAPI().StartScene(akPositions, asTags, akSubmissive, akCenter, aiFurniture, asHook)"],
    f"{S}.StartSceneEx": ["Return SexLabUtil.GetAPI().StartSceneEx(akPositions, asAnims, akSubmissive, asContext, akCenter, aiFurniture, asHook)"],
    f"{S}.StartSceneQuick": ["Return SexLabUtil.GetAPI().StartSceneQuick(akActor1, akActor2, akActor3, akActor4, akActor5, akSubmissive, asTags, asHook)"],
    f"{S}.ActorName": body("""
        If !ActorRef
            Return ""
        EndIf
        Return ActorRef.GetLeveledActorBase().GetName()
    """),
    f"{S}.GetGender": ["Return SexLabInterface.Gender(ActorRef)"],
    f"{S}.GetSex": ["Return SexLabInterface.ActorSex(akActor)"],
    f"{S}.IsActorActive": ["Return SexLabInterface.IsActorActive(ActorRef)"],
    f"{S}.IsValidActor": ["Return SexLabInterface.IsValidActor(ActorRef)"],
    f"{S}.HasCreature": ['Return ActorRef && SexLabInterface.RaceKey(ActorRef.GetLeveledActorBase().GetRace()) != ""'],
    f"{S}.HasRace": ['Return SexLabInterface.RaceKey(RaceRef) != ""'],
    f"{S}.MakeGenderTag": body("""
        Int f = SexLabInterface.CountGender(Positions, 1)
        Int m = SexLabInterface.CountGender(Positions, 0)
        Int c = SexLabInterface.CountGender(Positions, 2)
        Return GetGenderTag(f, m, c)
    """),
    f"{S}.GetGenderTag": body("""
        String out = ""
        Int i = 0
        While i < Females
            out += "F"
            i += 1
        EndWhile
        i = 0
        While i < Males
            out += "M"
            i += 1
        EndWhile
        i = 0
        While i < Creatures
            out += "C"
            i += 1
        EndWhile
        Return out
    """),
    f"{S}.GetReverseGenderTag": body("""
        String out = ""
        Int i = 0
        While i < Creatures
            out += "C"
            i += 1
        EndWhile
        i = 0
        While i < Males
            out += "M"
            i += 1
        EndWhile
        i = 0
        While i < Females
            out += "F"
            i += 1
        EndWhile
        Return out
    """),
    f"{S}.IsActor": ["Return FormRef as Actor != None"],
    f"{S}.IsImportant": body("""
        If !ActorRef
            Return False
        EndIf
        ActorBase base = ActorRef.GetLeveledActorBase()
        Return ActorRef.IsEssential() || base.IsEssential() || (Strict && (base.IsProtected() || base.IsUnique()))
    """),
    f"{S}.GetPluginVersion": ["Return GetVersion()"],
    f"{S}.HasKeywordSub": body("""
        If !ObjRef || LookFor == ""
            Return False
        EndIf
        Int i = ObjRef.GetNumKeywords()
        While i > 0
            i -= 1
            Keyword k = ObjRef.GetNthKeyword(i)
            If k && StringUtil.Find(k.GetString(), LookFor) >= 0
                Return True
            EndIf
        EndWhile
        Return False
    """),
    f"{S}.RemoveSubString": ["Return sslUtility.RemoveString(InputString, RemoveString)"],
    f"{S}.PrintConsole": ["SexLabInterface.PrintConsole(output)"],
    f"{S}.FloatIfElse": body("""
        If isTrue
            Return returnTrue
        EndIf
        Return returnFalse
    """),
    f"{S}.MakeActorArray": ["Return SexLabInterface.ActorArray(Actor1, Actor2, Actor3, Actor4, Actor5)"],
    f"{S}.IntMinMaxValue": body("""
        Int i = IntMinMaxIndex(searchArray, findHighestValue)
        If i < 0
            Return 0
        EndIf
        Return searchArray[i]
    """),
    f"{S}.IntMinMaxIndex": body("""
        If !searchArray || searchArray.Length == 0
            Return -1
        EndIf
        Int best = 0
        Int i = 1
        While i < searchArray.Length
            If (findHighestValue && searchArray[i] > searchArray[best]) || (!findHighestValue && searchArray[i] < searchArray[best])
                best = i
            EndIf
            i += 1
        EndWhile
        Return best
    """),
    f"{S}.FloatMinMaxValue": body("""
        Int i = FloatMinMaxIndex(searchArray, findHighestValue)
        If i < 0
            Return 0.0
        EndIf
        Return searchArray[i]
    """),
    f"{S}.FloatMinMaxIndex": body("""
        If !searchArray || searchArray.Length == 0
            Return -1
        EndIf
        Int best = 0
        Int i = 1
        While i < searchArray.Length
            If (findHighestValue && searchArray[i] > searchArray[best]) || (!findHighestValue && searchArray[i] < searchArray[best])
                best = i
            EndIf
            i += 1
        EndWhile
        Return best
    """),
    f"{S}.GetCurrentGameRealTime": body("""
        GlobalVariable scale = Game.GetFormFromFile(0x3A, "Skyrim.esm") as GlobalVariable
        Float rate = 20.0
        If scale && scale.GetValue() > 0.0
            rate = scale.GetValue()
        EndIf
        Return Utility.GetCurrentGameTime() * 86400.0 / rate
    """),
    f"{S}.GetCurrentGameTimeHours": ["Return Utility.GetCurrentGameTime() * 24.0"],
    f"{S}.GetCurrentGameTimeMinutes": ["Return Utility.GetCurrentGameTime() * 1440.0"],
    f"{S}.GetCurrentGameTimeSeconds": ["Return Utility.GetCurrentGameTime() * 86400.0"],
    f"{S}.Wait": ["Utility.Wait(seconds)"],
    f"{S}.Log": body("""
        String line = "[SexLab] " + source + " " + type + ": " + msg
        Debug.Trace(line)
        If StringUtil.Find(display, "console") >= 0
            SexLabInterface.PrintConsole(line)
        EndIf
        If StringUtil.Find(display, "notif") >= 0
            Debug.Notification(msg)
        EndIf
    """),
    f"{S}.DebugLog": body("""
        Debug.Trace("[SexLab] " + Type + ": " + Log)
        If DebugMode
            SexLabInterface.PrintConsole("[SexLab] " + Type + ": " + Log)
        EndIf
    """),
    f"{S}.Timer": body("""
        Float now = Utility.GetCurrentRealTime()
        Debug.Trace("[SexLab] Timer " + Log + ": " + (now - Timestamp) + "s")
        Return now
    """),
    f"{S}.EnableFreeCamera": ["SexLabInterface.SetFreeCamera(Enabling)"],
    f"{S}.ToggleFreeCamera": body("""
        If aiForceState < 0
            SexLabInterface.SetFreeCamera(!SexLabInterface.InFreeCamera())
        Else
            SexLabInterface.SetFreeCamera(aiForceState > 0)
        EndIf
    """),
    f"{S}.GetVersionPack": body("""
        Int[] out = Utility.CreateIntArray(3)
        out[0] = 1
        out[1] = 66
        out[2] = 3
        Return out
    """),
    f"{S}.IsGamePausedOrFrozen": ["Return Utility.IsInMenuMode()"],
    f"{S}.IsGodModeEnabled": ["Return SexLabInterface.IsGodMode()"],
    f"{S}.GetTranslation": ["Return asStr"],
    f"{S}.ShuffleStringArray": body("""
        Int n = 0
        If asArray
            n = asArray.Length
        EndIf
        String[] out = Utility.CreateStringArray(n)
        Int i = 0
        While i < n
            out[i] = asArray[i]
            i += 1
        EndWhile
        i = n
        While i > 1
            i -= 1
            Int j = Utility.RandomInt(0, i)
            String tmp = out[i]
            out[i] = out[j]
            out[j] = tmp
        EndWhile
        If asSetFirst != ""
            i = 0
            While i < n
                If out[i] == asSetFirst
                    out[i] = out[0]
                    out[0] = asSetFirst
                    i = n
                EndIf
                i += 1
            EndWhile
        EndIf
        If aiMaxLen > 0 && n > aiMaxLen
            Return Utility.ResizeStringArray(out, aiMaxLen)
        EndIf
        Return out
    """),
    f"{S}.MergeSplitTags": body("""
        String[] wanted = sslUtility.ClearEmpty(sslUtility.ArgString(asTags))
        String[] blocked = sslUtility.ClearEmpty(sslUtility.ArgString(asTagsSuppress))
        String[] out = Utility.CreateStringArray(wanted.Length + blocked.Length)
        Int i = 0
        While i < wanted.Length
            If abRequireAll
                out[i] = wanted[i]
            Else
                out[i] = "~" + wanted[i]
            EndIf
            i += 1
        EndWhile
        Int j = 0
        While j < blocked.Length
            out[i + j] = "-" + blocked[j]
            j += 1
        EndWhile
        Return out
    """),
    f"{S}.ActorNames": body("""
        Int n = 0
        If ActorRefs
            n = ActorRefs.Length
        EndIf
        String[] out = Utility.CreateStringArray(n)
        Int i = 0
        While i < n
            out[i] = ActorName(ActorRefs[i])
            i += 1
        EndWhile
        Return out
    """),
    f"{S}.ForceThirdPerson": ["Game.ForceThirdPerson()"],

    f"{U}.AnimationArray": ladder("sslBaseAnimation"),
    f"{U}.VoiceArray": ladder("sslBaseVoice"),
    f"{U}.ExpressionArray": ladder("sslBaseExpression"),
    f"{U}.BaseObjectArray": ladder("sslBaseObject"),
    f"{U}.ThreadHookArray": ladder("SexLabThreadHook"),
    f"{U}.BoolArray": ["Return Utility.CreateBoolArray(size)"],
    f"{U}.FloatArray": ["Return Utility.CreateFloatArray(size)"],
    f"{U}.IntArray": ["Return Utility.CreateIntArray(size)"],
    f"{U}.StringArray": ["Return Utility.CreateStringArray(size)"],
    f"{U}.FormArray": ["Return Utility.CreateFormArray(size)"],
    f"{U}.ActorArray": ["Return SexLabInterface.ActorsOfSize(size)"],
    f"{U}.EmptyAnimationArray": ["Return None"],
    f"{U}.EmptyIntArray": ["Return Utility.CreateIntArray(0)"],
    f"{U}.EmptyFloatArray": ["Return Utility.CreateFloatArray(0)"],
    f"{U}.EmptyStringArray": ["Return Utility.CreateStringArray(0)"],
    f"{U}.EmptyBoolArray": ["Return Utility.CreateBoolArray(0)"],
    f"{U}.EmptyFormArray": ["Return Utility.CreateFormArray(0)"],
    f"{U}.PushAnimation": push("sslBaseAnimation", "AnimationArray"),
    f"{U}.PushActor": push("Actor", "ActorArray"),
    f"{U}.PushInt": push("Int", "IntArray"),
    f"{U}.PushFloat": push("Float", "FloatArray"),
    f"{U}.PushString": push("String", "StringArray"),
    f"{U}.PushBool": push("Bool", "BoolArray"),
    f"{U}.PushForm": push("Form", "FormArray"),
    f"{U}.PushThreadHook": [l.replace("= var", "= NewHook") for l in push("SexLabThreadHook", "ThreadHookArray")],
    f"{U}.IncreaseAnimation": increase("sslBaseAnimation", "AnimationArray"),
    f"{U}.IncreaseInt": increase("Int", "IntArray"),
    f"{U}.IncreaseFloat": increase("Float", "FloatArray"),
    f"{U}.IncreaseString": increase("String", "StringArray"),
    f"{U}.IncreaseBool": increase("Bool", "BoolArray"),
    f"{U}.IncreaseForm": increase("Form", "FormArray"),
    f"{U}.TrimIntArray": trim("Int", "IntArray"),
    f"{U}.TrimFloatArray": trim("Float", "FloatArray"),
    f"{U}.TrimStringArray": trim("String", "StringArray"),
    f"{U}.TrimBoolArray": trim("Bool", "BoolArray"),
    f"{U}.MergeIntArray": merge("Int", "IntArray"),
    f"{U}.MergeFloatArray": merge("Float", "FloatArray"),
    f"{U}.MergeStringArray": merge("String", "StringArray"),
    f"{U}.MergeBoolArray": merge("Bool", "BoolArray"),
    f"{U}.MergeFormArray": merge("Form", "FormArray"),
    f"{U}.MergeAnimationLists": merge("sslBaseAnimation", "AnimationArray", first="List2", second="List1"),
    f"{U}.MakeActorArray": ["Return SexLabInterface.ActorArray(Actor1, Actor2, Actor3, Actor4, Actor5)"],
    f"{U}.AnimationIfElse": body("""
        If isTrue
            Return returnTrue
        EndIf
        Return returnFalse
    """),
    f"{U}.FilterTaggedAnimations": body("""
        Int n = 0
        If Anims
            n = Anims.Length
        EndIf
        Bool[] keep = Utility.CreateBoolArray(n)
        Int count = 0
        Int i = 0
        While i < n
            keep[i] = Anims[i] && Anims[i].HasOneTag(Tags) == HasTag
            If keep[i]
                count += 1
            EndIf
            i += 1
        EndWhile
        sslBaseAnimation[] out = AnimationArray(count)
        Int j = 0
        i = 0
        While i < n
            If keep[i]
                out[j] = Anims[i]
                j += 1
            EndIf
            i += 1
        EndWhile
        Return out
    """),
    f"{U}.RemoveTaggedAnimations": ["Return FilterTaggedAnimations(Anims, Tags, False)"],
    f"{U}.FindTaggedAnimations": body("""
        Int n = 0
        If Anims
            n = Anims.Length
        EndIf
        Bool[] out = Utility.CreateBoolArray(n)
        Int i = 0
        While i < n
            out[i] = Anims[i] && Anims[i].HasOneTag(Tags)
            i += 1
        EndWhile
        Return out
    """),
    f"{U}.AnimationArrayIfElse": body("""
        If isTrue
            Return returnTrue
        EndIf
        Return returnFalse
    """),
    f"{U}.ShuffleAnimations": body("""
        Int n = 0
        If Anims
            n = Anims.Length
        EndIf
        sslBaseAnimation[] out = AnimationArray(n)
        Int i = 0
        While i < n
            out[i] = Anims[i]
            i += 1
        EndWhile
        i = n
        While i > 1
            i -= 1
            Int j = Utility.RandomInt(0, i)
            sslBaseAnimation tmp = out[i]
            out[i] = out[j]
            out[j] = tmp
        EndWhile
        Return out
    """),
    f"{U}.RemoveDupesFromList": body("""
        Int n = 0
        If List
            n = List.Length
        EndIf
        Bool[] keep = Utility.CreateBoolArray(n)
        Int count = 0
        Int i = 0
        While i < n
            keep[i] = List[i] != None && (!Removing || Removing.Find(List[i]) < 0)
            If keep[i] && PreventAll && List.Find(List[i]) < i
                keep[i] = False
            EndIf
            If keep[i]
                count += 1
            EndIf
            i += 1
        EndWhile
        sslBaseAnimation[] out = AnimationArray(count)
        Int j = 0
        i = 0
        While i < n
            If keep[i]
                out[j] = List[i]
                j += 1
            EndIf
            i += 1
        EndWhile
        Return out
    """),
    f"{U}.GetAnimationNames": body("""
        Int n = 0
        If List
            n = List.Length
        EndIf
        String[] out = Utility.CreateStringArray(n)
        Int i = 0
        While i < n
            If List[i]
                out[i] = List[i].Name
            EndIf
            i += 1
        EndWhile
        Return out
    """),
    f"{U}.GetAllAnimationTagsInArray": body("""
        String[] out = Utility.CreateStringArray(0)
        Int i = 0
        While List && i < List.Length
            If List[i]
                String[] tags = List[i].GetTags()
                Int j = 0
                While tags && j < tags.Length
                    If tags[j] != "" && out.Find(tags[j]) < 0
                        out = PushString(tags[j], out)
                    EndIf
                    j += 1
                EndWhile
            EndIf
            i += 1
        EndWhile
        Return out
    """),
    f"{U}.IndexTravel": body("""
        If ArrayLength <= 0
            Return 0
        EndIf
        If Reverse
            CurrentIndex -= 1
        Else
            CurrentIndex += 1
        EndIf
        Return WrapIndex(CurrentIndex, ArrayLength)
    """),
    f"{U}.WrapIndex": body("""
        If len <= 0
            Return 0
        EndIf
        While index < 0
            index += len
        EndWhile
        Return index % len
    """),
    f"{U}.Trim": body("""
        Int a = 0
        Int b = StringUtil.GetLength(var)
        While a < b && (StringUtil.GetNthChar(var, a) == " " || StringUtil.GetNthChar(var, a) == "\\t")
            a += 1
        EndWhile
        While b > a && (StringUtil.GetNthChar(var, b - 1) == " " || StringUtil.GetNthChar(var, b - 1) == "\\t")
            b -= 1
        EndWhile
        If b <= a
            Return ""
        EndIf
        Return StringUtil.Substring(var, a, b - a)
    """),
    f"{U}.RemoveString": body("""
        Int cut = StringUtil.GetLength(toRemove)
        If cut == 0
            Return str
        EndIf
        Int at = StringUtil.Find(str, toRemove, startindex)
        While at >= 0
            String head = ""
            If at > 0
                head = StringUtil.Substring(str, 0, at)
            EndIf
            str = head + StringUtil.Substring(str, at + cut)
            at = StringUtil.Find(str, toRemove, at)
        EndWhile
        Return str
    """),
    f"{U}.MakeArgs": body("""
        String out = arg1
        If arg2 != ""
            out += delimiter + arg2
        EndIf
        If arg3 != ""
            out += delimiter + arg3
        EndIf
        If arg4 != ""
            out += delimiter + arg4
        EndIf
        If arg5 != ""
            out += delimiter + arg5
        EndIf
        Return out
    """),
    f"{U}.ArgString": body("""
        String[] parts = StringUtil.Split(args, delimiter)
        Int i = 0
        While parts && i < parts.Length
            parts[i] = Trim(parts[i])
            i += 1
        EndWhile
        Return parts
    """),
    f"{U}.CountNone": body("""
        Int count = 0
        Int i = 0
        While Array && i < Array.Length
            If !Array[i]
                count += 1
            EndIf
            i += 1
        EndWhile
        Return count
    """),
    f"{U}.CountNoneThreadHook": body("""
        Int count = 0
        Int i = 0
        While Array && i < Array.Length
            If !Array[i]
                count += 1
            EndIf
            i += 1
        EndWhile
        Return count
    """),
    f"{U}.CountTrue": body("""
        Int count = 0
        Int i = 0
        While Array && i < Array.Length
            If Array[i]
                count += 1
            EndIf
            i += 1
        EndWhile
        Return count
    """),
    f"{U}.CountEmpty": body("""
        Int count = 0
        Int i = 0
        While Array && i < Array.Length
            If Array[i] == ""
                count += 1
            EndIf
            i += 1
        EndWhile
        Return count
    """),
    f"{U}.SliceIntArray": body("""
        Int n = 0
        If Array
            n = Array.Length
        EndIf
        If endindex < 0 || endindex >= n
            endindex = n - 1
        EndIf
        If startindex < 0
            startindex = 0
        EndIf
        If endindex < startindex
            Return Utility.CreateIntArray(0)
        EndIf
        Int[] out = Utility.CreateIntArray(endindex - startindex + 1)
        Int i = 0
        While i < out.Length
            out[i] = Array[startindex + i]
            i += 1
        EndWhile
        Return out
    """),
    f"{U}.AddFloatValues": body("""
        Float total = 0.0
        Int i = 0
        While Array && i < Array.Length
            total += Array[i]
            i += 1
        EndWhile
        Return total
    """),
    f"{U}.AddIntValues": body("""
        Int total = 0
        Int i = 0
        While Array && i < Array.Length
            total += Array[i]
            i += 1
        EndWhile
        Return total
    """),
    f"{U}.ClampInt": body("""
        If value < min
            Return min
        ElseIf value > max
            Return max
        EndIf
        Return value
    """),
    f"{U}.ClampFloat": body("""
        If value < min
            Return min
        ElseIf value > max
            Return max
        EndIf
        Return value
    """),
    f"{U}.ClearEmpty": body("""
        Int keep = 0
        Int i = 0
        While Array && i < Array.Length
            If Array[i] != ""
                keep += 1
            EndIf
            i += 1
        EndWhile
        String[] out = Utility.CreateStringArray(keep)
        Int j = 0
        i = 0
        While Array && i < Array.Length
            If Array[i] != ""
                out[j] = Array[i]
                j += 1
            EndIf
            i += 1
        EndWhile
        Return out
    """),
    f"{U}.ClearNone": body("""
        Int keep = 0
        Int i = 0
        While Array && i < Array.Length
            If Array[i]
                keep += 1
            EndIf
            i += 1
        EndWhile
        Form[] out = Utility.CreateFormArray(keep)
        Int j = 0
        i = 0
        While Array && i < Array.Length
            If Array[i]
                out[j] = Array[i]
                j += 1
            EndIf
            i += 1
        EndWhile
        Return out
    """),
    f"{U}.ClearNoneThreadHook": body("""
        Int keep = 0
        Int i = 0
        While Array && i < Array.Length
            If Array[i]
                keep += 1
            EndIf
            i += 1
        EndWhile
        SexLabThreadHook[] out = ThreadHookArray(keep)
        Int j = 0
        i = 0
        While Array && i < Array.Length
            If Array[i]
                out[j] = Array[i]
                j += 1
            EndIf
            i += 1
        EndWhile
        Return out
    """),
    f"{U}.TrigAngleZ": body("""
        Float angle = 90.0 - afGameAngle
        While angle < 0.0
            angle += 360.0
        EndWhile
        While angle >= 360.0
            angle -= 360.0
        EndWhile
        Return angle
    """),
    f"{U}.BoolToBit": body("""
        Int out = 0
        Int bit = 1
        Int i = 0
        While abBools && i < abBools.Length && i < 31
            If abBools[i]
                out += bit
            EndIf
            bit *= 2
            i += 1
        EndWhile
        Return out
    """),
    f"{U}.BitsToBool": body("""
        Bool[] out = Utility.CreateBoolArray(31)
        Int i = 0
        While i < 31
            out[i] = n % 2 == 1
            n /= 2
            i += 1
        EndWhile
        Return out
    """),
}

for t in ("Int", "Form", "Actor", "ObjectReference", "ReferenceAlias", "String"):
    name = {"Int": "IntIfElse", "Form": "FormIfElse", "Actor": "ActorIfElse", "ObjectReference": "ObjectIfElse",
            "ReferenceAlias": "AliasIfElse", "String": "StringIfElse"}[t]
    FUNCTIONS[f"{S}.{name}"] = FUNCTIONS[f"{S}.FloatIfElse"]

INERT = {
    f"{S}.VehicleFixMode",
    f"{S}.HideElementsGameHUD",
    f"{S}.SetActorMovement",
}
