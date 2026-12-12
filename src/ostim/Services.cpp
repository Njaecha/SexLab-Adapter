#include "ostim/Services.h"

#include "ostim/Reverse.h"

#include "PluginInterface/Furniture/FurnitureInterface.h"
#include "PluginInterface/Settings/SettingInterface.h"
#include "PluginInterface/SexToys/SexToyInterface.h"

#include <nlohmann/json.hpp>

namespace Services
{
    namespace
    {
        class FurnitureTypeImpl : public OStim::FurnitureType
        {
        public:
            FurnitureTypeImpl(std::string a_id, FurnitureTypeImpl* a_super) : id{ std::move(a_id) }, super{ a_super } {}

            const char* getID() override { return id.c_str(); }
            const char* getName() override { return id.c_str(); }
            OStim::FurnitureType* getSuperType() override { return super; }
            OStim::FurnitureType* getMasterType() override { return super ? super->getMasterType() : this; }
            OStim::FurnitureType* getListType() override { return getMasterType(); }
            bool isChildOf(const char* a_other) override
            {
                for (FurnitureTypeImpl* t = this; t; t = t->super) {
                    if (a_other && _stricmp(t->id.c_str(), a_other) == 0) {
                        return true;
                    }
                }
                return false;
            }
            bool isChildOf(OStim::FurnitureType* a_other) override { return a_other && isChildOf(a_other->getID()); }

        private:
            std::string id;
            FurnitureTypeImpl* super;
        };

        FurnitureTypeImpl bed{ "bed", nullptr };
        FurnitureTypeImpl singleBed{ "singlebed", &bed };
        FurnitureTypeImpl doubleBed{ "doublebed", &bed };
        FurnitureTypeImpl bedRoll{ "bedroll", &bed };

        bool InList(RE::FormID a_list, RE::TESForm* a_form)
        {
            auto* handler = RE::TESDataHandler::GetSingleton();
            auto* list = handler ? handler->LookupForm<RE::BGSListForm>(a_list, "SexLab.esm") : nullptr;
            return list && a_form && list->HasForm(a_form);
        }

        class FurnitureInterfaceImpl : public OStim::FurnitureInterface
        {
        public:
            uint32_t getVersion() override { return SKSE::PluginDeclaration::GetSingleton()->GetVersion().pack(); }
            OStim::FurnitureType* getType(const char* a_id) override { return a_id ? FurnitureType(a_id) : nullptr; }
            OStim::FurnitureType* getType(void* a_furniture) override
            {
                return FurnitureType(FurnitureTypeOf(static_cast<RE::TESObjectREFR*>(a_furniture)));
            }
        };

        constexpr auto kSettingsPath = "Data\\SKSE\\Plugins\\FrameworkUnifier\\OStimSettings.json";

        class SettingInterfaceImpl : public OStim::SettingInterface
        {
        public:
            uint32_t getVersion() override { return SKSE::PluginDeclaration::GetSingleton()->GetVersion().pack(); }
            void addGroup(OStim::SettingGroup*) override {}
            void addPage(OStim::SettingPage*) override {}
            void registerExportImportListener(OStim::SettingExportImportListener*) override {}

            void exportBoolSimple(const char* a_addon, const char* a_setting, bool a_value) override { Put(a_addon, a_setting, a_value); }
            void exportIntSimple(const char* a_addon, const char* a_setting, int32_t a_value) override { Put(a_addon, a_setting, a_value); }
            void exportFloatSimple(const char* a_addon, const char* a_setting, float a_value) override { Put(a_addon, a_setting, a_value); }
            void exportStringSimple(const char* a_addon, const char* a_setting, const char* a_value) override
            {
                Put(a_addon, a_setting, std::string{ a_value ? a_value : "" });
            }

            bool importBoolSimple(const char* a_addon, const char* a_setting, bool a_fallback) override { return Get(a_addon, a_setting, a_fallback); }
            int32_t importIntSimple(const char* a_addon, const char* a_setting, int32_t a_fallback) override { return Get(a_addon, a_setting, a_fallback); }
            float importFloatSimple(const char* a_addon, const char* a_setting, float a_fallback) override { return Get(a_addon, a_setting, a_fallback); }
            const char* importStringSimple(const char* a_addon, const char* a_setting, const char* a_fallback) override
            {
                std::lock_guard guard{ lock };
                Read();
                auto value = Find(a_addon, a_setting);
                if (!value || !value->is_string()) {
                    return a_fallback;
                }
                auto& slot = strings[std::string{ a_addon } + "/" + a_setting];
                slot = value->get<std::string>();
                return slot.c_str();
            }

        private:
            void Read()
            {
                if (loaded) {
                    return;
                }
                loaded = true;
                std::ifstream file{ kSettingsPath };
                if (file) {
                    try {
                        root = nlohmann::json::parse(file);
                    } catch (...) {
                        root = nlohmann::json::object();
                    }
                }
                if (!root.is_object()) {
                    root = nlohmann::json::object();
                }
            }

            const nlohmann::json* Find(const char* a_addon, const char* a_setting)
            {
                if (!a_addon || !a_setting) {
                    return nullptr;
                }
                auto addon = root.find(a_addon);
                if (addon == root.end() || !addon->is_object()) {
                    return nullptr;
                }
                auto value = addon->find(a_setting);
                return value != addon->end() ? &*value : nullptr;
            }

            template <class T>
            void Put(const char* a_addon, const char* a_setting, T a_value)
            {
                if (!a_addon || !a_setting) {
                    return;
                }
                std::lock_guard guard{ lock };
                Read();
                root[a_addon][a_setting] = a_value;
                std::filesystem::create_directories(std::filesystem::path{ kSettingsPath }.parent_path());
                std::ofstream file{ kSettingsPath };
                file << root.dump(2);
            }

            template <class T>
            T Get(const char* a_addon, const char* a_setting, T a_fallback)
            {
                std::lock_guard guard{ lock };
                Read();
                auto value = Find(a_addon, a_setting);
                if (!value || value->is_null() || value->is_string() || value->is_object() || value->is_array()) {
                    return a_fallback;
                }
                return value->get<T>();
            }

            std::mutex lock;
            bool loaded = false;
            nlohmann::json root = nlohmann::json::object();
            std::unordered_map<std::string, std::string> strings;
        };

        class SexToyInterfaceImpl : public OStim::SexToyInterface
        {
        public:
            uint32_t getVersion() override { return SKSE::PluginDeclaration::GetSingleton()->GetVersion().pack(); }
            void registerReloadListener(OStim::SexToyReloadListener*) override {}
            void addToy(OStim::SexToy*) override {}
        };

        SKSE::RegistrationSet<> gameLoad{ "OnGameLoad"sv };
        std::mutex npcLock;
        std::unordered_map<RE::FormID, std::unordered_map<std::string, float>> npcValues;
    }

    std::string FurnitureTypeOf(RE::TESObjectREFR* a_ref)
    {
        auto* base = a_ref ? a_ref->GetBaseObject() : nullptr;
        if (!base) {
            return "";
        }
        if (InList(0x06198C, base)) {
            return "bedroll";
        }
        if (InList(0x0854B8, base)) {
            return "doublebed";
        }
        if (InList(0x0181B1, base)) {
            return "singlebed";
        }
        return "";
    }

    OStim::FurnitureType* FurnitureType(std::string_view a_id)
    {
        const auto id = Reverse::Lower(a_id);
        if (id == "bed") return &bed;
        if (id == "singlebed") return &singleBed;
        if (id == "doublebed") return &doubleBed;
        if (id == "bedroll") return &bedRoll;
        return nullptr;
    }

    RE::TESObjectREFR* NearestBed(RE::TESObjectREFR* a_center, float a_radius, float a_sameFloor)
    {
        auto* tes = RE::TES::GetSingleton();
        if (!a_center || !tes) {
            return nullptr;
        }
        const auto center = a_center->GetPosition();
        RE::TESObjectREFR* best = nullptr;
        float bestDistance = 0.0f;
        tes->ForEachReferenceInRange(a_center, a_radius > 0.0f ? a_radius : 1000.0f, [&](RE::TESObjectREFR* a_ref) {
            if (!a_ref || a_ref->IsDisabled() || FurnitureTypeOf(a_ref).empty()) {
                return RE::BSContainer::ForEachResult::kContinue;
            }
            const auto position = a_ref->GetPosition();
            if (a_sameFloor > 0.0f && std::abs(position.z - center.z) > a_sameFloor) {
                return RE::BSContainer::ForEachResult::kContinue;
            }
            const auto distance = position.GetSquaredDistance(center);
            if (!best || distance < bestDistance) {
                best = a_ref;
                bestDistance = distance;
            }
            return RE::BSContainer::ForEachResult::kContinue;
        });
        return best;
    }

    OStim::PluginInterface* FurnitureInterface()
    {
        static FurnitureInterfaceImpl instance;
        return &instance;
    }

    OStim::PluginInterface* SettingInterface()
    {
        static SettingInterfaceImpl instance;
        return &instance;
    }

    OStim::PluginInterface* SexToyInterface()
    {
        static SexToyInterfaceImpl instance;
        return &instance;
    }

    void RegisterForGameLoad(RE::TESForm* a_form)
    {
        if (a_form) {
            gameLoad.Register(a_form);
        }
    }

    void SendGameLoad()
    {
        gameLoad.SendEvent();
    }

    void SetNPCValue(RE::Actor* a_actor, std::string_view a_key, float a_value)
    {
        if (!a_actor) {
            return;
        }
        std::lock_guard guard{ npcLock };
        npcValues[a_actor->GetFormID()][Reverse::Lower(a_key)] = a_value;
    }

    float GetNPCValue(RE::Actor* a_actor, std::string_view a_key)
    {
        if (!a_actor) {
            return 0.0f;
        }
        std::lock_guard guard{ npcLock };
        auto actor = npcValues.find(a_actor->GetFormID());
        if (actor == npcValues.end()) {
            return 0.0f;
        }
        auto value = actor->second.find(Reverse::Lower(a_key));
        return value != actor->second.end() ? value->second : 0.0f;
    }

    void Save(SKSE::SerializationInterface* a_intfc)
    {
        gameLoad.Save(a_intfc, 'OUPD', 1);
        std::lock_guard guard{ npcLock };
        if (!a_intfc->OpenRecord('NPCD', 1)) {
            return;
        }
        a_intfc->WriteRecordData(static_cast<std::uint32_t>(npcValues.size()));
        for (auto& [formID, values] : npcValues) {
            a_intfc->WriteRecordData(formID);
            a_intfc->WriteRecordData(static_cast<std::uint32_t>(values.size()));
            for (auto& [key, value] : values) {
                a_intfc->WriteRecordData(static_cast<std::uint32_t>(key.size()));
                a_intfc->WriteRecordData(key.data(), static_cast<std::uint32_t>(key.size()));
                a_intfc->WriteRecordData(value);
            }
        }
    }

    void Load(SKSE::SerializationInterface* a_intfc, std::uint32_t a_type, std::uint32_t)
    {
        if (a_type == 'OUPD') {
            gameLoad.Load(a_intfc);
            return;
        }
        if (a_type != 'NPCD') {
            return;
        }
        std::lock_guard guard{ npcLock };
        std::uint32_t actors = 0;
        a_intfc->ReadRecordData(actors);
        for (std::uint32_t i = 0; i < actors; ++i) {
            RE::FormID formID = 0;
            std::uint32_t count = 0;
            a_intfc->ReadRecordData(formID);
            a_intfc->ReadRecordData(count);
            RE::FormID resolved = 0;
            const bool valid = a_intfc->ResolveFormID(formID, resolved);
            for (std::uint32_t j = 0; j < count; ++j) {
                std::uint32_t length = 0;
                a_intfc->ReadRecordData(length);
                std::string key(length, '\0');
                a_intfc->ReadRecordData(key.data(), length);
                float value = 0.0f;
                a_intfc->ReadRecordData(value);
                if (valid) {
                    npcValues[resolved][key] = value;
                }
            }
        }
    }

    void Revert(SKSE::SerializationInterface* a_intfc)
    {
        gameLoad.Revert(a_intfc);
        std::lock_guard guard{ npcLock };
        npcValues.clear();
    }
}
