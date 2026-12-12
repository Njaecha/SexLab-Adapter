#include "common/Arousal.h"
#include "ostim/PapyrusAPI.h"
#include "ostim/Reverse.h"
#include "ostim/SLPP.h"
#include "ostim/Services.h"
#include "ostim/Threads.h"

#include "PluginInterface/InterfaceExchangeMessage.h"

#include <intrin.h>

namespace
{
    // Plugins with their own SexLab support; they get no OStim interfaces so they don't drive the same scene twice.
    constexpr std::array kHiddenFrom{ "AccuratePenetration"sv };

    bool IsHiddenFrom(std::string_view a_plugin)
    {
        return std::ranges::any_of(kHiddenFrom, [&](std::string_view hidden) {
            return hidden.size() == a_plugin.size() && _strnicmp(hidden.data(), a_plugin.data(), hidden.size()) == 0;
        });
    }

    std::string ModuleOf(void* a_address)
    {
        HMODULE module = nullptr;
        if (!GetModuleHandleExW(GET_MODULE_HANDLE_EX_FLAG_FROM_ADDRESS | GET_MODULE_HANDLE_EX_FLAG_UNCHANGED_REFCOUNT, static_cast<LPCWSTR>(a_address), &module)) {
            return {};
        }
        char path[MAX_PATH]{};
        GetModuleFileNameA(module, path, MAX_PATH);
        return std::filesystem::path{ path }.stem().string();
    }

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
        RE::BSFixedString a_registry, std::int32_t a_stage, RE::BSFixedString a_stageID, std::vector<RE::BSFixedString> a_tags,
        std::vector<RE::Actor*> a_victims, RE::TESObjectREFR* a_furniture, std::vector<std::int32_t> a_interactions)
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
        state.stageID = a_stageID.c_str();
        for (auto mask : a_interactions) {
            state.interactions.push_back(static_cast<std::uint32_t>(mask));
        }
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
        a_vm->RegisterFunction("IsPlus", kClass, +[](RE::StaticFunctionTag*) { return SLPP::IsPlus(); });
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
            SLPP::Load();
            break;
        case SKSE::MessagingInterface::kPreLoadGame:
            Adapter::Reset();
            break;
        case SKSE::MessagingInterface::kPostLoadGame:
            SetupBridge();
            Arousal::Keep("KeepSexLab");
            Services::SendGameLoad();
            break;
        case SKSE::MessagingInterface::kNewGame:
            SetupBridge();
            Arousal::Keep("KeepSexLab");
            break;
        default:
            break;
        }
    }

    void OnAnySender(SKSE::MessagingInterface::Message* a_msg)
    {
        if (a_msg->type != OStim::InterfaceExchangeMessage::MESSAGE_TYPE || !a_msg->data) {
            return;
        }
        const std::string_view sender = a_msg->sender ? a_msg->sender : "";
        if (IsHiddenFrom(sender)) {
            logger::info("not handing OStim interfaces to {}", sender);
            return;
        }
        static_cast<OStim::InterfaceExchangeMessage*>(a_msg->data)->interfaceMap = Adapter::GetInterfaceMap();
    }
}

extern "C" __declspec(dllexport) OStim::InterfaceMap* requestInterfaceMap()
{
    const auto caller = ModuleOf(_ReturnAddress());
    if (IsHiddenFrom(caller)) {
        logger::info("not handing OStim interfaces to {}", caller);
        return nullptr;
    }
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
