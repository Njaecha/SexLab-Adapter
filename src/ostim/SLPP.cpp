#include "ostim/SLPP.h"

#include "ostim/Library.h"
#include "ostim/Reverse.h"

#include <deque>
#include <nlohmann/json.hpp>

namespace SLPP
{
    namespace
    {
        namespace fs = std::filesystem;

        constexpr auto kRegistry = "Data\\SKSE\\SexLab\\Registry";
        constexpr auto kSources = "Data\\SKSE\\SexLab\\Registry\\Source";

        bool plus = false;

        std::int32_t SexMask(const nlohmann::json& a_position)
        {
            const auto& sex = a_position.value("sex", nlohmann::json::object());
            const bool male = sex.value("male", false);
            const bool female = sex.value("female", false);
            const bool futa = sex.value("futa", false);
            const auto race = Reverse::Lower(a_position.value("race", std::string{ "Human" }));
            if (race != "human") {
                std::int32_t mask = (male ? 0x8 : 0) | (female ? 0x10 : 0);
                return mask ? mask : 0x18;
            }
            return (male ? 0x1 : 0) | (female ? 0x2 : 0) | (futa ? 0x4 : 0);
        }

        bool IsMale(std::int32_t a_mask)
        {
            return ((a_mask & 0x1) && !(a_mask & 0x2)) || ((a_mask & 0x8) && !(a_mask & 0x10));
        }

        std::int32_t Gender(std::int32_t a_mask)
        {
            if (a_mask & 0x18) {
                return (a_mask & 0x8) ? 2 : 3;
            }
            return IsMale(a_mask) ? 0 : 1;
        }

        std::vector<std::string> StageOrder(const nlohmann::json& a_scene)
        {
            std::vector<std::string> order;
            std::unordered_set<std::string> seen;
            const auto& graph = a_scene.value("graph", nlohmann::json::object());
            std::deque<std::string> queue;
            if (a_scene.contains("root") && a_scene["root"].is_string()) {
                queue.push_back(a_scene["root"].get<std::string>());
            }
            while (!queue.empty()) {
                auto id = queue.front();
                queue.pop_front();
                if (!seen.insert(id).second) {
                    continue;
                }
                order.push_back(id);
                if (auto node = graph.find(id); node != graph.end() && node->contains("dest")) {
                    for (auto& next : (*node)["dest"]) {
                        queue.push_back(next.get<std::string>());
                    }
                }
            }
            for (auto& stage : a_scene.value("stages", nlohmann::json::array())) {
                const auto id = stage.value("id", std::string{});
                if (!id.empty() && seen.insert(id).second) {
                    order.push_back(id);
                }
            }
            return order;
        }

        std::vector<std::string> Strings(const nlohmann::json& a_list)
        {
            std::vector<std::string> out;
            if (a_list.is_array()) {
                for (auto& item : a_list) {
                    if (item.is_string()) {
                        out.push_back(item.get<std::string>());
                    }
                }
            }
            return out;
        }

        std::size_t AddScene(const std::string& a_id, const nlohmann::json& a_scene)
        {
            const auto& positions = a_scene.value("positions", nlohmann::json::array());
            std::vector<std::int32_t> masks;
            std::vector<bool> males;
            for (auto& position : positions) {
                masks.push_back(SexMask(position));
                males.push_back(IsMale(masks.back()));
            }
            const auto order = Reverse::OStimOrder(males);

            const auto furniture = Strings(a_scene.value("furniture", nlohmann::json::object()).value("furni_types", nlohmann::json::array()));
            const bool bed = std::ranges::any_of(furniture, [](auto& f) { return Reverse::Lower(f) != "none"; });

            const auto stageList = a_scene.value("stages", nlohmann::json::array());
            std::unordered_map<std::string, const nlohmann::json*> stages;
            for (auto& stage : stageList) {
                stages[stage.value("id", std::string{})] = &stage;
            }
            const auto stageOrder = StageOrder(a_scene);
            const auto name = a_scene.value("name", a_id);
            std::size_t added = 0;
            for (std::size_t n = 0; n < stageOrder.size(); ++n) {
                auto found = stages.find(stageOrder[n]);
                if (found == stages.end()) {
                    continue;
                }
                const auto& stage = *found->second;
                const auto tags = Strings(stage.value("tags", nlohmann::json::array()));

                Library::Scene scene;
                scene.registry = a_id;
                scene.id = Reverse::Lower(a_id) + "-" + std::to_string(n + 1);
                scene.name = name;
                scene.stage = static_cast<std::int32_t>(n + 1);
                scene.stageCount = static_cast<std::int32_t>(stageOrder.size());
                scene.stageID = stageOrder[n];
                scene.slOrder = order;
                scene.tags = Reverse::SceneTags(tags);
                scene.bed = bed;

                auto actions = Reverse::Actions(tags, males);
                Reverse::Reorder(actions, order);
                scene.actions = std::move(actions);

                const auto& stagePositions = stage.value("positions", nlohmann::json::array());
                for (auto index : order) {
                    scene.sexMasks.push_back(masks[index]);
                    scene.genders.push_back(Gender(masks[index]));
                    std::vector<std::string> actorTags;
                    if (index < stagePositions.size()) {
                        for (auto& tag : Strings(stagePositions[index].value("tags", nlohmann::json::array()))) {
                            actorTags.push_back(Reverse::Lower(tag));
                        }
                    }
                    scene.actorTags.push_back(std::move(actorTags));
                }
                Library::Add(std::move(scene));
                ++added;
            }
            return added;
        }
    }

    void Load()
    {
        std::error_code ec;
        plus = false;
        if (fs::is_directory(kRegistry, ec)) {
            for (auto& entry : fs::directory_iterator(kRegistry, ec)) {
                if (entry.path().extension() == ".slr") {
                    plus = true;
                    break;
                }
            }
        }
        if (!plus) {
            return;
        }
        Library::Begin();
        std::size_t files = 0, scenes = 0, stages = 0;
        if (fs::is_directory(kSources, ec)) {
            for (auto& entry : fs::recursive_directory_iterator(kSources, ec)) {
                const auto filename = entry.path().filename().string();
                if (filename.size() < 10 || Reverse::Lower(filename.substr(filename.size() - 10)) != ".slsb.json") {
                    continue;
                }
                try {
                    std::ifstream file{ entry.path() };
                    const auto root = nlohmann::json::parse(file);
                    const auto packScenes = root.value("scenes", nlohmann::json::object());
                    for (auto& [id, scene] : packScenes.items()) {
                        const auto added = AddScene(id, scene);
                        stages += added;
                        scenes += added > 0 ? 1 : 0;
                    }
                    ++files;
                } catch (const std::exception& e) {
                    logger::warn("SexLab P+ pack {} unreadable: {}", filename, e.what());
                }
            }
        }
        logger::info("SexLab P+ registry: {} packs, {} scenes, {} stages", files, scenes, stages);
    }

    bool IsPlus()
    {
        return plus;
    }
}
