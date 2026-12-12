#pragma once

namespace Requests
{
    struct Request
    {
        std::int32_t actorCount{ 0 };
        std::vector<std::string> tags;
        std::vector<std::string> optional;
        std::vector<std::string> suppress;
        std::vector<std::string> contexts;
        bool requireAll{ true };
        std::string scene;

        bool HasContext(std::string_view a_context) const;
    };

    Request Parse(std::int32_t a_actorCount, std::string_view a_tags, std::string_view a_suppress, bool a_requireAll);
    std::int32_t Add(Request a_request);
    std::optional<Request> Get(std::int32_t a_id);

    void Save(SKSE::SerializationInterface* a_intfc);
    void Load(SKSE::SerializationInterface* a_intfc, std::uint32_t a_version, std::uint32_t a_length);
    void Revert();
}
