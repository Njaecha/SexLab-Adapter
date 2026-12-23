Scriptname FUArousalSLO Hidden
{The SLO Aroused NG part of FUArousal, which calls it only when SLO Aroused NG is installed. Use no other mod's types here.}

; SLO's periodic and line-of-sight updates also raise arousal for taking part in or seeing a scene.
Function StopSLOSexLab() Global
	slaMainScr sla = Game.GetFormFromFile(0x042D62, "SexLabAroused.esm") as slaMainScr
	If !sla || !sla.sexlabPlugin || !sla.ostimPlugin || !sla.ostimPlugin.IsInterfaceActive()
		Return
	EndIf
	sla.SetPluginUpdateEvents(sla.sexlabPlugin, False)
	sla.SetPluginLOSEvents(sla.sexlabPlugin, False)
	sla.sexlabPlugin.UnregisterForModEvent("SexLabOrgasm")
	sla.sexlabPlugin.UnregisterForModEvent("HookStageStart")
	sla.sexlabPlugin.UnregisterForModEvent("HookAnimationEnd")
EndFunction

Function StopSLOOStim() Global
	slaMainScr sla = Game.GetFormFromFile(0x042D62, "SexLabAroused.esm") as slaMainScr
	If !sla || !sla.sexlabPlugin || !sla.ostimPlugin || !sla.sexlabPlugin.IsInterfaceActive()
		Return
	EndIf
	sla.SetPluginUpdateEvents(sla.ostimPlugin, False)
	sla.SetPluginLOSEvents(sla.ostimPlugin, False)
	sla.ostimPlugin.UnregisterForModEvent("ostim_thread_start")
	sla.ostimPlugin.UnregisterForModEvent("ostim_thread_end")
	sla.ostimPlugin.UnregisterForModEvent("ostim_actor_orgasm")
EndFunction
