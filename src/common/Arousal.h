#pragma once

// OSL Aroused and SLO Aroused NG listen to both frameworks. Each load, stop their listener for the adapted one
// (FUArousal.KeepOStim / KeepSexLab) so a scene counts once.
namespace Arousal
{
    inline void Keep(const char* a_function)
    {
        const bool osl = REX::W32::GetModuleHandleA("OSLAroused.dll") != nullptr;
        const bool slo = REX::W32::GetModuleHandleA("SexlabArousedNG.dll") != nullptr;
        auto* vm = RE::BSScript::Internal::VirtualMachine::GetSingleton();
        if (!vm || (!osl && !slo)) {
            return;
        }
        logger::info("Arousal: {} (OSL Aroused {}, SLO Aroused NG {})", a_function, osl, slo);
        RE::BSTSmartPointer<RE::BSScript::IStackCallbackFunctor> callback;
        vm->DispatchStaticCall("FUArousal", a_function, RE::MakeFunctionArguments(bool{ osl }, bool{ slo }), callback);
    }
}
