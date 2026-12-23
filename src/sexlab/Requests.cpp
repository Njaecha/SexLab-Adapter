#include "sexlab/Requests.h"

namespace Requests
{
    namespace
    {
        constexpr std::size_t kMaxRequests = 2048;

        std::mutex lock;
        std::int32_t nextId{ 1 };
        std::map<std::int32_t, Request> requests;

        bool WriteString(SKSE::SerializationInterface* a_intfc, const std::string& a_str)
        {
            const auto size = static_cast<std::uint32_t>(a_str.size());
            return a_intfc->WriteRecordData(size) && (size == 0 || a_intfc->WriteRecordData(a_str.data(), size));
        }

        bool ReadString(SKSE::SerializationInterface* a_intfc, std::string& a_str)
        {
            std::uint32_t size = 0;
            if (!a_intfc->ReadRecordData(size)) {
                return false;
            }
            a_str.resize(size);
            return size == 0 || a_intfc->ReadRecordData(a_str.data(), size) == size;
        }

        bool WriteList(SKSE::SerializationInterface* a_intfc, const std::vector<std::string>& a_list)
        {
            if (!a_intfc->WriteRecordData(static_cast<std::uint32_t>(a_list.size()))) {
                return false;
            }
            for (const auto& s : a_list) {
                if (!WriteString(a_intfc, s)) {
                    return false;
                }
            }
            return true;
        }

        bool ReadList(SKSE::SerializationInterface* a_intfc, std::vector<std::string>& a_list)
        {
            std::uint32_t count = 0;
            if (!a_intfc->ReadRecordData(count)) {
                return false;
            }
            a_list.resize(count);
            for (auto& s : a_list) {
                if (!ReadString(a_intfc, s)) {
                    return false;
                }
            }
            return true;
        }
    }

    namespace
    {
        std::vector<std::string> Split(std::string_view a_csv)
        {
            std::vector<std::string> out;
            std::string current;
            for (const char c : a_csv) {
                if (c == ',') {
                    if (!current.empty()) {
                        out.push_back(std::move(current));
                    }
                    current.clear();
                } else if (c != ' ') {
                    current.push_back(static_cast<char>(std::tolower(static_cast<unsigned char>(c))));
                }
            }
            if (!current.empty()) {
                out.push_back(std::move(current));
            }
            return out;
        }
    }

    bool Request::HasContext(std::string_view a_context) const
    {
        return std::find(contexts.begin(), contexts.end(), a_context) != contexts.end();
    }

    Request Parse(std::int32_t a_actorCount, std::string_view a_tags, std::string_view a_suppress, bool a_requireAll)
    {
        Request request;
        request.actorCount = a_actorCount;
        request.requireAll = a_requireAll;
        for (auto& tag : Split(a_tags)) {
            switch (tag[0]) {
            case '!':
                if (tag.size() > 1) {
                    request.contexts.push_back(tag.substr(1));
                }
                break;
            case '~':
                if (tag.size() > 1) {
                    request.optional.push_back(tag.substr(1));
                }
                break;
            case '-':
                if (tag.size() > 1) {
                    request.suppress.push_back(tag.substr(1));
                }
                break;
            default:
                request.tags.push_back(std::move(tag));
                break;
            }
        }
        for (auto& tag : Split(a_suppress)) {
            const auto start = (tag[0] == '-' || tag[0] == '~') ? 1 : 0;
            if (tag.size() > static_cast<std::size_t>(start)) {
                request.suppress.push_back(tag.substr(start));
            }
        }
        return request;
    }
    std::int32_t Add(Request a_request)
    {
        std::scoped_lock guard{ lock };
        const auto id = nextId++;
        requests.emplace(id, std::move(a_request));
        for (auto it = requests.begin(); requests.size() > kMaxRequests && it != requests.end();) {
            it = it->second.Registered() ? std::next(it) : requests.erase(it);
        }
        return id;
    }

    std::int32_t FindRegistered(const std::function<bool(const Request&)>& a_match)
    {
        std::scoped_lock guard{ lock };
        for (const auto& [id, request] : requests) {
            if (request.Registered() && a_match(request)) {
                return id;
            }
        }
        return 0;
    }

    std::int32_t FindToken(std::string_view a_token)
    {
        return FindRegistered([&](const Request& a_request) { return _stricmp(a_request.token.c_str(), std::string{ a_token }.c_str()) == 0; });
    }

    std::vector<std::int32_t> FindOwned(RE::FormID a_owner)
    {
        std::vector<std::int32_t> out;
        std::scoped_lock guard{ lock };
        for (const auto& [id, request] : requests) {
            if (request.Registered() && request.owner == a_owner) {
                out.push_back(id);
            }
        }
        return out;
    }

    std::int32_t Register(std::string_view a_token, RE::FormID a_owner)
    {
        if (a_token.empty() || a_owner == 0 || FindToken(a_token) != 0) {
            return 0;
        }
        Request request;
        request.token = a_token;
        request.owner = a_owner;
        return Add(std::move(request));
    }

    void Remove(std::int32_t a_id)
    {
        std::scoped_lock guard{ lock };
        requests.erase(a_id);
    }

    bool Edit(std::int32_t a_id, const std::function<void(Request&)>& a_change)
    {
        std::scoped_lock guard{ lock };
        const auto it = requests.find(a_id);
        if (it == requests.end() || !it->second.Registered()) {
            return false;
        }
        a_change(it->second);
        return true;
    }

    std::optional<Request> Get(std::int32_t a_id)
    {
        std::scoped_lock guard{ lock };
        const auto it = requests.find(a_id);
        if (it == requests.end()) {
            return std::nullopt;
        }
        return it->second;
    }

    void Save(SKSE::SerializationInterface* a_intfc)
    {
        std::scoped_lock guard{ lock };
        if (!a_intfc->OpenRecord('REQS', 4)) {
            return;
        }
        a_intfc->WriteRecordData(nextId);
        a_intfc->WriteRecordData(static_cast<std::uint32_t>(requests.size()));
        for (const auto& [id, req] : requests) {
            a_intfc->WriteRecordData(id);
            a_intfc->WriteRecordData(req.actorCount);
            a_intfc->WriteRecordData(req.requireAll);
            WriteList(a_intfc, req.tags);
            WriteList(a_intfc, req.optional);
            WriteList(a_intfc, req.suppress);
            WriteList(a_intfc, req.contexts);
            WriteString(a_intfc, req.scene);
            WriteString(a_intfc, req.token);
            if (!req.Registered()) {
                continue;
            }
            WriteString(a_intfc, req.name);
            a_intfc->WriteRecordData(req.owner);
            a_intfc->WriteRecordData(static_cast<std::uint32_t>(req.positions.size()));
            for (const auto& pos : req.positions) {
                a_intfc->WriteRecordData(pos.gender);
                WriteString(a_intfc, pos.raceKey);
                a_intfc->WriteRecordData(pos.cum);
                WriteList(a_intfc, pos.stages);
            }
        }
    }

    namespace
    {
        bool ReadRegistration(SKSE::SerializationInterface* a_intfc, Request& a_req)
        {
            if (!ReadString(a_intfc, a_req.token)) {
                return false;
            }
            if (!a_req.Registered()) {
                return true;
            }
            std::uint32_t count = 0;
            if (!ReadString(a_intfc, a_req.name) || !a_intfc->ReadRecordData(a_req.owner) || !a_intfc->ReadRecordData(count)) {
                return false;
            }
            a_req.positions.resize(count);
            for (auto& pos : a_req.positions) {
                if (!a_intfc->ReadRecordData(pos.gender) || !ReadString(a_intfc, pos.raceKey) || !a_intfc->ReadRecordData(pos.cum) || !ReadList(a_intfc, pos.stages)) {
                    return false;
                }
            }
            return true;
        }
    }

    void Load(SKSE::SerializationInterface* a_intfc, std::uint32_t a_version, std::uint32_t)
    {
        if (a_version < 2 || a_version > 4) {
            return;
        }
        std::scoped_lock guard{ lock };
        requests.clear();
        std::uint32_t count = 0;
        if (!a_intfc->ReadRecordData(nextId) || !a_intfc->ReadRecordData(count)) {
            return;
        }
        for (std::uint32_t i = 0; i < count; ++i) {
            std::int32_t id = 0;
            Request req;
            if (!a_intfc->ReadRecordData(id) || !a_intfc->ReadRecordData(req.actorCount) || !a_intfc->ReadRecordData(req.requireAll) ||
                !ReadList(a_intfc, req.tags) || !ReadList(a_intfc, req.optional) || !ReadList(a_intfc, req.suppress) || !ReadList(a_intfc, req.contexts) ||
                (a_version >= 3 && !ReadString(a_intfc, req.scene)) || (a_version >= 4 && !ReadRegistration(a_intfc, req))) {
                logger::error("Requests: co-save read failed at {}", i);
                return;
            }
            // The mod that registered it is gone.
            if (req.Registered() && !a_intfc->ResolveFormID(req.owner, req.owner)) {
                continue;
            }
            requests.emplace(id, std::move(req));
        }
        logger::info("Requests: loaded {}", requests.size());
    }

    void Revert()
    {
        std::scoped_lock guard{ lock };
        requests.clear();
        nextId = 1;
    }
}
