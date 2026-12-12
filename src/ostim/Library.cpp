#include "ostim/Library.h"

#include <random>
#include <shared_mutex>

namespace Library
{
    namespace
    {
        std::shared_mutex lock;
        std::vector<Scene> scenes;
        std::unordered_map<std::string, std::size_t> byID;
        std::unordered_set<std::string> registries;

        bool Contains(const std::vector<std::string>& a_list, std::string_view a_value)
        {
            return std::ranges::find(a_list, a_value) != a_list.end();
        }

        bool Contains(const std::vector<std::int32_t>& a_list, std::int32_t a_value)
        {
            return std::ranges::find(a_list, a_value) != a_list.end();
        }

        bool AnyOf(const std::vector<std::string>& a_have, const std::vector<std::string>& a_want)
        {
            return std::ranges::any_of(a_want, [&](auto& w) { return Contains(a_have, w); });
        }

        bool AllOf(const std::vector<std::string>& a_have, const std::vector<std::string>& a_want)
        {
            return std::ranges::all_of(a_want, [&](auto& w) { return Contains(a_have, w); });
        }

        bool OnlyOf(const std::vector<std::string>& a_have, const std::vector<std::string>& a_allowed)
        {
            return std::ranges::all_of(a_have, [&](auto& h) { return Contains(a_allowed, h); });
        }

        const std::vector<std::string>& ActorTags(const Scene& a_scene, std::size_t a_index)
        {
            static const std::vector<std::string> none;
            return a_index < a_scene.actorTags.size() ? a_scene.actorTags[a_index] : none;
        }

        template <class Check>
        bool Matrix(const Scene& a_scene, const TagMatrix& a_matrix, bool a_forAll, Check a_check)
        {
            bool constrained = false;
            bool any = false;
            for (std::size_t i = 0; i < a_matrix.size(); ++i) {
                if (a_matrix[i].empty()) {
                    continue;
                }
                constrained = true;
                const bool ok = i < a_scene.genders.size() && a_check(ActorTags(a_scene, i), a_matrix[i]);
                if (a_forAll && !ok) {
                    return false;
                }
                any = any || ok;
            }
            return !constrained || a_forAll || any;
        }

        template <class T>
        const T& At(const std::vector<T>& a_list, std::size_t a_index)
        {
            static const T empty{};
            return a_index < a_list.size() ? a_list[a_index] : empty;
        }

        bool ActionMatches(const Reverse::DerivedAction& a_action, std::string_view a_type, const std::vector<std::int32_t>& a_actors,
            const std::vector<std::int32_t>& a_targets, const std::vector<std::int32_t>& a_performers, const std::vector<std::int32_t>& a_matesAny,
            const std::vector<std::int32_t>& a_matesAll, const std::vector<std::int32_t>& a_participantsAny, const std::vector<std::int32_t>& a_participantsAll)
        {
            if (!a_type.empty() && a_action.id != a_type && !ActionHasTag(a_action, a_type)) {
                return false;
            }
            const auto performer = a_action.actor;
            const std::array<std::int32_t, 2> mates{ a_action.actor, a_action.target };
            const std::array<std::int32_t, 3> participants{ a_action.actor, a_action.target, performer };
            auto any = [](auto& list, auto& values) { return std::ranges::any_of(values, [&](std::int32_t v) { return Contains(list, v); }); };
            auto all = [](auto& list, auto& values) { return std::ranges::all_of(values, [&](std::int32_t v) { return Contains(list, v); }); };
            return (a_actors.empty() || Contains(a_actors, a_action.actor)) && (a_targets.empty() || Contains(a_targets, a_action.target)) &&
                   (a_performers.empty() || Contains(a_performers, performer)) && (a_matesAny.empty() || any(a_matesAny, mates)) &&
                   (a_matesAll.empty() || all(a_matesAll, mates)) && (a_participantsAny.empty() || any(a_participantsAny, participants)) &&
                   (a_participantsAll.empty() || all(a_participantsAll, participants));
        }

        bool HasAction(const Scene& a_scene, const ActionFilter& a_filter, std::size_t i)
        {
            return std::ranges::any_of(a_scene.actions, [&](auto& action) {
                return ActionMatches(action, a_filter.types[i], At(a_filter.actors, i), At(a_filter.targets, i), At(a_filter.performers, i),
                    At(a_filter.matesAny, i), At(a_filter.matesAll, i), At(a_filter.participantsAny, i), At(a_filter.participantsAll, i));
            });
        }

        bool IsListed(const Reverse::DerivedAction& a_action, const ActionFilter& a_filter)
        {
            for (std::size_t i = 0; i < a_filter.types.size(); ++i) {
                if (ActionMatches(a_action, a_filter.types[i], At(a_filter.actors, i), At(a_filter.targets, i), At(a_filter.performers, i),
                        At(a_filter.matesAny, i), At(a_filter.matesAll, i), At(a_filter.participantsAny, i), At(a_filter.participantsAll, i))) {
                    return true;
                }
            }
            return false;
        }

        bool Passes(const Scene& a_scene, const Superload& f)
        {
            if (!f.anySceneTag.empty() && !AnyOf(a_scene.tags, f.anySceneTag)) return false;
            if (!f.allSceneTags.empty() && !AllOf(a_scene.tags, f.allSceneTags)) return false;
            if (!f.sceneTagWhitelist.empty() && !OnlyOf(a_scene.tags, f.sceneTagWhitelist)) return false;
            if (!f.sceneTagBlacklist.empty() && AnyOf(a_scene.tags, f.sceneTagBlacklist)) return false;

            auto anyTag = [](auto& have, auto& want) { return AnyOf(have, want); };
            auto allTags = [](auto& have, auto& want) { return AllOf(have, want); };
            auto onlyTags = [](auto& have, auto& want) { return OnlyOf(have, want); };
            auto noTag = [](auto& have, auto& want) { return !AnyOf(have, want); };
            if (!Matrix(a_scene, f.anyActorTagForAny, false, anyTag)) return false;
            if (!Matrix(a_scene, f.anyActorTagForAll, true, anyTag)) return false;
            if (!Matrix(a_scene, f.allActorTagsForAny, false, allTags)) return false;
            if (!Matrix(a_scene, f.allActorTagsForAll, true, allTags)) return false;
            if (!Matrix(a_scene, f.actorTagWhitelistForAny, false, onlyTags)) return false;
            if (!Matrix(a_scene, f.actorTagWhitelistForAll, true, onlyTags)) return false;
            if (!Matrix(a_scene, f.actorTagBlacklistForAny, false, noTag)) return false;
            if (!Matrix(a_scene, f.actorTagBlacklistForAll, true, noTag)) return false;

            auto anyAction = [&](const ActionFilter& a) {
                for (std::size_t i = 0; i < a.types.size(); ++i) {
                    if (HasAction(a_scene, a, i)) {
                        return true;
                    }
                }
                return false;
            };
            if (!f.anyAction.types.empty() && !anyAction(f.anyAction)) return false;
            if (!f.allActions.types.empty()) {
                for (std::size_t i = 0; i < f.allActions.types.size(); ++i) {
                    if (!HasAction(a_scene, f.allActions, i)) return false;
                }
            }
            if (!f.actionWhitelist.types.empty() && !std::ranges::all_of(a_scene.actions, [&](auto& a) { return IsListed(a, f.actionWhitelist); })) return false;
            if (!f.actionBlacklist.types.empty() && anyAction(f.actionBlacklist)) return false;
            return true;
        }

        bool FurnitureFits(const Scene& a_scene, std::string_view a_furniture)
        {
            if (a_furniture.empty()) {
                return !a_scene.bed;
            }
            return a_furniture == "bed" || a_furniture == "singlebed" || a_furniture == "doublebed" || a_furniture == "bedroll";
        }

        bool IsCreature(RE::Actor* a_actor)
        {
            auto* race = a_actor ? a_actor->GetRace() : nullptr;
            return race && !race->HasKeywordString("ActorTypeNPC");
        }
    }

    void Begin()
    {
        std::unique_lock guard{ lock };
        scenes.clear();
        byID.clear();
        registries.clear();
    }

    void Add(Scene a_scene)
    {
        std::unique_lock guard{ lock };
        registries.insert(Reverse::Lower(a_scene.registry));
        for (auto& race : a_scene.raceIDs) {
            race = Reverse::Lower(race);
        }
        byID[a_scene.id] = scenes.size();
        scenes.push_back(std::move(a_scene));
    }

    std::size_t Count()
    {
        std::shared_lock guard{ lock };
        return scenes.size();
    }

    std::size_t AnimationCount()
    {
        std::shared_lock guard{ lock };
        return registries.size();
    }

    const Scene* Find(std::string_view a_id)
    {
        std::shared_lock guard{ lock };
        auto it = byID.find(Reverse::Lower(a_id));
        return it != byID.end() ? &scenes[it->second] : nullptr;
    }

    std::vector<std::string> AllIDs()
    {
        std::shared_lock guard{ lock };
        std::vector<std::string> out;
        for (auto& scene : scenes) {
            out.push_back(scene.id);
        }
        return out;
    }

    std::int32_t StageNumber(std::string_view a_registry, std::string_view a_stageID)
    {
        std::shared_lock guard{ lock };
        const auto registry = Reverse::Lower(a_registry);
        for (auto& scene : scenes) {
            if (scene.stageID == a_stageID && Reverse::Lower(scene.registry) == registry) {
                return scene.stage;
            }
        }
        return 0;
    }

    std::vector<std::string> Tags(std::string_view a_csv)
    {
        std::vector<std::string> out;
        for (auto& tag : Reverse::Split(a_csv, ',')) {
            if (!tag.empty()) {
                out.push_back(std::move(tag));
            }
        }
        return out;
    }

    TagMatrix TagMatrixOf(std::string_view a_text)
    {
        TagMatrix out;
        if (a_text.empty()) {
            return out;
        }
        std::size_t start = 0;
        while (true) {
            const auto end = a_text.find(';', start);
            out.push_back(Tags(a_text.substr(start, end == std::string_view::npos ? std::string_view::npos : end - start)));
            if (end == std::string_view::npos) {
                break;
            }
            start = end + 1;
        }
        return out;
    }

    std::vector<std::int32_t> Ints(std::string_view a_csv)
    {
        std::vector<std::int32_t> out;
        for (auto& item : Reverse::Split(a_csv, ',')) {
            if (!item.empty()) {
                out.push_back(std::atoi(item.c_str()));
            }
        }
        return out;
    }

    IntMatrix IntMatrixOf(std::string_view a_text)
    {
        IntMatrix out;
        for (auto& row : TagMatrixOf(a_text)) {
            std::vector<std::int32_t> ints;
            for (auto& item : row) {
                ints.push_back(std::atoi(item.c_str()));
            }
            out.push_back(std::move(ints));
        }
        return out;
    }

    bool Fits(const Scene& a_scene, const std::vector<RE::Actor*>& a_actors)
    {
        if (a_actors.size() != a_scene.genders.size()) {
            return false;
        }
        for (std::size_t i = 0; i < a_actors.size(); ++i) {
            auto* actor = a_actors[i];
            if (!actor) {
                return false;
            }
            const bool creature = IsCreature(actor);
            if (i < a_scene.sexMasks.size()) {
                const auto mask = a_scene.sexMasks[i];
                const bool fits = creature ? (mask & 0x18) != 0 : (Reverse::HasSchlong(actor) ? (mask & 0x5) != 0 : (mask & 0x6) != 0);
                if (!fits) {
                    return false;
                }
                continue;
            }
            const auto gender = a_scene.genders[i];
            if (gender >= 2) {
                if (!creature) {
                    return false;
                }
                if (!a_scene.raceIDs.empty()) {
                    auto* race = actor->GetRace();
                    const std::string editorID = race ? race->GetFormEditorID() : "";
                    if (!Contains(a_scene.raceIDs, Reverse::Lower(editorID))) {
                        return false;
                    }
                }
            } else {
                if (creature || Reverse::HasSchlong(actor) != (gender == 0)) {
                    return false;
                }
            }
        }
        return true;
    }

    std::string Random(const std::vector<RE::Actor*>& a_actors, const Superload& a_filter)
    {
        std::vector<const Scene*> matches;
        {
            std::shared_lock guard{ lock };
            for (auto& scene : scenes) {
                if (FurnitureFits(scene, a_filter.furniture) && Fits(scene, a_actors) && Passes(scene, a_filter)) {
                    matches.push_back(&scene);
                }
            }
        }
        if (matches.empty()) {
            std::size_t sameCount = 0, furnitureFail = 0, fitFail = 0, filterFail = 0;
            {
                std::shared_lock guard{ lock };
                for (auto& scene : scenes) {
                    if (scene.genders.size() != a_actors.size()) {
                        continue;
                    }
                    ++sameCount;
                    if (!FurnitureFits(scene, a_filter.furniture)) {
                        ++furnitureFail;
                    } else if (!Fits(scene, a_actors)) {
                        ++fitFail;
                    } else if (!Passes(scene, a_filter)) {
                        ++filterFail;
                    }
                }
            }
            std::string who;
            for (auto* actor : a_actors) {
                who += std::format("[{} schlong={} creature={}] ", actor ? actor->GetDisplayFullName() : "None", Reverse::HasSchlong(actor), IsCreature(actor));
            }
            logger::info("no scene for {}furniture '{}': {} of {} scenes have {} actors; rejected by furniture {}, actor fit {}, filters {}", who,
                a_filter.furniture, sameCount, Count(), a_actors.size(), furnitureFail, fitFail, filterFail);
            return "";
        }
        static std::mt19937 rng{ std::random_device{}() };
        std::uniform_int_distribution<std::size_t> pick{ 0, matches.size() - 1 };
        return matches[pick(rng)]->id;
    }

    std::vector<std::string> InRange(std::string_view a_id, const std::vector<RE::Actor*>& a_actors, std::int32_t a_distance)
    {
        std::vector<std::string> out;
        std::shared_lock guard{ lock };
        auto found = byID.find(Reverse::Lower(a_id));
        if (found == byID.end()) {
            return out;
        }
        const auto* origin = &scenes[found->second];
        for (auto& scene : scenes) {
            if (scene.registry == origin->registry && std::abs(scene.stage - origin->stage) <= std::max(a_distance, 0) &&
                (a_actors.empty() || Fits(scene, a_actors))) {
                out.push_back(scene.id);
            }
        }
        return out;
    }

    bool ActionHasTag(const Reverse::DerivedAction& a_action, std::string_view a_tag)
    {
        return Contains(Reverse::ActionTags(a_action.id), a_tag);
    }

    std::vector<std::int32_t> FindActions(const Scene& a_scene, const ActionQuery& q)
    {
        std::vector<std::int32_t> out;
        for (std::size_t i = 0; i < a_scene.actions.size(); ++i) {
            const auto& action = a_scene.actions[i];
            if (!q.types.empty() && !std::ranges::any_of(q.types, [&](auto& t) { return action.id == t; })) {
                continue;
            }
            if (!ActionMatches(action, "", q.actors, q.targets, q.performers, q.matesAny, q.matesAll, q.participantsAny, q.participantsAll)) {
                continue;
            }
            const auto tags = Reverse::ActionTags(action.id);
            if ((!q.anyTag.empty() && !AnyOf(tags, q.anyTag)) || (!q.allTags.empty() && !AllOf(tags, q.allTags)) ||
                (!q.tagWhitelist.empty() && !OnlyOf(tags, q.tagWhitelist)) || (!q.tagBlacklist.empty() && AnyOf(tags, q.tagBlacklist))) {
                continue;
            }
            out.push_back(static_cast<std::int32_t>(i));
        }
        return out;
    }

    std::vector<std::string> Requirements(const Scene& a_scene, std::int32_t a_position)
    {
        if (a_position < 0 || a_position >= static_cast<std::int32_t>(a_scene.genders.size())) {
            return {};
        }
        const auto gender = a_scene.genders[a_position];
        std::vector<std::string> out;
        if (gender == 0 || gender == 2) {
            out.push_back("penis");
        } else if (gender == 1 || gender == 3) {
            out.push_back("vagina");
        }
        return out;
    }
}
