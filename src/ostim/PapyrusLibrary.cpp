#include "ostim/PapyrusAPI.h"

#include "ostim/Library.h"

namespace PapyrusLibrary
{
    namespace
    {
        using Tag = RE::StaticFunctionTag*;
        using Strings = std::vector<RE::BSFixedString>;

        std::vector<std::string> Lowered(const Strings& a_list)
        {
            std::vector<std::string> out;
            for (auto& s : a_list) {
                out.push_back(Reverse::Lower(s.c_str()));
            }
            return out;
        }

        Strings Fixed(const std::vector<std::string>& a_list)
        {
            return Strings(a_list.begin(), a_list.end());
        }

        std::vector<RE::Actor*> NonNull(const std::vector<RE::Actor*>& a_actors)
        {
            std::vector<RE::Actor*> out;
            for (auto* actor : a_actors) {
                if (actor) {
                    out.push_back(actor);
                }
            }
            return out;
        }

        // index

        std::atomic<std::int32_t> indexedTotal{ -1 };

        void BeginIndex(Tag, std::int32_t a_total)
        {
            Library::Begin();
            indexedTotal = a_total;
        }

        std::int32_t IndexedTotal(Tag) { return indexedTotal; }

        void IndexFinished(Tag)
        {
            logger::info("scene index: {} SexLab animations, {} scenes", Library::AnimationCount(), Library::Count());
        }

        void AddScene(Tag, RE::BSFixedString a_registry, RE::BSFixedString a_name, std::int32_t a_stages, std::vector<std::int32_t> a_genders,
            Strings a_tags, Strings a_races, bool a_bedOnly)
        {
            std::vector<std::string> slTags;
            for (auto& t : a_tags) {
                slTags.emplace_back(t.c_str());
            }
            std::vector<bool> males;
            for (auto g : a_genders) {
                males.push_back(g == 0 || g == 2);
            }
            const auto sceneTags = Reverse::SceneTags(slTags);
            auto actions = Reverse::Actions(slTags, males);
            const auto order = Reverse::OStimOrder(males);
            Reverse::Reorder(actions, order);
            std::vector<std::int32_t> genders;
            for (auto index : order) {
                genders.push_back(a_genders[index]);
            }
            const auto stages = std::max(a_stages, 1);
            for (std::int32_t stage = 1; stage <= stages; ++stage) {
                Library::Scene scene;
                scene.registry = a_registry.c_str();
                scene.id = Reverse::Lower(scene.registry) + "-" + std::to_string(stage);
                scene.name = a_name.c_str();
                scene.stage = stage;
                scene.stageCount = stages;
                scene.genders = genders;
                scene.slOrder = order;
                scene.tags = sceneTags;
                scene.actorTags.resize(genders.size());
                scene.actions = actions;
                for (auto& r : a_races) {
                    scene.raceIDs.emplace_back(r.c_str());
                }
                scene.bed = a_bedOnly;
                Library::Add(std::move(scene));
            }
        }

        // helpers for the generated wrappers

        Strings Split(Tag, RE::BSFixedString a_csv) { return Fixed(Library::Tags(a_csv.c_str())); }

        RE::BSFixedString JoinStrings(Tag, Strings a_list, RE::BSFixedString a_separator)
        {
            std::string out;
            for (std::size_t i = 0; i < a_list.size(); ++i) {
                if (i) {
                    out += a_separator.c_str();
                }
                out += a_list[i].c_str();
            }
            return out;
        }

        RE::BSFixedString JoinInts(Tag, std::vector<std::int32_t> a_list)
        {
            std::string out;
            for (std::size_t i = 0; i < a_list.size(); ++i) {
                if (i) {
                    out += ",";
                }
                out += std::to_string(a_list[i]);
            }
            return out;
        }

        RE::BSFixedString RepeatFor(Tag, RE::BSFixedString a_item, RE::BSFixedString a_csv)
        {
            const auto count = Library::Tags(a_csv.c_str()).size();
            std::string out;
            for (std::size_t i = 0; i < count; ++i) {
                if (i) {
                    out += ";";
                }
                out += a_item.c_str();
            }
            return out;
        }

        RE::BSFixedString AtPosition(Tag, std::int32_t a_position, RE::BSFixedString a_list)
        {
            return std::string(static_cast<std::size_t>(std::max(a_position, 0)), ';') + a_list.c_str();
        }

        bool AnyIn(Tag, Strings a_have, Strings a_want)
        {
            const auto have = Lowered(a_have);
            return std::ranges::any_of(Lowered(a_want), [&](auto& w) { return std::ranges::find(have, w) != have.end(); });
        }

        bool AllIn(Tag, Strings a_have, Strings a_want)
        {
            const auto have = Lowered(a_have);
            return std::ranges::all_of(Lowered(a_want), [&](auto& w) { return std::ranges::find(have, w) != have.end(); });
        }

        Strings Overlap(Tag, Strings a_have, Strings a_want)
        {
            const auto have = Lowered(a_have);
            std::vector<std::string> out;
            for (auto& w : Lowered(a_want)) {
                if (std::ranges::find(have, w) != have.end() && std::ranges::find(out, w) == out.end()) {
                    out.push_back(w);
                }
            }
            return Fixed(out);
        }

        RE::BSFixedString StageIDOf(Tag, RE::BSFixedString a_id)
        {
            const auto* scene = Library::Find(a_id.c_str());
            return scene ? RE::BSFixedString{ scene->stageID } : RE::BSFixedString{};
        }

        Strings Requirements(Tag, RE::BSFixedString a_id, std::int32_t a_position)
        {
            const auto* scene = Library::Find(a_id.c_str());
            return scene ? Fixed(Library::Requirements(*scene, a_position)) : Strings{};
        }

        // OLibrary

        Strings GetAllScenes(Tag) { return Fixed(Library::AllIDs()); }

        Strings GetScenesInRange(Tag, RE::BSFixedString a_id, std::vector<RE::Actor*> a_actors, std::int32_t a_distance)
        {
            return Fixed(Library::InRange(a_id.c_str(), NonNull(a_actors), a_distance));
        }

        Library::ActionFilter Filter(const RE::BSFixedString& a_types, const RE::BSFixedString& a_actors, const RE::BSFixedString& a_targets,
            const RE::BSFixedString& a_performers, const RE::BSFixedString& a_matesAny, const RE::BSFixedString& a_matesAll,
            const RE::BSFixedString& a_participantsAny, const RE::BSFixedString& a_participantsAll)
        {
            return { Library::Tags(a_types.c_str()), Library::IntMatrixOf(a_actors.c_str()), Library::IntMatrixOf(a_targets.c_str()),
                Library::IntMatrixOf(a_performers.c_str()), Library::IntMatrixOf(a_matesAny.c_str()), Library::IntMatrixOf(a_matesAll.c_str()),
                Library::IntMatrixOf(a_participantsAny.c_str()), Library::IntMatrixOf(a_participantsAll.c_str()) };
        }

        using S = RE::BSFixedString;

        S GetRandomSceneSuperloadCSV(Tag, std::vector<RE::Actor*> a_actors, S furniture, S anySceneTag, S allSceneTags, S sceneTagWhitelist,
            S sceneTagBlacklist, S anyActorTagForAny, S anyActorTagForAll, S allActorTagsForAny, S allActorTagsForAll, S actorTagWhitelistForAny,
            S actorTagWhitelistForAll, S actorTagBlacklistForAny, S actorTagBlacklistForAll, S anyActionType, S anyActionActor, S anyActionTarget,
            S anyActionPerformer, S anyActionMatesAny, S anyActionMatesAll, S anyActionParticipantAny, S anyActionParticipantAll, S allActionTypes,
            S allActionActors, S allActionTargets, S allActionPerformers, S allActionMatesAny, S allActionMatesAll, S allActionParticipantsAny,
            S allActionParticipantsAll, S actionWhitelistTypes, S actionWhitelistActors, S actionWhitelistTargets, S actionWhitelistPerformers,
            S actionWhitelistMatesAny, S actionWhitelistMatesAll, S actionWhitelistParticipantsAny, S actionWhitelistParticipantsAll,
            S actionBlacklistTypes, S actionBlacklistActors, S actionBlacklistTargets, S actionBlacklistPerformers, S actionBlacklistMatesAny,
            S actionBlacklistMatesAll, S actionBlacklistParticipantsAny, S actionBlacklistParticipantsAll)
        {
            Library::Superload f;
            f.furniture = Reverse::Lower(furniture.c_str());
            f.anySceneTag = Library::Tags(anySceneTag.c_str());
            f.allSceneTags = Library::Tags(allSceneTags.c_str());
            f.sceneTagWhitelist = Library::Tags(sceneTagWhitelist.c_str());
            f.sceneTagBlacklist = Library::Tags(sceneTagBlacklist.c_str());
            f.anyActorTagForAny = Library::TagMatrixOf(anyActorTagForAny.c_str());
            f.anyActorTagForAll = Library::TagMatrixOf(anyActorTagForAll.c_str());
            f.allActorTagsForAny = Library::TagMatrixOf(allActorTagsForAny.c_str());
            f.allActorTagsForAll = Library::TagMatrixOf(allActorTagsForAll.c_str());
            f.actorTagWhitelistForAny = Library::TagMatrixOf(actorTagWhitelistForAny.c_str());
            f.actorTagWhitelistForAll = Library::TagMatrixOf(actorTagWhitelistForAll.c_str());
            f.actorTagBlacklistForAny = Library::TagMatrixOf(actorTagBlacklistForAny.c_str());
            f.actorTagBlacklistForAll = Library::TagMatrixOf(actorTagBlacklistForAll.c_str());
            f.anyAction = Filter(anyActionType, anyActionActor, anyActionTarget, anyActionPerformer, anyActionMatesAny, anyActionMatesAll,
                anyActionParticipantAny, anyActionParticipantAll);
            f.allActions = Filter(allActionTypes, allActionActors, allActionTargets, allActionPerformers, allActionMatesAny, allActionMatesAll,
                allActionParticipantsAny, allActionParticipantsAll);
            f.actionWhitelist = Filter(actionWhitelistTypes, actionWhitelistActors, actionWhitelistTargets, actionWhitelistPerformers,
                actionWhitelistMatesAny, actionWhitelistMatesAll, actionWhitelistParticipantsAny, actionWhitelistParticipantsAll);
            f.actionBlacklist = Filter(actionBlacklistTypes, actionBlacklistActors, actionBlacklistTargets, actionBlacklistPerformers,
                actionBlacklistMatesAny, actionBlacklistMatesAll, actionBlacklistParticipantsAny, actionBlacklistParticipantsAll);
            return Library::Random(NonNull(a_actors), f);
        }

        // OMetadata

        template <class F, class R>
        R WithScene(const S& a_id, R a_default, F a_work)
        {
            const auto* scene = Library::Find(a_id.c_str());
            return scene ? a_work(*scene) : a_default;
        }

        S GetName(Tag, S a_id)
        {
            return WithScene(a_id, S{}, [](const Library::Scene& s) { return S{ s.name }; });
        }

        Strings ScenesToNames(Tag, Strings a_ids)
        {
            Strings out;
            for (auto& id : a_ids) {
                out.push_back(GetName(nullptr, id));
            }
            return out;
        }

        std::int32_t GetActorCount(Tag, S a_id)
        {
            return WithScene(a_id, 0, [](const Library::Scene& s) { return static_cast<std::int32_t>(s.genders.size()); });
        }

        bool HasRequirement(Tag, S a_id, std::int32_t a_position, S a_requirement)
        {
            const auto want = Reverse::Lower(a_requirement.c_str());
            return WithScene(a_id, false, [&](const Library::Scene& s) {
                auto reqs = Library::Requirements(s, a_position);
                return std::ranges::find(reqs, want) != reqs.end();
            });
        }

        Strings GetSceneTags(Tag, S a_id)
        {
            return WithScene(a_id, Strings{}, [](const Library::Scene& s) { return Fixed(s.tags); });
        }

        bool HasSceneTag(Tag, S a_id, S a_tag)
        {
            const auto tag = Reverse::Lower(a_tag.c_str());
            return WithScene(a_id, false, [&](const Library::Scene& s) { return std::ranges::find(s.tags, tag) != s.tags.end(); });
        }

        Strings GetActorTags(Tag, S a_id, std::int32_t a_position)
        {
            return WithScene(a_id, Strings{}, [&](const Library::Scene& s) {
                return a_position >= 0 && a_position < static_cast<std::int32_t>(s.actorTags.size()) ? Fixed(s.actorTags[a_position]) : Strings{};
            });
        }

        bool HasActorTag(Tag, S a_id, std::int32_t a_position, S a_tag)
        {
            const auto tag = Reverse::Lower(a_tag.c_str());
            return WithScene(a_id, false, [&](const Library::Scene& s) {
                if (a_position < 0 || a_position >= static_cast<std::int32_t>(s.actorTags.size())) {
                    return false;
                }
                auto& tags = s.actorTags[a_position];
                return std::ranges::find(tags, tag) != tags.end();
            });
        }

        bool HasActions(Tag, S a_id)
        {
            return WithScene(a_id, false, [](const Library::Scene& s) { return !s.actions.empty(); });
        }

        Strings GetActionTypes(Tag, S a_id)
        {
            return WithScene(a_id, Strings{}, [](const Library::Scene& s) {
                Strings out;
                for (auto& a : s.actions) {
                    out.emplace_back(a.id);
                }
                return out;
            });
        }

        template <class F>
        std::vector<std::int32_t> Roles(const S& a_id, F a_get)
        {
            return WithScene(a_id, std::vector<std::int32_t>{}, [&](const Library::Scene& s) {
                std::vector<std::int32_t> out;
                for (auto& a : s.actions) {
                    out.push_back(a_get(a));
                }
                return out;
            });
        }

        template <class F, class R>
        R ActionAt(const S& a_id, std::int32_t a_index, R a_default, F a_get)
        {
            return WithScene(a_id, a_default, [&](const Library::Scene& s) {
                return a_index >= 0 && a_index < static_cast<std::int32_t>(s.actions.size()) ? a_get(s.actions[a_index]) : a_default;
            });
        }

        S GetActionType(Tag, S a_id, std::int32_t a_index) { return ActionAt(a_id, a_index, S{}, [](auto& a) { return S{ a.id }; }); }
        std::vector<std::int32_t> GetActionActors(Tag, S a_id) { return Roles(a_id, [](auto& a) { return a.actor; }); }
        std::int32_t GetActionActor(Tag, S a_id, std::int32_t a_index) { return ActionAt(a_id, a_index, -1, [](auto& a) { return a.actor; }); }
        std::vector<std::int32_t> GetActionTargets(Tag, S a_id) { return Roles(a_id, [](auto& a) { return a.target; }); }
        std::int32_t GetActionTarget(Tag, S a_id, std::int32_t a_index) { return ActionAt(a_id, a_index, -1, [](auto& a) { return a.target; }); }
        std::vector<std::int32_t> GetActionPerformers(Tag, S a_id) { return Roles(a_id, [](auto& a) { return a.actor; }); }
        std::int32_t GetActionPerformer(Tag, S a_id, std::int32_t a_index) { return ActionAt(a_id, a_index, -1, [](auto& a) { return a.actor; }); }

        Strings GetActionTags(Tag, S a_id, std::int32_t a_index)
        {
            return ActionAt(a_id, a_index, Strings{}, [](auto& a) { return Fixed(Reverse::ActionTags(a.id)); });
        }

        Strings GetAllActionsTags(Tag, S a_id)
        {
            return WithScene(a_id, Strings{}, [](const Library::Scene& s) {
                std::vector<std::string> out;
                for (auto& a : s.actions) {
                    for (auto& t : Reverse::ActionTags(a.id)) {
                        if (std::ranges::find(out, t) == out.end()) {
                            out.push_back(t);
                        }
                    }
                }
                return Fixed(out);
            });
        }

        Library::ActionQuery Query(S actors, S targets, S performers, S matesAny, S matesAll, S participantsAny, S participantsAll, S types,
            S anyTag, S allTags, S whitelist, S blacklist)
        {
            return { Library::Ints(actors.c_str()), Library::Ints(targets.c_str()), Library::Ints(performers.c_str()), Library::Ints(matesAny.c_str()),
                Library::Ints(matesAll.c_str()), Library::Ints(participantsAny.c_str()), Library::Ints(participantsAll.c_str()),
                Library::Tags(types.c_str()), Library::Tags(anyTag.c_str()), Library::Tags(allTags.c_str()), Library::Tags(whitelist.c_str()),
                Library::Tags(blacklist.c_str()) };
        }

        std::vector<std::int32_t> FindActionsSuperloadCSVv2(Tag, S id, S actors, S targets, S performers, S matesAny, S matesAll,
            S participantsAny, S participantsAll, S types, S anyTag, S allTags, S whitelist, S blacklist, S, S, S, S, S, S, S, S, S, S, S, S)
        {
            const auto q = Query(actors, targets, performers, matesAny, matesAll, participantsAny, participantsAll, types, anyTag, allTags, whitelist, blacklist);
            return WithScene(id, std::vector<std::int32_t>{}, [&](const Library::Scene& s) { return Library::FindActions(s, q); });
        }

        std::int32_t FindActionSuperloadCSVv2(Tag, S id, S actors, S targets, S performers, S matesAny, S matesAll, S participantsAny,
            S participantsAll, S types, S anyTag, S allTags, S whitelist, S blacklist, S, S, S, S, S, S, S, S, S, S, S, S)
        {
            const auto q = Query(actors, targets, performers, matesAny, matesAll, participantsAny, participantsAll, types, anyTag, allTags, whitelist, blacklist);
            auto found = WithScene(id, std::vector<std::int32_t>{}, [&](const Library::Scene& s) { return Library::FindActions(s, q); });
            return found.empty() ? -1 : found.front();
        }
    }

#define BIND(script, name, fn) a_vm->RegisterFunction(name, script, fn)

    bool Register(RE::BSScript::IVirtualMachine* a_vm)
    {
        BIND("FUOStimBridge", "BeginIndex", BeginIndex);
        BIND("FUOStimBridge", "IndexedTotal", IndexedTotal);
        BIND("FUOStimBridge", "IndexFinished", IndexFinished);
        BIND("FUOStimBridge", "AddScene", AddScene);
        BIND("FUOStimBridge", "Split", Split);
        BIND("FUOStimBridge", "JoinStrings", JoinStrings);
        BIND("FUOStimBridge", "JoinInts", JoinInts);
        BIND("FUOStimBridge", "RepeatFor", RepeatFor);
        BIND("FUOStimBridge", "AtPosition", AtPosition);
        BIND("FUOStimBridge", "AnyIn", AnyIn);
        BIND("FUOStimBridge", "AllIn", AllIn);
        BIND("FUOStimBridge", "Overlap", Overlap);
        BIND("FUOStimBridge", "Requirements", Requirements);
        BIND("FUOStimBridge", "StageIDOf", StageIDOf);

        BIND("FUOStimBridge", "AllScenes", GetAllScenes);
        BIND("FUOStimBridge", "ScenesInRange", GetScenesInRange);
        BIND("FUOStimBridge", "SceneSuperload", GetRandomSceneSuperloadCSV);

        BIND("OMetadata", "GetName", GetName);
        BIND("OMetadata", "ScenesToNames", ScenesToNames);
        BIND("OMetadata", "GetActorCount", GetActorCount);
        BIND("OMetadata", "HasRequirement", HasRequirement);
        BIND("OMetadata", "GetSceneTags", GetSceneTags);
        BIND("OMetadata", "HasSceneTag", HasSceneTag);
        BIND("OMetadata", "GetActorTags", GetActorTags);
        BIND("OMetadata", "HasActorTag", HasActorTag);
        BIND("OMetadata", "HasActions", HasActions);
        BIND("FUOStimBridge", "SceneActionTypes", GetActionTypes);
        BIND("OMetadata", "GetActionType", GetActionType);
        BIND("OMetadata", "GetActionActors", GetActionActors);
        BIND("OMetadata", "GetActionActor", GetActionActor);
        BIND("OMetadata", "GetActionTargets", GetActionTargets);
        BIND("OMetadata", "GetActionTarget", GetActionTarget);
        BIND("OMetadata", "GetActionPerformers", GetActionPerformers);
        BIND("OMetadata", "GetActionPerformer", GetActionPerformer);
        BIND("OMetadata", "GetActionTags", GetActionTags);
        BIND("OMetadata", "GetAllActionsTags", GetAllActionsTags);
        BIND("OMetadata", "FindActionsSuperloadCSVv2", FindActionsSuperloadCSVv2);
        BIND("OMetadata", "FindActionSuperloadCSVv2", FindActionSuperloadCSVv2);
        return true;
    }

#undef BIND
}
