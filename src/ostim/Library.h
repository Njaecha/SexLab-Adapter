#pragma once

#include "ostim/Reverse.h"

namespace Library
{
    struct Scene
    {
        std::string id;
        std::string registry;
        std::string name;
        std::int32_t stage = 1;
        std::int32_t stageCount = 1;
        std::vector<std::int32_t> genders;
        std::vector<std::size_t> slOrder;
        std::vector<std::int32_t> sexMasks;
        std::string stageID;
        std::vector<std::string> tags;
        std::vector<std::vector<std::string>> actorTags;
        std::vector<Reverse::DerivedAction> actions;
        std::vector<std::string> raceIDs;
        bool bed = false;
    };

    using IntMatrix = std::vector<std::vector<std::int32_t>>;
    using TagMatrix = std::vector<std::vector<std::string>>;

    struct ActionFilter
    {
        std::vector<std::string> types;
        IntMatrix actors, targets, performers, matesAny, matesAll, participantsAny, participantsAll;
    };

    struct Superload
    {
        std::string furniture;
        std::vector<std::string> anySceneTag, allSceneTags, sceneTagWhitelist, sceneTagBlacklist;
        TagMatrix anyActorTagForAny, anyActorTagForAll, allActorTagsForAny, allActorTagsForAll;
        TagMatrix actorTagWhitelistForAny, actorTagWhitelistForAll, actorTagBlacklistForAny, actorTagBlacklistForAll;
        ActionFilter anyAction, allActions, actionWhitelist, actionBlacklist;
    };

    struct ActionQuery
    {
        std::vector<std::int32_t> actors, targets, performers, matesAny, matesAll, participantsAny, participantsAll;
        std::vector<std::string> types, anyTag, allTags, tagWhitelist, tagBlacklist;
    };

    void Begin();
    void Add(Scene a_scene);
    std::size_t Count();
    std::size_t AnimationCount();
    const Scene* Find(std::string_view a_id);
    std::vector<std::string> AllIDs();
    std::int32_t StageNumber(std::string_view a_registry, std::string_view a_stageID);

    std::vector<std::string> Tags(std::string_view a_csv);
    TagMatrix TagMatrixOf(std::string_view a_text);
    IntMatrix IntMatrixOf(std::string_view a_text);
    std::vector<std::int32_t> Ints(std::string_view a_csv);

    bool Fits(const Scene& a_scene, const std::vector<RE::Actor*>& a_actors);
    std::string Random(const std::vector<RE::Actor*>& a_actors, const Superload& a_filter);
    std::vector<std::string> InRange(std::string_view a_id, const std::vector<RE::Actor*>& a_actors, std::int32_t a_distance);
    std::vector<std::int32_t> FindActions(const Scene& a_scene, const ActionQuery& a_query);
    bool ActionHasTag(const Reverse::DerivedAction& a_action, std::string_view a_tag);
    std::vector<std::string> Requirements(const Scene& a_scene, std::int32_t a_position);
}
