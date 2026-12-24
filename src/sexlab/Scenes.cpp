#include "sexlab/Scenes.h"

#include "sexlab/Translation.h"

#include <nlohmann/json.hpp>

#include <charconv>
#include <fstream>
#include <shared_mutex>

namespace Scenes
{
    namespace
    {
        std::shared_mutex lock;
        std::unordered_map<std::string, Scene> scenes;
        std::vector<std::string> order;
        std::vector<std::string> listed;
        std::unordered_map<std::string, std::string> byName;
        std::atomic_bool ready{ false };

        std::vector<std::string> Strings(const nlohmann::json& a_node)
        {
            std::vector<std::string> out;
            if (a_node.is_array()) {
                for (const auto& v : a_node) {
                    if (v.is_string()) {
                        out.push_back(Lower(v.get<std::string>()));
                    }
                }
            }
            return out;
        }

        // Of base OStim's own scenes only the sexual ones; the rest are idles, hugs and the like.
        bool Offered(const Scene& a_scene, bool a_devices = false)
        {
            return !a_scene.transition && a_scene.firstStage.empty() && (!a_scene.id.starts_with("ostim") || Translation::IsSexual(a_scene.slTags)) && !Translation::IsBlacklisted(a_scene.tags, a_devices);
        }

        // Packs name an animation's stages Name-1, Name-2 and so on. A stage 1 that is a transition doesn't count.
        std::string PreviousStage(const std::unordered_map<std::string, Scene>& a_scenes, const std::string& a_id)
        {
            const auto dash = a_id.rfind('-');
            if (dash == std::string::npos) {
                return {};
            }
            std::int32_t number = 0;
            const auto* end = a_id.data() + a_id.size();
            if (const auto [ptr, error] = std::from_chars(a_id.data() + dash + 1, end, number); error != std::errc{} || ptr != end) {
                return {};
            }
            auto previous = a_id.substr(0, dash + 1) + std::to_string(number - 1);
            const auto it = a_scenes.find(previous);
            return it != a_scenes.end() && !it->second.transition ? previous : std::string{};
        }

        // SexLab tags describe a whole animation, so its first stage gets the tags of every stage.
        void LinkStages(std::unordered_map<std::string, Scene>& a_scenes)
        {
            for (auto& [id, scene] : a_scenes) {
                for (auto previous = PreviousStage(a_scenes, id); !previous.empty(); previous = PreviousStage(a_scenes, previous)) {
                    scene.firstStage = previous;
                }
            }
            for (const auto& [id, scene] : a_scenes) {
                if (scene.firstStage.empty()) {
                    continue;
                }
                auto& tags = a_scenes.at(scene.firstStage).slTags;
                for (const auto& tag : scene.slTags) {
                    if (std::ranges::find(tags, tag) == tags.end()) {
                        tags.push_back(tag);
                    }
                }
            }
        }

        void Scan()
        {
            const std::filesystem::path root{ "Data\\SKSE\\Plugins\\OStim\\scenes" };
            std::unordered_map<std::string, Scene> found;
            std::vector<std::string> ids;
            std::error_code ec;
            for (std::filesystem::recursive_directory_iterator it{ root, ec }, end; !ec && it != end; it.increment(ec)) {
                if (!it->is_regular_file() || Lower(it->path().extension().string()) != ".json") {
                    continue;
                }
                try {
                    std::ifstream file{ it->path() };
                    const auto json = nlohmann::json::parse(file, nullptr, true, true);
                    Scene scene;
                    scene.id = Lower(it->path().stem().string());
                    scene.name = json.value("name", it->path().stem().string());
                    if (scene.name.starts_with('$')) {
                        scene.name.erase(0, 1);
                    }
                    scene.modpack = json.value("modpack", "");
                    scene.furniture = Lower(json.value("furniture", ""));
                    scene.transition = json.contains("destination");
                    if (const auto it = json.find("noRandomSelection"); it != json.end() && it->is_boolean()) {
                        scene.noRandom = it->get<bool>();
                    }
                    scene.tags = Strings(json.value("tags", nlohmann::json::array()));
                    std::vector<std::string> actorTags;
                    for (const auto& actor : json.value("actors", nlohmann::json::array())) {
                        Position pos;
                        pos.sex = Lower(actor.value("intendedSex", ""));
                        pos.tags = Strings(actor.value("tags", nlohmann::json::array()));
                        if (actor.contains("type") && actor["type"].is_string()) {
                            pos.raceKey = Translation::RaceKeyFor("OCr" + actor["type"].get<std::string>() + "Race");
                        }
                        actorTags.insert(actorTags.end(), pos.tags.begin(), pos.tags.end());
                        scene.positions.push_back(std::move(pos));
                    }
                    for (const auto& action : json.value("actions", nlohmann::json::array())) {
                        if (action.contains("type") && action["type"].is_string()) {
                            scene.actions.push_back(Lower(action["type"].get<std::string>()));
                        }
                    }
                    scene.slTags = Translation::SLTagsFromIds(scene.actions, scene.tags, actorTags);
                    if (!found.contains(scene.id)) {
                        ids.push_back(scene.id);
                    }
                    found[scene.id] = std::move(scene);
                } catch (const std::exception& e) {
                    logger::warn("Scenes: skipped {}: {}", it->path().string(), e.what());
                }
            }
            LinkStages(found);
            std::unique_lock guard{ lock };
            scenes = std::move(found);
            order = std::move(ids);
            byName.clear();
            listed.clear();
            for (const auto& id : order) {
                if (!scenes[id].transition && scenes[id].firstStage.empty()) {
                    byName.try_emplace(Lower(scenes[id].name), id);
                }
                if (Offered(scenes[id])) {
                    listed.push_back(id);
                }
            }
            ready = true;
            logger::info("Scenes: indexed {} OStim scenes, {} animations", order.size(), listed.size());
        }

        bool Matches(const Scene& a_scene, const Filter& a_filter)
        {
            if (!Offered(a_scene, a_filter.devices) || !a_scene.enabled) {
                return false;
            }
            if (a_scene.noRandom && !a_filter.aggression && a_filter.required.empty() && a_filter.optional.empty()) {
                return false;
            }
            if (a_filter.actorCount > 0 && static_cast<std::int32_t>(a_scene.positions.size()) != a_filter.actorCount) {
                return false;
            }
            std::int32_t males = 0;
            std::int32_t females = 0;
            std::int32_t creatures = 0;
            bool race = a_filter.raceKey.empty();
            for (const auto& pos : a_scene.positions) {
                if (!pos.raceKey.empty()) {
                    ++creatures;
                    race |= Lower(pos.raceKey) == Lower(a_filter.raceKey);
                } else if (pos.sex == "female") {
                    ++females;
                } else {
                    ++males;
                }
            }
            if (!race || (a_filter.males >= 0 && males != a_filter.males) || (a_filter.females >= 0 && females != a_filter.females) ||
                (a_filter.creatures >= 0 && creatures != a_filter.creatures)) {
                return false;
            }
            for (const auto& tag : a_filter.suppress) {
                if (HasTag(a_scene, tag)) {
                    return false;
                }
            }
            for (const auto& tag : a_filter.required) {
                if (!HasTag(a_scene, tag)) {
                    return false;
                }
            }
            if (!a_filter.optional.empty()) {
                return std::any_of(a_filter.optional.begin(), a_filter.optional.end(), [&](const std::string& t) { return HasTag(a_scene, t); });
            }
            return true;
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

    bool HasTag(const Scene& a_scene, std::string_view a_tag)
    {
        const auto wanted = Lower(a_tag);
        const auto eq = [&](const std::string& t) { return Lower(t) == wanted; };
        if (std::any_of(a_scene.slTags.begin(), a_scene.slTags.end(), eq) || std::any_of(a_scene.tags.begin(), a_scene.tags.end(), eq) ||
            std::any_of(a_scene.actions.begin(), a_scene.actions.end(), eq)) {
            return true;
        }
        if (std::any_of(a_scene.positions.begin(), a_scene.positions.end(), [&](const Position& p) { return std::any_of(p.tags.begin(), p.tags.end(), eq); })) {
            return true;
        }
        const auto& hints = Translation::NameHintsFor(wanted);
        return std::any_of(hints.begin(), hints.end(), [&](const std::string& h) { return a_scene.id.find(h) != std::string::npos; });
    }

    void BuildAsync()
    {
        std::thread(Scan).detach();
    }

    bool Ready()
    {
        return ready;
    }

    std::optional<Scene> Get(std::string_view a_id)
    {
        std::shared_lock guard{ lock };
        const auto it = scenes.find(Lower(a_id));
        if (it == scenes.end()) {
            return std::nullopt;
        }
        return it->second;
    }

    std::string FirstStage(std::string_view a_id)
    {
        const auto scene = Get(a_id);
        return scene && !scene->firstStage.empty() ? scene->firstStage : std::string{ a_id };
    }

    std::string FindByName(std::string_view a_name)
    {
        std::shared_lock guard{ lock };
        const auto key = Lower(a_name);
        if (const auto it = byName.find(key); it != byName.end()) {
            return it->second;
        }
        return scenes.contains(key) ? key : std::string{};
    }

    std::vector<std::string> Query(const Filter& a_filter, std::size_t a_limit)
    {
        std::vector<std::string> out;
        std::shared_lock guard{ lock };
        for (const auto& id : order) {
            if (Matches(scenes.at(id), a_filter)) {
                out.push_back(id);
            }
        }
        static std::mt19937 rng{ std::random_device{}() };
        std::shuffle(out.begin(), out.end(), rng);
        if (a_limit > 0 && out.size() > a_limit) {
            out.resize(a_limit);
        }
        return out;
    }

    std::size_t Count(const Filter& a_filter)
    {
        std::shared_lock guard{ lock };
        return static_cast<std::size_t>(std::count_if(order.begin(), order.end(), [&](const std::string& id) { return Matches(scenes.at(id), a_filter); }));
    }

    std::vector<std::string> AllTags(std::int32_t a_actorCount, bool a_creatures, bool a_humans)
    {
        std::set<std::string> out;
        std::shared_lock guard{ lock };
        for (const auto& id : order) {
            const auto& scene = scenes.at(id);
            if (scene.transition || (a_actorCount > 0 && static_cast<std::int32_t>(scene.positions.size()) != a_actorCount)) {
                continue;
            }
            const bool creature = std::any_of(scene.positions.begin(), scene.positions.end(), [](const Position& p) { return !p.raceKey.empty(); });
            if ((creature && !a_creatures) || (!creature && !a_humans)) {
                continue;
            }
            out.insert(scene.slTags.begin(), scene.slTags.end());
        }
        return { out.begin(), out.end() };
    }

    void SetEnabled(std::string_view a_id, bool a_enabled)
    {
        std::unique_lock guard{ lock };
        if (const auto it = scenes.find(Lower(a_id)); it != scenes.end()) {
            it->second.enabled = a_enabled;
        }
    }

    std::size_t Total()
    {
        std::shared_lock guard{ lock };
        return listed.size();
    }

    std::string IdAt(std::size_t a_index)
    {
        std::shared_lock guard{ lock };
        return a_index < listed.size() ? listed[a_index] : std::string{};
    }

    std::int32_t IndexOf(std::string_view a_id)
    {
        const auto key = Lower(FirstStage(a_id));
        std::shared_lock guard{ lock };
        const auto it = std::find(listed.begin(), listed.end(), key);
        return it == listed.end() ? -1 : static_cast<std::int32_t>(it - listed.begin());
    }
}
