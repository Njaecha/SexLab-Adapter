Scriptname FUScenarios Hidden

SexLabFramework Function API() Global
	Return SexLabUtil.GetAPI()
EndFunction

String Function Check(String Label, Bool Passed) Global
	If Passed
		Return Label + "=ok "
	EndIf
	Return Label + "=FAIL "
EndFunction

Function StopAndWait() Global
	API().ThreadSlots.StopAll()
	Utility.Wait(6.0)
EndFunction

String Function JailRape(Actor Guard) Global
	Actor player = Game.GetPlayer()
	sslAnimationSlots slots = Game.GetFormFromFile(0x0639DF, "SexLab.esm") as sslAnimationSlots
	String out = "JailRape: " + Check("animslots", slots != None)
	Actor[] positions = SexLabUtil.MakeActorArray(player, Guard, None, None, None)
	out += Check("positions", positions.Length == 2)
	sslBaseAnimation[] anims = slots.GetByTags(positions.Length, "Aggressive", "Cowgirl,RCowgirl,ReverseCowgirl", False)
	out += Check("anims", anims.Length > 0)
	Int tid = API().StartSex(positions, anims, player, None, False, "JailRapePC")
	out += Check("started", tid >= 0)
	If tid < 0
		Return out
	EndIf
	sslThreadController thread = API().ThreadSlots.GetController(tid)
	thread.DisableRedress(player)
	Utility.Wait(5.0)
	String active = thread.GetActiveScene()
	out += Check("victim", thread.GetVictim() == player)
	out += Check("aggressive", thread.IsAggressive)
	out += Check("noCowgirl", !thread.HasTag("Cowgirl"))
	out += Check("redressOff", !thread.IsRedressAllowed(player))
	out += "scene=" + active + " "
	StopAndWait()
	out += Check("stopped", !API().IsActorActive(player))
	Return out
EndFunction

String Function SleepRape(Actor Sleeper, Actor Partner) Global
	sslThreadModel model = API().NewThread()
	String out = "Sleep: " + Check("model", model != None)
	If !model
		Return out
	EndIf
	model.AddActor(Sleeper, True, None, True)
	model.AddActor(Partner, False)
	sslBaseAnimation[] anims = API().AnimSlots.GetByTags(2, "sleeping")
	out += Check("anims", anims.Length > 0)
	model.DisableLeadIn(True)
	model.SetAnimations(anims)
	model.CenterOnBed(False)
	model.SetHook("AQDT")
	API().TrackActor(Sleeper, "FUSleepTrack")
	sslThreadController thread = model.StartThread()
	out += Check("started", thread != None)
	If !thread
		Return out
	EndIf
	Utility.Wait(5.0)
	String active = thread.GetActiveScene()
	out += Check("sleepingScene", SexLabInterface.SceneHasTag(active, "sleeping"))
	out += Check("hookVictim", API().HookVictim(thread.tid as String) == Sleeper)
	out += Check("tracked", API().IsActorTracked(Sleeper))
	out += "scene=" + active + " "
	StopAndWait()
	API().UntrackActor(Sleeper, "FUSleepTrack")
	Return out
EndFunction

String Function Harassment(Actor Aggressor, Race CreatureRace) Global
	Actor player = Game.GetPlayer()
	String out = "SLHH: " + Check("raceKey", sslCreatureAnimationSlots.GetRaceKey(CreatureRace) != "")
	Actor found = API().FindAvailableActor(player, 5000.0, 0)
	out += Check("findMale", found != None && SexLabInterface.Gender(found) == 0)
	Actor[] positions = SexLabUtil.MakeActorArray(player, Aggressor, None, None, None)
	sslBaseAnimation[] anims = API().GetAnimationsByTags(2, "Aggressive", "", True)
	Int tid = API().StartSex(positions, anims, player, None, False, "More")
	out += Check("started", tid >= 0)
	If tid < 0
		Return out
	EndIf
	Utility.Wait(5.0)
	sslThreadController thread = API().HookController(tid as String)
	Actor[] hooked = API().HookActors(tid as String)
	out += Check("hookActors", hooked.Length == 2 && hooked[0] == player)
	String before = thread.GetActiveStage()
	thread.AdvanceStage()
	Utility.Wait(4.0)
	out += Check("advanced", thread.GetActiveStage() != before)
	StopAndWait()
	Return out
EndFunction

String Function DrunkRedux(Actor Partner) Global
	Actor player = Game.GetPlayer()
	String out = "SLDR: " + Check("idleBefore", API().GetPlayerController() == None)
	sslThreadController thread = API().QuickStart(player, Partner, None, None, None, None, "DrunkRedux", "")
	out += Check("started", thread != None)
	If !thread
		Return out
	EndIf
	Utility.Wait(5.0)
	out += Check("playerController", API().GetPlayerController() == thread)
	out += Check("locked", thread.IsLocked)
	out += Check("animName", thread.Animation && thread.Animation.Name != "")
	StopAndWait()
	out += Check("idleAfter", API().GetPlayerController() == None)
	Return out
EndFunction

String Function Solutions(Actor Follower) Global
	Actor player = Game.GetPlayer()
	sslThreadModel model = API().NewThread()
	String out = "SS3: " + Check("model", model != None)
	If !model
		Return out
	EndIf
	model.AddActor(player)
	model.AddActor(Follower)
	sslBaseAnimation[] anims = API().GetAnimationsByTags(2, "Oral", "", True)
	out += Check("anims", anims.Length > 0)
	model.SetAnimations(anims)
	model.SetHook("SS3Test")
	sslThreadController thread = model.StartThread()
	out += Check("started", thread != None)
	If !thread
		Return out
	EndIf
	Int tid = thread.tid
	Utility.Wait(5.0)
	out += Check("oral", thread.HasTag("Oral"))
	StopAndWait()
	sslThreadController after = API().GetController(tid)
	out += Check("controllerAfterEnd", after != None)
	out += Check("hasFollower", after && after.HasActor(Follower))
	out += Check("statsPartner", API().Stats.HasHadSexTogether(player, Follower))
	Return out
EndFunction

String Function BodySearch() Global
	String out = "BodySearch: "
	sslAnimationSlots slots = Game.GetFormFromFile(0x0639DF, "SexLab.esm") as sslAnimationSlots
	out += Check("unknownName", slots.GetByName("RohZima Guard Search") == None)
	String[] ids = SexLabInterface.SceneIds(2, "Vaginal", "", True, "", -1, -1, 0, 1)
	String name = SexLabInterface.SceneName(ids[0])
	sslBaseAnimation found = slots.GetByName(name)
	out += Check("knownName", found != None && found.Name == name)
	out += Check("knownScene", found && SexLabInterface.SceneName(found.GetSceneID()) == name)
	Return out
EndFunction

String Function Fixes(Actor FemaleNpc) Global
	String out = "Fixes: "
	String voice = sslVoiceSlots.SelectVoice(FemaleNpc)
	out += Check("voiceNotCreature", !SexLabInterface.StartsWithText(voice, "ocr"))
	String[] ids = SexLabInterface.SceneIds(2, "Vaginal", "", True, "", 1, 1, 0, 5)
	out += Check("nameNoDollar", StringUtil.GetNthChar(SexLabInterface.SceneName(ids[0]), 0) != "$")
	Return out
EndFunction

Function WaitForStage(sslThreadController Thread, Int AtLeast, Float Seconds) Global
	Float waited = 0.0
	While Thread.Stage < AtLeast && waited < Seconds
		Utility.Wait(0.5)
		waited += 0.5
	EndWhile
EndFunction

String Function Events(Actor Partner) Global
	Actor player = Game.GetPlayer()
	String out = "Events: " + Check("slsoDetected", Game.GetModByName("SLSO.esp") != 255)
	out += Check("separateOrgasms", API().Config.SeparateOrgasms)
	String[] kisses = SexLabInterface.SceneIds(2, "Kissing", "Vaginal,Anal,Oral,Handjob,Boobjob,Footjob,Fingering,Masturbation,Grinding,BreastSucking", True, "", -1, -1, 0, 5)
	String[] sexual = SexLabInterface.SceneIds(2, "Vaginal", "", True, "", 1, 1, 0, 5)
	out += Check("kissScene", kisses.Length > 0)
	out += Check("sexScene", sexual.Length > 0)
	If kisses.Length == 0 || sexual.Length == 0
		Return out
	EndIf
	sslBaseAnimation[] anims = new sslBaseAnimation[1]
	anims[0] = SexLabInterface.MakeSceneProxy(kisses[0], "", "", True)
	Int tid = API().StartSex(SexLabUtil.MakeActorArray(player, Partner, None, None, None), anims, None, None, False, "FULeadIn")
	out += Check("started", tid >= 0)
	If tid < 0
		Return out
	EndIf
	sslThreadController thread = API().ThreadSlots.GetController(tid)
	Int tries = 0
	While !thread.LeadIn && tries < 20
		Utility.Wait(0.5)
		tries += 1
	EndWhile
	out += Check("leadIn", thread.LeadIn)
	out += "scene=" + thread.GetActiveScene() + " "
	OThread.WarpTo(SexLabInterface.ThreadOStimId(tid), sexual[0])
	WaitForStage(thread, 2, 10.0)
	tries = 0
	While thread.LeadIn && tries < 20
		Utility.Wait(0.5)
		tries += 1
	EndWhile
	out += Check("leadInEnded", !thread.LeadIn)
	out += "now=" + thread.GetActiveScene() + " "
	API().ThreadSlots.StopAll()
	tries = 0
	While API().IsActorActive(player) && tries < 20
		Utility.Wait(0.5)
		tries += 1
	EndWhile
	out += Check("stopped", !API().IsActorActive(player))
	Return out
EndFunction
