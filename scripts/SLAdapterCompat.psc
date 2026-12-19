Scriptname SLAdapterCompat Hidden
{Pregnancy mods that listen to both frameworks would count each climax of an adapted scene twice. They keep their OStim
side; their SexLab side is stopped here.}

Function OnSceneStart(Int ThreadID) Global
	If Game.IsPluginInstalled("BeeingFemale.esm") && Game.IsPluginInstalled("BeeingFemaleSE_Opt.esp")
		StopBeeingFemale()
	EndIf
	If SexLabInterface.ThreadHasPlayer(ThreadID) && Game.IsPluginInstalled("Fertility Mode.esm")
		PauseFertilityMode()
	EndIf
EndFunction

; Also runs after a load, in case the game was saved during a scene.
Function ResumeListeners() Global
	Actor player = Game.GetPlayer()
	String paused = SexLabInterface.GetFormValue(player, "compat.paused")
	If paused == "fixes"
		Faction listens = Game.GetFormFromFile(0x86C, "Fertility Mode 3 Fixes and Updates.esp") as Faction
		If listens
			player.SetFactionRank(listens, 0)
		EndIf
	ElseIf paused == "reloaded"
		Alias handler = ReloadedHandler()
		If handler
			handler.RegisterForModEvent("OrgasmStart", "OnSexLabOrgasm")
			handler.RegisterForModEvent("SexLabOrgasmSeparate", "OnSexLabOrgasmSeparate")
		EndIf
	EndIf
	If paused != ""
		SexLabInterface.SetFormValue(player, "compat.paused", "")
	EndIf
EndFunction

; Beeing Female's OStim side covers every scene. It registers its SexLab side again on each load.
Function StopBeeingFemale() Global
	BFA_Ostim ostimSide = Game.GetFormFromFile(0xD6E, "BeeingFemaleSE_Opt.esp") as BFA_Ostim
	Form sexlabSide = Game.GetFormFromFile(0x05FC99, "BeeingFemale.esm")
	If ostimSide && ostimSide.IsOstimActive() && sexlabSide
		sexlabSide.UnregisterForModEvent("OrgasmStart")
		sexlabSide.UnregisterForModEvent("HookOrgasmStart")
		sexlabSide.UnregisterForModEvent("SexLabOrgasmSeparate")
	EndIf
EndFunction

; OStim itself reports insemination (FertilityModeAddSperm), but only for the player's scene, so the SexLab side of
; Fertility Mode Reloaded and of Fertility Mode 3 Fixes and Updates is paused for that scene and kept for NPC scenes.
; Fertility Mode without the Fixes can't receive OStim's event and needs its SexLab side.
Function PauseFertilityMode() Global
	Actor player = Game.GetPlayer()
	If SexLabInterface.GetFormValue(player, "compat.paused") != ""
		Return
	EndIf
	If Game.IsPluginInstalled("Fertility Mode 3 Fixes and Updates.esp")
		; its listener is an ability that runs while the player is in this faction
		Faction listens = Game.GetFormFromFile(0x86C, "Fertility Mode 3 Fixes and Updates.esp") as Faction
		If listens && player.IsInFaction(listens)
			SexLabInterface.SetFormValue(player, "compat.paused", "fixes")
			player.RemoveFromFaction(listens)
		EndIf
		Return
	EndIf
	Alias handler = ReloadedHandler()
	If handler
		SexLabInterface.SetFormValue(player, "compat.paused", "reloaded")
		handler.UnregisterForModEvent("OrgasmStart")
		handler.UnregisterForModEvent("SexLabOrgasmSeparate")
	EndIf
EndFunction

; Reloaded uses the same plugin name, quest and alias as the original; only it has alias 6 (Po3ActorDiscovery).
Alias Function ReloadedHandler() Global
	Quest handlerQuest = Game.GetFormFromFile(0xD62, "Fertility Mode.esm") as Quest
	If handlerQuest && handlerQuest.GetAlias(6)
		Return handlerQuest.GetAlias(1)
	EndIf
	Return None
EndFunction
