#pragma once

namespace Scenes
{
    struct Position
    {
        std::string sex;
        std::string raceKey;
        std::vector<std::string> tags;
    };

    struct Scene
    {
        std::string id;
        std::string name;
        std::string modpack;
        std::string furniture;
        std::string firstStage;  // empty for a first stage
        std::vector<Position> positions;
        std::vector<std::string> tags;
        std::vector<std::string> actions;
        std::vector<std::string> slTags;
        bool transition{ false };
        bool noRandom{ false };
        bool enabled{ true };
    };

    struct Filter
    {
        std::int32_t actorCount{ -1 };
        std::vector<std::string> required;
        std::vector<std::string> optional;
        std::vector<std::string> suppress;
        std::string raceKey;
        std::int32_t males{ -1 };
        std::int32_t females{ -1 };
        std::int32_t creatures{ -1 };
        bool devices{ false };    // a restraint was asked for
        bool aggression{ false };  // an aggressive scene was asked for, by tag or by naming a victim
    };

    void BuildAsync();
    bool Ready();
    std::optional<Scene> Get(std::string_view a_id);
    std::string FirstStage(std::string_view a_id);
    std::string FindByName(std::string_view a_name);
    std::vector<std::string> Query(const Filter& a_filter, std::size_t a_limit);
    std::size_t Count(const Filter& a_filter);
    std::vector<std::string> AllTags(std::int32_t a_actorCount, bool a_creatures, bool a_humans);
    void SetEnabled(std::string_view a_id, bool a_enabled);
    bool HasTag(const Scene& a_scene, std::string_view a_tag);
    std::string Lower(std::string_view a_str);
    std::size_t Total();
    std::string IdAt(std::size_t a_index);
    std::int32_t IndexOf(std::string_view a_id);
}
