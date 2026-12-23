Scriptname FUArousal Hidden
{OSL Aroused and SLO Aroused NG listen to both frameworks, so an adapted scene would change arousal twice. This stops
their listener for the adapted framework, but only while their listener for the real one is running. They start the
listeners again on every load, at their own pace, so the DLL calls this on every load and it checks a few times.
Each mod has its own script (FUArousalOSL, FUArousalSLO), called only when it is installed: Skyrim rejects a whole
script that uses a missing type.}

Function KeepOStim(Bool HasOSL, Bool HasSLO) Global
	Int pass = 0
	While pass < 4
		WaitForPass(pass)
		If HasOSL
			FUArousalOSL.StopOSLSexLab()
		EndIf
		If HasSLO
			FUArousalSLO.StopSLOSexLab()
		EndIf
		pass += 1
	EndWhile
EndFunction

Function KeepSexLab(Bool HasOSL, Bool HasSLO) Global
	Int pass = 0
	While pass < 4
		WaitForPass(pass)
		If HasOSL
			FUArousalOSL.StopOSLOStim()
		EndIf
		If HasSLO
			FUArousalSLO.StopSLOOStim()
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
