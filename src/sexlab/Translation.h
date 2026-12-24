#pragma once

#include "sexlab/Requests.h"

namespace OStim
{
    class Node;
}

namespace Translation
{
    struct Query
    {
        std::string anySceneTag;
        std::string allSceneTags;
        std::string sceneTagBlacklist;
        std::string anyActionType;
        std::string allActionTypes;
        std::string actionBlacklistTypes;

        bool operator==(const Query&) const = default;
    };

    void Load();
    std::vector<Query> BuildQueries(const Requests::Request& a_request, bool a_hasVictim);
    std::vector<std::string> SLTags(OStim::Node* a_node);
    std::vector<std::string> SLTagsFromIds(const std::vector<std::string>& a_actions, const std::vector<std::string>& a_sceneTags, const std::vector<std::string>& a_actorTags);
    bool IsAggressionTag(std::string_view a_tag);
    bool IsSexual(const std::vector<std::string>& a_slTags);
    // a_devices: a restraint was asked for, so sexlabobject doesn't hide the scenes that need one worn.
    bool IsBlacklisted(const std::vector<std::string>& a_sceneTags, bool a_devices = false);
    // Needs a device worn (the Devious Devices pack). Scenes that bring the restraint as a prop don't count.
    bool IsDeviceScene(const std::vector<std::string>& a_sceneTags);
    bool AsksForDevice(const std::vector<std::string>& a_requestTags);
    bool WantsAggression(const Requests::Request& a_request, bool a_hasVictim);
    std::string RaceKeyFor(std::string_view a_keyword);
    std::vector<std::string> AllRaceKeys();
    const std::vector<std::string>& NameHintsFor(std::string_view a_tag);
    std::optional<std::pair<std::int32_t, std::int32_t>> InteractionFor(std::string_view a_action);
    bool ActionHasTag(std::string_view a_action, std::string_view a_slTag);
}
