Scriptname SexLabInterface Hidden

sslBaseAnimation Function MakeRequest(Int ActorCount, String Tags, String TagSuppress, Bool RequireAll) Global Native
String[] Function SceneQuery(Int RequestID, Bool HasVictim) Global Native
Int Function StartThread(Actor[] Positions, Actor[] Actors, Actor Victim, String SceneID, Bool AllowBed, String Hooks, Int RequestID, Int ReservedThread) Global Native
Int Function ReserveThread(Float TimeOut) Global Native
Int Function ThreadOfActor(Actor ActorRef) Global Native
Bool Function ThreadBusy(Int ThreadID) Global Native
Bool Function ThreadRunning(Int ThreadID) Global Native
Int Function ThreadRequest(Int ThreadID) Global Native
Int Function ThreadOStimId(Int ThreadID) Global Native
Actor[] Function ThreadOStimActors(Int ThreadID) Global Native
String Function RaceKey(Race RaceRef) Global Native
Actor[] Function FindActors(ObjectReference CenterRef, Float Radius, Int FindGender, Actor[] Ignore, String RaceKeyName, Faction FactionRef, Bool HasFaction, Int SlotMask, Bool HasWornForm) Global Native
Function ReleaseThread(Int ThreadID) Global Native
Int Function BuilderAddActor(Int ThreadID, Actor ActorRef, Bool IsVictim) Global Native
Function BuilderSetRequest(Int ThreadID, Int RequestID, Bool OnlyIfUnset) Global Native
Function BuilderAddHooks(Int ThreadID, String Hooks) Global Native
Function BuilderSetAllowBed(Int ThreadID, Bool Allow) Global Native
Function BuilderReset(Int ThreadID) Global Native
Actor[] Function BuilderActors(Int ThreadID) Global Native
Actor Function BuilderVictim(Int ThreadID) Global Native
Int Function BuilderRequest(Int ThreadID) Global Native
Bool Function BuilderAllowBed(Int ThreadID) Global Native
String Function BuilderHooks(Int ThreadID) Global Native
Actor[] Function ThreadActors(Int ThreadID) Global Native
Actor Function ThreadVictim(Int ThreadID) Global Native
Actor[] Function ThreadVictims(Int ThreadID) Global Native
Bool Function ThreadIsAggressive(Int ThreadID) Global Native
Bool Function ThreadHasContext(Int ThreadID, String Context) Global Native
String Function ThreadScene(Int ThreadID) Global Native
String[] Function ThreadTags(Int ThreadID) Global Native
Bool Function ThreadHasTag(Int ThreadID, String Tag) Global Native
sslBaseAnimation Function ThreadAnimation(Int ThreadID) Global Native
String Function ProxyName(Int RequestID) Global Native
String[] Function ProxyTags(Int RequestID) Global Native
Bool Function ProxyHasTag(Int RequestID, String Tag) Global Native
String[] Function ThreadHooks(Int ThreadID) Global Native
Bool Function ThreadHasPlayer(Int ThreadID) Global Native
Quest Function ThreadQuest(Int ThreadID) Global Native
Int Function ThreadIdOf(Quest ThreadQuest) Global Native
Bool Function IsActorActive(Actor ActorRef) Global Native
Int Function ThreadStage(Int ThreadID) Global Native
Int Function ThreadStageCount(Int ThreadID) Global Native
Int Function ThreadCum(Int ThreadID, Int Position) Global Native
Int Function ProxyStageCount(Int RequestID) Global Native
Int Function ProxyCum(Int RequestID, Int Position) Global Native
Int Function OrgasmCount(Int ThreadID, Actor ActorRef) Global Native
Function SetOrgasmCount(Int ThreadID, Actor ActorRef, Int Count) Global Native
Int Function AggressorOrgasms(Int ThreadID, Bool Maximum) Global Native
Function SetAggressorOrgasms(Int ThreadID, Bool Maximum, Int Value) Global Native
Int Function Gender(Actor ActorRef) Global Native
Actor[] Function ActorArray(Actor Actor1, Actor Actor2, Actor Actor3, Actor Actor4, Actor Actor5) Global Native
Actor[] Function Without(Actor[] Actors, Actor ActorRef) Global Native

Int Function CountGender(Actor[] Positions, Int Wanted) Global
	Int count = 0
	Int i = 0
	While i < Positions.Length
		Int gender = Gender(Positions[i])
		If (Wanted == 2 && gender >= 2) || gender == Wanted
			count += 1
		EndIf
		i += 1
	EndWhile
	Return count
EndFunction

Bool Function CheckTagList(String[] Tags, String[] CheckTags, Bool RequireAll, Bool Suppress) Global
	Int i = 0
	While i < CheckTags.Length
		Bool found = PapyrusArrayHas(Tags, CheckTags[i])
		If Suppress && found
			Return False
		ElseIf !Suppress && RequireAll && !found
			Return False
		ElseIf !Suppress && !RequireAll && found
			Return True
		EndIf
		i += 1
	EndWhile
	Return Suppress || RequireAll || CheckTags.Length == 0
EndFunction

Bool Function PapyrusArrayHas(String[] List, String Value) Global
	Int i = 0
	While i < List.Length
		If List[i] == Value
			Return True
		EndIf
		i += 1
	EndWhile
	Return False
EndFunction

sslBaseAnimation[] Function Requested(Int ActorCount, String Tags, String TagSuppress, Bool RequireAll) Global
	sslBaseAnimation[] result = new sslBaseAnimation[1]
	result[0] = MakeRequest(ActorCount, Tags, TagSuppress, RequireAll)
	Return result
EndFunction

Int Function RequestOf(sslBaseAnimation[] Anims) Global
	If Anims && Anims.Length > 0 && Anims[0]
		Return Anims[0].RequestID
	EndIf
	Return 0
EndFunction

Int Function Start(Actor[] Positions, Int RequestID, Actor Victim, Bool AllowBed, String Hooks, Int ReservedThread = -1) Global
	If !Positions || Positions.Length == 0
		ReleaseThread(ReservedThread)
		Return -1
	EndIf
	String[] q = SceneQuery(RequestID, Victim != None)
	Int lastQuery = q.Length - 6
	Actor[] sorted
	String sceneId = ""
	Int pass = 0
	Int i = 0
	If Victim
		sorted = SortActors(Positions, Without(Positions, Victim))
		While sceneId == "" && i < lastQuery
			sceneId = FindScene(sorted, q, i)
			i += 6
		EndWhile
		pass = 1
	EndIf
	If sceneId == ""
		sorted = SortActors(Positions, ActorArray(None, None, None, None, None))
		i = 0
		While sceneId == "" && i + 5 < q.Length
			sceneId = FindScene(sorted, q, i)
			i += 6
		EndWhile
		pass += 1
	EndIf
	If sceneId == ""
		sorted = SortActors(Positions, ActorArray(None, None, None, None, None))
		sceneId = OLibrary.GetRandomSceneSuperloadCSV(sorted, SceneTagBlacklist = "idle")
		If sceneId != ""
			Debug.Trace("[FrameworkUnifier] request " + RequestID + " matched no tagged query; using any scene: " + sceneId)
			Return StartThread(Positions, sorted, Victim, sceneId, AllowBed, Hooks, RequestID, ReservedThread)
		EndIf
	EndIf
	If sceneId == ""
		Debug.Trace("[FrameworkUnifier] no OStim scene for request " + RequestID)
		ReleaseThread(ReservedThread)
		Return -1
	EndIf
	Debug.Trace("[FrameworkUnifier] request " + RequestID + " matched query " + (i / 6 - 1) + " on pass " + pass + ": " + sceneId)
	Return StartThread(Positions, sorted, Victim, sceneId, AllowBed, Hooks, RequestID, ReservedThread)
EndFunction

Actor[] Function SortActors(Actor[] Positions, Actor[] Dominants) Global
	Actor[] sorted = OActorUtil.Sort(Positions, Dominants)
	If !sorted || sorted.Length != Positions.Length
		Int got = 0
		If sorted
			got = sorted.Length
		EndIf
		Debug.Trace("[FrameworkUnifier] OActorUtil.Sort returned " + got + " of " + Positions.Length + " actors (dominants " + Dominants.Length + "); using caller order")
		Return Positions
	EndIf
	Return sorted
EndFunction

sslThreadController Function Controller(Int ThreadID) Global
	If ThreadRunning(ThreadID)
		Return ThreadQuest(ThreadID) as sslThreadController
	EndIf
	Return None
EndFunction

Actor Function FindOne(ObjectReference CenterRef, Float Radius, Int FindGender, Actor Ignore1, Actor Ignore2, Actor Ignore3, Actor Ignore4, String RaceKeyName, Faction FactionRef, Bool HasFaction, Int SlotMask, Bool HasWornForm) Global
	Actor[] found = FindActors(CenterRef, Radius, FindGender, ActorArray(Ignore1, Ignore2, Ignore3, Ignore4, None), RaceKeyName, FactionRef, HasFaction, SlotMask, HasWornForm)
	If found && found.Length > 0
		Return found[0]
	EndIf
	Return None
EndFunction

String[] Function RaceKeyArray(Race RaceRef) Global
	String found = RaceKey(RaceRef)
	If found == ""
		Return Utility.CreateStringArray(0)
	EndIf
	Return Utility.CreateStringArray(1, found)
EndFunction

Function AdvanceScene(Int ThreadID, Bool Backwards) Global
	Int ostimId = ThreadOStimId(ThreadID)
	If Backwards || ostimId < 0
		Return
	EndIf
	String current = OThread.GetScene(ostimId)
	Actor[] actors = ThreadOStimActors(ThreadID)
	String[] q = SceneQuery(ThreadRequest(ThreadID), ThreadVictim(ThreadID) != None)
	Int i = 0
	While i + 5 < q.Length
		Int tries = 3
		While tries > 0
			String next = FindScene(actors, q, i)
			If next != "" && next != current
				OThread.NavigateTo(ostimId, next)
				Return
			EndIf
			tries -= 1
		EndWhile
		i += 6
	EndWhile
EndFunction

String Function FindScene(Actor[] Actors, String[] q, Int i) Global
	Return OLibrary.GetRandomSceneSuperloadCSV(Actors, AnySceneTag = q[i], AllSceneTags = q[i + 1], SceneTagBlacklist = q[i + 2], AnyActionType = q[i + 3], AllActionTypes = q[i + 4], ActionBlacklistTypes = q[i + 5])
EndFunction

Function OnThreadStart(Quest ThreadQuest, Actor[] Actors) Global
	Int i = 0
	While i < Actors.Length && i < 5
		ReferenceAlias slot = ThreadQuest.GetAlias(i + 1) as ReferenceAlias
		If slot && Actors[i]
			slot.ForceRefTo(Actors[i])
		EndIf
		i += 1
	EndWhile
	sslThreadController thread = ThreadQuest as sslThreadController
	thread.SendThreadEvent("AnimationStarting")
	thread.SendThreadEvent("AnimationStart")
	thread.SendThreadEvent("StageStart")
EndFunction

Function OnThreadEnd(Quest ThreadQuest, String FinishEvent) Global
	sslThreadController thread = ThreadQuest as sslThreadController
	thread.SendThreadEvent(FinishEvent)
	thread.SendThreadEvent("AnimationEnding")
	thread.SendThreadEvent("AnimationEnd")
	Int i = 1
	While i <= 5
		ReferenceAlias slot = ThreadQuest.GetAlias(i) as ReferenceAlias
		If slot
			slot.Clear()
		EndIf
		i += 1
	EndWhile
EndFunction

Function OnThreadStage(Quest ThreadQuest, String FinishEvent) Global
	sslThreadController thread = ThreadQuest as sslThreadController
	thread.SendThreadEvent(FinishEvent)
	thread.SendThreadEvent("StageStart")
EndFunction

Function OnThreadOrgasm(Quest ThreadQuest, Actor ActorRef, Int Count, Int ThreadID) Global
	sslThreadController thread = ThreadQuest as sslThreadController
	thread.SendThreadEvent("OrgasmStart")
	Int eid = ModEvent.Create("SexLabOrgasm")
	If eid
		ModEvent.PushForm(eid, ActorRef)
		ModEvent.PushInt(eid, OActor.GetExcitement(ActorRef) as Int)
		ModEvent.PushInt(eid, Count)
		ModEvent.Send(eid)
	EndIf
	eid = ModEvent.Create("SexLabOrgasmSeparate")
	If eid
		ModEvent.PushForm(eid, ActorRef)
		ModEvent.PushInt(eid, ThreadID)
		ModEvent.Send(eid)
	EndIf
EndFunction

Function DisableOSLSexLabAdapter() Global
	If Game.GetModByName("OSLAroused.esp") == 255
		Return
	EndIf
	DetachOSLSexLabAdapter()
	Utility.Wait(5.0)
	DetachOSLSexLabAdapter()
EndFunction

Function DetachOSLSexLabAdapter() Global
	OSLAroused_Main osl = OSLAroused_Main.Get()
	If !osl || !osl.SexLabAdapter
		Return
	EndIf
	osl.SexLabAdapter.UnregisterForAllModEvents()
	osl.SexLabAdapterLoaded = False
EndFunction
