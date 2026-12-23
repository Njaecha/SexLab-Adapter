Scriptname SLAdapterCompatBF Hidden
{The Beeing Female part of SLAdapterCompat, which calls it only when Beeing Female's OStim plugin is installed.}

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
