#include "sexlab/Calm.h"

#include "sexlab/Threads.h"

#include <atomic>
#include <shared_mutex>

namespace
{
    constexpr float kRadius = 10240.0f;      // outdoors; indoors the whole cell is calmed
    constexpr float kReleaseDelay = 5.0f;    // also covers mods that start the next scene right after one ends
    constexpr float kStartTimeout = 15.0f;   // OStim accepted a player scene but never started it; prompts and dialogue don't count
    constexpr float kPendingTimeout = 60.0f;  // the script that asked for the scene never came back

    enum class Role
    {
        kNone,
        kInScene,
        kHostile
    };

    struct Hold
    {
        std::int32_t id{ 0 };
        std::int32_t tid{ -1 };
        float secondsLeft{ 0.0f };  // 0 = until the scene ends
        bool awaitingStart{ false };
        bool ending{ false };
        std::vector<RE::FormID> inScene;
        std::vector<RE::FormID> hostiles;
    };

    std::shared_mutex lock;
    std::atomic<bool> anyCalmed{ false };
    std::vector<Hold> holds;
    std::unordered_map<RE::FormID, Role> roles;  // rebuilt from holds
    std::int32_t nextId = 1;

    void Rebuild()
    {
        roles.clear();
        for (const auto& hold : holds) {
            for (const auto id : hold.inScene) {
                roles.try_emplace(id, Role::kInScene);
            }
            for (const auto id : hold.hostiles) {
                roles[id] = Role::kHostile;
            }
        }
        anyCalmed = !roles.empty();
    }

    Role RoleOf(const RE::Actor* a_actor)
    {
        if (!a_actor) {
            return Role::kNone;
        }
        std::shared_lock guard{ lock };
        const auto it = roles.find(a_actor->GetFormID());
        return it != roles.end() ? it->second : Role::kNone;
    }

    // No single signal is enough: bandits have a neutral faction reaction, and undetected predators only show up by
    // faction. Calming a neutral by mistake does nothing.
    bool MayAttack(RE::Actor* a_actor, RE::Actor* a_target)
    {
        const auto reaction = a_actor->GetFactionReaction(a_target);
        const auto* base = a_actor->GetActorBase();
        const bool fierce = base && base->GetAggressionLevel() >= RE::ACTOR_AGGRESSION::kVeryAggressive;
        return a_actor->IsHostileToActor(a_target) || reaction == RE::FIGHT_REACTION::kEnemy ||
               (fierce && reaction != RE::FIGHT_REACTION::kAlly && reaction != RE::FIGHT_REACTION::kFriend);
    }

    std::vector<RE::FormID> HostilesOf(const std::vector<RE::Actor*>& a_actors)
    {
        std::vector<RE::FormID> out;
        auto* lists = RE::ProcessLists::GetSingleton();
        if (!lists || a_actors.empty()) {
            return out;
        }
        const auto origin = a_actors.front()->GetPosition();
        const auto* cell = a_actors.front()->GetParentCell();
        const bool interior = cell && cell->IsInteriorCell();
        const auto inRange = [&](RE::Actor* a_actor) {
            return interior ? a_actor->GetParentCell() == cell :
                              a_actor->Is3DLoaded() && a_actor->GetPosition().GetSquaredDistance(origin) <= kRadius * kRadius;
        };
        for (auto* handles : { &lists->highActorHandles, &lists->middleHighActorHandles, &lists->middleLowActorHandles, &lists->lowActorHandles }) {
            for (auto& handle : *handles) {
                const auto ptr = handle.get();
                auto* actor = ptr.get();
                if (!actor || actor->IsPlayerRef() || actor->IsPlayerTeammate() || actor->IsDisabled() || actor->IsDead() || !inRange(actor) ||
                    std::ranges::find(a_actors, actor) != a_actors.end()) {
                    continue;
                }
                if (std::ranges::any_of(a_actors, [&](RE::Actor* a_target) { return MayAttack(actor, a_target); })) {
                    out.push_back(actor->GetFormID());
                }
            }
        }
        return out;
    }

    // Anyone who wouldn't attack can still see the scene, since mods check for witnesses.
    bool Undetected(RE::Actor* a_viewer, RE::Actor* a_target)
    {
        if (!anyCalmed || !a_viewer || !a_target) {
            return false;
        }
        const auto target = RoleOf(a_target);
        return RoleOf(a_viewer) != Role::kNone || target == Role::kHostile ||
               (target == Role::kInScene && MayAttack(a_viewer, a_target));
    }

    struct DetectHook
    {
        static std::uint8_t* thunk(RE::Actor* a_viewer, RE::Actor* a_target, std::int32_t& a_detectval, std::uint8_t& a_unk04, std::uint8_t& a_unk05,
            std::uint32_t& a_unk06, RE::NiPoint3& a_pos, float& a_unk08, float& a_unk09, float& a_unk10)
        {
            if (Undetected(a_viewer, a_target)) {
                a_detectval = -1000;
                return nullptr;
            }
            return func(a_viewer, a_target, a_detectval, a_unk04, a_unk05, a_unk06, a_pos, a_unk08, a_unk09, a_unk10);
        }
        static inline REL::Relocation<decltype(thunk)> func;
    };

    struct CombatHook
    {
        static void thunk(RE::Character* a_this)
        {
            if (anyCalmed && RoleOf(a_this) != Role::kNone) {
                if (a_this->IsInCombat()) {
                    a_this->StopCombat();
                }
                return;
            }
            func(a_this);
        }
        static inline REL::Relocation<decltype(thunk)> func;
    };

    // OStim holds a player start until dialogue ends and its prompts (UIExtensions' "CustomMenu" if installed) are answered.
    bool IsStartOnHold()
    {
        auto* ui = RE::UI::GetSingleton();
        return ui && (ui->IsMenuOpen(RE::DialogueMenu::MENU_NAME) || ui->IsMenuOpen(RE::MessageBoxMenu::MENU_NAME) || ui->IsMenuOpen("CustomMenu"sv));
    }

    void Tick(float a_delta)
    {
        if (!anyCalmed) {
            return;
        }
        std::vector<std::int32_t> abandoned;
        {
            std::unique_lock guard{ lock };
            const auto removed = std::erase_if(holds, [&](Hold& a_hold) {
                if (a_hold.secondsLeft <= 0.0f || (a_hold.awaitingStart && IsStartOnHold()) || (a_hold.secondsLeft -= a_delta) > 0.0f) {
                    return false;
                }
                if (a_hold.awaitingStart) {
                    abandoned.push_back(a_hold.tid);
                }
                return true;
            });
            if (removed > 0) {
                Rebuild();
            }
        }
        for (const auto tid : abandoned) {
            Threads::Abandon(tid);
        }
    }

    // The main loop's per-frame call site, also used by OAR, Animus and OEncounters; each chains the previous one.
    struct FrameHook
    {
        static void thunk()
        {
            static REL::Relocation<float*> delta{ REL::VariantID(523660, 410199, 0x30C3A08) };
            func();
            auto* ui = RE::UI::GetSingleton();
            if (ui && !ui->GameIsPaused()) {
                Tick(*delta);
            }
        }
        static inline REL::Relocation<decltype(thunk)> func;
    };
}

namespace Calm
{
    void InstallHooks()
    {
        SKSE::AllocTrampoline(64);
        auto& trampoline = SKSE::GetTrampoline();

        REL::Relocation<std::uintptr_t> detect{ REL::RelocationID(41659, 42742), REL::VariantOffset(0x526, 0x67B, 0x526) };
        DetectHook::func = trampoline.write_call<5>(detect.address(), DetectHook::thunk);

        REL::Relocation<std::uintptr_t> vtbl{ RE::Character::VTABLE[0] };
        CombatHook::func = vtbl.write_vfunc(REL::Module::IsVR() ? 0x0E6 : 0x0E4, CombatHook::thunk);

        REL::Relocation<std::uintptr_t> update{ REL::VariantID(35565, 36564, 0x5BAB10) };
        FrameHook::func = trampoline.write_call<5>(update.address() + REL::VariantOffset(0x748, 0xC26, 0x7EE).offset(), FrameHook::thunk);
        logger::info("Combat hooks installed");
    }

    std::int32_t Begin(const std::vector<RE::Actor*>& a_actors)
    {
        Hold hold;
        for (const auto* actor : a_actors) {
            hold.inScene.push_back(actor->GetFormID());
        }
        hold.hostiles = HostilesOf(a_actors);
        hold.secondsLeft = kPendingTimeout;
        const auto hostiles = hold.hostiles.size();

        std::unique_lock guard{ lock };
        hold.id = nextId++;
        const auto id = hold.id;
        holds.push_back(std::move(hold));
        Rebuild();
        logger::info("Calm {}: {} actors, {} hostiles", id, a_actors.size(), hostiles);
        return id;
    }

    void Bind(std::int32_t a_id, std::int32_t a_tid)
    {
        {
            std::unique_lock guard{ lock };
            const auto it = std::ranges::find(holds, a_id, &Hold::id);
            if (it == holds.end()) {
                return;
            }
            if (a_tid < 0) {
                holds.erase(it);
                Rebuild();
                return;
            }
            it->tid = a_tid;
            it->secondsLeft = kStartTimeout;
            it->awaitingStart = true;
        }
        if (!Threads::IsRunning(a_tid)) {  // it ended before we got here
            OnSceneEnd(a_tid);
        } else if (Threads::HasStarted(a_tid)) {
            OnSceneStart(a_tid);
        }
    }

    void OnSceneStart(std::int32_t a_tid)
    {
        std::unique_lock guard{ lock };
        for (auto& hold : holds) {
            if (hold.tid == a_tid && hold.awaitingStart) {
                hold.awaitingStart = false;
                hold.secondsLeft = 0.0f;
            }
        }
    }

    void Resume(std::int32_t a_tid, const std::vector<RE::Actor*>& a_actors)
    {
        std::vector<RE::FormID> actors;
        for (const auto* actor : a_actors) {
            actors.push_back(actor->GetFormID());
        }
        std::unique_lock guard{ lock };
        const auto it = std::ranges::find_if(holds, [&](const Hold& a_hold) {
            return a_hold.ending && std::ranges::find_first_of(a_hold.inScene, actors) != a_hold.inScene.end();
        });
        if (it == holds.end()) {
            return;
        }
        // Whoever left the scene is still beside it.
        for (const auto id : it->inScene) {
            if (std::ranges::find(it->hostiles, id) == it->hostiles.end()) {
                it->hostiles.push_back(id);
            }
        }
        std::erase_if(it->hostiles, [&](RE::FormID a_id) { return std::ranges::find(actors, a_id) != actors.end(); });
        it->inScene = std::move(actors);
        it->tid = a_tid;
        it->ending = false;
        it->secondsLeft = 0.0f;
        Rebuild();
        logger::info("Calm {}: carried over to thread {}", it->id, a_tid);
    }

    void OnSceneEnd(std::int32_t a_tid)
    {
        std::unique_lock guard{ lock };
        for (auto& hold : holds) {
            if (hold.tid == a_tid && !hold.ending) {
                hold.ending = true;
                hold.awaitingStart = false;
                hold.secondsLeft = kReleaseDelay;
            }
        }
    }

    void Clear()
    {
        std::unique_lock guard{ lock };
        holds.clear();
        Rebuild();
    }
}
