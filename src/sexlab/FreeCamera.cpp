#include "sexlab/FreeCamera.h"

#include "sexlab/Threads.h"

namespace
{
    using Clock = std::chrono::steady_clock;

    constexpr auto kHandover = std::chrono::seconds(3);      // OStim's default gap is half a second
    constexpr auto kAfterScene = std::chrono::seconds(30);  // how long a mod may take to turn off what it turned on

    std::mutex lock;
    bool asked{ false };             // what mods last asked for
    Clock::time_point heldUntil{};  // after a scene, `asked` still counts until then
    Clock::time_point handoverUntil{};  // OStim kept free camera on for the thread that replaces the one that ended

    bool IsReallyOn()
    {
        const auto* camera = RE::PlayerCamera::GetSingleton();
        return camera && camera->IsInFreeCameraMode();
    }

    bool SeenAsOn(bool a_inScene)
    {
        return a_inScene || Clock::now() < heldUntil ? asked : IsReallyOn();
    }

    bool OStimHasCamera()
    {
        if (Threads::IsPlayerInScene()) {
            return true;
        }
        std::scoped_lock guard{ lock };
        return Clock::now() < handoverUntil;
    }

    // Records the request; nullopt for a toggle. Returns the state to set, or nullopt to leave the camera alone.
    std::optional<bool> Request(std::optional<bool> a_enable, std::string_view a_source)
    {
        const bool inScene = OStimHasCamera();
        std::scoped_lock guard{ lock };
        const bool target = a_enable.value_or(!SeenAsOn(inScene));
        asked = target;
        if (inScene) {
            logger::info("Free camera: ignored {} ({}) during the player's scene", a_source, target ? "on" : "off");
            return std::nullopt;
        }
        heldUntil = {};
        if (target == IsReallyOn()) {
            return std::nullopt;
        }
        return target;
    }

    using Toggle_t = void(RE::StaticFunctionTag*, bool);
    using SetState_t = void(RE::StaticFunctionTag*, bool, float);
    Toggle_t* originalToggle{ nullptr };
    SetState_t* originalSetState{ nullptr };
    RE::SCRIPT_FUNCTION::Execute_t* originalCommand{ nullptr };

    void Toggle(RE::StaticFunctionTag* a_tag, bool a_stopTime)
    {
        if (Request(std::nullopt, "MiscUtil.ToggleFreeCamera")) {
            originalToggle(a_tag, a_stopTime);
        }
    }

    void SetState(RE::StaticFunctionTag* a_tag, bool a_enable, float a_speed)
    {
        const bool inScene = OStimHasCamera();
        Request(a_enable, "MiscUtil.SetFreeCameraState");
        if (!inScene) {  // also when the state already matches: it sets the speed too
            originalSetState(a_tag, a_enable, a_speed);
        }
    }

    bool Command(const RE::SCRIPT_PARAMETER* a_params, RE::SCRIPT_FUNCTION::ScriptData* a_data, RE::TESObjectREFR* a_this, RE::TESObjectREFR* a_container,
        RE::Script* a_script, RE::ScriptLocals* a_locals, double& a_result, std::uint32_t& a_offset)
    {
        auto* ui = RE::UI::GetSingleton();
        const bool typed = ui && ui->IsMenuOpen(RE::Console::MENU_NAME);
        if (!typed && !Request(std::nullopt, "tfc")) {
            return true;
        }
        return originalCommand(a_params, a_data, a_this, a_container, a_script, a_locals, a_result, a_offset);
    }

    // PapyrusUtil's natives are SKSE64 NativeFunction objects, which keep a plain function pointer after the base class.
    template <class F>
    void Wrap(RE::BSScript::ObjectTypeInfo& a_type, std::string_view a_name, F* a_hook, F*& a_original)
    {
        for (const auto& [func] : a_type.GetGlobalFuncSpan()) {
            if (!func || !func->GetIsNative() || std::string_view{ func->GetName().c_str() } != a_name) {
                continue;
            }
            const auto isPapyrusUtil = [](const void* a_address) {
                HMODULE module = nullptr;
                return GetModuleHandleExW(GET_MODULE_HANDLE_EX_FLAG_FROM_ADDRESS | GET_MODULE_HANDLE_EX_FLAG_UNCHANGED_REFCOUNT, static_cast<LPCWSTR>(a_address), &module) &&
                       module == GetModuleHandleW(L"PapyrusUtil.dll");
            };
            const auto vtable = *reinterpret_cast<void**>(func.get());
            auto& callback = *reinterpret_cast<F**>(reinterpret_cast<std::uintptr_t>(func.get()) + sizeof(RE::BSScript::NF_util::NativeFunctionBase));
            if (!isPapyrusUtil(vtable)) {
                break;
            }
            if (callback == a_hook) {
                return;
            }
            if (!isPapyrusUtil(reinterpret_cast<const void*>(callback))) {
                break;
            }
            a_original = callback;
            callback = a_hook;
            logger::info("Free camera: wrapped MiscUtil.{}", a_name);
            return;
        }
        logger::warn("Free camera: MiscUtil.{} is not PapyrusUtil's; left alone", a_name);
    }
}

namespace FreeCamera
{
    void InstallHooks()
    {
        if (!originalCommand) {
            auto* commands = RE::SCRIPT_FUNCTION::GetFirstConsoleCommand();
            for (std::uint32_t i = 0; commands && i < RE::SCRIPT_FUNCTION::Commands::kConsoleCommandsEnd; ++i) {
                auto& command = commands[i];
                if (command.shortName && _stricmp(command.shortName, "tfc") == 0 && command.executeFunction) {
                    originalCommand = command.executeFunction;
                    command.executeFunction = Command;
                    logger::info("Free camera: wrapped tfc");
                    break;
                }
            }
        }
        if (GetModuleHandleW(L"PapyrusUtil.dll")) {
            auto* vm = RE::BSScript::Internal::VirtualMachine::GetSingleton();
            RE::BSTSmartPointer<RE::BSScript::ObjectTypeInfo> type;
            if (vm && vm->GetScriptObjectType1("MiscUtil", type) && type && type->IsLinkedValid()) {
                Wrap(*type, "ToggleFreeCamera", Toggle, originalToggle);
                Wrap(*type, "SetFreeCameraState", SetState, originalSetState);
            }
        }
    }

    bool IsOn()
    {
        const bool inScene = OStimHasCamera();
        std::scoped_lock guard{ lock };
        return SeenAsOn(inScene);
    }

    void Set(bool a_enable)
    {
        if (!Request(a_enable, "SexLabUtil")) {
            return;
        }
        SKSE::GetTaskInterface()->AddTask([a_enable]() {
            auto* camera = RE::PlayerCamera::GetSingleton();
            auto* controls = RE::ControlMap::GetSingleton();
            if (!camera || !controls || camera->IsInFreeCameraMode() == a_enable || OStimHasCamera()) {
                return;
            }
            camera->ToggleFreeCameraMode(false);
            constexpr auto context = RE::ControlMap::InputContextID::kTFCMode;
            if (camera->IsInFreeCameraMode()) {
                controls->PushInputContext(context);
            } else {
                controls->PopInputContext(context);
            }
        });
    }

    void OnSceneStart()
    {
        std::scoped_lock guard{ lock };
        if (Clock::now() >= heldUntil) {
            asked = asked && IsReallyOn();
        }
        heldUntil = {};
        handoverUntil = {};
    }

    void OnSceneEnd(bool a_ran)
    {
        std::scoped_lock guard{ lock };
        // OStim turns free camera off before we hear of the end, except when it changes the actors: that ends the
        // thread and starts another.
        if (a_ran && IsReallyOn()) {
            handoverUntil = Clock::now() + kHandover;
            logger::info("Free camera: still on after the player's scene; waiting for OStim's next thread");
        }
        heldUntil = asked ? Clock::now() + kAfterScene : Clock::time_point{};
    }

    void Clear()
    {
        std::scoped_lock guard{ lock };
        asked = false;
        heldUntil = {};
        handoverUntil = {};
    }
}
