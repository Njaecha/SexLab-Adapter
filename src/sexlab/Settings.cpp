#include "sexlab/Settings.h"

#include <nlohmann/json.hpp>

namespace Settings
{
    namespace
    {
        constexpr auto kPath = "Data\\SKSE\\Plugins\\SexLabAdapter\\settings.json";

        bool adoptOStimScenes{ false };
    }

    void Load()
    {
        std::ifstream file{ kPath };
        if (!file) {
            logger::info("Settings: {} not found, using defaults", kPath);
            return;
        }
        try {
            const auto root = nlohmann::json::parse(file);
            adoptOStimScenes = root.value("adoptOStimScenes", adoptOStimScenes);
        } catch (const std::exception& e) {
            logger::error("Settings: failed to parse {}: {}", kPath, e.what());
            return;
        }
        logger::info("Settings: adoptOStimScenes={}", adoptOStimScenes);
    }

    bool AdoptOStimScenes()
    {
        return adoptOStimScenes;
    }
}
