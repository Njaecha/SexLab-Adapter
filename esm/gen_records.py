import json
import sys

BEDROLLS = """036ED3 03B3CD 03B3CC 03B3C7 03B3CE 03B3C3 03B3F3 0B8371 01899D 074B6E 0E2408 0E240B 0E240C 0E2409
0E240D 0E240A 0A4E13 0E240E 0189AD 0E0BA9 0E0BAA 0E0BAF 104B9C 101A65 0E23F7 0E23F6 1015FE 0C4BF1 0E23F9
0CCCDA 0E23F4 0D88D7 0D88D8 0A4E08 0E23FA 0264C8 0E23FB 0E2400 0E23FF 0E23FC 0E23FE 0E23FD 0A4E09 0E2401
06AF7E 0D1619 0DC365 0E2402 0C2694 0E2403 0C1988 0E23F8 0C2295 0ECFF5 0E2405 0E2404 0E2406 10308F 0752B9
0DC366 0E2407 1036FF 1015F5 0E23F5 0F18FC 0752BC 07CC0D 0C34AF""".split()

BEDS = """036ED3 03B3CD 03B3CC 03B3C7 03B3CE 03B3C3 03B3F3 0B8371 01899D 074B6E 0E2408 0E240B 0E240C 0E2409 0E240D
0E240A 0A4E13 0E240E 0189AD 0E0BA9 0E0BAA 0E0BAF 104B9C 101A65 0E23F7 0E23F6 1015FE 0C4BF1 0E23F9 0CCCDA 0E23F4
0D88D7 0D88D8 0A4E08 0E23FA 0264C8 0E23FB 0E2400 0E23FF 0E23FC 0E23FE 0E23FD 0A4E09 0E2401 06AF7E 0D1619 0DC365
0E2402 0C2694 0E2403 0C1988 0E23F8 0C2295 0ECFF5 0E2405 0E2404 0E2406 10308F 0752B9 0DC366 0E2407 1036FF 1015F5
0E23F5 0F18FC 0752BC 030091 03B41E 03B420 0FEDB9 0FEDBA 0FEDBB 0FEDBC 0FEDBD 0FEDBE 03B6E8 0F5101 0F5102 07CC0D
0FF134 066023 0F50FF 0F5100 066014 03B428 03B427 02FBC7 0F4B4E 0F4B4F 0C34AF 0FEDBF 0FEDC0 0FEDC1 0FEDC2 0FEDC3
0FEDC4 06B3D3 0D9D57 0F50FC 0C2A0E 0F50FB 0F50FA 06B36B 0D8E98 0D8E99 042AC7 0F50FD 0F50FE 042AC8 042B67 042B02
0FEDC5 0FEDC6 0FEDC7 0FEDC8 0FEDC9 0FEDCA 021376 0F50F9 0B2839 021377 03B436 03B430""".split()

BEDDOUBLES = """03B6E8 0F5101 0F5102 066023 0F50FF 0F5100 06B3D3 0D9D57 0F50FC 0C2A0E 0F50FB 0F50FA 042AC7 0F50FD
0F50FE 021376 0F50F9 0B2839""".split()

THREAD_IDS = [0x061EEF, 0x062452] + list(range(0x06C62C, 0x06C639))

FRAMEWORK_SCRIPTS = ["sslActorStats", "SexLabFramework", "sslThreadLibrary", "sslSystemConfig", "sslActorLibrary", "sslThreadSlots",
                     "sslAnimationSlots", "sslVoiceSlots", "sslExpressionSlots", "sslObjectFactory"]

REGISTRY_QUESTS = {
    "SexLabQuestAnimations": (0x0639DF, "SexLab Animations", "sslAnimationSlots"),
    "SexLabQuestCreatureAnimations": (0x0664FB, "SexLab Creature Animations", "sslCreatureAnimationSlots"),
}

FACTIONS = {
    "SexLabAnimatingFaction": (0x00E50F, "SexLab Animating Actors"),
    "SexLabGenderFaction": (0x043A43, "SexLab Gender Faction"),
    "SexLabForbiddenActors": (0x049068, "SexLab Forbidden Actors"),
    "SexLabPlayerSexFaction": (0x04E12F, "SexLab Player Sexual Partners"),
    "SexLabSavedVoices": (0x0592EC, "SexLab NPC Saved Voices"),
}

KEYWORDS = {
    "SexLabActive": 0x012B24,
    "SexLabNoStrip": 0x02F16E,
    "SexLabForbid": 0x02F6D1,
    "SexLabVaginalCum": 0x0419DB,
    "SexLabAnalCum": 0x0434D3,
    "SexLabOralCum": 0x0434D4,
    "SexLabTreatMale": 0x043A44,
    "SexLabTreatFemale": 0x043A45,
    "SexLabVaginalStackedCum": 0x08D685,
    "SexLabOralStackedCum": 0x08D686,
    "SexLabAnalStackedCum": 0x08D687,
}

FORMLISTS = {
    "SexLabBeds": (0x0181B1, BEDS),
    "SexLabBedRolls": (0x06198C, BEDROLLS),
    "SexLabBedDoubles": (0x0854B8, BEDDOUBLES),
    "SexLabNoStripList": (0x04E12B, []),
    "SexLabStripList": (0x04E12C, []),
    "SexLabValidActorList": (0x04E12D, []),
    "SexLabCreatureTypes": (0x05DE4B, []),
}


def script(name):
    return {"type": "ScriptEntry", "fields": {"Name": name}}


def thread_quest(index):
    eid = f"SexLabThread{index:02d}"
    ops = [
        {"field_path": "Name", "value": f"SexLab Thread {index:02d}"},
        {"field_path": "Flags", "value": "17"},
        {"field_path": "Priority", "value": "100"},
        {"field_path": "VirtualMachineAdapter.Scripts", "op": "Add", "compose": script("sslThreadController")},
    ]
    for slot in range(5):
        alias_id = slot + 1
        ops.append({"field_path": "Aliases", "op": "Add", "compose": {
            "type": "QuestAlias",
            "fields": {"ID": str(alias_id), "Type": "Reference", "Name": f"ActorAlias{slot:03d}", "Flags": "ReservesLocationOrReference, Optional"},
            "sets": [
                {"path": "Factions", "verb": "Add", "value": "@SexLabAnimatingFaction"},
                {"path": "Factions", "verb": "Add", "value": "10FCB4:Skyrim.esm"},
                {"path": "Keywords", "verb": "Add", "value": "@SexLabActive"},
            ],
        }})
        ops.append({"field_path": "VirtualMachineAdapter.Aliases", "op": "Add", "compose": {
            "type": "QuestFragmentAlias",
            "sets": [
                {"path": "Property.Object", "value": f"@{eid}"},
                {"path": "Property.Alias", "value": str(alias_id)},
                {"path": "Scripts", "verb": "Add", "compose": script("sslActorAlias")},
            ],
        }})
    ops.append({"field_path": "Aliases", "op": "Add", "compose": {
        "type": "QuestAlias",
        "fields": {"ID": "6", "Type": "Reference", "Name": "CenterAlias", "Flags": "Optional, AllowReuseInQuest"},
    }})
    return {"record_type": "Quest", "editorid": eid, "ops": ops}


def records():
    out = []
    for eid in KEYWORDS:
        out.append({"record_type": "Keyword", "editorid": eid})
    for eid, (_, name) in FACTIONS.items():
        out.append({"record_type": "Faction", "editorid": eid, "ops": [
            {"field_path": "Name", "value": name},
            {"field_path": "Flags", "value": "HiddenFromPC"},
        ]})
    for eid, (_, items) in FORMLISTS.items():
        ops = [{"field_path": "Items", "op": "ReplaceAll", "values": [f"{i}:Skyrim.esm" for i in items]}] if items else []
        out.append({"record_type": "FormList", "editorid": eid, "ops": ops})
    out.append({"record_type": "Quest", "editorid": "SexLabQuestFramework", "ops": [
        {"field_path": "Name", "value": "SexLab Framework"},
        {"field_path": "Flags", "value": "StartGameEnabled"},
    ] + [{"field_path": "VirtualMachineAdapter.Scripts", "op": "Add", "compose": script(s)} for s in FRAMEWORK_SCRIPTS]})
    for i in range(len(THREAD_IDS)):
        out.append(thread_quest(i))
    for eid, (_, name, script_name) in REGISTRY_QUESTS.items():
        out.append({"record_type": "Quest", "editorid": eid, "ops": [
            {"field_path": "Name", "value": name},
            {"field_path": "Flags", "value": "StartGameEnabled"},
            {"field_path": "VirtualMachineAdapter.Scripts", "op": "Add", "compose": script(script_name)},
        ]})
    return out


def targets():
    t = {eid: fid for eid, fid in KEYWORDS.items()}
    t.update({eid: fid for eid, (fid, _) in FACTIONS.items()})
    t.update({eid: fid for eid, (fid, _) in FORMLISTS.items()})
    t["SexLabQuestFramework"] = 0x000D62
    t.update({f"SexLabThread{i:02d}": fid for i, fid in enumerate(THREAD_IDS)})
    t.update({eid: fid for eid, (fid, _, _) in REGISTRY_QUESTS.items()})
    return t


if __name__ == "__main__":
    json.dump(records(), open(sys.argv[1], "w"), indent=1)
    json.dump({k: f"{v:06X}" for k, v in targets().items()}, open(sys.argv[2], "w"), indent=1)
