Scriptname FUArousalOSL Hidden
{The OSL Aroused part of FUArousal, which calls it only when OSL Aroused is installed. Use no other mod's types here.}

Function StopOSLSexLab() Global
	OSLAroused_Main osl = OSLAroused_Main.Get()
	If osl && osl.OStimAdapterLoaded && osl.SexLabAdapter
		osl.SexLabAdapter.UnregisterForModEvent("HookAnimationStart")
		osl.SexLabAdapter.UnregisterForModEvent("HookAnimationEnd")
		osl.SexLabAdapter.UnregisterForModEvent("HookStageStart")
		osl.SexLabAdapter.UnregisterForModEvent("SexLabOrgasm")
		osl.SexLabAdapterLoaded = False
	EndIf
EndFunction

Function StopOSLOStim() Global
	OSLAroused_Main osl = OSLAroused_Main.Get()
	If osl && osl.SexLabAdapterLoaded && osl.OStimAdapter
		osl.OStimAdapter.UnregisterForModEvent("ostim_thread_start")
		osl.OStimAdapter.UnregisterForModEvent("ostim_thread_end")
		osl.OStimAdapter.UnregisterForModEvent("ostim_actor_orgasm")
		osl.OStimAdapterLoaded = False
	EndIf
EndFunction
