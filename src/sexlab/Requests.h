#pragma once

namespace Requests
{
    struct Position
    {
        std::int32_t gender{ 0 };
        std::string raceKey;
        std::int32_t cum{ -1 };
        std::vector<std::string> stages;
    };

    struct Request
    {
        std::int32_t actorCount{ 0 };
        std::vector<std::string> tags;
        std::vector<std::string> optional;
        std::vector<std::string> suppress;
        std::vector<std::string> contexts;
        bool requireAll{ true };
        std::string scene;

        // Only for animations another mod registered; those are never evicted.
        std::string token;
        std::string name;
        RE::FormID owner{ 0 };
        std::vector<Position> positions;

        bool Registered() const { return !token.empty(); }
        bool HasContext(std::string_view a_context) const;
    };

    Request Parse(std::int32_t a_actorCount, std::string_view a_tags, std::string_view a_suppress, bool a_requireAll);
    std::int32_t Add(Request a_request);
    std::optional<Request> Get(std::int32_t a_id);

    std::int32_t Register(std::string_view a_token, RE::FormID a_owner);
    std::int32_t FindToken(std::string_view a_token);
    std::vector<std::int32_t> FindOwned(RE::FormID a_owner);
    std::int32_t FindRegistered(const std::function<bool(const Request&)>& a_match);
    void Remove(std::int32_t a_id);
    // Runs a_change on a registered animation; false if a_id is not one.
    bool Edit(std::int32_t a_id, const std::function<void(Request&)>& a_change);

    void Save(SKSE::SerializationInterface* a_intfc);
    void Load(SKSE::SerializationInterface* a_intfc, std::uint32_t a_version, std::uint32_t a_length);
    void Revert();
}
