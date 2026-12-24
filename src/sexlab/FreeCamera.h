#pragma once

// OStim runs the camera during the player's scenes, so mods' free camera calls are ignored then. What they asked for is
// remembered: OStim always leaves free camera off at the end, and a mod's next toggle must not turn it back on.
namespace FreeCamera
{
    void InstallHooks();  // PapyrusUtil's functions and the tfc command; safe to call again after a load
    bool IsOn();          // as mods should see it
    void Set(bool a_enable);
    void OnSceneStart();
    void OnSceneEnd(bool a_ran);  // false if OStim never started the scene
    void Clear();
}
