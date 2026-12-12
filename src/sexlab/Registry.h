#pragma once

namespace Registry
{
    void Track(RE::TESForm* a_form, std::string_view a_callback, bool a_track);
    std::vector<std::string> Callbacks(RE::Actor* a_actor);
    bool IsTracked(RE::Actor* a_actor);
    void SetHook(RE::BGSRefAlias* a_alias, bool a_register);
    std::vector<RE::BGSRefAlias*> Hooks();

    void SetForcedSex(RE::Actor* a_actor, std::int32_t a_sex);
    std::int32_t GetForcedSex(RE::Actor* a_actor);
    void SetStripFlag(RE::TESForm* a_form, std::int32_t a_flag);
    std::int32_t GetStripFlag(RE::TESForm* a_form);
    void ClearStripFlags();
    void SetValue(RE::TESForm* a_form, std::string_view a_key, std::string_view a_value);
    std::string GetValue(RE::TESForm* a_form, std::string_view a_key);
    std::vector<std::string> GetKeys(RE::TESForm* a_form, std::string_view a_prefix);
    std::vector<RE::Actor*> FormsWithKey(std::string_view a_key);
    void ClearValues(RE::TESForm* a_form, std::string_view a_prefix);

    void Save(SKSE::SerializationInterface* a_intfc);
    void Load(SKSE::SerializationInterface* a_intfc, std::uint32_t a_type);
    void Revert();
}
