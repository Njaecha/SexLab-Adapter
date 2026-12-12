#pragma once

#include "PluginInterface/Furniture/FurnitureType.h"
#include "PluginInterface/PluginInterface.h"

namespace Services
{
    std::string FurnitureTypeOf(RE::TESObjectREFR* a_ref);
    OStim::FurnitureType* FurnitureType(std::string_view a_id);
    RE::TESObjectREFR* NearestBed(RE::TESObjectREFR* a_center, float a_radius, float a_sameFloor);

    OStim::PluginInterface* FurnitureInterface();
    OStim::PluginInterface* SettingInterface();
    OStim::PluginInterface* SexToyInterface();

    void RegisterForGameLoad(RE::TESForm* a_form);
    void SendGameLoad();
    void SetNPCValue(RE::Actor* a_actor, std::string_view a_key, float a_value);
    float GetNPCValue(RE::Actor* a_actor, std::string_view a_key);

    void Save(SKSE::SerializationInterface* a_intfc);
    void Load(SKSE::SerializationInterface* a_intfc, std::uint32_t a_type, std::uint32_t a_version);
    void Revert(SKSE::SerializationInterface* a_intfc);
}
