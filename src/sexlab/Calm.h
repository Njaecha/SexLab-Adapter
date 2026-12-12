#pragma once

// SexLab starts scenes in the middle of a fight; OStim refuses to, and stops or crashes when an actor enters combat.
// Each scene keeps its actors and everyone hostile to them out of combat until it ends. Taken from OSafeThread.
namespace Calm
{
    void InstallHooks();

    std::int32_t Begin(const std::vector<RE::Actor*>& a_actors);  // before the scene starts; returns an id for Bind
    void Bind(std::int32_t a_id, std::int32_t a_tid);             // a_tid < 0: no scene started
    void OnSceneEnd(std::int32_t a_tid);
    void Clear();
}
