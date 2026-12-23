#include "common/Arousal.h"
#include "sexlab/Calm.h"
#include "sexlab/Papyrus.h"
#include "sexlab/Requests.h"
#include "sexlab/Registry.h"
#include "sexlab/Scenes.h"
#include "sexlab/Settings.h"
#include "sexlab/Threads.h"
#include "sexlab/Actors.h"
#include "sexlab/Translation.h"

namespace
{
    bool InitLogger()
    {
        auto path = logger::log_directory();
        if (!path) {
            return false;
        }
        *path /= "SexLabUtil.log";
        auto sink = std::make_shared<spdlog::sinks::basic_file_sink_mt>(path->string(), true);
        auto log = std::make_shared<spdlog::logger>("global", std::move(sink));
        log->set_level(spdlog::level::info);
        log->flush_on(spdlog::level::info);
        log->set_pattern("[%T] [%l] %v");
        spdlog::set_default_logger(std::move(log));
        return true;
    }

    void OnMessage(SKSE::MessagingInterface::Message* a_msg)
    {
        switch (a_msg->type) {
        case SKSE::MessagingInterface::kPostLoad:
            if (Threads::Init()) {
                Calm::InstallHooks();
            }
            break;
        case SKSE::MessagingInterface::kDataLoaded:
            Translation::Load();
            Actors::BuildRaceKeys();
            Scenes::BuildAsync();
            break;
        case SKSE::MessagingInterface::kPostLoadGame:
            Threads::ClearStaleAnimating();
            Arousal::Keep("KeepOStim");
            if (auto* vm = RE::BSScript::Internal::VirtualMachine::GetSingleton()) {
                RE::BSTSmartPointer<RE::BSScript::IStackCallbackFunctor> callback;
                vm->DispatchStaticCall("SexLabInterface", "OnGameLoaded", RE::MakeFunctionArguments(), callback);
            }
            break;
        case SKSE::MessagingInterface::kNewGame:
            Arousal::Keep("KeepOStim");
            break;
        default:
            break;
        }
    }
}

// True: this SexLabUtil.dll is the SexLab Adapter, not SexLab's own. Other DLLs find it with
// GetProcAddress; SexLab's DLL doesn't export it.
extern "C" __declspec(dllexport) bool IsAdapted()
{
    return true;
}

SKSE_PLUGIN_LOAD(const SKSE::LoadInterface* a_skse)
{
    InitLogger();
    SKSE::Init(a_skse, false);
    logger::info("SexLabUtil (SexLab Adapter) loaded");
    Settings::Load();

    SKSE::GetMessagingInterface()->RegisterListener(OnMessage);
    SKSE::GetPapyrusInterface()->Register(Papyrus::Register);

    auto* serialization = SKSE::GetSerializationInterface();
    serialization->SetUniqueID('PSXL');
    serialization->SetSaveCallback([](SKSE::SerializationInterface* a_intfc) {
        Requests::Save(a_intfc);
        Registry::Save(a_intfc);
        Threads::SaveAnimating(a_intfc);
    });
    serialization->SetRevertCallback([](SKSE::SerializationInterface*) {
        Threads::RevertAnimating();
        Calm::Clear();
        Requests::Revert();
        Registry::Revert();
    });
    serialization->SetLoadCallback([](SKSE::SerializationInterface* a_intfc) {
        std::uint32_t type, version, length;
        while (a_intfc->GetNextRecordInfo(type, version, length)) {
            if (type == 'REQS') {
                Requests::Load(a_intfc, version, length);
            } else if (type == 'TRAK' || type == 'HOOK' || type == 'SEXO' || type == 'STRP' || type == 'VALS') {
                Registry::Load(a_intfc, type);
            } else if (type == 'ANIM') {
                Threads::LoadAnimating(a_intfc);
            }
        }
    });
    return true;
}
