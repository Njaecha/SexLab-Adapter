ScriptName OThread

string Function GetScene(int ThreadID) Global Native
Function NavigateTo(int ThreadID, string SceneID) Global Native
Function WarpTo(int ThreadID, string SceneID, bool UseFades = False) Global Native
Function StallClimax(int ThreadID) Global Native
Function PermitClimax(int ThreadID, bool PermitActors = false) Global Native
ObjectReference Function GetFurniture(int ThreadID) Global Native
Function Stop(int ThreadID) Global Native
