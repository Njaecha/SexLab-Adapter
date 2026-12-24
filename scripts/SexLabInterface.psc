Scriptname SexLabInterface Hidden

sslBaseAnimation Function MakeRequest(Int ActorCount, String Tags, String TagSuppress, Bool RequireAll) Global Native
sslBaseAnimation Function MakeSceneProxy(String SceneID, String Tags, String TagSuppress, Bool RequireAll) Global Native
String Function ProxyScene(Int RequestID) Global Native
Int Function ProxyActorCount(Int RequestID) Global Native
Int Function ProxyGender(Int RequestID, Int Position) Global Native
String Function ProxyRaceKey(Int RequestID, Int Position) Global Native
String[] Function SceneIds(Int ActorCount, String Tags, String TagSuppress, Bool RequireAll, String RaceKeyName, Int Males, Int Females, Int Creatures, Int Limit) Global Native
Int Function SceneCount(Int ActorCount, String Tags, String TagSuppress, Bool RequireAll, String RaceKeyName, Int Creatures) Global Native
String[] Function SceneAllTags(Int ActorCount, Bool Creatures, Bool Humans) Global Native
String Function SceneByName(String SceneName) Global Native
Bool Function SceneExists(String SceneID) Global Native
Bool Function ScenesReady() Global Native
String Function SceneName(String SceneID) Global Native
String[] Function SceneTags(String SceneID) Global Native
Bool Function SceneHasTag(String SceneID, String Tag) Global Native
Int Function SceneActorCount(String SceneID) Global Native
Int Function ScenePositionSex(String SceneID, Int Position) Global Native
String Function ScenePositionRaceKey(String SceneID, Int Position) Global Native
String[] Function ScenePositionTags(String SceneID, Int Position) Global Native
String Function SceneFurniture(String SceneID) Global Native
Bool Function SceneEnabled(String SceneID) Global Native
Function SetSceneEnabled(String SceneID, Bool Enabled) Global Native
String Function LowerCase(String Text) Global Native
Bool Function ContainsText(String Text, String Part) Global Native
Bool Function StartsWithText(String Text, String Part) Global Native
sslBaseVoice Function MakeVoice(String ObjectName) Global Native
sslBaseExpression Function MakeExpression(String ObjectName) Global Native
String[] Function VoiceSetNames() Global Native
Function FaceSetPhoneme(Actor ActorRef, Int Id, Float Value) Global Native
Function FaceSetModifier(Actor ActorRef, Int Id, Float Value) Global Native
Function FaceSetExpression(Actor ActorRef, Int Id, Float Value) Global Native
Float Function FaceGetPhoneme(Actor ActorRef, Int Id) Global Native
Float Function FaceGetModifier(Actor ActorRef, Int Id) Global Native
Float Function FaceGetExpression(Actor ActorRef, Bool GetId) Global Native
Function FaceClear(Actor ActorRef, Bool Phonemes, Bool Modifiers, Bool Expression) Global Native
Int Function SceneTotal() Global Native
String[] Function ScenesForActors(String[] SceneIDs, Actor[] Actors) Global Native
String[] Function ScenesForThread(String[] SceneIDs, Int ThreadID) Global Native
Bool Function ThreadReorder(Int ThreadID, Actor[] Actors) Global Native
String Function SceneIdAt(Int Index) Global Native
String Function FirstStage(String SceneID) Global Native
Int Function SceneIndexOf(String SceneID) Global Native
Race Function RaceByEditorID(String EditorID) Global Native
String Function RaceEditorID(Race RaceRef) Global Native
String[] Function AllRaceKeys() Global Native
Race[] Function RacesForKey(String RaceKeyName) Global Native
Function AddRaceKey(Race RaceRef, String RaceKeyName) Global Native
String[] Function SceneQuery(Int RequestID, Bool HasVictim) Global Native
String[] Function RequestScenes(Int RequestID, Bool HasVictim, Actor[] Actors) Global Native
Int Function StartThread(Actor[] Positions, Actor[] Actors, Actor Victim, String SceneID, Bool AllowBed, String Hooks, Int RequestID, Int ReservedThread) Global Native
Int Function CalmBegin(Actor[] Positions) Global Native
Function CalmBind(Int CalmID, Int ThreadID) Global Native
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
sslBaseAnimation Function AnimProxy(Int RequestID) Global Native
Int Function AnimRegister(String Token, Form Owner) Global Native
Int Function AnimByToken(String Token) Global Native
Bool Function AnimIsRegistered(Int RequestID) Global Native
Function AnimRelease(Int RequestID) Global Native
Int[] Function AnimsOwnedBy(Form Owner) Global Native
Function AnimSetName(Int RequestID, String AnimName) Global Native
Bool Function AnimSetTag(Int RequestID, String Tag, Bool Add) Global Native
Int Function AnimAddPosition(Int RequestID, Int PositionGender, String RaceKeyName, Int Cum) Global Native
Function AnimCopy(Int RequestID, Int FromRequestID) Global Native
Function AnimAddStage(Int RequestID, Int Position, String AnimationEvent) Global Native
Function AnimSetStage(Int RequestID, Int Position, Int Stage, String AnimationEvent) Global Native
String Function AnimStage(Int RequestID, Int Position, Int Stage) Global Native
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
Bool Function IsValidActor(Actor ActorRef) Global Native
Int Function ActorSex(Actor ActorRef) Global Native
Int Function ValidateActor(Actor ActorRef) Global Native
Function SetForcedSex(Actor ActorRef, Int Sex) Global Native
Int Function GetForcedSex(Actor ActorRef) Global Native
Function SetStripFlag(Form Item, Int Flag) Global Native
Int Function GetStripFlag(Form Item) Global Native
Function ClearStripFlags() Global Native
Function SetFormValue(Form Owner, String ValueKey, String Value) Global Native
String Function GetFormValue(Form Owner, String ValueKey) Global Native
String[] Function GetFormKeys(Form Owner, String Prefix) Global Native
Actor[] Function ActorsWithValue(String ValueKey) Global Native
Function ClearFormValues(Form Owner, String Prefix) Global Native
String Function FurnitureType(ObjectReference Ref) Global Native
Bool Function FurnitureIsA(ObjectReference Ref, String FurnitureTypeID) Global Native
ObjectReference[] Function FindFurniture(ObjectReference CenterRef, Float Radius, Float RadiusZ, String FurnitureTypeID) Global Native
Function BuilderSetVictim(Int ThreadID, Actor ActorRef) Global Native
Function RemoveHooks(Int ThreadID, String Hooks) Global Native
Function TrackForm(Form TrackedForm, String Callback, Bool Track) Global Native
String[] Function TrackedCallbacks(Actor ActorRef) Global Native
Bool Function IsTracked(Actor ActorRef) Global Native
Function RegisterHook(ReferenceAlias Hook, Bool Register) Global Native
ReferenceAlias[] Function RegisteredHooks() Global Native
Function ThreadSetVar(Int ThreadID, String VarKey, String Value) Global Native
String Function ThreadGetVar(Int ThreadID, String VarKey) Global Native
Int[] Function ThreadInteractions(Int ThreadID, Actor ActorRef) Global Native
Actor[] Function ActorsOfSize(Int Size) Global Native
Function PrintConsole(String Text) Global Native
Bool Function IsGodMode() Global Native
Bool Function InFreeCamera() Global Native
Function SetFreeCamera(Bool Enable) Global Native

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

sslBaseAnimation[] Function RequestFromTags(Int ActorCount, String Tags) Global
	String[] parts = StringUtil.Split(Tags, ",")
	String required = ""
	String optional = ""
	String blocked = ""
	Int i = 0
	While i < parts.Length
		String tag = sslUtility.Trim(parts[i])
		String head = StringUtil.GetNthChar(tag, 0)
		If head == "-"
			blocked = CsvAppend(blocked, StringUtil.Substring(tag, 1))
		ElseIf head == "~"
			optional = CsvAppend(optional, StringUtil.Substring(tag, 1))
		ElseIf tag != ""
			required = CsvAppend(required, tag)
		EndIf
		i += 1
	EndWhile
	If required == "" && optional != ""
		Return Requested(ActorCount, optional, blocked, False)
	EndIf
	Return Requested(ActorCount, required, blocked, True)
EndFunction

sslBaseAnimation[] Function ProxiesFor(String[] Ids, String Tags, String Suppress, Bool RequireAll) Global
	If !Ids || Ids.Length == 0
		Return NoAnims()
	EndIf
	sslBaseAnimation[] out = sslUtility.AnimationArray(Ids.Length)
	Int i = 0
	While i < out.Length
		out[i] = MakeSceneProxy(Ids[i], Tags, Suppress, RequireAll)
		i += 1
	EndWhile
	Return out
EndFunction

sslBaseAnimation[] Function FindAnims(Int ActorCount, String Tags, String Suppress, Bool RequireAll, String RaceKeyName, Int Males, Int Females, Int Creatures) Global
	If ScenesReady()
		String[] ids = SceneIds(ActorCount, Tags, Suppress, RequireAll, RaceKeyName, Males, Females, Creatures, 32)
		If ids.Length > 0
			Return ProxiesFor(ids, Tags, Suppress, RequireAll)
		EndIf
		Return NoAnims()
	EndIf
	Return Requested(ActorCount, Tags, Suppress, RequireAll)
EndFunction

String Function ScenesOf(sslBaseAnimation[] Anims) Global
	String out = ""
	Int i = 0
	While Anims && i < Anims.Length
		If Anims[i]
			out = CsvAdd(out, ProxyScene(Anims[i].RequestID))
		EndIf
		i += 1
	EndWhile
	Return out
EndFunction

String Function CreatureKeyOf(Actor[] Positions) Global
	Int i = 0
	While Positions && i < Positions.Length
		If Positions[i]
			String found = RaceKey(Positions[i].GetLeveledActorBase().GetRace())
			If found != ""
				Return found
			EndIf
		EndIf
		i += 1
	EndWhile
	Return ""
EndFunction

Int Function CountProxyGender(Int RequestID, Int Wanted) Global
	Int count = 0
	Int n = ProxyActorCount(RequestID)
	Int i = 0
	While i < n
		If ProxyGender(RequestID, i) == Wanted
			count += 1
		EndIf
		i += 1
	EndWhile
	Return count
EndFunction

Form Function AnnotationStore() Global
	Return Game.GetFormFromFile(0xD62, "SexLab.esm")
EndFunction

Int Function RequestOf(sslBaseAnimation[] Anims) Global
	If Anims && Anims.Length > 0 && Anims[0]
		Return Anims[0].RequestID
	EndIf
	Return 0
EndFunction

Int Function Start(Actor[] Positions, Int RequestID, Actor Victim, Bool AllowBed, String Hooks, Int ReservedThread = -1, String Scenes = "") Global
	If !Positions || Positions.Length == 0
		ReleaseThread(ReservedThread)
		Return -1
	EndIf
	Int calmId = CalmBegin(Positions)
	Int tries = 0
	While tries < 20 && StopFighting(Positions)
		Utility.Wait(0.1)
		tries += 1
	EndWhile
	Int tid = StartCalmed(Positions, RequestID, Victim, AllowBed, Hooks, ReservedThread, Scenes)
	CalmBind(calmId, tid)
	Return tid
EndFunction

; True while anyone is still in combat: OStim refuses actors who are.
Bool Function StopFighting(Actor[] Positions) Global
	Bool fighting = False
	Int i = 0
	While i < Positions.Length
		If Positions[i] && Positions[i].IsInCombat()
			Positions[i].StopCombat()
			fighting = True
		EndIf
		i += 1
	EndWhile
	Return fighting
EndFunction

Int Function StartCalmed(Actor[] Positions, Int RequestID, Actor Victim, Bool AllowBed, String Hooks, Int ReservedThread, String Scenes) Global
	If Scenes != ""
		Actor[] ordered = SortActors(Positions, Without(Positions, Victim))
		If !Victim
			ordered = SortActors(Positions, ActorArray(None, None, None, None, None))
		EndIf
		String[] list = ScenesForActors(sslUtility.ClearEmpty(StringUtil.Split(Scenes, ",")), ordered)
		Int k = 0
		While k < list.Length
			If AllowBed || SceneFurniture(list[k]) == ""
				Int started = StartThread(Positions, ordered, Victim, list[k], AllowBed, Hooks, RequestID, ReservedThread)
				If started >= 0
					Debug.Trace("[SexLabAdapter] started requested scene " + list[k])
					Return started
				EndIf
			EndIf
			k += 1
		EndWhile
		Debug.Trace("[SexLabAdapter] none of the requested scenes started (" + Scenes + "); searching by tags")
	EndIf
	String[] q = SceneQuery(RequestID, Victim != None)
	Int lastQuery = q.Length - 6
	Actor[] sorted
	String sceneId = ""
	Int pass = 0
	Int i = 0
	If Victim
		sorted = SortActors(Positions, Without(Positions, Victim))
		sceneId = SceneForRequest(sorted, RequestID, True)
		While sceneId == "" && i < lastQuery
			sceneId = FindScene(sorted, q, i)
			i += 6
		EndWhile
		pass = 1
	EndIf
	If sceneId == ""
		sorted = SortActors(Positions, ActorArray(None, None, None, None, None))
		i = 0
		If !Victim
			sceneId = SceneForRequest(sorted, RequestID, False)
		EndIf
		While sceneId == "" && i + 5 < q.Length
			sceneId = FindScene(sorted, q, i)
			i += 6
		EndWhile
		pass += 1
	EndIf
	If sceneId == ""
		sorted = SortActors(Positions, ActorArray(None, None, None, None, None))
		sceneId = FirstStage(OLibrary.GetRandomSceneSuperloadCSV(sorted, SceneTagBlacklist = "idle,intro,sexlabobject"))
		If sceneId != ""
			Debug.Trace("[SexLabAdapter] request " + RequestID + " matched no tagged query; using any scene: " + sceneId)
			Return StartThread(Positions, sorted, Victim, sceneId, AllowBed, Hooks, RequestID, ReservedThread)
		EndIf
	EndIf
	If sceneId == ""
		Debug.Trace("[SexLabAdapter] no OStim scene for request " + RequestID)
		ReleaseThread(ReservedThread)
		Return -1
	EndIf
	Debug.Trace("[SexLabAdapter] request " + RequestID + " matched query " + (i / 6 - 1) + " on pass " + pass + ": " + sceneId)
	Return StartThread(Positions, sorted, Victim, sceneId, AllowBed, Hooks, RequestID, ReservedThread)
EndFunction

Actor[] Function SortActors(Actor[] Positions, Actor[] Dominants) Global
	Actor[] sorted = OActorUtil.Sort(Positions, Dominants)
	If !sorted || sorted.Length != Positions.Length
		Int got = 0
		If sorted
			got = sorted.Length
		EndIf
		Debug.Trace("[SexLabAdapter] OActorUtil.Sort returned " + got + " of " + Positions.Length + " actors (dominants " + Dominants.Length + "); using caller order")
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
	sslBaseAnimation[] forced = (ThreadQuest(ThreadID) as sslThreadModel).FUForced
	If forced
		SwitchAnimation(ThreadID, forced, -1)
		Return
	EndIf
	String current = OThread.GetScene(ostimId)
	Actor[] actors = ThreadOStimActors(ThreadID)
	String other = SceneForRequest(actors, ThreadRequest(ThreadID), ThreadVictim(ThreadID) != None, ostimId, current)
	If other != ""
		OThread.NavigateTo(ostimId, other)
		Return
	EndIf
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

Bool Function HasScene(sslBaseAnimation[] Anims) Global
	Return Anims && Anims[0] && ProxyScene(Anims[0].RequestID) != ""
EndFunction

; What SL's Animations property holds: the forced list, else the list the scene started from, else the current scene.
sslBaseAnimation[] Function ThreadAnimations(Int ThreadID) Global
	sslThreadModel thread = ThreadQuest(ThreadID) as sslThreadModel
	If HasScene(thread.FUForced)
		Return thread.FUForced
	ElseIf HasScene(thread.FUAnims)
		Return thread.FUAnims
	EndIf
	sslBaseAnimation current = ThreadAnimation(ThreadID)
	If !current
		Return NoAnims()
	EndIf
	sslBaseAnimation[] out = new sslBaseAnimation[1]
	out[0] = current
	Return out
EndFunction

; The list SetAnimation picks from. Unlike ThreadAnimations it keeps tag requests, which find a scene when picked.
sslBaseAnimation[] Function SwitchList(Int ThreadID) Global
	sslThreadModel thread = ThreadQuest(ThreadID) as sslThreadModel
	If thread.FUForced
		Return thread.FUForced
	EndIf
	Return thread.FUAnims
EndFunction

; A scene on furniture only fits a thread that is on that furniture, and the other way round.
Bool Function SceneFitsPlace(Int OStimID, String SceneID) Global
	String wanted = SceneFurniture(SceneID)
	ObjectReference place = OThread.GetFurniture(OStimID)
	If wanted == ""
		Return !place || FurnitureIsA(place, "bed")
	EndIf
	Return place && FurnitureIsA(place, wanted)
EndFunction

; Warps, because navigating plays the scenes on the way and reports each one as an animation change.
Bool Function SwitchAnimation(Int ThreadID, sslBaseAnimation[] Anims, Int Index) Global
	Int ostimId = ThreadOStimId(ThreadID)
	If ostimId < 0 || !Anims
		Return False
	EndIf
	String current = OThread.GetScene(ostimId)
	Int at = Index
	If at < 0 || at >= Anims.Length
		at = Utility.RandomInt(0, Anims.Length - 1)
	EndIf
	Int left = Anims.Length
	While left > 0
		If Anims[at]
			String next = SceneForThread(ThreadID, ostimId, Anims[at].RequestID)
			If next != "" && next != current
				Debug.Trace("[SexLabAdapter] Thread " + ThreadID + " switches to " + next)
				OThread.WarpTo(ostimId, next)
				Return True
			EndIf
		EndIf
		at = (at + 1) % Anims.Length
		left -= 1
	EndWhile
	Debug.Trace("[SexLabAdapter] Thread " + ThreadID + " stays in " + current + "; none of the " + Anims.Length + " requested animations is another scene that fits")
	Return False
EndFunction

; Empty for an animation that names neither a scene nor tags (any scene would match it), and for a registered one
; without its own scene (its tags describe an animation that isn't there).
String Function SceneForThread(Int ThreadID, Int OStimID, Int RequestID) Global
	String wanted = ProxyScene(RequestID)
	If wanted != ""
		String[] fits = ScenesForThread(Utility.CreateStringArray(1, wanted), ThreadID)
		If fits.Length > 0 && SceneFitsPlace(OStimID, wanted)
			Return wanted
		EndIf
		Return ""
	EndIf
	String[] tags = ProxyTags(RequestID)
	If tags.Length == 0 || AnimIsRegistered(RequestID)
		Return ""
	EndIf
	Actor[] actors = ThreadOStimActors(ThreadID)
	String own = SceneForRequest(actors, RequestID, ThreadVictim(ThreadID) != None, OStimID)
	If own != ""
		Return own
	EndIf
	String[] q = SceneQuery(RequestID, ThreadVictim(ThreadID) != None)
	Int i = 0
	While i + 5 < q.Length
		String found = FindScene(actors, q, i)
		If found != "" && SceneFitsPlace(OStimID, found)
			Return found
		EndIf
		i += 6
	EndWhile
	Return ""
EndFunction

; OStim can't add or remove actors on request, so only a new order of the same actors is accepted.
Function ChangeActors(Int ThreadID, Actor[] NewPositions) Global
	Quest threadRef = ThreadQuest(ThreadID)
	If !ThreadReorder(ThreadID, NewPositions)
		Debug.Trace("[SexLabAdapter] Thread " + ThreadID + ": ChangeActors ignored, not the same actors")
		Return
	EndIf
	sslThreadController thread = threadRef as sslThreadController
	thread.SendThreadEvent("ActorChangeStart")
	ReplaceActors(threadRef, ThreadActors(ThreadID))
	If thread.FUForced
		SwitchAnimation(ThreadID, thread.FUForced, -1)
	EndIf
	thread.SendThreadEvent("ActorChangeEnd")
EndFunction

; Assigning None to an array property logs a cast error.
sslBaseAnimation[] Function NoAnims() Global
	sslBaseAnimation[] empty
	Return empty
EndFunction

Function ClearThread(Int ThreadID, String NewState) Global
	sslThreadController thread = ThreadQuest(ThreadID) as sslThreadController
	If thread
		thread.FUAnims = NoAnims()
		thread.FUForced = NoAnims()
		thread.GoToState(NewState)
	EndIf
EndFunction

; From the adapter's own list. OStimID: a running thread the scene must fit the furniture of. Current: its scene now.
String Function SceneForRequest(Actor[] Actors, Int RequestID, Bool HasVictim, Int OStimID = -1, String Current = "") Global
	String[] found = RequestScenes(RequestID, HasVictim, Actors)
	Int i = 0
	While i < found.Length
		If found[i] != FirstStage(Current) && (OStimID < 0 || SceneFitsPlace(OStimID, found[i])) && ActorsFit(Actors, found[i])
			Return found[i]
		EndIf
		i += 1
	EndWhile
	Return ""
EndFunction

; OStim lists the scenes these actors can reach. Two steps away from a scene is the scene itself, if they fit it.
Bool Function ActorsFit(Actor[] Actors, String SceneID) Global
	Return OLibrary.GetScenesInRange(SceneID, Actors, 2).Find(SceneID) >= 0
EndFunction

String Function FindScene(Actor[] Actors, String[] q, Int i) Global
	Return FirstStage(OLibrary.GetRandomSceneSuperloadCSV(Actors, AnySceneTag = q[i], AllSceneTags = q[i + 1], SceneTagBlacklist = q[i + 2], AnyActionType = q[i + 3], AllActionTypes = q[i + 4], ActionBlacklistTypes = q[i + 5]))
EndFunction

Function SendSimpleEvent(String EventName) Global
	Int eid = ModEvent.Create(EventName)
	If eid
		ModEvent.Send(eid)
	EndIf
EndFunction

; SL stops every scene on load before it reports the load, so clients get both. The wait lets them re-register first.
Function OnGameLoaded() Global
	Int tid = 0
	While tid < 15
		If !ThreadBusy(tid)
			ReplaceActors(ThreadQuest(tid), ActorArray(None, None, None, None, None))
			ClearThread(tid, "Unlocked")
		EndIf
		tid += 1
	EndWhile
	Utility.Wait(1.0)
	SendSimpleEvent("SexLabStoppedActive")
	SendSimpleEvent("SexLabGameLoaded")
	SLAdapterCompat.ResumeListeners()
EndFunction

; Sex -1 clears the override.
Function ForceSex(Actor ActorRef, Int Sex) Global
	If !ActorRef
		Return
	EndIf
	SetForcedSex(ActorRef, Sex)
	If Sex < 0
		Sex = ActorRef.GetLeveledActorBase().GetSex()
	EndIf
	Int eid = ModEvent.Create("SexLabActorGenderChange")
	If eid
		ModEvent.PushForm(eid, ActorRef)
		ModEvent.PushInt(eid, Sex)
		ModEvent.Send(eid)
	EndIf
EndFunction

Function ClearActorAlias(ReferenceAlias slot) Global
	slot.Clear()
	sslActorAlias actorSlot = slot as sslActorAlias
	If actorSlot
		actorSlot.Initialize()
	EndIf
EndFunction

Function ReplaceActors(Quest ThreadQuest, Actor[] Actors) Global
	; Clears every changed slot before filling any: clearing an actor's old slot removes the faction its new one gave.
	Int i = 0
	While i < 10
		ReferenceAlias slot = ThreadQuest.GetAlias(i % 5 + 1) as ReferenceAlias
		If slot
			Actor who = None
			If i % 5 < Actors.Length
				who = Actors[i % 5]
			EndIf
			Actor held = slot.GetActorReference()
			If held != who
				If i < 5 && held
					ClearActorAlias(slot)
				ElseIf i >= 5 && who
					slot.ForceRefTo(who)
				EndIf
			EndIf
		EndIf
		i += 1
	EndWhile
EndFunction

Function OnThreadRelocated(Quest ThreadQuest) Global
	(ThreadQuest as sslThreadController).SendThreadEvent("ActorsRelocated")
EndFunction

Function OnThreadStart(Quest ThreadQuest, Actor[] Actors, Bool LeadIn) Global
	Int i = 0
	While i < Actors.Length && i < 5
		ReferenceAlias slot = ThreadQuest.GetAlias(i + 1) as ReferenceAlias
		If slot && Actors[i]
			slot.ForceRefTo(Actors[i])
		EndIf
		i += 1
	EndWhile
	sslThreadController thread = ThreadQuest as sslThreadController
	Int tid = ThreadIdOf(ThreadQuest)
	ThreadSetVar(tid, "started", Utility.GetCurrentRealTime() as String)
	ThreadSetVar(tid, "ended", "")
	ThreadSetVar(tid, "history", OThread.GetScene(ThreadOStimId(tid)))
	thread.LeadIn = LeadIn
	thread.GoToState("Prepare")
	RunHooks(thread, 0)
	thread.SendThreadEvent("AnimationStarting")
	thread.GoToState("Animating")
	thread.SendThreadEvent("AnimationStart")
	If LeadIn
		thread.SendThreadEvent("LeadInStart")
	EndIf
	SendTrackedEvents(tid, "Start")
	RunHooks(thread, 1)
	thread.SendThreadEvent("StageStart")
	SLAdapterCompat.OnSceneStart(tid)
EndFunction

Function OnThreadEnd(Quest ThreadQuest, String FinishEvent) Global
	sslThreadController thread = ThreadQuest as sslThreadController
	Int tid = ThreadIdOf(ThreadQuest)
	If !ThreadBusy(tid)
		thread.GoToState("Ending")
	EndIf
	ThreadSetVar(tid, "ended", Utility.GetCurrentRealTime() as String)
	RecordThreadStats(tid)
	RunHooks(thread, 2)
	thread.SendThreadEvent(FinishEvent)
	thread.SendThreadEvent("AnimationEnding")
	thread.SendThreadEvent("AnimationEnd")
	SendTrackedEvents(tid, "End")
	RunHooks(thread, 3)
	If ThreadHasPlayer(tid)
		SLAdapterCompat.ResumeListeners()
	EndIf
	thread.LeadIn = False
	Int i = 1
	While i <= 5
		ReferenceAlias slot = ThreadQuest.GetAlias(i) as ReferenceAlias
		If slot
			ClearActorAlias(slot)
		EndIf
		i += 1
	EndWhile
	If !ThreadBusy(tid)
		ClearThread(tid, "Unlocked")
	EndIf
EndFunction

Form[] Function StripMask(Actor ActorRef, Int Mask, Bool Weapons, Bool RespectFlags) Global
	Form[] out = Utility.CreateFormArray(0)
	If !ActorRef
		Return out
	EndIf
	sslActorLibrary lib = SexLabUtil.GetAPI().ActorLib
	Int i = 0
	While i < 32
		Int bit = Math.LeftShift(1, i)
		If Math.LogicalAnd(Mask, bit) != 0
			Form item = ActorRef.GetWornForm(bit)
			If item && FormIndex(out, item) < 0 && (!RespectFlags || lib.ContinueStrip(item, lib.IsStrippable(item)))
				ActorRef.UnequipItem(item, False, True)
				out = sslUtility.PushForm(item, out)
			EndIf
		EndIf
		i += 1
	EndWhile
	If Weapons
		Int hand = 0
		While hand < 2
			Form held = ActorRef.GetEquippedObject(hand)
			If held && FormIndex(out, held) < 0 && (!RespectFlags || lib.ContinueStrip(held, True))
				ActorRef.UnequipItem(held, False, True)
				out = sslUtility.PushForm(held, out)
			EndIf
			hand += 1
		EndWhile
	EndIf
	Return out
EndFunction

; NewActors is empty unless actors joined or left; FinishEvent is empty when only the actors changed.
Function OnThreadStage(Quest ThreadQuest, String FinishEvent, Bool LeadInEnded, Actor[] NewActors) Global
	sslThreadController thread = ThreadQuest as sslThreadController
	Int tid = ThreadIdOf(ThreadQuest)
	If NewActors && NewActors.Length > 0
		thread.SendThreadEvent("ActorChangeStart")
		ReplaceActors(ThreadQuest, NewActors)
		SLAdapterCompat.OnSceneStart(tid)
		thread.SendThreadEvent("ActorChangeEnd")
	EndIf
	If FinishEvent == ""
		Return
	EndIf
	RunHooks(thread, 2)
	thread.SendThreadEvent(FinishEvent)
	ThreadSetVar(tid, "history", CsvAppend(ThreadGetVar(tid, "history"), OThread.GetScene(ThreadOStimId(tid))))
	If LeadInEnded
		thread.LeadIn = False
		thread.SendThreadEvent("LeadInEnd")
	Else
		thread.SendThreadEvent("AnimationChange")
	EndIf
	thread.SendThreadEvent("StageStart")
	RunHooks(thread, 1)
EndFunction

; SceneClimax: send the OrgasmStart thread event too. SexLab P+ with separate (SLSO) orgasms sends it only for NPC-only
; threads; with the player, each orgasm is just SexLabOrgasm and SexLabOrgasmSeparate.
Function OnThreadOrgasm(Quest ThreadQuest, Actor ActorRef, Int Count, Int ThreadID, Bool SceneClimax) Global
	sslThreadController thread = ThreadQuest as sslThreadController
	If SceneClimax
		thread.SendThreadEvent("OrgasmStart")
	EndIf
	SendTrackedEvent(ActorRef, "Orgasm", ThreadID)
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

Function RunHooks(sslThreadController Thread, Int Kind) Global
	ReferenceAlias[] hooks = RegisteredHooks()
	Actor[] actors = ThreadActors(Thread.tid)
	String[] tags = ThreadTags(Thread.tid)
	Int i = 0
	While i < hooks.Length
		SexLabThreadHook modern = hooks[i] as SexLabThreadHook
		sslThreadHook legacy = hooks[i] as sslThreadHook
		If modern
			If Kind == 0
				modern.OnAnimationStarting(Thread)
			ElseIf Kind == 1
				modern.OnStageStart(Thread)
			ElseIf Kind == 2
				modern.OnStageEnd(Thread)
			Else
				modern.OnAnimationEnd(Thread)
			EndIf
		ElseIf legacy && legacy.CanRunHook(actors, tags)
			If Kind == 0
				legacy.AnimationStarting(Thread)
				legacy.AnimationPrepare(Thread)
			ElseIf Kind == 1
				legacy.StageStart(Thread)
			ElseIf Kind == 2
				legacy.StageEnd(Thread)
			Else
				legacy.AnimationEnding(Thread)
				legacy.AnimationEnd(Thread)
			EndIf
		EndIf
		i += 1
	EndWhile
EndFunction

Function SendTrackedEvents(Int ThreadID, String Hook) Global
	Actor[] actors = ThreadActors(ThreadID)
	Int i = 0
	While i < actors.Length
		SendTrackedEvent(actors[i], Hook, ThreadID)
		i += 1
	EndWhile
EndFunction

Function SendTrackedEvent(Actor ActorRef, String Hook, Int ThreadID) Global
	String[] callbacks = TrackedCallbacks(ActorRef)
	Int i = 0
	While i < callbacks.Length
		If Hook != ""
			MakeTrackingEvent(ActorRef, callbacks[i] + "_" + Hook, ThreadID)
		Else
			MakeTrackingEvent(ActorRef, callbacks[i], ThreadID)
		EndIf
		i += 1
	EndWhile
EndFunction

Function MakeTrackingEvent(Actor ActorRef, String Callback, Int ThreadID) Global
	Int eid = ModEvent.Create(Callback)
	If eid
		ModEvent.PushForm(eid, ActorRef)
		ModEvent.PushInt(eid, ThreadID)
		ModEvent.Send(eid)
	EndIf
EndFunction

String Function HookKey(ReferenceAlias Hook) Global
	Return "hooklock" + Hook.GetOwningQuest().GetFormID() + "_" + Hook.GetID()
EndFunction

String Function ActorKey(String Name, Actor ActorRef) Global
	If !ActorRef
		Return Name
	EndIf
	Return Name + "@" + ActorRef.GetFormID()
EndFunction

Bool Function CsvHas(String Csv, String Item) Global
	Return Item != "" && StringUtil.Find("," + Csv + ",", "," + Item + ",") >= 0
EndFunction

String Function CsvAppend(String Csv, String Item) Global
	If Item == ""
		Return Csv
	ElseIf Csv == ""
		Return Item
	EndIf
	Return Csv + "," + Item
EndFunction

String Function CsvAdd(String Csv, String Item) Global
	If CsvHas(Csv, Item)
		Return Csv
	EndIf
	Return CsvAppend(Csv, Item)
EndFunction

String Function CsvRemove(String Csv, String Item) Global
	String[] parts = StringUtil.Split(Csv, ",")
	String out = ""
	Int i = 0
	While i < parts.Length
		If parts[i] != Item
			out = CsvAppend(out, parts[i])
		EndIf
		i += 1
	EndWhile
	Return out
EndFunction

String Function JoinStrings(String[] List) Global
	String out = ""
	Int i = 0
	While List && i < List.Length
		out = CsvAppend(out, List[i])
		i += 1
	EndWhile
	Return out
EndFunction

String Function JoinInts(Int[] List) Global
	String out = ""
	Int i = 0
	While List && i < List.Length
		out = CsvAppend(out, List[i] as String)
		i += 1
	EndWhile
	Return out
EndFunction

Int[] Function InterTypes(Int ThreadID, Actor Position, Actor Partner) Global
	Int[] pairs = ThreadInteractions(ThreadID, Position)
	Actor[] actors = ThreadOStimActors(ThreadID)
	Int[] out = Utility.CreateIntArray(0)
	Int i = 0
	While i + 1 < pairs.Length
		If (!Partner || (pairs[i + 1] >= 0 && pairs[i + 1] < actors.Length && actors[pairs[i + 1]] == Partner)) && IntIndex(out, pairs[i]) < 0
			out = sslUtility.PushInt(pairs[i], out)
		EndIf
		i += 2
	EndWhile
	Return out
EndFunction

Bool Function InterHas(Int ThreadID, Actor Position, Int InterType, Actor Partner) Global
	Return IntIndex(InterTypes(ThreadID, Position, Partner), InterType) >= 0
EndFunction

Bool[] Function InterFlags(Int ThreadID, Actor Position) Global
	Bool[] out = Utility.CreateBoolArray(27)
	Int[] types = InterTypes(ThreadID, Position, None)
	Int i = 0
	While i < types.Length
		If types[i] >= 0 && types[i] < 27
			out[types[i]] = True
		EndIf
		i += 1
	EndWhile
	Return out
EndFunction

Actor[] Function InterPartners(Int ThreadID, Actor Position, Int InterType) Global
	Int[] pairs = ThreadInteractions(ThreadID, Position)
	Actor[] actors = ThreadOStimActors(ThreadID)
	Actor[] out = ActorsOfSize(0)
	Int i = 0
	While i + 1 < pairs.Length
		Int other = pairs[i + 1]
		If pairs[i] == InterType && other >= 0 && other < actors.Length && actors[other] != Position && ActorIndex(out, actors[other]) < 0
			out = sslUtility.PushActor(actors[other], out)
		EndIf
		i += 2
	EndWhile
	Return out
EndFunction

Actor[] Function SortByGender(Actor[] Positions, Bool FemaleFirst) Global
	If !Positions
		Return Positions
	EndIf
	Actor[] out = ActorsOfSize(0)
	Int first = 1
	Int second = 0
	If !FemaleFirst
		first = 0
		second = 1
	EndIf
	Int pass = 0
	While pass < 3
		Int i = 0
		While i < Positions.Length
			Int g = Gender(Positions[i])
			If (pass == 0 && g == first) || (pass == 1 && g == second) || (pass == 2 && g != first && g != second)
				out = sslUtility.PushActor(Positions[i], out)
			EndIf
			i += 1
		EndWhile
		pass += 1
	EndWhile
	Return out
EndFunction

Bool Function NavigateByTags(Int ThreadID, String Tags) Global
	Int ostimId = ThreadOStimId(ThreadID)
	If ostimId < 0
		Return False
	EndIf
	If Tags == ""
		AdvanceScene(ThreadID, False)
		Return True
	EndIf
	Actor[] actors = ThreadOStimActors(ThreadID)
	sslBaseAnimation request = MakeRequest(actors.Length, Tags, "", False)
	String current = OThread.GetScene(ostimId)
	String own = SceneForRequest(actors, request.RequestID, ThreadVictim(ThreadID) != None, ostimId, current)
	If own != ""
		OThread.NavigateTo(ostimId, own)
		Return True
	EndIf
	String[] q = SceneQuery(request.RequestID, ThreadVictim(ThreadID) != None)
	Int i = 0
	While i + 5 < q.Length
		String next = FindScene(actors, q, i)
		If next != "" && next != current
			OThread.NavigateTo(ostimId, next)
			Return True
		EndIf
		i += 6
	EndWhile
	Return False
EndFunction

String[] Function SkillNameList() Global
	Return StringUtil.Split("Foreplay,Vaginal,Anal,Oral,Pure,Lewd,Males,Females,Creatures,Masturbation,Aggressor,Victim,SexCount,PlayerSex,Sexuality,TimeSpent,LastSex.RealTime,LastSex.GameTime,VaginalCount,AnalCount,OralCount", ",")
EndFunction

String Function StatisticKey(Int Id) Global
	String[] keys = StringUtil.Split("LastSex.GameTime,TimeSpent,Vaginal,Anal,Oral,Males,Females,Futa,Creatures,OralCount,VaginalCount,AnalCount,Masturbation,Victim,Aggressor,SexCount,Sexuality,Arousal", ",")
	If Id < 0 || Id >= keys.Length
		Return ""
	EndIf
	Return keys[Id]
EndFunction

Bool Function IsSkillName(String Name) Global
	Return StringIndex(SkillNameList(), Name) >= 0
EndFunction

Float Function SkillGet(Actor ActorRef, String Name) Global
	String value = GetFormValue(ActorRef, "skill." + Name)
	If value == "" && Name == "Sexuality"
		Return 100.0
	EndIf
	Return value as Float
EndFunction

Function SkillSet(Actor ActorRef, String Name, Float Value) Global
	If !ActorRef || Name == ""
		Return
	EndIf
	SetFormValue(ActorRef, "skill." + Name, Value as String)
	SetFormValue(ActorRef, "tracked", "1")
EndFunction

Float Function SkillAdjust(Actor ActorRef, String Name, Float By) Global
	Float value = SkillGet(ActorRef, Name) + By
	SkillSet(ActorRef, Name, value)
	Return value
EndFunction

Int Function Bump(Actor ActorRef, String ValueKey, Int By) Global
	Int value = (GetFormValue(ActorRef, ValueKey) as Int) + By
	SetFormValue(ActorRef, ValueKey, value as String)
	Return value
EndFunction

Actor[] Function ActorsUnder(Actor ActorRef, String Prefix) Global
	String[] ids = GetFormKeys(ActorRef, Prefix)
	Actor[] out = ActorsOfSize(0)
	Int i = 0
	While i < ids.Length
		Actor found = Game.GetForm(ids[i] as Int) as Actor
		If found
			out = sslUtility.PushActor(found, out)
		EndIf
		i += 1
	EndWhile
	Return out
EndFunction

Actor Function LastOf(Actor ActorRef, String Name) Global
	Int id = GetFormValue(ActorRef, "last." + Name) as Int
	If id == 0
		Return None
	EndIf
	Return Game.GetForm(id) as Actor
EndFunction

Function AddEncounter(Actor ActorRef, Actor Partner, Int EncounterType) Global
	If !ActorRef || !Partner || ActorRef == Partner
		Return
	EndIf
	String id = Partner.GetFormID() as String
	Bump(ActorRef, "met." + id, 1)
	SetFormValue(ActorRef, "metlast." + id, Utility.GetCurrentGameTime() as String)
	SetFormValue(ActorRef, "last.partner", id)
	If EncounterType == 1
		Bump(ActorRef, "vic." + id, 1)
		SetFormValue(ActorRef, "last.aggressor", id)
	ElseIf EncounterType == 2
		Bump(ActorRef, "asl." + id, 1)
		SetFormValue(ActorRef, "last.victim", id)
	ElseIf EncounterType == 3
		Bump(ActorRef, "sub." + id, 1)
		SetFormValue(ActorRef, "last.dominant", id)
	ElseIf EncounterType == 4
		Bump(ActorRef, "dom." + id, 1)
		SetFormValue(ActorRef, "last.submissive", id)
	EndIf
	SetFormValue(ActorRef, "tracked", "1")
EndFunction

Function ResetStats(Actor ActorRef) Global
	ClearFormValues(ActorRef, "skill.")
	ClearFormValues(ActorRef, "custom.")
	ClearFormValues(ActorRef, "met")
	ClearFormValues(ActorRef, "vic.")
	ClearFormValues(ActorRef, "asl.")
	ClearFormValues(ActorRef, "sub.")
	ClearFormValues(ActorRef, "dom.")
	ClearFormValues(ActorRef, "last.")
	ClearFormValues(ActorRef, "tracked")
EndFunction

Function RecordThreadStats(Int ThreadID) Global
	Actor[] actors = ThreadActors(ThreadID)
	Actor[] victims = ThreadVictims(ThreadID)
	Bool aggressive = ThreadIsAggressive(ThreadID)
	Float spent = (ThreadGetVar(ThreadID, "ended") as Float) - (ThreadGetVar(ThreadID, "started") as Float)
	If spent < 0.0
		spent = 0.0
	EndIf
	Bool vaginal = ThreadHasTag(ThreadID, "Vaginal")
	Bool anal = ThreadHasTag(ThreadID, "Anal")
	Bool oral = ThreadHasTag(ThreadID, "Oral")
	Actor player = Game.GetPlayer()
	Int i = 0
	While i < actors.Length
		Actor who = actors[i]
		Bool isVictim = ActorIndex(victims, who) >= 0
		SkillAdjust(who, "SexCount", 1.0)
		SkillAdjust(who, "TimeSpent", spent)
		SkillSet(who, "LastSex.GameTime", Utility.GetCurrentGameTime())
		SkillSet(who, "LastSex.RealTime", SexLabUtil.GetCurrentGameRealTime())
		If actors.Length == 1
			SkillAdjust(who, "Masturbation", 1.0)
		EndIf
		If vaginal
			SkillAdjust(who, "Vaginal", 1.0)
			SkillAdjust(who, "VaginalCount", 1.0)
		EndIf
		If anal
			SkillAdjust(who, "Anal", 1.0)
			SkillAdjust(who, "AnalCount", 1.0)
		EndIf
		If oral
			SkillAdjust(who, "Oral", 1.0)
			SkillAdjust(who, "OralCount", 1.0)
		EndIf
		If !vaginal && !anal && !oral
			SkillAdjust(who, "Foreplay", 1.0)
		EndIf
		If isVictim
			SkillAdjust(who, "Victim", 1.0)
		ElseIf victims.Length > 0
			SkillAdjust(who, "Aggressor", 1.0)
		EndIf
		If aggressive && !isVictim
			SkillAdjust(who, "Lewd", 1.0)
		ElseIf !aggressive
			SkillAdjust(who, "Pure", 1.0)
		EndIf
		Int myGender = Gender(who)
		Int j = 0
		While j < actors.Length
			Actor other = actors[j]
			If other != who
				Int encounter = 0
				If isVictim && ActorIndex(victims, other) < 0
					encounter = 1
				ElseIf !isVictim && ActorIndex(victims, other) >= 0
					encounter = 2
				EndIf
				AddEncounter(who, other, encounter)
				Int g = Gender(other)
				Int sex = ActorSex(other)
				If sex == 2
					SkillAdjust(who, "Futa", 1.0)
				ElseIf g == 0
					SkillAdjust(who, "Males", 1.0)
				ElseIf g == 1
					SkillAdjust(who, "Females", 1.0)
				Else
					SkillAdjust(who, "Creatures", 1.0)
				EndIf
				If other == player
					SkillAdjust(who, "PlayerSex", 1.0)
				EndIf
				If myGender < 2 && g < 2
					If g == myGender
						SkillSet(who, "Sexuality", sslUtility.ClampFloat(SkillGet(who, "Sexuality") - 1.0, 0.0, 100.0))
					Else
						SkillSet(who, "Sexuality", sslUtility.ClampFloat(SkillGet(who, "Sexuality") + 1.0, 0.0, 100.0))
					EndIf
				EndIf
			EndIf
			j += 1
		EndWhile
		i += 1
	EndWhile
EndFunction

String[] Function ExpressionNames() Global
	Return StringUtil.Split("Pleasure,Happy,Joy,Shy,Sad,Afraid,Pained,Angry,Ahegao", ",")
EndFunction

Int Function ExpressionMood(String Name) Global
	String[] names = ExpressionNames()
	Int[] moods = Utility.CreateIntArray(9)
	moods[0] = 10
	moods[1] = 10
	moods[2] = 10
	moods[3] = 13
	moods[4] = 11
	moods[5] = 9
	moods[6] = 11
	moods[7] = 8
	moods[8] = 12
	Int i = StringIndex(names, Name)
	If i < 0
		Return 7
	EndIf
	Return moods[i]
EndFunction

String[] Function ExpressionTagsOf(String Name) Global
	If Name == "Sad" || Name == "Afraid" || Name == "Pained"
		Return StringUtil.Split("Victim,Unhappy," + Name, ",")
	ElseIf Name == "Angry"
		Return StringUtil.Split("Aggressor,Angry", ",")
	ElseIf StringIndex(ExpressionNames(), Name) >= 0
		Return StringUtil.Split("Normal,Consensual,Happy," + Name, ",")
	EndIf
	Return Utility.CreateStringArray(0)
EndFunction

Float[] Function ExpressionPreset(String Name, Int Strength, Bool Female, Bool OpenMouth) Global
	Float[] out = Utility.CreateFloatArray(32)
	Float level = sslUtility.ClampFloat(Strength / 100.0, 0.0, 1.0)
	out[30] = ExpressionMood(Name) as Float
	out[31] = 0.3 + level * 0.7
	If Name == "Ahegao"
		out[1] = 0.7
		out[16 + 4] = 0.5
		out[16 + 5] = 0.5
	ElseIf Name == "Pleasure" || Name == "Joy"
		out[16 + 0] = level * 0.4
		out[16 + 1] = level * 0.4
	ElseIf Name == "Pained" || Name == "Afraid"
		out[16 + 2] = level * 0.5
		out[16 + 3] = level * 0.5
	EndIf
	If OpenMouth
		Float[] mouth = SexLabUtil.GetConfig().GetOpenMouthPhonemes(Female)
		Int i = 0
		While i < 16
			If mouth[i] > out[i]
				out[i] = mouth[i]
			EndIf
			i += 1
		EndWhile
	EndIf
	Return out
EndFunction

String[] Function ExpressionsForStatus(Bool Victim, Bool Aggressor) Global
	If Victim
		Return StringUtil.Split("Sad,Afraid,Pained", ",")
	ElseIf Aggressor
		Return StringUtil.Split("Angry,Pleasure,Happy", ",")
	EndIf
	Return StringUtil.Split("Pleasure,Happy,Joy,Shy", ",")
EndFunction

String[] Function ExpressionsWithTag(String Tags) Global
	String[] wanted = sslUtility.ArgString(Tags)
	String[] names = ExpressionNames()
	String out = ""
	Int i = 0
	While i < names.Length
		If CheckTagList(ExpressionTagsOf(names[i]), wanted, False, False)
			out = CsvAppend(out, names[i])
		EndIf
		i += 1
	EndWhile
	Return sslUtility.ClearEmpty(StringUtil.Split(out, ","))
EndFunction

sslBaseExpression[] Function ExpressionObjects(String[] Names) Global
	Names = sslUtility.ClearEmpty(Names)
	sslBaseExpression[] out = sslUtility.ExpressionArray(Names.Length)
	Int i = 0
	While i < out.Length
		out[i] = MakeExpression(Names[i])
		i += 1
	EndWhile
	Return out
EndFunction

String[] Function VoiceNames() Global
	String[] names = VoiceSetNames()
	Int i = StringIndex(names, "mute")
	If i >= 0
		names[i] = ""
	EndIf
	Return sslUtility.ClearEmpty(names)
EndFunction

Int Function VoiceGender(String Name) Global
	If StartsWithText(Name, "ocr") || ContainsText(Name, "creature")
		Return 2
	ElseIf ContainsText(Name, "female")
		Return 1
	ElseIf ContainsText(Name, "male")
		Return 0
	EndIf
	Return -1
EndFunction

String[] Function VoiceTagsOf(String Name) Global
	Int g = VoiceGender(Name)
	If g == 1
		Return Utility.CreateStringArray(1, "Female")
	ElseIf g == 0
		Return Utility.CreateStringArray(1, "Male")
	ElseIf g >= 2
		Return Utility.CreateStringArray(1, "Creature")
	EndIf
	Return Utility.CreateStringArray(0)
EndFunction

String[] Function VoicesForGender(Int Wanted) Global
	String[] names = VoiceNames()
	String out = ""
	Int i = 0
	While i < names.Length
		Int g = VoiceGender(names[i])
		If g < 0 || g == Wanted || (Wanted >= 2 && g >= 2)
			out = CsvAppend(out, names[i])
		EndIf
		i += 1
	EndWhile
	Return sslUtility.ClearEmpty(StringUtil.Split(out, ","))
EndFunction

sslBaseVoice[] Function VoiceObjects(String[] Names) Global
	Names = sslUtility.ClearEmpty(Names)
	sslBaseVoice[] out = sslUtility.VoiceArray(Names.Length)
	Int i = 0
	While i < out.Length
		out[i] = MakeVoice(Names[i])
		i += 1
	EndWhile
	Return out
EndFunction

Function MoveLips(Actor ActorRef, Float Strength, Float MoveTime) Global
	If !ActorRef
		Return
	EndIf
	Float before = FaceGetPhoneme(ActorRef, 1)
	FaceSetPhoneme(ActorRef, 1, sslUtility.ClampFloat(0.2 + Strength * 0.6, 0.0, 1.0))
	Utility.Wait(sslUtility.ClampFloat(MoveTime, 0.05, 1.0))
	FaceSetPhoneme(ActorRef, 1, before)
EndFunction

Form[] Function Strapons() Global
	String[] ids = GetFormKeys(AnnotationStore(), "strapon.")
	Form[] out = Utility.CreateFormArray(0)
	Int i = 0
	While i < ids.Length
		Form item = Game.GetForm(ids[i] as Int)
		If item
			out = sslUtility.PushForm(item, out)
		EndIf
		i += 1
	EndWhile
	Return out
EndFunction

Int Function ReleaseOwned(String Kind, Form Owner) Global
	If !Owner
		Return 0
	EndIf
	Form store = AnnotationStore()
	String[] tokens = GetFormKeys(store, "owner." + Kind + ".")
	String wanted = Owner.GetFormID() as String
	Int count = 0
	Int i = 0
	While i < tokens.Length
		If GetFormValue(store, "owner." + Kind + "." + tokens[i]) == wanted
			SetFormValue(store, "owner." + Kind + "." + tokens[i], "")
			SetFormValue(store, "token." + Kind + "." + tokens[i], "")
			count += 1
		EndIf
		i += 1
	EndWhile
	Return count
EndFunction

sslThreadHook[] Function LegacyHooks() Global
	ReferenceAlias[] all = RegisteredHooks()
	Int n = 0
	Int i = 0
	While i < all.Length
		If all[i] as sslThreadHook
			n += 1
		EndIf
		i += 1
	EndWhile
	sslThreadHook[] out = LegacyHookArray(n)
	Int j = 0
	i = 0
	While i < all.Length && j < n
		sslThreadHook hook = all[i] as sslThreadHook
		If hook
			out[j] = hook
			j += 1
		EndIf
		i += 1
	EndWhile
	Return out
EndFunction

sslThreadHook[] Function LegacyHookArray(Int n) Global
	sslThreadHook[] nothing
	If n <= 0
		Return nothing
	ElseIf n == 1
		Return new sslThreadHook[1]
	ElseIf n == 2
		Return new sslThreadHook[2]
	ElseIf n == 3
		Return new sslThreadHook[3]
	ElseIf n == 4
		Return new sslThreadHook[4]
	ElseIf n == 5
		Return new sslThreadHook[5]
	ElseIf n == 6
		Return new sslThreadHook[6]
	ElseIf n == 7
		Return new sslThreadHook[7]
	ElseIf n == 8
		Return new sslThreadHook[8]
	ElseIf n == 9
		Return new sslThreadHook[9]
	ElseIf n == 10
		Return new sslThreadHook[10]
	ElseIf n == 11
		Return new sslThreadHook[11]
	ElseIf n == 12
		Return new sslThreadHook[12]
	ElseIf n == 13
		Return new sslThreadHook[13]
	ElseIf n == 14
		Return new sslThreadHook[14]
	ElseIf n == 15
		Return new sslThreadHook[15]
	ElseIf n == 16
		Return new sslThreadHook[16]
	ElseIf n == 17
		Return new sslThreadHook[17]
	ElseIf n == 18
		Return new sslThreadHook[18]
	ElseIf n == 19
		Return new sslThreadHook[19]
	ElseIf n == 20
		Return new sslThreadHook[20]
	ElseIf n == 21
		Return new sslThreadHook[21]
	ElseIf n == 22
		Return new sslThreadHook[22]
	ElseIf n == 23
		Return new sslThreadHook[23]
	ElseIf n == 24
		Return new sslThreadHook[24]
	ElseIf n == 25
		Return new sslThreadHook[25]
	ElseIf n == 26
		Return new sslThreadHook[26]
	ElseIf n == 27
		Return new sslThreadHook[27]
	ElseIf n == 28
		Return new sslThreadHook[28]
	ElseIf n == 29
		Return new sslThreadHook[29]
	ElseIf n == 30
		Return new sslThreadHook[30]
	ElseIf n == 31
		Return new sslThreadHook[31]
	ElseIf n == 32
		Return new sslThreadHook[32]
	ElseIf n == 33
		Return new sslThreadHook[33]
	ElseIf n == 34
		Return new sslThreadHook[34]
	ElseIf n == 35
		Return new sslThreadHook[35]
	ElseIf n == 36
		Return new sslThreadHook[36]
	ElseIf n == 37
		Return new sslThreadHook[37]
	ElseIf n == 38
		Return new sslThreadHook[38]
	ElseIf n == 39
		Return new sslThreadHook[39]
	ElseIf n == 40
		Return new sslThreadHook[40]
	ElseIf n == 41
		Return new sslThreadHook[41]
	ElseIf n == 42
		Return new sslThreadHook[42]
	ElseIf n == 43
		Return new sslThreadHook[43]
	ElseIf n == 44
		Return new sslThreadHook[44]
	ElseIf n == 45
		Return new sslThreadHook[45]
	ElseIf n == 46
		Return new sslThreadHook[46]
	ElseIf n == 47
		Return new sslThreadHook[47]
	ElseIf n == 48
		Return new sslThreadHook[48]
	ElseIf n == 49
		Return new sslThreadHook[49]
	ElseIf n == 50
		Return new sslThreadHook[50]
	ElseIf n == 51
		Return new sslThreadHook[51]
	ElseIf n == 52
		Return new sslThreadHook[52]
	ElseIf n == 53
		Return new sslThreadHook[53]
	ElseIf n == 54
		Return new sslThreadHook[54]
	ElseIf n == 55
		Return new sslThreadHook[55]
	ElseIf n == 56
		Return new sslThreadHook[56]
	ElseIf n == 57
		Return new sslThreadHook[57]
	ElseIf n == 58
		Return new sslThreadHook[58]
	ElseIf n == 59
		Return new sslThreadHook[59]
	ElseIf n == 60
		Return new sslThreadHook[60]
	ElseIf n == 61
		Return new sslThreadHook[61]
	ElseIf n == 62
		Return new sslThreadHook[62]
	ElseIf n == 63
		Return new sslThreadHook[63]
	ElseIf n == 64
		Return new sslThreadHook[64]
	ElseIf n == 65
		Return new sslThreadHook[65]
	ElseIf n == 66
		Return new sslThreadHook[66]
	ElseIf n == 67
		Return new sslThreadHook[67]
	ElseIf n == 68
		Return new sslThreadHook[68]
	ElseIf n == 69
		Return new sslThreadHook[69]
	ElseIf n == 70
		Return new sslThreadHook[70]
	ElseIf n == 71
		Return new sslThreadHook[71]
	ElseIf n == 72
		Return new sslThreadHook[72]
	ElseIf n == 73
		Return new sslThreadHook[73]
	ElseIf n == 74
		Return new sslThreadHook[74]
	ElseIf n == 75
		Return new sslThreadHook[75]
	ElseIf n == 76
		Return new sslThreadHook[76]
	ElseIf n == 77
		Return new sslThreadHook[77]
	ElseIf n == 78
		Return new sslThreadHook[78]
	ElseIf n == 79
		Return new sslThreadHook[79]
	ElseIf n == 80
		Return new sslThreadHook[80]
	ElseIf n == 81
		Return new sslThreadHook[81]
	ElseIf n == 82
		Return new sslThreadHook[82]
	ElseIf n == 83
		Return new sslThreadHook[83]
	ElseIf n == 84
		Return new sslThreadHook[84]
	ElseIf n == 85
		Return new sslThreadHook[85]
	ElseIf n == 86
		Return new sslThreadHook[86]
	ElseIf n == 87
		Return new sslThreadHook[87]
	ElseIf n == 88
		Return new sslThreadHook[88]
	ElseIf n == 89
		Return new sslThreadHook[89]
	ElseIf n == 90
		Return new sslThreadHook[90]
	ElseIf n == 91
		Return new sslThreadHook[91]
	ElseIf n == 92
		Return new sslThreadHook[92]
	ElseIf n == 93
		Return new sslThreadHook[93]
	ElseIf n == 94
		Return new sslThreadHook[94]
	ElseIf n == 95
		Return new sslThreadHook[95]
	ElseIf n == 96
		Return new sslThreadHook[96]
	ElseIf n == 97
		Return new sslThreadHook[97]
	ElseIf n == 98
		Return new sslThreadHook[98]
	ElseIf n == 99
		Return new sslThreadHook[99]
	ElseIf n == 100
		Return new sslThreadHook[100]
	ElseIf n == 101
		Return new sslThreadHook[101]
	ElseIf n == 102
		Return new sslThreadHook[102]
	ElseIf n == 103
		Return new sslThreadHook[103]
	ElseIf n == 104
		Return new sslThreadHook[104]
	ElseIf n == 105
		Return new sslThreadHook[105]
	ElseIf n == 106
		Return new sslThreadHook[106]
	ElseIf n == 107
		Return new sslThreadHook[107]
	ElseIf n == 108
		Return new sslThreadHook[108]
	ElseIf n == 109
		Return new sslThreadHook[109]
	ElseIf n == 110
		Return new sslThreadHook[110]
	ElseIf n == 111
		Return new sslThreadHook[111]
	ElseIf n == 112
		Return new sslThreadHook[112]
	ElseIf n == 113
		Return new sslThreadHook[113]
	ElseIf n == 114
		Return new sslThreadHook[114]
	ElseIf n == 115
		Return new sslThreadHook[115]
	ElseIf n == 116
		Return new sslThreadHook[116]
	ElseIf n == 117
		Return new sslThreadHook[117]
	ElseIf n == 118
		Return new sslThreadHook[118]
	ElseIf n == 119
		Return new sslThreadHook[119]
	ElseIf n == 120
		Return new sslThreadHook[120]
	ElseIf n == 121
		Return new sslThreadHook[121]
	ElseIf n == 122
		Return new sslThreadHook[122]
	ElseIf n == 123
		Return new sslThreadHook[123]
	ElseIf n == 124
		Return new sslThreadHook[124]
	ElseIf n == 125
		Return new sslThreadHook[125]
	ElseIf n == 126
		Return new sslThreadHook[126]
	ElseIf n == 127
		Return new sslThreadHook[127]
	ElseIf n == 128
		Return new sslThreadHook[128]
	EndIf
	Return new sslThreadHook[128]
EndFunction

Int Function ActorIndex(Actor[] List, Actor Item) Global
	If !List || List.Length == 0
		Return -1
	EndIf
	Return List.Find(Item)
EndFunction

Int Function StringIndex(String[] List, String Item) Global
	If !List || List.Length == 0
		Return -1
	EndIf
	Return List.Find(Item)
EndFunction

Int Function IntIndex(Int[] List, Int Item) Global
	If !List || List.Length == 0
		Return -1
	EndIf
	Return List.Find(Item)
EndFunction

Int Function FloatIndex(Float[] List, Float Item) Global
	If !List || List.Length == 0
		Return -1
	EndIf
	Return List.Find(Item)
EndFunction

Int Function FormIndex(Form[] List, Form Item) Global
	If !List || List.Length == 0
		Return -1
	EndIf
	Return List.Find(Item)
EndFunction

Int Function AliasIndex(ReferenceAlias[] List, ReferenceAlias Item) Global
	If !List || List.Length == 0
		Return -1
	EndIf
	Return List.Find(Item)
EndFunction

Int Function ObjectIndex(ObjectReference[] List, ObjectReference Item) Global
	If !List || List.Length == 0
		Return -1
	EndIf
	Return List.Find(Item)
EndFunction
