#pragma once

namespace Reverse
{
    struct DerivedAction
    {
        std::string id;
        std::int32_t actor;
        std::int32_t target;
    };

    void Load();
    std::string Lower(std::string_view a_str);
    std::vector<std::string> Split(std::string_view a_text, char a_separator);
    bool HasSchlong(RE::Actor* a_actor);
    std::vector<std::string> SceneTags(const std::vector<std::string>& a_slTags);
    std::vector<DerivedAction> Actions(const std::vector<std::string>& a_slTags, const std::vector<bool>& a_males);
    std::vector<DerivedAction> Actions(const std::vector<std::string>& a_slTags, const std::vector<RE::Actor*>& a_actors);
    std::vector<std::string> ActionTags(std::string_view a_action);
    std::vector<std::size_t> OStimOrder(const std::vector<bool>& a_males);
    std::vector<DerivedAction> ActionsFromInteractions(const std::vector<std::uint32_t>& a_masks, const std::vector<bool>& a_schlongs);
    void Reorder(std::vector<DerivedAction>& a_actions, const std::vector<std::size_t>& a_order);
}
