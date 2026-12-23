#pragma once

// Options a user sets in Data/SKSE/Plugins/SexLabAdapter/settings.json. A missing file or key keeps the default.
namespace Settings
{
    void Load();

    // Run scenes that OStim started on its own (its hotkeys, OStim mods) as SexLab threads too, so SexLab mods see
    // them. Off by default: every SexLab mod then reacts to every OStim scene.
    bool AdoptOStimScenes();
}
