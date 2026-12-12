#include "ostim/PapyrusAPI.h"
#include "ostim/Reverse.h"
#include "ostim/Services.h"
#include "ostim/Threads.h"

#include "PluginInterface/InterfaceExchangeMessage.h"

namespace
{
    bool InitLogger()
    {
        auto path = logger::log_directory();
        if (!path) {
            return false;
        }
        *path /= "OStim.log";
        auto sink = std::make_shared<spdlog::sinks::basic_file_sink_mt>(path->string(), true);
        auto log = std::make_shared<spdlog::logger>("global", std::move(sink));
        log->set_level(spdlog::level::info);
        log->flush_on(spdlog::level::info);
        log->set_pattern("[%T] [%l] %v");
        spdlog::set_default_logger(std::move(log));
        return true;
    }

    void ThreadEvent(RE::StaticFunctionTag*, std::int32_t a_tid, RE::BSFixedString a_type, std::vector<RE::Actor*> a_positions,
        RE::BSFixedString a_registry, std::int32_t a_stage, std::vector<RE::BSFixedString> a_tags, std::vector<RE::Actor*> a_victims,
        RE::TESObjectREFR* a_furniture)
    {
        Adapter::SLState state;
        state.tid = a_tid;
        state.type = a_type.c_str();
        for (auto* actor : a_positions) {
            if (actor) {
                state.positions.push_back(actor);
            }
        }
        state.registry = a_registry.c_str();
        state.stage = a_stage;
        for (auto& tag : a_tags) {
            state.tags.emplace_back(tag.c_str());
        }
        for (auto* actor : a_victims) {
            if (actor) {
                state.victims.push_back(actor);
            }
        }
        state.furniture = a_furniture;
        Adapter::OnSLEvent(std::move(state));
    }

    void Climax(RE::StaticFunctionTag*, std::int32_t a_tid, RE::Actor* a_actor)
    {
        Adapter::OnSLClimax(a_tid, a_actor);
    }

    void BindStart(RE::StaticFunctionTag*, std::int32_t a_ostimID, std::int32_t a_tid)
    {
        Adapter::OnStartBound(a_ostimID, a_tid);
    }

    bool RegisterFunctions(RE::BSScript::IVirtualMachine* a_vm)
    {
        constexpr auto kClass = "FUOStimBridge";
        a_vm->RegisterFunction("ThreadEvent", kClass, ThreadEvent);
        a_vm->RegisterFunction("Climax", kClass, Climax);
        a_vm->RegisterFunction("BindStart", kClass, BindStart);
        return PapyrusAPI::Register(a_vm) && PapyrusLibrary::Register(a_vm) && PapyrusMisc::Register(a_vm);
    }

    void SetupBridge()
    {
        auto* vm = RE::BSScript::Internal::VirtualMachine::GetSingleton();
        RE::BSTSmartPointer<RE::BSScript::IStackCallbackFunctor> callback;
        vm->DispatchStaticCall("FUOStimBridge", "Init", RE::MakeFunctionArguments(), callback);
    }

    void OnMessage(SKSE::MessagingInterface::Message* a_msg)
    {
        switch (a_msg->type) {
        case SKSE::MessagingInterface::kDataLoaded:
            Reverse::Load();
            break;
        case SKSE::MessagingInterface::kPreLoadGame:
            Adapter::Reset();
            break;
        case SKSE::MessagingInterface::kPostLoadGame:
            SetupBridge();
            Services::SendGameLoad();
            break;
        case SKSE::MessagingInterface::kNewGame:
            SetupBridge();
            break;
        default:
            break;
        }
    }

    void OnAnySender(SKSE::MessagingInterface::Message* a_msg)
    {
        if (a_msg->type == OStim::InterfaceExchangeMessage::MESSAGE_TYPE && a_msg->data) {
            static_cast<OStim::InterfaceExchangeMessage*>(a_msg->data)->interfaceMap = Adapter::GetInterfaceMap();
        }
    }
}

extern "C" __declspec(dllexport) OStim::InterfaceMap* requestInterfaceMap()
{
    return Adapter::GetInterfaceMap();
}

extern "C" __declspec(dllexport) bool IsAdapted()
{
    return true;
}

SKSE_PLUGIN_LOAD(const SKSE::LoadInterface* a_skse)
{
    InitLogger();
    SKSE::Init(a_skse, false);
    logger::info("OStim (Framework Unifier adapter over SexLab) loaded");

    auto* messaging = SKSE::GetMessagingInterface();
    messaging->RegisterListener(OnMessage);
    messaging->RegisterListener(nullptr, OnAnySender);
    SKSE::GetPapyrusInterface()->Register(RegisterFunctions);

    auto* serialization = SKSE::GetSerializationInterface();
    serialization->SetUniqueID('FUOS');
    serialization->SetSaveCallback([](SKSE::SerializationInterface* a_intfc) { Services::Save(a_intfc); });
    serialization->SetRevertCallback([](SKSE::SerializationInterface* a_intfc) { Services::Revert(a_intfc); });
    serialization->SetLoadCallback([](SKSE::SerializationInterface* a_intfc) {
        std::uint32_t type, version, length;
        while (a_intfc->GetNextRecordInfo(type, version, length)) {
            Services::Load(a_intfc, type, version);
        }
    });
    return true;
}
