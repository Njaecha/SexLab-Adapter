#pragma once

namespace Actors
{
    struct Filter
    {
        RE::TESObjectREFR* center{ nullptr };
        float radius{ 5000.0f };
        std::int32_t gender{ -1 };
        std::vector<RE::Actor*> ignore;
        std::string raceKey;
        RE::TESFaction* faction{ nullptr };
        bool hasFaction{ true };
        std::uint32_t slotMask{ 0 };
        bool hasWornForm{ true };
    };

    bool CanAnimate(RE::Actor* a_actor);
    void BuildRaceKeys();
    std::string GetRaceKey(RE::TESRace* a_race);
    void AddRaceKey(RE::TESRace* a_race, std::string_view a_key);
    std::vector<RE::TESRace*> RacesForKey(std::string_view a_key);
    std::int32_t Gender(RE::Actor* a_actor);
    std::int32_t Sex(RE::Actor* a_actor);
    std::int32_t Validate(RE::Actor* a_actor);
    std::vector<RE::Actor*> Find(const Filter& a_filter);
}
