#pragma once

#include "PluginInterface/Graph/Node.h"

namespace Adapter
{
    class ActionTagImpl : public OStim::ActionTag
    {
    public:
        explicit ActionTagImpl(std::string a_id) : id{ std::move(a_id) } {}
        const char* getTagID() override { return id.c_str(); }
        OStim::ActionActor* getActor(OStim::Role) override { return nullptr; }

    private:
        std::string id;
    };

    class ActionTypeImpl : public OStim::ActionType
    {
    public:
        explicit ActionTypeImpl(std::string a_id);
        const char* getActionID() override { return id.c_str(); }
        bool hasTag(const char* a_tag) override;
        uint32_t getTagCount() override { return static_cast<uint32_t>(tags.size()); }
        OStim::ActionTag* getTag(uint32_t a_index) override { return a_index < tags.size() ? tags[a_index].get() : nullptr; }
        void forEachTag(OStim::ActionTagVisitor* a_visitor) override;
        OStim::ActionActor* getActor(OStim::Role) override { return nullptr; }

    private:
        std::string id;
        std::vector<std::unique_ptr<ActionTagImpl>> tags;
    };

    ActionTypeImpl* GetActionType(std::string_view a_id);
    ActionTagImpl* GetActionTag(std::string_view a_id);

    class ActionImpl : public OStim::Action
    {
    public:
        ActionImpl(ActionTypeImpl* a_type, std::int32_t a_actor, std::int32_t a_target) : type{ a_type }, actor{ a_actor }, target{ a_target } {}
        OStim::ActionType* getType() override { return type; }
        int32_t getActor(OStim::Role a_role) override;

    private:
        ActionTypeImpl* type;
        std::int32_t actor;
        std::int32_t target;
    };

    class NodeTagImpl : public OStim::NodeTag
    {
    public:
        explicit NodeTagImpl(std::string a_id) : id{ std::move(a_id) } {}
        const char* getTagID() override { return id.c_str(); }

    private:
        std::string id;
    };

    class NodeActorTagImpl : public OStim::NodeActorTag
    {
    public:
        explicit NodeActorTagImpl(std::string a_id) : id{ std::move(a_id) } {}
        const char* getTagID() override { return id.c_str(); }

    private:
        std::string id;
    };

    class NodeActorImpl : public OStim::NodeActor
    {
    public:
        bool hasTag(const char* a_tag) override;
        uint32_t getTagCount() override { return static_cast<uint32_t>(tags.size()); }
        OStim::NodeActorTag* getTag(uint32_t a_index) override { return a_index < tags.size() ? tags[a_index].get() : nullptr; }
        void forEachTag(OStim::NodeActorTagVisitor* a_visitor) override;
        OStim::GenitalAlignment getGenitalAlignment() override { return OStim::GenitalAlignment::UNDEFINED; }
        uint32_t getGenitalAlignmentTarget() override { return 0; }

        std::vector<std::unique_ptr<NodeActorTagImpl>> tags;
    };

    class NodeImpl : public OStim::Node
    {
    public:
        NodeImpl(std::string a_id, const std::vector<std::string>& a_slTags, const std::vector<RE::Actor*>& a_slActors, const std::vector<std::size_t>& a_order,
            const std::vector<std::uint32_t>& a_interactions);

        const char* getNodeID() override { return id.c_str(); }
        uint32_t getActorCount() override { return static_cast<uint32_t>(actors.size()); }
        OStim::NodeActor* getActor(uint32_t a_index) override { return a_index < actors.size() ? actors[a_index].get() : nullptr; }
        void forEachActor(OStim::NodeActorVisitor* a_visitor) override;
        bool hasTag(const char* a_tag) override;
        uint32_t getTagCount() override { return static_cast<uint32_t>(tags.size()); }
        OStim::NodeTag* getTag(uint32_t a_index) override { return a_index < tags.size() ? tags[a_index].get() : nullptr; }
        void forEachTag(OStim::NodeTagVisitor* a_visitor) override;
        bool hasAction(const char* a_action) override;
        uint32_t getActionCount() override { return static_cast<uint32_t>(actions.size()); }
        OStim::Action* getAction(uint32_t a_index) override { return a_index < actions.size() ? actions[a_index].get() : nullptr; }
        void forEachAction(OStim::ActionVisitor* a_visitor) override;
        bool isValid(uint32_t a_actorCount, void** a_actors) override;
        OStim::FurnitureType* getFurnitureType() override { return furnitureType; }

        const std::string& Id() const { return id; }
        OStim::FurnitureType* furnitureType = nullptr;

    private:
        std::string id;
        std::vector<std::unique_ptr<NodeActorImpl>> actors;
        std::vector<std::unique_ptr<NodeTagImpl>> tags;
        std::vector<std::unique_ptr<ActionImpl>> actions;
    };
}
