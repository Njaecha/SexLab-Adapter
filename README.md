# SexLab Adapter

SKSE plugin for Skyrim SE/AE that presents SexLab's API to other mods and carries it out with OStim. It is for people who run
OStim and want to use mods written for SexLab.

Calls to SexLab's Papyrus functions are translated into OStim calls, and OStim's events are translated back into the events
SexLab would send.

This is an adapter, not a copy of SexLab: it has no animations, voices or scene engine of its own. Scenes are played by OStim
with the OStim scenes that are installed.

**Do not install it alongside SexLab.** It uses SexLab's own file names (`SexLabUtil.dll`, `SexLab.esm` and SexLab's script
names), so it takes SexLab's place.

## Runtime requirements

- Skyrim Special Edition or Anniversary Edition
- SKSE64
- Address Library for SKSE Plugins
- OStim Standalone. Bed lookups need its furniture interface at version 7.5.1 or newer.
- OCreatures, only for SexLab's creature race keys

## What is covered

The API covers the functions of classic SexLab 1.66d, the additions of SexLab P+, and SLSO's additions to two scripts.
`GetVersion` reports 16603.

- Starting scenes with `StartSex`, `QuickStart`, `StartScene` and the thread builder functions
- Animation searches by tag, answered from the installed OStim scenes
- Thread, actor and statistics queries
- SexLab's thread events, such as `AnimationStart`, `StageStart`, `OrgasmStart` and `AnimationEnd`, including hook names

Functions without an OStim counterpart still exist, so scripts that use them load, but they do nothing and return an empty
value. These include editing animation offsets, and importing or exporting settings. The `INERT` sets in `tools/api_*.py`
list them. [`contract/coverage.md`](contract/coverage.md) counts them as covered.

- Every OStim scene is reported to SexLab mods, including scenes started by the player or by an OStim mod.
- Up to 15 scenes can be reported at once, as in SexLab. The adapter can't start another while all 15 are in use.
- OStim does not start scenes for actors in combat. When a SexLab mod starts a scene, the adapter takes its actors and nearby
  hostile NPCs out of combat until shortly after the scene ends.
- If OSL Aroused or SLO Aroused NG is installed, its SexLab listener is stopped while its OStim listener is running, so that
  a scene is not counted twice. Beeing Female and Fertility Mode get similar handling.

Other DLLs can tell the adapter from SexLab by its export `bool IsAdapted()`, which returns true.

## License

GNU General Public License v3.0. See [LICENSE](LICENSE).
