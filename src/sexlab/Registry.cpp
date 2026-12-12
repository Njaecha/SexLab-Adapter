#include "sexlab/Registry.h"

namespace Registry
{
    namespace
    {
        std::mutex lock;
        std::map<RE::FormID, std::set<std::string>> tracked;
        std::set<std::pair<RE::FormID, std::uint32_t>> hooks;
        std::map<RE::FormID, std::int32_t> forcedSex;
        std::map<RE::FormID, std::int32_t> stripFlags;
        std::map<RE::FormID, std::map<std::string, std::string>> values;

        bool WriteString(SKSE::SerializationInterface* a_intfc, const std::string& a_str)
        {
            const auto size = static_cast<std::uint32_t>(a_str.size());
            return a_intfc->WriteRecordData(size) && (size == 0 || a_intfc->WriteRecordData(a_str.data(), size));
        }

        bool ReadString(SKSE::SerializationInterface* a_intfc, std::string& a_str)
        {
            std::uint32_t size = 0;
            if (!a_intfc->ReadRecordData(size)) {
                return false;
            }
            a_str.resize(size);
            return size == 0 || a_intfc->ReadRecordData(a_str.data(), size) == size;
        }
    }

    void Track(RE::TESForm* a_form, std::string_view a_callback, bool a_track)
    {
        if (!a_form || a_callback.empty()) {
            return;
        }
        std::scoped_lock guard{ lock };
        auto& set = tracked[a_form->GetFormID()];
        if (a_track) {
            set.emplace(a_callback);
        } else {
            set.erase(std::string{ a_callback });
            if (set.empty()) {
                tracked.erase(a_form->GetFormID());
            }
        }
    }

    std::vector<std::string> Callbacks(RE::Actor* a_actor)
    {
        std::vector<std::string> out;
        if (!a_actor) {
            return out;
        }
        if (a_actor->IsPlayerRef()) {
            out.emplace_back("PlayerTrack");
        }
        std::scoped_lock guard{ lock };
        for (const auto& [id, callbacks] : tracked) {
            bool match = id == a_actor->GetFormID();
            if (!match) {
                auto* faction = RE::TESForm::LookupByID<RE::TESFaction>(id);
                match = faction && a_actor->IsInFaction(faction);
            }
            if (match) {
                for (const auto& cb : callbacks) {
                    if (std::find(out.begin(), out.end(), cb) == out.end()) {
                        out.push_back(cb);
                    }
                }
            }
        }
        return out;
    }

    bool IsTracked(RE::Actor* a_actor)
    {
        return !Callbacks(a_actor).empty();
    }

    void SetHook(RE::BGSRefAlias* a_alias, bool a_register)
    {
        if (!a_alias || !a_alias->owningQuest) {
            return;
        }
        std::scoped_lock guard{ lock };
        const auto key = std::make_pair(a_alias->owningQuest->GetFormID(), a_alias->aliasID);
        if (a_register) {
            hooks.insert(key);
        } else {
            hooks.erase(key);
        }
    }

    std::vector<RE::BGSRefAlias*> Hooks()
    {
        std::vector<RE::BGSRefAlias*> out;
        std::scoped_lock guard{ lock };
        for (const auto& [questId, aliasId] : hooks) {
            auto* quest = RE::TESForm::LookupByID<RE::TESQuest>(questId);
            if (!quest) {
                continue;
            }
            for (auto* alias : quest->aliases) {
                if (alias && alias->aliasID == aliasId) {
                    if (auto* ref = skyrim_cast<RE::BGSRefAlias*>(alias)) {
                        out.push_back(ref);
                    }
                }
            }
        }
        return out;
    }

    void SetForcedSex(RE::Actor* a_actor, std::int32_t a_sex)
    {
        if (!a_actor) {
            return;
        }
        std::scoped_lock guard{ lock };
        if (a_sex < 0) {
            forcedSex.erase(a_actor->GetFormID());
        } else {
            forcedSex[a_actor->GetFormID()] = a_sex;
        }
    }

    std::int32_t GetForcedSex(RE::Actor* a_actor)
    {
        if (!a_actor) {
            return -1;
        }
        std::scoped_lock guard{ lock };
        const auto it = forcedSex.find(a_actor->GetFormID());
        return it != forcedSex.end() ? it->second : -1;
    }

    void SetStripFlag(RE::TESForm* a_form, std::int32_t a_flag)
    {
        if (!a_form) {
            return;
        }
        std::scoped_lock guard{ lock };
        if (a_flag == 0) {
            stripFlags.erase(a_form->GetFormID());
        } else {
            stripFlags[a_form->GetFormID()] = a_flag;
        }
    }

    std::int32_t GetStripFlag(RE::TESForm* a_form)
    {
        if (!a_form) {
            return 0;
        }
        {
            std::scoped_lock guard{ lock };
            const auto it = stripFlags.find(a_form->GetFormID());
            if (it != stripFlags.end()) {
                return it->second;
            }
        }
        if (auto* keywords = a_form->As<RE::BGSKeywordForm>()) {
            if (keywords->HasKeywordString("SexLabNoStrip")) {
                return -1;
            }
            if (keywords->HasKeywordString("SexLabAlwaysStrip")) {
                return 1;
            }
        }
        return 0;
    }

    void ClearStripFlags()
    {
        std::scoped_lock guard{ lock };
        stripFlags.clear();
    }

    void SetValue(RE::TESForm* a_form, std::string_view a_key, std::string_view a_value)
    {
        if (!a_form || a_key.empty()) {
            return;
        }
        std::scoped_lock guard{ lock };
        auto& map = values[a_form->GetFormID()];
        if (a_value.empty()) {
            map.erase(std::string{ a_key });
            if (map.empty()) {
                values.erase(a_form->GetFormID());
            }
        } else {
            map[std::string{ a_key }] = a_value;
        }
    }

    std::string GetValue(RE::TESForm* a_form, std::string_view a_key)
    {
        if (!a_form) {
            return {};
        }
        std::scoped_lock guard{ lock };
        const auto it = values.find(a_form->GetFormID());
        if (it == values.end()) {
            return {};
        }
        const auto jt = it->second.find(std::string{ a_key });
        return jt != it->second.end() ? jt->second : std::string{};
    }

    std::vector<std::string> GetKeys(RE::TESForm* a_form, std::string_view a_prefix)
    {
        std::vector<std::string> out;
        if (!a_form) {
            return out;
        }
        std::scoped_lock guard{ lock };
        const auto it = values.find(a_form->GetFormID());
        if (it == values.end()) {
            return out;
        }
        for (const auto& [key, value] : it->second) {
            if (key.starts_with(a_prefix)) {
                out.push_back(key.substr(a_prefix.size()));
            }
        }
        return out;
    }

    std::vector<RE::Actor*> FormsWithKey(std::string_view a_key)
    {
        std::vector<RE::Actor*> out;
        std::scoped_lock guard{ lock };
        for (const auto& [id, map] : values) {
            if (map.contains(std::string{ a_key })) {
                if (auto* actor = RE::TESForm::LookupByID<RE::Actor>(id)) {
                    out.push_back(actor);
                }
            }
        }
        return out;
    }

    void ClearValues(RE::TESForm* a_form, std::string_view a_prefix)
    {
        if (!a_form) {
            return;
        }
        std::scoped_lock guard{ lock };
        const auto it = values.find(a_form->GetFormID());
        if (it == values.end()) {
            return;
        }
        std::erase_if(it->second, [&](const auto& kv) { return kv.first.starts_with(a_prefix); });
        if (it->second.empty()) {
            values.erase(it);
        }
    }

    void Save(SKSE::SerializationInterface* a_intfc)
    {
        std::scoped_lock guard{ lock };
        if (a_intfc->OpenRecord('TRAK', 1)) {
            a_intfc->WriteRecordData(static_cast<std::uint32_t>(tracked.size()));
            for (const auto& [id, callbacks] : tracked) {
                a_intfc->WriteRecordData(id);
                a_intfc->WriteRecordData(static_cast<std::uint32_t>(callbacks.size()));
                for (const auto& cb : callbacks) {
                    WriteString(a_intfc, cb);
                }
            }
        }
        if (a_intfc->OpenRecord('SEXO', 1)) {
            a_intfc->WriteRecordData(static_cast<std::uint32_t>(forcedSex.size()));
            for (const auto& [id, sex] : forcedSex) {
                a_intfc->WriteRecordData(id);
                a_intfc->WriteRecordData(sex);
            }
        }
        if (a_intfc->OpenRecord('STRP', 1)) {
            a_intfc->WriteRecordData(static_cast<std::uint32_t>(stripFlags.size()));
            for (const auto& [id, flag] : stripFlags) {
                a_intfc->WriteRecordData(id);
                a_intfc->WriteRecordData(flag);
            }
        }
        if (a_intfc->OpenRecord('VALS', 1)) {
            a_intfc->WriteRecordData(static_cast<std::uint32_t>(values.size()));
            for (const auto& [id, map] : values) {
                a_intfc->WriteRecordData(id);
                a_intfc->WriteRecordData(static_cast<std::uint32_t>(map.size()));
                for (const auto& [key, value] : map) {
                    WriteString(a_intfc, key);
                    WriteString(a_intfc, value);
                }
            }
        }
        if (a_intfc->OpenRecord('HOOK', 1)) {
            a_intfc->WriteRecordData(static_cast<std::uint32_t>(hooks.size()));
            for (const auto& [questId, aliasId] : hooks) {
                a_intfc->WriteRecordData(questId);
                a_intfc->WriteRecordData(aliasId);
            }
        }
    }

    void Load(SKSE::SerializationInterface* a_intfc, std::uint32_t a_type)
    {
        std::scoped_lock guard{ lock };
        std::uint32_t count = 0;
        if (!a_intfc->ReadRecordData(count)) {
            return;
        }
        for (std::uint32_t i = 0; i < count; ++i) {
            RE::FormID id = 0;
            if (a_type == 'TRAK') {
                std::uint32_t n = 0;
                if (!a_intfc->ReadRecordData(id) || !a_intfc->ReadRecordData(n)) {
                    return;
                }
                RE::FormID resolved = 0;
                const bool ok = a_intfc->ResolveFormID(id, resolved);
                for (std::uint32_t j = 0; j < n; ++j) {
                    std::string cb;
                    if (!ReadString(a_intfc, cb)) {
                        return;
                    }
                    if (ok) {
                        tracked[resolved].insert(std::move(cb));
                    }
                }
            } else if (a_type == 'SEXO' || a_type == 'STRP') {
                std::int32_t flag = 0;
                if (!a_intfc->ReadRecordData(id) || !a_intfc->ReadRecordData(flag)) {
                    return;
                }
                RE::FormID resolved = 0;
                if (a_intfc->ResolveFormID(id, resolved)) {
                    (a_type == 'SEXO' ? forcedSex : stripFlags)[resolved] = flag;
                }
            } else if (a_type == 'VALS') {
                std::uint32_t n = 0;
                if (!a_intfc->ReadRecordData(id) || !a_intfc->ReadRecordData(n)) {
                    return;
                }
                RE::FormID resolved = 0;
                const bool ok = a_intfc->ResolveFormID(id, resolved);
                for (std::uint32_t j = 0; j < n; ++j) {
                    std::string key;
                    std::string value;
                    if (!ReadString(a_intfc, key) || !ReadString(a_intfc, value)) {
                        return;
                    }
                    if (ok) {
                        values[resolved][key] = value;
                    }
                }
            } else if (a_type == 'HOOK') {
                std::uint32_t aliasId = 0;
                if (!a_intfc->ReadRecordData(id) || !a_intfc->ReadRecordData(aliasId)) {
                    return;
                }
                RE::FormID resolved = 0;
                if (a_intfc->ResolveFormID(id, resolved)) {
                    hooks.emplace(resolved, aliasId);
                }
            }
        }
    }

    void Revert()
    {
        std::scoped_lock guard{ lock };
        tracked.clear();
        hooks.clear();
        forcedSex.clear();
        stripFlags.clear();
        values.clear();
    }
}
