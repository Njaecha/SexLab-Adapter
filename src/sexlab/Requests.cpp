#include "sexlab/Requests.h"

namespace Requests
{
    namespace
    {
        constexpr std::size_t kMaxRequests = 512;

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
        while (requests.size() > kMaxRequests) {
            requests.erase(requests.begin());
        }
        return id;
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
        if (!a_intfc->OpenRecord('REQS', 3)) {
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
        }
    }

    void Load(SKSE::SerializationInterface* a_intfc, std::uint32_t a_version, std::uint32_t)
    {
        if (a_version != 2 && a_version != 3) {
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
                (a_version >= 3 && !ReadString(a_intfc, req.scene))) {
                logger::error("Requests: co-save read failed at {}", i);
                return;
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
