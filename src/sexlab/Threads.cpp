#include "sexlab/Threads.h"

#include "sexlab/Actors.h"
#include "sexlab/Calm.h"
#include "sexlab/FreeCamera.h"
#include "sexlab/Requests.h"
#include "sexlab/Translation.h"

#include "PluginInterface/InterfaceExchangeMessage.h"
#include "PluginInterface/Threading/ThreadInterface.h"
#include "PluginInterface/Furniture/FurnitureInterface.h"
#include "sexlab/Scenes.h"

namespace Threads
{
    namespace
    {
        constexpr std::array<RE::FormID, kSlots> kQuestIds{
            0x061EEF, 0x062452, 0x06C62C, 0x06C62D, 0x06C62E, 0x06C62F, 0x06C630, 0x06C631,
            0x06C632, 0x06C633, 0x06C634, 0x06C635, 0x06C636, 0x06C637, 0x06C638
        };

        struct Slot
        {
            bool active{ false };
            std::int32_t serial{ 0 };
            std::int32_t ostimId{ -1 };
            bool started{ false };  // OStim reported the thread
            std::int32_t request{ 0 };
            std::vector<RE::ActorHandle> actors;
            std::vector<RE::ActorHandle> ostimActors;
            RE::ActorHandle victim;
            std::vector<std::string> hooks;
            std::vector<std::string> contexts;
            std::string scene;
            std::vector<std::string> tags;
            bool hasPlayer{ false };
            bool aggressive{ false };
            std::int32_t stage{ 1 };
            std::string lastNode;
            bool orgasmPending{ false };
            std::optional<bool> sexual;  // the current node; unset until OStim reports one
            bool leadIn{ false };
            bool actorsChanged{ false };
            std::vector<std::pair<std::string, std::int32_t>> targetedActions;
            std::unordered_map<RE::FormID, std::int32_t> orgasms;
            std::int32_t aggressorMin{ 0 };
            std::int32_t aggressorMax{ 0 };
            std::unordered_map<std::string, std::string> vars;

            bool reserved{ false };
            std::chrono::steady_clock::time_point reservedUntil;
            std::vector<RE::ActorHandle> pendingActors;
            RE::ActorHandle pendingVictim;
            std::int32_t pendingRequest{ 0 };
            std::vector<std::string> pendingHooks;
            bool pendingAllowBed{ true };

            void ResetBuilder()
            {
                pendingActors.clear();
                pendingVictim = {};
                pendingRequest = 0;
                pendingHooks.clear();
                pendingAllowBed = true;
            }
        };

        bool IsFree(const Slot& a_slot)
        {
            return !a_slot.active && (!a_slot.reserved || std::chrono::steady_clock::now() > a_slot.reservedUntil);
        }

        std::vector<std::string> SplitHooks(std::string_view a_csv)
        {
            std::vector<std::string> out;
            std::string current;
            for (const char c : a_csv) {
                if (c == ',') {
                    if (!current.empty()) {
                        out.push_back(std::move(current));
                    }
                    current.clear();
                } else if (c != ' ') {
                    current.push_back(c);
                }
            }
            if (!current.empty()) {
                out.push_back(std::move(current));
            }
            return out;
        }

        std::vector<std::pair<std::string, std::int32_t>> TargetedActions(OStim::Node* a_node)
        {
            std::vector<std::pair<std::string, std::int32_t>> out;
            if (!a_node) {
                return out;
            }
            for (std::uint32_t i = 0; i < a_node->getActionCount(); ++i) {
                const auto action = a_node->getAction(i);
                const auto type = action ? action->getType() : nullptr;
                const auto id = type ? type->getActionID() : nullptr;
                if (id) {
                    out.emplace_back(id, action->getActor(OStim::Role::TARGET));
                }
            }
            return out;
        }

        // Callers may spell a scene id in any case; OStim reports it in lower case.
        bool SameScene(const std::string& a_left, const std::string& a_right)
        {
            return Scenes::Lower(a_left) == Scenes::Lower(a_right);
        }

        // Keeps the caller's order for actors who stay; newcomers go last.
        void UpdateActors(Slot& a_slot, std::vector<RE::ActorHandle> a_actors)
        {
            const auto has = [](const std::vector<RE::ActorHandle>& a_list, const RE::ActorHandle& a_handle) { return std::ranges::find(a_list, a_handle) != a_list.end(); };
            if (a_actors.empty() || (a_actors.size() == a_slot.ostimActors.size() && std::ranges::all_of(a_actors, [&](const auto& a_handle) { return has(a_slot.ostimActors, a_handle); }))) {
                return;
            }
            std::erase_if(a_slot.actors, [&](const auto& a_handle) { return !has(a_actors, a_handle); });
            for (const auto& handle : a_actors) {
                if (!has(a_slot.actors, handle)) {
                    a_slot.actors.push_back(handle);
                }
            }
            if (!has(a_actors, a_slot.victim)) {
                a_slot.victim = {};
            }
            a_slot.ostimActors = std::move(a_actors);
            a_slot.hasPlayer = has(a_slot.actors, RE::PlayerCharacter::GetSingleton()->GetHandle());
            a_slot.actorsChanged = true;
        }

        std::mutex lock;
        std::array<Slot, kSlots> slots;
        std::int32_t nextSerial{ 1 };
        OStim::ThreadInterface* ostim{ nullptr };
        OStim::FurnitureInterface* furniture{ nullptr };

        RE::TESObjectREFR* NearestFurniture(RE::Actor* a_center, const std::string& a_type);

        template <class... Args>
        void CallGlobal(const char* a_function, Args... a_args)
        {
            auto* vm = RE::BSScript::Internal::VirtualMachine::GetSingleton();
            RE::BSTSmartPointer<RE::BSScript::IStackCallbackFunctor> callback;
            auto* args = RE::MakeFunctionArguments(std::move(a_args)...);
            vm->DispatchStaticCall("SexLabInterface", a_function, args, callback);
        }

        Slot* FindActive(std::int32_t a_ostimId)
        {
            // Two player starts can share id 0 until OStim drops one of them.
            Slot* waiting = nullptr;
            for (auto& slot : slots) {
                if (slot.active && slot.ostimId == a_ostimId) {
                    if (slot.started) {
                        return &slot;
                    }
                    waiting = waiting ? waiting : &slot;
                }
            }
            return waiting;
        }

        std::vector<RE::ActorHandle> ActorsOf(OStim::Thread* a_thread)
        {
            std::vector<RE::ActorHandle> out;
            for (std::uint32_t i = 0; i < a_thread->getActorCount(); ++i) {
                auto* threadActor = a_thread->getActor(i);
                if (auto* actor = threadActor ? static_cast<RE::Actor*>(threadActor->getGameActor()) : nullptr) {
                    out.push_back(actor->GetHandle());
                }
            }
            return out;
        }

        // Every OStim scene is a SexLab thread. Start() fills the slot for its own; the others get theirs here.
        void OnStarted(std::int32_t a_ostimId)
        {
            auto* thread = ostim->getThread(a_ostimId);
            if (!thread) {
                return;
            }
            const auto node = thread->getCurrentNode();
            Slot slot;
            slot.active = true;
            slot.ostimId = a_ostimId;
            slot.started = true;
            slot.ostimActors = ActorsOf(thread);
            slot.hasPlayer = thread->isPlayerThread();
            if (node) {
                slot.tags = Translation::SLTags(node);
                slot.targetedActions = TargetedActions(node);
                slot.sexual = Translation::IsSexual(slot.tags);
                slot.scene = slot.lastNode = node->getNodeID() ? node->getNodeID() : "";
            }
            slot.aggressive = std::ranges::any_of(slot.tags, [](const std::string& a_tag) { return Translation::IsAggressionTag(a_tag); });
            slot.leadIn = !slot.sexual.value_or(true);

            // SexLab's order: women, men, creatures.
            std::vector<RE::Actor*> positions;
            for (const auto& handle : slot.ostimActors) {
                if (const auto actor = handle.get()) {
                    positions.push_back(actor.get());
                }
            }
            std::ranges::stable_sort(positions, {}, [](RE::Actor* a_actor) {
                const auto gender = Actors::Gender(a_actor);
                return gender == 1 ? 0 : gender == 0 ? 1 : 2;
            });
            for (auto* actor : positions) {
                slot.actors.push_back(actor->GetHandle());
            }

            const bool leadIn = slot.leadIn;
            std::int32_t tid = -1;
            bool known = false;
            {
                std::scoped_lock guard{ lock };
                const auto same = [&](const Slot& a_slot) { return a_slot.active && std::ranges::is_permutation(a_slot.ostimActors, slot.ostimActors); };
                const auto ours = [&](const Slot& a_slot) {
                    return a_slot.active && (a_slot.ostimId == a_ostimId || std::ranges::find_first_of(a_slot.ostimActors, slot.ostimActors) != a_slot.ostimActors.end());
                };
                auto it = std::ranges::find_if(slots, same);
                if (it == slots.end()) {
                    it = std::ranges::find_if(slots, ours);
                }
                known = it != slots.end();
                if (known) {
                    it->started = true;
                } else {
                    it = std::ranges::find_if(slots, IsFree);
                    if (it == slots.end()) {
                        logger::warn("OStim thread {}: all {} thread slots busy, SexLab mods won't see it", a_ostimId, kSlots);
                        return;
                    }
                    slot.serial = nextSerial++;
                    *it = std::move(slot);
                }
                tid = static_cast<std::int32_t>(it - slots.begin());
            }
            if (known) {
                Calm::OnSceneStart(tid);
                return;
            }
            Calm::Resume(tid, positions);
            if (HasPlayer(tid) && !IsPlayerInScene(tid)) {
                FreeCamera::OnSceneStart();
            }
            logger::info("Thread {}: OStim started thread {} with scene {}", tid, a_ostimId, GetScene(tid));
            if (auto* quest = GetQuest(tid)) {
                CallGlobal("OnThreadStart", quest, std::vector<RE::Actor*>{ positions }, bool{ leadIn });
            }
        }

        const char* TakeEndEvent(Slot& a_slot)
        {
            const auto event = a_slot.orgasmPending ? "OrgasmEnd" : "StageEnd";
            a_slot.orgasmPending = false;
            return event;
        }

        void Ended(std::int32_t a_tid, const std::string& a_endEvent, bool a_ran)
        {
            Calm::OnSceneEnd(a_tid);
            if (HasPlayer(a_tid)) {
                FreeCamera::OnSceneEnd(a_ran);
            }
            if (auto* quest = GetQuest(a_tid)) {
                CallGlobal("OnThreadEnd", quest, RE::BSFixedString{ a_endEvent });
            }
        }

        void OnStopped(std::int32_t a_ostimId)
        {
            std::int32_t tid = -1;
            std::string endEvent;
            {
                std::scoped_lock guard{ lock };
                if (auto* slot = FindActive(a_ostimId)) {
                    slot->active = false;
                    tid = static_cast<std::int32_t>(slot - slots.data());
                    endEvent = TakeEndEvent(*slot);
                }
            }
            if (tid < 0) {
                return;
            }
            logger::info("Thread {}: OStim thread {} stopped", tid, a_ostimId);
            Ended(tid, endEvent, true);
        }

        void OnNodeChanged(std::int32_t a_ostimId)
        {
            std::int32_t tid = -1;
            std::string endEvent;
            std::int32_t stage = 0;
            bool leadInEnded = false;
            std::vector<RE::Actor*> newActors;
            {
                std::scoped_lock guard{ lock };
                auto* slot = FindActive(a_ostimId);
                if (!slot || (SameScene(slot->scene, slot->lastNode) && !slot->actorsChanged)) {
                    return;
                }
                if (slot->actorsChanged) {
                    slot->actorsChanged = false;
                    for (const auto& handle : slot->actors) {
                        if (const auto actor = handle.get()) {
                            newActors.push_back(actor.get());
                        }
                    }
                }
                if (!SameScene(slot->scene, slot->lastNode)) {
                    slot->lastNode = slot->scene;
                    ++slot->stage;
                    endEvent = TakeEndEvent(*slot);
                    if (slot->leadIn && slot->sexual.value_or(false)) {
                        slot->leadIn = false;
                        leadInEnded = true;
                    }
                }
                stage = slot->stage;
                tid = static_cast<std::int32_t>(slot - slots.data());
            }
            logger::info("Thread {}: stage {} ({}){}{}", tid, stage, GetScene(tid), leadInEnded ? ", lead-in ended" : "", newActors.empty() ? "" : ", actors changed");
            if (auto* quest = GetQuest(tid)) {
                CallGlobal("OnThreadStage", quest, RE::BSFixedString{ endEvent }, bool{ leadInEnded }, std::vector<RE::Actor*>{ newActors });
            }
        }

        void OnClimax(std::int32_t a_ostimId, RE::ActorHandle a_actor)
        {
            auto actor = a_actor.get();
            if (!actor) {
                return;
            }
            std::int32_t tid = -1;
            std::int32_t count = 0;
            bool sceneClimax = false;
            {
                std::scoped_lock guard{ lock };
                auto* slot = FindActive(a_ostimId);
                if (!slot) {
                    return;
                }
                count = ++slot->orgasms[actor->GetFormID()];
                // Like SexLab P+ with separate (SLSO) orgasms, its default: a thread with the player sends only the
                // per-actor orgasm events, while an NPC-only thread also sends the scene's OrgasmStart/OrgasmEnd.
                // Mods such as Unforgiving Devices treat OrgasmStart in a player thread as "the player came".
                sceneClimax = !slot->hasPlayer;
                slot->orgasmPending |= sceneClimax;
                tid = static_cast<std::int32_t>(slot - slots.data());
            }
            logger::info("Thread {}: {} climaxed ({})", tid, actor->GetName(), count);
            if (auto* quest = GetQuest(tid)) {
                CallGlobal("OnThreadOrgasm", quest, actor.get(), count, tid, bool{ sceneClimax });
            }
        }

        void OnRelocated(std::int32_t a_ostimId)
        {
            std::int32_t tid = -1;
            {
                std::scoped_lock guard{ lock };
                if (const auto* slot = FindActive(a_ostimId)) {
                    tid = static_cast<std::int32_t>(slot - slots.data());
                }
            }
            auto* quest = tid >= 0 ? GetQuest(tid) : nullptr;
            if (quest) {
                logger::info("Thread {}: relocated", tid);
                CallGlobal("OnThreadRelocated", quest);
            }
        }

        class StartListener : public OStim::ThreadEventListener
        {
        public:
            void listen(OStim::Thread* a_thread) override
            {
                if (!a_thread) {
                    return;
                }
                const auto id = a_thread->getThreadID();
                SKSE::GetTaskInterface()->AddTask([id]() { OnStarted(id); });
            }
        };

        class NodeListener : public OStim::ThreadEventListener
        {
        public:
            void listen(OStim::Thread* a_thread) override
            {
                if (!a_thread) {
                    return;
                }
                const auto node = a_thread->getCurrentNode();
                auto tags = Translation::SLTags(node);
                auto targeted = TargetedActions(node);
                std::string scene = node && node->getNodeID() ? node->getNodeID() : "";
                const auto id = a_thread->getThreadID();
                auto actors = ActorsOf(a_thread);
                {
                    std::scoped_lock guard{ lock };
                    auto* slot = FindActive(id);
                    if (!slot) {
                        return;
                    }
                    UpdateActors(*slot, std::move(actors));
                    if (node) {
                        slot->sexual = Translation::IsSexual(tags);
                    }
                    slot->tags = std::move(tags);
                    slot->targetedActions = std::move(targeted);
                    if (!scene.empty()) {
                        slot->scene = std::move(scene);
                    }
                }
                SKSE::GetTaskInterface()->AddTask([id]() { OnNodeChanged(id); });
            }
        };

        class ClimaxListener : public OStim::ThreadActorEventListener
        {
        public:
            void listen(OStim::Thread* a_thread, OStim::ThreadActor* a_actor) override
            {
                const auto actor = a_actor ? static_cast<RE::Actor*>(a_actor->getGameActor()) : nullptr;
                if (!a_thread || !actor) {
                    return;
                }
                const auto id = a_thread->getThreadID();
                const auto handle = actor->GetHandle();
                SKSE::GetTaskInterface()->AddTask([id, handle]() { OnClimax(id, handle); });
            }
        };

        class StopListener : public OStim::ThreadEventListener
        {
        public:
            void listen(OStim::Thread* a_thread) override
            {
                if (!a_thread) {
                    return;
                }
                const auto id = a_thread->getThreadID();
                SKSE::GetTaskInterface()->AddTask([id]() { OnStopped(id); });
            }
        };

        // OStim reports a furniture change only as a mod event (strArg = furniture type, numArg = thread id).
        class FurnitureSink : public RE::BSTEventSink<SKSE::ModCallbackEvent>
        {
        public:
            RE::BSEventNotifyControl ProcessEvent(const SKSE::ModCallbackEvent* a_event, RE::BSTEventSource<SKSE::ModCallbackEvent>*) override
            {
                if (a_event && a_event->eventName == "ostim_furniturechanged") {
                    const auto id = static_cast<std::int32_t>(a_event->numArg);
                    SKSE::GetTaskInterface()->AddTask([id]() { OnRelocated(id); });
                }
                return RE::BSEventNotifyControl::kContinue;
            }
        };

        FurnitureSink furnitureSink;
        StartListener startListener;
        NodeListener nodeListener;
        ClimaxListener climaxListener;
        StopListener stopListener;

        bool Valid(std::int32_t a_tid)
        {
            return a_tid >= 0 && a_tid < kSlots;
        }
    }

    bool Init()
    {
        // On 1.5.97 OStim can miss messages from DLLs that load after it, so the message is only for OStim before 7.5.1.3.
        auto* map = OStim::getInferfaceMap();
        if (!map) {
            OStim::InterfaceExchangeMessage msg;
            SKSE::GetMessagingInterface()->Dispatch(OStim::InterfaceExchangeMessage::MESSAGE_TYPE, &msg, sizeof(msg), "OStim");
            map = msg.interfaceMap;
        }
        if (!map) {
            if (GetModuleHandleA("OStim.dll")) {
                logger::critical("OStim is loaded but did not answer; update OStim to the latest version");
            } else {
                logger::critical("OStim.dll is not loaded");
            }
            return false;
        }
        ostim = static_cast<OStim::ThreadInterface*>(map->queryInterface(OStim::ThreadInterface::NAME));
        if (!ostim) {
            logger::critical("OStim thread interface unavailable");
            return false;
        }
        furniture = static_cast<OStim::FurnitureInterface*>(map->queryInterface(OStim::FurnitureInterface::NAME));
        if (furniture && furniture->getVersion() < 0x07050010) {
            logger::warn("OStim furniture interface {:X} is too old for bed lookups", furniture->getVersion());
            furniture = nullptr;
        }
        ostim->registerThreadStartListener(&startListener);
        ostim->registerNodeChangedListener(&nodeListener);
        ostim->registerClimaxListener(&climaxListener);
        ostim->registerThreadStopListener(&stopListener);
        if (auto* source = SKSE::GetModCallbackEventSource()) {
            source->AddEventSink(&furnitureSink);
        }
        logger::info("OStim thread interface acquired");
        return true;
    }

    // OStim drops its threads on load without reporting an end.
    void Revert()
    {
        std::scoped_lock guard{ lock };
        slots.fill({});
    }

    std::int32_t Reserve(float a_timeout)
    {
        std::scoped_lock guard{ lock };
        for (std::int32_t i = 0; i < kSlots; ++i) {
            if (IsFree(slots[i])) {
                auto& slot = slots[i];
                slot.reserved = true;
                slot.reservedUntil = std::chrono::steady_clock::now() + std::chrono::milliseconds(static_cast<std::int64_t>((std::max)(a_timeout, 1.0f) * 1000.0f));
                slot.ResetBuilder();
                slot.vars.clear();
                return i;
            }
        }
        logger::warn("NewThread: all {} thread slots busy", kSlots);
        return -1;
    }

    void Release(std::int32_t a_tid)
    {
        if (!Valid(a_tid)) {
            return;
        }
        std::scoped_lock guard{ lock };
        if (!slots[a_tid].active) {
            slots[a_tid].reserved = false;
            slots[a_tid].ResetBuilder();
        }
    }

    std::int32_t BuilderAddActor(std::int32_t a_tid, RE::Actor* a_actor, bool a_victim)
    {
        if (!Valid(a_tid) || !a_actor) {
            return -1;
        }
        std::scoped_lock guard{ lock };
        auto& slot = slots[a_tid];
        if (slot.active || !slot.reserved) {
            return -1;
        }
        const auto handle = a_actor->GetHandle();
        if (std::find(slot.pendingActors.begin(), slot.pendingActors.end(), handle) != slot.pendingActors.end() || slot.pendingActors.size() >= 5) {
            return -1;
        }
        slot.pendingActors.push_back(handle);
        if (a_victim) {
            slot.pendingVictim = handle;
        }
        return static_cast<std::int32_t>(slot.pendingActors.size()) - 1;
    }

    void BuilderSetRequest(std::int32_t a_tid, std::int32_t a_request, bool a_onlyIfUnset)
    {
        if (!Valid(a_tid)) {
            return;
        }
        std::scoped_lock guard{ lock };
        auto& slot = slots[a_tid];
        if (!a_onlyIfUnset || slot.pendingRequest == 0) {
            slot.pendingRequest = a_request;
        }
    }

    void BuilderAddHooks(std::int32_t a_tid, std::string_view a_hooks)
    {
        if (!Valid(a_tid)) {
            return;
        }
        auto hooks = SplitHooks(a_hooks);
        std::scoped_lock guard{ lock };
        auto& pending = slots[a_tid].pendingHooks;
        for (auto& hook : hooks) {
            if (std::find(pending.begin(), pending.end(), hook) == pending.end()) {
                pending.push_back(std::move(hook));
            }
        }
    }

    void BuilderSetAllowBed(std::int32_t a_tid, bool a_allow)
    {
        if (!Valid(a_tid)) {
            return;
        }
        std::scoped_lock guard{ lock };
        slots[a_tid].pendingAllowBed = a_allow;
    }

    void BuilderReset(std::int32_t a_tid)
    {
        if (!Valid(a_tid)) {
            return;
        }
        std::scoped_lock guard{ lock };
        if (!slots[a_tid].active) {
            slots[a_tid].ResetBuilder();
        }
    }

    BuilderState GetBuilder(std::int32_t a_tid)
    {
        BuilderState out;
        if (!Valid(a_tid)) {
            return out;
        }
        std::scoped_lock guard{ lock };
        const auto& slot = slots[a_tid];
        for (const auto& handle : slot.pendingActors) {
            if (auto actor = handle.get()) {
                out.actors.push_back(actor.get());
            }
        }
        if (auto victim = slot.pendingVictim.get()) {
            out.victim = victim.get();
        }
        out.request = slot.pendingRequest;
        out.allowBed = slot.pendingAllowBed;
        for (const auto& hook : slot.pendingHooks) {
            if (!out.hooks.empty()) {
                out.hooks += ',';
            }
            out.hooks += hook;
        }
        return out;
    }

    std::int32_t Start(const std::vector<RE::Actor*>& a_positions, const std::vector<RE::Actor*>& a_actors, RE::Actor* a_victim, std::string_view a_scene, bool a_allowBed, std::string_view a_hooks, std::int32_t a_request, std::int32_t a_reserved)
    {
        if (!ostim || a_actors.empty() || a_scene.empty()) {
            Release(a_reserved);
            return -1;
        }

        // Before a slot is claimed, so a refused scene keeps the mod's reserved thread for the next try.
        RE::TESObjectREFR* furnitureRef = nullptr;
        if (const auto chosen = Scenes::Get(a_scene); chosen && !chosen->furniture.empty() && chosen->furniture != "none") {
            furnitureRef = a_allowBed ? NearestFurniture(a_actors.front(), chosen->furniture) : nullptr;
            if (!furnitureRef) {
                logger::info("StartThread: no free {} on this floor for scene {}", chosen->furniture, a_scene);
                return -1;
            }
        }

        std::int32_t tid = -1;
        {
            std::scoped_lock guard{ lock };
            if (Valid(a_reserved) && slots[a_reserved].reserved && !slots[a_reserved].active) {
                tid = a_reserved;
            } else {
                for (std::int32_t i = 0; i < kSlots; ++i) {
                    if (IsFree(slots[i])) {
                        tid = i;
                        break;
                    }
                }
            }
            if (tid >= 0) {
                if (!slots[tid].reserved) {
                    slots[tid].vars.clear();
                }
                slots[tid].active = true;
                slots[tid].hasPlayer = false;
                slots[tid].reserved = false;
                slots[tid].ostimId = -1;
                slots[tid].started = false;
                slots[tid].ResetBuilder();
            }
        }
        if (tid < 0) {
            logger::warn("StartThread: all {} thread slots busy", kSlots);
            return -1;
        }
        const auto release = [tid]() {
            std::scoped_lock guard{ lock };
            slots[tid].active = false;
        };

        std::vector<void*> actors{ a_actors.begin(), a_actors.end() };
        auto* builder = ostim->createThreadBuilder(static_cast<std::uint32_t>(actors.size()), actors.data());
        if (!builder) {
            release();
            return -1;
        }
        if (a_victim) {
            std::vector<void*> dominants;
            for (auto* actor : a_actors) {
                if (actor != a_victim) {
                    dominants.push_back(actor);
                }
            }
            if (!dominants.empty()) {
                builder->setDominantActors(static_cast<std::uint32_t>(dominants.size()), dominants.data());
            }
        }
        if (furnitureRef) {
            builder->setFurniture(furnitureRef);
        } else {
            builder->noFurniture();
        }
        const std::string scene{ a_scene };
        if (!builder->setStartingNodeSafe(scene.c_str())) {
            logger::info("StartThread: OStim rejected scene {}", scene);
            builder->cancel();
            release();
            return -1;
        }
        builder->setMetadataCSV("sexlabadapter");

        const auto request = Requests::Get(a_request).value_or(Requests::Request{});
        bool aggressive = a_victim != nullptr;
        for (const auto& context : request.contexts) {
            aggressive |= Translation::IsAggressionTag(context);
        }

        // OStim reports the first node only after the start, so its tags come from the scene index until then.
        const auto first = Scenes::Get(scene);
        {
            std::scoped_lock guard{ lock };
            auto& slot = slots[tid];
            slot.serial = nextSerial++;
            slot.actors.clear();
            slot.ostimActors.clear();
            slot.hasPlayer = false;
            for (auto* actor : a_positions) {
                slot.actors.push_back(actor->GetHandle());
            }
            for (auto* actor : a_actors) {
                slot.ostimActors.push_back(actor->GetHandle());
                slot.hasPlayer |= actor->IsPlayerRef();
            }
            slot.victim = a_victim ? a_victim->GetHandle() : RE::ActorHandle{};
            slot.hooks = SplitHooks(a_hooks);
            slot.contexts = request.contexts;
            slot.request = a_request;
            slot.scene = scene;
            slot.lastNode = scene;
            slot.tags = first ? first->slTags : std::vector<std::string>{};
            slot.targetedActions.clear();
            slot.aggressive = aggressive;
            slot.stage = 1;
            slot.orgasmPending = false;
            slot.sexual = first ? std::optional<bool>{ Translation::IsSexual(slot.tags) } : std::nullopt;
            slot.leadIn = false;
            slot.actorsChanged = false;
            slot.orgasms.clear();
            slot.aggressorMin = 0;
            slot.aggressorMax = 0;
        }

        const bool firstPlayerScene = HasPlayer(tid) && !IsPlayerInScene(tid);
        if (firstPlayerScene) {
            FreeCamera::OnSceneStart();
        }
        const auto ostimId = builder->start();
        if (ostimId < 0) {
            if (firstPlayerScene) {
                FreeCamera::OnSceneEnd(false);
            }
            release();
            return -1;
        }
        {
            std::scoped_lock guard{ lock };
            slots[tid].ostimId = ostimId;
            if (auto* thread = ostim->getThread(ostimId)) {
                const auto node = thread->getCurrentNode();
                if (node) {
                    slots[tid].tags = Translation::SLTags(node);
                    slots[tid].sexual = Translation::IsSexual(slots[tid].tags);
                }
                slots[tid].targetedActions = TargetedActions(node);
                if (node && node->getNodeID()) {
                    slots[tid].scene = node->getNodeID();
                    slots[tid].lastNode = slots[tid].scene;
                }
            }
        }
        logger::info("Thread {}: started OStim thread {} with scene {}{}", tid, ostimId, scene, aggressive ? " (non-consent)" : "");

        std::vector<RE::Actor*> copy = a_positions;
        SKSE::GetTaskInterface()->AddTask([tid, copy]() {
            bool leadIn = false;
            {
                std::scoped_lock guard{ lock };
                auto& slot = slots[tid];
                leadIn = slot.leadIn = slot.active && !slot.sexual.value_or(true);
            }
            if (auto* quest = GetQuest(tid)) {
                CallGlobal("OnThreadStart", quest, std::vector<RE::Actor*>{ copy }, bool{ leadIn });
            }
        });
        return tid;
    }

    std::int32_t FindByActor(RE::Actor* a_actor)
    {
        if (!a_actor) {
            return -1;
        }
        const auto handle = a_actor->GetHandle();
        std::scoped_lock guard{ lock };
        for (std::int32_t i = 0; i < kSlots; ++i) {
            const auto& slot = slots[i];
            if (slot.active && std::find(slot.actors.begin(), slot.actors.end(), handle) != slot.actors.end()) {
                return i;
            }
        }
        return -1;
    }

    bool IsBusy(std::int32_t a_tid)
    {
        if (!Valid(a_tid)) {
            return false;
        }
        std::scoped_lock guard{ lock };
        return !IsFree(slots[a_tid]);
    }

    bool IsPlayerInScene(std::int32_t a_except)
    {
        std::scoped_lock guard{ lock };
        for (std::int32_t i = 0; i < kSlots; ++i) {
            if (i != a_except && slots[i].active && slots[i].hasPlayer) {
                return true;
            }
        }
        return false;
    }

    bool IsRunning(std::int32_t a_tid)
    {
        if (!Valid(a_tid)) {
            return false;
        }
        std::scoped_lock guard{ lock };
        return slots[a_tid].active;
    }

    bool HasStarted(std::int32_t a_tid)
    {
        if (!Valid(a_tid)) {
            return false;
        }
        std::scoped_lock guard{ lock };
        return slots[a_tid].active && slots[a_tid].started;
    }

    void Abandon(std::int32_t a_tid)
    {
        std::string endEvent;
        {
            std::scoped_lock guard{ lock };
            if (!Valid(a_tid) || !slots[a_tid].active || slots[a_tid].started) {
                return;
            }
            slots[a_tid].active = false;
            endEvent = TakeEndEvent(slots[a_tid]);
        }
        logger::warn("Thread {}: OStim never started it", a_tid);
        Ended(a_tid, endEvent, false);
    }

    std::int32_t GetRequest(std::int32_t a_tid)
    {
        if (!Valid(a_tid)) {
            return 0;
        }
        std::scoped_lock guard{ lock };
        return slots[a_tid].request;
    }

    std::int32_t GetOStimId(std::int32_t a_tid)
    {
        if (!Valid(a_tid)) {
            return -1;
        }
        std::scoped_lock guard{ lock };
        return slots[a_tid].active ? slots[a_tid].ostimId : -1;
    }

    bool ReorderActors(std::int32_t a_tid, const std::vector<RE::Actor*>& a_actors)
    {
        if (!Valid(a_tid)) {
            return false;
        }
        std::vector<RE::ActorHandle> order;
        for (auto* actor : a_actors) {
            order.push_back(actor->GetHandle());
        }
        std::scoped_lock guard{ lock };
        auto& slot = slots[a_tid];
        if (!slot.active || !std::ranges::is_permutation(order, slot.actors)) {
            return false;
        }
        slot.actors = std::move(order);
        return true;
    }

    std::vector<RE::Actor*> GetOStimActors(std::int32_t a_tid)
    {
        std::vector<RE::Actor*> out;
        if (!Valid(a_tid)) {
            return out;
        }
        std::scoped_lock guard{ lock };
        for (const auto& handle : slots[a_tid].ostimActors) {
            if (auto actor = handle.get()) {
                out.push_back(actor.get());
            }
        }
        return out;
    }

    std::vector<RE::Actor*> GetActors(std::int32_t a_tid)
    {
        std::vector<RE::Actor*> out;
        if (!Valid(a_tid)) {
            return out;
        }
        std::scoped_lock guard{ lock };
        for (const auto& handle : slots[a_tid].actors) {
            if (auto actor = handle.get()) {
                out.push_back(actor.get());
            }
        }
        return out;
    }

    RE::Actor* GetVictim(std::int32_t a_tid)
    {
        if (!Valid(a_tid)) {
            return nullptr;
        }
        std::scoped_lock guard{ lock };
        auto actor = slots[a_tid].victim.get();
        return actor ? actor.get() : nullptr;
    }

    std::vector<std::string> GetHooks(std::int32_t a_tid)
    {
        if (!Valid(a_tid)) {
            return {};
        }
        std::scoped_lock guard{ lock };
        return slots[a_tid].hooks;
    }

    bool HasPlayer(std::int32_t a_tid)
    {
        if (!Valid(a_tid)) {
            return false;
        }
        std::scoped_lock guard{ lock };
        return slots[a_tid].hasPlayer;
    }

    bool IsAggressive(std::int32_t a_tid)
    {
        if (!Valid(a_tid)) {
            return false;
        }
        std::scoped_lock guard{ lock };
        return slots[a_tid].aggressive;
    }

    bool HasContext(std::int32_t a_tid, std::string_view a_context)
    {
        if (!Valid(a_tid)) {
            return false;
        }
        std::string lower{ a_context };
        for (auto& c : lower) {
            c = static_cast<char>(std::tolower(static_cast<unsigned char>(c)));
        }
        std::scoped_lock guard{ lock };
        const auto& contexts = slots[a_tid].contexts;
        return std::find(contexts.begin(), contexts.end(), lower) != contexts.end();
    }

    std::string GetScene(std::int32_t a_tid)
    {
        if (!Valid(a_tid)) {
            return {};
        }
        std::scoped_lock guard{ lock };
        return slots[a_tid].scene;
    }

    std::vector<std::string> GetTags(std::int32_t a_tid)
    {
        if (!Valid(a_tid)) {
            return {};
        }
        std::scoped_lock guard{ lock };
        auto tags = slots[a_tid].tags;
        if (slots[a_tid].aggressive && std::none_of(tags.begin(), tags.end(), [](const std::string& t) { return Translation::IsAggressionTag(t); })) {
            tags.emplace_back("Aggressive");
        }
        return tags;
    }

    std::int32_t GetStage(std::int32_t a_tid)
    {
        if (!Valid(a_tid)) {
            return 0;
        }
        std::scoped_lock guard{ lock };
        return slots[a_tid].stage;
    }

    std::int32_t GetStageCount(std::int32_t a_tid)
    {
        if (!Valid(a_tid)) {
            return 0;
        }
        std::scoped_lock guard{ lock };
        const auto& slot = slots[a_tid];
        return slot.orgasms.empty() ? slot.stage + 1 : slot.stage;
    }

    std::int32_t GetOrgasmCount(std::int32_t a_tid, RE::Actor* a_actor)
    {
        if (!Valid(a_tid) || !a_actor) {
            return 0;
        }
        std::scoped_lock guard{ lock };
        const auto& orgasms = slots[a_tid].orgasms;
        const auto it = orgasms.find(a_actor->GetFormID());
        return it == orgasms.end() ? 0 : it->second;
    }

    void SetOrgasmCount(std::int32_t a_tid, RE::Actor* a_actor, std::int32_t a_count)
    {
        if (!Valid(a_tid) || !a_actor) {
            return;
        }
        std::scoped_lock guard{ lock };
        slots[a_tid].orgasms[a_actor->GetFormID()] = (std::max)(a_count, 0);
    }

    std::int32_t GetAggressorOrgasms(std::int32_t a_tid, bool a_max)
    {
        if (!Valid(a_tid)) {
            return 0;
        }
        std::scoped_lock guard{ lock };
        return a_max ? slots[a_tid].aggressorMax : slots[a_tid].aggressorMin;
    }

    void SetAggressorOrgasms(std::int32_t a_tid, bool a_max, std::int32_t a_value)
    {
        if (!Valid(a_tid)) {
            return;
        }
        std::scoped_lock guard{ lock };
        (a_max ? slots[a_tid].aggressorMax : slots[a_tid].aggressorMin) = a_value;
    }

    std::int32_t GetCumId(std::int32_t a_tid, std::int32_t a_position)
    {
        if (!Valid(a_tid)) {
            return -1;
        }
        bool vaginal = false;
        bool oral = false;
        bool anal = false;
        {
            std::scoped_lock guard{ lock };
            const auto& slot = slots[a_tid];
            if (a_position < 0 || a_position >= static_cast<std::int32_t>(slot.actors.size())) {
                return -1;
            }
            const auto handle = slot.actors[a_position];
            const auto found = std::find(slot.ostimActors.begin(), slot.ostimActors.end(), handle);
            if (found == slot.ostimActors.end()) {
                return -1;
            }
            const auto ostimIndex = static_cast<std::int32_t>(found - slot.ostimActors.begin());
            for (const auto& [action, target] : slot.targetedActions) {
                if (target != ostimIndex) {
                    continue;
                }
                vaginal |= Translation::ActionHasTag(action, "Vaginal");
                oral |= Translation::ActionHasTag(action, "Oral");
                anal |= Translation::ActionHasTag(action, "Anal");
            }
        }
        if (vaginal && oral && anal) {
            return 7;
        }
        if (oral && anal) {
            return 6;
        }
        if (vaginal && anal) {
            return 5;
        }
        if (vaginal && oral) {
            return 4;
        }
        if (anal) {
            return 3;
        }
        if (oral) {
            return 2;
        }
        if (vaginal) {
            return 1;
        }
        return -1;
    }

    std::int32_t GetSerial(std::int32_t a_tid)
    {
        if (!Valid(a_tid)) {
            return 0;
        }
        std::scoped_lock guard{ lock };
        return slots[a_tid].serial;
    }

    std::int32_t FindBySerial(std::int32_t a_serial)
    {
        if (a_serial <= 0) {
            return -1;
        }
        std::scoped_lock guard{ lock };
        for (std::int32_t i = 0; i < kSlots; ++i) {
            if (slots[i].serial == a_serial) {
                return i;
            }
        }
        return -1;
    }

    bool IsActorActive(RE::Actor* a_actor)
    {
        return ostim && a_actor && ostim->getActor(a_actor) != nullptr;
    }

    RE::TESQuest* GetQuest(std::int32_t a_tid)
    {
        if (!Valid(a_tid)) {
            return nullptr;
        }
        return RE::TESDataHandler::GetSingleton()->LookupForm<RE::TESQuest>(kQuestIds[a_tid], "SexLab.esm");
    }

    std::int32_t IdOf(const RE::TESQuest* a_quest)
    {
        if (!a_quest) {
            return -1;
        }
        for (std::int32_t i = 0; i < kSlots; ++i) {
            if (GetQuest(i) == a_quest) {
                return i;
            }
        }
        return -1;
    }

    void SetVar(std::int32_t a_tid, std::string_view a_key, std::string_view a_value)
    {
        if (!Valid(a_tid)) {
            return;
        }
        std::scoped_lock guard{ lock };
        if (a_value.empty()) {
            slots[a_tid].vars.erase(std::string{ a_key });
        } else {
            slots[a_tid].vars[std::string{ a_key }] = a_value;
        }
    }

    std::string GetVar(std::int32_t a_tid, std::string_view a_key)
    {
        if (!Valid(a_tid)) {
            return {};
        }
        std::scoped_lock guard{ lock };
        const auto it = slots[a_tid].vars.find(std::string{ a_key });
        return it != slots[a_tid].vars.end() ? it->second : std::string{};
    }

    std::vector<std::int32_t> Interactions(std::int32_t a_tid, RE::Actor* a_actor)
    {
        std::vector<std::int32_t> out;
        if (!Valid(a_tid) || !a_actor || !ostim) {
            return out;
        }
        std::int32_t ostimId = -1;
        std::int32_t index = -1;
        {
            std::scoped_lock guard{ lock };
            const auto& slot = slots[a_tid];
            if (!slot.active) {
                return out;
            }
            ostimId = slot.ostimId;
            for (std::size_t i = 0; i < slot.ostimActors.size(); ++i) {
                if (slot.ostimActors[i].get().get() == a_actor) {
                    index = static_cast<std::int32_t>(i);
                }
            }
        }
        auto* thread = ostimId >= 0 ? ostim->getThread(ostimId) : nullptr;
        auto* node = thread ? thread->getCurrentNode() : nullptr;
        if (!node || index < 0) {
            return out;
        }
        for (std::uint32_t i = 0; i < node->getActionCount(); ++i) {
            auto* action = node->getAction(i);
            auto* type = action ? action->getType() : nullptr;
            const char* id = type ? type->getActionID() : nullptr;
            const auto mapped = id ? Translation::InteractionFor(id) : std::nullopt;
            if (!mapped) {
                continue;
            }
            const auto actor = action->getActor(OStim::Role::ACTOR);
            const auto target = action->getActor(OStim::Role::TARGET);
            if (actor == index) {
                out.push_back(mapped->first);
                out.push_back(target);
            }
            if (target == index && target != actor) {
                out.push_back(mapped->second);
                out.push_back(actor);
            }
        }
        return out;
    }

    void BuilderSetVictim(std::int32_t a_tid, RE::Actor* a_actor)
    {
        if (!Valid(a_tid)) {
            return;
        }
        std::scoped_lock guard{ lock };
        slots[a_tid].pendingVictim = a_actor ? a_actor->GetHandle() : RE::ActorHandle{};
    }

    void RemoveHooks(std::int32_t a_tid, std::string_view a_hooks)
    {
        if (!Valid(a_tid)) {
            return;
        }
        const auto remove = SplitHooks(a_hooks);
        std::scoped_lock guard{ lock };
        auto& slot = slots[a_tid];
        for (auto* list : { &slot.hooks, &slot.pendingHooks }) {
            std::erase_if(*list, [&](const std::string& h) { return std::find(remove.begin(), remove.end(), h) != remove.end(); });
        }
    }

    std::string FurnitureType(RE::TESObjectREFR* a_ref)
    {
        if (!furniture || !a_ref) {
            return {};
        }
        auto* type = furniture->getType(static_cast<void*>(a_ref));
        const char* id = type ? type->getID() : nullptr;
        return id ? std::string{ id } : std::string{};
    }

    bool FurnitureIsA(RE::TESObjectREFR* a_ref, std::string_view a_type)
    {
        if (!furniture || !a_ref) {
            return false;
        }
        auto* type = furniture->getType(static_cast<void*>(a_ref));
        const std::string wanted{ a_type };
        return type && (wanted == type->getID() || type->isChildOf(wanted.c_str()));
    }

    namespace
    {
        // By an actor, or by a running scene (which doesn't sit actors on it, so the game sees it as free).
        bool FurnitureInUse(RE::TESObjectREFR* a_ref, const std::vector<void*>& a_byScenes)
        {
            using func_t = bool(RE::BSScript::IVirtualMachine*, RE::VMStackID, RE::TESObjectREFR*, bool);
            static REL::Relocation<func_t> isFurnitureInUse{ RELOCATION_ID(55661, 56192) };
            return std::ranges::find(a_byScenes, static_cast<void*>(a_ref)) != a_byScenes.end() || isFurnitureInUse(nullptr, 0, a_ref, false);
        }

        std::vector<void*> FurnitureOfScenes()
        {
            std::vector<std::int32_t> ids;
            {
                std::scoped_lock guard{ lock };
                for (const auto& slot : slots) {
                    if (slot.active && slot.ostimId >= 0) {
                        ids.push_back(slot.ostimId);
                    }
                }
            }
            std::vector<void*> out;
            for (const auto id : ids) {
                auto* thread = ostim->getThread(id);
                if (auto* ref = thread ? thread->getFurnitureObject() : nullptr) {
                    out.push_back(ref);
                }
            }
            return out;
        }

        RE::TESObjectREFR* NearestFurniture(RE::Actor* a_center, const std::string& a_type)
        {
            auto* tes = RE::TES::GetSingleton();
            if (!a_center || !tes || !furniture) {
                return nullptr;
            }
            RE::TESObjectREFR* best = nullptr;
            float bestDistance = 0.0f;
            const auto origin = a_center->GetPosition();
            const auto used = FurnitureOfScenes();
            // OStim's own search: any free object of the type, at most 96 units above or below.
            tes->ForEachReferenceInRange(a_center, 1500.0f, [&](RE::TESObjectREFR* a_ref) {
                if (a_ref && a_ref->GetBaseObject() && !a_ref->IsDisabled() && std::abs(a_ref->GetPositionZ() - origin.z) <= 96.0f && FurnitureIsA(a_ref, a_type)) {
                    const auto distance = a_ref->GetPosition().GetDistance(origin);
                    if ((!best || distance < bestDistance) && !FurnitureInUse(a_ref, used)) {
                        best = a_ref;
                        bestDistance = distance;
                    }
                }
                return RE::BSContainer::ForEachResult::kContinue;
            });
            return best;
        }
    }
}
