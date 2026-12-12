#include "ostim/Threads.h"

#include "ostim/Library.h"
#include "ostim/Reverse.h"
#include "ostim/Services.h"

#include "PluginInterface/Graph/GraphInterface.h"

#include <nlohmann/json.hpp>
#include <queue>

namespace Adapter
{
    namespace
    {
        std::recursive_mutex lock;
        std::atomic<std::uint32_t> undressMask{ kFullUndressMask };
        std::map<std::int32_t, std::unique_ptr<ThreadImpl>> threads;
        std::unordered_map<std::int32_t, std::int32_t> slToOStim;
        std::unordered_map<std::int32_t, std::vector<std::string>> pending;
        std::unordered_map<std::int32_t, std::int32_t> aliases;
        std::unordered_map<std::int32_t, std::string> requestedNodes;

        void DispatchStatic(const char* a_function, RE::BSScript::IFunctionArguments* a_args);
        std::int32_t nextID = 1;
        std::queue<std::int32_t> freeIDs;

        std::unordered_map<RE::FormID, std::chrono::steady_clock::time_point> lastClimax;
        std::unordered_map<RE::FormID, std::vector<std::pair<RE::FormID, std::uint32_t>>> strippedArmor;
        std::unordered_map<RE::FormID, std::vector<std::pair<RE::FormID, bool>>> strippedWeapons;

        std::vector<OStim::ThreadEventListener*> startListeners;
        std::vector<OStim::ThreadEventListener*> speedListeners;
        std::vector<OStim::ThreadEventListener*> nodeListeners;
        std::vector<OStim::ThreadEventListener*> stopListeners;
        std::vector<OStim::ThreadActorEventListener*> climaxListeners;

        std::int32_t AllocateID()
        {
            if (!freeIDs.empty()) {
                const auto id = freeIDs.front();
                freeIDs.pop();
                return id;
            }
            return nextID++;
        }

        void FreeID(std::int32_t a_id)
        {
            if (a_id > 0) {
                freeIDs.push(a_id);
            }
        }

        std::int32_t Resolve(std::int32_t a_id)
        {
            if (auto it = aliases.find(a_id); it != aliases.end()) {
                return it->second;
            }
            return a_id;
        }

        RE::TESForm* MainQuest()
        {
            auto* handler = RE::TESDataHandler::GetSingleton();
            return handler ? handler->LookupForm(0x801, "OStim.esp") : nullptr;
        }

        void SendModEvent(RE::TESForm* a_sender, const std::string& a_name, const std::string& a_str, float a_num)
        {
            SKSE::ModCallbackEvent event{ a_name.c_str(), a_str.c_str(), a_num, a_sender };
            SKSE::GetModCallbackEventSource()->SendEvent(&event);
        }

        void SendStart(ThreadImpl* a_thread)
        {
            auto* quest = MainQuest();
            if (a_thread->id == 0) {
                SendModEvent(quest, "ostim_prestart", "", 0.0f);
                SendModEvent(quest, "ostim_start", "", 0.0f);
            }
            SendModEvent(quest, "ostim_thread_start", "", static_cast<float>(a_thread->id));
        }

        void SendSceneChanged(ThreadImpl* a_thread)
        {
            auto* quest = MainQuest();
            const std::string scene = a_thread->node ? a_thread->node->Id() : "";
            if (a_thread->id == 0) {
                SendModEvent(quest, "ostim_scenechanged", scene, 0.0f);
                SendModEvent(quest, "ostim_scenechanged_" + scene, "", 0.0f);
            }
            SendModEvent(quest, "ostim_thread_scenechanged", scene, static_cast<float>(a_thread->id));
        }

        nlohmann::json ActorJson(RE::Actor* a_actor)
        {
            nlohmann::json out = nlohmann::json::object();
            const auto formID = a_actor ? a_actor->GetFormID() : 0;
            const auto* file = a_actor ? a_actor->GetFile(0) : nullptr;
            std::uint32_t local = formID & 0xFFFFFF;
            if ((formID >> 24) == 0xFE) {
                local &= 0xFFF;
            }
            out["mod"] = file ? file->GetFilename() : "";
            out["formid"] = std::format("{:x}", local);
            return out;
        }

        void SendEnd(ThreadImpl* a_thread)
        {
            nlohmann::json json = nlohmann::json::object();
            json["scene"] = a_thread->node ? a_thread->node->Id() : "";
            json["actors"] = nlohmann::json::array();
            for (auto& actor : a_thread->actors) {
                json["actors"].push_back(ActorJson(actor->Actor()));
            }
            json["metadata"] = a_thread->metadata;
            json["originator"] = "normal";
            const auto text = json.dump();

            auto* quest = MainQuest();
            if (a_thread->id == 0) {
                SendModEvent(quest, "ostim_end", text, -1.0f);
                SendModEvent(quest, "ostim_totalend", "", 0.0f);
            }
            SendModEvent(quest, "ostim_thread_end", text, static_cast<float>(a_thread->id));
        }

        template <class T, class... Args>
        void Notify(const std::vector<T*>& a_listeners, Args... a_args)
        {
            for (auto* listener : a_listeners) {
                listener->listen(a_args...);
            }
        }

        bool SameActors(const ThreadImpl& a_thread, const std::vector<RE::Actor*>& a_actors)
        {
            if (a_thread.actors.size() != a_actors.size()) {
                return false;
            }
            for (std::size_t i = 0; i < a_actors.size(); ++i) {
                if (a_thread.actors[i]->Actor() != a_actors[i]) {
                    return false;
                }
            }
            return true;
        }

        void Apply(SLState a_state)
        {
            const bool ending = a_state.type == "end";
            ThreadImpl* thread = nullptr;
            bool isNew = false;
            bool nodeChanged = false;
            {
                std::lock_guard guard{ lock };
                auto mapped = slToOStim.find(a_state.tid);
                if (ending) {
                    if (mapped == slToOStim.end()) {
                        return;
                    }
                    auto it = threads.find(mapped->second);
                    if (it == threads.end()) {
                        slToOStim.erase(mapped);
                        return;
                    }
                    thread = it->second.get();
                } else {
                    std::int32_t id;
                    if (mapped != slToOStim.end()) {
                        id = mapped->second;
                    } else {
                        auto* player = RE::PlayerCharacter::GetSingleton();
                        const bool hasPlayer = std::ranges::find(a_state.positions, player) != a_state.positions.end();
                        id = hasPlayer ? 0 : AllocateID();
                        if (hasPlayer) {
                            if (auto old = threads.find(0); old != threads.end()) {
                                slToOStim.erase(old->second->slTid);
                                threads.erase(old);
                            }
                        }
                        slToOStim[a_state.tid] = id;
                    }
                    auto& slot = threads[id];
                    if (!slot) {
                        slot = std::make_unique<ThreadImpl>(id, a_state.tid);
                        if (auto meta = pending.find(id); meta != pending.end()) {
                            slot->metadata = std::move(meta->second);
                            pending.erase(meta);
                        }
                        isNew = true;
                    }
                    thread = slot.get();
                    std::vector<std::size_t> order;
                    if (const auto* indexed = Library::Find(a_state.registry + "-1"); indexed && indexed->slOrder.size() == a_state.positions.size()) {
                        order = indexed->slOrder;
                    } else {
                        std::vector<bool> males;
                        for (auto* actor : a_state.positions) {
                            males.push_back(Reverse::HasSchlong(actor));
                        }
                        order = Reverse::OStimOrder(males);
                    }
                    std::vector<RE::Actor*> ordered;
                    for (auto index : order) {
                        ordered.push_back(a_state.positions[index]);
                    }
                    if (!SameActors(*thread, ordered)) {
                        thread->actors.clear();
                        for (auto* actor : ordered) {
                            thread->actors.push_back(std::make_unique<ThreadActorImpl>(actor));
                        }
                    }
                    thread->victims = a_state.victims;
                    thread->furniture = a_state.furniture;

                    if (!a_state.stageID.empty()) {
                        a_state.stage = Library::StageNumber(a_state.registry, a_state.stageID);
                    }
                    const auto nodeID = a_state.registry + "-" + std::to_string(std::max(a_state.stage, 1));
                    if (!thread->node || thread->node->Id() != Reverse::Lower(nodeID) || a_state.type != "stage") {
                        auto node = std::make_unique<NodeImpl>(nodeID, a_state.tags, a_state.positions, order, a_state.interactions);
                        node->furnitureType = a_state.furniture ? Services::FurnitureType(Services::FurnitureTypeOf(a_state.furniture)) : nullptr;
                        nodeChanged = !thread->node || thread->node->Id() != node->Id();
                        thread->node = node.get();
                        thread->nodes.push_back(std::move(node));
                    }
                }
            }

            if (ending) {
                Notify(stopListeners, static_cast<OStim::Thread*>(thread));
                SendEnd(thread);
                std::lock_guard guard{ lock };
                const auto id = thread->id;
                slToOStim.erase(thread->slTid);
                for (auto it = aliases.begin(); it != aliases.end();) {
                    if (it->second == id) {
                        FreeID(it->first);
                        it = aliases.erase(it);
                    } else {
                        ++it;
                    }
                }
                threads.erase(id);
                FreeID(id);
                return;
            }

            if (isNew) {
                Notify(startListeners, static_cast<OStim::Thread*>(thread));
                SendStart(thread);
                Notify(nodeListeners, static_cast<OStim::Thread*>(thread));
                SendSceneChanged(thread);
                std::string requested;
                {
                    std::lock_guard guard{ lock };
                    if (auto it = requestedNodes.find(thread->id); it != requestedNodes.end()) {
                        requested = Reverse::Lower(it->second);
                        requestedNodes.erase(it);
                    }
                }
                if (!requested.empty() && thread->node && requested != thread->node->Id() && Library::Find(requested)) {
                    std::int32_t id = thread->id;
                    DispatchStatic("GoToScene", RE::MakeFunctionArguments(std::move(id), std::string{ requested }));
                }
            } else if (nodeChanged) {
                Notify(nodeListeners, static_cast<OStim::Thread*>(thread));
                SendSceneChanged(thread);
            }
        }

        void Climax(std::int32_t a_tid, RE::Actor* a_actor)
        {
            ThreadImpl* thread = nullptr;
            ThreadActorImpl* threadActor = nullptr;
            std::int32_t index = -1;
            {
                std::lock_guard guard{ lock };
                auto mapped = slToOStim.find(a_tid);
                if (mapped == slToOStim.end()) {
                    return;
                }
                auto it = threads.find(mapped->second);
                if (it == threads.end()) {
                    return;
                }
                thread = it->second.get();
                for (std::size_t i = 0; i < thread->actors.size(); ++i) {
                    if (thread->actors[i]->Actor() == a_actor) {
                        threadActor = thread->actors[i].get();
                        index = static_cast<std::int32_t>(i);
                    }
                }
                if (!threadActor) {
                    return;
                }
                const auto now = std::chrono::steady_clock::now();
                auto& last = lastClimax[a_actor->GetFormID()];
                if (now - last < std::chrono::seconds(2)) {
                    return;
                }
                last = now;
                ++threadActor->timesClimaxed;
                thread->lastClimax = a_actor;
            }

            for (auto* listener : climaxListeners) {
                listener->listen(thread, threadActor);
            }
            const std::string scene = thread->node ? thread->node->Id() : "";
            if (thread->id == 0) {
                SendModEvent(a_actor, "ostim_orgasm", scene, static_cast<float>(index));
            }
            SendModEvent(a_actor, "ostim_actor_orgasm", scene, static_cast<float>(thread->id));
        }

        void DispatchStatic(const char* a_function, RE::BSScript::IFunctionArguments* a_args)
        {
            auto* vm = RE::BSScript::Internal::VirtualMachine::GetSingleton();
            RE::BSTSmartPointer<RE::BSScript::IStackCallbackFunctor> callback;
            if (vm) {
                vm->DispatchStaticCall("FUOStimBridge", a_function, a_args, callback);
            }
        }

        bool NoStrip(RE::TESObjectARMO* a_armor)
        {
            return a_armor->HasKeywordString("SexLabNoStrip") || a_armor->HasKeywordString("OStimNoStrip");
        }

        void Undress(RE::Actor* a_actor, std::uint32_t a_mask)
        {
            auto* manager = RE::ActorEquipManager::GetSingleton();
            auto& list = strippedArmor[a_actor->GetFormID()];
            for (std::uint32_t bit = 0; bit < 32; ++bit) {
                if (!(a_mask & (1u << bit))) {
                    continue;
                }
                auto* armor = a_actor->GetWornArmor(static_cast<RE::BGSBipedObjectForm::BipedObjectSlot>(1u << bit));
                if (!armor || NoStrip(armor)) {
                    continue;
                }
                const auto slots = static_cast<std::uint32_t>(armor->GetSlotMask().underlying());
                manager->UnequipObject(a_actor, armor, nullptr, 1, nullptr, true, false, false);
                if (std::ranges::none_of(list, [&](auto& e) { return e.first == armor->GetFormID(); })) {
                    list.emplace_back(armor->GetFormID(), slots);
                }
            }
        }

        void Redress(RE::Actor* a_actor, std::uint32_t a_mask)
        {
            auto* manager = RE::ActorEquipManager::GetSingleton();
            auto it = strippedArmor.find(a_actor->GetFormID());
            if (it == strippedArmor.end()) {
                return;
            }
            auto& list = it->second;
            for (auto e = list.begin(); e != list.end();) {
                if (!(e->second & a_mask)) {
                    ++e;
                    continue;
                }
                if (auto* armor = RE::TESForm::LookupByID<RE::TESObjectARMO>(e->first)) {
                    manager->EquipObject(a_actor, armor, nullptr, 1, nullptr, true, false, false);
                }
                e = list.erase(e);
            }
        }

        void RemoveWeapons(RE::Actor* a_actor)
        {
            auto* manager = RE::ActorEquipManager::GetSingleton();
            auto& list = strippedWeapons[a_actor->GetFormID()];
            for (bool left : { false, true }) {
                auto* object = a_actor->GetEquippedObject(left);
                auto* bound = object ? object->As<RE::TESBoundObject>() : nullptr;
                if (!bound || bound->Is(RE::FormType::Spell)) {
                    continue;
                }
                manager->UnequipObject(a_actor, bound, nullptr, 1, nullptr, true, false, false);
                list.emplace_back(bound->GetFormID(), left);
            }
        }

        void AddWeapons(RE::Actor* a_actor)
        {
            auto* manager = RE::ActorEquipManager::GetSingleton();
            auto it = strippedWeapons.find(a_actor->GetFormID());
            if (it == strippedWeapons.end()) {
                return;
            }
            for (auto& [formID, left] : it->second) {
                if (auto* bound = RE::TESForm::LookupByID<RE::TESBoundObject>(formID)) {
                    manager->EquipObject(a_actor, bound, nullptr, 1, nullptr, true, false, false);
                }
            }
            strippedWeapons.erase(it);
        }

        template <class F>
        void OnActor(RE::Actor* a_actor, F a_work)
        {
            if (!a_actor) {
                return;
            }
            const auto handle = a_actor->GetHandle();
            SKSE::GetTaskInterface()->AddTask([handle, a_work]() {
                if (auto actor = handle.get()) {
                    std::lock_guard guard{ lock };
                    a_work(actor.get());
                }
            });
        }

        class ThreadBuilderImpl : public OStim::ThreadBuilder
        {
        public:
            ThreadBuilderImpl(uint32_t a_count, void** a_actors)
            {
                for (uint32_t i = 0; i < a_count; ++i) {
                    actors.push_back(static_cast<RE::Actor*>(a_actors[i]));
                }
            }

            void setDominantActors(uint32_t a_count, void** a_actors) override
            {
                dominants.clear();
                for (uint32_t i = 0; i < a_count; ++i) {
                    dominants.push_back(static_cast<RE::Actor*>(a_actors[i]));
                }
            }
            void setFurniture(void* a_furniture) override { furniture = static_cast<RE::TESObjectREFR*>(a_furniture); }
            void setDuration(int32_t) override {}
            void setStartingNode(OStim::Node* a_node) override { setStartingNode(a_node ? a_node->getNodeID() : nullptr); }
            void setStartingNode(const char* a_node) override { node = a_node ? a_node : ""; }
            void addStartingNode(OStim::Node* a_node, int32_t, bool) override { addStartingNode(a_node ? a_node->getNodeID() : nullptr, 0, false); }
            void addStartingNode(const char* a_node, int32_t, bool) override
            {
                if (node.empty() && a_node) {
                    node = a_node;
                }
            }
            void setStartingSequence(const char*) override {}
            void concatStartingSequence(const char*, bool) override {}
            void endAfterSequence() override {}
            void undressActors() override {}
            void noAutoMode() override {}
            void noPlayerControl() override {}
            void noUndressing() override {}
            void noFurniture() override { allowFurniture = false; }
            void setMetadataCSV(const char* a_metadata) override
            {
                metadata.clear();
                std::string_view rest{ a_metadata ? a_metadata : "" };
                while (!rest.empty()) {
                    const auto comma = rest.find(',');
                    auto item = rest.substr(0, comma);
                    while (!item.empty() && item.front() == ' ') {
                        item.remove_prefix(1);
                    }
                    while (!item.empty() && item.back() == ' ') {
                        item.remove_suffix(1);
                    }
                    if (!item.empty()) {
                        metadata.push_back(Reverse::Lower(item));
                    }
                    rest = comma == std::string_view::npos ? std::string_view{} : rest.substr(comma + 1);
                }
            }
            int32_t start() override
            {
                const auto id = StartThread(actors, dominants, allowFurniture, furniture, node, std::move(metadata));
                delete this;
                return id;
            }
            void cancel() override { delete this; }
            bool setStartingNodeSafe(OStim::Node* a_node) override
            {
                setStartingNode(a_node);
                return a_node != nullptr;
            }
            bool setStartingNodeSafe(const char* a_node) override
            {
                setStartingNode(a_node);
                return a_node && *a_node;
            }
            bool addStartingNodeSafe(OStim::Node* a_node, int32_t a_duration, bool a_navigate) override
            {
                addStartingNode(a_node, a_duration, a_navigate);
                return a_node != nullptr;
            }
            bool addStartingNodeSafe(const char* a_node, int32_t a_duration, bool a_navigate) override
            {
                addStartingNode(a_node, a_duration, a_navigate);
                return a_node && *a_node;
            }

        private:
            std::vector<RE::Actor*> actors;
            std::vector<RE::Actor*> dominants;
            RE::TESObjectREFR* furniture = nullptr;
            bool allowFurniture = true;
            std::string node;
            std::vector<std::string> metadata;
        };

        class ThreadInterfaceImpl : public OStim::ThreadInterface
        {
        public:
            uint32_t getVersion() override { return SKSE::PluginDeclaration::GetSingleton()->GetVersion().pack(); }
            OStim::Thread* getThread(int32_t a_id) override { return FindThread(a_id); }
            void registerThreadStartListener(OStim::ThreadEventListener* a_listener) override { Register(startListeners, a_listener); }
            void registerSpeedChangedListener(OStim::ThreadEventListener* a_listener) override { Register(speedListeners, a_listener); }
            void registerNodeChangedListener(OStim::ThreadEventListener* a_listener) override { Register(nodeListeners, a_listener); }
            void registerClimaxListener(OStim::ThreadActorEventListener* a_listener) override { Register(climaxListeners, a_listener); }
            void registerThreadStopListener(OStim::ThreadEventListener* a_listener) override { Register(stopListeners, a_listener); }
            OStim::ThreadBuilder* createThreadBuilder(uint32_t a_count, void** a_actors) override { return new ThreadBuilderImpl(a_count, a_actors); }
            OStim::ThreadActor* getActor(void* a_gameActor) override
            {
                std::lock_guard guard{ lock };
                for (auto& [id, thread] : threads) {
                    for (auto& actor : thread->actors) {
                        if (actor->Actor() == a_gameActor) {
                            return actor.get();
                        }
                    }
                }
                return nullptr;
            }

        private:
            template <class T>
            static void Register(std::vector<T*>& a_list, T* a_listener)
            {
                if (a_listener && std::ranges::find(a_list, a_listener) == a_list.end()) {
                    a_list.push_back(a_listener);
                }
            }
        };

        class GraphInterfaceImpl : public OStim::GraphInterface
        {
        public:
            uint32_t getVersion() override { return SKSE::PluginDeclaration::GetSingleton()->GetVersion().pack(); }
            OStim::ActionTag* getActionTag(const char* a_id) override { return a_id ? GetActionTag(a_id) : nullptr; }
            OStim::ActionType* getActionType(const char* a_id) override { return a_id ? GetActionType(a_id) : nullptr; }
        };

        class InterfaceMapImpl : public OStim::InterfaceMap
        {
        public:
            InterfaceMapImpl()
            {
                interfaces.emplace_back(OStim::ThreadInterface::NAME, &threadInterface);
                interfaces.emplace_back(OStim::GraphInterface::NAME, &graphInterface);
                interfaces.emplace_back("Furniture", Services::FurnitureInterface());
                interfaces.emplace_back("Settings", Services::SettingInterface());
                interfaces.emplace_back("SexToys", Services::SexToyInterface());
            }

            OStim::PluginInterface* queryInterface(const char* a_name) override
            {
                for (auto& [name, value] : interfaces) {
                    if (a_name && _stricmp(name.c_str(), a_name) == 0) {
                        return value;
                    }
                }
                return nullptr;
            }
            bool addInterface(const char* a_name, OStim::PluginInterface* a_interface) override
            {
                if (!a_name || queryInterface(a_name)) {
                    return false;
                }
                interfaces.emplace_back(a_name, a_interface);
                return true;
            }
            OStim::PluginInterface* removeInterface(const char* a_name) override
            {
                for (auto it = interfaces.begin(); it != interfaces.end(); ++it) {
                    if (a_name && _stricmp(it->first.c_str(), a_name) == 0) {
                        auto* value = it->second;
                        interfaces.erase(it);
                        return value;
                    }
                }
                return nullptr;
            }

        private:
            ThreadInterfaceImpl threadInterface;
            GraphInterfaceImpl graphInterface;
            std::vector<std::pair<std::string, OStim::PluginInterface*>> interfaces;
        };
    }

    void UndressActor(RE::Actor* a_actor, std::uint32_t a_mask) { OnActor(a_actor, [a_mask](RE::Actor* a) { Undress(a, a_mask); }); }
    void RedressActor(RE::Actor* a_actor, std::uint32_t a_mask) { OnActor(a_actor, [a_mask](RE::Actor* a) { Redress(a, a_mask); }); }
    void RemoveActorWeapons(RE::Actor* a_actor) { OnActor(a_actor, [](RE::Actor* a) { RemoveWeapons(a); }); }
    void AddActorWeapons(RE::Actor* a_actor) { OnActor(a_actor, [](RE::Actor* a) { AddWeapons(a); }); }

    std::uint32_t GetUndressMask() { return undressMask; }
    void SetUndressMask(std::uint32_t a_mask) { undressMask = a_mask; }

    OStim::FurnitureType* ThreadImpl::getFurnitureType()
    {
        return furniture ? Services::FurnitureType(Services::FurnitureTypeOf(furniture)) : nullptr;
    }

    void ThreadActorImpl::undress() { UndressActor(actor, GetUndressMask()); }
    void ThreadActorImpl::undressPartial(uint32_t a_slotmask) { UndressActor(actor, a_slotmask); }
    void ThreadActorImpl::removeWeapons() { RemoveActorWeapons(actor); }
    void ThreadActorImpl::redress() { RedressActor(actor, 0xFFFFFFFF); }
    void ThreadActorImpl::redressPartial(uint32_t a_slotmask) { RedressActor(actor, a_slotmask); }
    void ThreadActorImpl::addWeapons() { AddActorWeapons(actor); }

    std::recursive_mutex& Lock() { return lock; }

    ThreadActorImpl* FindThreadActor(RE::Actor* a_actor)
    {
        std::lock_guard guard{ lock };
        for (auto& [id, thread] : threads) {
            for (auto& actor : thread->actors) {
                if (actor->Actor() == a_actor) {
                    return actor.get();
                }
            }
        }
        return nullptr;
    }

    std::string RegistryOf(std::string_view a_sceneID)
    {
        std::string registry{ a_sceneID };
        if (const auto dash = registry.rfind('-'); dash != std::string::npos && dash + 1 < registry.size() &&
                                                   std::all_of(registry.begin() + dash + 1, registry.end(), [](char c) { return std::isdigit(static_cast<unsigned char>(c)); })) {
            registry.resize(dash);
        }
        return registry;
    }

    std::int32_t StageOf(std::string_view a_sceneID)
    {
        const auto registry = RegistryOf(a_sceneID);
        if (registry.size() == a_sceneID.size()) {
            return 0;
        }
        return std::atoi(std::string{ a_sceneID.substr(registry.size() + 1) }.c_str());
    }

    void ThreadImpl::forEachThreadActor(OStim::ThreadActorVisitor* a_visitor)
    {
        for (auto& actor : actors) {
            if (!a_visitor->visit(actor.get())) {
                break;
            }
        }
    }

    OStim::InterfaceMap* GetInterfaceMap()
    {
        static InterfaceMapImpl map;
        return &map;
    }

    void OnSLEvent(SLState a_state)
    {
        SKSE::GetTaskInterface()->AddTask([state = std::move(a_state)]() mutable { Apply(std::move(state)); });
    }

    void OnSLClimax(std::int32_t a_tid, RE::Actor* a_actor)
    {
        if (!a_actor) {
            return;
        }
        SKSE::GetTaskInterface()->AddTask([a_tid, a_actor]() { Climax(a_tid, a_actor); });
    }

    void OnStartBound(std::int32_t a_ostimID, std::int32_t a_tid)
    {
        SKSE::GetTaskInterface()->AddTask([a_ostimID, a_tid]() {
            std::lock_guard guard{ lock };
            if (a_tid < 0) {
                pending.erase(a_ostimID);
                requestedNodes.erase(a_ostimID);
                FreeID(a_ostimID);
                logger::info("OStim thread {}: SexLab could not start the scene", a_ostimID);
                return;
            }
            if (auto mapped = slToOStim.find(a_tid); mapped != slToOStim.end() && mapped->second != a_ostimID) {
                aliases[a_ostimID] = mapped->second;
                if (auto meta = pending.find(a_ostimID); meta != pending.end()) {
                    if (auto thread = threads.find(mapped->second); thread != threads.end()) {
                        thread->second->metadata = std::move(meta->second);
                    }
                    pending.erase(meta);
                }
                return;
            }
            slToOStim[a_tid] = a_ostimID;
            logger::info("OStim thread {} is SexLab thread {}", a_ostimID, a_tid);
        });
    }

    void Reset()
    {
        std::lock_guard guard{ lock };
        threads.clear();
        slToOStim.clear();
        pending.clear();
        aliases.clear();
        requestedNodes.clear();
        nextID = 1;
        freeIDs = {};
        lastClimax.clear();
        strippedArmor.clear();
        strippedWeapons.clear();
    }

    ThreadImpl* FindThread(std::int32_t a_id)
    {
        std::lock_guard guard{ lock };
        auto it = threads.find(Resolve(a_id));
        return it != threads.end() ? it->second.get() : nullptr;
    }

    std::int32_t FindThreadOf(RE::Actor* a_actor)
    {
        std::lock_guard guard{ lock };
        for (auto& [id, thread] : threads) {
            for (auto& actor : thread->actors) {
                if (actor->Actor() == a_actor) {
                    return id;
                }
            }
        }
        return -1;
    }

    std::vector<std::int32_t> ThreadIDs()
    {
        std::lock_guard guard{ lock };
        std::vector<std::int32_t> out;
        for (auto& [id, thread] : threads) {
            out.push_back(id);
        }
        return out;
    }

    bool IsRunning(std::int32_t a_id)
    {
        std::lock_guard guard{ lock };
        const auto id = Resolve(a_id);
        return threads.contains(id) || pending.contains(id);
    }

    std::int32_t StartThread(const std::vector<RE::Actor*>& a_actors, const std::vector<RE::Actor*>& a_dominants, bool a_allowFurniture,
        RE::TESObjectREFR* a_furniture, std::string_view a_startingNode, std::vector<std::string> a_metadata)
    {
        if (a_actors.empty() || std::ranges::find(a_actors, nullptr) != a_actors.end()) {
            return -1;
        }
        std::int32_t id;
        {
            std::lock_guard guard{ lock };
            const bool hasPlayer = std::ranges::find(a_actors, RE::PlayerCharacter::GetSingleton()) != a_actors.end();
            if (hasPlayer) {
                if (threads.contains(0) || pending.contains(0)) {
                    return -1;
                }
                id = 0;
            } else {
                id = AllocateID();
            }
            pending[id] = std::move(a_metadata);
            if (!a_startingNode.empty()) {
                requestedNodes[id] = std::string{ a_startingNode };
            } else {
                requestedNodes.erase(id);
            }
        }

        const auto registry = RegistryOf(a_startingNode);

        std::vector<RE::Actor*> actors = a_actors;
        std::vector<RE::Actor*> dominants = a_dominants;
        SKSE::GetTaskInterface()->AddTask([id, actors, dominants, a_allowFurniture, a_furniture, registry]() mutable {
            auto* args = RE::MakeFunctionArguments(std::move(id), std::move(actors), std::move(dominants), std::move(a_allowFurniture),
                std::move(a_furniture), std::string{ registry });
            DispatchStatic("StartScene", args);
        });
        return id;
    }

    void StopThread(std::int32_t a_id)
    {
        std::int32_t tid = -1;
        {
            std::lock_guard guard{ lock };
            const auto id = Resolve(a_id);
            if (auto it = threads.find(id); it != threads.end()) {
                tid = it->second->slTid;
            } else {
                for (auto& [slTid, ostimID] : slToOStim) {
                    if (ostimID == id) {
                        tid = slTid;
                    }
                }
            }
            if (tid < 0) {
                return;
            }
        }
        SKSE::GetTaskInterface()->AddTask([tid]() mutable { DispatchStatic("EndScene", RE::MakeFunctionArguments(std::move(tid))); });
    }
}
