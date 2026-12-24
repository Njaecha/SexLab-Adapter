#include "sexlab/Translation.h"

#include "PluginInterface/Graph/Node.h"

#include <nlohmann/json.hpp>
#include <set>

namespace Translation
{
    namespace
    {
        constexpr auto kPath = "Data\\SKSE\\Plugins\\SexLabAdapter\\translation.json";

        using Map = std::unordered_map<std::string, std::vector<std::string>>;

        Map ostimActionToSL;
        Map ostimSceneTagToSL;
        Map ostimActorTagToSL;
        Map slToActions;
        Map slToSceneTags;
        std::unordered_set<std::string> aggressionTags;
        std::vector<std::string> aggressionSceneTags;
        std::string alwaysBlacklist;
        std::string deviceSceneTag;
        std::unordered_set<std::string> deviceRequestTags;
        std::unordered_map<std::string, std::string> raceKeys;
        std::unordered_map<std::string, std::pair<std::int32_t, std::int32_t>> interactions;
        std::unordered_map<std::string, std::vector<std::string>> nameTags;

        std::unordered_set<std::string> warned;
        std::mutex warnLock;

        std::string Lower(std::string_view a_str)
        {
            std::string out{ a_str };
            for (auto& c : out) {
                c = static_cast<char>(std::tolower(static_cast<unsigned char>(c)));
            }
            return out;
        }

        void LoadMap(const nlohmann::json& a_root, const char* a_key, Map& a_forward, Map* a_reverse)
        {
            if (!a_root.contains(a_key)) {
                return;
            }
            for (const auto& [ostim, list] : a_root.at(a_key).items()) {
                auto tags = list.get<std::vector<std::string>>();
                if (a_reverse) {
                    for (const auto& tag : tags) {
                        (*a_reverse)[Lower(tag)].push_back(ostim);
                    }
                }
                a_forward[Lower(ostim)] = std::move(tags);
            }
        }

        std::string Join(const std::vector<std::string>& a_list)
        {
            std::string out;
            std::unordered_set<std::string> seen;
            for (const auto& s : a_list) {
                if (s.empty() || !seen.insert(s).second) {
                    continue;
                }
                if (!out.empty()) {
                    out += ',';
                }
                out += s;
            }
            return out;
        }

        void Append(std::vector<std::string>& a_into, const std::vector<std::string>& a_from)
        {
            a_into.insert(a_into.end(), a_from.begin(), a_from.end());
        }

        void WarnOnce(const std::string& a_tag)
        {
            std::scoped_lock guard{ warnLock };
            if (warned.insert(a_tag).second) {
                logger::info("Translation: SL tag '{}' has no OStim mapping, ignored", a_tag);
            }
        }

        struct Groups
        {
            std::vector<std::vector<std::string>> actions;
            std::vector<std::vector<std::string>> sceneTags;
            bool aggressive{ false };
        };

        void Classify(const std::vector<std::string>& a_tags, Groups& a_out)
        {
            for (const auto& tag : a_tags) {
                if (aggressionTags.contains(tag)) {
                    a_out.aggressive = true;
                } else if (const auto it = slToActions.find(tag); it != slToActions.end()) {
                    a_out.actions.push_back(it->second);
                } else if (const auto st = slToSceneTags.find(tag); st != slToSceneTags.end()) {
                    a_out.sceneTags.push_back(st->second);
                } else {
                    WarnOnce(tag);
                }
            }
        }

        std::vector<std::string> Flatten(const std::vector<std::vector<std::string>>& a_groups)
        {
            std::vector<std::string> out;
            for (const auto& g : a_groups) {
                Append(out, g);
            }
            return out;
        }

        std::vector<std::string> Firsts(const std::vector<std::vector<std::string>>& a_groups)
        {
            std::vector<std::string> out;
            for (const auto& g : a_groups) {
                if (!g.empty()) {
                    out.push_back(g.front());
                }
            }
            return out;
        }
    }

    void Load()
    {
        try {
            std::ifstream file{ kPath };
            if (!file.is_open()) {
                logger::error("Translation: {} not found", kPath);
                return;
            }
            const auto root = nlohmann::json::parse(file);
            LoadMap(root, "actions", ostimActionToSL, &slToActions);
            LoadMap(root, "sceneTags", ostimSceneTagToSL, &slToSceneTags);
            LoadMap(root, "actorTags", ostimActorTagToSL, nullptr);
            for (const auto& tag : root.at("aggressionTags")) {
                aggressionTags.insert(Lower(tag.get<std::string>()));
            }
            for (const auto& tag : aggressionTags) {
                if (const auto it = slToSceneTags.find(tag); it != slToSceneTags.end()) {
                    Append(aggressionSceneTags, it->second);
                }
            }
            alwaysBlacklist = root.value("sceneTagBlacklist", "");
            deviceSceneTag = Lower(root.value("deviceSceneTag", ""));
            for (const auto& tag : root.value("deviceRequestTags", std::vector<std::string>{})) {
                deviceRequestTags.insert(Lower(tag));
            }
            if (const auto it = root.find("raceKeys"); it != root.end()) {
                for (const auto& [keyword, key] : it->items()) {
                    raceKeys[Lower(keyword)] = key.get<std::string>();
                }
            }
            if (const auto it = root.find("nameTags"); it != root.end()) {
                for (const auto& [tag, hints] : it->items()) {
                    auto& list = nameTags[Lower(tag)];
                    for (const auto& hint : hints) {
                        list.push_back(Lower(hint.get<std::string>()));
                    }
                }
            }
            if (const auto it = root.find("interactions"); it != root.end()) {
                for (const auto& [action, types] : it->items()) {
                    interactions[Lower(action)] = { types.at(0).get<std::int32_t>(), types.at(1).get<std::int32_t>() };
                }
            }
            logger::info("Translation: {} actions, {} scene tags, {} actor tags, aggression scene tags '{}'",
                ostimActionToSL.size(), ostimSceneTagToSL.size(), ostimActorTagToSL.size(), Join(aggressionSceneTags));
        } catch (const std::exception& e) {
            logger::error("Translation: failed to parse {}: {}", kPath, e.what());
        }
    }

    std::optional<std::pair<std::int32_t, std::int32_t>> InteractionFor(std::string_view a_action)
    {
        const auto it = interactions.find(Lower(a_action));
        if (it == interactions.end()) {
            return std::nullopt;
        }
        return it->second;
    }

    const std::vector<std::string>& NameHintsFor(std::string_view a_tag)
    {
        static const std::vector<std::string> none;
        const auto it = nameTags.find(Lower(a_tag));
        return it != nameTags.end() ? it->second : none;
    }

    std::vector<std::string> AllRaceKeys()
    {
        std::set<std::string> keys;
        for (const auto& [keyword, key] : raceKeys) {
            keys.insert(key);
        }
        return { keys.begin(), keys.end() };
    }

    std::string RaceKeyFor(std::string_view a_keyword)
    {
        const auto it = raceKeys.find(Lower(a_keyword));
        return it != raceKeys.end() ? it->second : std::string{};
    }

    bool IsAggressionTag(std::string_view a_tag)
    {
        return aggressionTags.contains(Lower(a_tag));
    }

    bool ActionHasTag(std::string_view a_action, std::string_view a_slTag)
    {
        const auto it = ostimActionToSL.find(Lower(a_action));
        if (it == ostimActionToSL.end()) {
            return false;
        }
        const auto wanted = Lower(a_slTag);
        return std::any_of(it->second.begin(), it->second.end(), [&](const std::string& t) { return Lower(t) == wanted; });
    }

    std::vector<std::string> SLTagsFromIds(const std::vector<std::string>& a_actions, const std::vector<std::string>& a_sceneTags, const std::vector<std::string>& a_actorTags)
    {
        std::vector<std::string> out;
        const auto add = [&](const Map& a_map, const std::string& a_id) {
            if (const auto it = a_map.find(Lower(a_id)); it != a_map.end()) {
                Append(out, it->second);
            }
        };
        for (const auto& id : a_actions) {
            add(ostimActionToSL, id);
        }
        for (const auto& id : a_sceneTags) {
            add(ostimSceneTagToSL, id);
        }
        for (const auto& id : a_actorTags) {
            add(ostimActorTagToSL, id);
        }
        std::unordered_set<std::string> seen;
        std::erase_if(out, [&](const std::string& s) { return !seen.insert(Lower(s)).second; });
        return out;
    }

    std::vector<std::string> SLTags(OStim::Node* a_node)
    {
        std::vector<std::string> out;
        if (!a_node) {
            return out;
        }
        const auto add = [&](const Map& a_map, const char* a_id) {
            if (!a_id) {
                return;
            }
            if (const auto it = a_map.find(Lower(a_id)); it != a_map.end()) {
                Append(out, it->second);
            }
        };
        for (std::uint32_t i = 0; i < a_node->getActionCount(); ++i) {
            const auto action = a_node->getAction(i);
            const auto type = action ? action->getType() : nullptr;
            add(ostimActionToSL, type ? type->getActionID() : nullptr);
        }
        for (std::uint32_t i = 0; i < a_node->getTagCount(); ++i) {
            const auto tag = a_node->getTag(i);
            add(ostimSceneTagToSL, tag ? tag->getTagID() : nullptr);
        }
        for (std::uint32_t i = 0; i < a_node->getActorCount(); ++i) {
            const auto actor = a_node->getActor(i);
            if (!actor) {
                continue;
            }
            for (std::uint32_t t = 0; t < actor->getTagCount(); ++t) {
                const auto tag = actor->getTag(t);
                add(ostimActorTagToSL, tag ? tag->getTagID() : nullptr);
            }
        }
        std::unordered_set<std::string> seen;
        std::erase_if(out, [&](const std::string& s) { return !seen.insert(Lower(s)).second; });
        return out;
    }

    bool IsSexual(const std::vector<std::string>& a_slTags)
    {
        static const std::unordered_set<std::string> sexual{
            "anal", "blowjob", "boobjob", "breastfeeding", "breastsucking", "buttjob", "cunnilingus", "deepthroat", "facesitting", "facial",
            "fingering", "fisting", "footjob", "grinding", "handjob", "masturbation", "oral", "penetration", "rimming", "toys", "tribadism", "vaginal"
        };
        return std::ranges::any_of(a_slTags, [](const std::string& a_tag) { return sexual.contains(Lower(a_tag)); });
    }

    bool IsBlacklisted(const std::vector<std::string>& a_sceneTags, bool a_devices)
    {
        const auto list = "," + Lower(alwaysBlacklist) + ",";
        const bool shown = a_devices && IsDeviceScene(a_sceneTags);
        return std::ranges::any_of(a_sceneTags, [&](const std::string& a_tag) {
            const auto tag = Lower(a_tag);
            return !tag.empty() && !(shown && tag == "sexlabobject") && list.contains("," + tag + ",");
        });
    }

    bool IsDeviceScene(const std::vector<std::string>& a_sceneTags)
    {
        const auto has = [&](std::string_view a_wanted) { return std::ranges::any_of(a_sceneTags, [&](const std::string& a_tag) { return Lower(a_tag) == a_wanted; }); };
        return !deviceSceneTag.empty() && has(deviceSceneTag) && has("sexlabobject");
    }

    bool AsksForDevice(const std::vector<std::string>& a_requestTags)
    {
        return std::ranges::any_of(a_requestTags, [](const std::string& a_tag) { return deviceRequestTags.contains(Lower(a_tag)); });
    }

    bool WantsAggression(const Requests::Request& a_request, bool a_hasVictim)
    {
        const auto listed = [](const std::vector<std::string>& a_tags) { return std::ranges::any_of(a_tags, [](const std::string& a_tag) { return IsAggressionTag(a_tag); }); };
        if (a_hasVictim) {
            return true;
        }
        if (listed(a_request.suppress) && !a_request.HasContext("aggressive")) {
            return false;
        }
        return listed(a_request.tags) || listed(a_request.optional) || listed(a_request.contexts);
    }

    std::vector<Query> BuildQueries(const Requests::Request& a_request, bool a_hasVictim)
    {
        Groups required;
        Classify(a_request.tags, required);
        Groups optional;
        Classify(a_request.optional, optional);
        Groups blocked;
        Classify(a_request.suppress, blocked);

        bool aggressive = a_hasVictim || required.aggressive || optional.aggressive;
        for (const auto& context : a_request.contexts) {
            aggressive |= aggressionTags.contains(context);
        }
        if (blocked.aggressive && !a_hasVictim && !a_request.HasContext("aggressive")) {
            aggressive = false;
        }

        std::vector<std::string> sceneBlacklist = Flatten(blocked.sceneTags);
        if (!alwaysBlacklist.empty()) {
            sceneBlacklist.push_back(alwaysBlacklist);
        }
        if (!aggressive) {
            Append(sceneBlacklist, aggressionSceneTags);
        }
        const auto blacklist = Join(sceneBlacklist);
        const auto actionBlacklist = Join(Flatten(blocked.actions));
        const auto anyScene = aggressive ? Join(aggressionSceneTags) : std::string{};

        std::string allScenes;
        std::string anyActions;
        std::string allActions;
        if (a_request.requireAll) {
            allScenes = Join(Firsts(required.sceneTags));
            if (required.actions.size() > 1) {
                allActions = Join(Firsts(required.actions));
                anyActions = Join(Flatten(optional.actions));
            } else {
                auto any = Flatten(required.actions);
                Append(any, Flatten(optional.actions));
                anyActions = Join(any);
            }
        } else {
            auto any = Flatten(required.actions);
            Append(any, Flatten(optional.actions));
            anyActions = Join(any);
        }

        std::vector<Query> queries;
        const auto push = [&](Query q) {
            if (std::find(queries.begin(), queries.end(), q) == queries.end()) {
                queries.push_back(std::move(q));
            }
        };
        push({ anyScene, allScenes, blacklist, anyActions, allActions, actionBlacklist });
        if (!allActions.empty()) {
            auto any = Flatten(required.actions);
            Append(any, Flatten(optional.actions));
            push({ anyScene, allScenes, blacklist, Join(any), "", actionBlacklist });
        }
        push({ anyScene, allScenes, blacklist, "", "", actionBlacklist });
        push({ anyScene, "", blacklist, "", "", actionBlacklist });
        push({ "", "", alwaysBlacklist, "", "", "" });
        return queries;
    }
}
