#pragma once

#include "ostim/Graph.h"

#include "PluginInterface/InterfaceMap.h"
#include "PluginInterface/Threading/ThreadInterface.h"

namespace Adapter
{
    class ThreadActorImpl : public OStim::ThreadActor
    {
    public:
        explicit ThreadActorImpl(RE::Actor* a_actor) : actor{ a_actor } {}

        void* getGameActor() override { return actor; }
        void undress() override;
        void undressPartial(uint32_t a_slotmask) override;
        void removeWeapons() override;
        void redress() override;
        void redressPartial(uint32_t a_slotmask) override;
        void addWeapons() override;

        RE::Actor* Actor() const { return actor; }

        float excitementMultiplier = 1.0f;
        bool stalled = false;
        bool muted = false;
        std::int32_t timesClimaxed = 0;
        std::vector<std::string> metadata;
        std::unordered_map<std::string, float> metaFloats;
        std::unordered_map<std::string, std::string> metaStrings;

    private:
        RE::Actor* actor;
    };

    class ThreadImpl : public OStim::Thread
    {
    public:
        ThreadImpl(std::int32_t a_id, std::int32_t a_slTid) : id{ a_id }, slTid{ a_slTid } {}

        int32_t getThreadID() override { return id; }
        bool isPlayerThread() override { return id == 0; }
        uint32_t getActorCount() override { return static_cast<uint32_t>(actors.size()); }
        OStim::ThreadActor* getActor(uint32_t a_position) override { return a_position < actors.size() ? actors[a_position].get() : nullptr; }
        void forEachThreadActor(OStim::ThreadActorVisitor* a_visitor) override;
        OStim::Node* getCurrentNode() override { return node; }
        OStim::FurnitureType* getFurnitureType() override;
        void* getFurnitureObject() override { return furniture; }

        std::int32_t id;
        std::int32_t slTid;
        std::vector<std::unique_ptr<ThreadActorImpl>> actors;
        std::vector<std::unique_ptr<NodeImpl>> nodes;
        NodeImpl* node = nullptr;
        RE::TESObjectREFR* furniture = nullptr;
        std::vector<RE::Actor*> victims;
        std::vector<std::string> metadata;
        std::unordered_map<std::string, float> metaFloats;
        std::unordered_map<std::string, std::string> metaStrings;
        bool climaxStalled = false;
        RE::Actor* lastClimax = nullptr;
        std::chrono::steady_clock::time_point started = std::chrono::steady_clock::now();
    };

    struct SLState
    {
        std::int32_t tid = -1;
        std::string type;
        std::vector<RE::Actor*> positions;
        std::string registry;
        std::int32_t stage = 0;
        std::string stageID;
        std::vector<std::uint32_t> interactions;
        std::vector<std::string> tags;
        std::vector<RE::Actor*> victims;
        RE::TESObjectREFR* furniture = nullptr;
    };

    OStim::InterfaceMap* GetInterfaceMap();

    void OnSLEvent(SLState a_state);
    void OnSLClimax(std::int32_t a_tid, RE::Actor* a_actor);
    void OnStartBound(std::int32_t a_ostimID, std::int32_t a_tid);
    void Reset();

    ThreadImpl* FindThread(std::int32_t a_id);
    std::int32_t FindThreadOf(RE::Actor* a_actor);
    std::vector<std::int32_t> ThreadIDs();
    bool IsRunning(std::int32_t a_id);
    std::int32_t StartThread(const std::vector<RE::Actor*>& a_actors, const std::vector<RE::Actor*>& a_dominants, bool a_allowFurniture,
        RE::TESObjectREFR* a_furniture, std::string_view a_startingNode, std::vector<std::string> a_metadata);
    void StopThread(std::int32_t a_id);

    inline constexpr std::uint32_t kFullUndressMask = ~((1u << 1) | (1u << 11) | (1u << 13) | (1u << 20) | (1u << 21));
    std::uint32_t GetUndressMask();
    void SetUndressMask(std::uint32_t a_mask);

    std::recursive_mutex& Lock();
    ThreadActorImpl* FindThreadActor(RE::Actor* a_actor);
    std::string RegistryOf(std::string_view a_sceneID);
    std::int32_t StageOf(std::string_view a_sceneID);
    void UndressActor(RE::Actor* a_actor, std::uint32_t a_mask);
    void RedressActor(RE::Actor* a_actor, std::uint32_t a_mask);
    void RemoveActorWeapons(RE::Actor* a_actor);
    void AddActorWeapons(RE::Actor* a_actor);
}
