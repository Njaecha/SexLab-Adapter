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
    bool IsAggressionTag(std::string_view a_tag);
    std::string RaceKeyFor(std::string_view a_keyword);
    bool ActionHasTag(std::string_view a_action, std::string_view a_slTag);
}
