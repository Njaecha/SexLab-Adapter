#include "ostim/PapyrusAPI.h"

#include "ostim/Reverse.h"
#include "ostim/Threads.h"

namespace PapyrusAPI
{
    namespace
    {
        using Tag = RE::StaticFunctionTag*;
        using Adapter::Lock;

        std::string Key(const RE::BSFixedString& a_str) { return Reverse::Lower(a_str.c_str()); }

        std::vector<std::string> SplitCSV(std::string_view a_csv)
        {
            std::vector<std::string> out;
            while (!a_csv.empty()) {
                const auto comma = a_csv.find(',');
                auto item = a_csv.substr(0, comma);
                while (!item.empty() && item.front() == ' ') {
                    item.remove_prefix(1);
                }
                while (!item.empty() && item.back() == ' ') {
                    item.remove_suffix(1);
                }
                if (!item.empty()) {
                    out.push_back(Reverse::Lower(item));
                }
                a_csv = comma == std::string_view::npos ? std::string_view{} : a_csv.substr(comma + 1);
            }
            return out;
        }

        void AddUnique(std::vector<std::string>& a_list, std::string a_value)
        {
            if (!a_value.empty() && std::ranges::find(a_list, a_value) == a_list.end()) {
                a_list.push_back(std::move(a_value));
            }
        }

        std::vector<RE::Actor*> NonNull(const std::vector<RE::Actor*>& a_actors)
        {
            std::vector<RE::Actor*> out;
            for (auto* actor : a_actors) {
                if (actor) {
                    out.push_back(actor);
                }
            }
            return out;
        }

        bool HasSchlongImpl(RE::Actor* a_actor) { return Reverse::HasSchlong(a_actor); }

        // OThread

        std::int32_t QuickStart(Tag, std::vector<RE::Actor*> a_actors, RE::BSFixedString a_scene, RE::TESObjectREFR* a_furniture)
        {
            return Adapter::StartThread(NonNull(a_actors), {}, true, a_furniture, a_scene.c_str(), {});
        }

        bool IsRunning(Tag, std::int32_t a_id) { return Adapter::IsRunning(a_id); }
        void Stop(Tag, std::int32_t a_id) { Adapter::StopThread(a_id); }
        std::int32_t GetThreadCount(Tag) { return static_cast<std::int32_t>(Adapter::ThreadIDs().size()); }
        std::vector<std::int32_t> GetAllThreadIDs(Tag) { return Adapter::ThreadIDs(); }

        template <class F, class R>
        R WithThread(std::int32_t a_id, R a_default, F a_work)
        {
            std::lock_guard guard{ Lock() };
            auto* thread = Adapter::FindThread(a_id);
            return thread ? a_work(*thread) : a_default;
        }

        template <class F, class R>
        R WithActor(RE::Actor* a_actor, R a_default, F a_work)
        {
            std::lock_guard guard{ Lock() };
            auto* actor = a_actor ? Adapter::FindThreadActor(a_actor) : nullptr;
            return actor ? a_work(*actor) : a_default;
        }

        RE::BSFixedString GetScene(Tag, std::int32_t a_id)
        {
            return WithThread(a_id, RE::BSFixedString{}, [](Adapter::ThreadImpl& t) { return RE::BSFixedString{ t.node ? t.node->Id() : "" }; });
        }

        std::int32_t GetSpeed(Tag, std::int32_t) { return 0; }

        std::vector<RE::Actor*> GetActors(Tag, std::int32_t a_id)
        {
            return WithThread(a_id, std::vector<RE::Actor*>{}, [](Adapter::ThreadImpl& t) {
                std::vector<RE::Actor*> out;
                for (auto& actor : t.actors) {
                    out.push_back(actor->Actor());
                }
                return out;
            });
        }

        RE::Actor* GetActor(Tag, std::int32_t a_id, std::int32_t a_index)
        {
            return WithThread(a_id, static_cast<RE::Actor*>(nullptr), [a_index](Adapter::ThreadImpl& t) {
                return a_index >= 0 && a_index < static_cast<std::int32_t>(t.actors.size()) ? t.actors[a_index]->Actor() : nullptr;
            });
        }

        std::int32_t GetActorPosition(Tag, std::int32_t a_id, RE::Actor* a_actor)
        {
            return WithThread(a_id, -1, [a_actor](Adapter::ThreadImpl& t) {
                for (std::size_t i = 0; i < t.actors.size(); ++i) {
                    if (t.actors[i]->Actor() == a_actor) {
                        return static_cast<std::int32_t>(i);
                    }
                }
                return -1;
            });
        }

        bool ThreadIsClimaxStalled(Tag, std::int32_t a_id)
        {
            return WithThread(a_id, false, [](Adapter::ThreadImpl& t) { return t.climaxStalled; });
        }

        RE::TESObjectREFR* GetFurniture(Tag, std::int32_t a_id)
        {
            return WithThread(a_id, static_cast<RE::TESObjectREFR*>(nullptr), [](Adapter::ThreadImpl& t) { return t.furniture; });
        }

        RE::BSFixedString GetFurnitureType(Tag, std::int32_t a_id)
        {
            return WithThread(a_id, RE::BSFixedString{}, [](Adapter::ThreadImpl& t) { return RE::BSFixedString{ t.furniture ? "bed" : "" }; });
        }

        bool ThreadHasMetadata(Tag, std::int32_t a_id, RE::BSFixedString a_meta)
        {
            const auto key = Key(a_meta);
            return WithThread(a_id, false, [&](Adapter::ThreadImpl& t) { return std::ranges::find(t.metadata, key) != t.metadata.end(); });
        }

        void ThreadAddMetadata(Tag, std::int32_t a_id, RE::BSFixedString a_meta)
        {
            const auto key = Key(a_meta);
            WithThread(a_id, 0, [&](Adapter::ThreadImpl& t) { AddUnique(t.metadata, key); return 0; });
        }

        std::vector<RE::BSFixedString> ThreadGetMetadata(Tag, std::int32_t a_id)
        {
            return WithThread(a_id, std::vector<RE::BSFixedString>{}, [](Adapter::ThreadImpl& t) {
                return std::vector<RE::BSFixedString>(t.metadata.begin(), t.metadata.end());
            });
        }

        bool ThreadHasMetaFloat(Tag, std::int32_t a_id, RE::BSFixedString a_meta)
        {
            const auto key = Key(a_meta);
            return WithThread(a_id, false, [&](Adapter::ThreadImpl& t) { return t.metaFloats.contains(key); });
        }

        float ThreadGetMetaFloat(Tag, std::int32_t a_id, RE::BSFixedString a_meta)
        {
            const auto key = Key(a_meta);
            return WithThread(a_id, 0.0f, [&](Adapter::ThreadImpl& t) {
                auto it = t.metaFloats.find(key);
                return it != t.metaFloats.end() ? it->second : 0.0f;
            });
        }

        void ThreadSetMetaFloat(Tag, std::int32_t a_id, RE::BSFixedString a_meta, float a_value)
        {
            const auto key = Key(a_meta);
            WithThread(a_id, 0, [&](Adapter::ThreadImpl& t) { t.metaFloats[key] = a_value; return 0; });
        }

        bool ThreadHasMetaString(Tag, std::int32_t a_id, RE::BSFixedString a_meta)
        {
            const auto key = Key(a_meta);
            return WithThread(a_id, false, [&](Adapter::ThreadImpl& t) { return t.metaStrings.contains(key); });
        }

        RE::BSFixedString ThreadGetMetaString(Tag, std::int32_t a_id, RE::BSFixedString a_meta)
        {
            const auto key = Key(a_meta);
            return WithThread(a_id, RE::BSFixedString{}, [&](Adapter::ThreadImpl& t) {
                auto it = t.metaStrings.find(key);
                return RE::BSFixedString{ it != t.metaStrings.end() ? it->second : "" };
            });
        }

        void ThreadSetMetaString(Tag, std::int32_t a_id, RE::BSFixedString a_meta, RE::BSFixedString a_value)
        {
            const auto key = Key(a_meta);
            std::string value = a_value.c_str();
            WithThread(a_id, 0, [&](Adapter::ThreadImpl& t) { t.metaStrings[key] = value; return 0; });
        }

        // OThreadBuilder

        struct Builder
        {
            std::vector<RE::Actor*> actors;
            std::vector<RE::Actor*> dominants;
            RE::TESObjectREFR* furniture = nullptr;
            bool allowFurniture = true;
            std::string scene;
            std::vector<std::string> metadata;
        };

        std::mutex builderLock;
        std::unordered_map<std::int32_t, Builder> builders;
        std::int32_t nextBuilder = 1;

        template <class F>
        void WithBuilder(std::int32_t a_id, F a_work)
        {
            std::lock_guard guard{ builderLock };
            if (auto it = builders.find(a_id); it != builders.end()) {
                a_work(it->second);
            }
        }

        std::int32_t Create(Tag, std::vector<RE::Actor*> a_actors)
        {
            std::lock_guard guard{ builderLock };
            const auto id = nextBuilder++;
            builders[id].actors = NonNull(a_actors);
            return id;
        }

        void SetDominantActors(Tag, std::int32_t a_id, std::vector<RE::Actor*> a_actors)
        {
            WithBuilder(a_id, [&](Builder& b) { b.dominants = NonNull(a_actors); });
        }

        void SetFurniture(Tag, std::int32_t a_id, RE::TESObjectREFR* a_furniture)
        {
            WithBuilder(a_id, [&](Builder& b) { b.furniture = a_furniture; });
        }

        void SetStartingAnimation(Tag, std::int32_t a_id, RE::BSFixedString a_scene)
        {
            WithBuilder(a_id, [&](Builder& b) { b.scene = a_scene.c_str(); });
        }

        void AddStartingAnimation(Tag, std::int32_t a_id, RE::BSFixedString a_scene, float, bool)
        {
            WithBuilder(a_id, [&](Builder& b) {
                if (b.scene.empty()) {
                    b.scene = a_scene.c_str();
                }
            });
        }

        void NoFurniture(Tag, std::int32_t a_id)
        {
            WithBuilder(a_id, [](Builder& b) { b.allowFurniture = false; });
        }

        void SetMetadata(Tag, std::int32_t a_id, std::vector<RE::BSFixedString> a_meta)
        {
            WithBuilder(a_id, [&](Builder& b) {
                b.metadata.clear();
                for (auto& meta : a_meta) {
                    AddUnique(b.metadata, Key(meta));
                }
            });
        }

        void SetMetadataCSV(Tag, std::int32_t a_id, RE::BSFixedString a_meta)
        {
            WithBuilder(a_id, [&](Builder& b) {
                b.metadata.clear();
                for (auto& meta : SplitCSV(a_meta.c_str())) {
                    AddUnique(b.metadata, std::move(meta));
                }
            });
        }

        std::int32_t Start(Tag, std::int32_t a_id)
        {
            Builder builder;
            {
                std::lock_guard guard{ builderLock };
                auto it = builders.find(a_id);
                if (it == builders.end()) {
                    return -1;
                }
                builder = std::move(it->second);
                builders.erase(it);
            }
            return Adapter::StartThread(builder.actors, builder.dominants, builder.allowFurniture, builder.furniture, builder.scene, std::move(builder.metadata));
        }

        void Cancel(Tag, std::int32_t a_id)
        {
            std::lock_guard guard{ builderLock };
            builders.erase(a_id);
        }

        // OActor

        float GetExcitementMultiplier(Tag, RE::Actor* a_actor)
        {
            return WithActor(a_actor, 1.0f, [](Adapter::ThreadActorImpl& a) { return a.excitementMultiplier; });
        }

        void SetExcitementMultiplier(Tag, RE::Actor* a_actor, float a_value)
        {
            WithActor(a_actor, 0, [&](Adapter::ThreadActorImpl& a) { a.excitementMultiplier = a_value; return 0; });
        }

        bool ActorIsClimaxStalled(Tag, RE::Actor* a_actor, bool a_checkThread)
        {
            if (WithActor(a_actor, false, [](Adapter::ThreadActorImpl& a) { return a.stalled; })) {
                return true;
            }
            if (!a_checkThread || !a_actor) {
                return false;
            }
            return WithThread(Adapter::FindThreadOf(a_actor), false, [](Adapter::ThreadImpl& t) { return t.climaxStalled; });
        }

        std::int32_t GetTimesClimaxed(Tag, RE::Actor* a_actor)
        {
            return WithActor(a_actor, 0, [](Adapter::ThreadActorImpl& a) { return a.timesClimaxed; });
        }

        bool IsMuted(Tag, RE::Actor* a_actor)
        {
            return WithActor(a_actor, false, [](Adapter::ThreadActorImpl& a) { return a.muted; });
        }

        void Undress(Tag, RE::Actor* a_actor) { Adapter::UndressActor(a_actor, Adapter::GetUndressMask()); }
        void Redress(Tag, RE::Actor* a_actor) { Adapter::RedressActor(a_actor, 0xFFFFFFFF); }
        void UndressPartial(Tag, RE::Actor* a_actor, std::int32_t a_mask) { Adapter::UndressActor(a_actor, static_cast<std::uint32_t>(a_mask)); }
        void RedressPartial(Tag, RE::Actor* a_actor, std::int32_t a_mask) { Adapter::RedressActor(a_actor, static_cast<std::uint32_t>(a_mask)); }
        void RemoveWeapons(Tag, RE::Actor* a_actor) { Adapter::RemoveActorWeapons(a_actor); }
        void AddWeapons(Tag, RE::Actor* a_actor) { Adapter::AddActorWeapons(a_actor); }

        bool ActorHasMetadata(Tag, RE::Actor* a_actor, RE::BSFixedString a_meta)
        {
            const auto key = Key(a_meta);
            return WithActor(a_actor, false, [&](Adapter::ThreadActorImpl& a) { return std::ranges::find(a.metadata, key) != a.metadata.end(); });
        }

        void ActorAddMetadata(Tag, RE::Actor* a_actor, RE::BSFixedString a_meta)
        {
            const auto key = Key(a_meta);
            WithActor(a_actor, 0, [&](Adapter::ThreadActorImpl& a) { AddUnique(a.metadata, key); return 0; });
        }

        std::vector<RE::BSFixedString> ActorGetMetadata(Tag, RE::Actor* a_actor)
        {
            return WithActor(a_actor, std::vector<RE::BSFixedString>{}, [](Adapter::ThreadActorImpl& a) {
                return std::vector<RE::BSFixedString>(a.metadata.begin(), a.metadata.end());
            });
        }

        bool ActorHasMetaFloat(Tag, RE::Actor* a_actor, RE::BSFixedString a_meta)
        {
            const auto key = Key(a_meta);
            return WithActor(a_actor, false, [&](Adapter::ThreadActorImpl& a) { return a.metaFloats.contains(key); });
        }

        float ActorGetMetaFloat(Tag, RE::Actor* a_actor, RE::BSFixedString a_meta)
        {
            const auto key = Key(a_meta);
            return WithActor(a_actor, 0.0f, [&](Adapter::ThreadActorImpl& a) {
                auto it = a.metaFloats.find(key);
                return it != a.metaFloats.end() ? it->second : 0.0f;
            });
        }

        void ActorSetMetaFloat(Tag, RE::Actor* a_actor, RE::BSFixedString a_meta, float a_value)
        {
            const auto key = Key(a_meta);
            WithActor(a_actor, 0, [&](Adapter::ThreadActorImpl& a) { a.metaFloats[key] = a_value; return 0; });
        }

        bool ActorHasMetaString(Tag, RE::Actor* a_actor, RE::BSFixedString a_meta)
        {
            const auto key = Key(a_meta);
            return WithActor(a_actor, false, [&](Adapter::ThreadActorImpl& a) { return a.metaStrings.contains(key); });
        }

        RE::BSFixedString ActorGetMetaString(Tag, RE::Actor* a_actor, RE::BSFixedString a_meta)
        {
            const auto key = Key(a_meta);
            return WithActor(a_actor, RE::BSFixedString{}, [&](Adapter::ThreadActorImpl& a) {
                auto it = a.metaStrings.find(key);
                return RE::BSFixedString{ it != a.metaStrings.end() ? it->second : "" };
            });
        }

        void ActorSetMetaString(Tag, RE::Actor* a_actor, RE::BSFixedString a_meta, RE::BSFixedString a_value)
        {
            const auto key = Key(a_meta);
            std::string value = a_value.c_str();
            WithActor(a_actor, 0, [&](Adapter::ThreadActorImpl& a) { a.metaStrings[key] = value; return 0; });
        }

        bool IsInOStim(Tag, RE::Actor* a_actor) { return a_actor && Adapter::FindThreadOf(a_actor) >= 0; }
        std::int32_t GetThreadID(Tag, RE::Actor* a_actor) { return a_actor ? Adapter::FindThreadOf(a_actor) : -1; }

        // OActorUtil

        bool HasSchlong(Tag, RE::Actor* a_actor) { return HasSchlongImpl(a_actor); }

        bool FulfillsCondition(Tag, RE::Actor* a_actor, RE::BGSPerk* a_condition)
        {
            return a_actor && a_condition && a_condition->perkConditions.IsTrue(a_actor, a_actor);
        }

        bool FulfillsAnyCondition(Tag, RE::Actor* a_actor, std::vector<RE::BGSPerk*> a_conditions)
        {
            if (!a_actor) {
                return false;
            }
            return std::ranges::any_of(a_conditions, [&](RE::BGSPerk* c) { return c && c->perkConditions.IsTrue(a_actor, a_actor); });
        }

        bool FulfillsAllConditions(Tag, RE::Actor* a_actor, std::vector<RE::BGSPerk*> a_conditions)
        {
            if (!a_actor) {
                return false;
            }
            return std::ranges::all_of(a_conditions, [&](RE::BGSPerk* c) { return !c || c->perkConditions.IsTrue(a_actor, a_actor); });
        }

        std::vector<RE::Actor*> EmptyArray(Tag) { return {}; }

        std::vector<RE::Actor*> CreateArray(Tag, std::int32_t a_size, RE::Actor* a_filler)
        {
            return a_size > 0 ? std::vector<RE::Actor*>(static_cast<std::size_t>(a_size), a_filler) : std::vector<RE::Actor*>{};
        }

        std::vector<RE::Actor*> ToArray(Tag, RE::Actor* a1, RE::Actor* a2, RE::Actor* a3, RE::Actor* a4, RE::Actor* a5, RE::Actor* a6, RE::Actor* a7,
            RE::Actor* a8, RE::Actor* a9, RE::Actor* a10)
        {
            return NonNull({ a1, a2, a3, a4, a5, a6, a7, a8, a9, a10 });
        }

        std::vector<RE::Actor*> Sort(Tag, std::vector<RE::Actor*> a_actors, std::vector<RE::Actor*> a_dominants, std::int32_t a_playerIndex)
        {
            auto isDominant = [&](RE::Actor* a) { return std::ranges::find(a_dominants, a) != a_dominants.end(); };
            std::ranges::stable_sort(a_actors, [&](RE::Actor* a, RE::Actor* b) {
                const bool domA = isDominant(a);
                const bool domB = isDominant(b);
                if (domA != domB) {
                    return domA;
                }
                return HasSchlongImpl(a) && !HasSchlongImpl(b);
            });
            auto* player = RE::PlayerCharacter::GetSingleton();
            auto it = std::ranges::find(a_actors, player);
            if (it != a_actors.end() && a_playerIndex >= 0 && a_playerIndex < static_cast<std::int32_t>(a_actors.size())) {
                a_actors.erase(it);
                a_actors.insert(a_actors.begin() + a_playerIndex, player);
            }
            return a_actors;
        }

        std::vector<RE::Actor*> GetActorsInRangeV2(Tag, RE::TESObjectREFR* a_center, float a_range, bool a_includeCenter, bool a_includePlayer,
            bool a_ostimActorsOnly, RE::BGSPerk* a_condition)
        {
            std::vector<RE::Actor*> out;
            auto* tes = RE::TES::GetSingleton();
            if (!a_center || !tes) {
                return out;
            }
            tes->ForEachReferenceInRange(a_center, a_range, [&](RE::TESObjectREFR* a_ref) {
                auto* actor = a_ref ? a_ref->As<RE::Actor>() : nullptr;
                if (!actor || (!a_includeCenter && actor == a_center) || (!a_includePlayer && actor->IsPlayerRef()) || actor->IsDisabled() ||
                    actor->IsGhost() || (a_condition && !a_condition->perkConditions.IsTrue(actor, actor)) || (a_ostimActorsOnly && actor->IsChild())) {
                    return RE::BSContainer::ForEachResult::kContinue;
                }
                out.push_back(actor);
                return RE::BSContainer::ForEachResult::kContinue;
            });
            const auto center = a_center->GetPosition();
            std::ranges::sort(out, [&](RE::Actor* a, RE::Actor* b) { return a->GetPosition().GetSquaredDistance(center) < b->GetPosition().GetSquaredDistance(center); });
            return out;
        }

        std::vector<RE::BSFixedString> ActorsToNames(Tag, std::vector<RE::Actor*> a_actors)
        {
            std::vector<RE::BSFixedString> out;
            for (auto* actor : a_actors) {
                out.emplace_back(actor ? actor->GetDisplayFullName() : "");
            }
            return out;
        }

        // FUOStimBridge helpers

        std::int32_t SLThreadID(Tag, std::int32_t a_id)
        {
            return WithThread(a_id, -1, [](Adapter::ThreadImpl& t) { return t.slTid; });
        }

        RE::BSFixedString SceneRegistry(Tag, RE::BSFixedString a_scene) { return Adapter::RegistryOf(a_scene.c_str()); }
        std::int32_t SceneStage(Tag, RE::BSFixedString a_scene) { return Adapter::StageOf(a_scene.c_str()); }

        void SetThreadStalled(Tag, std::int32_t a_id, bool a_stalled)
        {
            WithThread(a_id, 0, [&](Adapter::ThreadImpl& t) { t.climaxStalled = a_stalled; return 0; });
        }

        void SetActorStalled(Tag, RE::Actor* a_actor, bool a_stalled)
        {
            WithActor(a_actor, 0, [&](Adapter::ThreadActorImpl& a) { a.stalled = a_stalled; return 0; });
        }

        void ClearActorStalls(Tag, std::int32_t a_id)
        {
            WithThread(a_id, 0, [](Adapter::ThreadImpl& t) {
                for (auto& actor : t.actors) {
                    actor->stalled = false;
                }
                return 0;
            });
        }

        bool StallFor(Tag a_tag, RE::Actor* a_actor) { return ActorIsClimaxStalled(a_tag, a_actor, true); }

        bool IsVictim(Tag, RE::Actor* a_actor)
        {
            if (!a_actor) {
                return false;
            }
            return WithThread(Adapter::FindThreadOf(a_actor), false, [a_actor](Adapter::ThreadImpl& t) {
                return std::ranges::find(t.victims, a_actor) != t.victims.end();
            });
        }

        RE::Actor* LastClimaxActor(Tag, std::int32_t a_id)
        {
            return WithThread(a_id, static_cast<RE::Actor*>(nullptr), [](Adapter::ThreadImpl& t) { return t.lastClimax; });
        }

        float SecondsSinceStart(Tag, std::int32_t a_id)
        {
            return WithThread(a_id, 0.0f, [](Adapter::ThreadImpl& t) {
                return std::chrono::duration<float>(std::chrono::steady_clock::now() - t.started).count();
            });
        }

        void SetMuted(Tag, RE::Actor* a_actor, bool a_muted)
        {
            WithActor(a_actor, 0, [&](Adapter::ThreadActorImpl& a) { a.muted = a_muted; return 0; });
        }
    }

#define BIND(script, name, fn) a_vm->RegisterFunction(name, script, fn)

    bool Register(RE::BSScript::IVirtualMachine* a_vm)
    {
        BIND("OThread", "QuickStart", QuickStart);
        BIND("FUOStimBridge", "ThreadIsRunning", IsRunning);
        BIND("OThread", "Stop", Stop);
        BIND("OThread", "GetThreadCount", GetThreadCount);
        BIND("FUOStimBridge", "ThreadIDs", GetAllThreadIDs);
        BIND("FUOStimBridge", "ThreadScene", GetScene);
        BIND("OThread", "GetSpeed", GetSpeed);
        BIND("FUOStimBridge", "ThreadActors", GetActors);
        BIND("OThread", "GetActor", GetActor);
        BIND("OThread", "GetActorPosition", GetActorPosition);
        BIND("OThread", "IsClimaxStalled", ThreadIsClimaxStalled);
        BIND("OThread", "GetFurniture", GetFurniture);
        BIND("OThread", "GetFurnitureType", GetFurnitureType);
        BIND("OThread", "HasMetadata", ThreadHasMetadata);
        BIND("OThread", "AddMetadata", ThreadAddMetadata);
        BIND("OThread", "GetMetadata", ThreadGetMetadata);
        BIND("OThread", "HasMetaFloat", ThreadHasMetaFloat);
        BIND("OThread", "GetMetaFloat", ThreadGetMetaFloat);
        BIND("OThread", "SetMetaFloat", ThreadSetMetaFloat);
        BIND("OThread", "HasMetaString", ThreadHasMetaString);
        BIND("OThread", "GetMetaString", ThreadGetMetaString);
        BIND("OThread", "SetMetaString", ThreadSetMetaString);

        BIND("OThreadBuilder", "Create", Create);
        BIND("OThreadBuilder", "SetDominantActors", SetDominantActors);
        BIND("OThreadBuilder", "SetFurniture", SetFurniture);
        BIND("OThreadBuilder", "SetStartingAnimation", SetStartingAnimation);
        BIND("OThreadBuilder", "AddStartingAnimation", AddStartingAnimation);
        BIND("OThreadBuilder", "NoFurniture", NoFurniture);
        BIND("OThreadBuilder", "SetMetadata", SetMetadata);
        BIND("OThreadBuilder", "SetMetadataCSV", SetMetadataCSV);
        BIND("OThreadBuilder", "Start", Start);
        BIND("OThreadBuilder", "Cancel", Cancel);

        BIND("OActor", "GetExcitementMultiplier", GetExcitementMultiplier);
        BIND("OActor", "SetExcitementMultiplier", SetExcitementMultiplier);
        BIND("OActor", "IsClimaxStalled", ActorIsClimaxStalled);
        BIND("OActor", "GetTimesClimaxed", GetTimesClimaxed);
        BIND("OActor", "IsMuted", IsMuted);
        BIND("OActor", "Undress", Undress);
        BIND("OActor", "Redress", Redress);
        BIND("OActor", "UndressPartial", UndressPartial);
        BIND("OActor", "RedressPartial", RedressPartial);
        BIND("OActor", "RemoveWeapons", RemoveWeapons);
        BIND("OActor", "AddWeapons", AddWeapons);
        BIND("OActor", "HasMetadata", ActorHasMetadata);
        BIND("OActor", "AddMetadata", ActorAddMetadata);
        BIND("OActor", "GetMetadata", ActorGetMetadata);
        BIND("OActor", "HasMetaFloat", ActorHasMetaFloat);
        BIND("OActor", "GetMetaFloat", ActorGetMetaFloat);
        BIND("OActor", "SetMetaFloat", ActorSetMetaFloat);
        BIND("OActor", "HasMetaString", ActorHasMetaString);
        BIND("OActor", "GetMetaString", ActorGetMetaString);
        BIND("OActor", "SetMetaString", ActorSetMetaString);
        BIND("OActor", "IsInOStim", IsInOStim);
        BIND("OActor", "GetThreadID", GetThreadID);

        BIND("OActorUtil", "HasSchlong", HasSchlong);
        BIND("OActorUtil", "FulfillsCondition", FulfillsCondition);
        BIND("OActorUtil", "FulfillsAnyCondition", FulfillsAnyCondition);
        BIND("OActorUtil", "FulfillsAllConditions", FulfillsAllConditions);
        BIND("OActorUtil", "EmptyArray", EmptyArray);
        BIND("OActorUtil", "CreateArray", CreateArray);
        BIND("OActorUtil", "ToArray", ToArray);
        BIND("OActorUtil", "Sort", Sort);
        BIND("OActorUtil", "GetActorsInRangeV2", GetActorsInRangeV2);
        BIND("OActorUtil", "ActorsToNames", ActorsToNames);

        BIND("FUOStimBridge", "SLThreadID", SLThreadID);
        BIND("FUOStimBridge", "SceneRegistry", SceneRegistry);
        BIND("FUOStimBridge", "SceneStage", SceneStage);
        BIND("FUOStimBridge", "SetThreadStalled", SetThreadStalled);
        BIND("FUOStimBridge", "SetActorStalled", SetActorStalled);
        BIND("FUOStimBridge", "ClearActorStalls", ClearActorStalls);
        BIND("FUOStimBridge", "StallFor", StallFor);
        BIND("FUOStimBridge", "SetMuted", SetMuted);
        BIND("FUOStimBridge", "IsVictim", IsVictim);
        BIND("FUOStimBridge", "LastClimaxActor", LastClimaxActor);
        BIND("FUOStimBridge", "SecondsSinceStart", SecondsSinceStart);
        return true;
    }

#undef BIND
}
