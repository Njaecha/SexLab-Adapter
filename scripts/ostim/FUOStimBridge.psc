Scriptname FUOStimBridge extends Quest

Function ThreadEvent(Int Tid, String Type, Actor[] Positions, String Registry, Int Stage, String StageID, String[] Tags, Actor[] Victims, ObjectReference BedRef, Int[] Interactions) Global Native
Bool Function IsPlus() Global Native
String Function StageIDOf(String SceneID) Global Native
Function Climax(Int Tid, Actor ActorRef) Global Native
Function BindStart(Int OStimID, Int Tid) Global Native

Function Init() Global
	FUOStimBridge bridge = Game.GetFormFromFile(0x801, "OStim.esp") as FUOStimBridge
	If bridge
		bridge.Setup()
	EndIf
	IndexScenes()
EndFunction

Function Setup()
	RegisterForModEvent("AnimationStart", "OnSLAnimationStart")
	RegisterForModEvent("StageStart", "OnSLStageStart")
	RegisterForModEvent("AnimationChange", "OnSLAnimationChange")
	RegisterForModEvent("PositionChange", "OnSLAnimationChange")
	RegisterForModEvent("AnimationEnd", "OnSLAnimationEnd")
	RegisterForModEvent("SexLabOrgasm", "OnSLOrgasm")
	RegisterForModEvent("SexLabOrgasmSeparate", "OnSLOrgasmSeparate")
EndFunction

Event OnInit()
	Setup()
EndEvent

Function Push(Int Tid, String Type) Global
	SexLabFramework SexLab = SexLabUtil.GetAPI()
	If !SexLab || Tid < 0
		Return
	EndIf
	If IsPlus()
		PushPlus(SexLab, Tid, Type)
		Return
	EndIf
	sslThreadController thread = SexLab.GetController(Tid)
	If !thread
		Return
	EndIf
	String registry = ""
	String[] tags
	sslBaseAnimation anim = thread.Animation
	If anim
		registry = anim.Registry
		tags = anim.GetTags()
	EndIf
	Int[] noInteractions
	ThreadEvent(Tid, Type, thread.Positions, registry, thread.Stage, "", tags, thread.Victims, thread.BedRef, noInteractions)
EndFunction

Function PushPlus(SexLabFramework SexLab, Int Tid, String Type) Global
	SexLabThread thread = SexLab.GetThread(Tid)
	If !thread
		Return
	EndIf
	String activeScene = thread.GetActiveScene()
	String stage = thread.GetActiveStage()
	Actor[] positions = thread.GetPositions()
	Int[] masks = Utility.CreateIntArray(positions.Length)
	If thread.IsInteractionRegistered()
		Int i = 0
		While i < positions.Length
			Bool[] flags = thread.GetInteractionFlags(positions[i])
			Int mask = 0
			Int bit = 0
			Int value = 1
			While bit < flags.Length && bit < 31
				If flags[bit]
					mask += value
				EndIf
				value *= 2
				bit += 1
			EndWhile
			masks[i] = mask
			i += 1
		EndWhile
	EndIf
	ThreadEvent(Tid, Type, positions, activeScene, 0, stage, SexlabRegistry.GetStageTags(activeScene, stage), thread.GetSubmissives(), None, masks)
EndFunction

Event OnSLAnimationStart(String EventName, String ArgString, Float ArgNum, Form Sender)
	Push(ArgString as Int, "start")
EndEvent

Event OnSLStageStart(String EventName, String ArgString, Float ArgNum, Form Sender)
	Push(ArgString as Int, "stage")
EndEvent

Event OnSLAnimationChange(String EventName, String ArgString, Float ArgNum, Form Sender)
	Push(ArgString as Int, "change")
EndEvent

Event OnSLAnimationEnd(String EventName, String ArgString, Float ArgNum, Form Sender)
	Push(ArgString as Int, "end")
EndEvent

Event OnSLOrgasm(Form ActorRef, Int FullEnjoyment, Int Orgasms)
	ActorClimax(ActorRef as Actor, -1)
EndEvent

Event OnSLOrgasmSeparate(Form ActorRef, Int Tid)
	ActorClimax(ActorRef as Actor, Tid)
EndEvent

Function ActorClimax(Actor ActorRef, Int Tid) Global
	If !ActorRef
		Return
	EndIf
	If Tid < 0
		SexLabFramework SexLab = SexLabUtil.GetAPI()
		If !SexLab
			Return
		EndIf
		Tid = SexLab.FindActorController(ActorRef)
	EndIf
	If Tid < 0
		Return
	EndIf
	Push(Tid, "refresh")
	Climax(Tid, ActorRef)
EndFunction

Function StartScene(Int OStimID, Actor[] Actors, Actor[] Dominants, Bool AllowBed, ObjectReference CenterOn, String Registry) Global
	SexLabFramework SexLab = SexLabUtil.GetAPI()
	If !SexLab || !Actors || Actors.Length == 0
		BindStart(OStimID, -1)
		Return
	EndIf
	Actor victim = None
	If Dominants && Dominants.Length > 0
		Int i = 0
		While i < Actors.Length && !victim
			If Dominants.Find(Actors[i]) < 0
				victim = Actors[i]
			EndIf
			i += 1
		EndWhile
	EndIf
	If IsPlus()
		StartPlus(SexLab, OStimID, Actors, victim, AllowBed, CenterOn, Registry)
		Return
	EndIf
	sslBaseAnimation[] anims
	If Registry != ""
		sslBaseAnimation anim = SexLab.GetAnimationByRegistry(Registry)
		If anim
			anims = new sslBaseAnimation[1]
			anims[0] = anim
		EndIf
	EndIf
	Int tid = SexLab.StartSex(Actors, anims, victim, CenterOn, AllowBed, "")
	BindStart(OStimID, tid)
EndFunction

Function StartPlus(SexLabFramework SexLab, Int OStimID, Actor[] Actors, Actor Victim, Bool AllowBed, ObjectReference CenterOn, String Registry) Global
	Int furniturePreference = 0
	If AllowBed
		furniturePreference = 1
	EndIf
	SexLabThread thread
	If Registry != "" && SexlabRegistry.SceneExists(Registry)
		String[] scenes = new String[1]
		scenes[0] = Registry
		thread = SexLab.StartSceneEx(Actors, scenes, Victim, "", CenterOn, furniturePreference, "")
	Else
		thread = SexLab.StartScene(Actors, "", Victim, CenterOn, furniturePreference, "")
	EndIf
	If thread
		BindStart(OStimID, thread.GetThreadID())
	Else
		BindStart(OStimID, -1)
	EndIf
EndFunction

Function EndScene(Int Tid) Global
	SexLabFramework SexLab = SexLabUtil.GetAPI()
	If SexLab && Tid >= 0
		sslThreadController thread = SexLab.GetController(Tid)
		If thread
			thread.EndAnimation()
		EndIf
	EndIf
EndFunction

Int Function SLThreadID(Int ThreadID) Global Native
String Function SceneRegistry(String SceneID) Global Native
Int Function SceneStage(String SceneID) Global Native
Function SetThreadStalled(Int ThreadID, Bool Stalled) Global Native
Function SetActorStalled(Actor ActorRef, Bool Stalled) Global Native
Function ClearActorStalls(Int ThreadID) Global Native
Bool Function StallFor(Actor ActorRef) Global Native
Function SetMuted(Actor ActorRef, Bool Muted) Global Native

sslThreadController Function ControllerOf(Int ThreadID) Global
	Int tid = SLThreadID(ThreadID)
	SexLabFramework SexLab = SexLabUtil.GetAPI()
	If tid < 0 || !SexLab
		Return None
	EndIf
	Return SexLab.GetController(tid)
EndFunction

sslActorAlias Function AliasOf(Actor ActorRef) Global
	SexLabFramework SexLab = SexLabUtil.GetAPI()
	If !SexLab || !ActorRef
		Return None
	EndIf
	Int tid = SexLab.FindActorController(ActorRef)
	If tid < 0
		Return None
	EndIf
	sslThreadController thread = SexLab.GetController(tid)
	If !thread
		Return None
	EndIf
	Return thread.ActorAlias(ActorRef)
EndFunction

Function GoToScene(Int ThreadID, String SceneID) Global
	sslThreadController thread = ControllerOf(ThreadID)
	If !thread
		Return
	EndIf
	If IsPlus()
		SexLabThread plus = thread as SexLabThread
		String target = SceneRegistry(SceneID)
		If target != "" && plus.GetActiveScene() != target
			plus.ResetScene(target)
		EndIf
		String stageID = StageIDOf(SceneID)
		If stageID != ""
			plus.SkipTo(stageID)
		EndIf
		Return
	EndIf
	String registry = SceneRegistry(SceneID)
	sslBaseAnimation current = thread.Animation
	If registry != "" && (!current || current.Registry != registry)
		SexLabFramework SexLab = SexLabUtil.GetAPI()
		sslBaseAnimation target = SexLab.GetAnimationByRegistry(registry)
		If !target || !thread.Animations
			Return
		EndIf
		Int index = thread.Animations.Find(target)
		If index < 0
			Return
		EndIf
		thread.SetAnimation(index)
	EndIf
	Int stage = SceneStage(SceneID)
	If stage > 0
		thread.GoToStage(stage)
	EndIf
EndFunction

Function ApplyStall(Int ThreadID) Global
	sslThreadController thread = ControllerOf(ThreadID)
	If !thread
		Return
	EndIf
	Actor[] positions = thread.Positions
	Int i = 0
	While i < positions.Length
		thread.DisableOrgasm(positions[i], StallFor(positions[i]))
		i += 1
	EndWhile
EndFunction

Function BeginIndex(Int Total) Global Native
Int Function IndexedTotal() Global Native
Function AddScene(String Registry, String Name, Int Stages, Int[] Genders, String[] Tags, String[] RaceIDs, Bool BedOnly) Global Native
String[] Function Split(String List) Global Native
String Function JoinStrings(String[] List, String Separator) Global Native
String Function JoinInts(Int[] List) Global Native
String Function RepeatFor(String Item, String List) Global Native
String Function AtPosition(Int Position, String List) Global Native
Bool Function AnyIn(String[] Have, String[] Want) Global Native
Bool Function AllIn(String[] Have, String[] Want) Global Native
String[] Function Overlap(String[] Have, String[] Want) Global Native
String[] Function Requirements(String Id, Int Position) Global Native

Function IndexScenes() Global
	If IsPlus()
		Return
	EndIf
	SexLabFramework SexLab = SexLabUtil.GetAPI()
	If !SexLab || !SexLab.AnimSlots
		Return
	EndIf
	sslAnimationSlots humans = SexLab.AnimSlots
	sslCreatureAnimationSlots creatures = SexLab.CreatureSlots
	Int total = humans.Slotted
	If creatures
		total += creatures.Slotted
	EndIf
	If total == IndexedTotal()
		Return
	EndIf
	BeginIndex(total)
	IndexSlots(humans)
	If creatures
		IndexSlots(creatures)
	EndIf
	IndexFinished()
EndFunction

Function IndexSlots(sslAnimationSlots Slots) Global
	Int i = 0
	While i < Slots.Slotted
		sslBaseAnimation anim = Slots.GetBySlot(i)
		If anim && anim.Enabled
			Int count = anim.PositionCount
			Int[] genders = Utility.CreateIntArray(count)
			Int p = 0
			While p < count
				genders[p] = anim.GetGender(p)
				p += 1
			EndWhile
			String[] races
			If anim.IsCreature
				races = anim.GetRaceIDs()
			EndIf
			AddScene(anim.Registry, anim.Name, anim.StageCount, genders, anim.GetTags(), races, anim.IsBedOnly)
		EndIf
		i += 1
	EndWhile
EndFunction

Bool Function IsVictim(Actor ActorRef) Global Native
Actor Function LastClimaxActor(Int ThreadID) Global Native
Float Function SecondsSinceStart(Int ThreadID) Global Native

Int Function GetUndressMask() Global Native
Function SetUndressMask(Int Mask) Global Native
String[] Function ActionNames() Global Native
Bool Function FulfillsAction(String ActionType, Actor ActorRef, Int Role) Global Native
String Function FurnitureTypeOf(ObjectReference FurnitureRef) Global Native
ObjectReference Function NearestBed(ObjectReference CenterRef, Float Radius, Float SameFloor) Global Native
Actor[] Function JsonActors(String Json) Global Native
String Function JsonScene(String Json) Global Native
String[] Function JsonMetadata(String Json) Global Native
Armor[] Function WornArmor(Actor ActorRef, Int Mask) Global Native
Bool Function CanUndress(Form Item) Global Native
Bool Function IsWig(Actor ActorRef, Armor Item) Global Native
Armor[] Function TrimArmors(Armor[] Items) Global Native
Form[] Function ShuffleForms(Form[] Forms) Global Native
Actor[] Function ShuffleActors(Actor[] Actors) Global Native
Function RegisterForGameLoad(Form Target) Global Native
Function SetNPCValue(Actor ActorRef, String Name, Float Value) Global Native
Float Function GetNPCValue(Actor ActorRef, String Name) Global Native
Int[] Function BoolsToInts(Bool[] Values) Global Native
Form[] Function RefsToForms(ObjectReference[] Refs) Global Native
ObjectReference[] Function FormsToRefs(Form[] Forms) Global Native
String Function FormatDecimal(Float Value, Int Places) Global Native
String Function Pad(String Text, Int Size, Int Side, String Fill) Global Native
Actor[] Function Followers(Actor[] Actors) Global Native
String[] Function Strings(String A1, String A2, String A3, String A4, String A5, String A6, String A7, String A8, String A9, String A10) Global Native
Actor[] Function SortByDistance(ObjectReference From, Actor[] Actors) Global Native
Actor[] Function RemoveGender(Actor[] Actors, Int Gender) Global Native
Form[] Function RemoveCheap(Form[] Forms, Int Value) Global Native
String[] Function SplitRaw(String Text, String Separator) Global Native
String Function RepeatJoin(String Item, Int Count, String Separator) Global Native

String Function SceneSuperload(Actor[] Actors, String FurnitureType, String AnySceneTag, String AllSceneTags, String SceneTagWhitelist, String SceneTagBlacklist, String AnyActorTagForAny, String AnyActorTagForAll, String AllActorTagsForAny, String AllActorTagsForAll, String ActorTagWhitelistForAny, String ActorTagWhitelistForAll, String ActorTagBlacklistForAny, String ActorTagBlacklistForAll, String AnyActionType, String AnyActionActor, String AnyActionTarget, String AnyActionPerformer, String AnyActionMatesAny, String AnyActionMatesAll, String AnyActionParticipantAny, String AnyActionParticipantAll, String AllActionTypes, String AllActionActors, String AllActionTargets, String AllActionPerformers, String AllActionMatesAny, String AllActionMatesAll, String AllActionParticipantsAny, String AllActionParticipantsAll, String ActionWhitelistTypes, String ActionWhitelistActors, String ActionWhitelistTargets, String ActionWhitelistPerformers, String ActionWhitelistMatesAny, String ActionWhitelistMatesAll, String ActionWhitelistParticipantsAny, String ActionWhitelistParticipantsAll, String ActionBlacklistTypes, String ActionBlacklistActors, String ActionBlacklistTargets, String ActionBlacklistPerformers, String ActionBlacklistMatesAny, String ActionBlacklistMatesAll, String ActionBlacklistParticipantsAny, String ActionBlacklistParticipantsAll) Global Native
String[] Function AllScenes() Global Native
String[] Function ScenesInRange(String Id, Actor[] Actors, Int Distance) Global Native
Function IndexFinished() Global Native
Bool Function ThreadIsRunning(Int ThreadID) Global Native
Int[] Function ThreadIDs() Global Native
String Function ThreadScene(Int ThreadID) Global Native
Actor[] Function ThreadActors(Int ThreadID) Global Native
String[] Function SceneActionTypes(String Id) Global Native

SexLabThread Function PlusThreadOf(Actor ActorRef) Global
	SexLabFramework SexLab = SexLabUtil.GetAPI()
	If !SexLab || !ActorRef
		Return None
	EndIf
	Int tid = SexLab.FindActorController(ActorRef)
	If tid < 0
		Return None
	EndIf
	Return SexLab.GetThread(tid)
EndFunction
