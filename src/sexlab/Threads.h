#pragma once

namespace Threads
{
    constexpr std::int32_t kSlots = 15;

    struct BuilderState
    {
        std::vector<RE::Actor*> actors;
        RE::Actor* victim{ nullptr };
        std::int32_t request{ 0 };
        bool allowBed{ true };
        std::string hooks;
    };

    bool Init();
    void Revert();
    std::int32_t Reserve(float a_timeout);
    void Release(std::int32_t a_tid);
    std::int32_t BuilderAddActor(std::int32_t a_tid, RE::Actor* a_actor, bool a_victim);
    void BuilderSetRequest(std::int32_t a_tid, std::int32_t a_request, bool a_onlyIfUnset);
    void BuilderAddHooks(std::int32_t a_tid, std::string_view a_hooks);
    void BuilderSetAllowBed(std::int32_t a_tid, bool a_allow);
    void BuilderReset(std::int32_t a_tid);
    BuilderState GetBuilder(std::int32_t a_tid);
    std::int32_t Start(const std::vector<RE::Actor*>& a_positions, const std::vector<RE::Actor*>& a_actors, RE::Actor* a_victim, std::string_view a_scene, bool a_allowBed, std::string_view a_hooks, std::int32_t a_request, std::int32_t a_reserved);
    std::int32_t FindByActor(RE::Actor* a_actor);
    bool IsBusy(std::int32_t a_tid);
    bool IsRunning(std::int32_t a_tid);
    bool HasStarted(std::int32_t a_tid);  // OStim's thread exists; a running player thread can still be waiting for it
    void Abandon(std::int32_t a_tid);     // ends a thread that OStim accepted but never started
    std::int32_t GetRequest(std::int32_t a_tid);
    std::int32_t GetOStimId(std::int32_t a_tid);
    std::vector<RE::Actor*> GetOStimActors(std::int32_t a_tid);
    // Reorders the positions of a running thread; false unless a_actors are exactly its actors.
    bool ReorderActors(std::int32_t a_tid, const std::vector<RE::Actor*>& a_actors);
    std::vector<RE::Actor*> GetActors(std::int32_t a_tid);
    RE::Actor* GetVictim(std::int32_t a_tid);
    std::vector<std::string> GetHooks(std::int32_t a_tid);
    bool HasPlayer(std::int32_t a_tid);
    bool IsPlayerInScene(std::int32_t a_except = -1);  // or waiting for OStim to start one
    bool IsAggressive(std::int32_t a_tid);
    bool HasContext(std::int32_t a_tid, std::string_view a_context);
    std::string GetScene(std::int32_t a_tid);
    std::vector<std::string> GetTags(std::int32_t a_tid);
    std::int32_t GetStage(std::int32_t a_tid);
    std::int32_t GetStageCount(std::int32_t a_tid);
    std::int32_t GetOrgasmCount(std::int32_t a_tid, RE::Actor* a_actor);
    void SetOrgasmCount(std::int32_t a_tid, RE::Actor* a_actor, std::int32_t a_count);
    std::int32_t GetAggressorOrgasms(std::int32_t a_tid, bool a_max);
    void SetAggressorOrgasms(std::int32_t a_tid, bool a_max, std::int32_t a_value);
    std::int32_t GetCumId(std::int32_t a_tid, std::int32_t a_position);
    std::int32_t GetSerial(std::int32_t a_tid);
    std::int32_t FindBySerial(std::int32_t a_serial);
    bool IsActorActive(RE::Actor* a_actor);
    RE::TESQuest* GetQuest(std::int32_t a_tid);
    std::int32_t IdOf(const RE::TESQuest* a_quest);
    void SetVar(std::int32_t a_tid, std::string_view a_key, std::string_view a_value);
    std::string GetVar(std::int32_t a_tid, std::string_view a_key);
    std::vector<std::int32_t> Interactions(std::int32_t a_tid, RE::Actor* a_actor);
    void BuilderSetVictim(std::int32_t a_tid, RE::Actor* a_actor);
    void RemoveHooks(std::int32_t a_tid, std::string_view a_hooks);
    std::string FurnitureType(RE::TESObjectREFR* a_ref);
    bool FurnitureIsA(RE::TESObjectREFR* a_ref, std::string_view a_type);
}
