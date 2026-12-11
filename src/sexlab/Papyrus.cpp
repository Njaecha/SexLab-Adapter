#include "sexlab/Papyrus.h"

#include "sexlab/Requests.h"
#include "sexlab/Actors.h"
#include "sexlab/Threads.h"
#include "sexlab/Translation.h"

namespace Papyrus
{
    namespace
    {
        using RE::BSScript::TypeInfo;
        using RawType = TypeInfo::RawType;
        constexpr auto kClass = "SexLabInterface";

        std::string Lower(std::string_view a_str)
        {
            std::string out{ a_str };
            for (auto& c : out) {
                c = static_cast<char>(std::tolower(static_cast<unsigned char>(c)));
            }
            return out;
        }

        class ProxyFunction : public RE::BSScript::NF_util::NativeFunctionBase
        {
        public:
            using IdFn = std::function<std::int32_t(const RE::BSScript::StackFrame&, std::uint32_t)>;

            ProxyFunction(const char* a_name, std::vector<std::pair<const char*, RawType>> a_params,
                RE::BSTSmartPointer<RE::BSScript::ObjectTypeInfo> a_animType, IdFn a_id) :
                NativeFunctionBase(a_name, kClass, true, static_cast<std::uint16_t>(a_params.size())),
                _animType(std::move(a_animType)),
                _id(std::move(a_id))
            {
                for (std::size_t i = 0; i < a_params.size(); ++i) {
                    _descTable.entries[i].first = a_params[i].first;
                    _descTable.entries[i].second.SetType(a_params[i].second);
                }
                _retType = static_cast<RawType>(reinterpret_cast<std::size_t>(_animType.get()));
            }

            bool HasStub() const override { return true; }

            bool MarshallAndDispatch(RE::BSScript::Variable&, RE::BSScript::Internal::VirtualMachine& a_vm, RE::VMStackID,
                RE::BSScript::Variable& a_result, const RE::BSScript::StackFrame& a_frame) const override
            {
                const auto id = _id(a_frame, a_frame.GetPageForFrame());
                RE::BSTSmartPointer<RE::BSScript::Object> object;
                if (id == 0 || !a_vm.CreateObject("sslBaseAnimation", object) || !object) {
                    a_result.SetNone();
                    return true;
                }
                if (auto* property = object->GetProperty("RequestID")) {
                    property->SetSInt(id);
                }
                a_result.SetObject(object);
                return true;
            }

        private:
            RE::BSTSmartPointer<RE::BSScript::ObjectTypeInfo> _animType;
            IdFn _id;
        };

        std::int32_t ThreadProxyId(std::int32_t a_tid)
        {
            const auto serial = Threads::GetSerial(a_tid);
            return serial > 0 ? -serial : 0;
        }

        std::vector<std::string> ProxyTagList(std::int32_t a_id)
        {
            if (a_id > 0) {
                const auto request = Requests::Get(a_id);
                return request ? request->tags : std::vector<std::string>{};
            }
            if (a_id < 0) {
                const auto tid = Threads::FindBySerial(-a_id);
                return tid >= 0 ? Threads::GetTags(tid) : std::vector<std::string>{};
            }
            return {};
        }

        bool Contains(const std::vector<std::string>& a_tags, std::string_view a_tag)
        {
            const auto wanted = Lower(a_tag);
            return std::any_of(a_tags.begin(), a_tags.end(), [&](const std::string& t) { return Lower(t) == wanted; });
        }

        std::vector<std::string> SceneQuery(RE::StaticFunctionTag*, std::int32_t a_request, bool a_hasVictim)
        {
            const auto request = Requests::Get(a_request).value_or(Requests::Request{});
            std::vector<std::string> out;
            for (const auto& q : Translation::BuildQueries(request, a_hasVictim)) {
                out.push_back(q.anySceneTag);
                out.push_back(q.allSceneTags);
                out.push_back(q.sceneTagBlacklist);
                out.push_back(q.anyActionType);
                out.push_back(q.allActionTypes);
                out.push_back(q.actionBlacklistTypes);
            }
            return out;
        }

        std::int32_t StartThread(RE::StaticFunctionTag*, std::vector<RE::Actor*> a_positions, std::vector<RE::Actor*> a_actors, RE::Actor* a_victim, RE::BSFixedString a_scene, bool a_allowBed, RE::BSFixedString a_hooks, std::int32_t a_request, std::int32_t a_reserved)
        {
            std::erase(a_positions, nullptr);
            std::erase(a_actors, nullptr);
            return Threads::Start(a_positions, a_actors, a_victim, a_scene.c_str(), a_allowBed, a_hooks.c_str(), a_request, a_reserved);
        }

        std::int32_t ReserveThread(RE::StaticFunctionTag*, float a_timeout) { return Threads::Reserve(a_timeout); }
        void ReleaseThread(RE::StaticFunctionTag*, std::int32_t a_tid) { Threads::Release(a_tid); }
        std::int32_t BuilderAddActor(RE::StaticFunctionTag*, std::int32_t a_tid, RE::Actor* a_actor, bool a_victim) { return Threads::BuilderAddActor(a_tid, a_actor, a_victim); }
        void BuilderSetRequest(RE::StaticFunctionTag*, std::int32_t a_tid, std::int32_t a_request, bool a_onlyIfUnset) { Threads::BuilderSetRequest(a_tid, a_request, a_onlyIfUnset); }
        void BuilderAddHooks(RE::StaticFunctionTag*, std::int32_t a_tid, RE::BSFixedString a_hooks) { Threads::BuilderAddHooks(a_tid, a_hooks.c_str()); }
        void BuilderSetAllowBed(RE::StaticFunctionTag*, std::int32_t a_tid, bool a_allow) { Threads::BuilderSetAllowBed(a_tid, a_allow); }
        void BuilderReset(RE::StaticFunctionTag*, std::int32_t a_tid) { Threads::BuilderReset(a_tid); }
        std::vector<RE::Actor*> BuilderActors(RE::StaticFunctionTag*, std::int32_t a_tid) { return Threads::GetBuilder(a_tid).actors; }
        RE::Actor* BuilderVictim(RE::StaticFunctionTag*, std::int32_t a_tid) { return Threads::GetBuilder(a_tid).victim; }
        std::int32_t BuilderRequest(RE::StaticFunctionTag*, std::int32_t a_tid) { return Threads::GetBuilder(a_tid).request; }
        bool BuilderAllowBed(RE::StaticFunctionTag*, std::int32_t a_tid) { return Threads::GetBuilder(a_tid).allowBed; }
        RE::BSFixedString BuilderHooks(RE::StaticFunctionTag*, std::int32_t a_tid) { return Threads::GetBuilder(a_tid).hooks; }

        std::vector<RE::Actor*> ThreadActors(RE::StaticFunctionTag*, std::int32_t a_tid) { return Threads::GetActors(a_tid); }
        RE::Actor* ThreadVictim(RE::StaticFunctionTag*, std::int32_t a_tid) { return Threads::GetVictim(a_tid); }

        std::vector<RE::Actor*> ThreadVictims(RE::StaticFunctionTag*, std::int32_t a_tid)
        {
            auto* victim = Threads::GetVictim(a_tid);
            return victim ? std::vector<RE::Actor*>{ victim } : std::vector<RE::Actor*>{};
        }

        std::vector<std::string> ThreadHooks(RE::StaticFunctionTag*, std::int32_t a_tid) { return Threads::GetHooks(a_tid); }
        bool ThreadHasPlayer(RE::StaticFunctionTag*, std::int32_t a_tid) { return Threads::HasPlayer(a_tid); }
        bool ThreadIsAggressive(RE::StaticFunctionTag*, std::int32_t a_tid) { return Threads::IsAggressive(a_tid); }
        bool ThreadHasContext(RE::StaticFunctionTag*, std::int32_t a_tid, RE::BSFixedString a_context) { return Threads::HasContext(a_tid, a_context.c_str()); }
        RE::BSFixedString ThreadScene(RE::StaticFunctionTag*, std::int32_t a_tid) { return Threads::GetScene(a_tid); }
        std::vector<std::string> ThreadTags(RE::StaticFunctionTag*, std::int32_t a_tid) { return Threads::GetTags(a_tid); }
        bool ThreadHasTag(RE::StaticFunctionTag*, std::int32_t a_tid, RE::BSFixedString a_tag) { return Contains(Threads::GetTags(a_tid), a_tag.c_str()); }
        RE::TESQuest* ThreadQuest(RE::StaticFunctionTag*, std::int32_t a_tid) { return Threads::GetQuest(a_tid); }
        std::int32_t ThreadIdOf(RE::StaticFunctionTag*, RE::TESQuest* a_quest) { return Threads::IdOf(a_quest); }
        bool IsActorActive(RE::StaticFunctionTag*, RE::Actor* a_actor) { return Threads::IsActorActive(a_actor); }

        RE::BSFixedString ProxyName(RE::StaticFunctionTag*, std::int32_t a_id)
        {
            if (a_id < 0) {
                const auto tid = Threads::FindBySerial(-a_id);
                return tid >= 0 ? Threads::GetScene(tid) : std::string{};
            }
            std::string name;
            for (const auto& tag : ProxyTagList(a_id)) {
                if (!name.empty()) {
                    name += ',';
                }
                name += tag;
            }
            return name;
        }

        std::vector<std::string> ProxyTags(RE::StaticFunctionTag*, std::int32_t a_id) { return ProxyTagList(a_id); }
        bool ProxyHasTag(RE::StaticFunctionTag*, std::int32_t a_id, RE::BSFixedString a_tag) { return Contains(ProxyTagList(a_id), a_tag.c_str()); }

        std::int32_t ProxyThread(std::int32_t a_id)
        {
            return a_id < 0 ? Threads::FindBySerial(-a_id) : -1;
        }

        std::int32_t ThreadStage(RE::StaticFunctionTag*, std::int32_t a_tid) { return Threads::GetStage(a_tid); }
        std::int32_t ThreadStageCount(RE::StaticFunctionTag*, std::int32_t a_tid) { return Threads::GetStageCount(a_tid); }
        std::int32_t ThreadCum(RE::StaticFunctionTag*, std::int32_t a_tid, std::int32_t a_position) { return Threads::GetCumId(a_tid, a_position); }

        std::int32_t ProxyStageCount(RE::StaticFunctionTag*, std::int32_t a_id)
        {
            const auto tid = ProxyThread(a_id);
            return tid >= 0 ? Threads::GetStageCount(tid) : 1;
        }

        std::int32_t ProxyCum(RE::StaticFunctionTag*, std::int32_t a_id, std::int32_t a_position)
        {
            const auto tid = ProxyThread(a_id);
            return tid >= 0 ? Threads::GetCumId(tid, a_position) : -1;
        }

        std::int32_t OrgasmCount(RE::StaticFunctionTag*, std::int32_t a_tid, RE::Actor* a_actor) { return Threads::GetOrgasmCount(a_tid, a_actor); }
        void SetOrgasmCount(RE::StaticFunctionTag*, std::int32_t a_tid, RE::Actor* a_actor, std::int32_t a_count) { Threads::SetOrgasmCount(a_tid, a_actor, a_count); }
        std::int32_t AggressorOrgasms(RE::StaticFunctionTag*, std::int32_t a_tid, bool a_max) { return Threads::GetAggressorOrgasms(a_tid, a_max); }
        void SetAggressorOrgasms(RE::StaticFunctionTag*, std::int32_t a_tid, bool a_max, std::int32_t a_value) { Threads::SetAggressorOrgasms(a_tid, a_max, a_value); }

        std::int32_t Gender(RE::StaticFunctionTag*, RE::Actor* a_actor) { return Actors::Gender(a_actor); }
        std::int32_t ThreadOfActor(RE::StaticFunctionTag*, RE::Actor* a_actor) { return Threads::FindByActor(a_actor); }
        bool ThreadBusy(RE::StaticFunctionTag*, std::int32_t a_tid) { return Threads::IsBusy(a_tid); }
        bool ThreadRunning(RE::StaticFunctionTag*, std::int32_t a_tid) { return Threads::IsRunning(a_tid); }
        std::int32_t ThreadRequest(RE::StaticFunctionTag*, std::int32_t a_tid) { return Threads::GetRequest(a_tid); }
        std::int32_t ThreadOStimId(RE::StaticFunctionTag*, std::int32_t a_tid) { return Threads::GetOStimId(a_tid); }
        std::vector<RE::Actor*> ThreadOStimActors(RE::StaticFunctionTag*, std::int32_t a_tid) { return Threads::GetOStimActors(a_tid); }
        RE::BSFixedString RaceKey(RE::StaticFunctionTag*, RE::TESRace* a_race) { return Actors::GetRaceKey(a_race); }

        std::vector<RE::Actor*> FindActors(RE::StaticFunctionTag*, RE::TESObjectREFR* a_center, float a_radius, std::int32_t a_gender, std::vector<RE::Actor*> a_ignore, RE::BSFixedString a_raceKey, RE::TESFaction* a_faction, bool a_hasFaction, std::int32_t a_slotMask, bool a_hasWornForm)
        {
            Actors::Filter filter;
            filter.center = a_center;
            filter.radius = a_radius;
            filter.gender = a_gender;
            filter.ignore = std::move(a_ignore);
            filter.raceKey = a_raceKey.c_str();
            filter.faction = a_faction;
            filter.hasFaction = a_hasFaction;
            filter.slotMask = static_cast<std::uint32_t>(a_slotMask);
            filter.hasWornForm = a_hasWornForm;
            return Actors::Find(filter);
        }

        std::vector<RE::Actor*> ActorArray(RE::StaticFunctionTag*, RE::Actor* a1, RE::Actor* a2, RE::Actor* a3, RE::Actor* a4, RE::Actor* a5)
        {
            std::vector<RE::Actor*> out;
            for (auto* a : { a1, a2, a3, a4, a5 }) {
                if (a && std::find(out.begin(), out.end(), a) == out.end()) {
                    out.push_back(a);
                }
            }
            return out;
        }

        std::vector<RE::Actor*> Without(RE::StaticFunctionTag*, std::vector<RE::Actor*> a_actors, RE::Actor* a_actor)
        {
            std::erase(a_actors, a_actor);
            std::erase(a_actors, nullptr);
            return a_actors;
        }
    }

    bool Register(RE::BSScript::IVirtualMachine* a_vm)
    {
        RE::BSTSmartPointer<RE::BSScript::ObjectTypeInfo> animType;
        if (a_vm->GetScriptObjectType("sslBaseAnimation", animType) && animType) {
            a_vm->BindNativeMethod(new ProxyFunction("MakeRequest",
                { { "ActorCount", RawType::kInt }, { "Tags", RawType::kString }, { "TagSuppress", RawType::kString }, { "RequireAll", RawType::kBool } },
                animType,
                [](const RE::BSScript::StackFrame& a_frame, std::uint32_t a_page) {
                    return Requests::Add(Requests::Parse(
                        a_frame.GetStackFrameVariable(0, a_page).GetSInt(),
                        a_frame.GetStackFrameVariable(1, a_page).GetString(),
                        a_frame.GetStackFrameVariable(2, a_page).GetString(),
                        a_frame.GetStackFrameVariable(3, a_page).GetBool()));
                }));
            a_vm->BindNativeMethod(new ProxyFunction("ThreadAnimation",
                { { "ThreadID", RawType::kInt } },
                animType,
                [](const RE::BSScript::StackFrame& a_frame, std::uint32_t a_page) {
                    return ThreadProxyId(a_frame.GetStackFrameVariable(0, a_page).GetSInt());
                }));
        } else {
            logger::error("Papyrus: sslBaseAnimation type not available; proxies not bound");
        }
        a_vm->RegisterFunction("SceneQuery", kClass, SceneQuery);
        a_vm->RegisterFunction("StartThread", kClass, StartThread);
        a_vm->RegisterFunction("ThreadOfActor", kClass, ThreadOfActor);
        a_vm->RegisterFunction("ThreadBusy", kClass, ThreadBusy);
        a_vm->RegisterFunction("ThreadRunning", kClass, ThreadRunning);
        a_vm->RegisterFunction("ThreadRequest", kClass, ThreadRequest);
        a_vm->RegisterFunction("ThreadOStimId", kClass, ThreadOStimId);
        a_vm->RegisterFunction("ThreadOStimActors", kClass, ThreadOStimActors);
        a_vm->RegisterFunction("RaceKey", kClass, RaceKey);
        a_vm->RegisterFunction("FindActors", kClass, FindActors);
        a_vm->RegisterFunction("ReserveThread", kClass, ReserveThread);
        a_vm->RegisterFunction("ReleaseThread", kClass, ReleaseThread);
        a_vm->RegisterFunction("BuilderAddActor", kClass, BuilderAddActor);
        a_vm->RegisterFunction("BuilderSetRequest", kClass, BuilderSetRequest);
        a_vm->RegisterFunction("BuilderAddHooks", kClass, BuilderAddHooks);
        a_vm->RegisterFunction("BuilderSetAllowBed", kClass, BuilderSetAllowBed);
        a_vm->RegisterFunction("BuilderReset", kClass, BuilderReset);
        a_vm->RegisterFunction("BuilderActors", kClass, BuilderActors);
        a_vm->RegisterFunction("BuilderVictim", kClass, BuilderVictim);
        a_vm->RegisterFunction("BuilderRequest", kClass, BuilderRequest);
        a_vm->RegisterFunction("BuilderAllowBed", kClass, BuilderAllowBed);
        a_vm->RegisterFunction("BuilderHooks", kClass, BuilderHooks);
        a_vm->RegisterFunction("ThreadActors", kClass, ThreadActors);
        a_vm->RegisterFunction("ThreadVictim", kClass, ThreadVictim);
        a_vm->RegisterFunction("ThreadVictims", kClass, ThreadVictims);
        a_vm->RegisterFunction("ThreadHooks", kClass, ThreadHooks);
        a_vm->RegisterFunction("ThreadHasPlayer", kClass, ThreadHasPlayer);
        a_vm->RegisterFunction("ThreadIsAggressive", kClass, ThreadIsAggressive);
        a_vm->RegisterFunction("ThreadHasContext", kClass, ThreadHasContext);
        a_vm->RegisterFunction("ThreadScene", kClass, ThreadScene);
        a_vm->RegisterFunction("ThreadTags", kClass, ThreadTags);
        a_vm->RegisterFunction("ThreadHasTag", kClass, ThreadHasTag);
        a_vm->RegisterFunction("ThreadQuest", kClass, ThreadQuest);
        a_vm->RegisterFunction("ThreadIdOf", kClass, ThreadIdOf);
        a_vm->RegisterFunction("IsActorActive", kClass, IsActorActive);
        a_vm->RegisterFunction("ProxyName", kClass, ProxyName);
        a_vm->RegisterFunction("ProxyTags", kClass, ProxyTags);
        a_vm->RegisterFunction("ProxyHasTag", kClass, ProxyHasTag);
        a_vm->RegisterFunction("ThreadStage", kClass, ThreadStage);
        a_vm->RegisterFunction("ThreadStageCount", kClass, ThreadStageCount);
        a_vm->RegisterFunction("ThreadCum", kClass, ThreadCum);
        a_vm->RegisterFunction("ProxyStageCount", kClass, ProxyStageCount);
        a_vm->RegisterFunction("ProxyCum", kClass, ProxyCum);
        a_vm->RegisterFunction("OrgasmCount", kClass, OrgasmCount);
        a_vm->RegisterFunction("SetOrgasmCount", kClass, SetOrgasmCount);
        a_vm->RegisterFunction("AggressorOrgasms", kClass, AggressorOrgasms);
        a_vm->RegisterFunction("SetAggressorOrgasms", kClass, SetAggressorOrgasms);
        a_vm->RegisterFunction("Gender", kClass, Gender);
        a_vm->RegisterFunction("ActorArray", kClass, ActorArray);
        a_vm->RegisterFunction("Without", kClass, Without);
        logger::info("Papyrus: natives bound");
        return true;
    }
}
