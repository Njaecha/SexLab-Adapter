Scriptname FUArousal Hidden
{OSL Aroused and SLO Aroused NG listen to both frameworks, so an adapted scene would change arousal twice. This stops
their listener for the adapted framework, but only while their listener for the real one is running. They start the
listeners again on every load, at their own pace, so the DLL calls this on every load and it checks a few times.
Each mod has its own functions: Papyrus can't run a function that uses a script that isn't installed.}

Function KeepOStim(Bool HasOSL, Bool HasSLO) Global
	Int pass = 0
	While pass < 4
		WaitForPass(pass)
		If HasOSL
			StopOSLSexLab()
		EndIf
		If HasSLO
			StopSLOSexLab()
		EndIf
		pass += 1
	EndWhile
EndFunction

Function KeepSexLab(Bool HasOSL, Bool HasSLO) Global
	Int pass = 0
	While pass < 4
		WaitForPass(pass)
		If HasOSL
			StopOSLOStim()
		EndIf
		If HasSLO
			StopSLOOStim()
		EndIf
		pass += 1
	EndWhile
EndFunction

Function WaitForPass(Int Pass) Global
	If Pass == 1
		Utility.Wait(5.0)
	ElseIf Pass == 2
		Utility.Wait(15.0)
	ElseIf Pass == 3
		Utility.Wait(60.0)
	EndIf
EndFunction

Function StopOSLSexLab() Global
	OSLAroused_Main osl = OSLAroused_Main.Get()
	If osl && osl.OStimAdapterLoaded && osl.SexLabAdapter
		osl.SexLabAdapter.UnregisterForAllModEvents()
		osl.SexLabAdapterLoaded = False
	EndIf
EndFunction

Function StopOSLOStim() Global
	OSLAroused_Main osl = OSLAroused_Main.Get()
	If osl && osl.SexLabAdapterLoaded && osl.OStimAdapter
		osl.OStimAdapter.UnregisterForAllModEvents()
		osl.OStimAdapterLoaded = False
	EndIf
EndFunction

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
