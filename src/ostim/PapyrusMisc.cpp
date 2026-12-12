#include "ostim/PapyrusAPI.h"

#include "ostim/Reverse.h"
#include "ostim/Services.h"
#include "ostim/Threads.h"

#include <nlohmann/json.hpp>
#include <random>

namespace PapyrusMisc
{
    namespace
    {
        using Tag = RE::StaticFunctionTag*;
        using S = RE::BSFixedString;

        std::mt19937& Rng()
        {
            static std::mt19937 rng{ std::random_device{}() };
            return rng;
        }

        std::int32_t GetUndressMask(Tag) { return static_cast<std::int32_t>(Adapter::GetUndressMask()); }
        void SetUndressMask(Tag, std::int32_t a_mask) { Adapter::SetUndressMask(static_cast<std::uint32_t>(a_mask)); }

        std::vector<S> ActionNames(Tag)
        {
            return { "vaginalsex", "analsex", "blowjob", "deepthroating", "vulvaleating", "rimjob", "boobjob", "handjob", "footjob", "kissing",
                "vaginalfisting", "vaginalfingering", "tribbing", "spanking", "femalemasturbation", "malemasturbation" };
        }

        bool FulfillsAction(Tag, S a_action, RE::Actor* a_actor, std::int32_t a_role)
        {
            if (!a_actor) {
                return false;
            }
            static const std::unordered_set<std::string> actorPenis{ "vaginalsex", "analsex", "malemasturbation" };
            static const std::unordered_set<std::string> actorVagina{ "femalemasturbation", "tribbing" };
            static const std::unordered_set<std::string> targetPenis{ "blowjob", "deepthroating", "handjob", "boobjob", "footjob" };
            static const std::unordered_set<std::string> targetVagina{ "vaginalsex", "vulvaleating", "vaginalfingering", "vaginalfisting", "tribbing" };
            const auto action = Reverse::Lower(a_action.c_str());
            const bool schlong = Reverse::HasSchlong(a_actor);
            if (a_role == 1) {
                return !(targetPenis.contains(action) && !schlong) && !(targetVagina.contains(action) && schlong);
            }
            return !(actorPenis.contains(action) && !schlong) && !(actorVagina.contains(action) && schlong);
        }

        S FurnitureTypeOf(Tag, RE::TESObjectREFR* a_ref) { return Services::FurnitureTypeOf(a_ref); }

        RE::TESObjectREFR* NearestBed(Tag, RE::TESObjectREFR* a_center, float a_radius, float a_sameFloor)
        {
            return Services::NearestBed(a_center, a_radius, a_sameFloor);
        }

        nlohmann::json Parse(const S& a_json)
        {
            try {
                return nlohmann::json::parse(a_json.c_str());
            } catch (...) {
                return nlohmann::json::object();
            }
        }

        std::vector<RE::Actor*> JsonActors(Tag, S a_json)
        {
            std::vector<RE::Actor*> out;
            auto root = Parse(a_json);
            auto* handler = RE::TESDataHandler::GetSingleton();
            if (!root.contains("actors") || !root["actors"].is_array() || !handler) {
                return out;
            }
            for (auto& entry : root["actors"]) {
                if (!entry.is_object() || !entry.contains("formid")) {
                    continue;
                }
                const auto local = static_cast<RE::FormID>(std::stoul(entry["formid"].get<std::string>(), nullptr, 16));
                const auto mod = entry.value("mod", std::string{});
                auto* form = mod.empty() ? RE::TESForm::LookupByID(local) : handler->LookupForm(local, mod);
                if (auto* actor = form ? form->As<RE::Actor>() : nullptr) {
                    out.push_back(actor);
                }
            }
            return out;
        }

        S JsonScene(Tag, S a_json)
        {
            auto root = Parse(a_json);
            return root.contains("scene") && root["scene"].is_string() ? S{ root["scene"].get<std::string>() } : S{};
        }

        std::vector<S> JsonMetadata(Tag, S a_json)
        {
            std::vector<S> out;
            auto root = Parse(a_json);
            if (root.contains("metadata") && root["metadata"].is_array()) {
                for (auto& item : root["metadata"]) {
                    if (item.is_string()) {
                        out.emplace_back(item.get<std::string>());
                    }
                }
            }
            return out;
        }

        bool Undressable(RE::TESObjectARMO* a_armor)
        {
            return a_armor && !a_armor->HasKeywordString("SexLabNoStrip") && !a_armor->HasKeywordString("OStimNoStrip");
        }

        std::vector<RE::TESObjectARMO*> WornArmor(Tag, RE::Actor* a_actor, std::int32_t a_mask)
        {
            std::vector<RE::TESObjectARMO*> out;
            if (!a_actor) {
                return out;
            }
            const auto mask = a_mask == -1 ? Adapter::GetUndressMask() : static_cast<std::uint32_t>(a_mask);
            for (std::uint32_t bit = 0; bit < 32; ++bit) {
                if (!(mask & (1u << bit))) {
                    continue;
                }
                auto* armor = a_actor->GetWornArmor(static_cast<RE::BGSBipedObjectForm::BipedObjectSlot>(1u << bit));
                if (Undressable(armor) && std::ranges::find(out, armor) == out.end()) {
                    out.push_back(armor);
                }
            }
            return out;
        }

        bool CanUndress(Tag, RE::TESForm* a_item)
        {
            auto* armor = a_item ? a_item->As<RE::TESObjectARMO>() : nullptr;
            return Undressable(armor);
        }

        bool IsWig(Tag, RE::Actor*, RE::TESObjectARMO* a_armor)
        {
            if (!a_armor) {
                return false;
            }
            const auto slots = a_armor->GetSlotMask().underlying();
            constexpr std::uint32_t hair = (1u << 1) | (1u << 11);
            return (slots & hair) != 0 && (slots & ~hair) == 0;
        }

        std::vector<RE::TESObjectARMO*> TrimArmors(Tag, std::vector<RE::TESObjectARMO*> a_items)
        {
            std::erase(a_items, nullptr);
            return a_items;
        }

        std::vector<RE::TESForm*> ShuffleForms(Tag, std::vector<RE::TESForm*> a_forms)
        {
            std::ranges::shuffle(a_forms, Rng());
            return a_forms;
        }

        std::vector<RE::Actor*> ShuffleActors(Tag, std::vector<RE::Actor*> a_actors)
        {
            std::ranges::shuffle(a_actors, Rng());
            return a_actors;
        }

        void RegisterForGameLoad(Tag, RE::TESForm* a_form) { Services::RegisterForGameLoad(a_form); }
        void SetNPCValue(Tag, RE::Actor* a_actor, S a_key, float a_value) { Services::SetNPCValue(a_actor, a_key.c_str(), a_value); }
        float GetNPCValue(Tag, RE::Actor* a_actor, S a_key) { return Services::GetNPCValue(a_actor, a_key.c_str()); }

        std::vector<std::int32_t> BoolsToInts(Tag, std::vector<bool> a_values)
        {
            std::vector<std::int32_t> out;
            for (bool v : a_values) {
                out.push_back(v ? 1 : 0);
            }
            return out;
        }

        std::vector<RE::TESForm*> RefsToForms(Tag, std::vector<RE::TESObjectREFR*> a_refs)
        {
            return std::vector<RE::TESForm*>(a_refs.begin(), a_refs.end());
        }

        std::vector<RE::TESObjectREFR*> FormsToRefs(Tag, std::vector<RE::TESForm*> a_forms)
        {
            std::vector<RE::TESObjectREFR*> out;
            for (auto* form : a_forms) {
                out.push_back(form ? form->AsReference() : nullptr);
            }
            return out;
        }

        S FormatDecimal(Tag, float a_value, std::int32_t a_places)
        {
            return std::format("{:.{}f}", a_value, std::clamp(a_places, 0, 9));
        }

        S Pad(Tag, S a_text, std::int32_t a_to, std::int32_t a_side, S a_char)
        {
            std::string text = a_text.c_str();
            const char fill = a_char.empty() ? ' ' : a_char.c_str()[0];
            if (static_cast<std::int32_t>(text.size()) >= a_to) {
                return text;
            }
            const std::string padding(static_cast<std::size_t>(a_to) - text.size(), fill);
            return a_side == 0 ? text + padding : padding + text;
        }

        std::vector<RE::Actor*> Followers(Tag, std::vector<RE::Actor*> a_actors)
        {
            std::vector<RE::Actor*> out;
            for (auto* actor : a_actors) {
                if (actor && actor->IsPlayerTeammate()) {
                    out.push_back(actor);
                }
            }
            return out;
        }

        std::vector<S> Strings(Tag, S a1, S a2, S a3, S a4, S a5, S a6, S a7, S a8, S a9, S a10)
        {
            std::vector<S> out;
            for (auto& s : { a1, a2, a3, a4, a5, a6, a7, a8, a9, a10 }) {
                if (!s.empty()) {
                    out.push_back(s);
                }
            }
            return out;
        }

        std::vector<RE::Actor*> SortByDistance(Tag, RE::TESObjectREFR* a_from, std::vector<RE::Actor*> a_actors)
        {
            std::erase(a_actors, nullptr);
            if (!a_from) {
                return a_actors;
            }
            const auto center = a_from->GetPosition();
            std::ranges::sort(a_actors, [&](RE::Actor* a, RE::Actor* b) { return a->GetPosition().GetSquaredDistance(center) < b->GetPosition().GetSquaredDistance(center); });
            return a_actors;
        }

        std::vector<RE::Actor*> RemoveGender(Tag, std::vector<RE::Actor*> a_actors, std::int32_t a_gender)
        {
            std::erase_if(a_actors, [&](RE::Actor* a) {
                auto* base = a ? a->GetActorBase() : nullptr;
                return !base || static_cast<std::int32_t>(base->GetSex()) == a_gender;
            });
            return a_actors;
        }

        std::vector<S> SplitRaw(Tag, S a_text, S a_separator)
        {
            std::vector<S> out;
            std::string_view text{ a_text.c_str() };
            const char sep = a_separator.empty() ? ',' : a_separator.c_str()[0];
            if (text.empty()) {
                return out;
            }
            std::size_t start = 0;
            while (true) {
                const auto end = text.find(sep, start);
                out.emplace_back(std::string{ text.substr(start, end == std::string_view::npos ? std::string_view::npos : end - start) });
                if (end == std::string_view::npos) {
                    break;
                }
                start = end + 1;
            }
            return out;
        }

        S RepeatJoin(Tag, S a_item, std::int32_t a_count, S a_separator)
        {
            std::string out;
            for (std::int32_t i = 0; i < a_count; ++i) {
                if (i) {
                    out += a_separator.c_str();
                }
                out += a_item.c_str();
            }
            return out;
        }

        std::vector<RE::TESForm*> RemoveCheap(Tag, std::vector<RE::TESForm*> a_forms, std::int32_t a_value)
        {
            std::erase_if(a_forms, [&](RE::TESForm* f) { return !f || f->GetGoldValue() < a_value; });
            return a_forms;
        }
    }

#define BIND(script, name, fn) a_vm->RegisterFunction(name, script, fn)

    bool Register(RE::BSScript::IVirtualMachine* a_vm)
    {
        BIND("FUOStimBridge", "GetUndressMask", GetUndressMask);
        BIND("FUOStimBridge", "SetUndressMask", SetUndressMask);
        BIND("FUOStimBridge", "ActionNames", ActionNames);
        BIND("FUOStimBridge", "FulfillsAction", FulfillsAction);
        BIND("FUOStimBridge", "FurnitureTypeOf", FurnitureTypeOf);
        BIND("FUOStimBridge", "NearestBed", NearestBed);
        BIND("FUOStimBridge", "JsonActors", JsonActors);
        BIND("FUOStimBridge", "JsonScene", JsonScene);
        BIND("FUOStimBridge", "JsonMetadata", JsonMetadata);
        BIND("FUOStimBridge", "WornArmor", WornArmor);
        BIND("FUOStimBridge", "CanUndress", CanUndress);
        BIND("FUOStimBridge", "IsWig", IsWig);
        BIND("FUOStimBridge", "TrimArmors", TrimArmors);
        BIND("FUOStimBridge", "ShuffleForms", ShuffleForms);
        BIND("FUOStimBridge", "ShuffleActors", ShuffleActors);
        BIND("FUOStimBridge", "RegisterForGameLoad", RegisterForGameLoad);
        BIND("FUOStimBridge", "SetNPCValue", SetNPCValue);
        BIND("FUOStimBridge", "GetNPCValue", GetNPCValue);
        BIND("FUOStimBridge", "BoolsToInts", BoolsToInts);
        BIND("FUOStimBridge", "RefsToForms", RefsToForms);
        BIND("FUOStimBridge", "FormsToRefs", FormsToRefs);
        BIND("FUOStimBridge", "FormatDecimal", FormatDecimal);
        BIND("FUOStimBridge", "Pad", Pad);
        BIND("FUOStimBridge", "Followers", Followers);
        BIND("FUOStimBridge", "Strings", Strings);
        BIND("FUOStimBridge", "SortByDistance", SortByDistance);
        BIND("FUOStimBridge", "RemoveGender", RemoveGender);
        BIND("FUOStimBridge", "RemoveCheap", RemoveCheap);
        BIND("FUOStimBridge", "SplitRaw", SplitRaw);
        BIND("FUOStimBridge", "RepeatJoin", RepeatJoin);
        return true;
    }

#undef BIND
}
