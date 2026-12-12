#include "sexlab/Actors.h"

#include "sexlab/Threads.h"
#include "sexlab/Translation.h"
#include "sexlab/Registry.h"

namespace Actors
{
    bool CanAnimate(RE::Actor* a_actor)
    {
        if (!a_actor || a_actor->IsDead() || a_actor->IsDisabled() || !a_actor->Is3DLoaded() || a_actor->IsChild() || a_actor->IsOnMount()) {
            return false;
        }
        if (Threads::IsActorActive(a_actor) || Threads::FindByActor(a_actor) >= 0) {
            return false;
        }
        static auto* forbidden = RE::TESDataHandler::GetSingleton()->LookupForm<RE::TESFaction>(0x049068, "SexLab.esm");
        return !(forbidden && a_actor->IsInFaction(forbidden));
    }

    namespace
    {
        std::unordered_map<RE::FormID, std::string> raceKeys;
        std::vector<std::pair<RE::BGSKeyword*, std::string>> keywordKeys;
        bool built{ false };

        bool Valid(RE::Actor* a_actor)
        {
            return a_actor && !a_actor->IsPlayerRef() && CanAnimate(a_actor);
        }

        bool GenderMatches(RE::Actor* a_actor, std::int32_t a_wanted, bool a_creatures)
        {
            const auto gender = Gender(a_actor);
            const bool creature = gender >= 2;
            if (creature != a_creatures) {
                return false;
            }
            switch (a_wanted) {
            case 0:
            case 1:
                return gender == a_wanted;
            case 3:
                return gender == 3;
            default:
                return true;
            }
        }
    }

    void BuildRaceKeys()
    {
        raceKeys.clear();
        keywordKeys.clear();
        built = true;
        auto* data = RE::TESDataHandler::GetSingleton();
        if (!data->LookupModByName("OCreatures.esp")) {
            logger::info("Race keys: OCreatures.esp not loaded");
            return;
        }
        for (auto* perk : data->GetFormArray<RE::BGSPerk>()) {
            const auto* file = perk ? perk->GetFile(0) : nullptr;
            if (!file || file->GetFilename() != "OCreatures.esp") {
                continue;
            }
            RE::BGSKeyword* keyword = nullptr;
            std::vector<RE::TESRace*> races;
            for (auto* item = perk->perkConditions.head; item; item = item->next) {
                const auto& fn = item->data.functionData;
                auto* param = static_cast<RE::TESForm*>(fn.params[0]);
                if (!param) {
                    continue;
                }
                if (fn.function == RE::FUNCTION_DATA::FunctionID::kHasKeyword) {
                    keyword = param->As<RE::BGSKeyword>();
                } else if (fn.function == RE::FUNCTION_DATA::FunctionID::kGetIsRace) {
                    if (auto* race = param->As<RE::TESRace>()) {
                        races.push_back(race);
                    }
                }
            }
            if (!keyword) {
                continue;
            }
            const auto key = Translation::RaceKeyFor(keyword->GetFormEditorID());
            if (key.empty()) {
                continue;
            }
            keywordKeys.emplace_back(keyword, key);
            for (auto* race : races) {
                raceKeys.try_emplace(race->GetFormID(), key);
            }
        }
        logger::info("Race keys: {} creature types, {} listed races", keywordKeys.size(), raceKeys.size());
    }

    void AddRaceKey(RE::TESRace* a_race, std::string_view a_key)
    {
        if (a_race && !a_key.empty()) {
            if (!built) {
                BuildRaceKeys();
            }
            raceKeys[a_race->GetFormID()] = a_key;
        }
    }

    std::vector<RE::TESRace*> RacesForKey(std::string_view a_key)
    {
        std::vector<RE::TESRace*> out;
        for (auto* race : RE::TESDataHandler::GetSingleton()->GetFormArray<RE::TESRace>()) {
            if (race && GetRaceKey(race) == a_key) {
                out.push_back(race);
            }
        }
        return out;
    }

    std::string GetRaceKey(RE::TESRace* a_race)
    {
        if (!a_race) {
            return {};
        }
        if (!built) {
            BuildRaceKeys();
        }
        if (const auto it = raceKeys.find(a_race->GetFormID()); it != raceKeys.end()) {
            return it->second;
        }
        for (const auto& [keyword, key] : keywordKeys) {
            if (a_race->HasKeyword(keyword)) {
                return key;
            }
        }
        return {};
    }

    std::int32_t Sex(RE::Actor* a_actor)
    {
        if (!a_actor) {
            return -1;
        }
        if (const auto forced = Registry::GetForcedSex(a_actor); forced >= 0) {
            return forced;
        }
        const auto* base = a_actor->GetActorBase();
        const auto female = base && base->GetSex() == RE::SEX::kFemale;
        if (!a_actor->HasKeywordString("ActorTypeNPC")) {
            return female ? 4 : 3;
        }
        return female ? 1 : 0;
    }

    std::int32_t Validate(RE::Actor* a_actor)
    {
        if (!a_actor) {
            return -1;
        }
        if (a_actor->IsChild()) {
            return -2;
        }
        if (Threads::IsActorActive(a_actor) || Threads::FindByActor(a_actor) >= 0) {
            return -10;
        }
        static auto* forbidden = RE::TESDataHandler::GetSingleton()->LookupForm<RE::TESFaction>(0x049068, "SexLab.esm");
        if (forbidden && a_actor->IsInFaction(forbidden)) {
            return -11;
        }
        if (!a_actor->Is3DLoaded()) {
            return -12;
        }
        if (a_actor->IsDead()) {
            return -13;
        }
        if (a_actor->IsDisabled()) {
            return -14;
        }
        if (a_actor->AsActorState() && a_actor->AsActorState()->IsFlying()) {
            return -15;
        }
        if (a_actor->IsOnMount()) {
            return -16;
        }
        if (!a_actor->HasKeywordString("ActorTypeNPC") && GetRaceKey(a_actor->GetRace()).empty()) {
            return -18;
        }
        return 1;
    }

    std::int32_t Gender(RE::Actor* a_actor)
    {
        if (!a_actor) {
            return -1;
        }
        if (const auto forced = Registry::GetForcedSex(a_actor); forced >= 0) {
            constexpr std::int32_t map[] = { 0, 1, 1, 2, 3 };
            return forced < 5 ? map[forced] : 0;
        }
        const auto* base = a_actor->GetActorBase();
        const auto sex = base && base->GetSex() == RE::SEX::kFemale ? 1 : 0;
        return a_actor->HasKeywordString("ActorTypeNPC") ? sex : sex + 2;
    }

    std::vector<RE::Actor*> Find(const Filter& a_filter)
    {
        std::vector<RE::Actor*> out;
        if (!a_filter.center || a_filter.gender < -1 || a_filter.gender > 3 || a_filter.radius < 0.1f) {
            return out;
        }
        const bool creatures = !a_filter.raceKey.empty() || a_filter.gender >= 2;
        const auto origin = a_filter.center->GetPosition();
        auto* lists = RE::ProcessLists::GetSingleton();
        if (!lists) {
            return out;
        }
        for (auto& handle : lists->highActorHandles) {
            auto ptr = handle.get();
            auto* actor = ptr.get();
            if (!actor || actor == a_filter.center || std::find(a_filter.ignore.begin(), a_filter.ignore.end(), actor) != a_filter.ignore.end()) {
                continue;
            }
            if (actor->GetPosition().GetDistance(origin) > a_filter.radius || !Valid(actor) || !GenderMatches(actor, a_filter.gender, creatures)) {
                continue;
            }
            if (!a_filter.raceKey.empty() && GetRaceKey(actor->GetRace()) != a_filter.raceKey) {
                continue;
            }
            if (a_filter.faction && actor->IsInFaction(a_filter.faction) != a_filter.hasFaction) {
                continue;
            }
            if (a_filter.slotMask != 0 && (actor->GetWornArmor(static_cast<RE::BGSBipedObjectForm::BipedObjectSlot>(a_filter.slotMask)) != nullptr) != a_filter.hasWornForm) {
                continue;
            }
            out.push_back(actor);
        }
        static std::mt19937 rng{ std::random_device{}() };
        std::shuffle(out.begin(), out.end(), rng);
        return out;
    }
}
