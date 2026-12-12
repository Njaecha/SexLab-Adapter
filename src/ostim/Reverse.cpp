#include "ostim/Reverse.h"

#include <nlohmann/json.hpp>

namespace Reverse
{
    namespace
    {
        constexpr auto kPath = "Data\\SKSE\\Plugins\\FrameworkUnifier\\translation.json";

        std::unordered_map<std::string, std::vector<std::string>> sceneTags;
        std::unordered_map<std::string, DerivedAction> actions;
        std::unordered_map<std::string, std::vector<std::string>> actionTags;
        std::vector<std::pair<std::int32_t, std::int32_t>> interactionPairs;
        std::map<std::pair<std::int32_t, std::int32_t>, std::vector<std::string>> interactionActions;

        bool Has(const std::vector<std::string>& a_list, std::string_view a_value)
        {
            return std::ranges::find(a_list, a_value) != a_list.end();
        }

        void Add(std::vector<DerivedAction>& a_out, DerivedAction a_action, std::size_t a_count)
        {
            const auto last = a_count > 0 ? static_cast<std::int32_t>(a_count - 1) : 0;
            a_action.actor = std::min(a_action.actor, last);
            a_action.target = std::min(a_action.target, last);
            for (const auto& existing : a_out) {
                if (existing.id == a_action.id && existing.actor == a_action.actor && existing.target == a_action.target) {
                    return;
                }
            }
            a_out.push_back(std::move(a_action));
        }

        void LoadList(const nlohmann::json& a_object, std::unordered_map<std::string, std::vector<std::string>>& a_out)
        {
            for (auto& [key, list] : a_object.items()) {
                auto& out = a_out[Lower(key)];
                for (auto& item : list) {
                    out.push_back(Lower(item.get<std::string>()));
                }
            }
        }
    }

    std::string Lower(std::string_view a_str)
    {
        std::string out{ a_str };
        for (auto& c : out) {
            c = static_cast<char>(std::tolower(static_cast<unsigned char>(c)));
        }
        return out;
    }

    std::vector<std::string> Split(std::string_view a_text, char a_separator)
    {
        std::vector<std::string> out;
        std::size_t start = 0;
        while (start <= a_text.size()) {
            const auto end = a_text.find(a_separator, start);
            auto item = a_text.substr(start, end == std::string_view::npos ? std::string_view::npos : end - start);
            while (!item.empty() && item.front() == ' ') {
                item.remove_prefix(1);
            }
            while (!item.empty() && item.back() == ' ') {
                item.remove_suffix(1);
            }
            out.push_back(Lower(item));
            if (end == std::string_view::npos) {
                break;
            }
            start = end + 1;
        }
        return out;
    }

    bool HasSchlong(RE::Actor* a_actor)
    {
        if (!a_actor) {
            return false;
        }
        auto* handler = RE::TESDataHandler::GetSingleton();
        if (auto* faction = handler ? handler->LookupForm<RE::TESFaction>(0x043A43, "SexLab.esm") : nullptr; faction && a_actor->IsInFaction(faction)) {
            const auto rank = a_actor->GetFactionRank(faction, a_actor->IsPlayerRef());
            if (rank >= 0) {
                return rank == 0 || rank == 2;
            }
        }
        auto* base = a_actor->GetActorBase();
        return base && base->GetSex() == RE::SEX::kMale;
    }

    void Load()
    {
        std::ifstream file{ kPath };
        if (!file) {
            logger::error("translation file missing: {}", kPath);
            return;
        }
        nlohmann::json root;
        try {
            root = nlohmann::json::parse(file);
        } catch (const std::exception& e) {
            logger::error("translation file unreadable: {}", e.what());
            return;
        }

        if (auto it = root.find("actions"); it != root.end() && it->is_object()) {
            LoadList(*it, actionTags);
        }
        if (auto it = root.find("interactions"); it != root.end() && it->is_object()) {
            for (auto& [action, pair] : it->items()) {
                if (!pair.is_array() || pair.size() != 2) {
                    continue;
                }
                const std::pair<std::int32_t, std::int32_t> key{ pair[0].get<std::int32_t>(), pair[1].get<std::int32_t>() };
                if (!interactionActions.contains(key)) {
                    interactionPairs.push_back(key);
                }
                interactionActions[key].push_back(Lower(action));
            }
        }

        const auto from = root.find("fromSexLab");
        if (from == root.end() || !from->is_object()) {
            logger::warn("translation file has no fromSexLab section");
            return;
        }
        if (auto it = from->find("sceneTags"); it != from->end() && it->is_object()) {
            LoadList(*it, sceneTags);
        }
        if (auto it = from->find("actionTags"); it != from->end() && it->is_object()) {
            for (auto& [action, tags] : it->items()) {
                auto& out = actionTags[Lower(action)];
                out.clear();
                for (auto& tag : tags) {
                    out.push_back(Lower(tag.get<std::string>()));
                }
            }
        }
        if (auto it = from->find("actions"); it != from->end() && it->is_object()) {
            for (auto& [sl, row] : it->items()) {
                if (row.is_array() && row.size() == 3) {
                    actions[Lower(sl)] = { Lower(row[0].get<std::string>()), row[1].get<std::int32_t>(), row[2].get<std::int32_t>() };
                }
            }
        }
        logger::info("translation loaded: {} scene tags, {} actions", sceneTags.size(), actions.size());
    }

    std::vector<std::string> SceneTags(const std::vector<std::string>& a_slTags)
    {
        std::vector<std::string> out;
        auto push = [&](std::string a_tag) {
            if (!a_tag.empty() && !Has(out, a_tag)) {
                out.push_back(std::move(a_tag));
            }
        };
        for (const auto& raw : a_slTags) {
            const auto tag = Lower(raw);
            push(tag);
            if (auto it = sceneTags.find(tag); it != sceneTags.end()) {
                for (const auto& mapped : it->second) {
                    push(mapped);
                }
            }
        }
        return out;
    }

    std::vector<DerivedAction> Actions(const std::vector<std::string>& a_slTags, const std::vector<bool>& a_males)
    {
        std::vector<std::string> tags;
        for (const auto& raw : a_slTags) {
            tags.push_back(Lower(raw));
        }
        const auto count = a_males.size();
        std::vector<DerivedAction> out;
        for (const auto& tag : tags) {
            if (auto it = actions.find(tag); it != actions.end()) {
                Add(out, it->second, count);
            }
        }
        if (Has(tags, "oral") && !Has(tags, "blowjob") && !Has(tags, "cunnilingus") && count >= 2) {
            if (a_males[1]) {
                Add(out, { "blowjob", 0, 1 }, count);
            } else {
                Add(out, { "vulvaleating", 1, 0 }, count);
            }
        }
        if (Has(tags, "masturbation") && count >= 1) {
            Add(out, { a_males[0] ? "malemasturbation" : "femalemasturbation", 0, 0 }, count);
        }
        return out;
    }

    std::vector<DerivedAction> Actions(const std::vector<std::string>& a_slTags, const std::vector<RE::Actor*>& a_actors)
    {
        std::vector<bool> males;
        for (auto* actor : a_actors) {
            males.push_back(HasSchlong(actor));
        }
        return Actions(a_slTags, males);
    }

    std::vector<std::string> ActionTags(std::string_view a_action)
    {
        if (auto it = actionTags.find(Lower(a_action)); it != actionTags.end()) {
            return it->second;
        }
        return {};
    }

    std::vector<std::size_t> OStimOrder(const std::vector<bool>& a_males)
    {
        std::vector<std::size_t> order(a_males.size());
        for (std::size_t i = 0; i < order.size(); ++i) {
            order[i] = i;
        }
        std::ranges::stable_sort(order, [&](std::size_t a, std::size_t b) { return a_males[a] && !a_males[b]; });
        return order;
    }

    void Reorder(std::vector<DerivedAction>& a_actions, const std::vector<std::size_t>& a_order)
    {
        std::vector<std::int32_t> slToOStim(a_order.size());
        for (std::size_t i = 0; i < a_order.size(); ++i) {
            slToOStim[a_order[i]] = static_cast<std::int32_t>(i);
        }
        for (auto& action : a_actions) {
            if (action.actor >= 0 && action.actor < static_cast<std::int32_t>(slToOStim.size())) {
                action.actor = slToOStim[action.actor];
            }
            if (action.target >= 0 && action.target < static_cast<std::int32_t>(slToOStim.size())) {
                action.target = slToOStim[action.target];
            }
        }
    }

    std::vector<DerivedAction> ActionsFromInteractions(const std::vector<std::uint32_t>& a_masks, const std::vector<bool>& a_schlongs)
    {
        std::vector<DerivedAction> out;
        const auto count = a_masks.size();
        auto has = [&](std::size_t a_index, std::int32_t a_bit) { return a_bit >= 0 && a_bit < 32 && (a_masks[a_index] & (1u << a_bit)) != 0; };
        for (const auto& pair : interactionPairs) {
            const auto& names = interactionActions[pair];
            for (std::size_t i = 0; i < count; ++i) {
                for (std::size_t j = 0; j < count; ++j) {
                    if (i == j || (pair.first == pair.second && j < i) || !has(i, pair.first) || !has(j, pair.second)) {
                        continue;
                    }
                    std::string name = names.front();
                    const bool targetSchlong = j < a_schlongs.size() && a_schlongs[j];
                    if (pair == std::pair{ 17, 18 }) {
                        name = targetSchlong ? "blowjob" : "vulvaleating";
                    } else if (pair == std::pair{ 7, 8 }) {
                        name = targetSchlong ? "handjob" : "vaginalfingering";
                    }
                    Add(out, { name, static_cast<std::int32_t>(i), static_cast<std::int32_t>(j) }, count);
                }
            }
        }
        return out;
    }
}
