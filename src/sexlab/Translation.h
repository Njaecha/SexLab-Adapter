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
    bool IsBlacklisted(const std::vector<std::string>& a_sceneTags);
    std::string RaceKeyFor(std::string_view a_keyword);
    std::vector<std::string> AllRaceKeys();
    const std::vector<std::string>& NameHintsFor(std::string_view a_tag);
    std::optional<std::pair<std::int32_t, std::int32_t>> InteractionFor(std::string_view a_action);
    bool ActionHasTag(std::string_view a_action, std::string_view a_slTag);
}
