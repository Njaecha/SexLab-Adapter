#include "ostim/Graph.h"

#include "ostim/Reverse.h"

namespace Adapter
{
    namespace
    {
        std::mutex typeLock;
        std::unordered_map<std::string, std::unique_ptr<ActionTypeImpl>> types;
        std::unordered_map<std::string, std::unique_ptr<ActionTagImpl>> tags;

        bool Equal(std::string_view a_left, const char* a_right)
        {
            return a_right && _stricmp(std::string{ a_left }.c_str(), a_right) == 0;
        }
    }

    ActionTypeImpl::ActionTypeImpl(std::string a_id) : id{ std::move(a_id) }
    {
        for (auto& tag : Reverse::ActionTags(id)) {
            tags.push_back(std::make_unique<ActionTagImpl>(std::move(tag)));
        }
    }

    bool ActionTypeImpl::hasTag(const char* a_tag)
    {
        return std::ranges::any_of(tags, [&](auto& t) { return Equal(t->getTagID(), a_tag); });
    }

    void ActionTypeImpl::forEachTag(OStim::ActionTagVisitor* a_visitor)
    {
        for (auto& tag : tags) {
            if (!a_visitor->visit(tag.get())) {
                break;
            }
        }
    }

    ActionTypeImpl* GetActionType(std::string_view a_id)
    {
        const auto key = Reverse::Lower(a_id);
        std::lock_guard guard{ typeLock };
        auto& slot = types[key];
        if (!slot) {
            slot = std::make_unique<ActionTypeImpl>(key);
        }
        return slot.get();
    }

    ActionTagImpl* GetActionTag(std::string_view a_id)
    {
        const auto key = Reverse::Lower(a_id);
        std::lock_guard guard{ typeLock };
        auto& slot = tags[key];
        if (!slot) {
            slot = std::make_unique<ActionTagImpl>(key);
        }
        return slot.get();
    }

    int32_t ActionImpl::getActor(OStim::Role a_role)
    {
        switch (a_role) {
        case OStim::Role::TARGET:
            return target;
        case OStim::Role::ACTOR:
        case OStim::Role::PERFORMER:
        default:
            return actor;
        }
    }

    bool NodeActorImpl::hasTag(const char* a_tag)
    {
        return std::ranges::any_of(tags, [&](auto& t) { return Equal(t->getTagID(), a_tag); });
    }

    void NodeActorImpl::forEachTag(OStim::NodeActorTagVisitor* a_visitor)
    {
        for (auto& tag : tags) {
            if (!a_visitor->visit(tag.get())) {
                break;
            }
        }
    }

    NodeImpl::NodeImpl(std::string a_id, const std::vector<std::string>& a_slTags, const std::vector<RE::Actor*>& a_slActors,
        const std::vector<std::size_t>& a_order, const std::vector<std::uint32_t>& a_interactions) :
        id{ Reverse::Lower(a_id) }
    {
        for (std::size_t i = 0; i < a_slActors.size(); ++i) {
            actors.push_back(std::make_unique<NodeActorImpl>());
        }
        for (auto& tag : Reverse::SceneTags(a_slTags)) {
            tags.push_back(std::make_unique<NodeTagImpl>(std::move(tag)));
        }
        std::vector<Reverse::DerivedAction> derived;
        if (a_interactions.size() == a_slActors.size() && std::ranges::any_of(a_interactions, [](auto m) { return m != 0; })) {
            std::vector<bool> schlongs;
            for (auto* actor : a_slActors) {
                schlongs.push_back(Reverse::HasSchlong(actor));
            }
            derived = Reverse::ActionsFromInteractions(a_interactions, schlongs);
        } else {
            derived = Reverse::Actions(a_slTags, a_slActors);
        }
        Reverse::Reorder(derived, a_order);
        for (auto& action : derived) {
            actions.push_back(std::make_unique<ActionImpl>(GetActionType(action.id), action.actor, action.target));
        }
    }

    void NodeImpl::forEachActor(OStim::NodeActorVisitor* a_visitor)
    {
        for (auto& actor : actors) {
            if (!a_visitor->visit(actor.get())) {
                break;
            }
        }
    }

    bool NodeImpl::hasTag(const char* a_tag)
    {
        return std::ranges::any_of(tags, [&](auto& t) { return Equal(t->getTagID(), a_tag); });
    }

    void NodeImpl::forEachTag(OStim::NodeTagVisitor* a_visitor)
    {
        for (auto& tag : tags) {
            if (!a_visitor->visit(tag.get())) {
                break;
            }
        }
    }

    bool NodeImpl::hasAction(const char* a_action)
    {
        return std::ranges::any_of(actions, [&](auto& a) { return Equal(a->getType()->getActionID(), a_action); });
    }

    void NodeImpl::forEachAction(OStim::ActionVisitor* a_visitor)
    {
        for (auto& action : actions) {
            if (!a_visitor->visit(action.get())) {
                break;
            }
        }
    }

    bool NodeImpl::isValid(uint32_t a_actorCount, void**)
    {
        return a_actorCount == actors.size();
    }
}
