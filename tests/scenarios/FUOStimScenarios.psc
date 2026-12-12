Scriptname FUOStimScenarios Hidden

String Function Check(String Label, Bool Passed) Global
	If Passed
		Return Label + "=ok "
	EndIf
	Return Label + "=FAIL "
EndFunction

Bool Function WaitRunning(Float Seconds) Global
	Float waited = 0.0
	While waited < Seconds
		If OThread.IsRunning(0) && OThread.GetScene(0) != "" && OThread.GetActors(0).Length > 0
			Return True
		EndIf
		Utility.Wait(0.5)
		waited += 0.5
	EndWhile
	Return False
EndFunction

Bool Function StopAndWait() Global
	OThread.Stop(0)
	Float waited = 0.0
	While waited < 30.0
		If !OThread.IsRunning(0)
			Utility.Wait(12.0)
			Return True
		EndIf
		Utility.Wait(0.5)
		waited += 0.5
	EndWhile
	Return False
EndFunction

Int Function StartWith(Actor Npc, String SceneID) Global
	Actor player = Game.GetPlayer()
	Actor[] dominants = OActorUtil.ToArray(Npc)
	Actor[] sorted = OActorUtil.Sort(OActorUtil.ToArray(Npc, player), dominants)
	Int builder = OThreadBuilder.Create(sorted)
	OThreadBuilder.SetDominantActors(builder, dominants)
	OThreadBuilder.SetStartingAnimation(builder, SceneID)
	OThreadBuilder.NoFurniture(builder)
	Return OSafeThread.Start(builder, sorted, "FUTest")
EndFunction

String Function Lifecycle(Actor Npc) Global
	String out = "Lifecycle: "
	Actor[] sorted = OActorUtil.Sort(OActorUtil.ToArray(Npc, Game.GetPlayer()), OActorUtil.ToArray(Npc))
	out += Check("sortNpcFirst", sorted.Length == 2 && sorted[0] == Npc)
	out += Check("searchFinds", OLibrary.GetRandomScene(sorted) != "")
	Int id = StartWith(Npc, "SexLabMissionary-1")
	out += Check("startId0", id == 0)
	out += Check("running", WaitRunning(60.0))
	String SceneID = OThread.GetScene(0)
	out += Check("sceneId", StringUtil.Find(SceneID, "sexlabmissionary-") == 0)
	out += Check("actor0Npc", OThread.GetActor(0, 0) == Npc)
	out += Check("isInOStim", OActor.IsInOStim(Npc) && OActor.IsInOStim(Game.GetPlayer()))
	Int vaginal = OMetadata.FindAction(SceneID, "vaginalsex")
	out += Check("vaginalAction", vaginal >= 0)
	out += Check("roles", vaginal >= 0 && OMetadata.GetActionActor(SceneID, vaginal) == 0 && OMetadata.GetActionTarget(SceneID, vaginal) == 1)
	out += Check("stopped", StopAndWait())
	out += Check("notInOStim", !OActor.IsInOStim(Npc))
	Return out + "scene=" + SceneID
EndFunction

String Function ClimaxIn(Actor Npc, String SceneID, String Label, Bool PlayerToo) Global
	Actor player = Game.GetPlayer()
	String out = Label + ": "
	Float fullBefore = OMania.GetFullness(player)
	Bool pregnantBefore = OMania.IsPregnant(player)
	StartWith(Npc, SceneID)
	out += Check("running", WaitRunning(60.0))
	Utility.Wait(6.0)
	String played = OThread.GetScene(0)
	OActor.Climax(Npc, True)
	Utility.Wait(4.0)
	out += Check("npcClimaxed", OActor.GetTimesClimaxed(Npc) >= 1)
	If PlayerToo
		OActor.Climax(player, True)
		Utility.Wait(4.0)
		out += Check("playerClimaxed", OActor.GetTimesClimaxed(player) >= 1)
	EndIf
	Float fullAfter = OMania.GetFullness(player)
	Bool pregnantAfter = OMania.IsPregnant(player)
	out += Check("stopped", StopAndWait())
	Return out + "scene=" + played + " fullness=" + fullBefore + "->" + fullAfter + " pregnant=" + pregnantBefore + "->" + pregnantAfter
EndFunction

String Function Vaginal(Actor Npc) Global
	Return ClimaxIn(Npc, "SexLabMissionary-1", "Vaginal", True)
EndFunction

String Function Anal(Actor Npc) Global
	Return ClimaxIn(Npc, "APDoggyStyle-1", "Anal", False)
EndFunction

String Function Aggressive(Actor Npc) Global
	String out = ClimaxIn(Npc, "SexLabAggrMissionary-1", "Aggressive", False)
	Return out + " tagged=" + OMetadata.HasSceneTag("sexlabaggrmissionary-1", "aggressive")
EndFunction

String Function Surrender(Actor Npc) Global
	String out = "Surrender: "
	Npc.SendModEvent("OMania_SurrenderRequested", "", 1.0)
	Bool started = WaitRunning(60.0)
	out += Check("sceneStarted", started)
	If !started
		Return out
	EndIf
	String SceneID = OThread.GetScene(0)
	out += Check("npcInScene", OThread.GetActorPosition(0, Npc) >= 0)
	Utility.Wait(6.0)
	OActor.Climax(Npc, True)
	Utility.Wait(4.0)
	out += Check("stopped", StopAndWait())
	Utility.Wait(8.0)
	out += Check("controlsBack", Game.IsMovementControlsEnabled())
	Return out + "scene=" + SceneID
EndFunction

String Function QuickPlus(Actor Npc) Global
	Actor player = Game.GetPlayer()
	String out = "QuickPlus: scenes=" + OLibrary.GetAllScenes().Length + " "
	Actor[] sorted = OActorUtil.Sort(OActorUtil.ToArray(Npc, player), OActorUtil.ToArray(Npc))
	String picked = OLibrary.GetRandomSceneWithAction(sorted, "vaginalsex")
	out += Check("found", picked != "")
	If picked == ""
		Return out
	EndIf
	StartWith(Npc, picked)
	out += Check("running", WaitRunning(30.0))
	out += Check("actor0Npc", OThread.GetActor(0, 0) == Npc)
	Utility.Wait(4.0)
	String playing = OThread.GetScene(0)
	out += Check("sameScene", playing == picked)
	out += "actions=" + FUOStimBridge.JoinStrings(OMetadata.GetActionTypes(playing), ",") + " "
	OActor.Climax(Npc, True)
	Utility.Wait(3.0)
	out += Check("npcClimaxed", OActor.GetTimesClimaxed(Npc) >= 1)
	OThread.Stop(0)
	Return out + "picked=" + picked + " playing=" + playing
EndFunction
